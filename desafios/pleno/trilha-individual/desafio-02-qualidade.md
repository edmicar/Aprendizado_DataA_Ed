# Desafio 02 — Dados Sujos, Decisão Errada

## Sprint 2 | Maturidade: Console + Scripts | Prazo simulado: 2 semanas

---

## Contexto de Negócio

### Ata de Reunião — Sala Itaim, 4º Andar

```
REUNIÃO DE REVISÃO — PROJETO DATA LAKE
Data: Terça-feira, 14h00
Presentes: Patricia Moraes (CFO), Ricardo Tanaka (Head de Dados), 
           Marcos Vilela (CTO), Equipe de Consultoria

────────────────────────────────────────────────────────────────────

Patricia (CFO): "Pessoal, eu preciso contar o que aconteceu. Mês passado 
eu aprovei um reajuste de 8% no ramo Auto com base no Loss Ratio que 
vocês me entregaram. O número dizia 142% de sinistralidade."

Ricardo: "Sim, eu lembro. A query retornou isso."

Patricia: "Pois é. Nosso atuário revisou manualmente e o número real é 
89%. A diferença? Tinha sinistro duplicado, tinha claim com data 
'0000-00-00' que zerava o prêmio no cálculo, e tinha uma LINHA DE TOTAL 
no CSV que entrou como se fosse um sinistro de R$ 186 mil."

Marcos (CTO): "Quanto isso nos custou?"

Patricia: "O reajuste excessivo fez a gente perder 4.200 contratos de 
renovação. Em prêmio, R$ 4,2 milhões anuais. Sem contar o dano de 
imagem."

[silêncio]

Patricia: "Olha, o pipeline que vocês entregaram no sprint passado é 
ótimo. Rápido, funcional. Mas ele engoliu LIXO sem reclamar. Eu não 
posso tomar decisão nenhuma se não tenho certeza de que o dado está 
limpo."

Ricardo: "Concordo. Precisamos de uma camada de qualidade. Se o dado 
vier sujo, ele não pode chegar na camada analítica. Tem que ser 
barrado, quarentenado, e alguém tem que ser avisado."

Marcos: "Consultoria, isso entra no Sprint 2? Qualidade de dados com 
alertas?"

Equipe de Consultoria: "Sim. Implementamos regras de validação no Glue, 
quarentena de registros inválidos, e alertas via SNS quando a 
qualidade cai abaixo do threshold."

Patricia: "Perfeito. E eu quero poder VER os dados que foram 
rejeitados. Se quarentenaram algo, quero saber o quê e por quê."

Ricardo: "Combinado. Na próxima terça mostramos."

────────────────────────────────────────────────────────────────────
```

---

## O Problema

O pipeline do Sprint 1 funciona, mas é **ingênuo** — processa qualquer dado que chega, sem validar. Em produção, dados ruins entram constantemente:

- Extrações com registros de totalização (linhas "TOTAL")
- Datas inválidas vindas de migrações mal feitas
- Valores negativos por estornos não tratados
- Sinistros referenciando apólices que não existem no sistema
- Campos obrigatórios vazios

O resultado: métricas incorretas que levam a decisões financeiras erradas.

---

## Estrutura dos Sub-desafios

```
2.1  Regras de Qualidade no Glue Job       → Validação inline no ETL
2.2  Quarentena de Dados Inválidos          → Segregar registros ruins
2.3  Alertas e Notificações (SNS)           → Avisar quando algo falha
2.4  Tabela de Quarentena no Athena         → Visibilidade para o negócio
2.5  Métricas e Evidência de Correção       → Loss Ratio antes vs depois
```

---

## Dados de Teste

Use os dados originais de `sample-data/` MAIS registros problemáticos. Crie `sample-data/claim-data-dirty.csv` com os dados bons + estes registros intencionalmente corrompidos:

```csv
CLM-BAD-001,POL-2024-001,0000-00-00,-5000.00,Paid,Collision
CLM-BAD-002,POL-9999-999,2024-03-22,8500.00,Paid,Unknown_Type
CLM-BAD-003,POL-2024-001,2025-12-31,99999999.00,Open,Collision
CLM-BAD-004,,2024-04-15,12000.00,Paid,Theft
,,,TOTAL,,186200.00
```

| Registro | Problema |
|---|---|
| CLM-BAD-001 | Data `0000-00-00` inválida + valor negativo |
| CLM-BAD-002 | Apólice inexistente + tipo de sinistro desconhecido |
| CLM-BAD-003 | Data futura (impossível) + valor absurdo (> R$ 1M) |
| CLM-BAD-004 | PolicyNumber vazio (campo obrigatório) |
| Última linha | Registro de totalização (não é um sinistro) |

---

# Sub-desafio 2.1 — Regras de Qualidade no Glue Job

## Objetivo

Adicionar validações diretamente no código PySpark do Glue Job para identificar registros inválidos ANTES de salvá-los na camada cleanse.

## Pré-requisito

Sprint 1 concluído (pipeline funcional com Glue Job).

## O que fazer

1. **Modificar o Glue Job** existente (ou criar um novo) para incluir validações:

2. **Implementar as seguintes regras**:

   | # | Regra | Campo | Condição de Falha |
   |---|---|---|---|
   | R1 | Data válida | `AccidentDate` | Não é formato YYYY-MM-DD ou é `0000-00-00` |
   | R2 | Data não futura | `AccidentDate` | Data > hoje |
   | R3 | Valor não negativo | `incurred_amount` | Valor < 0 |
   | R4 | Valor razoável | `incurred_amount` | Valor > 10.000.000 |
   | R5 | Campo obrigatório | `policy_number` | Vazio ou nulo |
   | R6 | Status válido | `claim_status` | Não está em [Open, Paid, Denied, Closed] |
   | R7 | Não é totalização | (todos) | Todos os campos vazios ou contém "TOTAL" |

3. **Classificar a ação** por regra:

   | Ação | Comportamento |
   |---|---|
   | **Warn** | Loga no CloudWatch, mas o registro PASSA |
   | **Quarantine** | Remove do fluxo principal, salva em pasta separada |
   | **Halt** | Para o pipeline inteiro. Alerta imediato |

   Mapeamento:
   - R1, R2, R3, R6, R7 → **Quarantine**
   - R4 → **Warn** (pode ser real, mas suspeito)
   - R5 → **Halt** (sem apólice o sinistro é inútil para Loss Ratio)

4. **Separar os DataFrames** no código:
   ```python
   # Pseudocódigo
   df_raw = spark.read.csv(...)
   
   # Aplicar regras
   df_valid = df_raw.filter(passa_todas_regras)
   df_quarantine = df_raw.filter(falha_alguma_regra)
   
   # Salvar separadamente
   df_valid.write.parquet("s3://cleanse-bucket/...")
   df_quarantine.write.parquet("s3://collect-bucket/quarantine/...")
   ```

## Critérios de Aceite

- [ ] Glue Job modificado com regras de validação
- [ ] Registros que passam nas regras vão para cleanse (como antes)
- [ ] Registros que falham são separados (não chegam ao cleanse)
- [ ] Log no CloudWatch indica quais regras falharam para cada registro
- [ ] Dado com data `0000-00-00` NÃO aparece no cleanse
- [ ] Dado com valor negativo NÃO aparece no cleanse
- [ ] Linha "TOTAL" NÃO aparece no cleanse
- [ ] Pipeline do Sprint 1 continua funcionando para dados BONS (sem regressão)

---

# Sub-desafio 2.2 — Quarentena de Dados Inválidos

## Objetivo

Criar uma área de quarentena organizada no S3 onde registros rejeitados são armazenados com metadados sobre o motivo da rejeição.

## Pré-requisito

Sub-desafio 2.1 concluído (regras separando dados bons de ruins).

## O que fazer

1. **Criar estrutura de quarentena no S3**:
   ```
   collect-bucket/
   └── quarantine/
       └── SyntheticGeneralData/
           └── ClaimData/
               └── year=2024/month=06/day=15/
                   └── quarantined-claims.parquet
   ```

2. **Adicionar metadados em cada registro quarentenado**:
   - `_quarantine_reason`: Qual regra falhou (ex: "R1: Data inválida")
   - `_quarantine_timestamp`: Quando foi quarentenado
   - `_quarantine_source_file`: De qual arquivo veio
   - `_quarantine_rule_id`: Código da regra (R1, R2, etc.)

3. **Implementar no Job**:
   ```python
   from pyspark.sql import functions as F
   from datetime import datetime
   
   # Adicionar colunas de metadado antes de salvar
   df_quarantine_enriched = df_quarantine.withColumn(
       "_quarantine_reason", F.lit("R1: Data inválida")
   ).withColumn(
       "_quarantine_timestamp", F.lit(datetime.now().isoformat())
   ).withColumn(
       "_quarantine_source_file", F.input_file_name()
   )
   ```

4. **Lidar com múltiplas regras falhando** no mesmo registro:
   - Se um registro falha em R1 e R3, registrar AMBAS as razões
   - Sugestão: campo `_quarantine_reason` como array ou string separada por `;`

## Critérios de Aceite

- [ ] Pasta `quarantine/` criada no bucket collect (ou bucket dedicado)
- [ ] Registros quarentenados salvos em Parquet com particionamento por data
- [ ] Cada registro tem `_quarantine_reason` indicando QUAL regra falhou
- [ ] Cada registro tem `_quarantine_timestamp` com data/hora da rejeição
- [ ] Registro que falha em múltiplas regras tem TODAS as razões listadas
- [ ] Dados não são perdidos — tudo que falha está na quarentena (auditável)

---

# Sub-desafio 2.3 — Alertas e Notificações (SNS + CloudWatch)

## Objetivo

Configurar notificações automáticas para que a equipe saiba quando dados são quarentenados ou quando o pipeline falha. Ninguém deve ter que verificar manualmente.

## Pré-requisito

Sub-desafio 2.2 concluído.

## O que fazer

1. **Criar SNS Topic**:
   - Nome: `{env}-insurancelake-data-quality-alerts`
   - Adicionar pelo menos 1 subscription (email)

2. **Configurar alertas no Glue Job** via boto3:
   ```python
   import boto3
   
   sns = boto3.client('sns')
   TOPIC_ARN = "arn:aws:sns:us-east-1:ACCOUNT:dev-insurancelake-data-quality-alerts"
   
   # Após separar dados bons e ruins
   quarantine_count = df_quarantine.count()
   total_count = df_raw.count()
   quarantine_rate = quarantine_count / total_count * 100
   
   if quarantine_count > 0:
       sns.publish(
           TopicArn=TOPIC_ARN,
           Subject=f"[Data Quality] {quarantine_count} registros quarentenados",
           Message=f"""
           Pipeline: ClaimData
           Registros processados: {total_count}
           Registros quarentenados: {quarantine_count} ({quarantine_rate:.1f}%)
           
           Razões:
           - R1 (Data inválida): X registros
           - R3 (Valor negativo): Y registros
           ...
           
           Ação: Verifique s3://bucket/quarantine/ para detalhes.
           """
       )
   ```

3. **Alerta de HALT** (campo obrigatório vazio):
   ```python
   # Se encontrar registro sem policy_number
   halt_records = df_raw.filter(F.col("PolicyNumber").isNull() | (F.col("PolicyNumber") == ""))
   
   if halt_records.count() > 0:
       sns.publish(
           TopicArn=TOPIC_ARN,
           Subject="[CRITICAL] Pipeline PARADO - Campo obrigatório vazio",
           Message="..."
       )
       raise Exception("HALT: Registros sem policy_number detectados")
   ```

4. **Alerta de threshold** (taxa de quarentena > 5%):
   - Se mais de 5% dos registros são quarentenados, enviar alerta WARNING
   - Isso pode indicar problema na extração da fonte

5. **Adicionar Step Function para SNS em caso de falha** (opcional mas recomendado):
   - Modificar a Step Function do Sprint 1 para notificar via SNS se algum estado falhar

## Critérios de Aceite

- [ ] SNS Topic criado
- [ ] Pelo menos 1 email subscrito (confirmado)
- [ ] Email enviado quando registros são quarentenados
- [ ] Email enviado quando pipeline falha por HALT
- [ ] Mensagem do alerta inclui: quantos registros, quais regras, % de quarentena
- [ ] Se taxa > 5%, alerta especial de WARNING é enviado
- [ ] Step Function notifica via SNS quando pipeline falha (estado Fail → SNS)

## Dicas

- Lembre de confirmar a subscription do email (chegará email de confirmação da AWS)
- Para testar, rode o Job com o `claim-data-dirty.csv`
- O SNS também pode publicar para Slack, Teams via Lambda (futuro)

---

# Sub-desafio 2.4 — Tabela de Quarentena no Athena

## Objetivo

Tornar os dados quarentenados consultáveis via SQL para que a CFO e o time de dados possam analisar o que foi rejeitado, por quê, e quando.

## Pré-requisito

Sub-desafio 2.2 concluído (dados quarentenados no S3).

## O que fazer

1. **Registrar tabela de quarentena no Glue Catalog**:
   - Database: `syntheticgeneraldata_cleanse` (mesmo database)
   - Tabela: `claims_quarantine`
   - Apontando para: `s3://bucket/quarantine/SyntheticGeneralData/ClaimData/`

2. **Schema da tabela** (inclui colunas originais + metadados):
   ```
   claim_id              STRING
   policy_number         STRING
   accident_date         STRING    ← mantém como string (pode ser inválido)
   incurred_amount       STRING    ← mantém como string (pode ser inválido)
   claim_status          STRING
   claim_type            STRING
   _quarantine_reason    STRING
   _quarantine_timestamp STRING
   _quarantine_source    STRING
   _quarantine_rule_id   STRING
   ```
   > Nota: Campos ficam como STRING na quarentena porque os valores podem ser inválidos para tipos reais.

3. **Queries úteis para o negócio**:
   ```sql
   -- Quantos registros foram quarentenados por regra?
   SELECT _quarantine_rule_id, _quarantine_reason, COUNT(*) as qty
   FROM syntheticgeneraldata_cleanse.claims_quarantine
   GROUP BY _quarantine_rule_id, _quarantine_reason
   ORDER BY qty DESC;
   
   -- Últimos registros quarentenados
   SELECT * FROM syntheticgeneraldata_cleanse.claims_quarantine
   ORDER BY _quarantine_timestamp DESC
   LIMIT 20;
   
   -- Taxa de quarentena por período
   SELECT 
       date_format(from_iso8601_timestamp(_quarantine_timestamp), '%Y-%m') as month,
       COUNT(*) as quarantined
   FROM syntheticgeneraldata_cleanse.claims_quarantine
   GROUP BY 1;
   ```

4. **Registrar via Crawler ou manualmente** no Console.

## Critérios de Aceite

- [ ] Tabela `claims_quarantine` registrada no Glue Catalog
- [ ] `SELECT * FROM claims_quarantine` retorna dados no Athena
- [ ] É possível filtrar por `_quarantine_rule_id` (ex: `WHERE _quarantine_rule_id = 'R1'`)
- [ ] Patricia (CFO) pode ver O QUE foi rejeitado e POR QUÊ
- [ ] Campos mantidos como STRING (não falham por tipo inválido)
- [ ] Query de contagem por regra funciona corretamente

---

# Sub-desafio 2.5 — Métricas e Evidência de Correção

## Objetivo

Demonstrar com evidências que a camada de qualidade corrige o problema reportado pela CFO: Loss Ratio ANTES (com lixo) vs DEPOIS (só dados limpos).

## Pré-requisito

Todos os sub-desafios anteriores (2.1 a 2.4) concluídos.

## O que fazer

1. **Executar o pipeline com dados sujos** (`claim-data-dirty.csv`):
   - Upload dos dados sujos no bucket collect
   - Executar a Step Function
   - Verificar: dados bons no cleanse, dados ruins na quarentena

2. **Calcular Loss Ratio COM dados sujos** (simulação do erro da Patricia):
   ```sql
   -- Simula o que aconteceria SEM qualidade (todos os registros)
   -- Use os dados brutos ou recalcule incluindo os quarentenados
   ```

3. **Calcular Loss Ratio SEM dados sujos** (com qualidade):
   ```sql
   -- O que o pipeline entrega AGORA (só dados limpos)
   SELECT 
       p.line_of_business,
       SUM(p.earned_premium) as total_earned_premium,
       SUM(c.incurred_amount) as total_incurred,
       ROUND(SUM(c.incurred_amount) / NULLIF(SUM(p.earned_premium), 0) * 100, 2) as loss_ratio_pct
   FROM syntheticgeneraldata_cleanse.policydata p
   LEFT JOIN syntheticgeneraldata_cleanse.claimdata c 
       ON p.policy_number = c.policy_number
   GROUP BY p.line_of_business;
   ```

4. **Documentar a comparação**:

   | Métrica | Sem Qualidade (antes) | Com Qualidade (agora) | Diferença |
   |---|---|---|---|
   | Loss Ratio Auto | ~142% (inflado) | ~89% (real) | -53 p.p. |
   | Registros totais | 15 | 10 | 5 quarentenados |
   | Decisão errada | Sim (reajuste 8%) | Não | R$ 4,2M economizados |

5. **Gerar resumo de execução** (print/screenshot ou query):
   ```sql
   -- Dashboard resumo
   SELECT 
       'Total processados' as metric, COUNT(*) as value FROM claimdata_raw
   UNION ALL
   SELECT 'Quarentenados', COUNT(*) FROM claims_quarantine
   UNION ALL  
   SELECT 'Aprovados', COUNT(*) FROM claimdata;
   ```

## Critérios de Aceite

- [ ] Pipeline executado com dados sujos sem falha catastrófica
- [ ] 5 registros ruins quarentenados, 10 bons no cleanse
- [ ] Loss Ratio calculado corretamente COM APENAS dados limpos
- [ ] Comparação documentada: antes vs depois
- [ ] É evidente que o erro da Patricia (R$ 4,2M) não se repetiria
- [ ] Alerta SNS recebido durante o processamento dos dados sujos

---

## O que um Sênior Faria Diferente (aplicável a todo o Sprint 2)

1. **Definiria SLAs de qualidade com o negócio** — Não só "tem regra", mas "a taxa de quarentena aceitável é X%". Se passar de X%, escala automaticamente.

2. **Criaria um dashboard de data quality** — CloudWatch Dashboard mostrando: % de registros quarentenados por dia, regras que mais falham, tendência ao longo do tempo.

3. **Implementaria dead-letter queue** — Registros quarentenados 3+ vezes vão para revisão humana. Os demais são investigados e corrigidos na fonte.

4. **Separaria regras de negócio de regras técnicas** — "Data inválida" é técnica (bug na extração). "Loss Ratio > 200%" é negócio (pode ser real). Tratamentos diferentes.

5. **Pensaria em data contracts** — Definiria com o time que opera o Guidewire/Duck Creek QUAL é o formato esperado. Se a fonte mudar sem avisar, o pipeline detecta.

6. **Versionaria as regras** — Regras de DQ como arquivo JSON versionado no Git. Histórico de quando mudaram e por quê.

---

## Referências Úteis

- [AWS Glue Data Quality](https://docs.aws.amazon.com/glue/latest/dg/glue-data-quality.html)
- [DQDL Reference](https://docs.aws.amazon.com/glue/latest/dg/dqdl.html)
- [Amazon SNS - Getting Started](https://docs.aws.amazon.com/sns/latest/dg/sns-getting-started.html)
- [CloudWatch Alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)

---

## Entregáveis do Sprint 2 Completo

1. **Pipeline evoluído** — Sprint 1 + camada de qualidade funcionando
2. **Tabela de quarentena** — Consultável via Athena, com motivo da rejeição
3. **Alertas configurados** — Evidência de que notificação funciona (email recebido)
4. **Documento de regras** — Quais regras, por que, qual o threshold
5. **Evidência de correção** — Loss Ratio ANTES (com dados sujos) vs DEPOIS (só dados limpos)

---

*"Me prova que o número está certo." — Patricia Moraes, CFO*

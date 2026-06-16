# Desafio 01 — O Regulador Bateu na Porta

## Sprint 1 | Maturidade: Console AWS (Manual) | Prazo simulado: 5 dias úteis

---

## Contexto de Negócio

### E-mail recebido segunda-feira, 8h47

```
De: Ricardo Tanaka <ricardo.tanaka@seguratudo.com.br>
Para: equipe-consultoria@consultoria.com
CC: marcos.vilela@seguratudo.com.br
Assunto: URGENTE — Demanda SUSEP - Sinistralidade por Ramo
Data: Segunda-feira, 08:47

Pessoal,

Recebemos ontem à noite um ofício da SUSEP solicitando o índice de 
sinistralidade (Loss Ratio) consolidado por ramo de negócio (Auto, 
Residencial, Empresarial) referente aos últimos 12 meses.

Prazo de resposta: 5 dias úteis.

Na última vez que a SUSEP pediu algo assim, levamos 18 dias e recebemos 
notificação formal. Não podemos repetir isso.

O problema é que os dados de apólices estão no Guidewire e os sinistros 
no Duck Creek. Hoje, essa consolidação é feita manualmente no Excel pela 
equipe da Ana (analista de dados). Ela está de férias e ninguém mais 
sabe reproduzir o processo.

Preciso que vocês construam algo que nos permita responder essa pergunta 
— e qualquer outra similar — em menos de 1 hora. Não me importa se é 
bonito. Precisa funcionar.

Os DBAs já extraíram os dados dos dois sistemas e estão nos arquivos 
que enviamos (policy-data.csv e claim-data.csv). O lookup de códigos 
está no lookup-data.json.

Marcos (CTO) está ciente e autorizou o uso do ambiente AWS sandbox que 
vocês configuraram no onboarding.

Conto com vocês.

Ricardo Tanaka
Head de Dados — SeguraTudo Seguros
```

---

## O Problema

A SeguraTudo precisa calcular o **Loss Ratio por ramo de negócio** e não consegue porque:
1. Os dados estão em sistemas diferentes (CSV separados)
2. A consolidação é manual e depende de uma pessoa
3. Não há infraestrutura para cruzar dados automaticamente
4. O formato dos dados é inconsistente entre fontes

**Loss Ratio = Sinistros Incorridos ÷ Prêmio Ganho × 100**

---

## Estrutura dos Sub-desafios

Este desafio está dividido em **5 entregas incrementais**. Cada uma constrói sobre a anterior.

```
1.1  Infraestrutura S3 + Upload           → Buckets + dados brutos no lugar
1.2  Glue Job de Transformação             → ETL funcional (CSV → Parquet)
1.3  Catálogo + Athena                     → Dados consultáveis via SQL
1.4  Step Functions (Orquestração Simples) → Pipeline automatizada
1.5  Resultado Final (Loss Ratio)          → Query que responde à SUSEP
```

---

# Sub-desafio 1.1 — Infraestrutura S3 e Ingestão de Dados

## Objetivo

Criar a fundação do Data Lake: buckets S3 organizados por camada e fazer o upload dos dados brutos.

## O que fazer

1. Criar 3 buckets S3 seguindo o padrão de nomenclatura:
   - `{env}-insurancelake-{account_id}-{region}-collect` — Dados brutos (CSV)
   - `{env}-insurancelake-{account_id}-{region}-cleanse` — Dados transformados (Parquet)
   - `{env}-insurancelake-{account_id}-{region}-consume` — Dados prontos para análise

2. Configurar cada bucket com:
   - Block public access habilitado
   - Versionamento habilitado
   - Encryption at rest (SSE-S3)

3. Criar estrutura de pastas no bucket collect:
   ```
   collect/
   └── SyntheticGeneralData/
       ├── PolicyData/
       │   └── policy-data.csv
       └── ClaimData/
           └── claim-data.csv
   ```

4. Fazer upload dos arquivos `sample-data/policy-data.csv` e `sample-data/claim-data.csv`

## Critérios de Aceite

- [ ] 3 buckets criados com nomenclatura padronizada
- [ ] Block public access habilitado em todos
- [ ] Versionamento ativo em todos
- [ ] Encryption at rest configurada
- [ ] Dados CSV no bucket collect com estrutura de pastas correta
- [ ] Consegue visualizar o conteúdo dos arquivos via Console S3

## Dicas

- Faça via Console AWS (objetivo é aprender o serviço)
- Anote cada configuração que fizer — você vai precisar no Sprint 3 (Terraform)
- O naming convention importa: vai facilitar automação depois

---

# Sub-desafio 1.2 — Glue Job de Transformação (ETL)

## Objetivo

Criar um Glue Job que leia os CSVs do bucket collect, transforme os dados e salve como Parquet no bucket cleanse.

## Pré-requisito

Sub-desafio 1.1 concluído (buckets criados, dados no collect).

## O que fazer

1. **Criar IAM Role para o Glue** com permissões:
   - Leitura no bucket collect
   - Escrita no bucket cleanse
   - Acesso ao Glue Data Catalog
   - Escrita em CloudWatch Logs

2. **Criar Glue Job** (tipo: Spark, linguagem: Python):
   - Nome sugerido: `{env}-insurancelake-etl-collect-to-cleanse`
   - Worker type: G.1X (mínimo para custo)
   - Number of workers: 2
   - Glue version: 4.0

3. **Lógica do Job** — Transformar `policy-data.csv`:
   - Renomear colunas para snake_case (`PolicyNumber` → `policy_number`)
   - Converter `EffectiveDate` e `ExpirationDate` de `MM/DD/YYYY` para tipo DATE
   - Converter `WrittenPremiumAmount` e `EarnedPremium` para DECIMAL
   - Manter todas as colunas

4. **Lógica do Job** — Transformar `claim-data.csv`:
   - Renomear colunas para snake_case
   - Renomear `AccidentYearTotalIncurredAmount` → `incurred_amount`
   - Converter `AccidentDate` para tipo DATE
   - Converter `incurred_amount` para DECIMAL

5. **Salvar output** como Parquet no bucket cleanse:
   ```
   cleanse/
   └── SyntheticGeneralData/
       ├── PolicyData/
       │   └── *.parquet
       └── ClaimData/
           └── *.parquet
   ```

## Critérios de Aceite

- [ ] IAM Role criada com least privilege (só o necessário)
- [ ] Glue Job criado e configurado corretamente
- [ ] Job executa sem erros (status: SUCCEEDED no Console)
- [ ] Arquivos Parquet gerados no bucket cleanse
- [ ] Colunas em snake_case nos Parquet
- [ ] Campos de data convertidos corretamente (não são mais string)
- [ ] Campos monetários são numéricos (não string)

## Referência de código (estrutura base)

```python
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from pyspark.sql import functions as F
from pyspark.sql.types import DateType, DecimalType

# Inicialização
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session

# TODO: Ler CSVs do S3, transformar, salvar como Parquet
# Seu código aqui...
```

## Dicas

- Teste primeiro com um único arquivo (policy) antes de adicionar claim
- Use o CloudWatch Logs para debugar erros
- O Glue Job demora ~1 minuto para iniciar (cold start). Isso é normal.
- Se o Job falhar, verifique: IAM Role tem as permissões? Path do S3 está correto?

---

# Sub-desafio 1.3 — Glue Data Catalog + Athena

## Objetivo

Registrar os dados transformados no Glue Data Catalog para que possam ser consultados via Amazon Athena com SQL.

## Pré-requisito

Sub-desafio 1.2 concluído (Parquets no bucket cleanse).

## O que fazer

1. **Criar Database no Glue Data Catalog**:
   - Nome: `syntheticgeneraldata_cleanse`

2. **Criar Tabelas no Catalog** (opção A: Crawler / opção B: manual):
   
   **Opção A — Glue Crawler (recomendado para aprender):**
   - Criar Crawler apontando para `s3://cleanse-bucket/SyntheticGeneralData/PolicyData/`
   - Criar Crawler apontando para `s3://cleanse-bucket/SyntheticGeneralData/ClaimData/`
   - Executar ambos

   **Opção B — Criação manual de tabelas:**
   - Definir schema manualmente no Console do Glue Catalog

3. **Configurar Athena Workgroup**:
   - Criar workgroup: `insurancelake`
   - Configurar output location: `s3://{consume-bucket}/athena-results/`

4. **Testar queries no Athena**:
   ```sql
   -- Verificar apólices
   SELECT * FROM syntheticgeneraldata_cleanse.policydata LIMIT 10;
   
   -- Verificar sinistros
   SELECT * FROM syntheticgeneraldata_cleanse.claimdata LIMIT 10;
   
   -- Verificar tipos (datas devem ser DATE, valores devem ser DECIMAL)
   DESCRIBE syntheticgeneraldata_cleanse.policydata;
   ```

## Critérios de Aceite

- [ ] Database criado no Glue Catalog
- [ ] Tabela `policydata` registrada com schema correto
- [ ] Tabela `claimdata` registrada com schema correto
- [ ] Athena Workgroup criado com output configurado
- [ ] `SELECT *` retorna dados de apólices no Athena
- [ ] `SELECT *` retorna dados de sinistros no Athena
- [ ] `DESCRIBE` mostra campos DATE como `date` (não `string`)
- [ ] `DESCRIBE` mostra campos monetários como `double` ou `decimal`

## Dicas

- Crawler é mais prático, mas pode inferir tipos incorretamente. Verifique.
- Se Athena reclamar de "HIVE_METASTORE_ERROR", o schema está inconsistente com os dados reais.
- Athena cobra por quantidade de dados escaneados. Parquet reduz muito esse custo vs CSV.

---

# Sub-desafio 1.4 — Orquestração com Step Functions

## Objetivo

Criar uma Step Function simples que orquestre a execução do pipeline: primeiro transforma, depois atualiza o catálogo. Isso garante que as etapas executam na ordem correta e que falhas são detectadas.

## Pré-requisito

Sub-desafios 1.2 e 1.3 concluídos.

## O que fazer

1. **Criar IAM Role para Step Functions** com permissões:
   - Iniciar Glue Jobs
   - Iniciar Glue Crawlers
   - CloudWatch Logs

2. **Criar State Machine** com o fluxo:

   ```
   ┌─────────────────┐
   │  Start           │
   └────────┬─────────┘
            ▼
   ┌─────────────────┐
   │  Run Glue Job    │ ← Executa o ETL (collect → cleanse)
   │  (collect→cleanse)│
   └────────┬─────────┘
            ▼
   ┌─────────────────┐
   │  Aguardar Job   │ ← Sync: espera o Job terminar
   │  (Wait/GetStatus)│
   └────────┬─────────┘
            ▼
       ┌────┴────┐
       │ Sucesso?│
       └────┬────┘
        Sim │        Não
            ▼          ▼
   ┌──────────────┐  ┌──────────────┐
   │ Run Crawler   │  │   FAIL       │
   │ (atualiza     │  │              │
   │  catálogo)    │  └──────────────┘
   └──────┬────────┘
          ▼
   ┌──────────────┐
   │   SUCCESS     │
   └──────────────┘
   ```

3. **Definição ASL (Amazon States Language)**:
   - Use o tipo `Task` com integração direta ao Glue (`arn:aws:states:::glue:startJobRun.sync`)
   - Adicione tratamento de erro: se o Job falhar, a Step Function vai para estado "Fail"

4. **Testar a execução**:
   - Iniciar manualmente a State Machine
   - Verificar que o Job é executado
   - Verificar que o Crawler roda depois
   - Verificar que os dados estão atualizados no Athena

## Critérios de Aceite

- [ ] IAM Role criada para Step Functions
- [ ] State Machine criada com definição ASL válida
- [ ] Execução manual completa sem erros (status: SUCCEEDED)
- [ ] Glue Job é executado pela Step Function (não manualmente)
- [ ] Crawler é executado após o Job (na sequência correta)
- [ ] Se o Job falhar, a Step Function falha (sem ficar presa)
- [ ] Dados consultáveis no Athena após execução da Step Function

## Referência ASL (estrutura base)

```json
{
  "Comment": "InsuranceLake ETL Pipeline - Collect to Cleanse",
  "StartAt": "RunGlueJob",
  "States": {
    "RunGlueJob": {
      "Type": "Task",
      "Resource": "arn:aws:states:::glue:startJobRun.sync",
      "Parameters": {
        "JobName": "dev-insurancelake-etl-collect-to-cleanse"
      },
      "Next": "RunCrawler",
      "Catch": [{
        "ErrorEquals": ["States.ALL"],
        "Next": "PipelineFailed"
      }]
    },
    "RunCrawler": {
      "Type": "Task",
      "Resource": "arn:aws:states:::aws-sdk:glue:startCrawler",
      "Parameters": {
        "Name": "dev-insurancelake-crawler"
      },
      "Next": "PipelineSucceeded",
      "Catch": [{
        "ErrorEquals": ["States.ALL"],
        "Next": "PipelineFailed"
      }]
    },
    "PipelineSucceeded": {
      "Type": "Succeed"
    },
    "PipelineFailed": {
      "Type": "Fail",
      "Cause": "ETL pipeline failed",
      "Error": "PipelineError"
    }
  }
}
```

## Dicas

- Use `.sync` na integração com Glue para que a Step Function espere o Job terminar
- Sem `.sync`, ela dispara o Job e segue imediatamente (errado para este caso)
- Teste primeiro disparando só o Glue Job. Depois adicione o Crawler.
- O Console da Step Functions tem um editor visual que ajuda a montar o fluxo

---

# Sub-desafio 1.5 — Resultado Final: Loss Ratio por Ramo

## Objetivo

Criar a query SQL que responde à demanda da SUSEP: Loss Ratio por ramo de negócio. Enriquecer os dados com lookups e materializar o resultado na camada consume.

## Pré-requisito

Sub-desafios 1.1 a 1.4 concluídos (pipeline funcionando end-to-end).

## O que fazer

1. **Enriquecer dados com lookups** (adicionar no Glue Job ou criar Job separado):
   - Mapear `State` (sigla → nome completo) usando `lookup-data.json`
   - Mapear `LineOfBusiness` (código → nome em português)
   - Mapear `ClaimStatus` (código → descrição em português)
   
   > Nota: Pode usar DynamoDB para lookups (pattern do InsuranceLake) ou simplesmente carregar o JSON no Job.

2. **Criar view ou tabela materializada** na camada consume:
   
   ```sql
   -- Query de Loss Ratio por Ramo
   SELECT 
       p.line_of_business,
       COUNT(DISTINCT p.policy_number) as total_policies,
       SUM(p.earned_premium) as total_earned_premium,
       SUM(c.incurred_amount) as total_incurred,
       ROUND(SUM(c.incurred_amount) / NULLIF(SUM(p.earned_premium), 0) * 100, 2) as loss_ratio_pct
   FROM syntheticgeneraldata_cleanse.policydata p
   LEFT JOIN syntheticgeneraldata_cleanse.claimdata c 
       ON p.policy_number = c.policy_number
   GROUP BY p.line_of_business
   ORDER BY loss_ratio_pct DESC;
   ```

3. **Validar o resultado** — Calcular manualmente (Excel/Python) e comparar:

   | line_of_business | total_earned_premium | total_incurred | loss_ratio_pct |
   |---|---|---|---|
   | Auto | ~25,041.66 | ~39,000.00 | ~155.7% |
   | Home | ~21,766.67 | ~52,200.00 | ~239.8% |
   | Business | ~38,500.00 | ~95,000.00 | ~246.8% |
   
   *(Valores aproximados — confirme com seus dados transformados)*

4. **Salvar resultado** no bucket consume como Parquet ou criar CTAS:
   ```sql
   CREATE TABLE syntheticgeneraldata_consume.loss_ratio_by_lob AS
   SELECT ...
   ```

## Critérios de Aceite

- [ ] Dados enriquecidos com nomes legíveis (não só códigos)
- [ ] Query de Loss Ratio executa no Athena sem erros
- [ ] Loss Ratio calculado corretamente (validado contra cálculo manual)
- [ ] Resultado materializado na camada consume (Parquet ou CTAS)
- [ ] Database `syntheticgeneraldata_consume` criado no Catalog
- [ ] Ricardo Tanaka pode abrir o Athena e rodar a query em < 1 minuto
- [ ] Resposta completa para a SUSEP: sinistralidade por ramo, com valores e percentuais

## O que um Sênior Faria Diferente (aplicável a todo o Sprint 1)

1. **Documentaria cada passo** — Criaria um runbook com screenshots ou anotações de cada configuração manual, sabendo que isso virará Terraform depois.

2. **Pensaria no naming convention desde o início** — Nomes de buckets, databases e tabelas seguiriam um padrão (`{projeto}-{camada}-{ambiente}`) que escala.

3. **Separaria responsabilidades** — Um Glue Job por transformação (não um monolito que faz tudo). Collect→Cleanse é um job. Cleanse→Consume é outro.

4. **Consideraria schema evolution** — E se amanhã vierem novos campos no CSV? O pipeline quebra ou se adapta?

5. **Já pensaria em particionamento** — Dados particionados por `year/month` para queries eficientes quando o volume crescer.

6. **Validaria os números** — Cross-check manual: calcular o Loss Ratio no Excel e comparar com o resultado do Athena. Garantir que bate antes de entregar.

---

## Referências Úteis

- [AWS Glue Getting Started](https://docs.aws.amazon.com/glue/latest/dg/getting-started.html)
- [Amazon Athena - Getting Started](https://docs.aws.amazon.com/athena/latest/ug/getting-started.html)
- [PySpark DataFrame API](https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/)
- [AWS Step Functions Developer Guide](https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html)
- [AWS InsuranceLake - Data Pipeline](https://catalog.workshops.aws/workshops/0a85653e-07e9-41a8-960a-2d1bb592331b)

---

## Entregáveis do Sprint 1 Completo

Ao concluir todos os sub-desafios (1.1 a 1.5), você deve ter:

1. **Infraestrutura S3** — 3 buckets com dados organizados por camada
2. **Glue Job funcional** — ETL que transforma CSV → Parquet com tipagem correta
3. **Catálogo de dados** — Tabelas registradas no Glue Data Catalog
4. **Orquestração** — Step Function que executa o pipeline de ponta a ponta
5. **Query funcional** — Loss Ratio por ramo consultável via Athena
6. **Documento de configuração** — Tudo que foi criado, onde, com quais configs (insumo para Sprint 3)

---

*"Não precisa ser bonito. Precisa funcionar e estar certo." — Ricardo Tanaka*

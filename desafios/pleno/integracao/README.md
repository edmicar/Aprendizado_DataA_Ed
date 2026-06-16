# Integração — Visão 360° do Cliente

## "Não me mostrem 5 pipelines separados. Me mostrem UM Data Lake."

---

## A Reunião com o Board

Quinta-feira, 16h. Sala de reunião do 12º andar — onde só sobe quem é convidado. O board da SeguraTudo está sentado ao redor da mesa: CEO, CFO, CTO, diretor comercial, diretor de operações. Marcos (CTO) abriu a reunião:

> "Pessoal, investimos 16 semanas e 5 engenheiros neste projeto de Data Lake. Hoje é a demo final. O que eu quero ver NÃO é 5 pipelines rodando em paralelo. Isso qualquer um faz. O que eu quero ver é a INTEGRAÇÃO — perguntas que NENHUM sistema individual consegue responder."

Patricia (CFO) complementa:

> "Eu tenho 3 perguntas. Se vocês responderem as 3 em menos de 1 minuto cada, o projeto se paga:"
>
> 1. Qual o Loss Ratio REAL, excluindo sinistros em investigação de fraude?
> 2. Segurados inadimplentes fazem mais sinistros que adimplentes?
> 3. Qual canal de venda gera clientes mais rentáveis no longo prazo?

O CEO acrescenta:

> "E eu quero uma lista: os 10 clientes de maior risco. Combinando tudo — sinistralidade, inadimplência, fraude. Quem são eles?"

---

## O Desafio

Cada engenheiro entregou seu domínio isolado. Agora, é hora de **cruzar**. As tabelas no Athena são:

| Database | Tabela | Trilha | Chave |
|---|---|---|---|
| `syntheticgeneraldata_cleanse` | `claimdata` | A | `claim_id`, `policy_number` |
| `syntheticgeneraldata_cleanse` | `policydata` | B | `policy_number` |
| `syntheticgeneraldata_cleanse` | `billingdata` | C | `billing_id`, `policy_number` |
| `syntheticgeneraldata_cleanse` | `proposaldata` | D | `proposal_id` |
| `syntheticgeneraldata_cleanse` | `frauddata` | E | `assessment_id`, `claim_id`, `policy_number` |

**Chave mestra:** `policy_number` conecta tudo. `claim_id` conecta sinistros com fraude.

---

## Análise 1 — Loss Ratio Ajustado por Fraude

### Pergunta de negócio
> "O Loss Ratio inclui sinistros que provavelmente são fraude. Se eu excluir os que estão em investigação (score ≥ 0.6), qual é o número real?"

### Lógica

```
Loss Ratio BRUTO = Todos os sinistros ÷ Prêmio Ganho
Loss Ratio AJUSTADO = Sinistros sem fraude alta ÷ Prêmio Ganho
Impacto da Fraude = BRUTO - AJUSTADO
```

### Resultado Esperado (com sample-data)

| Métrica | Valor |
|---|---|
| Prêmio Ganho Total (Trilha B) | R$ 79.308,33 |
| Sinistros Totais (Trilha A) | R$ 186.200,00 |
| **Loss Ratio BRUTO** | **234,8%** |
| Sinistros excluindo High+Critical (Trilha E) | R$ 161.200,00 |
| **Loss Ratio AJUSTADO** | **203,3%** |
| **Impacto da Fraude** | **31,5 p.p.** |
| Valor em investigação | R$ 25.000,00 |

**Detalhe por ramo:**

| line_of_business | loss_ratio_bruto | loss_ratio_ajustado | diferenca |
|---|---|---|---|
| Auto | 142,5% | 123,2% | -19,4 p.p. |
| Home | 239,8% | 239,8% | 0 p.p. |
| Business | 246,8% | 207,8% | -39,0 p.p. |

**Interpretação para o board:** "O Loss Ratio de Business parece 247%, mas se excluirmos os 2 sinistros em investigação de fraude, cai para 208%. Ainda é alto, mas a decisão de pricing muda — não precisa de um reajuste tão agressivo."

### Claims excluídos (em investigação)

| claim_id | policy_number | incurred | fraud_score | indicators |
|---|---|---|---|---|
| CLM-003 | POL-2024-002 | R$ 12.000 | 0.85 | total_loss_new_policy |
| CLM-002 | POL-2024-001 | R$ 3.200 | 0.72 | multiple_claims |
| CLM-008 | POL-2024-007 | R$ 9.800 | 0.65 | new_policy_quick_claim |

---

## Análise 2 — Inadimplência vs Sinistralidade

### Pergunta de negócio
> "Segurados que param de pagar fazem mais sinistro? Se sim, é anti-seleção (param de pagar PORQUE já sabem que vão acionar) ou coincidência?"

### Lógica

```
1. Classificar cada apólice: Adimplente (0 parcelas overdue) vs Inadimplente (1+ overdue)
2. Contar sinistros por grupo
3. Comparar frequência e valor médio
```

### Resultado Esperado

| payment_status | policies | total_claims | claims_per_policy | avg_claim_amount |
|---|---|---|---|---|
| Adimplente | 6 | 4 | 0,67 | R$ 24.050 |
| Inadimplente | 4 | 6 | 1,50 | R$ 17.083 |

**Interpretação:** Inadimplentes fazem **2,2x mais sinistros** que adimplentes (1,50 vs 0,67 por apólice). E trazem 6 dos 10 sinistros totais. Isso sugere **anti-seleção**: o segurado que para de pagar SABE que vai acionar.

**Apólices inadimplentes com sinistro:**

| policy_number | overdue_parcelas | claims | total_incurred | lob |
|---|---|---|---|---|
| POL-2024-001 | 1 | 2 | R$ 11.700 | Auto |
| POL-2024-002 | 2 | 1 | R$ 12.000 | Auto |
| POL-2024-005 | 1 | 2 | R$ 43.000 | Business |
| POL-2024-008 | 1 | 1 | R$ 52.000 | Business |

**Recomendação para Patricia:** Política de cancelamento mais agressiva para inadimplentes com sinistro aberto. Se tem 1 parcela overdue E 1 claim aberto, escalar para investigação (combinar com Trilha E).

---

## Análise 3 — Funil Completo por Canal

### Pergunta de negócio
> "Qual canal gera clientes mais RENTÁVEIS? Não me interessa só conversão — quero saber quem paga em dia, quem não faz sinistro, quem não frauda."

### Lógica

```
Proposta (Trilha D) → Apólice (Trilha B) → Billing (Trilha C) → Claims (Trilha A) → Fraud (Trilha E)

Para cada canal:
- Taxa de conversão (D)
- Ticket médio das apólices convertidas (B)
- Taxa de inadimplência dos convertidos (C)
- Frequência de sinistros (A)
- Score médio de fraude (E)
```

### Resultado Esperado

| channel | proposals | converted | conv_rate | avg_premium | overdue_rate | claims_rate | avg_fraud_score |
|---|---|---|---|---|---|---|---|
| Direct | 6 | 4 | 66,7% | R$ 18.500 | 8,3% | 0,75 | 0,38 |
| Broker | 6 | 4 | 66,7% | R$ 13.075 | 15,2% | 0,50 | 0,16 |
| Digital | 5 | 2 | 40,0% | R$ 11.500 | 0,0% | 1,00 | 0,49 |
| Partnership | 3 | 2 | 66,7% | R$ 28.500 | 5,6% | 1,00 | 0,43 |

**Interpretação:**
- **Broker** converte bem (66,7%) e tem o menor fraud score (0,16), mas a inadimplência é a mais alta (15,2%). Clientes de corretor pagam menos pontualmente.
- **Digital** converte menos (40%), mas inadimplência zero e ticket razoável. Porém, fraud score mais alto (0,49) — pode indicar que fraudadores preferem o canal sem intermediário humano.
- **Direct** é o mais equilibrado: boa conversão, pouca inadimplência, ticket alto.

**Para o diretor comercial:** "Não mate o canal Digital. A conversão é baixa, mas quem converte paga em dia. O problema é fraude — invista em verificação de identidade no Digital."

---

## Análise 4 — Top 10 Clientes de Maior Risco

### Pergunta de negócio
> "Quero uma lista. Os 10 clientes mais perigosos para a empresa. Combinando TUDO."

### Lógica — Risk Score Composto

```
Risk Score = (Loss Ratio Individual × 0.30)
           + (Inadimplência Rate × 0.25)
           + (Fraud Score Máximo × 0.30)
           + (Qtd Claims × 0.15)

Normalizado entre 0 e 1.
```

### Resultado Esperado

| # | policy_number | insured_name | lob | risk_score | motivos |
|---|---|---|---|---|---|
| 1 | POL-2024-002 | Maria Santos | Auto | 0.87 | Loss 242%, 2 parcelas overdue, fraud 0.85, total loss |
| 2 | POL-2024-001 | João Silva | Auto | 0.74 | 2 claims em 6 meses, 1 overdue, fraud 0.72 |
| 3 | POL-2024-008 | Empresa ABC | Business | 0.68 | Claim R$52k, 1 overdue, BI sem comprovar |
| 4 | POL-2024-007 | Lucia Mendes | Auto | 0.62 | Apólice nova + claim rápido, oficina flagged |
| 5 | POL-2024-005 | Tech Solutions | Business | 0.55 | 2 claims, 1 overdue, valores altos |
| 6 | POL-2024-003 | Carlos Oliveira | Home | 0.32 | 1 claim alto (incêndio), mas tudo limpo |
| 7 | POL-2024-004 | Ana Costa | Auto | 0.18 | 1 claim pequeno, adimplente, score baixo |
| 8 | POL-2024-010 | Fernanda Souza | Home | 0.12 | 1 claim, adimplente, cleared |
| 9 | POL-2024-006 | Pedro Ferreira | Home | 0.05 | Sem claim, adimplente |
| 10 | POL-2024-009 | Roberto Lima | Auto | 0.03 | Sem claim, adimplente, novo |

**Para o CEO:** "Os 3 primeiros clientes concentram 70% do risco. POL-2024-002 é o mais perigoso — combina tudo: Loss Ratio altíssimo, inadimplência, e fraud score critical. Recomendação: não renovar."

---

## O que PRECISA Funcionar

Para estas 4 análises rodarem, TODAS as trilhas precisam ter entregado:

| Trilha | Tabela | Campos necessários para integração |
|---|---|---|
| A | `claimdata` | `claim_id`, `policy_number`, `incurred_amount`, `claim_status` |
| B | `policydata` | `policy_number`, `earned_premium`, `written_premium`, `line_of_business` |
| C | `billingdata` | `policy_number`, `status`, `amount` |
| D | `proposaldata` | `line_of_business`, `channel`, `status`, `quoted_premium` |
| E | `frauddata` | `claim_id`, `policy_number`, `fraud_score`, `risk_level` |

**Se UMA trilha não entregou, a integração quebra.** Isso é trabalho em equipe real.

---

## Validações Cruzadas (coisas que DEVEM bater)

| Validação | Trilhas | Regra |
|---|---|---|
| Sinistro referencia apólice que existe | A → B | Todo `policy_number` em claims deve existir em policies |
| Billing referencia apólice que existe | C → B | Todo `policy_number` em billing deve existir em policies |
| Fraud referencia claim que existe | E → A | Todo `claim_id` em fraud deve existir em claims |
| Earned ≈ sum das parcelas pagas | B vs C | `earned_premium` ≈ `SUM(amount WHERE status='Paid')` |
| Proposals accepted ≈ policies new | D vs B | Número de aceitas ≈ número de apólices new |

Se alguma validação não bate, ou a qualidade de dados (Sprint 2) não está boa, ou alguém errou uma transformação.

---

## Como Apresentar ao Board

### Formato sugerido

1. **Contexto** (1 min): "A SeguraTudo tinha X problema. Construímos Y."
2. **Demo ao vivo** (5 min): Abrir Athena, rodar as 4 queries, mostrar resultados em tempo real.
3. **Insights** (3 min): O que os dados dizem que nenhum sistema individual dizia.
4. **Próximos passos** (1 min): Streaming, ML, dashboard automatizado.

### Quem apresenta o quê

| Engenheiro | Apresenta |
|---|---|
| B (Apólices) | Abre a demo. Mostra a base. "Esse é o alicerce." |
| A (Sinistros) | Loss Ratio bruto. "Esse é o número que a SUSEP pede." |
| E (Fraudes) | Loss Ratio ajustado. "Esse é o número REAL." |
| C (Billing) | Inadimplência vs sinistralidade. "Esse é o risco oculto." |
| D (Propostas) | Funil por canal. "Essa é a receita futura." |
| Todos | Risk Score top 10. "Essa é a ação imediata." |

---

## Métricas de Sucesso do Projeto

O board vai avaliar:

| Critério | Meta | Como medir |
|---|---|---|
| Tempo de resposta | < 1 minuto | Query no Athena → resultado em segundos |
| Confiabilidade | Zero dados sujos no consume | Sprint 2: quarentena funcional |
| Replicabilidade | < 30 min para criar ambiente | Sprint 3: terraform apply |
| Governança | Audit trail completo | Sprint 4: toda mudança via PR |
| Valor de negócio | Respostas que antes não existiam | Estas 4 análises integradas |

---

## Após a Demo — O que vem depois?

Se o board aprovar (e vai, se as queries rodarem):

1. **Volume real** — Migrar de 10 apólices para 850 mil (usar `generate-sample-data-v2.py --policies 100000`)
2. **Near-real-time** — Kinesis para sinistros chegarem em minutos, não em batch diário
3. **ML** — Modelo de fraude treinado com dados históricos (SageMaker)
4. **Dashboard** — QuickSight para Patricia não precisar abrir o Athena
5. **Data Mesh** — Cada trilha vira um "data product" com SLA e ownership formal

Mas hoje, o objetivo é simples: **mostrar que 5 engenheiros em 16 semanas entregaram algo que a SeguraTudo não conseguiu fazer em 3 anos.**

---

*"Me mostrem algo que nenhum sistema conseguia fazer sozinho. Se fizerem isso, o projeto se paga." — CEO da SeguraTudo Seguros*

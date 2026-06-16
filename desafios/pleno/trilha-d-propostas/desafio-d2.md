# Trilha D — Propostas | Desafio D2: Qualidade de Dados de Proposals

### Sprint 2 | Maturidade: Console + Scripts | Engenheiro: D

---

## Contexto

O comercial está usando os dados de propostas para calcular taxa de conversão por canal. Descobriram que propostas duplicadas (sistema enviou 2x) inflam o denominador e fazem a conversão parecer pior do que é. Além disso, propostas com premium = 0 distorcem o ticket médio.

---

## Dados Sujos para Teste

Adicione ao `proposal-data.csv`:

```csv
PROP-BAD-001,2024-01-10,João Silva,Auto,SP,0.00,Accepted,Direct,AGT-101
PROP-BAD-002,2024-13-45,,Auto,SP,12000.00,Accepted,Direct,AGT-101
PROP-BAD-003,2024-03-15,Carlos,Unknown_LOB,XX,15000.00,Accepted,Unknown,AGT-999
PROP-BAD-004,2024-02-20,Maria Santos,Auto,RJ,5000000.00,Accepted,Direct,AGT-205
PROP-2024-001,2024-01-10,João Silva,Auto,SP,12000.00,Accepted,Direct,AGT-101
,,,,,TOTAL,,,
```

| Registro | Problema |
|---|---|
| PROP-BAD-001 | Prêmio cotado = 0 (cotação sem valor) |
| PROP-BAD-002 | Data impossível + nome do prospect vazio |
| PROP-BAD-003 | LOB desconhecida + Estado inválido + Canal desconhecido |
| PROP-BAD-004 | Prêmio R$ 5M para Auto (absurdo para PF) |
| PROP-2024-001 duplicado | Já existe nos dados bons |
| TOTAL | Totalização |

---

## Regras de Qualidade para Proposals

| # | Regra | Ação | Justificativa |
|---|---|---|---|
| D-R1 | `proposal_date` formato válido | Quarantine | Sem data não calcula funil temporal |
| D-R2 | `quoted_premium` > 0 | Quarantine | Cotação sem valor = teste/lixo |
| D-R3 | `quoted_premium` < 1.000.000 (Auto/Home) ou < 5.000.000 (Business) | Warn | Valores extremos suspeitos |
| D-R4 | `prospect_name` não vazio | Quarantine | Proposta sem nome = registro teste |
| D-R5 | `line_of_business` ∈ lista válida | Quarantine | LOB inválida |
| D-R6 | `channel` ∈ [Direct, Broker, Digital, Partnership] | Quarantine | Canal desconhecido |
| D-R7 | `state_code` ∈ lista válida de UFs | Quarantine | Estado inválido |
| D-R8 | `proposal_id` é único | Quarantine (manter primeiro) | Duplicatas distorcem conversão |

---

## Sub-desafios

### D2.1 — Implementar regras no Glue Job
### D2.2 — Quarentena com metadados
### D2.3 — Alertas SNS para Proposals
### D2.4 — Tabela de quarentena: `proposals_quarantine`
### D2.5 — Evidência: Taxa de conversão antes vs depois
- Conversão ANTES (com duplicatas inflando denominador): ~55%
- Conversão DEPOIS (limpa): ~65% (real)

---

## Critérios de Aceite

- [ ] Cotação com premium 0 quarentenada
- [ ] Duplicatas removidas
- [ ] Taxa de conversão correta após limpeza
- [ ] Prêmio médio por canal correto (sem outliers absurdos)
- [ ] Alerta enviado

---

*"Se os dados dizem que nosso canal Digital converte menos, é verdade ou é lixo?" — Diretor Comercial*

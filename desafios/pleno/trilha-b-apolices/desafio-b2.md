# Trilha B — Apólices | Desafio B2: Qualidade de Dados de Policies

### Sprint 2 | Maturidade: Console + Scripts | Engenheiro: B

---

## Contexto

Os dados de apólices são a base para TODAS as outras trilhas. Se uma apólice tem prêmio errado, o Loss Ratio está errado. Se o ramo está incorreto, toda segmentação falha. Qualidade aqui é crítica.

---

## Dados Sujos para Teste

Adicione ao `policy-data.csv`:

```csv
POL-BAD-001,13/32/2024,01/15/2025,12000.00,6000.00,New,Auto,XX,João Silva
POL-BAD-002,01/15/2024,01/15/2025,-5000.00,6000.00,Renewal,Auto,SP,Maria Santos
POL-BAD-003,01/15/2024,01/10/2024,12000.00,6000.00,New,Unknown_LOB,SP,Carlos
POL-BAD-004,01/15/2024,01/15/2025,12000.00,15000.00,New,Auto,SP,Ana Costa
,,,,,,TOTAL,,,
POL-2024-001,01/15/2024,01/15/2025,12000.00,6000.00,New,Auto,SP,João Silva
```

| Registro | Problema |
|---|---|
| POL-BAD-001 | Data impossível (mês 13, dia 32) + Estado inexistente (XX) |
| POL-BAD-002 | Prêmio negativo |
| POL-BAD-003 | ExpirationDate < EffectiveDate + LOB desconhecida |
| POL-BAD-004 | EarnedPremium > WrittenPremium (impossível contábil) |
| TOTAL | Registro de totalização |
| POL-2024-001 duplicado | Duplicata (já existe nos dados originais) |

---

## Regras de Qualidade Específicas para Policies

| # | Regra | Ação | Justificativa |
|---|---|---|---|
| B-R1 | `effective_date` formato válido | Quarantine | Sem data, sem vigência |
| B-R2 | `expiration_date` > `effective_date` | Quarantine | Vigência invertida = erro |
| B-R3 | `written_premium` > 0 | Quarantine | Prêmio negativo impossível |
| B-R4 | `earned_premium` ≤ `written_premium` | Warn | Pode indicar erro contábil |
| B-R5 | `line_of_business` ∈ [Auto, Home, Business, Life, Health] | Quarantine | LOB desconhecida |
| B-R6 | `state_code` ∈ lista válida de UFs | Quarantine | Estado inexistente |
| B-R7 | `policy_number` é único | Quarantine (manter primeiro) | Duplicatas inflam prêmio |
| B-R8 | Linha não é totalização | Quarantine | Lixo |

---

## Sub-desafios

### B2.1 — Implementar regras no Glue Job
### B2.2 — Quarentena com metadados
### B2.3 — Alertas SNS para Policies
### B2.4 — Tabela de quarentena no Athena: `policies_quarantine`
### B2.5 — Evidência: Prêmio total antes vs depois

---

## Critérios de Aceite

- [ ] Dados bons continuam funcionando
- [ ] Registros com data impossível são quarentenados
- [ ] Duplicatas detectadas e removidas (mantém primeiro)
- [ ] Prêmio total APÓS qualidade = valor correto (sem inflação por lixo)
- [ ] Alerta enviado
- [ ] Tabela `policies_quarantine` consultável

---

*"As apólices são nossa base. Se esse dado estiver errado, tudo desmorona." — Ricardo Tanaka*

# Trilha A — Sinistros | Desafio A2: Qualidade de Dados de Claims

### Sprint 2 | Maturidade: Console + Scripts | Engenheiro: A

---

## Contexto

A Patricia (CFO) descobriu que o Loss Ratio calculado no Sprint 1 estava inflado por dados ruins. Sua missão: garantir que NENHUM sinistro inválido chegue à camada analítica.

---

## Dados Sujos para Teste

Adicione ao `claim-data.csv` os seguintes registros corrompidos:

```csv
CLM-BAD-001,POL-2024-001,0000-00-00,-5000.00,Paid,Collision
CLM-BAD-002,POL-9999-999,2024-03-22,8500.00,Paid,Unknown_Type
CLM-BAD-003,POL-2024-001,2025-12-31,99999999.00,Open,Collision
CLM-BAD-004,,2024-04-15,12000.00,Paid,Theft
,,,TOTAL,,186200.00
```

---

## Regras de Qualidade Específicas para Claims

| # | Regra | Ação | Justificativa |
|---|---|---|---|
| A-R1 | `accident_date` formato válido YYYY-MM-DD | Quarantine | Impossível analisar sem data |
| A-R2 | `accident_date` ≤ hoje | Quarantine | Sinistro futuro impossível |
| A-R3 | `incurred_amount` ≥ 0 | Quarantine | Negativo = erro na extração |
| A-R4 | `incurred_amount` < 10.000.000 | Warn | Pode ser real, mas suspeito |
| A-R5 | `policy_number` não vazio | Halt | Sem apólice = inútil |
| A-R6 | `claim_status` ∈ [Open, Paid, Denied, Closed] | Quarantine | Status desconhecido |
| A-R7 | Linha não é totalização ("TOTAL") | Quarantine | Lixo da extração |
| A-R8 | `claim_id` é único (sem duplicatas) | Quarantine (manter primeiro) | Duplicatas inflam Loss Ratio |

---

## Sub-desafios

### A2.1 — Implementar regras no Glue Job
- Adicionar validações ao Job existente
- Separar df_valid e df_quarantine

### A2.2 — Quarentena com metadados
- Salvar registros rejeitados em `s3://bucket/quarantine/ClaimData/`
- Incluir: `_quarantine_reason`, `_quarantine_timestamp`, `_rule_id`

### A2.3 — Alertas SNS para Claims
- Notificar quando claims são quarentenados
- Alert especial se taxa de quarentena > 5%

### A2.4 — Tabela de quarentena no Athena
- `claims_quarantine` consultável
- Patricia pode ver o que foi rejeitado

### A2.5 — Evidência: Loss Ratio antes vs depois
- Calcular com dados sujos (inflado) vs limpos (correto)
- Documentar a diferença

---

## Critérios de Aceite

- [ ] Dados bons processam normalmente (sem regressão)
- [ ] 5+ registros ruins quarentenados
- [ ] Loss Ratio correto após filtro de qualidade
- [ ] Alerta enviado por email
- [ ] Tabela de quarentena consultável

---

*"Me prova que o número está certo." — Patricia Moraes, CFO*

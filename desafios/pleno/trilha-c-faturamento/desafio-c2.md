# Trilha C — Faturamento | Desafio C2: Qualidade de Dados de Billing

### Sprint 2 | Maturidade: Console + Scripts | Engenheiro: C

---

## Contexto

O financeiro reportou que alguns registros de faturamento estão inconsistentes: parcelas com valores negativos (estornos misturados com cobranças), datas de vencimento no passado marcadas como "Pending", e registros duplicados que inflam a receita projetada.

---

## Dados Sujos para Teste

Adicione ao `billing-data.csv`:

```csv
BILL-BAD-001,POL-2024-001,5,4,2024-05-15,3000.00,Paid,CreditCard
BILL-BAD-002,POL-2024-001,1,4,2024-01-15,-3000.00,Paid,CreditCard
BILL-BAD-003,POL-9999-999,1,4,2024-01-15,5000.00,Paid,BankSlip
BILL-BAD-004,POL-2024-002,1,12,0000-00-00,708.33,Paid,BankSlip
BILL-BAD-005,POL-2024-003,1,1,2024-01-01,25000.00,Pending,PIX
,,,,,TOTAL,,
```

| Registro | Problema |
|---|---|
| BILL-BAD-001 | Parcela 5 de 4 (impossível) |
| BILL-BAD-002 | Valor negativo (estorno misturado) |
| BILL-BAD-003 | Apólice inexistente |
| BILL-BAD-004 | Data inválida 0000-00-00 |
| BILL-BAD-005 | Vencimento no passado mas status "Pending" (deveria ser Overdue) |
| TOTAL | Linha de totalização |

---

## Regras de Qualidade para Billing

| # | Regra | Ação | Justificativa |
|---|---|---|---|
| C-R1 | `due_date` formato válido | Quarantine | Sem data não calcula aging |
| C-R2 | `amount` > 0 | Quarantine | Negativo = estorno (tratar separado) |
| C-R3 | `installment_number` ≤ `total_installments` | Quarantine | Inconsistência lógica |
| C-R4 | `policy_number` não vazio | Halt | Sem apólice = órfão |
| C-R5 | Se `due_date` < hoje e `status` = 'Pending' | Warn + Auto-fix para 'Overdue' | Inconsistência temporal |
| C-R6 | `status` ∈ [Paid, Pending, Overdue, Cancelled] | Quarantine | Status desconhecido |
| C-R7 | Não é totalização | Quarantine | Lixo |
| C-R8 | Combinação `policy_number` + `installment_number` é única | Quarantine | Duplicata |

---

## Sub-desafios

### C2.1 — Implementar regras no Glue Job
- Nota: Regra C-R5 é um "auto-fix" (corrige o status, não quarentena). Documentar a correção.

### C2.2 — Quarentena com metadados

### C2.3 — Alertas SNS para Billing
- Alert especial: se > 10% das parcelas estão inconsistentes → escalation para financeiro

### C2.4 — Tabela de quarentena: `billing_quarantine`

### C2.5 — Evidência: Receita projetada antes vs depois
- Quanto a receita "parecia ser" com dados sujos vs receita real

---

## Critérios de Aceite

- [ ] Parcela 5/4 quarentenada
- [ ] Valor negativo quarentenado
- [ ] Pending com data passada auto-corrigido para Overdue (com log)
- [ ] Duplicatas detectadas
- [ ] Receita projetada correta após qualidade
- [ ] Alerta enviado

---

*"Não posso projetar caixa com dados errados." — Patricia Moraes, CFO*

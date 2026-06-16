# Trilha C — Faturamento (Billing)

## Seu Domínio: "Quem não está pagando?"

---

## O Primeiro Dia

Patricia te chama na sala. Porta fechada. Ela aponta para uma planilha no monitor:

> "Vê essas 50 mil linhas? São parcelas. Boletos, cartões, PIX, débito automático. Tudo misturado. Eu deveria receber R$ 180 milhões este trimestre. Recebi R$ 162 milhões. Os R$ 18 milhões que faltam... estão atrasados? Cancelados? Nunca foram cobrados? Eu NÃO SEI."

Pausa dramática.

> "Pior: a gente só descobre que alguém parou de pagar quando a apólice já cancelou por inadimplência. Aí o cara bate o carro e tenta acionar. Vira processo. Eu perco dinheiro dos dois lados — não recebi o prêmio E pago advogado."

Ela te olha:

> "Eu preciso de um alerta no dia seguinte ao atraso. Não 90 dias depois."

---

## O que é Faturamento de Seguros

Quando alguém compra um seguro de R$ 12.000, raramente paga à vista. O valor é parcelado — geralmente em 4 ou 12 vezes.

| Termo | Significado | No dado |
|---|---|---|
| **Installment** | Uma parcela do pagamento total | Cada linha do CSV |
| **Due Date** | Data de vencimento da parcela | `DueDate` |
| **Status: Paid** | Parcela paga no prazo | `Status` |
| **Status: Pending** | Parcela futura (ainda não venceu) | `Status` |
| **Status: Overdue** | Parcela vencida e NÃO paga | `Status` |
| **Status: Cancelled** | Parcela cancelada (apólice encerrada) | `Status` |
| **Inadimplência** | % de parcelas overdue vs total | Cálculo |

**Regra de negócio crítica:** Se um segurado acumula 3 parcelas overdue, a apólice é cancelada automaticamente. Mas entre a 1ª e a 3ª parcela atrasada, ninguém avisa ninguém. É aí que a Patricia quer o alerta.

---

## Seus Dados

### `sample-data/billing-data.csv` — 32 parcelas

Apólice POL-2024-001 (R$ 12.000 em 4x):
```
BILL-001 | POL-2024-001 | 1/4 | 2024-01-15 | 3.000,00 | Paid    | CreditCard
BILL-002 | POL-2024-001 | 2/4 | 2024-02-15 | 3.000,00 | Paid    | CreditCard
BILL-003 | POL-2024-001 | 3/4 | 2024-03-15 | 3.000,00 | Paid    | CreditCard
BILL-004 | POL-2024-001 | 4/4 | 2024-04-15 | 3.000,00 | Overdue | CreditCard  ← INADIMPLENTE
```

Apólice POL-2024-002 (R$ 8.500 em 12x):
```
BILL-005 | POL-2024-002 | 1/12 | 2024-02-01 | 708,33 | Paid    | BankSlip
...
BILL-008 | POL-2024-002 | 4/12 | 2024-05-01 | 708,33 | Overdue | BankSlip  ← INADIMPLENTE
BILL-009 | POL-2024-002 | 5/12 | 2024-06-01 | 708,33 | Overdue | BankSlip  ← 2ª PARCELA!
```

### Resumo dos dados

| Status | Parcelas | Valor Total |
|---|---|---|
| Paid | 21 | R$ 68.279,67 |
| Overdue | 5 | R$ 15.524,33 |
| Pending | 5 | R$ 16.325,00 |
| Cancelled | 1 | R$ 4.500,00 |

**5 parcelas em atraso** em 3 apólices diferentes. Isso representa quase 15% do faturamento.

---

## Resultados Esperados

### Após Sprint 1 — Inadimplência por método de pagamento

```
| payment_method | parcelas | pagas | overdue | overdue_rate |
|----------------|----------|-------|---------|-------------|
| BankSlip       | 10       | 7     | 3       | 30,0%       |
| DirectDebit    | 7        | 5     | 2       | 28,6%       |
| CreditCard     | 10       | 9     | 1       | 10,0%       |
| PIX            | 5        | 5     | 0       | 0,0%        |
```

**Insight para Patricia:** Boleto tem 3x mais inadimplência que cartão. PIX tem zero. Migrar segurados para débito automático ou PIX reduziria inadimplência significativamente.

### Apólices em risco (2+ parcelas overdue)

```
| policy_number | overdue_count | total_overdue | risk_level |
|---------------|---------------|---------------|------------|
| POL-2024-002  | 2             | R$ 1.416,66   | HIGH       |
| POL-2024-005  | 1             | R$ 3.750,00   | MEDIUM     |
| POL-2024-008  | 1             | R$ 2.666,67   | MEDIUM     |
| POL-2024-001  | 1             | R$ 3.000,00   | MEDIUM     |
```

**POL-2024-002 está com 2 parcelas atrasadas.** Se chegar em 3, cancela automaticamente. É aqui que o alerta deveria ter disparado na 1ª parcela.

---

## Especificidades desta Trilha

### Regras de negócio

1. **Parcela N nunca pode ser maior que Total** — Se `InstallmentNumber` > `TotalInstallments`, é erro na extração.

2. **Se DueDate < hoje e Status = 'Pending'** → deveria ser 'Overdue'. Isso é inconsistência do sistema fonte (SAP não atualiza em real-time).

3. **Amount × TotalInstallments ≈ WrittenPremium da apólice** — Se não bater (com tolerância de R$ 1,00 por arredondamento), tem problema.

4. **Valor negativo = estorno** — Estornos são registrados como parcela com valor negativo. NÃO devem ser somados como faturamento. Segregar.

5. **Cancelamento gera parcelas Cancelled** — Quando apólice é cancelada, todas as parcelas futuras viram 'Cancelled'. Não confundir com inadimplência.

### Transformações específicas

- Datas já em formato ISO (`YYYY-MM-DD`) — o SAP exporta assim
- **Coluna calculada:** `is_overdue` (boolean)
- **Coluna calculada:** `days_overdue` = hoje - due_date (se overdue, senão 0)
- **Coluna calculada:** `aging_bucket` = '1-30 dias', '31-60 dias', '60+ dias'
- **Enriquecimento:** Status → português via lookup

### Você lidera Alerting e IAM (Sprint 3)

No Sprint 3, você também é responsável por:
- **`modules/alerting/`** — SNS Topic + subscriptions para TODAS as trilhas
- **`modules/iam/`** — Roles com least privilege para Glue, Step Functions, Lambda

### Relação com outras trilhas

| Trilha | Como se conecta | Insight cruzado |
|---|---|---|
| **B (Apólices)** | JOIN por `policy_number` → Inadimplência por ramo/estado | Ramos com mais inadimplência = risco |
| **A (Sinistros)** | Inadimplentes que fazem sinistro = anti-seleção | Correlação: para de pagar e aciona seguro |
| **E (Fraudes)** | Inadimplente + sinistro alto = red flag para fraude | Padrão suspeito |

---

## Seus Desafios

| Desafio | Sprint | Foco |
|---|---|---|
| `desafio-c1.md` | 1 | Pipeline + métricas de inadimplência por método e apólice |
| `desafio-c2.md` | 2 | Qualidade: parcela 5/4, negativo, status inconsistente, auto-fix |
| `desafio-c3.md` | 3 | Terraform: módulos Alerting + IAM (lidera para o time) |
| `desafio-c4.md` | 4 | CI/CD: configurar OIDC (segurança sem chaves estáticas) |

---

*"Quero saber quem não está pagando ANTES de cancelar a apólice. No dia seguinte ao atraso, não 90 dias depois." — Patricia Moraes, CFO*

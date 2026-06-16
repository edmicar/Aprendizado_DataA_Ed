# Trilha C — Faturamento (Billing)
## Desafio C1: Pipeline de Ingestão e Transformação de Faturamento

### Sprint 1 | Maturidade: Console AWS | Engenheiro: C

---

## Contexto

Você é responsável pelo domínio de **Faturamento**. Os dados vêm do SAP FI e representam as parcelas de pagamento de cada apólice. A CFO Patricia precisa saber quem está pagando, quem está atrasado, e qual o impacto financeiro da inadimplência.

Hoje, a SeguraTudo só descobre inadimplência quando já é tarde (cancelamento da apólice). A Patricia quer visibilidade em tempo quase real.

---

## Dados de Entrada

Arquivo: `sample-data/billing-data.csv`

```
BillingId,PolicyNumber,InstallmentNumber,TotalInstallments,DueDate,Amount,Status,PaymentMethod
BILL-001,POL-2024-001,1,4,2024-01-15,3000.00,Paid,CreditCard
...
```

**Particularidades:**
- Uma apólice pode ter 1, 4, ou 12 parcelas
- Status: Paid, Pending, Overdue, Cancelled
- Métodos: CreditCard, BankSlip, DirectDebit, PIX

---

## Sub-desafios

### C1.1 — Infraestrutura S3

1. Estrutura:
   ```
   collect/SyntheticGeneralData/BillingData/billing-data.csv
   cleanse/SyntheticGeneralData/BillingData/*.parquet
   consume/SyntheticGeneralData/BillingData/*.parquet
   ```
2. Upload do `billing-data.csv`

**Aceite:** Arquivo no S3.

---

### C1.2 — Glue Job: Transformação de Billing

Criar Glue Job que:
- Lê `billing-data.csv`
- Renomeia para snake_case:
  - `BillingId` → `billing_id`
  - `PolicyNumber` → `policy_number`
  - `InstallmentNumber` → `installment_number`
  - `TotalInstallments` → `total_installments`
  - `DueDate` → `due_date`
  - `Amount` → `amount`
  - `Status` → `status`
  - `PaymentMethod` → `payment_method`
- Converte `due_date` para DATE
- Converte `amount` para DECIMAL
- Adiciona coluna calculada: `is_overdue` (boolean: status = 'Overdue')
- Adiciona coluna: `days_overdue` = hoje - due_date (se overdue, senão 0)
- Salva como Parquet

**Aceite:** Job executa. Colunas calculadas presentes e corretas.

---

### C1.3 — Catalog + Athena

1. Registrar tabela `billingdata` no Glue Catalog
2. Validar:
   ```sql
   -- Resumo por status de pagamento
   SELECT status, COUNT(*) as qty, SUM(amount) as total
   FROM syntheticgeneraldata_cleanse.billingdata
   GROUP BY status;
   
   -- Inadimplência por método de pagamento
   SELECT payment_method, 
          COUNT(CASE WHEN status = 'Overdue' THEN 1 END) as overdue_count,
          COUNT(*) as total,
          ROUND(COUNT(CASE WHEN status = 'Overdue' THEN 1 END) * 100.0 / COUNT(*), 2) as overdue_pct
   FROM syntheticgeneraldata_cleanse.billingdata
   GROUP BY payment_method;
   
   -- Apólices com parcelas atrasadas
   SELECT policy_number, COUNT(*) as overdue_installments, SUM(amount) as total_overdue
   FROM syntheticgeneraldata_cleanse.billingdata
   WHERE status = 'Overdue'
   GROUP BY policy_number
   ORDER BY total_overdue DESC;
   ```

**Aceite:** Queries funcionam. Dados de inadimplência visíveis.

---

### C1.4 — Step Function para Billing

State Machine:
1. Glue Job (collect → cleanse)
2. Crawler
3. Error handling

**Aceite:** Pipeline automático funcional.

---

### C1.5 — KPIs de Faturamento

```sql
CREATE TABLE syntheticgeneraldata_consume.billing_summary AS
SELECT 
    policy_number,
    total_installments,
    COUNT(CASE WHEN status = 'Paid' THEN 1 END) as paid_count,
    COUNT(CASE WHEN status = 'Overdue' THEN 1 END) as overdue_count,
    COUNT(CASE WHEN status = 'Pending' THEN 1 END) as pending_count,
    SUM(CASE WHEN status = 'Paid' THEN amount ELSE 0 END) as total_paid,
    SUM(CASE WHEN status = 'Overdue' THEN amount ELSE 0 END) as total_overdue,
    ROUND(COUNT(CASE WHEN status = 'Overdue' THEN 1 END) * 100.0 / COUNT(*), 2) as overdue_rate
FROM syntheticgeneraldata_cleanse.billingdata
GROUP BY policy_number, total_installments;
```

**Aceite:** Summary por apólice criada. Taxa de inadimplência calculada.

---

## Integração com outras trilhas

- **Com Trilha B (Apólices):** JOIN por `policy_number` → Inadimplência por ramo/estado
- **Com Trilha A (Sinistros):** Correlação: inadimplentes têm mais sinistros?
- **Com Trilha E (Fraudes):** Inadimplentes com sinistros altos = red flag?

---

*"Quero saber quem não está pagando ANTES de cancelar a apólice." — Patricia Moraes, CFO*

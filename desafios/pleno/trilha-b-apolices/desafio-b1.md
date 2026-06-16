# Trilha B — Apólices (Policies)
## Desafio B1: Pipeline de Ingestão e Transformação de Apólices

### Sprint 1 | Maturidade: Console AWS | Engenheiro: B

---

## Contexto

Você é responsável pelo domínio de **Apólices**. Os dados vêm do sistema Guidewire PolicyCenter e contêm informações sobre contratos de seguro ativos e históricos da SeguraTudo.

As apólices são o coração do negócio — sem elas, nenhuma outra métrica faz sentido. O Ricardo precisa que a base de apólices seja a "fonte da verdade" para todos os outros domínios.

---

## Dados de Entrada

Arquivo: `sample-data/policy-data.csv`

```
PolicyNumber,EffectiveDate,ExpirationDate,WrittenPremiumAmount,EarnedPremium,NewOrRenewal,LineOfBusiness,State,InsuredName
POL-2024-001,01/15/2024,01/15/2025,12000.00,6000.00,New,Auto,SP,João Silva
...
```

**Atenção:** Datas estão em formato `MM/DD/YYYY` (padrão americano do Guidewire). Precisa converter.

---

## Sub-desafios

### B1.1 — Infraestrutura S3

1. Usar buckets compartilhados
2. Estrutura:
   ```
   collect/SyntheticGeneralData/PolicyData/policy-data.csv
   cleanse/SyntheticGeneralData/PolicyData/*.parquet
   consume/SyntheticGeneralData/PolicyData/*.parquet
   ```
3. Upload do `policy-data.csv`

**Aceite:** Arquivo no S3, path correto.

---

### B1.2 — Glue Job: Transformação de Policies

Criar Glue Job que:
- Lê `policy-data.csv` do bucket collect
- Renomeia colunas para snake_case:
  - `PolicyNumber` → `policy_number`
  - `EffectiveDate` → `effective_date`
  - `ExpirationDate` → `expiration_date`
  - `WrittenPremiumAmount` → `written_premium`
  - `EarnedPremium` → `earned_premium`
  - `NewOrRenewal` → `new_or_renewal`
  - `LineOfBusiness` → `line_of_business`
  - `State` → `state_code`
  - `InsuredName` → `insured_name`
- **Converte datas** de `MM/DD/YYYY` para tipo DATE
- Converte valores monetários para DECIMAL
- Enriquece `state_code` com nome completo (via lookup)
- Enriquece `line_of_business` com nome em português
- Adiciona coluna calculada: `policy_term_days` = expiration - effective
- Salva como Parquet no cleanse

**Aceite:** Job executa. Datas corretas (não invertidas). Colunas calculadas presentes.

---

### B1.3 — Catalog + Athena

1. Registrar tabela `policydata` no Glue Catalog
2. Validar queries:
   ```sql
   SELECT * FROM syntheticgeneraldata_cleanse.policydata LIMIT 10;
   
   -- Prêmio por ramo
   SELECT line_of_business, 
          COUNT(*) as policies,
          SUM(written_premium) as total_written,
          SUM(earned_premium) as total_earned
   FROM syntheticgeneraldata_cleanse.policydata
   GROUP BY line_of_business;
   
   -- New vs Renewal
   SELECT new_or_renewal, COUNT(*) as qty, AVG(written_premium) as avg_premium
   FROM syntheticgeneraldata_cleanse.policydata
   GROUP BY new_or_renewal;
   ```

**Aceite:** Queries funcionam. Datas são tipo DATE. Monetários são numéricos.

---

### B1.4 — Step Function para Policies

Criar State Machine:
1. Executa Glue Job (collect → cleanse)
2. Aguarda
3. Executa Crawler
4. Tratamento de erro

**Aceite:** Execução completa automática.

---

### B1.5 — KPIs de Apólices

Materializar:
```sql
CREATE TABLE syntheticgeneraldata_consume.policies_summary AS
SELECT 
    line_of_business,
    state_code,
    new_or_renewal,
    COUNT(*) as total_policies,
    SUM(written_premium) as total_written_premium,
    SUM(earned_premium) as total_earned_premium,
    AVG(written_premium) as avg_premium,
    AVG(policy_term_days) as avg_term_days
FROM syntheticgeneraldata_cleanse.policydata
GROUP BY line_of_business, state_code, new_or_renewal;
```

**Aceite:** Tabela consume criada e consultável.

---

## Integração com outras trilhas

- **Com Trilha A (Sinistros):** JOIN por `policy_number` → Loss Ratio
- **Com Trilha C (Billing):** JOIN por `policy_number` → Inadimplência por apólice
- **Com Trilha D (Propostas):** Comparar propostas aceitas vs apólices efetivadas

---

*"Os dados de apólices são nossa linha de base. Tudo depende deles." — Ricardo Tanaka*

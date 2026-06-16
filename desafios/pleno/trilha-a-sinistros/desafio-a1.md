# Trilha A — Sinistros (Claims)
## Desafio A1: Pipeline de Ingestão e Transformação de Sinistros

### Sprint 1 | Maturidade: Console AWS | Engenheiro: A

---

## Contexto

Você é responsável pelo domínio de **Sinistros**. Os dados vêm do sistema Duck Creek Claims e contêm informações sobre ocorrências cobertas pelas apólices da SeguraTudo.

O Ricardo (Head de Dados) precisa que os sinistros estejam disponíveis para consulta SQL em menos de 1 hora após a extração do sistema fonte.

---

## Dados de Entrada

Arquivo: `sample-data/claim-data.csv`

```
ClaimId,PolicyNumber,AccidentDate,AccidentYearTotalIncurredAmount,ClaimStatus,ClaimType
CLM-001,POL-2024-001,2024-03-22,8500.00,Paid,Collision
...
```

---

## Sub-desafios

### A1.1 — Infraestrutura S3

1. Usar os buckets compartilhados (collect, cleanse, consume)
2. Criar estrutura de pastas:
   ```
   collect/SyntheticGeneralData/ClaimData/claim-data.csv
   cleanse/SyntheticGeneralData/ClaimData/*.parquet
   consume/SyntheticGeneralData/ClaimData/*.parquet
   ```
3. Upload do `claim-data.csv`

**Aceite:** Arquivo acessível no S3, estrutura de pastas correta.

---

### A1.2 — Glue Job: Transformação de Claims

Criar Glue Job que:
- Lê `claim-data.csv` do bucket collect
- Renomeia colunas para snake_case:
  - `ClaimId` → `claim_id`
  - `PolicyNumber` → `policy_number`
  - `AccidentDate` → `accident_date`
  - `AccidentYearTotalIncurredAmount` → `incurred_amount`
  - `ClaimStatus` → `claim_status`
  - `ClaimType` → `claim_type`
- Converte `accident_date` para tipo DATE
- Converte `incurred_amount` para DECIMAL
- Enriquece `claim_status` com descrição em português (via lookup)
- Salva como Parquet no bucket cleanse

**Aceite:** Job executa sem erro. Parquet gerado com tipos corretos.

---

### A1.3 — Catalog + Athena

1. Registrar tabela `claimdata` no Glue Catalog (database: `syntheticgeneraldata_cleanse`)
2. Validar queries:
   ```sql
   SELECT * FROM syntheticgeneraldata_cleanse.claimdata LIMIT 10;
   
   -- Sinistros por status
   SELECT claim_status, COUNT(*) as qty, SUM(incurred_amount) as total
   FROM syntheticgeneraldata_cleanse.claimdata
   GROUP BY claim_status;
   
   -- Sinistros por tipo
   SELECT claim_type, AVG(incurred_amount) as avg_amount
   FROM syntheticgeneraldata_cleanse.claimdata
   GROUP BY claim_type
   ORDER BY avg_amount DESC;
   ```

**Aceite:** Queries funcionam. Tipos corretos no DESCRIBE.

---

### A1.4 — Step Function para Claims

Criar State Machine que orquestra:
1. Executa Glue Job (collect → cleanse)
2. Espera conclusão
3. Executa Crawler (atualiza catálogo)
4. Se falhar → estado Fail

**Aceite:** Step Function executa o pipeline completo. Dados consultáveis após execução.

---

### A1.5 — KPIs de Sinistros

Materializar na camada consume:

```sql
-- Resumo de sinistralidade
CREATE TABLE syntheticgeneraldata_consume.claims_summary AS
SELECT 
    claim_type,
    claim_status,
    COUNT(*) as total_claims,
    SUM(incurred_amount) as total_incurred,
    AVG(incurred_amount) as avg_incurred,
    MIN(incurred_amount) as min_incurred,
    MAX(incurred_amount) as max_incurred
FROM syntheticgeneraldata_cleanse.claimdata
GROUP BY claim_type, claim_status;
```

**Aceite:** Tabela consume criada. Query de resumo funcional.

---

## Integração com outras trilhas

- **Com Trilha B (Apólices):** JOIN por `policy_number` → Loss Ratio
- **Com Trilha E (Fraudes):** JOIN por `claim_id` → Score de fraude por sinistro

---

*"Preciso saber quanto estamos pagando e por quê." — Patricia Moraes, CFO*

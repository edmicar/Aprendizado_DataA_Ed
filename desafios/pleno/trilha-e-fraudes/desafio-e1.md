# Trilha E — Fraudes (Fraud Detection)
## Desafio E1: Pipeline de Ingestão e Transformação de Avaliações de Fraude

### Sprint 1 | Maturidade: Console AWS | Engenheiro: E

---

## Contexto

Você é responsável pelo domínio de **Detecção de Fraudes**. Os dados vêm do sistema interno de análise de sinistros e representam avaliações de risco de fraude para cada claim reportado.

A Dra. Fernanda (Compliance) e a Patricia (CFO) estimam que 8-12% dos sinistros da SeguraTudo têm algum componente fraudulento. Isso pode representar R$ 180-270 milhões/ano em perdas. Qualquer melhoria na detecção tem impacto direto no resultado.

---

## Dados de Entrada

Arquivo: `sample-data/fraud-data.csv`

```
FraudAssessmentId,ClaimId,PolicyNumber,AssessmentDate,FraudScore,FraudIndicators,InvestigationStatus,AssessorCode,Notes
FRD-001,CLM-001,POL-2024-001,2024-03-25,0.15,none,Cleared,ASR-01,Sinistro legítimo
...
```

**Campos-chave:**
- `FraudScore`: 0.0 a 1.0 (quanto maior, mais suspeito)
- `FraudIndicators`: Sinais de alerta separados por `;` (ou "none")
- `InvestigationStatus`: Cleared, Under Investigation, Pending Review, Confirmed Fraud

**Indicadores de fraude possíveis:**
- `multiple_claims_short_period` — Múltiplos sinistros em período curto
- `high_value_relative_to_premium` — Valor desproporcional ao prêmio
- `total_loss_new_policy` — Perda total em apólice nova
- `inconsistent_accident_report` — Relato inconsistente
- `new_policy_quick_claim` — Apólice nova com sinistro rápido
- `repair_shop_flagged` — Oficina com histórico de fraude
- `delayed_reporting` — Demora na notificação
- `high_value_claim` — Valor acima do threshold
- `business_interruption_unverified` — BI sem comprovação

---

## Sub-desafios

### E1.1 — Infraestrutura S3

1. Estrutura:
   ```
   collect/SyntheticGeneralData/FraudData/fraud-data.csv
   cleanse/SyntheticGeneralData/FraudData/*.parquet
   consume/SyntheticGeneralData/FraudData/*.parquet
   ```
2. Upload do `fraud-data.csv`

**Aceite:** Arquivo no S3.

---

### E1.2 — Glue Job: Transformação de Fraud

Criar Glue Job que:
- Renomeia para snake_case:
  - `FraudAssessmentId` → `assessment_id`
  - `ClaimId` → `claim_id`
  - `PolicyNumber` → `policy_number`
  - `AssessmentDate` → `assessment_date`
  - `FraudScore` → `fraud_score`
  - `FraudIndicators` → `fraud_indicators`
  - `InvestigationStatus` → `investigation_status`
  - `AssessorCode` → `assessor_code`
  - `Notes` → `notes`
- Converte `assessment_date` para DATE
- Converte `fraud_score` para DOUBLE
- Adiciona coluna: `risk_level` (baseado no score):
  - score < 0.3 → "Low"
  - 0.3 ≤ score < 0.6 → "Medium"
  - 0.6 ≤ score < 0.8 → "High"
  - score ≥ 0.8 → "Critical"
- Adiciona coluna: `indicator_count` (número de indicadores, split por `;`)
- Salva como Parquet

**Aceite:** Job executa. Níveis de risco calculados corretamente.

---

### E1.3 — Catalog + Athena

1. Registrar tabela `frauddata`
2. Validar:
   ```sql
   -- Distribuição por nível de risco
   SELECT risk_level, COUNT(*) as qty, AVG(fraud_score) as avg_score
   FROM syntheticgeneraldata_cleanse.frauddata
   GROUP BY risk_level
   ORDER BY avg_score DESC;
   
   -- Sinistros de alto risco
   SELECT assessment_id, claim_id, policy_number, fraud_score, 
          fraud_indicators, investigation_status
   FROM syntheticgeneraldata_cleanse.frauddata
   WHERE risk_level IN ('High', 'Critical')
   ORDER BY fraud_score DESC;
   
   -- Status de investigação
   SELECT investigation_status, COUNT(*) as qty, AVG(fraud_score) as avg_score
   FROM syntheticgeneraldata_cleanse.frauddata
   GROUP BY investigation_status;
   ```

**Aceite:** Queries funcionam. Níveis de risco consultáveis.

---

### E1.4 — Step Function para Fraud

State Machine:
1. Glue Job (collect → cleanse)
2. Crawler
3. Error handling

**Aceite:** Pipeline automático.

---

### E1.5 — KPIs de Fraude

```sql
CREATE TABLE syntheticgeneraldata_consume.fraud_summary AS
SELECT 
    risk_level,
    investigation_status,
    COUNT(*) as total_assessments,
    AVG(fraud_score) as avg_score,
    MAX(fraud_score) as max_score,
    SUM(indicator_count) as total_indicators
FROM syntheticgeneraldata_cleanse.frauddata
GROUP BY risk_level, investigation_status;
```

**Aceite:** Summary criada. Visão consolidada de risco.

---

## Integração com outras trilhas

- **Com Trilha A (Sinistros):** JOIN por `claim_id` → Valor do sinistro vs fraud score
- **Com Trilha B (Apólices):** JOIN por `policy_number` → Apólices novas com score alto = cancelar?
- **Com Trilha C (Billing):** Inadimplentes com fraud score alto = padrão recorrente?
- **Query integrada crítica:**
  ```sql
  SELECT f.claim_id, f.fraud_score, f.risk_level,
         c.incurred_amount, c.claim_type,
         p.line_of_business, p.new_or_renewal,
         p.written_premium
  FROM frauddata f
  JOIN claimdata c ON f.claim_id = c.claim_id
  JOIN policydata p ON f.policy_number = p.policy_number
  WHERE f.risk_level IN ('High', 'Critical')
  ORDER BY f.fraud_score DESC;
  ```

---

## Sensibilidade dos Dados

⚠️ **Este domínio tem dados sensíveis:**
- Notes podem conter informações pessoais
- Fraud scores não devem ser expostos a pessoas não autorizadas
- Considerar: Quem pode ver esta tabela? Precisa de column-level security?

A Dra. Fernanda vai perguntar sobre controle de acesso na revisão do Sprint 2.

---

*"Se o regulador perguntar como esse dado chegou nesse relatório, vocês conseguem mostrar o caminho?" — Dra. Fernanda Lopes, Compliance*

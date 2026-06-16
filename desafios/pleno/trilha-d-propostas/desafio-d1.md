# Trilha D — Propostas (Proposals)
## Desafio D1: Pipeline de Ingestão e Transformação de Propostas

### Sprint 1 | Maturidade: Console AWS | Engenheiro: D

---

## Contexto

Você é responsável pelo domínio de **Propostas/Cotações**. Os dados representam o funil comercial: toda apólice começa como uma proposta, mas nem toda proposta vira apólice.

O diretor comercial precisa entender a taxa de conversão por canal, estado e ramo — para saber onde investir mais em aquisição de clientes e onde a concorrência está ganhando.

---

## Dados de Entrada

Arquivo: `sample-data/proposal-data.csv`

```
ProposalId,ProposalDate,ProspectName,LineOfBusiness,State,QuotedPremium,Status,Channel,AgentCode
PROP-2024-001,2024-01-10,João Silva,Auto,SP,12000.00,Accepted,Direct,AGT-101
...
```

**Status possíveis:**
- `Accepted` → Virou apólice
- `Rejected` → Cliente recusou a cotação
- `Expired` → Cotação expirou (cliente não respondeu)
- `Pending` → Ainda em negociação
- `Cancelled` → Cancelada antes de decisão

**Canais:**
- `Direct` → Venda direta (sem intermediário)
- `Broker` → Via corretor
- `Digital` → Plataforma online
- `Partnership` → Parceria (concessionária, banco, etc.)

---

## Sub-desafios

### D1.1 — Infraestrutura S3

1. Estrutura:
   ```
   collect/SyntheticGeneralData/ProposalData/proposal-data.csv
   cleanse/SyntheticGeneralData/ProposalData/*.parquet
   consume/SyntheticGeneralData/ProposalData/*.parquet
   ```
2. Upload do `proposal-data.csv`

**Aceite:** Arquivo no S3.

---

### D1.2 — Glue Job: Transformação de Proposals

Criar Glue Job que:
- Renomeia para snake_case:
  - `ProposalId` → `proposal_id`
  - `ProposalDate` → `proposal_date`
  - `ProspectName` → `prospect_name`
  - `LineOfBusiness` → `line_of_business`
  - `State` → `state_code`
  - `QuotedPremium` → `quoted_premium`
  - `Status` → `status`
  - `Channel` → `channel`
  - `AgentCode` → `agent_code`
- Converte `proposal_date` para DATE
- Converte `quoted_premium` para DECIMAL
- Enriquece `state_code` com nome completo
- Enriquece `line_of_business` com nome em português
- Adiciona coluna: `is_converted` (boolean: status = 'Accepted')
- Adiciona coluna: `proposal_month` (YYYY-MM para análise temporal)
- Salva como Parquet

**Aceite:** Job executa. Flag de conversão correta.

---

### D1.3 — Catalog + Athena

1. Registrar tabela `proposaldata`
2. Validar:
   ```sql
   -- Taxa de conversão geral
   SELECT 
       COUNT(*) as total_proposals,
       COUNT(CASE WHEN status = 'Accepted' THEN 1 END) as converted,
       ROUND(COUNT(CASE WHEN status = 'Accepted' THEN 1 END) * 100.0 / COUNT(*), 2) as conversion_rate
   FROM syntheticgeneraldata_cleanse.proposaldata;
   
   -- Conversão por canal
   SELECT channel,
          COUNT(*) as proposals,
          COUNT(CASE WHEN status = 'Accepted' THEN 1 END) as converted,
          ROUND(COUNT(CASE WHEN status = 'Accepted' THEN 1 END) * 100.0 / COUNT(*), 2) as conversion_rate,
          AVG(quoted_premium) as avg_quoted_premium
   FROM syntheticgeneraldata_cleanse.proposaldata
   GROUP BY channel
   ORDER BY conversion_rate DESC;
   
   -- Top agentes por conversão
   SELECT agent_code, 
          COUNT(*) as proposals, 
          COUNT(CASE WHEN status = 'Accepted' THEN 1 END) as wins
   FROM syntheticgeneraldata_cleanse.proposaldata
   GROUP BY agent_code
   ORDER BY wins DESC;
   ```

**Aceite:** Métricas de funil visíveis via SQL.

---

### D1.4 — Step Function para Proposals

State Machine:
1. Glue Job
2. Crawler
3. Error handling

**Aceite:** Pipeline automático.

---

### D1.5 — KPIs Comerciais

```sql
CREATE TABLE syntheticgeneraldata_consume.proposal_funnel AS
SELECT 
    line_of_business,
    state_code,
    channel,
    proposal_month,
    COUNT(*) as total_proposals,
    COUNT(CASE WHEN status = 'Accepted' THEN 1 END) as accepted,
    COUNT(CASE WHEN status = 'Rejected' THEN 1 END) as rejected,
    COUNT(CASE WHEN status = 'Expired' THEN 1 END) as expired,
    COUNT(CASE WHEN status = 'Pending' THEN 1 END) as pending,
    ROUND(COUNT(CASE WHEN status = 'Accepted' THEN 1 END) * 100.0 / COUNT(*), 2) as conversion_rate,
    SUM(CASE WHEN status = 'Accepted' THEN quoted_premium ELSE 0 END) as converted_premium,
    SUM(CASE WHEN status != 'Accepted' THEN quoted_premium ELSE 0 END) as lost_premium
FROM syntheticgeneraldata_cleanse.proposaldata
GROUP BY line_of_business, state_code, channel, proposal_month;
```

**Aceite:** Funil materializado com prêmio convertido vs perdido.

---

## Integração com outras trilhas

- **Com Trilha B (Apólices):** Propostas aceitas devem existir como apólices (validação cruzada)
- **Com Trilha C (Billing):** Propostas convertidas → qual o comportamento de pagamento?
- **Métricas compostas:** CAC (custo de aquisição) por canal = $ marketing / propostas convertidas

---

*"Quero saber onde estamos perdendo negócio e por quê." — Diretor Comercial*

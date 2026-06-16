# Desafio de Integração — Visão 360° do Cliente

## Todos os Engenheiros | Após Sprint 2 de cada trilha | Trabalho em equipe

---

## Contexto

```
De: Marcos Vilela (CTO)
Para: Equipe completa
Assunto: Demo para o Board — Visão Integrada

Pessoal,

O Board quer ver uma demo na quinta-feira. Eles querem entender 
o valor do Data Lake como um TODO, não em pedacinhos separados.

Preciso que vocês juntem os 5 domínios e mostrem análises que 
NENHUM sistema individual consegue fazer sozinho:

1. Loss Ratio com filtro de fraude (excluir claims suspeitos)
2. Correlação entre inadimplência e sinistralidade
3. Funil comercial completo: proposta → apólice → billing → claim
4. Score de risco por cliente (combina tudo)

É a primeira vez que o Data Lake mostra valor cross-domain.
Não falhem.

Marcos
```

---

## Objetivo

Criar queries e views que integram dados de **todas as 5 trilhas** demonstrando o valor de um Data Lake unificado vs sistemas isolados.

---

## Pré-requisitos

- Todas as 5 trilhas com Sprint 1 concluído (tabelas no Athena)
- Tabelas disponíveis:
  - `syntheticgeneraldata_cleanse.claimdata` (Trilha A)
  - `syntheticgeneraldata_cleanse.policydata` (Trilha B)
  - `syntheticgeneraldata_cleanse.billingdata` (Trilha C)
  - `syntheticgeneraldata_cleanse.proposaldata` (Trilha D)
  - `syntheticgeneraldata_cleanse.frauddata` (Trilha E)

---

## Análises Integradas

### 1. Loss Ratio Ajustado por Fraude (Trilhas A + B + E)

O Loss Ratio "real" exclui sinistros com alta suspeita de fraude:

```sql
-- Loss Ratio BRUTO (todos os sinistros)
WITH loss_bruto AS (
    SELECT p.line_of_business,
           SUM(p.earned_premium) as total_premium,
           SUM(c.incurred_amount) as total_incurred_bruto
    FROM policydata p
    LEFT JOIN claimdata c ON p.policy_number = c.policy_number
    GROUP BY p.line_of_business
),

-- Loss Ratio AJUSTADO (excluindo fraude alta)
loss_ajustado AS (
    SELECT p.line_of_business,
           SUM(p.earned_premium) as total_premium,
           SUM(c.incurred_amount) as total_incurred_ajustado
    FROM policydata p
    LEFT JOIN claimdata c ON p.policy_number = c.policy_number
    LEFT JOIN frauddata f ON c.claim_id = f.claim_id
    WHERE f.risk_level IS NULL OR f.risk_level NOT IN ('High', 'Critical')
    GROUP BY p.line_of_business
)

SELECT 
    b.line_of_business,
    ROUND(b.total_incurred_bruto / NULLIF(b.total_premium, 0) * 100, 2) as loss_ratio_bruto,
    ROUND(a.total_incurred_ajustado / NULLIF(a.total_premium, 0) * 100, 2) as loss_ratio_ajustado,
    ROUND(b.total_incurred_bruto - a.total_incurred_ajustado, 2) as impacto_fraude
FROM loss_bruto b
JOIN loss_ajustado a ON b.line_of_business = a.line_of_business;
```

**Valor:** O board vê quanto a fraude distorce os indicadores reais do negócio.

---

### 2. Inadimplência vs Sinistralidade (Trilhas B + C + A)

Clientes inadimplentes fazem mais sinistros? (hipótese anti-seleção)

```sql
WITH billing_status AS (
    SELECT policy_number,
           COUNT(CASE WHEN status = 'Overdue' THEN 1 END) as overdue_count,
           CASE WHEN COUNT(CASE WHEN status = 'Overdue' THEN 1 END) > 0 
                THEN 'Inadimplente' ELSE 'Adimplente' END as payment_status
    FROM billingdata
    GROUP BY policy_number
)

SELECT 
    bs.payment_status,
    COUNT(DISTINCT p.policy_number) as total_policies,
    COUNT(c.claim_id) as total_claims,
    ROUND(COUNT(c.claim_id) * 1.0 / COUNT(DISTINCT p.policy_number), 2) as claims_per_policy,
    ROUND(AVG(c.incurred_amount), 2) as avg_claim_amount
FROM policydata p
JOIN billing_status bs ON p.policy_number = bs.policy_number
LEFT JOIN claimdata c ON p.policy_number = c.policy_number
GROUP BY bs.payment_status;
```

**Valor:** Se inadimplentes têm mais sinistros, justifica política de cancelamento mais agressiva.

---

### 3. Funil Completo: Proposta → Apólice → Pagamento → Sinistro (Trilhas D + B + C + A)

Ciclo de vida do cliente:

```sql
WITH funnel AS (
    SELECT 
        prop.line_of_business,
        prop.channel,
        COUNT(DISTINCT prop.proposal_id) as proposals,
        COUNT(DISTINCT pol.policy_number) as policies,
        COUNT(DISTINCT CASE WHEN bil.status = 'Paid' THEN bil.policy_number END) as paying,
        COUNT(DISTINCT clm.claim_id) as claims
    FROM proposaldata prop
    LEFT JOIN policydata pol ON prop.line_of_business = pol.line_of_business 
                             AND prop.state_code = pol.state_code
                             AND prop.status = 'Accepted'
    LEFT JOIN billingdata bil ON pol.policy_number = bil.policy_number
    LEFT JOIN claimdata clm ON pol.policy_number = clm.policy_number
    GROUP BY prop.line_of_business, prop.channel
)

SELECT *,
    ROUND(policies * 100.0 / NULLIF(proposals, 0), 1) as conversion_rate,
    ROUND(claims * 100.0 / NULLIF(policies, 0), 1) as claim_frequency
FROM funnel
ORDER BY proposals DESC;
```

**Valor:** Visão end-to-end do negócio em um único lugar.

---

### 4. Score de Risco Composto (Todas as trilhas)

Combinação de fatores para priorizar ações:

```sql
SELECT 
    p.policy_number,
    p.insured_name,
    p.line_of_business,
    p.written_premium,
    
    -- Fator sinistralidade
    COALESCE(SUM(c.incurred_amount), 0) as total_claims,
    ROUND(COALESCE(SUM(c.incurred_amount), 0) / NULLIF(p.earned_premium, 0) * 100, 2) as policy_loss_ratio,
    
    -- Fator inadimplência  
    COALESCE(b.overdue_count, 0) as overdue_bills,
    
    -- Fator fraude
    COALESCE(MAX(f.fraud_score), 0) as max_fraud_score,
    
    -- Score composto (ponderado)
    ROUND(
        (COALESCE(SUM(c.incurred_amount), 0) / NULLIF(p.earned_premium, 0) * 0.4) +
        (COALESCE(b.overdue_count, 0) * 0.1) +
        (COALESCE(MAX(f.fraud_score), 0) * 0.5)
    , 3) as risk_score
    
FROM policydata p
LEFT JOIN claimdata c ON p.policy_number = c.policy_number
LEFT JOIN (
    SELECT policy_number, COUNT(CASE WHEN status = 'Overdue' THEN 1 END) as overdue_count
    FROM billingdata GROUP BY policy_number
) b ON p.policy_number = b.policy_number
LEFT JOIN frauddata f ON p.policy_number = f.policy_number
GROUP BY p.policy_number, p.insured_name, p.line_of_business, 
         p.written_premium, p.earned_premium, b.overdue_count
ORDER BY risk_score DESC;
```

**Valor:** Uma lista priorizada para ações (cancelamento, investigação, cobrança).

---

## Entregáveis da Integração

1. **Views criadas** — Cada análise como Named Query ou View no Athena
2. **Documentação** — Quais tabelas cada query usa, de qual trilha vem
3. **Validação cruzada** — Garantir que JOINs não duplicam dados (LEFT JOIN cuidadoso)
4. **Apresentação** — Cada engenheiro apresenta sua parte + mostra a integração

---

## Critérios de Aceite

- [ ] Query 1 (Loss Ratio ajustado) executa e mostra diferença entre bruto e ajustado
- [ ] Query 2 (Inadimplência vs Sinistralidade) executa e responde a hipótese
- [ ] Query 3 (Funil completo) executa e mostra ciclo de vida
- [ ] Query 4 (Risk Score) executa e gera lista priorizada
- [ ] Nenhuma query duplica registros (JOINs corretos)
- [ ] Documentação indica de qual trilha vem cada tabela
- [ ] Todos os 5 engenheiros participaram e contribuíram

---

## O que um Sênior Faria Diferente

1. **Criaria um Data Mesh** — Cada trilha é um "data product" com ownership claro, contrato de dados, e SLA de qualidade.

2. **Implementaria CDC (Change Data Capture)** — Em vez de batch, detectaria mudanças incrementais para análises near-real-time.

3. **Criaria dashboards** — QuickSight ou Grafana com visualizações pré-montadas para o Board.

4. **Definiria data contracts** — Schema esperado entre trilhas (se Trilha A mudar o schema de claims, Trilha E que consome precisa ser notificada).

5. **Pensaria em data lineage** — Ferramenta que mostra visualmente o caminho do dado: fonte → ETL → tabela → query → dashboard.

---

*"Quero ver uma demo que mostra o valor do Data Lake como um TODO. Não em pedacinhos." — Marcos Vilela, CTO*

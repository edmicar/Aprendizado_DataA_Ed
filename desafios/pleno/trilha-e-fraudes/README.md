# Trilha E — Fraudes (Fraud Detection)

## Seu Domínio: "Quem está nos roubando?"

---

## O Primeiro Dia

E-mail da Dra. Fernanda Lopes (Compliance), marcado como **CONFIDENCIAL**:

> "Engenheiro E — preciso falar com você em particular. Sala 412, às 14h. Não comente com os outros por enquanto."

Na reunião, porta fechada:

> "Os dados de fraude são SENSÍVEIS. Se vazar que estamos investigando o segurado X, ele pode destruir evidências, sumir com o carro, ou processar a gente por dano moral. Por isso, quero que você trate este domínio com controle de acesso diferenciado."

Ela abre um relatório interno:

> "Estimamos que 8 a 12% dos sinistros da SeguraTudo têm algum componente fraudulento. Em reais, isso são R$ 180 a R$ 270 milhões por ano. Se melhorarmos a detecção em 2 pontos percentuais, são R$ 36 milhões de economia. Seu pipeline vale ouro."

Pausa.

> "Mas se o modelo de scoring gerar número errado — score 1.5 quando o máximo é 1.0, por exemplo — eu quero que o pipeline PARE. Imediatamente. Se tomarmos decisão de investigação baseado em score errado, o segurado legítimo processa a gente e ganhamos manchete no Valor Econômico."

---

## O que é Detecção de Fraude em Seguros

Toda vez que um sinistro é aberto, a SIU (Special Investigation Unit) avalia se há indícios de fraude. A avaliação gera um **score** de 0.0 a 1.0 e uma lista de **indicadores**.

| Termo | Significado | No dado |
|---|---|---|
| **Fraud Score** | Probabilidade de fraude (0=limpo, 1=quase certo) | `FraudScore` |
| **Indicators** | Sinais de alerta que contribuíram para o score | `FraudIndicators` |
| **Investigation Status** | Estado da investigação | `InvestigationStatus` |
| **Risk Level** | Classificação derivada do score | Cálculo |

**Níveis de risco:**
- `< 0.3` → **Low** — Sinistro provavelmente legítimo
- `0.3 a 0.6` → **Medium** — Monitorar
- `0.6 a 0.8` → **High** — Investigar formalmente
- `≥ 0.8` → **Critical** — Prioridade máxima, possível quadrilha

---

## Seus Dados

### `sample-data/fraud-data.csv` — 10 avaliações

| AssessmentId | ClaimId | Score | Indicators | Status |
|---|---|---|---|---|
| FRD-001 | CLM-001 | 0.15 | none | Cleared |
| FRD-002 | CLM-002 | 0.72 | multiple_claims;high_value_to_premium | Under Investigation |
| FRD-003 | CLM-003 | 0.85 | total_loss_new_policy;inconsistent_report | Under Investigation |
| FRD-004 | CLM-004 | 0.20 | none | Cleared |
| FRD-005 | CLM-005 | 0.10 | none | Cleared |
| FRD-006 | CLM-006 | 0.45 | high_value;delayed_reporting | Pending Review |
| FRD-007 | CLM-007 | 0.30 | none | Cleared |
| FRD-008 | CLM-008 | 0.65 | new_policy_quick_claim;shop_flagged | Under Investigation |
| FRD-009 | CLM-009 | 0.55 | high_value;bi_unverified | Pending Review |
| FRD-010 | CLM-010 | 0.08 | none | Cleared |

### O que os indicadores significam

| Indicador | Significado | Por que é suspeito |
|---|---|---|
| `multiple_claims_short_period` | 2+ sinistros em < 6 meses | Padrão de fraude serial |
| `high_value_relative_to_premium` | Sinistro > 2x o prêmio | Pode ser inflado intencionalmente |
| `total_loss_new_policy` | Perda total com apólice < 3 meses | Compra seguro, "perde" tudo rápido |
| `inconsistent_accident_report` | Relato não bate com perícia | Versão do segurado contradiz evidências |
| `new_policy_quick_claim` | Sinistro em < 60 dias da apólice | Pode ter comprado seguro já sabendo |
| `repair_shop_flagged` | Oficina com histórico de fraude | Rede de oficinas inflando valores |
| `delayed_reporting` | Demorou > 30 dias para reportar | Tempo para "montar" a cena |
| `high_value_claim` | Valor > R$ 50.000 | Sozinho não é fraude, mas somado a outros... |
| `business_interruption_unverified` | BI sem comprovação documental | Empresa diz que parou, mas não comprova |

---

## Resultados Esperados

### Após Sprint 1 — Distribuição de Risco

```
| risk_level | qty | avg_score | min_score | max_score |
|------------|-----|-----------|-----------|-----------|
| Low        | 5   | 0.13      | 0.08      | 0.20      |
| Medium     | 2   | 0.50      | 0.45      | 0.55      |
| High       | 2   | 0.69      | 0.65      | 0.72      |
| Critical   | 1   | 0.85      | 0.85      | 0.85      |
```

### Sinistros de Alto Risco (High + Critical)

```
| claim_id | policy_number | score | indicators                              | status              |
|----------|---------------|-------|----------------------------------------|---------------------|
| CLM-003  | POL-2024-002  | 0.85  | total_loss_new_policy;inconsistent      | Under Investigation |
| CLM-002  | POL-2024-001  | 0.72  | multiple_claims;high_value_to_premium   | Under Investigation |
| CLM-008  | POL-2024-007  | 0.65  | new_policy_quick_claim;shop_flagged     | Under Investigation |
```

### Integração com Trilha A (valor em risco)

```
| risk_level  | claims | total_incurred | pct_total | potencial_fraude |
|-------------|--------|----------------|-----------|-----------------|
| High+Crit   | 3      | R$ 25.000      | 13,4%     | Até R$ 25.000   |
| Medium      | 2      | R$ 80.000      | 43,0%     | Monitorar       |
| Low         | 5      | R$ 81.200      | 43,6%     | Legítimo        |
```

**Insight:** R$ 25.000 (13,4% dos sinistros) estão com score de fraude elevado. Se confirmados, o Loss Ratio REAL é menor que o reportado. A Patricia deveria excluir esses valores da decisão de pricing.

### Loss Ratio Ajustado (Trilhas A + B + E integradas)

```
| metrica                    | valor   |
|----------------------------|---------|
| Loss Ratio BRUTO           | 234,9%  |
| Loss Ratio excluindo fraude| 203,3%  |
| Impacto da fraude          | 31,6 p.p.|
| Valor em investigação      | R$ 25.000|
```

---

## Especificidades desta Trilha

### Regras de negócio (MAIS RIGOROSAS que as outras trilhas)

1. **Score DEVE estar entre 0.0 e 1.0** — Se vier > 1.0 ou negativo: **HALT IMEDIATO**. Significa que o modelo de scoring está com bug. Nenhum dado pode ser processado até investigar.

2. **Claim_id deve existir na tabela de claims (Trilha A)** — Assessment para um sinistro inexistente é um orphan record. Pode ser timing (claim processou depois), mas precisa de Warn.

3. **Assessment_id é único** — Duplicata significa que a SIU avaliou 2 vezes e só a mais recente vale.

4. **Fraud indicators formato** — Separados por `;` ou valor `none`. Qualquer outro formato é erro de extração.

5. **Dados são CONFIDENCIAIS** — No Sprint 3, implementar IAM policy que restringe acesso apenas a roles autorizadas.

### Transformações específicas

- **Coluna calculada:** `risk_level` baseado no score (Low/Medium/High/Critical)
- **Coluna calculada:** `indicator_count` (split por `;` e count)
- Manter `notes` como STRING (pode conter informações de investigação)
- `FraudIndicators` = "none" → tratar como lista vazia

### Você lidera Security e S3-Trigger (Sprint 3)

No Sprint 3, você é responsável por:
- **`modules/s3-trigger/`** — Lambda que dispara Step Functions quando CSV chega no S3
- **Security review** — Revisar IAM policies de TODAS as trilhas (least privilege)
- **Restrição de acesso** à tabela de fraude (Lake Formation ou IAM policy)

### Relação com outras trilhas

| Trilha | Como se conecta | Correlação |
|---|---|---|
| **A (Sinistros)** | JOIN por `claim_id` → Valor do sinistro vs score | Claims caros com score alto = prioridade |
| **B (Apólices)** | JOIN por `policy_number` → Apólice nova com score alto | Padrão: compra seguro e "perde" tudo |
| **C (Billing)** | Inadimplente + score alto = padrão de fraude | Para de pagar E aciona sinistro |
| **D (Propostas)** | Canal de aquisição influencia fraude? | Digital tem mais fraude que Broker? |

### Considerações éticas e legais

- **Falso positivo:** Investigar um segurado legítimo gera dano moral. Score alto não é PROVA — é INDÍCIO.
- **LGPD:** Notes podem conter dados pessoais. Implementar retenção máxima de 5 anos.
- **Audit trail:** Quem acessou dados de fraude, quando, por quê. Log obrigatório.

---

## Seus Desafios

| Desafio | Sprint | Foco |
|---|---|---|
| `desafio-e1.md` | 1 | Pipeline + níveis de risco + indicators parsing |
| `desafio-e2.md` | 2 | Qualidade: score > 1.0 = HALT, claim inexistente, duplicatas |
| `desafio-e3.md` | 3 | Terraform: S3-Trigger + Security Review + acesso restrito |
| `desafio-e4.md` | 4 | CI/CD: drift detection (ninguém mexe na infra de fraude sem PR) |

---

*"Se o modelo de fraude está gerando lixo, eu quero saber IMEDIATAMENTE. Não amanhã. E se alguém acessar esses dados sem autorização, eu quero saber quem, quando, e por quê." — Dra. Fernanda Lopes, Compliance*

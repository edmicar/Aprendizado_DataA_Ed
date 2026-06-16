# Trilha C — Faturamento | Desafio C3: Módulo Terraform para Billing

### Sprint 3 | Maturidade: Terraform | Engenheiro: C

---

## Seu Módulo: `modules/glue-etl-billing/`

### Recursos:
- Glue Job: `billing_collect_to_cleanse`
- Glue Crawler: `billing_cleanse`
- Glue Crawler: `billing_quarantine`
- Step Function: `billing_pipeline`
- CloudWatch Log Group

### Variáveis e Outputs: Mesmo padrão das trilhas A e B.

---

## Responsabilidade Extra (Engenheiro C)

Você lidera os módulos compartilhados:
- **`modules/alerting/`** — SNS Topic + subscriptions
- **`modules/iam/`** — Roles e policies (com least privilege)

Razão: Billing tem requisitos específicos de alerta (threshold de inadimplência) que te fazem entender bem o módulo de alerting.

---

## Critérios de Aceite

- [ ] Módulo `glue-etl-billing` funcional
- [ ] Módulos compartilhados (Alerting, IAM) revisados e funcionais
- [ ] Branch: `feature/trilha-c-billing-terraform`
- [ ] PR review: Engenheiro D revisa

---

*Você lidera Alerting e IAM. Defina a estrutura que todos vão usar.*

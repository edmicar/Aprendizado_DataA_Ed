# Trilha E — Fraudes | Desafio E3: Módulo Terraform para Fraud Detection

### Sprint 3 | Maturidade: Terraform | Engenheiro: E

---

## Seu Módulo: `modules/glue-etl-fraud/`

### Recursos:
- Glue Job: `fraud_collect_to_cleanse`
- Glue Crawler: `fraud_cleanse`
- Glue Crawler: `fraud_quarantine`
- Step Function: `fraud_pipeline`
- CloudWatch Log Group
- **IAM Policy extra:** Restrição de acesso à tabela de fraude (column-level ou table-level)

### Diferencial deste módulo:
O domínio de fraude exige controle de acesso. Adicione:
```hcl
# Policy que restringe acesso à tabela de fraude
resource "aws_lakeformation_permissions" "fraud_access" {
  # Apenas roles autorizadas podem ler frauddata
}
```

---

## Responsabilidade Extra (Engenheiro E)

Você lidera:
- **`modules/s3-trigger/`** — Lambda + S3 Event Notification (trigger automático)
- **Security review** — Revisar IAM policies de TODAS as trilhas

Razão: Fraude é o domínio mais sensível. Você tem a perspectiva de segurança necessária para revisar os outros.

---

## Critérios de Aceite

- [ ] Módulo `glue-etl-fraud` funcional com restrição de acesso
- [ ] Módulo `s3-trigger` (Lambda) funcional
- [ ] Security review documentada das policies de IAM
- [ ] Branch: `feature/trilha-e-fraud-terraform`
- [ ] PR review: Engenheiro A revisa

---

*Você lidera Security e S3 Trigger. Se algo vazar, é sua responsabilidade.*

# Trilha B — Apólices | Desafio B3: Módulo Terraform para Policies

### Sprint 3 | Maturidade: Terraform | Engenheiro: B

---

## Seu Módulo: `modules/glue-etl-policies/`

### Recursos:
- Glue Job: `policies_collect_to_cleanse`
- Glue Crawler: `policies_cleanse`
- Glue Crawler: `policies_quarantine`
- Step Function: `policies_pipeline`
- CloudWatch Log Group

### Variáveis recebidas:
```hcl
variable "environment" {}
variable "glue_role_arn" {}
variable "collect_bucket_name" {}
variable "cleanse_bucket_name" {}
variable "etl_scripts_bucket" {}
variable "sns_topic_arn" {}
variable "database_name" {}
```

### Outputs exportados:
```hcl
output "policies_job_name" {}
output "policies_state_machine_arn" {}
output "policies_crawler_name" {}
```

---

## Responsabilidade Extra (Engenheiro B)

Por ser o domínio base (apólices são referenciadas por todos), você também contribui para os **módulos compartilhados**:

- **`modules/s3-data-lake/`** — Criar/revisar os 4 buckets
- **`modules/glue-catalog/`** — Criar databases (cleanse, consume)

Razão: Você entende melhor a estrutura de dados pois todos dependem de `policy_number`.

---

## Critérios de Aceite

- [ ] Módulo `glue-etl-policies` funcional
- [ ] Módulos compartilhados (S3, Catalog) revisados e funcionais
- [ ] `terraform apply` cria infra de policies + compartilhada
- [ ] Branch: `feature/trilha-b-policies-terraform`
- [ ] PR review: Engenheiro C revisa

---

*"Os módulos compartilhados são responsabilidade de todos, mas alguém precisa liderar. Você lidera S3 e Catalog." — Tech Lead*

# Trilha A — Sinistros | Desafio A3: Módulo Terraform para Claims

### Sprint 3 | Maturidade: Terraform | Engenheiro: A

---

## Contexto

O CTO quer que toda a infraestrutura seja código. Você é responsável por codificar o módulo `glue-etl-claims` que provisiona os recursos específicos do seu domínio.

**Importante:** Os módulos compartilhados (S3, IAM base, Athena) já estão sendo criados pela equipe. Você contribui SEU módulo para o repositório compartilhado.

---

## Seu Módulo: `modules/glue-etl-claims/`

### Recursos a criar:

```hcl
# Glue Job: collect-to-cleanse para claims
resource "aws_glue_job" "claims_collect_to_cleanse" { ... }

# Glue Crawler: claims cleanse
resource "aws_glue_crawler" "claims_cleanse" { ... }

# Glue Crawler: claims quarantine
resource "aws_glue_crawler" "claims_quarantine" { ... }

# Step Function: orquestração do pipeline de claims
resource "aws_sfn_state_machine" "claims_pipeline" { ... }

# CloudWatch Log Group para o Job
resource "aws_cloudwatch_log_group" "claims_etl" { ... }
```

### Variáveis que você recebe (de outros módulos):

```hcl
variable "environment" {}
variable "glue_role_arn" {}           # Do módulo IAM (compartilhado)
variable "collect_bucket_name" {}     # Do módulo S3 (compartilhado)
variable "cleanse_bucket_name" {}     # Do módulo S3
variable "etl_scripts_bucket" {}      # Do módulo S3
variable "sns_topic_arn" {}           # Do módulo Alerting (compartilhado)
variable "database_name" {}           # Do módulo Glue Catalog (compartilhado)
```

### Outputs que você exporta:

```hcl
output "claims_job_name" {}
output "claims_state_machine_arn" {}
output "claims_crawler_name" {}
```

---

## Integração no `environments/dev/main.tf`:

```hcl
module "glue_etl_claims" {
  source               = "../../modules/glue-etl-claims"
  environment          = var.environment
  glue_role_arn        = module.iam.glue_role_arn
  collect_bucket_name  = module.s3_data_lake.collect_bucket_name
  cleanse_bucket_name  = module.s3_data_lake.cleanse_bucket_name
  etl_scripts_bucket   = module.s3_data_lake.etl_scripts_bucket_name
  sns_topic_arn        = module.alerting.topic_arn
  database_name        = module.glue_catalog.cleanse_database_name
}
```

---

## Critérios de Aceite

- [ ] Módulo `glue-etl-claims` criado com main.tf, variables.tf, outputs.tf
- [ ] `terraform apply` cria Glue Job + Crawler + Step Function
- [ ] Pipeline funciona identicamente ao Console (mesmos resultados)
- [ ] Módulo NÃO tem valores hardcoded
- [ ] Módulo é reutilizável (outro engenheiro pode usar como template)
- [ ] Integra com módulos compartilhados via variáveis

---

## Colaboração

- **Branch:** `feature/trilha-a-claims-terraform`
- **PR Review:** Engenheiro B revisa seu código
- **Conflitos esperados:** Se outro engenheiro modificar `environments/dev/main.tf` ao mesmo tempo → resolver merge

---

*Contribua seu módulo. Resolva conflitos. É assim que se trabalha em equipe.*

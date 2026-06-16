# Desafio 03 — Escala e Repetibilidade

## Sprint 3 | Maturidade: Terraform (IaC) | Prazo simulado: 3 semanas

---

## Contexto de Negócio

### Mensagem no Teams — Canal do Projeto

```
────────────────────────────────────────────────────────────────────
#projeto-datalake-seguratudo

Marcos Vilela (CTO) — Quarta, 09:12
@equipe-consultoria Bom dia. Preciso discutir com vocês uma mudança de 
escopo. O board aprovou ontem expandir o projeto de data lake para 
mais duas áreas: Subscrição e Fraudes. Isso significa que vamos 
precisar de MAIS pipelines, não só apólices e sinistros.

Marcos Vilela (CTO) — Quarta, 09:13
Mas antes disso, o compliance levantou um ponto crítico: não podemos 
colocar nada mais em produção sem ter um ambiente de homologação 
para validar antes. E o auditor perguntou como a gente garante que 
a infraestrutura de produção é igual à de desenvolvimento.

Marcos Vilela (CTO) — Quarta, 09:15
Resumindo o que eu preciso de vocês:
1. Um jeito de criar ambientes novos (dev, staging, prod) sem 
   refazer tudo na mão
2. Garantia de que os ambientes são idênticos (o que funciona em 
   dev vai funcionar em prod)
3. Capacidade de destruir e recriar tudo rapidamente (para testes 
   e contenção de custos)
4. Documentação de TUDO que existe na infra (não quero depender 
   de "alguém lembra como criou")

Marcos Vilela (CTO) — Quarta, 09:16
Hoje, tudo que foi criado no Sprint 1 e 2 foi pelo Console, certo? 
Se eu pedir pra replicar aquilo em outra conta AWS, quanto tempo leva?

Equipe de Consultoria — Quarta, 09:22
@marcos.vilela Honestamente? Com o que temos hoje, replicar o 
ambiente levaria 3-5 dias manuais. E haveria risco de esquecer 
alguma configuração.

Marcos Vilela (CTO) — Quarta, 09:23
Inaceitável. Quero em menos de 30 minutos. Automático. Previsível.

Equipe de Consultoria — Quarta, 09:25
Entendido. É hora de converter tudo para Infrastructure as Code. 
Terraform. No Sprint 3, vamos codificar toda a infraestrutura que 
criamos manualmente e garantir que qualquer ambiente pode ser 
replicado com um único comando.

Marcos Vilela (CTO) — Quarta, 09:26
Perfeito. Façam. E quando terminarem, eu quero ver vocês destruírem 
tudo e recriarem do zero em menos de 30 minutos na demo.
────────────────────────────────────────────────────────────────────
```

---

## O Problema

Até agora, tudo foi criado manualmente no Console AWS. Isso tem problemas sérios em escala:

| Problema | Impacto |
|---|---|
| Não há registro do que existe | Se alguém deletar um recurso, não há como saber o estado anterior |
| Replicação manual é lenta e sujeita a erros | Criar staging levaria dias e provavelmente ficaria diferente de prod |
| Configurações vivem na cabeça das pessoas | Bus factor = 1. Se o engenheiro sair, ninguém sabe recriar |
| Mudanças não têm revisão | Qualquer um pode alterar produção sem aprovação |
| Não há versionamento | Impossível saber o que mudou, quando, e por quê |

---

## Estrutura dos Sub-desafios

```
3.1  Setup Inicial (Backend + Estrutura)     → State remoto + esqueleto do projeto
3.2  Módulo S3 Data Lake                     → Primeiro módulo funcional
3.3  Módulo IAM + Glue ETL                   → Módulos interdependentes
3.4  Módulos Athena + Alerting + Catálogo    → Infraestrutura completa
3.5  Multi-environment (dev + staging)        → Replicabilidade comprovada
3.6  Validação End-to-End                    → Pipeline funcional via Terraform
```

---

# Sub-desafio 3.1 — Setup Inicial (Backend Remoto + Estrutura)

## Objetivo

Criar a estrutura do projeto Terraform e configurar o backend remoto (S3 + DynamoDB) para armazenar o state de forma segura e permitir trabalho em equipe.

## O que fazer

1. **Criar recursos para o backend** (pode ser manual ou com script):
   - Bucket S3 para o state: `insurancelake-terraform-state-{account_id}`
   - Tabela DynamoDB para locking: `insurancelake-terraform-locks`

2. **Criar a estrutura de diretórios**:
   ```
   terraform/
   ├── environments/
   │   └── dev/
   │       ├── main.tf
   │       ├── variables.tf
   │       ├── terraform.tfvars
   │       ├── outputs.tf
   │       └── backend.tf
   ├── modules/
   │   ├── s3-data-lake/
   │   ├── iam/
   │   ├── glue-catalog/
   │   ├── glue-etl/
   │   ├── athena/
   │   └── alerting/
   └── README.md
   ```

3. **Configurar backend.tf**:
   ```hcl
   terraform {
     backend "s3" {
       bucket         = "insurancelake-terraform-state-ACCOUNT_ID"
       key            = "environments/dev/terraform.tfstate"
       region         = "us-east-1"
       dynamodb_table = "insurancelake-terraform-locks"
       encrypt        = true
     }
   }
   ```

4. **Configurar provider e versões**:
   ```hcl
   terraform {
     required_version = ">= 1.5"
     required_providers {
       aws = {
         source  = "hashicorp/aws"
         version = "~> 5.0"
       }
     }
   }
   
   provider "aws" {
     region = var.aws_region
     
     default_tags {
       tags = {
         Project     = "InsuranceLake"
         Environment = var.environment
         ManagedBy   = "terraform"
       }
     }
   }
   ```

5. **Testar**: `terraform init` deve executar sem erros.

## Critérios de Aceite

- [ ] Bucket S3 para state criado (com versionamento e encryption)
- [ ] DynamoDB table para locking criada
- [ ] Estrutura de diretórios criada conforme especificação
- [ ] `terraform init` em `environments/dev` executa sem erros
- [ ] Backend remoto configurado (state não é local)
- [ ] Provider AWS configurado com default_tags

---

# Sub-desafio 3.2 — Módulo S3 Data Lake

## Objetivo

Criar o primeiro módulo Terraform reutilizável que provisiona os buckets S3 do Data Lake com todas as boas práticas.

## O que fazer

1. **Criar `modules/s3-data-lake/`**:
   - `main.tf` — Recursos S3
   - `variables.tf` — Inputs do módulo
   - `outputs.tf` — ARNs e nomes para outros módulos consumirem

2. **Recursos a criar no módulo**:
   - Bucket collect (dados brutos)
   - Bucket cleanse (dados transformados)
   - Bucket consume (dados analíticos)
   - Bucket etl-scripts (scripts PySpark)
   - Configurações em cada bucket:
     - Block public access
     - Versionamento
     - Encryption (SSE-S3)
     - Lifecycle rules (optional: mover para Glacier após 90 dias)
     - Tags

3. **Variáveis do módulo**:
   ```hcl
   variable "environment" {
     description = "Environment name (dev, staging, prod)"
     type        = string
   }
   
   variable "account_id" {
     description = "AWS Account ID"
     type        = string
   }
   
   variable "region" {
     description = "AWS Region"
     type        = string
   }
   
   variable "project_name" {
     description = "Project name for naming convention"
     type        = string
     default     = "insurancelake"
   }
   ```

4. **Outputs do módulo**:
   ```hcl
   output "collect_bucket_name" { ... }
   output "collect_bucket_arn" { ... }
   output "cleanse_bucket_name" { ... }
   output "cleanse_bucket_arn" { ... }
   output "consume_bucket_name" { ... }
   output "consume_bucket_arn" { ... }
   output "etl_scripts_bucket_name" { ... }
   output "etl_scripts_bucket_arn" { ... }
   ```

5. **Chamar o módulo** em `environments/dev/main.tf`:
   ```hcl
   module "s3_data_lake" {
     source       = "../../modules/s3-data-lake"
     environment  = var.environment
     account_id   = data.aws_caller_identity.current.account_id
     region       = var.aws_region
   }
   ```

6. **Testar**:
   ```bash
   terraform plan   # Deve mostrar buckets a criar
   terraform apply  # Deve criar os buckets
   terraform plan   # Segunda vez: "No changes" (idempotente)
   ```

## Critérios de Aceite

- [ ] Módulo `s3-data-lake` criado com `main.tf`, `variables.tf`, `outputs.tf`
- [ ] 4 buckets criados via `terraform apply`
- [ ] Todos os buckets com block public access
- [ ] Todos com versionamento e encryption
- [ ] Naming convention: `{env}-insurancelake-{account}-{region}-{layer}`
- [ ] Tags aplicadas automaticamente via default_tags
- [ ] Outputs exportados (usáveis por outros módulos)
- [ ] `terraform plan` na segunda execução mostra "No changes" (idempotente)
- [ ] Nenhum valor hardcoded no módulo

---

# Sub-desafio 3.3 — Módulos IAM + Glue ETL

## Objetivo

Criar os módulos de IAM (roles e policies) e Glue ETL (Jobs), com integração entre eles via outputs.

## Pré-requisito

Sub-desafio 3.2 concluído (módulo S3 funcional).

## O que fazer

### Módulo IAM (`modules/iam/`)

1. **Criar Glue Service Role** com:
   - Trust policy para `glue.amazonaws.com`
   - Permissão de leitura no bucket collect
   - Permissão de escrita no bucket cleanse e consume
   - Permissão de leitura no bucket etl-scripts
   - Permissão no Glue Data Catalog
   - Permissão de escrita em CloudWatch Logs
   - **Least privilege**: sem `*` desnecessário em Actions

2. **Variáveis**: Recebe ARNs dos buckets (output do módulo S3)
   ```hcl
   variable "collect_bucket_arn" { ... }
   variable "cleanse_bucket_arn" { ... }
   variable "consume_bucket_arn" { ... }
   variable "etl_scripts_bucket_arn" { ... }
   ```

3. **Output**: ARN da role (para o módulo Glue ETL usar)

### Módulo Glue ETL (`modules/glue-etl/`)

1. **Criar Glue Job(s)**:
   - Job `collect-to-cleanse`: Transforma CSV → Parquet
   - (Opcional) Job `cleanse-to-consume`: Enriquece e materializa
   - Worker type: G.1X
   - Number of workers: 2
   - Glue version: 4.0
   - Script location: `s3://{etl-scripts-bucket}/etl/glue-scripts/...`

2. **Variáveis**: Role ARN, bucket names, script locations

3. **Output**: Job names, Job ARNs

### Integração em `environments/dev/main.tf`:
```hcl
module "iam" {
  source                 = "../../modules/iam"
  environment            = var.environment
  collect_bucket_arn     = module.s3_data_lake.collect_bucket_arn
  cleanse_bucket_arn     = module.s3_data_lake.cleanse_bucket_arn
  consume_bucket_arn     = module.s3_data_lake.consume_bucket_arn
  etl_scripts_bucket_arn = module.s3_data_lake.etl_scripts_bucket_arn
}

module "glue_etl" {
  source               = "../../modules/glue-etl"
  environment          = var.environment
  glue_role_arn        = module.iam.glue_role_arn
  etl_scripts_bucket   = module.s3_data_lake.etl_scripts_bucket_name
  collect_bucket       = module.s3_data_lake.collect_bucket_name
  cleanse_bucket       = module.s3_data_lake.cleanse_bucket_name
}
```

## Critérios de Aceite

- [ ] Módulo `iam` criado com role e policies
- [ ] IAM Role segue least privilege (Actions específicas, Resources restritos)
- [ ] Módulo `glue-etl` criado com Glue Job(s)
- [ ] Módulos integrados via outputs (sem hardcode de ARNs)
- [ ] `terraform apply` cria role + job sem erros
- [ ] Job visível no Console do Glue com configurações corretas
- [ ] Dependência implícita funciona (IAM criada antes do Glue Job)

---

# Sub-desafio 3.4 — Módulos Athena + Alerting + Catálogo

## Objetivo

Completar a infraestrutura com os módulos restantes: Athena (workgroup), Alerting (SNS), e Glue Catalog (database + tables).

## Pré-requisito

Sub-desafio 3.3 concluído.

## O que fazer

### Módulo Athena (`modules/athena/`)

1. Criar Athena Workgroup com:
   - Output location configurado (bucket consume)
   - Encryption de resultados
   - Limit de bytes scanned (cost control)

2. (Opcional) Named Queries para facilitar uso:
   ```hcl
   resource "aws_athena_named_query" "loss_ratio" {
     name        = "Loss Ratio by LOB"
     workgroup   = aws_athena_workgroup.main.name
     database    = var.database_name
     query       = "SELECT ... (query do Loss Ratio)"
   }
   ```

### Módulo Alerting (`modules/alerting/`)

1. Criar SNS Topic para alertas de qualidade
2. (Opcional) Subscription de email via variável
3. Output: Topic ARN (para uso no Glue Job e Step Functions)

### Módulo Glue Catalog (`modules/glue-catalog/`)

1. Criar Database(s):
   - `syntheticgeneraldata_cleanse`
   - `syntheticgeneraldata_consume`

2. Criar Crawlers (ou tabelas manuais):
   - Crawler para PolicyData
   - Crawler para ClaimData
   - Crawler para quarantine

### Integração final em `main.tf`:
```hcl
module "athena" {
  source         = "../../modules/athena"
  environment    = var.environment
  consume_bucket = module.s3_data_lake.consume_bucket_name
  database_name  = module.glue_catalog.cleanse_database_name
}

module "alerting" {
  source      = "../../modules/alerting"
  environment = var.environment
  alert_email = var.alert_email
}

module "glue_catalog" {
  source         = "../../modules/glue-catalog"
  environment    = var.environment
  cleanse_bucket = module.s3_data_lake.cleanse_bucket_name
}
```

## Critérios de Aceite

- [ ] Athena Workgroup criado via Terraform
- [ ] SNS Topic criado via Terraform
- [ ] Glue Database(s) criados via Terraform
- [ ] Glue Crawler(s) criados via Terraform
- [ ] Todos os módulos integrados sem hardcode
- [ ] `terraform apply` cria TODA a infra (6 módulos) de uma vez
- [ ] Todos os recursos com tags obrigatórias

---

# Sub-desafio 3.5 — Multi-environment (dev + staging)

## Objetivo

Provar que a infraestrutura é replicável criando um segundo ambiente (staging) que usa os mesmos módulos com diferentes configurações.

## Pré-requisito

Sub-desafio 3.4 concluído (infra completa no dev).

## O que fazer

1. **Criar `environments/staging/`**:
   ```
   environments/staging/
   ├── main.tf            ← Idêntico ao dev (mesmos módulos)
   ├── variables.tf       ← Mesmas variáveis
   ├── terraform.tfvars   ← Valores DIFERENTES (staging)
   ├── outputs.tf
   └── backend.tf         ← State SEPARADO do dev
   ```

2. **Diferenças em `terraform.tfvars`**:
   ```hcl
   # dev/terraform.tfvars
   environment = "dev"
   alert_email = "dev-team@email.com"
   
   # staging/terraform.tfvars
   environment = "staging"
   alert_email = "qa-team@email.com"
   ```

3. **Backend separado**:
   ```hcl
   # staging/backend.tf
   terraform {
     backend "s3" {
       key = "environments/staging/terraform.tfstate"  # ← diferente do dev
       ...
     }
   }
   ```

4. **Criar o ambiente staging**:
   ```bash
   cd environments/staging
   terraform init
   terraform plan   # Deve mostrar recursos com prefix "staging-"
   terraform apply  # Cria tudo independente do dev
   ```

5. **Verificar independência**: Recursos do dev e staging NÃO se sobrepõem.

6. **Destruir staging** (contenção de custos):
   ```bash
   terraform destroy  # Remove tudo do staging, dev intacto
   ```

## Critérios de Aceite

- [ ] `environments/staging/` criado
- [ ] `terraform apply` em staging cria recursos separados do dev
- [ ] Naming convention diferencia ambientes (ex: `staging-insurancelake-...`)
- [ ] States armazenados em keys separadas (não conflitam)
- [ ] `terraform destroy` em staging NÃO afeta dev
- [ ] Módulos 100% reutilizados (zero duplicação de código)
- [ ] Diferença entre ambientes está APENAS no `terraform.tfvars`

---

# Sub-desafio 3.6 — Validação End-to-End

## Objetivo

Validar que o pipeline funciona identicamente ao que foi construído manualmente nos Sprints 1 e 2, agora provisionado inteiramente via Terraform.

## Pré-requisito

Sub-desafio 3.5 concluído.

## O que fazer

1. **Destruir tudo** no ambiente dev:
   ```bash
   cd environments/dev
   terraform destroy
   ```

2. **Recriar do zero**:
   ```bash
   terraform apply  # Deve recriar TUDO em < 10 minutos
   ```

3. **Upload dos scripts ETL** (via script auxiliar):
   ```bash
   ./scripts/sync-etl-scripts.ps1
   ```

4. **Upload dos dados de amostra**:
   ```bash
   ./scripts/load-sample-data.ps1
   ```

5. **Executar o pipeline** (Step Function ou trigger)

6. **Validar no Athena**:
   ```sql
   -- Mesma query do Sprint 1 — deve retornar os mesmos resultados
   SELECT * FROM syntheticgeneraldata_cleanse.policydata LIMIT 10;
   SELECT * FROM syntheticgeneraldata_cleanse.claimdata LIMIT 10;
   
   -- Loss Ratio
   SELECT line_of_business, 
          ROUND(SUM(incurred_amount) / NULLIF(SUM(earned_premium), 0) * 100, 2) as loss_ratio
   FROM ...
   ```

7. **Medir tempo**: Do `terraform apply` até query funcional = < 30 minutos (meta do CTO).

## Critérios de Aceite

- [ ] `terraform destroy` remove tudo sem recursos órfãos
- [ ] `terraform apply` recria tudo do zero sem erros
- [ ] Pipeline funciona identicamente ao Console (mesmos resultados no Athena)
- [ ] Loss Ratio retorna os mesmos valores do Sprint 1
- [ ] Tempo total (apply + upload + pipeline + query) < 30 minutos
- [ ] `terraform plan` após apply mostra "No changes" (estado consistente)
- [ ] Código passa em `terraform fmt` e `terraform validate`

---

## O que um Sênior Faria Diferente (aplicável a todo o Sprint 3)

1. **Usaria `terraform import`** — Importaria os recursos já existentes (criados no Console) ao invés de destruir e recriar. Menor risco em cenário real.

2. **Implementaria pre-commit hooks** — `terraform fmt`, `terraform validate`, `tflint` rodando automaticamente antes de cada commit.

3. **Planejaria o state splitting** — Em projetos maiores, separaria o state por módulo/domínio para reduzir blast radius de mudanças.

4. **Adicionaria cost estimation** — `infracost` no plan para saber o custo ANTES de aplicar.

5. **Documentaria dependências entre módulos** — Diagrama mostrando qual módulo depende de qual.

6. **Pensaria em DR (Disaster Recovery)** — Se a região cair, quanto tempo para recriar em outra? Com IaC, a resposta é "minutos".

---

## Referências Úteis

- [Terraform AWS Provider Documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Terraform Best Practices](https://www.terraform-best-practices.com/)
- [Terraform Module Structure](https://developer.hashicorp.com/terraform/language/modules/develop/structure)
- [S3 Backend Configuration](https://developer.hashicorp.com/terraform/language/settings/backends/s3)
- [AWS Glue Terraform Resources](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/glue_job)

---

## Entregáveis do Sprint 3 Completo

1. **Código Terraform completo** — Módulos + environments/dev funcional
2. **State remoto configurado** — Backend S3 + DynamoDB lock
3. **Demo de criação** — `terraform apply` cria tudo do zero
4. **Demo de destruição** — `terraform destroy` remove tudo limpo
5. **Evidência de replicabilidade** — staging cria ambiente independente
6. **README** — Instruções de uso para outro engenheiro operar
7. **ADR** — Documento explicando decisões de modularização e naming

---

*"Se eu pedir pra replicar aquilo em outra conta AWS, quanto tempo leva? Quero em menos de 30 minutos." — Marcos Vilela, CTO*

# Desafio 04 — Entrega Contínua

## Sprint 4 | Maturidade: Terraform + GitHub Actions (CI/CD) | Prazo simulado: 3 semanas

---

## Contexto de Negócio

### E-mail da Dra. Fernanda Lopes — Compliance

```
De: Fernanda Lopes <fernanda.lopes@seguratudo.com.br>
Para: marcos.vilela@seguratudo.com.br
CC: ricardo.tanaka@seguratudo.com.br, equipe-consultoria@consultoria.com
Assunto: RE: Auditoria Interna — Controle de Mudanças em Infraestrutura
Data: Segunda-feira, 10:33

Marcos,

Na última auditoria interna (relatório AI-2024-037), identificamos que 
mudanças na infraestrutura do data lake estão sendo feitas diretamente 
pelo time técnico, sem processo formal de aprovação.

Especificamente:
- Não há registro de QUEM alterou a infraestrutura
- Não há revisão prévia de QUAL mudança será feita
- Não há aprovação formal ANTES da mudança ser aplicada
- Não há rollback documentado caso algo dê errado

Entendo que o projeto está em fase de construção, mas para que possamos 
promover a solução para produção, precisamos de um processo que garanta:

1. Toda mudança é registrada (quem, quando, o quê)
2. Toda mudança é revisada por pelo menos outra pessoa antes de aplicar
3. O impacto da mudança é visível ANTES de ser executada
4. Há capacidade de reverter mudanças

O regulador (SUSEP) está cada vez mais atento à governança de TI das 
seguradoras. Precisamos demonstrar controle.

Fernanda Lopes
Compliance Officer — SeguraTudo Seguros
```

---

### Resposta do CTO no Teams

```
────────────────────────────────────────────────────────────────────
#projeto-datalake-seguratudo

Marcos Vilela (CTO) — Segunda, 11:15
@equipe-consultoria Vocês viram o email da Fernanda? Ela tem razão. 
Não podemos ir para produção com deploy manual.

Marcos Vilela (CTO) — Segunda, 11:16
O que eu quero:
- Engenheiro faz alteração no código Terraform
- Abre um Pull Request
- Automaticamente mostra o QUE vai mudar (terraform plan)
- Outro engenheiro revisa e aprova
- No merge, aplica automaticamente (terraform apply)
- Tudo registrado: quem fez, quem aprovou, o que mudou

Marcos Vilela (CTO) — Segunda, 11:17
Isso é CI/CD para infraestrutura. Sei que vocês usam GitHub Actions.
Implementem.

Marcos Vilela (CTO) — Segunda, 11:18
E uma coisa: se o plan mostrar que vai DESTRUIR algum recurso, 
eu quero que NÃO aplique automaticamente. Precisa de aprovação 
manual extra. Destruição acidental de dados é inadmissível.

Equipe de Consultoria — Segunda, 11:25
@marcos.vilela Perfeito. Sprint 4 será 100% focado nisso. 
Vamos implementar GitHub Actions com:
- Plan automático no PR (como comentário)
- Apply automático no merge para dev
- Apply com aprovação manual para staging/prod
- Proteção contra destroys acidentais

Marcos Vilela (CTO) — Segunda, 11:26
Ótimo. Na demo final, quero ver o fluxo completo: alguém abre PR, 
eu vejo o plan, aprovo, merge, e a infra atualiza sozinha.
────────────────────────────────────────────────────────────────────
```

---

## O Problema

O Terraform do Sprint 3 resolve o problema de replicabilidade, mas o deploy ainda é manual:
- O engenheiro roda `terraform apply` do laptop
- Não há revisão do que vai mudar
- Não há registro de quem fez qual deploy
- Se dois engenheiros fizerem apply simultaneamente, pode dar conflito
- Compliance não consegue auditar mudanças

---

## Estrutura dos Sub-desafios

```
4.1  Workflow de Plan (CI no PR)                → Feedback automático no PR
4.2  Workflow de Apply (CD no merge)            → Deploy automático
4.3  Autenticação OIDC (sem chaves estáticas)   → Segurança
4.4  Branch Protection + Environments           → Governança
4.5  Proteção contra Destroy                    → Safety net
4.6  Drift Detection (agendado)                 → Detectar mudanças manuais
```

---

# Sub-desafio 4.1 — Workflow de Plan (CI no Pull Request)

## Objetivo

Criar um workflow GitHub Actions que executa `terraform plan` automaticamente quando um PR é aberto, e posta o resultado como comentário no PR para revisão.

## O que fazer

1. **Criar `.github/workflows/terraform-plan.yml`**:
   - **Trigger**: Pull Request aberto ou atualizado contra branch `main`
   - **Steps**:
     1. Checkout do código
     2. Setup Terraform (usar `hashicorp/setup-terraform`)
     3. `terraform fmt -check` — Falha se código mal formatado
     4. `terraform validate` — Falha se config inválida
     5. `terraform init`
     6. `terraform plan -no-color -out=plan.tfplan`
     7. Capturar output do plan
     8. Postar como comentário no PR

2. **Postar comentário no PR** (usar `actions/github-script` ou similar):
   ```yaml
   - name: Post Plan to PR
     uses: actions/github-script@v7
     with:
       script: |
         const output = `#### Terraform Plan 📋
         \`\`\`
         ${process.env.PLAN_OUTPUT}
         \`\`\`
         *Pushed by: @${{ github.actor }}*`;
         
         github.rest.issues.createComment({
           issue_number: context.issue.number,
           owner: context.repo.owner,
           repo: context.repo.repo,
           body: output
         });
   ```

3. **Autenticação (temporária)**: Neste sub-desafio, pode usar GitHub Secrets com access keys. No 4.3 migraremos para OIDC.
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `AWS_REGION`

4. **Testar**:
   - Criar branch, modificar um `.tf` (ex: adicionar uma tag)
   - Abrir PR
   - Verificar que o workflow executa e posta o plan

## Critérios de Aceite

- [ ] Workflow `.github/workflows/terraform-plan.yml` criado
- [ ] PR aberto contra main dispara o workflow automaticamente
- [ ] `terraform fmt -check` falha o workflow se código não formatado
- [ ] `terraform validate` falha se configuração inválida
- [ ] Output do plan aparece como comentário no PR
- [ ] Reviewer consegue ver O QUE vai mudar antes de aprovar
- [ ] Workflow tem status visível no PR (✓ ou ✗)

## Dicas

- Use `hashicorp/setup-terraform@v3` com `terraform_wrapper: false` para capturar output
- O plan pode ser grande — considere truncar se > 65535 caracteres (limite do GitHub)
- Adicione `continue-on-error: true` no step de plan se quiser postar mesmo quando falha

---

# Sub-desafio 4.2 — Workflow de Apply (CD no Merge)

## Objetivo

Criar um workflow que executa `terraform apply` automaticamente quando um PR é mergeado na branch main, efetivamente fazendo deploy da infraestrutura.

## Pré-requisito

Sub-desafio 4.1 concluído.

## O que fazer

1. **Criar `.github/workflows/terraform-apply.yml`**:
   - **Trigger**: Push para branch `main` (resultado do merge)
   - **Steps**:
     1. Checkout do código
     2. Setup Terraform
     3. `terraform init`
     4. `terraform plan -out=plan.tfplan`
     5. `terraform apply plan.tfplan`
     6. Postar resumo no commit (opcional)

2. **Garantir idempotência**:
   - Se executar 2x sem mudanças, não deve ter efeito colateral
   - `terraform apply` de um plan vazio (no changes) deve ser OK

3. **Logging**:
   - Registrar quem fez o merge (está no evento do GitHub)
   - Registrar o commit SHA
   - Registrar se teve sucesso ou falha

4. **Testar**:
   - Mergear o PR do sub-desafio 4.1
   - Verificar que o workflow executa e aplica as mudanças
   - Verificar no Console AWS que o recurso foi alterado

## Critérios de Aceite

- [ ] Workflow `terraform-apply.yml` criado
- [ ] Merge para main dispara apply automaticamente
- [ ] Apply executa com sucesso e recursos são criados/atualizados
- [ ] Se não há mudanças (plan vazio), workflow passa sem efeito
- [ ] É possível rastrear QUAL commit causou qual mudança na infra
- [ ] State lock (DynamoDB) evita conflitos de execução simultânea

---

# Sub-desafio 4.3 — Autenticação OIDC (sem chaves estáticas)

## Objetivo

Migrar a autenticação de Access Keys (secrets) para OIDC, eliminando credenciais estáticas. Tokens são gerados dinamicamente por execução e expiram automaticamente.

## Pré-requisito

Sub-desafio 4.2 concluído (workflows funcionando com access keys).

## O que fazer

1. **Criar OIDC Identity Provider na AWS**:
   - Provider URL: `https://token.actions.githubusercontent.com`
   - Audience: `sts.amazonaws.com`

2. **Criar IAM Role com trust policy para GitHub**:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [{
       "Effect": "Allow",
       "Principal": {
         "Federated": "arn:aws:iam::ACCOUNT:oidc-provider/token.actions.githubusercontent.com"
       },
       "Action": "sts:AssumeRoleWithWebIdentity",
       "Condition": {
         "StringEquals": {
           "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
         },
         "StringLike": {
           "token.actions.githubusercontent.com:sub": "repo:OWNER/REPO:*"
         }
       }
     }]
   }
   ```

3. **Attach permissões** à role (as mesmas que o Terraform precisa):
   - S3, Glue, IAM, Athena, SNS, DynamoDB, Step Functions, Lambda, CloudWatch

4. **Atualizar workflows** para usar OIDC:
   ```yaml
   permissions:
     id-token: write
     contents: read
     pull-requests: write
   
   steps:
     - name: Configure AWS Credentials
       uses: aws-actions/configure-aws-credentials@v4
       with:
         role-to-assume: arn:aws:iam::ACCOUNT:role/GitHubActions-InsuranceLake-Deploy
         aws-region: us-east-1
   ```

5. **Remover access keys** dos GitHub Secrets (não são mais necessárias).

6. **Testar**: Workflows devem funcionar sem access keys.

   > Use o script `scripts/setup-github-oidc-role.sh` como referência.

## Critérios de Aceite

- [ ] OIDC Identity Provider configurado na AWS
- [ ] IAM Role criada com trust policy restrita ao repositório
- [ ] Workflows atualizados para usar `aws-actions/configure-aws-credentials` com OIDC
- [ ] Access keys removidas dos GitHub Secrets
- [ ] Plan e Apply funcionam sem credenciais estáticas
- [ ] Role segue least privilege
- [ ] Nenhuma credencial visível nos logs do workflow

## Segurança

- OIDC > Access Keys porque:
  - Tokens são temporários (expiram em 1h)
  - Não há secret para vazar ou rotacionar
  - Restrito ao repositório específico
  - Cada execução gera token único (auditável)

---

# Sub-desafio 4.4 — Branch Protection + GitHub Environments

## Objetivo

Configurar proteções que garantem governança: nenhuma mudança vai para main sem revisão, e deploys para staging/prod requerem aprovação explícita.

## Pré-requisito

Sub-desafio 4.3 concluído.

## O que fazer

1. **Configurar Branch Protection em `main`**:
   - Requer Pull Request para merge (no push direto)
   - Requer pelo menos 1 aprovação
   - Requer status checks passando: `terraform-plan` deve ser ✓
   - Requer branch atualizada com main (sem conflitos)
   - (Opcional) Requer assinatura de commits

2. **Criar GitHub Environments**:

   | Environment | Deploy | Proteções |
   |---|---|---|
   | `dev` | Automático no merge | Nenhuma (fast feedback) |
   | `staging` | Manual gate | Requer 1 aprovador |
   | `production` | Manual gate | Requer 2 aprovadores + delay 30min |

3. **Atualizar workflow de apply** para usar environment:
   ```yaml
   jobs:
     deploy-dev:
       environment: dev
       steps: ...
     
     deploy-staging:
       needs: deploy-dev
       environment: staging   # ← Requer aprovação no GitHub
       steps: ...
   ```

4. **Testar governança**:
   - Tentar push direto para main → deve ser bloqueado
   - Abrir PR sem plan passando → não pode mergear
   - Mergear → dev aplica automaticamente
   - Staging espera aprovação no GitHub UI

## Critérios de Aceite

- [ ] Branch `main` protegida contra push direto
- [ ] PR requer pelo menos 1 aprovação
- [ ] PR requer status check `terraform-plan` passando
- [ ] Environment `dev` aplica automaticamente
- [ ] Environment `staging` requer aprovação manual
- [ ] É impossível fazer deploy sem revisão de código
- [ ] Todo deploy tem registro: quem fez PR, quem aprovou, quando

---

# Sub-desafio 4.5 — Proteção contra Destroy

## Objetivo

Implementar safety net: se o `terraform plan` mostra que recursos serão destruídos, o apply NÃO executa automaticamente. Requer aprovação manual extra.

## Pré-requisito

Sub-desafio 4.4 concluído.

## O que fazer

1. **Detectar destroys no plan**:
   ```yaml
   - name: Check for Destroys
     id: check-destroy
     run: |
       terraform show -json plan.tfplan | jq '.resource_changes[] | select(.change.actions[] == "delete")' > destroys.json
       if [ -s destroys.json ]; then
         echo "has_destroy=true" >> $GITHUB_OUTPUT
         echo "⚠️ Plan contains resource deletions!"
       else
         echo "has_destroy=false" >> $GITHUB_OUTPUT
       fi
   ```

2. **Bloquear apply se tem destroy**:
   ```yaml
   - name: Apply (safe)
     if: steps.check-destroy.outputs.has_destroy == 'false'
     run: terraform apply plan.tfplan
   
   - name: Require Approval for Destroy
     if: steps.check-destroy.outputs.has_destroy == 'true'
     environment: production-approval  # ← Gate manual
     run: terraform apply plan.tfplan
   ```

3. **Adicionar label no PR** quando plan tem destroy:
   ```yaml
   - name: Add Destroy Label
     if: steps.check-destroy.outputs.has_destroy == 'true'
     uses: actions/github-script@v7
     with:
       script: |
         github.rest.issues.addLabels({
           owner: context.repo.owner,
           repo: context.repo.repo,
           issue_number: context.issue.number,
           labels: ['⚠️ has-destroy']
         });
   ```

4. **Testar**:
   - Criar PR que adiciona um recurso → apply normal
   - Criar PR que remove um recurso → bloqueado, pede aprovação
   - Aprovar manualmente → apply executa

## Critérios de Aceite

- [ ] Plan com destroy é detectado automaticamente
- [ ] Label `⚠️ has-destroy` adicionado ao PR quando há destroy
- [ ] Apply NÃO executa automaticamente quando tem destroy
- [ ] Apply COM destroy requer aprovação via GitHub Environment
- [ ] Apply SEM destroy executa normalmente (sem bloqueio)
- [ ] É impossível destruir recursos acidentalmente sem aprovação

---

# Sub-desafio 4.6 — Drift Detection (Agendado)

## Objetivo

Criar um workflow agendado que detecta se alguém modificou a infraestrutura manualmente (fora do Terraform). Se houver "drift", abre uma issue automaticamente.

## Pré-requisito

Sub-desafios 4.1 a 4.5 concluídos.

## O que fazer

1. **Criar `.github/workflows/terraform-drift.yml`**:
   ```yaml
   name: Terraform Drift Detection
   
   on:
     schedule:
       - cron: '0 8 * * 1-5'  # Seg-Sex às 8h UTC
     workflow_dispatch: {}     # Permite execução manual
   
   jobs:
     detect-drift:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: hashicorp/setup-terraform@v3
         - uses: aws-actions/configure-aws-credentials@v4
           with:
             role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
             aws-region: us-east-1
         
         - name: Terraform Init
           run: terraform init
           working-directory: terraform/environments/dev
         
         - name: Detect Drift
           id: plan
           run: terraform plan -detailed-exitcode -no-color
           working-directory: terraform/environments/dev
           continue-on-error: true
         
         - name: Open Issue if Drift Detected
           if: steps.plan.outcome == 'failure'
           uses: actions/github-script@v7
           with:
             script: |
               github.rest.issues.create({
                 owner: context.repo.owner,
                 repo: context.repo.repo,
                 title: '🚨 Infrastructure Drift Detected',
                 body: `## Drift detectado!\n\nAlguém modificou a infra fora do Terraform.\n\n**Ação necessária:** Investigue e corrija via PR.\n\nDetectado em: ${new Date().toISOString()}`,
                 labels: ['drift', 'infrastructure']
               });
   ```

2. **`-detailed-exitcode` behavior**:
   - Exit 0 = no changes (tudo OK)
   - Exit 1 = error
   - Exit 2 = changes detected (DRIFT!)

3. **Testar**:
   - Fazer uma mudança manual no Console (ex: adicionar tag a um bucket)
   - Executar o workflow manualmente (`workflow_dispatch`)
   - Verificar que issue é aberta com detalhes do drift

## Critérios de Aceite

- [ ] Workflow `terraform-drift.yml` criado
- [ ] Executa automaticamente no schedule (ou manual via dispatch)
- [ ] Se não há drift: nada acontece (silencioso)
- [ ] Se há drift: issue aberta automaticamente
- [ ] Issue contém informação útil (o que mudou, quando detectou)
- [ ] Labels aplicados na issue para fácil filtro
- [ ] Demonstração: mudança manual detectada e reportada

---

## O que um Sênior Faria Diferente (aplicável a todo o Sprint 4)

1. **Implementaria cost estimation no PR** — `infracost` como step adicional. Reviewer vê O QUE muda E QUANTO custa.

2. **Adicionaria testes de infraestrutura** — `terratest` ou `terraform test` validando que a infra criada funciona.

3. **Criaria workflow de rollback** — Botão manual que restaura o state anterior.

4. **Implementaria multi-environment promotion** — dev → staging → prod com o MESMO plan.

5. **Configuraria Slack/Teams notification** — Plan e apply enviados para canal do projeto.

6. **Usaria policy as code** — OPA ou Sentinel para garantir que PRs não violem regras (ex: "nunca criar S3 público").

---

## Referências Úteis

- [GitHub Actions — Workflow Syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)
- [Terraform GitHub Actions](https://github.com/hashicorp/setup-terraform)
- [GitHub OIDC with AWS](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)
- [GitHub Environments](https://docs.github.com/en/actions/deployment/targeting-different-environments/using-environments-for-deployment)
- [Terraform Plan — Machine-Readable Output](https://developer.hashicorp.com/terraform/cli/commands/plan#machine-readable-ui)

---

## Entregáveis do Sprint 4 Completo

1. **Workflows GitHub Actions** — Plan, Apply, Drift Detection
2. **OIDC configurado** — IAM Identity Provider + Role
3. **Branch protections** — main protegida
4. **Demo do fluxo completo** — PR → Plan → Approve → Merge → Apply
5. **Demo de proteção** — PR com destroy requer aprovação extra
6. **Evidência de drift detection** — Mudança manual detectada e issue aberta
7. **README atualizado** — Como funciona a esteira para novos membros
8. **Diagrama do fluxo** — Visual do ciclo completo

---

## Resultado Final

Ao completar este sprint, você terá:

- **Uma esteira de infraestrutura production-grade** — Qualquer mudança passa por revisão e é aplicada automaticamente
- **Audit trail completo** — Toda mudança rastreável até o PR que a originou
- **Governança** — Compliance pode demonstrar ao regulador que há controle
- **Operação independente** — Qualquer membro do time pode operar seguindo o processo

---

*"Se o plan mostrar que vai DESTRUIR algum recurso, eu quero que NÃO aplique automaticamente." — Marcos Vilela, CTO*

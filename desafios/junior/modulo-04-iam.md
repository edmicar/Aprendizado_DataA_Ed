# Módulo 04 — IAM: Permissões e Segurança

## Objetivo: Entender como controlar quem pode fazer o quê na AWS

---

## O que é IAM?

IAM (Identity and Access Management) é o sistema de **permissões** da AWS. Ele responde:
- **Quem** pode acessar? (Users, Roles, Services)
- **O quê** pode acessar? (S3, Glue, Athena...)
- **Como** pode acessar? (Ler, escrever, deletar...)

Sem IAM configurado corretamente, serviços não funcionam (Glue não lê S3, Athena não acessa Catalog, etc).

---

## Contexto

Seu líder:

> "Nos próximos módulos você vai criar um Glue Job. Mas o Glue não consegue ler o S3 por padrão — precisa de uma Role com permissão. Quero que você crie essa Role antes, para entender como permissões funcionam. Sem isso, nada roda."

---

## Conceitos-Chave

| Conceito | O que é | Analogia |
|---|---|---|
| **User** | Pessoa ou aplicação com credenciais | Seu login no computador |
| **Role** | Identidade que serviços assumem | Crachá temporário de acesso |
| **Policy** | Documento que define permissões | Lista de regras ("pode X, não pode Y") |
| **Principal** | Quem está pedindo acesso | Quem está mostrando o crachá |
| **Action** | O que está tentando fazer | "ler arquivo", "criar bucket" |
| **Resource** | Sobre o quê | "este bucket específico" |
| **Effect** | Permite ou nega | "Allow" ou "Deny" |

---

## Passo a Passo

### Passo 1: Acessar IAM

1. Console AWS → barra de busca → **"IAM"**
2. Clique em **"IAM"**

---

### Passo 2: Criar a Policy (permissões)

Antes de criar a Role, vamos definir O QUE ela pode fazer:

1. Menu lateral → **"Policies"** → **"Create policy"**
2. Selecione a aba **"JSON"**
3. Cole esta policy:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "ReadFromCollectBucket",
            "Effect": "Allow",
            "Action": [
                "s3:GetObject",
                "s3:ListBucket"
            ],
            "Resource": [
                "arn:aws:s3:::jr-insurancelake-*-collect",
                "arn:aws:s3:::jr-insurancelake-*-collect/*"
            ]
        },
        {
            "Sid": "WriteToDestBuckets",
            "Effect": "Allow",
            "Action": [
                "s3:PutObject",
                "s3:DeleteObject"
            ],
            "Resource": [
                "arn:aws:s3:::jr-insurancelake-*-cleanse/*",
                "arn:aws:s3:::jr-insurancelake-*-consume/*"
            ]
        },
        {
            "Sid": "GlueCatalogAccess",
            "Effect": "Allow",
            "Action": [
                "glue:GetDatabase",
                "glue:GetTable",
                "glue:GetTables",
                "glue:CreateTable",
                "glue:UpdateTable"
            ],
            "Resource": "*"
        },
        {
            "Sid": "CloudWatchLogs",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": "arn:aws:logs:*:*:*"
        }
    ]
}
```

4. Clique **"Next"**
5. Nome: `jr-insurancelake-glue-policy`
6. Descrição: "Permite ao Glue ler collect, escrever cleanse/consume, acessar catalog"
7. Clique **"Create policy"**

---

### Passo 3: Criar a Role

1. Menu lateral → **"Roles"** → **"Create role"**
2. **Trusted entity type:** AWS service
3. **Service:** Glue
4. Clique **"Next"**
5. **Policies:** Busque e selecione `jr-insurancelake-glue-policy` (a que acabou de criar)
6. Clique **"Next"**
7. **Role name:** `jr-insurancelake-glue-role`
8. Clique **"Create role"**

✅ **Validação:** A role aparece na lista com a policy attachada.

---

### Passo 4: Entender o que Você Fez

Abra a role e observe:

**Trust Policy** (quem pode assumir esta role):
```json
{
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": { "Service": "glue.amazonaws.com" },
        "Action": "sts:AssumeRole"
    }]
}
```

Isso diz: "O serviço Glue pode assumir esta role." Nenhum humano pode — só o Glue.

**Permissions** (o que a role pode fazer):
- ✅ Ler arquivos do bucket collect
- ✅ Escrever arquivos nos buckets cleanse/consume
- ✅ Acessar o Glue Catalog (criar/atualizar tabelas)
- ✅ Escrever logs no CloudWatch
- ❌ NÃO pode deletar buckets
- ❌ NÃO pode acessar outros serviços
- ❌ NÃO pode ser usada por outros serviços

---

## Princípio: Least Privilege (Menor Privilégio)

> "Dê apenas as permissões MÍNIMAS necessárias para a tarefa funcionar."

**Errado:** `"Action": "*", "Resource": "*"` (permite tudo em tudo)
**Certo:** Listar exatamente quais ações, em quais recursos

Por quê? Se uma credencial vazar ou um serviço for comprometido, o dano é limitado.

---

## Conceitos Aprendidos

| Conceito | Exemplo neste módulo |
|---|---|
| Policy (JSON) | Define: "pode ler S3, escrever S3, acessar Catalog" |
| Role | `jr-insurancelake-glue-role` — identidade para o Glue usar |
| Trust policy | "Só o serviço Glue pode assumir esta role" |
| Least privilege | Apenas Actions necessárias, apenas Resources específicos |
| ARN | Identificador único de recurso (`arn:aws:s3:::bucket-name/*`) |

---

## Resultado Esperado

```
IAM
├── Policy: jr-insurancelake-glue-policy
│   ├── s3:GetObject (collect bucket)
│   ├── s3:PutObject (cleanse/consume buckets)
│   ├── glue:GetTable, CreateTable...
│   └── logs:PutLogEvents
└── Role: jr-insurancelake-glue-role
    ├── Trusted: glue.amazonaws.com
    └── Attached: jr-insurancelake-glue-policy
```

---

## Próximo Módulo

➡️ `modulo-05-cloudwatch.md` — Ver o que está acontecendo: logs, métricas, alertas

---

*"IAM é chato mas é o que te salva quando algo dá errado. Configura direito ANTES de precisar." — Líder técnico*

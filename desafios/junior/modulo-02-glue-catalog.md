# Módulo 02 — Glue Data Catalog: Registrar Dados como Tabela

## Objetivo: Fazer o AWS "enxergar" seu CSV como uma tabela com colunas e tipos

---

## O que é o Glue Data Catalog?

Quando você coloca um CSV no S3, ele é só um arquivo. A AWS não sabe que tem colunas, tipos, ou que pode ser consultado via SQL. O **Glue Data Catalog** é o "dicionário" que diz à AWS:

> "Este arquivo no S3 é uma tabela chamada `policydata`, com estas colunas, nestes tipos."

Depois que registrar, qualquer serviço (Athena, Glue, Redshift) sabe onde o dado está e como ler.

Conceitos:
- **Database** = agrupamento de tabelas (como um schema no Postgres)
- **Table** = metadados sobre um arquivo/conjunto de arquivos no S3
- **Crawler** = robô que olha o arquivo no S3 e descobre o schema automaticamente

---

## Contexto

Seu líder:

> "Agora que o CSV está no S3, preciso que você registre ele no Catalog. Pode usar Crawler ou fazer manual. Com Crawler é mais rápido — ele olha o CSV e descobre as colunas sozinho."

---

## Passo a Passo

### Passo 1: Acessar o Glue

1. Console AWS → barra de busca → digite **"Glue"**
2. Clique em **"AWS Glue"**
3. No menu lateral, em **"Data Catalog"**, clique em **"Databases"**

---

### Passo 2: Criar Database

1. Clique em **"Add database"**
2. Nome: `jr_insurancelake`
3. Descrição (opcional): "Database de formação junior - apólices de seguro"
4. Clique em **"Create database"**

✅ **Validação:** Database aparece na lista.

---

### Passo 3: Criar Crawler

O Crawler vai olhar o CSV no S3 e descobrir as colunas automaticamente.

1. Menu lateral → **"Crawlers"**
2. Clique em **"Create crawler"**
3. **Nome:** `jr-insurancelake-policy-crawler`
4. Clique em **"Next"**
5. **Data source:**
   - Clique em "Add a data source"
   - Data store: **S3**
   - S3 path: Navegue até `s3://jr-insurancelake-{seu-nome}-collect/SyntheticGeneralData/PolicyData/`
   - Clique em "Add an S3 data source"
6. Clique em **"Next"**
7. **IAM Role:**
   - Selecione **"Create new IAM role"**
   - Nome sugerido: `jr-insurancelake-crawler-role`
   - A AWS vai criar a role com as permissões necessárias automaticamente
8. Clique em **"Next"**
9. **Target database:**
   - Database: selecione `jr_insurancelake`
   - Table name prefix: (deixe vazio)
10. Clique em **"Next"** → **"Create crawler"**

---

### Passo 4: Executar o Crawler

1. Selecione o crawler na lista
2. Clique em **"Run"**
3. Aguarde 1-2 minutos (status vai de "Starting" → "Running" → "Succeeded")

✅ **Validação:** Na coluna "Tables added" deve aparecer **1**.

---

### Passo 5: Verificar a Tabela Criada

1. Menu lateral → **"Tables"** (dentro de Data Catalog)
2. Você deve ver uma tabela chamada `policydata` (ou `policy_data`)
3. Clique nela para ver o schema

Você deve ver algo como:

| Column | Type | Comment |
|---|---|---|
| policynumber | string | |
| effectivedate | string | |
| expirationdate | string | |
| writtenpremiumamount | double | |
| earnedpremium | double | |
| neworrenewal | string | |
| lineofbusiness | string | |
| state | string | |
| insuredname | string | |

⚠️ **Nota:** O Crawler provavelmente registrou datas como `string` (porque o formato MM/DD/YYYY não é ISO). Isso é normal — no módulo de ETL (pleno) você corrige os tipos.

---

### Passo 6: Verificar Detalhes

Na página da tabela, observe:
- **Location:** aponta para o path S3 onde o CSV está
- **Input format:** `org.apache.hadoop.mapred.TextInputFormat`
- **Serde:** `org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe` (= CSV)
- **Classification:** `csv`
- **Records:** 10

---

## Conceitos Aprendidos

| Conceito | O que é | Analogia |
|---|---|---|
| Data Catalog | Dicionário central de metadados | Catálogo de uma biblioteca |
| Database | Agrupamento lógico de tabelas | Schema no PostgreSQL |
| Table (no Catalog) | Metadados que apontam para dados no S3 | VIEW em banco de dados |
| Crawler | Robô que descobre schema olhando o arquivo | `DESCRIBE` automático |
| Schema | Lista de colunas + tipos | Header + tipos de cada coluna |
| SerDe | Serializer/Deserializer (como ler o formato) | Parser de CSV |

---

## Resultado Esperado

```
Glue Data Catalog
└── Database: jr_insurancelake
    └── Table: policydata
        ├── Location: s3://jr-insurancelake-joao-collect/SyntheticGeneralData/PolicyData/
        ├── Format: CSV
        ├── Columns: 9
        └── Records: 10
```

---

## Desafio Extra

1. Edite a tabela manualmente: troque o tipo de `writtenpremiumamount` de `string` para `double`
2. Adicione uma descrição para cada coluna (Documentation)
3. Crie um segundo crawler para `claim-data.csv` (se fez o upload no módulo anterior)

---

## Próximo Módulo

➡️ `modulo-03-athena.md` — Agora que a tabela existe no Catalog, vamos CONSULTAR os dados com SQL!

---

*"O Catalog é o 'Google Maps' dos dados. Sem ele, ninguém sabe onde nada está." — Líder técnico*

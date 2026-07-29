# Módulo 01 — Amazon S3: Seu Primeiro Lugar para Guardar Dados

## Objetivo: Criar um bucket, fazer upload de um arquivo, e entender a estrutura

---

## O que é o S3?

O Amazon S3 (Simple Storage Service) é como um **HD infinito na nuvem**. Você guarda qualquer arquivo lá: CSVs, Parquets, imagens, backups, o que quiser.

Conceitos importantes:
- **Bucket** = pasta principal (como um drive)
- **Object** = qualquer arquivo dentro do bucket
- **Key** = o caminho do arquivo (ex: `dados/apólices/2024/policy-data.csv`)
- **Região** = onde fisicamente o dado fica (ex: `us-east-1` = Virginia, EUA)

---

## Contexto

Seu líder técnico te pediu:

> "Cria um bucket chamado `jr-insurancelake-collect` e coloca o arquivo `policy-data.csv` lá dentro, numa pasta organizada. Preciso acessar depois via Athena."

---

## Passo a Passo

### Passo 1: Acessar o Console S3

1. Abra o Console AWS: https://console.aws.amazon.com
2. Na barra de busca no topo, digite **"S3"**
3. Clique em **"S3"** nos resultados
4. Você verá a lista de buckets (provavelmente vazia)

---

### Passo 2: Criar o Bucket

1. Clique no botão **"Create bucket"** (laranja)
2. Preencha:
   - **Bucket name:** `jr-insurancelake-{seu-nome}-collect`
     - (Ex: `jr-insurancelake-joao-collect`)
     - Nomes de bucket são GLOBAIS e ÚNICOS na AWS inteira
   - **Region:** `us-east-1` (US East - N. Virginia)
3. Em **"Block Public Access settings":**
   - Deixe TUDO marcado (bloqueado) ✅
   - Nunca exponha dados ao público
4. Em **"Bucket Versioning":**
   - Selecione **Enable**
   - Isso permite recuperar versões antigas de arquivos
5. Deixe o restante como padrão
6. Clique em **"Create bucket"**

✅ **Validação:** Seu bucket aparece na lista com status verde.

---

### Passo 3: Criar a Estrutura de Pastas

No S3, "pastas" são apenas prefixos no nome do arquivo. Mas vamos criar para organizar:

1. Clique no nome do seu bucket
2. Clique em **"Create folder"**
3. Nome: `SyntheticGeneralData`
4. Clique em **"Create folder"**
5. Entre na pasta `SyntheticGeneralData`
6. Crie outra pasta: `PolicyData`

Resultado: `s3://jr-insurancelake-joao-collect/SyntheticGeneralData/PolicyData/`

---

### Passo 4: Upload do Arquivo

1. Navegue até a pasta `PolicyData` no Console
2. Clique em **"Upload"**
3. Clique em **"Add files"**
4. Selecione o arquivo `sample-data/policy-data.csv` do seu computador
5. Clique em **"Upload"**
6. Aguarde — deve aparecer "Upload succeeded"

✅ **Validação:** Clique no arquivo. Você verá:
- Tamanho: ~600 bytes
- Tipo: text/csv
- URI: `s3://jr-insurancelake-joao-collect/SyntheticGeneralData/PolicyData/policy-data.csv`

---

### Passo 5: Visualizar o Conteúdo

1. Selecione o arquivo `policy-data.csv`
2. Clique em **"Actions" → "Query with S3 Select"**
3. Em "Input settings":
   - Format: CSV
   - Delimiter: Comma
   - First line: "Include as column headers"
4. Em "SQL expression", coloque:
   ```sql
   SELECT * FROM s3object LIMIT 5
   ```
5. Clique em **"Run SQL query"**

✅ **Validação:** Você vê as 5 primeiras linhas dos dados no browser!

---

## Conceitos Aprendidos

| Conceito | O que é | Analogia |
|---|---|---|
| Bucket | Container principal de armazenamento | Um HD externo na nuvem |
| Object | Um arquivo dentro do bucket | Um arquivo no HD |
| Key | Caminho completo do arquivo | `C:\Users\joao\documentos\arquivo.csv` |
| Prefix | "Pasta" (é só o caminho antes do nome) | `SyntheticGeneralData/PolicyData/` |
| Block Public Access | Regra que impede acesso externo | Cadeado no HD |
| Versioning | Guardar versões anteriores de cada arquivo | Ctrl+Z para arquivos |

---

## Boas Práticas que Você Já Usou

1. ✅ **Block public access** — Dados nunca devem ser públicos por padrão
2. ✅ **Versionamento** — Se alguém sobrescrever o arquivo, a versão anterior existe
3. ✅ **Naming convention** — `{nível}-{projeto}-{camada}` é previsível e legível
4. ✅ **Estrutura de pastas** — `Database/Tabela/arquivo.csv` organiza para automação futura

---

## Resultado Esperado

Ao final deste módulo, você tem:

```
s3://jr-insurancelake-joao-collect/
└── SyntheticGeneralData/
    └── PolicyData/
        └── policy-data.csv     ← 10 apólices de seguro
```

---

## Desafio Extra (opcional)

Se terminou rápido, tente:
1. Crie mais 2 buckets: `-cleanse` e `-consume` (mesma config)
2. Faça upload do `claim-data.csv` em `SyntheticGeneralData/ClaimData/`
3. Explore a aba "Metrics" do bucket — quanto espaço está usando?

---

## Próximo Módulo

➡️ `modulo-02-glue-catalog.md` — Registrar esses dados como uma "tabela" no catálogo da AWS

---

*"O S3 é onde tudo começa. Se o dado não está no S3, ele não existe para o Data Lake." — Líder técnico*

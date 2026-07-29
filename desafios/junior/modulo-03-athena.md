# Módulo 03 — Amazon Athena: Consultar Dados com SQL

## Objetivo: Fazer queries SQL direto nos dados que estão no S3

---

## O que é o Athena?

O Amazon Athena é um serviço **serverless** que permite fazer **queries SQL** sobre dados armazenados no S3. Não precisa de servidor, não precisa instalar banco de dados, não precisa carregar dados para lugar nenhum.

Funciona assim:
1. Dado está no S3 (CSV, Parquet, JSON...)
2. Tabela registrada no Glue Catalog (módulo anterior)
3. Você abre o Athena, escreve SQL, e recebe resultados em segundos

**Custo:** Paga por quantidade de dados escaneados (~$5 por TB lido). Com 10 linhas de CSV, custo ≈ R$ 0.

---

## Contexto

Seu líder:

> "Perfeito, o dado está no S3 e no Catalog. Agora abre o Athena e me diz: quantas apólices temos por estado? E qual o prêmio médio por ramo? Se conseguir me responder isso em 30 segundos, já vale mais que o processo manual que leva 3 dias."

---

## Passo a Passo

### Passo 1: Acessar o Athena

1. Console AWS → barra de busca → **"Athena"**
2. Clique em **"Amazon Athena"**
3. Na primeira vez, vai pedir para configurar o output location:
   - Clique em **"Settings"** (ou "Edit settings")
   - Em "Query result location": digite `s3://jr-insurancelake-{seu-nome}-collect/athena-results/`
   - Clique em **"Save"**

---

### Passo 2: Selecionar Database

1. No painel esquerdo, em **"Database"**, selecione `jr_insurancelake`
2. Você deve ver a tabela `policydata` listada abaixo

---

### Passo 3: Primeira Query — Ver tudo

No editor de query, digite e clique **"Run"** (ou Ctrl+Enter):

```sql
SELECT * FROM policydata LIMIT 10;
```

✅ **Validação:** Você vê todas as 10 linhas com todas as colunas.

**Resultado esperado:**

| policynumber | effectivedate | writtenpremiumamount | lineofbusiness | state |
|---|---|---|---|---|
| POL-2024-001 | 01/15/2024 | 12000.0 | Auto | SP |
| POL-2024-002 | 02/01/2024 | 8500.0 | Auto | RJ |
| ... | | | | |

---

### Passo 4: Apólices por Estado

```sql
SELECT state, COUNT(*) as total_apolices, SUM(writtenpremiumamount) as premio_total
FROM policydata
GROUP BY state
ORDER BY premio_total DESC;
```

**Resultado esperado:**

| state | total_apolices | premio_total |
|---|---|---|
| SP | 4 | 94000.0 |
| RJ | 2 | 40500.0 |
| MG | 1 | 15000.0 |
| PR | 1 | 11000.0 |
| RS | 1 | 9800.0 |
| BA | 1 | 7500.0 |

---

### Passo 5: Prêmio Médio por Ramo

```sql
SELECT lineofbusiness, 
       COUNT(*) as apolices,
       ROUND(AVG(writtenpremiumamount), 2) as premio_medio,
       SUM(writtenpremiumamount) as premio_total
FROM policydata
GROUP BY lineofbusiness
ORDER BY premio_total DESC;
```

**Resultado esperado:**

| lineofbusiness | apolices | premio_medio | premio_total |
|---|---|---|---|
| Business | 2 | 38500.0 | 77000.0 |
| Home | 3 | 17600.0 | 52800.0 |
| Auto | 4 | 9625.0 | 38500.0 |

---

### Passo 6: New vs Renewal

```sql
SELECT neworrenewal, COUNT(*) as qty, ROUND(AVG(writtenpremiumamount), 2) as avg_premium
FROM policydata
GROUP BY neworrenewal;
```

| neworrenewal | qty | avg_premium |
|---|---|---|
| New | 5 | 20100.0 |
| Renewal | 5 | 13560.0 |

**Insight:** Apólices novas têm ticket 48% maior que renovações.

---

### Passo 7: Query Mais Complexa — Top 3 Apólices

```sql
SELECT policynumber, insuredname, lineofbusiness, writtenpremiumamount
FROM policydata
ORDER BY writtenpremiumamount DESC
LIMIT 3;
```

| policynumber | insuredname | lineofbusiness | writtenpremiumamount |
|---|---|---|---|
| POL-2024-005 | Tech Solutions Ltda | Business | 45000.0 |
| POL-2024-008 | Empresa ABC SA | Business | 32000.0 |
| POL-2024-003 | Carlos Oliveira | Home | 25000.0 |

---

## Conceitos Aprendidos

| Conceito | O que é |
|---|---|
| Serverless | Não precisa provisionar/gerenciar servidor |
| Query engine | Motor que executa SQL sobre dados |
| Data scanned | Quanto dado o Athena leu para responder (impacta custo) |
| Result location | Onde o Athena salva o resultado da query (CSV) |
| Workgroup | Agrupamento de configurações (output, limites, etc.) |

---

## Boas Práticas

1. ✅ **Use LIMIT** durante desenvolvimento — não escaneia dados à toa
2. ✅ **Use Parquet ao invés de CSV** — comprime dados 10x, reduz custo 10x (você aprenderá no pleno)
3. ✅ **Particione dados** — separar por `year/month` faz queries lerem menos (futuro)
4. ✅ **Salve queries frequentes** — Athena tem "Saved queries" para reutilizar

---

## Resultado Esperado

Você consegue responder em **segundos** perguntas que antes levavam dias:
- Quantas apólices por estado? → `GROUP BY state`
- Prêmio médio por ramo? → `AVG() GROUP BY lineofbusiness`
- Maiores apólices? → `ORDER BY ... DESC LIMIT N`

---

## Desafio Extra

1. Escreva uma query que mostra apenas apólices de **SP** com prêmio **> 20.000**
2. Calcule o prêmio total de apólices **Renewal** no estado **RJ**
3. Se criou a tabela de claims no módulo anterior, tente fazer um **JOIN** entre apólices e sinistros:
   ```sql
   SELECT p.policynumber, p.lineofbusiness, c.claimtype, c.accidentyeartotalincurredamount
   FROM policydata p
   JOIN claimdata c ON p.policynumber = c.policynumber;
   ```

---

## Próximo Módulo

➡️ `modulo-04-iam.md` — Entender permissões: quem pode acessar o quê, e por quê isso importa

---

*"SQL no Athena é como ter um banco de dados infinito que você não precisa gerenciar. Só escreve a query e vai." — Líder técnico*

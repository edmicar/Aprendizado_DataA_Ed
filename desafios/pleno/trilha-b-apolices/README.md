# Trilha B — Apólices (Policies)

## Seu Domínio: "Quanto estamos ganhando e de quem?"

---

## O Primeiro Dia

Ricardo te puxa para um café no corredor:

> "Olha, vou ser honesto. Das 5 trilhas, a sua é a mais crítica. Se a tabela de apólices estiver errada, o Loss Ratio do engenheiro A está errado, o billing do C não bate, e o D não sabe o que converteu. Você é o alicerce de tudo."

Pausa.

> "O Guidewire exporta as datas no formato americano: mês/dia/ano. Se você inverter, janeiro vira mês 15 e o pipeline quebra. Na última vez que fizemos migração, 3.000 apólices ficaram com data de expiração ANTES da data de efetivação. Parecia que o contrato terminava antes de começar. Ninguém percebeu por 2 meses."

---

## O que é uma Apólice

A **apólice** é o contrato de seguro. É o documento que diz: "Se acontecer X, a seguradora paga Y."

| Termo | Significado | No dado |
|---|---|---|
| **Policy Number** | Identificador único do contrato | `PolicyNumber` |
| **Effective Date** | Quando o seguro começa a valer | `EffectiveDate` |
| **Expiration Date** | Quando o seguro expira | `ExpirationDate` |
| **Written Premium** | Valor total cobrado pelo período inteiro | `WrittenPremiumAmount` |
| **Earned Premium** | Parte do prêmio proporcional ao tempo já decorrido | `EarnedPremium` |
| **New/Renewal** | Se é contrato novo ou renovação de existente | `NewOrRenewal` |
| **Line of Business** | Ramo: Auto, Home, Business | `LineOfBusiness` |

**Exemplo:** Apólice auto de R$ 12.000 por 12 meses. Após 6 meses, o prêmio "ganho" é R$ 6.000 (metade do tempo já passou).

---

## Seus Dados

### `sample-data/policy-data.csv` — 10 apólices

| PolicyNumber | Effective | Expiration | Written (R$) | Earned (R$) | Type | LOB | State |
|---|---|---|---|---|---|---|---|
| POL-2024-001 | 01/15/2024 | 01/15/2025 | 12.000 | 6.000 | New | Auto | SP |
| POL-2024-002 | 02/01/2024 | 02/01/2025 | 8.500 | 4.958 | Renewal | Auto | RJ |
| POL-2024-003 | 01/01/2024 | 01/01/2025 | 25.000 | 12.500 | New | Home | SP |
| POL-2024-004 | 03/15/2024 | 03/15/2025 | 15.000 | 6.250 | Renewal | Auto | MG |
| POL-2024-005 | 01/01/2024 | 01/01/2025 | 45.000 | 22.500 | New | Business | SP |
| POL-2024-006 | 04/01/2024 | 04/01/2025 | 9.800 | 3.267 | Renewal | Home | RS |
| POL-2024-007 | 02/15/2024 | 02/15/2025 | 11.000 | 5.958 | New | Auto | PR |
| POL-2024-008 | 01/01/2024 | 01/01/2025 | 32.000 | 16.000 | Renewal | Business | RJ |
| POL-2024-009 | 05/01/2024 | 05/01/2025 | 7.500 | 1.875 | New | Auto | BA |
| POL-2024-010 | 03/01/2024 | 03/01/2025 | 18.000 | 6.000 | Renewal | Home | SP |

### Observações sobre os dados

- **Datas em formato MM/DD/YYYY** — o Guidewire é americano. `01/15/2024` = 15 de janeiro. CUIDADO: não inverter.
- **Auto domina a carteira** (4 de 10) — reflete a realidade brasileira (42% do mercado)
- **SP concentra** — 4 apólices em São Paulo (32% do mercado nacional)
- **Earned Premium varia** — depende de quanto tempo já passou desde o início da apólice
- **Business tem ticket alto** — R$ 45k e R$ 32k vs ~R$ 10k de Auto

---

## Resultados Esperados

### Após Sprint 1 — Resumo por Ramo

```
SELECT line_of_business, COUNT(*) as policies,
       SUM(written_premium) as total_written, SUM(earned_premium) as total_earned,
       AVG(written_premium) as avg_premium
FROM policydata GROUP BY line_of_business;
```

| line_of_business | policies | total_written | total_earned | avg_premium |
|---|---|---|---|---|
| Auto | 4 | 38.500,00 | 19.083,33 | 9.625,00 |
| Home | 3 | 52.800,00 | 21.766,67 | 17.600,00 |
| Business | 2 | 77.000,00 | 38.500,00 | 38.500,00 |

### Resumo por Estado

```
| state | policies | total_written | pct_carteira |
|-------|----------|---------------|-------------|
| SP    | 4        | 94.000,00     | 55,9%       |
| RJ    | 2        | 40.500,00     | 24,1%       |
| MG    | 1        | 15.000,00     | 8,9%        |
| RS    | 1        | 9.800,00      | 5,8%        |
| PR    | 1        | 11.000,00     | 6,5%        |
| BA    | 1        | 7.500,00      | 4,5%        |
```

### New vs Renewal

```
| new_or_renewal | policies | total_written | avg_premium |
|----------------|----------|---------------|-------------|
| New            | 5        | 100.500,00    | 20.100,00   |
| Renewal        | 5        | 67.800,00     | 13.560,00   |
```

**Insight:** Apólices novas têm ticket médio 48% maior que renovações. Isso porque os contratos Business entram como "New" (aquisições recentes).

---

## Especificidades desta Trilha

### Regras de negócio

1. **Expiration SEMPRE > Effective** — Se a data de expiração é antes da data de início, o contrato é inválido. Quarentenar.

2. **Earned Premium NUNCA > Written Premium** — Você não pode "ganhar" mais do que cobrou. Se EarnedPremium > WrittenPremium, é erro contábil.

3. **Vigência padrão = 12 meses** — 85% das apólices são anuais. Se a diferença entre effective e expiration é diferente de ~365 dias, marcar como "termo curto" (6 meses geralmente).

4. **PolicyNumber é ÚNICO** — Se aparecer duplicado, manter o primeiro (provavelmente reprocessamento na extração).

5. **State deve ser UF válida** — Se vier "XX" ou vazio, quarentenar.

### Transformações específicas

- **Conversão de data:** `MM/DD/YYYY` → tipo DATE (ISO). CUIDADO para não inverter mês/dia.
- **snake_case:** `WrittenPremiumAmount` → `written_premium`
- **Enriquecimento:** `State` (sigla) → adicionar `state_name` (nome completo via lookup)
- **Coluna calculada:** `policy_term_days` = expiration - effective (em dias)
- **Enriquecimento:** `LineOfBusiness` → `lob_name_pt` (Auto → "Automóvel")

### Você lidera infraestrutura compartilhada (Sprint 3)

Como seu dado é o "core" que todos referenciam, no Sprint 3 você também lidera:
- **`modules/s3-data-lake/`** — Os 4 buckets (collect, cleanse, consume, etl-scripts)
- **`modules/glue-catalog/`** — Databases no Glue Catalog

Outros engenheiros dependem dos outputs do SEU módulo.

### Relação com outras trilhas

| Trilha | Como se conecta | Dependência |
|---|---|---|
| **A (Sinistros)** | JOIN por `policy_number` → Loss Ratio | A DEPENDE de B |
| **C (Billing)** | JOIN por `policy_number` → Inadimplência por apólice | C DEPENDE de B |
| **D (Propostas)** | Propostas aceitas devem existir como apólices | D valida contra B |
| **E (Fraudes)** | Fraud assessment referencia policy → perfil de risco | E DEPENDE de B |

**Todas as trilhas dependem de você.** Se seus dados atrasam, todos atrasam.

---

## Seus Desafios

| Desafio | Sprint | Foco |
|---|---|---|
| `desafio-b1.md` | 1 | Pipeline: CSV → Parquet → Athena (datas MM/DD/YYYY!) |
| `desafio-b2.md` | 2 | Qualidade: datas impossíveis, prêmio negativo, duplicatas |
| `desafio-b3.md` | 3 | Terraform: módulos S3 + Catalog + seu módulo ETL |
| `desafio-b4.md` | 4 | CI/CD: workflow de apply + GitHub Environments |

---

*"As apólices são nossa base. Se esse dado estiver errado, tudo desmorona." — Ricardo Tanaka, Head de Dados*

# Trilha D — Propostas (Proposals)

## Seu Domínio: "Onde estamos perdendo negócio?"

---

## O Primeiro Dia

Reunião com o diretor comercial. Ele projeta um gráfico que mostra investimento em canais de venda:

> "Gastamos R$ 2 milhões no app Digital ano passado. O corretor não custa nada — ele ganha comissão só quando vende. Olho os números e o Digital converte 35%. O corretor converte 65%. Eu estou jogando R$ 2 milhões fora?"

Ricardo intervém:

> "O problema é que esses 35% podem estar errados. O CRM antigo tem proposta duplicada (sistema reenviou), cotação de teste do time de QA que ficou lá, proposta com prêmio R$ 0... Tudo isso infla o denominador e faz a conversão parecer PIOR do que é."

O comercial:

> "Então me diz: qual é o número REAL? Porque se Digital realmente converte 35%, eu mato o projeto. Se converte 50% ou mais, talvez valha a pena."

---

## O que é uma Proposta

A **proposta** (ou cotação) é o primeiro passo do funil comercial. Alguém quer comprar um seguro → faz uma cotação → recebe um preço → aceita ou recusa.

| Termo | Significado | No dado |
|---|---|---|
| **Proposal** | A cotação/proposta em si | Cada linha do CSV |
| **Prospect** | A pessoa ou empresa que pediu cotação | `ProspectName` |
| **Quoted Premium** | Preço oferecido na cotação | `QuotedPremium` |
| **Status: Accepted** | Virou apólice (converteu) | `Status` |
| **Status: Rejected** | Cliente recusou o preço | `Status` |
| **Status: Expired** | Cliente não respondeu a tempo | `Status` |
| **Status: Pending** | Ainda em negociação | `Status` |
| **Conversão** | % de propostas que viraram apólice | Cálculo |
| **Channel** | Como o cliente chegou (Direct, Broker, Digital, Partnership) | `Channel` |

**Funil:**
```
Propostas criadas → Cotação enviada → Cliente decide → Aceita (vira apólice) ou Recusa
     100%                                                    ~55% conversão
```

---

## Seus Dados

### `sample-data/proposal-data.csv` — 20 propostas

| ProposalId | Date | Prospect | LOB | State | Premium | Status | Channel | Agent |
|---|---|---|---|---|---|---|---|---|
| PROP-2024-001 | 2024-01-10 | João Silva | Auto | SP | 12.000 | Accepted | Direct | AGT-101 |
| PROP-2024-004 | 2024-01-18 | Roberto Dias | Auto | MG | 14.500 | Rejected | Direct | AGT-302 |
| PROP-2024-006 | 2024-02-05 | Fernanda Lima | Home | RS | 11.000 | Expired | Digital | AGT-415 |
| PROP-2024-011 | 2024-03-05 | Fernando Souza | Auto | BA | 8.200 | Rejected | Digital | AGT-601 |
| PROP-2024-014 | 2024-03-20 | Global Corp | Business | SP | 68.000 | Pending | Partnership | AGT-101 |
| ... | | | | | | | | |

### Resumo dos dados

| Status | Propostas | Premium Cotado Total |
|---|---|---|
| Accepted | 11 | R$ 256.300 |
| Rejected | 4 | R$ 46.900 |
| Expired | 2 | R$ 29.000 |
| Pending | 2 | R$ 83.500 |
| Cancelled | 1 | R$ 41.000 |

**Conversão geral:** 11/20 = 55%

---

## Resultados Esperados

### Após Sprint 1 — Funil por Canal

```
| channel     | proposals | accepted | conversion | avg_quoted | lost_premium |
|-------------|-----------|----------|-----------|-----------|-------------|
| Direct      | 6         | 4        | 66,7%     | 25.533    | 56.500      |
| Broker      | 6         | 4        | 66,7%     | 12.667    | 19.800      |
| Digital     | 5         | 2        | 40,0%     | 13.760    | 41.200      |
| Partnership | 3         | 2        | 66,7%     | 38.167    | 55.000      |
```

**Insight:** Digital converte 40% — quase metade dos outros canais. MAS o prêmio perdido (R$ 41.200) é alto. Se corrigirmos a conversão em 10 pontos percentuais, recuperamos ~R$ 10.000/mês.

### Funil por Ramo

```
| line_of_business | proposals | accepted | conversion | avg_premium |
|-----------------|-----------|----------|-----------|-------------|
| Auto            | 9         | 5        | 55,6%     | 10.822      |
| Home            | 5         | 3        | 60,0%     | 16.060      |
| Business        | 6         | 3        | 50,0%     | 46.500      |
```

**Insight:** Business converte menos (50%), mas ticket médio é 4x maior. Uma proposta Business convertida vale 4 propostas Auto.

### Top Agentes

```
| agent_code | proposals | wins | conversion | premium_convertido |
|-----------|-----------|------|-----------|-------------------|
| AGT-101   | 5         | 4    | 80,0%     | 124.000           |
| AGT-415   | 2         | 1    | 50,0%     | 9.800             |
| AGT-302   | 3         | 1    | 33,3%     | 15.000            |
| AGT-601   | 2         | 1    | 50,0%     | 7.500             |
```

**Insight:** AGT-101 é o melhor agente (80% conversão, R$ 124k convertido). O que ele faz diferente? Concentra propostas Business e Direct — clientes que já sabem o que querem.

---

## Especificidades desta Trilha

### Regras de negócio

1. **Proposta com QuotedPremium = 0 é teste** — Time de QA cria cotações de teste no CRM. Nunca viram apólice real. Filtrar.

2. **Status "Pending" com mais de 60 dias é "Expired"** — Se uma proposta está pendente há mais de 2 meses, o cliente já foi embora. O CRM não atualiza automaticamente.

3. **Duplicatas inflam o denominador** — Se o CRM reenviou a mesma proposta 2x (bug), a conversão parece pior do que é.

4. **Threshold por LOB:** Premium Auto > R$ 100.000 é absurdo para pessoa física. Business pode ir a R$ 5M. Ter regras diferenciadas.

5. **Proposta Accepted DEVERIA existir como apólice na Trilha B** — É uma validação cruzada. Se está "Accepted" mas não tem PolicyNumber correspondente, ou o dado está errado ou a apólice atrasou.

### Transformações específicas

- Datas em formato ISO
- **Coluna calculada:** `is_converted` (boolean: status = 'Accepted')
- **Coluna calculada:** `proposal_month` (YYYY-MM para análise temporal)
- **Enriquecimento:** State → nome completo, LOB → português, Channel → português

### Você lidera Athena e Documentação (Sprint 3)

No Sprint 3, você é responsável por:
- **`modules/athena/`** — Workgroup + Named Queries (as queries de negócio pré-prontas)
- **README.md do terraform/** — Documentação para qualquer novo membro operar

### Relação com outras trilhas

| Trilha | Como se conecta | Validação |
|---|---|---|
| **B (Apólices)** | Propostas aceitas devem existir como apólices | Cross-check: accepted sem policy = erro |
| **C (Billing)** | Propostas convertidas → como pagam? | Canal Digital paga mais em PIX? |
| **A (Sinistros)** | Canal de aquisição influencia sinistralidade? | Brokers vendem para clientes mais arriscados? |

---

## Seus Desafios

| Desafio | Sprint | Foco |
|---|---|---|
| `desafio-d1.md` | 1 | Pipeline + funil por canal, ramo, agente |
| `desafio-d2.md` | 2 | Qualidade: duplicatas, premium zero, status inconsistente |
| `desafio-d3.md` | 3 | Terraform: módulo Athena + Named Queries + README |
| `desafio-d4.md` | 4 | CI/CD: branch protection + destroy protection |

---

*"Me diz onde estamos perdendo negócio. E não me diga 'os dados estão ruins'. Limpa os dados e me dá o número real." — Diretor Comercial*

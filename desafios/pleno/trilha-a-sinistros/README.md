# Trilha A — Sinistros (Claims)

## Seu Domínio: "Quanto estamos pagando e por quê?"

---

## O Primeiro Dia

Você acabou de sentar na sua mesa quando Patricia Moraes (CFO) passa atrás de você, para, e diz sem olhar para a tela:

> "Você é o responsável pelos sinistros, certo? Então me responde: por que o Loss Ratio do ramo Auto subiu 53 pontos em um mês? É real ou é dado errado? Porque se for real, eu preciso parar de vender Auto agora. Se for dado errado, eu preciso confiar nos números antes de tomar qualquer decisão."

Ela não espera resposta. Sai andando.

Ricardo aparece 10 minutos depois:

> "Não liga pra Patricia não. Ela é assim. Direta. Mas ela tem razão — se o Loss Ratio estiver inflado por dados ruins, a empresa toma decisões erradas. Mês passado ela aumentou o preço do Auto em 8% baseado em dados errados. Perdemos 4.200 clientes. R$ 4,2 milhões em prêmio anual. Tudo porque tinha sinistro duplicado e uma linha de TOTAL no CSV que entrou como se fosse um sinistro real."

---

## O que é um Sinistro

No mercado de seguros, **sinistro** é qualquer evento coberto pela apólice que gera um pagamento da seguradora ao segurado.

- Segurado tem apólice de auto → bate o carro → abre sinistro → seguradora paga o reparo
- Segurado tem seguro residencial → casa inunda → abre sinistro → seguradora paga a reforma

**Conceitos-chave:**

| Termo | Significado | No dado |
|---|---|---|
| **Claim** | O sinistro em si (o evento) | Cada linha do CSV |
| **Incurred Amount** | Valor total que a seguradora desembolsou (ou vai desembolsar) | `AccidentYearTotalIncurredAmount` |
| **Claim Status** | Estado do sinistro (aberto, pago, negado, encerrado) | `ClaimStatus` |
| **Claim Type** | Tipo de evento (colisão, roubo, incêndio...) | `ClaimType` |
| **Loss Ratio** | Sinistros ÷ Prêmio Ganho × 100 | Cálculo cruzado com apólices |

Um Loss Ratio de 100% significa que a seguradora pagou em sinistros TUDO que recebeu em prêmios. Acima de 100% = prejuízo operacional.

---

## Seus Dados

### `sample-data/claim-data.csv` — 10 sinistros

| ClaimId | PolicyNumber | AccidentDate | Incurred (R$) | Status | Type |
|---|---|---|---|---|---|
| CLM-001 | POL-2024-001 | 2024-03-22 | 8.500,00 | Paid | Collision |
| CLM-002 | POL-2024-001 | 2024-06-15 | 3.200,00 | Open | Theft |
| CLM-003 | POL-2024-002 | 2024-04-10 | 12.000,00 | Paid | Total Loss |
| CLM-004 | POL-2024-003 | 2024-02-28 | 45.000,00 | Paid | Fire |
| CLM-005 | POL-2024-004 | 2024-05-20 | 5.500,00 | Paid | Collision |
| CLM-006 | POL-2024-005 | 2024-03-15 | 28.000,00 | Open | Liability |
| CLM-007 | POL-2024-005 | 2024-07-01 | 15.000,00 | Paid | Property Damage |
| CLM-008 | POL-2024-007 | 2024-04-05 | 9.800,00 | Paid | Collision |
| CLM-009 | POL-2024-008 | 2024-06-22 | 52.000,00 | Open | Business Interruption |
| CLM-010 | POL-2024-010 | 2024-05-30 | 7.200,00 | Paid | Water Damage |

### Observações sobre os dados

- **POL-2024-001** tem 2 sinistros (CLM-001 e CLM-002) — é um segurado "frequente"
- **POL-2024-005** também tem 2 sinistros — é uma empresa (Business)
- Datas já estão em formato ISO (`YYYY-MM-DD`) — diferente das apólices que vêm em `MM/DD/YYYY`
- Valores são decimais com ponto (padrão americano do Duck Creek)
- Nem toda apólice tem sinistro (POL-2024-006, POL-2024-009 não aparecem aqui)

---

## Resultados Esperados

### Após Sprint 1 — Query básica de sinistros

```
SELECT claim_type, COUNT(*) as qty, SUM(incurred_amount) as total, AVG(incurred_amount) as avg
FROM claimdata GROUP BY claim_type ORDER BY total DESC;
```

| claim_type | qty | total | avg |
|---|---|---|---|
| Business Interruption | 1 | 52.000,00 | 52.000,00 |
| Fire | 1 | 45.000,00 | 45.000,00 |
| Liability | 1 | 28.000,00 | 28.000,00 |
| Collision | 3 | 23.800,00 | 7.933,33 |
| Property Damage | 1 | 15.000,00 | 15.000,00 |
| Total Loss | 1 | 12.000,00 | 12.000,00 |
| Theft | 1 | 3.200,00 | 3.200,00 |
| Water Damage | 1 | 7.200,00 | 7.200,00 |

**Total geral:** R$ 186.200,00 em 10 sinistros

### Após Sprint 2 — Com qualidade de dados

Usando `claim-data-dirty.csv` (10 bons + 5 sujos):
- 5 registros quarentenados (data inválida, valor negativo, TOTAL, etc.)
- 10 registros aprovados (mesmos valores acima)
- Loss Ratio CORRETO (sem inflação por lixo)

### Integração com Trilha B (Loss Ratio por Ramo)

```
| line_of_business | earned_premium | total_incurred | loss_ratio |
|-----------------|----------------|----------------|------------|
| Business        | 38.500,00      | 95.000,00      | 246,8%     |
| Home            | 21.766,67      | 52.200,00      | 239,8%     |
| Auto            | 19.083,33      | 27.200,00      | 142,5%     |
```

**Interpretação:** Todos os ramos estão com sinistralidade acima de 100% (prejuízo). Business e Home são os piores. Mas ATENÇÃO: são apenas 10 apólices de amostra. Em produção com volume real, os números se normalizam.

---

## Especificidades desta Trilha

### Regras de negócio que você precisa conhecer

1. **Um sinistro só pode ter data dentro da vigência da apólice** — Se `AccidentDate` está fora do período `EffectiveDate` → `ExpirationDate` da apólice referenciada, algo está errado.

2. **Sinistro "Open" não deveria estar há mais de 180 dias** — Se está aberto há mais de 6 meses, ou esqueceram de atualizar o status, ou é caso jurídico complexo.

3. **Total Loss em Auto raramente excede o prêmio** — Se o valor do sinistro é 10x o prêmio da apólice, é suspeito (correlação com Trilha E - Fraudes).

4. **Business Interruption é o tipo mais caro** — Empresas paradas geram valores muito altos. É normal. Não confunda com fraude.

### Transformações específicas

- Renomear `AccidentYearTotalIncurredAmount` → `incurred_amount` (nome do campo no Duck Creek é horrível)
- `ClaimStatus` enriquecido com português: Open→"Em Análise", Paid→"Pago", etc.
- Converter tipos: DATE para datas, DECIMAL para valores

### Relação com outras trilhas

| Trilha | Como se conecta | Chave |
|---|---|---|
| **B (Apólices)** | JOIN para Loss Ratio. Sem apólice, sinistro é órfão. | `policy_number` |
| **C (Billing)** | Inadimplentes que fazem sinistro = anti-seleção? | `policy_number` |
| **E (Fraudes)** | Cada claim tem um fraud assessment vinculado. | `claim_id` |

---

## Seus Desafios

| Desafio | Sprint | Foco |
|---|---|---|
| `desafio-a1.md` | 1 | Pipeline completo: CSV → Parquet → Athena → Step Functions |
| `desafio-a2.md` | 2 | Qualidade: regras, quarentena, alertas, evidência de correção |
| `desafio-a3.md` | 3 | Terraform: módulo `glue-etl-claims` |
| `desafio-a4.md` | 4 | CI/CD: implementar workflow de `terraform plan` no PR |

---

*"Quanto estamos pagando e por quê? Me responda isso todo dia às 9h da manhã e eu durmo tranquila." — Patricia Moraes, CFO*

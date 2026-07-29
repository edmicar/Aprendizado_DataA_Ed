# Módulo 06 — Mini-Pipeline: Juntando Tudo

## Objetivo: Criar um fluxo completo do zero — upload → catalog → query — em 1 exercício

---

## O que é um Pipeline de Dados?

Um pipeline é uma **sequência de etapas** que transforma dados brutos em informação útil:

```
Fonte → Ingestão → Armazenamento → Catalogação → Consulta
(CSV)   (Upload)    (S3)           (Glue Catalog)  (Athena SQL)
```

Nos módulos 1-5 você aprendeu cada peça separadamente. Agora vai **juntar tudo** num exercício único, simulando o que faria no primeiro dia de um projeto real.

---

## O Cenário

Seu líder te dá um novo arquivo: `claim-data.csv` (sinistros) e diz:

> "Faz o mesmo que você fez com as apólices, mas agora para sinistros. Do upload até a query funcional. Me avisa quando tiver pronto — quero rodar uma query que cruza apólices com sinistros."

Desta vez, sem passo-a-passo detalhado. Você já sabe como cada peça funciona. A instrução é o RESULTADO esperado.

---

## Dados de Entrada

Arquivo: `sample-data/claim-data.csv`

```
ClaimId,PolicyNumber,AccidentDate,AccidentYearTotalIncurredAmount,ClaimStatus,ClaimType
CLM-001,POL-2024-001,2024-03-22,8500.00,Paid,Collision
CLM-002,POL-2024-001,2024-06-15,3200.00,Open,Theft
CLM-003,POL-2024-002,2024-04-10,12000.00,Paid,Total Loss
CLM-004,POL-2024-003,2024-02-28,45000.00,Paid,Fire
CLM-005,POL-2024-004,2024-05-20,5500.00,Paid,Collision
CLM-006,POL-2024-005,2024-03-15,28000.00,Open,Liability
CLM-007,POL-2024-005,2024-07-01,15000.00,Paid,Property Damage
CLM-008,POL-2024-007,2024-04-05,9800.00,Paid,Collision
CLM-009,POL-2024-008,2024-06-22,52000.00,Open,Business Interruption
CLM-010,POL-2024-010,2024-05-30,7200.00,Paid,Water Damage
```

---

## Etapas (faça na ordem)

### Etapa 1 — Upload no S3
- Crie a pasta `SyntheticGeneralData/ClaimData/` no seu bucket collect
- Faça upload do `claim-data.csv`

### Etapa 2 — Registrar no Catalog
- Crie um Crawler para `ClaimData/` (ou registre manual)
- Execute o Crawler
- Valide que a tabela `claimdata` aparece no database `jr_insurancelake`

### Etapa 3 — Validar no Athena
- `SELECT * FROM claimdata LIMIT 10;` → deve retornar 10 sinistros

### Etapa 4 — Queries de Negócio

Execute estas queries e verifique se seus resultados batem:

**4a. Total de sinistros por tipo:**
```sql
SELECT claimtype, COUNT(*) as qty, SUM(accidentyeartotalincurredamount) as total
FROM claimdata
GROUP BY claimtype
ORDER BY total DESC;
```

Resultado esperado:
| claimtype | qty | total |
|---|---|---|
| Business Interruption | 1 | 52000.0 |
| Fire | 1 | 45000.0 |
| Liability | 1 | 28000.0 |
| Collision | 3 | 23800.0 |
| Property Damage | 1 | 15000.0 |
| Total Loss | 1 | 12000.0 |
| Theft | 1 | 3200.0 |
| Water Damage | 1 | 7200.0 |

---

**4b. Sinistros por status:**
```sql
SELECT claimstatus, COUNT(*) as qty, SUM(accidentyeartotalincurredamount) as total
FROM claimdata
GROUP BY claimstatus;
```

| claimstatus | qty | total |
|---|---|---|
| Paid | 7 | 103000.0 |
| Open | 3 | 83200.0 |

---

### Etapa 5 — O Grande Momento: JOIN entre Tabelas! 🎉

Esta é a query que justifica o Data Lake: cruzar apólices com sinistros para calcular o **Loss Ratio** (sinistralidade) por ramo.

```sql
SELECT 
    p.lineofbusiness,
    COUNT(DISTINCT p.policynumber) as apolices,
    ROUND(SUM(p.earnedpremium), 2) as premio_ganho,
    COUNT(c.claimid) as sinistros,
    ROUND(SUM(c.accidentyeartotalincurredamount), 2) as valor_sinistros,
    ROUND(SUM(c.accidentyeartotalincurredamount) / SUM(p.earnedpremium) * 100, 1) as loss_ratio
FROM policydata p
LEFT JOIN claimdata c ON p.policynumber = c.policynumber
GROUP BY p.lineofbusiness
ORDER BY loss_ratio DESC;
```

**Resultado esperado:**

| lineofbusiness | apolices | premio_ganho | sinistros | valor_sinistros | loss_ratio |
|---|---|---|---|---|---|
| Business | 2 | 38500.0 | 3 | 95000.0 | 246.8% |
| Home | 3 | 21766.67 | 2 | 52200.0 | 239.8% |
| Auto | 4 | 19083.33 | 5 | 39000.0 | 204.4% |

🎉 **Parabéns!** Você acabou de calcular o Loss Ratio que a SUSEP pediu — o mesmo cálculo que levava 18 dias manualmente. Você fez em minutos.

---

## O que Você Construiu

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  S3 Collect  │────▶│ Glue Catalog │────▶│   Athena     │
│              │     │              │     │              │
│ • policy.csv │     │ • policydata │     │ • SELECT *   │
│ • claim.csv  │     │ • claimdata  │     │ • GROUP BY   │
│              │     │              │     │ • JOIN       │
└──────────────┘     └──────────────┘     └──────────────┘
        ↑                    ↑                    ↑
     Módulo 1            Módulo 2             Módulo 3
```

Com IAM (Módulo 4) garantindo segurança e CloudWatch (Módulo 5) monitorando.

---

## Checklist Final da Trilha Junior

- [ ] Bucket S3 criado com dados organizados
- [ ] Glue Catalog com 2 tabelas (policydata + claimdata)
- [ ] Athena consultando ambas as tabelas
- [ ] JOIN entre tabelas funcionando
- [ ] Loss Ratio por ramo calculado corretamente
- [ ] IAM Role criada com least privilege
- [ ] CloudWatch: sabe encontrar logs e criou pelo menos 1 alerta

Se marcou todos ✅, você está pronto para a **Trilha Pleno**.

---

## Próximo Passo: Trilha Pleno

Na trilha pleno (`desafios/pleno/`), você vai:
- Transformar CSVs em Parquet (tipos corretos, snake_case)
- Implementar Data Quality (validar, quarentenar, alertar)
- Codificar infraestrutura com Terraform
- Automatizar deploy com GitHub Actions
- Trabalhar com 5 tabelas integradas (não só 2)
- Tomar decisões SEM passo-a-passo

A base que você construiu aqui é o fundamento de TUDO que vem depois.

---

## Glossário Rápido

| Termo | Definição simples |
|---|---|
| S3 | HD infinito na nuvem |
| Bucket | Pasta principal no S3 |
| Glue Catalog | Dicionário que diz "este arquivo é uma tabela" |
| Crawler | Robô que descobre colunas de um arquivo |
| Athena | SQL sobre arquivos no S3 (sem instalar nada) |
| IAM Role | Crachá de acesso para serviços |
| Policy | Lista de permissões (pode fazer X, não pode Y) |
| CloudWatch | Monitor de logs, métricas e alertas |
| Pipeline | Sequência de etapas que transforma dado bruto em informação |
| Loss Ratio | Sinistros ÷ Prêmio Ganho × 100 (% de quanto a seguradora paga) |

---

*"Você acabou de fazer em 15 horas o que o time da SeguraTudo leva 3 semanas para fazer manualmente. Agora imagine com 850 mil apólices." — Líder técnico*

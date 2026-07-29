# 🟢 Trilha Junior — Primeiros Passos em Data Engineering

## Para quem está começando: aprenda fazendo, um serviço por vez

---

## Quem é Você Nesta Trilha

Você acabou de entrar na área de dados. Talvez tenha vindo de desenvolvimento, infra, BI, ou até de outra área completamente diferente. Sabe Python básico, escreveu algumas queries SQL na faculdade, e ouviu falar de "cloud" mas nunca criou um bucket S3 na vida.

Tá tudo bem. Todo sênior começou assim.

Nesta trilha, você vai aprender **um serviço por vez**, com explicações detalhadas, passo-a-passo visual, e validações claras a cada etapa. Não tem pegadinha. Não tem "resolva sozinho". Tem orientação.

---

## O Cenário (Simplificado)

Você foi alocado como **analista de dados junior** no projeto SeguraTudo. Seu líder técnico (um dos engenheiros pleno) te passou a seguinte missão:

> "Preciso que você suba um CSV no S3 e configure o Athena para que a gente consiga fazer query nesse dado. Não precisa transformar nada ainda — só colocar lá e consultar. Depois a gente evolui."

Simples? Simples. Mas é o começo de tudo.

---

## Estrutura da Trilha

A trilha Junior tem **6 módulos**, cada um focado em **1 serviço AWS**:

```
┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐
│Módulo 1 │──▶│Módulo 2 │──▶│Módulo 3 │──▶│Módulo 4 │──▶│Módulo 5 │──▶│Módulo 6 │
│   S3    │   │  Glue   │   │ Athena  │   │  IAM    │   │CloudWatch│  │Mini-Pipe│
│         │   │ Catalog │   │         │   │         │   │         │   │         │
│"Guardar"│   │"Catalogar"│ │"Consultar"│ │"Permitir"│  │"Monitorar"│ │"Integrar"│
└─────────┘   └─────────┘   └─────────┘   └─────────┘   └─────────┘   └─────────┘
```

| Módulo | Serviço | O que aprende | Duração |
|:---:|---|---|:---:|
| 1 | Amazon S3 | Criar bucket, upload, organizar dados em pastas | ~2h |
| 2 | Glue Data Catalog | Registrar tabelas, schemas, crawlers | ~2h |
| 3 | Amazon Athena | Fazer queries SQL sobre dados no S3 | ~2h |
| 4 | IAM | Criar roles, policies, entender permissões | ~3h |
| 5 | CloudWatch | Ver logs, criar alarmes, entender métricas | ~2h |
| 6 | Mini-Pipeline | Juntar tudo: S3 + Catalog + Athena (end-to-end) | ~4h |

**Total: ~15 horas** (2-3 dias intensivos ou 1 semana em ritmo normal)

---

## Diferença do Pleno

| Aspecto | Junior (esta trilha) | Pleno |
|---|---|---|
| **Orientação** | Passo-a-passo detalhado | Apenas problema + critérios de aceite |
| **Decisão técnica** | Guiada ("faça assim") | Livre ("resolva como quiser") |
| **Serviços** | 1 por módulo, isolados | Vários juntos desde o início |
| **Dados** | `policy-data.csv` apenas | 5 CSVs integrados |
| **Terraform** | Não usa | Sprint 3 inteiro |
| **CI/CD** | Não usa | Sprint 4 inteiro |
| **Trabalho em equipe** | Individual | 5 trilhas convergentes |
| **Resultado** | "Consigo consultar dados via SQL no cloud" | "Construí um Data Lake production-grade" |

---

## Pré-requisitos

- [ ] Conta AWS (sandbox ou free tier)
- [ ] Saber abrir o Console AWS no browser
- [ ] Python básico (saber rodar um script)
- [ ] SQL básico (SELECT, WHERE, GROUP BY)
- [ ] Vontade de aprender (sério, só isso)

**NÃO precisa:**
- Experiência com cloud
- Experiência com Spark/Glue
- Experiência com Terraform ou CI/CD
- Conhecimento do mercado de seguros

---

## O Dado que Você Vai Usar

Apenas `sample-data/policy-data.csv` — 10 apólices de seguro:

```
PolicyNumber | EffectiveDate | ExpirationDate | WrittenPremium | LOB      | State
POL-2024-001 | 01/15/2024    | 01/15/2025     | 12,000.00      | Auto     | SP
POL-2024-002 | 02/01/2024    | 02/01/2025     | 8,500.00       | Auto     | RJ
POL-2024-003 | 01/01/2024    | 01/01/2025     | 25,000.00      | Home     | SP
...
```

10 linhas. Simples. Suficiente para aprender todos os conceitos sem se perder em volume.

---

## Após Completar Esta Trilha

Você estará pronto para a **Trilha Pleno** (`desafios/pleno/`), onde vai:
- Trabalhar com 5 CSVs integrados
- Tomar decisões técnicas sem orientação
- Implementar data quality
- Codificar infraestrutura com Terraform
- Montar CI/CD com GitHub Actions

A trilha Junior é o **degrau** entre "nunca usei AWS" e "consigo resolver problemas reais de dados".

---

## Como Começar

1. Garanta que tem conta AWS funcionando
2. Abra o Console AWS no browser
3. Vá para `modulo-01-s3.md` e siga as instruções

Boa jornada! 🚀

# Programa de Desafios — SeguraTudo Seguros

## Engajamento: Modernização da Infraestrutura de Dados

---

## Contexto

Você foi alocado como engenheiro de dados no projeto de modernização da SeguraTudo Seguros. O cliente contratou uma consultoria para construir um Data Lake analítico na AWS que resolva problemas concretos que custam dinheiro e geram risco regulatório.

Este programa contém **4 desafios progressivos** que simulam os sprints reais do engajamento. Cada desafio é uma entrega ao cliente com critérios de aceite definidos.

---

## Antes de Começar

1. **Leia o `CONTEXTO-EMPRESA.md`** — Entenda quem é o cliente, quem são os stakeholders, quais são as dores. Você não pode resolver um problema que não entende.

2. **Explore os dados em `sample-data/`** — Estes são os arquivos que os sistemas do cliente exportam. Familiarize-se com a estrutura, os campos, os formatos.

3. **Entenda a progressão** — Cada desafio constrói sobre o anterior. Você não joga fora o trabalho — evolui.

---

## Os 4 Sprints

| # | Nome | Contexto | Maturidade |
|---|---|---|---|
| 01 | **O Regulador Bateu na Porta** | SUSEP pede dados em 5 dias. Precisa de pipeline funcional urgente. | Console AWS (manual) |
| 02 | **Dados Sujos, Decisão Errada** | CFO tomou decisão errada com dados ruins. Precisa de qualidade. | Console + Scripts |
| 03 | **Escala e Repetibilidade** | Cliente quer staging e produção. Console não escala. | Terraform (IaC) |
| 04 | **Entrega Contínua** | Cliente quer deploy automático com revisão. | Terraform + GitHub Actions |

---

## Progressão de Maturidade

```
Sprint 01          Sprint 02          Sprint 03          Sprint 04
─────────          ─────────          ─────────          ─────────
Console AWS   →   + Qualidade    →   Terraform     →   + CI/CD
(manual)          + Scripts          (código)          (automático)
                  + Alertas          + Ambientes       + PR Review
                                     + Módulos         + Plan Auto
```

Cada sprint adiciona uma camada de maturidade profissional. No final do sprint 04, você terá uma esteira de dados moderna e operável.

---

## Regras do Programa

### O que você DEVE fazer
- Resolver o problema com autonomia
- Pesquisar documentação e referências
- Tomar decisões técnicas e justificá-las
- Documentar suas escolhas (ADRs)
- Validar contra os critérios de aceite

### O que você NÃO terá
- Código pronto para copiar
- Tutorial passo-a-passo
- Arquitetura pré-definida em detalhes
- Alguém dizendo qual serviço usar

### Como um sênior abordaria
Cada desafio inclui uma seção "O que um sênior faria diferente" — não como resposta, mas como régua para avaliar a maturidade da sua solução.

---

## Dados Disponíveis

Os arquivos em `sample-data/` são suas extrações do cliente:

### `policy-data.csv` — Apólices (origem: Guidewire)
```
PolicyNumber, EffectiveDate, ExpirationDate, WrittenPremiumAmount, 
EarnedPremium, NewOrRenewal, LineOfBusiness, State, InsuredName
```

### `claim-data.csv` — Sinistros (origem: Duck Creek)
```
ClaimId, PolicyNumber, AccidentDate, AccidentYearTotalIncurredAmount, 
ClaimStatus, ClaimType
```

### `lookup-data.json` — Tabelas de Referência
```json
{
  "StateCd": { "SP": "São Paulo", ... },
  "LineOfBusiness": { "Auto": "Automóvel", ... },
  "ClaimStatus": { "Open": "Em Análise", ... }
}
```

---

## Arquitetura Alvo (Referência)

O padrão arquitetural é o **AWS InsuranceLake** — um data lake em 3 camadas:

```
┌──────────┐      ┌──────────┐      ┌──────────┐
│  COLLECT │ ───▶ │ CLEANSE  │ ───▶ │ CONSUME  │
│  (Raw)   │      │(Curated) │      │(Analytics)│
└──────────┘      └──────────┘      └──────────┘
   S3 CSV            S3 Parquet        Athena SQL
   Dados brutos      Dados limpos      Consultas prontas
```

**Serviços AWS envolvidos:**
- **S3** — Armazenamento em camadas (collect, cleanse, consume)
- **AWS Glue** — ETL serverless (PySpark)
- **Glue Data Catalog** — Metadados e schema
- **Amazon Athena** — Consultas SQL sobre dados no S3
- **CloudWatch** — Logs e alertas
- **DynamoDB** — Lookups e configurações
- **Step Functions** — Orquestração (sprints avançados)

---

## Critérios de Avaliação

Sua solução será avaliada em 5 dimensões:

| Dimensão | Peso | O que é avaliado |
|---|---|---|
| **Funcionalidade** | 30% | Critérios de aceite atendidos, pipeline funcional |
| **Qualidade Técnica** | 25% | Boas práticas, código limpo, segurança |
| **Decisões de Design** | 20% | Justificativa das escolhas, trade-offs considerados |
| **Documentação** | 15% | ADRs, README, comentários no código |
| **Evolução** | 10% | O trabalho do sprint anterior foi preservado e evoluído |

---

## Referências

- [AWS InsuranceLake Workshop](https://catalog.workshops.aws/workshops/0a85653e-07e9-41a8-960a-2d1bb592331b)
- [Terraform AWS Provider Docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS Glue Developer Guide](https://docs.aws.amazon.com/glue/latest/dg/)
- [Amazon Athena User Guide](https://docs.aws.amazon.com/athena/latest/ug/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

---

*Em caso de dúvida sobre o contexto de negócio, consulte `CONTEXTO-EMPRESA.md`.*
*Em caso de dúvida sobre dados, explore os arquivos em `sample-data/`.*

# Insurance Data Engineering — Programa de Formação

## De Consultor a Engenheiro de Dados: Uma Jornada no Mercado de Seguros

[![AWS](https://img.shields.io/badge/Cloud-AWS-FF9900?logo=amazonaws)](https://aws.amazon.com/)
[![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC?logo=terraform)](https://www.terraform.io/)
[![GitHub Actions](https://img.shields.io/badge/CI/CD-GitHub_Actions-2088FF?logo=githubactions)](https://github.com/features/actions)

---

## A História

Segunda-feira, 8h da manhã. Você chega no escritório e abre o laptop. No e-mail, uma mensagem do Ricardo Tanaka — Head de Dados da SeguraTudo Seguros:

> *"Pessoal, a SUSEP pediu o índice de sinistralidade consolidado por ramo. Prazo: 5 dias. Na última vez levamos 18 dias e tomamos multa. Não pode acontecer de novo."*

Você olha para os colegas. São 5 engenheiros de dados alocados neste projeto. Nenhum de vocês veio do mercado de seguros. Nenhum sabe o que é "Loss Ratio" ou "prêmio ganho". Mas vocês são engenheiros — resolvem problemas.

A SeguraTudo é uma seguradora média que cresceu por aquisição. Comprou 3 empresas e nunca integrou os sistemas. Os dados estão espalhados em Guidewire, Duck Creek e SAP. Quando alguém precisa de um número, abre um ticket, espera um DBA rodar uma query, recebe um CSV por email, abre no Excel e faz VLOOKUP.

É 2024. Isso não funciona mais.

Vocês foram contratados para construir um **Data Lake analítico na AWS**. O escopo é claro: 16 semanas, 4 sprints, e no final o cliente responde qualquer pergunta regulatória em menos de 1 hora.

---

## O Cliente: SeguraTudo Seguros S.A.

| | |
|---|---|
| **Fundação** | 1987 — regional de SP focada em auto |
| **Carteira** | 850 mil apólices ativas |
| **Prêmios/ano** | R$ 2,3 bilhões |
| **Funcionários** | 1.200 |
| **Sinistralidade** | 68% (meta: <65%) |
| **Operação** | 8 estados (SP, RJ, MG, RS, PR, BA, SC, PE) |
| **Sistemas** | Guidewire (apólices), Duck Creek (sinistros), SAP FI (financeiro) |

### O que deu errado

1. **SUSEP pediu dados, levaram 18 dias.** Prazo era 5. Tomaram multa de R$ 500 mil.
2. **CFO tomou decisão com dados errados.** Loss Ratio inflado por duplicatas. Prejuízo: R$ 4,2 milhões.
3. **Time de dados é gargalo.** 5 analistas para 6 áreas. Backlog de 4 meses.
4. **Auditoria encontrou 12 inconsistências** sem rastreabilidade. Risco LGPD.

### Quem você vai encontrar

| Pessoa | Cargo | O que espera de você |
|---|---|---|
| **Ricardo Tanaka** | Head de Dados | "Preciso responder à SUSEP em 1 hora, não 18 dias" |
| **Patricia Moraes** | CFO | "Me prova que o número está certo" |
| **Marcos Vilela** | CTO | "Quero replicar o ambiente em 30 minutos" |
| **Dra. Fernanda Lopes** | Compliance | "Se o regulador perguntar, vocês mostram o caminho?" |

---

## Sua Missão

Construir um Data Lake em 3 camadas baseado na arquitetura **AWS InsuranceLake**:

```
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│    COLLECT    │  ───▶  │    CLEANSE    │  ───▶  │    CONSUME    │
│  (Dados Crus) │       │(Dados Limpos) │       │  (Analytics)  │
│               │       │               │       │               │
│  CSV do       │       │  Parquet      │       │  Athena SQL   │
│  cliente      │       │  Tipado       │       │  Dashboards   │
│  "como veio"  │       │  Validado     │       │  KPIs prontos │
└───────────────┘       └───────────────┘       └───────────────┘
```

**Stack:** S3 · Glue · Athena · Step Functions · Lambda · CloudWatch · SNS · DynamoDB · Terraform · GitHub Actions

---

## Os 4 Sprints

| Sprint | O que aconteceu | O que você entrega | Maturidade |
|---|---|---|---|
| **1** | SUSEP bateu na porta. 5 dias de prazo. | Pipeline funcional: CSV → Parquet → SQL | Console AWS |
| **2** | CFO perdeu R$ 4,2M com dados ruins. | Qualidade de dados + quarentena + alertas | Console + Scripts |
| **3** | CTO quer staging. Auditor quer controle. | Toda infra como código. Replica em 30 min. | Terraform |
| **4** | Compliance exige governança. | CI/CD: PR → Plan → Approve → Apply | GitHub Actions |

Cada sprint constrói sobre o anterior. Você não joga fora — evolui.

---

## As 5 Trilhas Paralelas

São 5 engenheiros. Cada um cuida de um domínio do negócio. Todos trabalham no mesmo Data Lake.

| Trilha | Engenheiro | Domínio | Dado Principal | Pergunta que responde |
|---|---|---|---|---|
| **A** | Engenheiro A | Sinistros | `claim-data.csv` | "Quanto estamos pagando e por quê?" |
| **B** | Engenheiro B | Apólices | `policy-data.csv` | "Quanto estamos ganhando e de quem?" |
| **C** | Engenheiro C | Faturamento | `billing-data.csv` | "Quem não está pagando?" |
| **D** | Engenheiro D | Propostas | `proposal-data.csv` | "Onde estamos perdendo negócio?" |
| **E** | Engenheiro E | Fraudes | `fraud-data.csv` | "Quem está nos roubando?" |

No final, as trilhas se integram para responder perguntas que NENHUM sistema isolado responde:
- Loss Ratio **real** (excluindo fraudes) → Trilhas A + B + E
- Inadimplentes que fazem sinistro → Trilhas B + C + A
- Funil completo: proposta → apólice → pagamento → sinistro → fraude → Todas

---

## Dados Disponíveis

Os arquivos em `sample-data/` simulam extrações reais dos sistemas da SeguraTudo (10 registros para validação manual):

| Arquivo | Sistema Fonte | Registros | Chave |
|---|---|---|---|
| `policy-data.csv` | Guidewire PolicyCenter | 10 apólices | `PolicyNumber` |
| `claim-data.csv` | Duck Creek Claims | 10 sinistros | `ClaimId` → `PolicyNumber` |
| `billing-data.csv` | SAP FI | 32 parcelas | `BillingId` → `PolicyNumber` |
| `proposal-data.csv` | CRM Interno | 20 propostas | `ProposalId` |
| `fraud-data.csv` | SIU (Unidade de Investigação) | 10 avaliações | `FraudAssessmentId` → `ClaimId` |
| `lookup-data.json` | Tabelas internas | - | Mapeamentos código→nome |

Para volumes maiores: `python scripts/generate-sample-data-v2.py --policies 5000`

---

## Progressão de Senioridade

### 🟢 Nível Junior (em construção)

Desafios mais guiados. Foco em aprender os serviços AWS individualmente. Passo-a-passo mais detalhado. Cenários isolados (sem integração entre trilhas).

**Perfil:** Acabou de migrar para dados. Sabe Python/SQL básico. Nunca usou Glue ou Step Functions.

**O que vai aprender:** Como cada serviço funciona individualmente. Como navegar no Console AWS. Como ler documentação da AWS.

---

### 🟡 Nível Pleno (este programa)

Desafios sem código de solução. Apenas o problema, o contexto e os critérios de aceite. Decisões técnicas são do engenheiro. Progressão de maturidade (Console → Terraform → CI/CD). Trabalho em equipe (5 trilhas convergindo).

**Perfil:** 2-4 anos de experiência. Sabe Python, SQL, cloud basics. Quer evoluir para sênior.

**O que vai aprender:** Resolver problemas reais sem tutorial. Tomar decisões e justificá-las. Trabalhar em equipe com código compartilhado. Evoluir uma solução ao longo de sprints.

---

### 🔴 Nível Senior (em construção)

Desafios de arquitetura e trade-offs. Multi-tenant. FinOps (otimização de custos). Data Mesh. Streaming (Kinesis). ML em produção (SageMaker). Disaster Recovery. Observabilidade avançada.

**Perfil:** 5+ anos. Já construiu pipelines em produção. Quer liderar projetos e definir arquitetura.

**O que vai aprender:** Pensar em escala. Fazer trade-offs explícitos. Comunicar com stakeholders não-técnicos. Liderar engenheiros mais júnior.

---

## Resultados Esperados

Ao final dos 4 sprints, o Data Lake da SeguraTudo deve permitir:

```sql
-- Em < 10 segundos no Athena:

-- 1. Resposta para a SUSEP (Sprint 1)
SELECT line_of_business, 
       SUM(earned_premium) as premio,
       SUM(incurred_amount) as sinistros,
       ROUND(SUM(incurred_amount)/SUM(earned_premium)*100, 2) as loss_ratio
FROM policies p JOIN claims c ON p.policy_number = c.policy_number
GROUP BY line_of_business;

-- 2. Dados limpos e confiáveis (Sprint 2)
SELECT COUNT(*) as quarantined FROM claims_quarantine;  -- dados ruins segregados

-- 3. Ambiente replicável (Sprint 3)
-- terraform apply → tudo criado em 10 minutos

-- 4. Governança (Sprint 4)
-- git log → quem mudou o quê, quando, por quê
```

---

## Como Começar

1. **Leia `desafios/CONTEXTO-EMPRESA.md`** — Entenda o cliente profundamente
2. **Leia `desafios/pleno/README-TRILHAS.md`** — Entenda as 5 trilhas
3. **Escolha sua trilha** (ou comece pelo desafio-01 individual)
4. **Explore `sample-data/`** — Familiarize-se com os dados
5. **Comece pelo sub-desafio X.1** da sua trilha

---

## Estrutura do Repositório

```
.
├── README.md                              ← Você está aqui
├── sample-data/                           ← Dados dos sistemas do cliente
│   ├── policy-data.csv                    ← Guidewire (apólices)
│   ├── claim-data.csv                     ← Duck Creek (sinistros)
│   ├── billing-data.csv                   ← SAP FI (faturamento)
│   ├── proposal-data.csv                  ← CRM (propostas)
│   ├── fraud-data.csv                     ← SIU (fraudes)
│   └── lookup-data.json                   ← Tabelas de referência
├── desafios/
│   ├── CONTEXTO-EMPRESA.md                ← Perfil completo da SeguraTudo
│   ├── README.md                          ← Visão geral dos desafios
│   └── pleno/
│       ├── README-TRILHAS.md              ← Mapa das 5 trilhas
│       ├── desafio-01-regulador.md        ← Sprint 1 (individual)
│       ├── desafio-02-qualidade.md        ← Sprint 2 (individual)
│       ├── desafio-03-terraform.md        ← Sprint 3 (individual)
│       ├── desafio-04-cicd.md             ← Sprint 4 (individual)
│       ├── trilha-a-sinistros/            ← Engenheiro A
│       ├── trilha-b-apolices/             ← Engenheiro B
│       ├── trilha-c-faturamento/          ← Engenheiro C
│       ├── trilha-d-propostas/            ← Engenheiro D
│       ├── trilha-e-fraudes/              ← Engenheiro E
│       └── integracao/                    ← Desafio final (todos juntos)
└── scripts/                               ← Ferramentas auxiliares
    ├── generate-sample-data-v2.py         ← Gerador de massa (todas as bases)
    ├── deploy-dev.ps1                     ← Deploy Terraform (Windows)
    ├── load-sample-data.ps1               ← Carregar dados no S3
    └── ...
```

---

## Referências

| Recurso | Link |
|---|---|
| AWS InsuranceLake Workshop | https://catalog.workshops.aws/workshops/0a85653e-07e9-41a8-960a-2d1bb592331b |
| InsuranceLake ETL (GitHub) | https://github.com/aws-solutions-library-samples/aws-insurancelake-etl |
| AWS Glue Developer Guide | https://docs.aws.amazon.com/glue/latest/dg/ |
| Terraform AWS Provider | https://registry.terraform.io/providers/hashicorp/aws/latest/docs |
| GitHub Actions | https://docs.github.com/en/actions |
| SUSEP — Dados Abertos | https://www2.susep.gov.br/menuestatistica/SES/principal.aspx |

---

## Pré-requisitos

- Conta AWS (sandbox/formação) com permissões administrativas
- AWS CLI configurado
- Python 3.9+
- Terraform >= 1.5 (Sprints 3-4)
- Git + GitHub (Sprint 4)

---

*Baseado na arquitetura [AWS InsuranceLake](https://github.com/aws-solutions-library-samples/aws-insurancelake-etl).*
*Programa de formação para engenheiros de dados que querem evoluir resolvendo problemas reais.*

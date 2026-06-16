<p align="center">
  <img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge" alt="Status" />
  <img src="https://img.shields.io/badge/Level-Pleno-blue?style=for-the-badge" alt="Level" />
  <img src="https://img.shields.io/badge/Cloud-AWS-FF9900?style=for-the-badge&logo=amazonaws" alt="AWS" />
  <img src="https://img.shields.io/badge/IaC-Terraform-7B42BC?style=for-the-badge&logo=terraform" alt="Terraform" />
  <img src="https://img.shields.io/badge/CI/CD-GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions" alt="CI/CD" />
</p>

<h1 align="center">🏢 Insurance Data Engineering</h1>
<h3 align="center">Programa de Formação — Simulação de Engajamento Real</h3>

<p align="center">
  <i>De consultor a engenheiro de dados: construa um Data Lake analítico para uma seguradora fictícia do zero até produção.</i>
</p>

---

## 📋 Índice

- [A História](#-a-história)
- [O Cliente: SeguraTudo Seguros](#-o-cliente-seguratudo-seguros)
- [Arquitetura Atual (AS-IS)](#-arquitetura-atual-as-is)
- [Arquitetura Proposta (TO-BE)](#-arquitetura-proposta-to-be)
- [Os 4 Sprints](#-os-4-sprints)
- [Trilhas de Execução](#-trilhas-de-execução)
- [Dados Disponíveis](#-dados-disponíveis)
- [Progressão por Senioridade](#-progressão-por-senioridade)
- [Estrutura do Repositório](#-estrutura-do-repositório)
- [Quick Start](#-quick-start)
- [Referências](#-referências)
- [Contribuição](#-contribuição)
- [Licença](#-licença)

---

## 📖 A História

Segunda-feira, 8h da manhã. Você chega no escritório e abre o laptop. No e-mail, uma mensagem do Ricardo Tanaka — Head de Dados da SeguraTudo Seguros:

> *"Pessoal, a SUSEP pediu o índice de sinistralidade consolidado por ramo. Prazo: 5 dias. Na última vez levamos 18 dias e tomamos multa. Não pode acontecer de novo."*

A SeguraTudo é uma seguradora média que cresceu por aquisição. Comprou 3 empresas e nunca integrou os sistemas. Os dados estão espalhados em Guidewire, Duck Creek e SAP. Quando alguém precisa de um número, abre um ticket, espera um DBA rodar uma query, recebe um CSV por email, e abre no Excel.

**Vocês foram contratados para mudar isso.**

---

## 🏢 O Cliente: SeguraTudo Seguros


<table>
<tr><td><b>Razão Social</b></td><td>SeguraTudo Seguros S.A.</td></tr>
<tr><td><b>Fundação</b></td><td>1987 — regional de SP focada em seguro auto</td></tr>
<tr><td><b>Missão</b></td><td>Proteger o patrimônio e a tranquilidade das famílias e empresas brasileiras, oferecendo soluções de seguros acessíveis, transparentes e sustentáveis.</td></tr>
<tr><td><b>Visão</b></td><td>Ser reconhecida até 2027 como a seguradora mais confiável do Brasil em tempo de resposta e qualidade de dados para decisão.</td></tr>
<tr><td><b>Valores</b></td><td>Transparência · Agilidade · Decisão baseada em dados · Respeito ao cliente · Inovação responsável</td></tr>
<tr><td><b>Carteira</b></td><td>850 mil apólices ativas</td></tr>
<tr><td><b>Prêmios/ano</b></td><td>R$ 2,3 bilhões</td></tr>
<tr><td><b>Funcionários</b></td><td>1.200 (800 administrativos, 400 comerciais)</td></tr>
<tr><td><b>Sinistralidade</b></td><td>68% (meta: < 65%)</td></tr>
<tr><td><b>Operação</b></td><td>8 estados (SP, RJ, MG, RS, PR, BA, SC, PE)</td></tr>
<tr><td><b>Regulador</b></td><td>SUSEP (Superintendência de Seguros Privados)</td></tr>
</table>

### 💔 As Dores que Motivaram o Projeto

| # | Dor | Impacto Financeiro | Métrica-Alvo |
|---|---|---|---|
| 1 | SUSEP pediu dados, levaram 18 dias (prazo era 5) | Multa R$ 500 mil + risco de intervenção | Responder em **< 1 hora** |
| 2 | CFO tomou decisão com Loss Ratio inflado (dados duplicados) | Perda de R$ 4,2 milhões em prêmio | **Zero** registros inválidos no analytics |
| 3 | Criar novo pipeline leva 2-3 semanas manual | 6 áreas na fila, backlog 4 meses | Novo ambiente em **< 30 minutos** |
| 4 | Sem rastreabilidade de mudanças na infra | 12 inconsistências sem origem, risco LGPD | **100%** auditável via Git |

### 👥 Stakeholders

| Pessoa | Cargo | Frase típica |
|---|---|---|
| **Ricardo Tanaka** | Head de Dados | *"Meu time gasta 80% extraindo dados e 20% analisando. Preciso inverter."* |
| **Patricia Moraes** | CFO | *"Me prova que o número está certo. Não me explica — me prova."* |
| **Marcos Vilela** | CTO | *"Não quero outro projeto que fica bonito no PowerPoint e nunca sai do piloto."* |
| **Dra. Fernanda Lopes** | Compliance | *"Se o regulador perguntar como esse dado chegou nesse relatório, vocês mostram o caminho?"* |

---

## 🔴 Arquitetura Atual (AS-IS)

> O estado atual é um anti-pattern de engenharia de dados. Cada pedido gera trabalho manual, não há automação, não há qualidade, não há governança.

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                        ARQUITETURA ATUAL (AS-IS)                                     │
│                                                                                      │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                           │
│  │  Guidewire   │    │  Duck Creek  │    │   SAP FI     │                           │
│  │ PolicyCenter │    │    Claims    │    │  Financeiro  │                           │
│  │              │    │              │    │              │                           │
│  │  (Apólices)  │    │ (Sinistros)  │    │ (Billing)    │                           │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘                           │
│         │                   │                   │                                    │
│         ▼                   ▼                   ▼                                    │
│  ┌─────────────────────────────────────────────────────┐                            │
│  │              EXTRAÇÃO MANUAL (DBA)                   │                            │
│  │                                                      │                            │
│  │   1. Analista abre ticket no ServiceNow              │  ⏱️ 5-15 dias úteis       │
│  │   2. DBA roda query manual e gera CSV                │  ❌ Sem validação          │
│  │   3. CSV enviado por email / pasta compartilhada     │  ❌ Sem versionamento      │
│  │   4. Analista abre Excel, faz VLOOKUP                │  ❌ Sem rastreabilidade    │
│  │   5. Copia resultado para PowerPoint                 │  ❌ Erro humano frequente  │
│  │   6. Apresenta para diretoria                        │                            │
│  └─────────────────────────────────────────────────────┘                            │
│                                                                                      │
│  PROBLEMAS:                                                                          │
│  • On-premises (datacenter Barueri)          • Bus factor = 1                       │
│  • Oracle 12c + SQL Server 2016 + SAP HANA   • Sem ambiente de homologação          │
│  • Integrações via FTP (schedule noturno)    • Excel como "data warehouse"          │
│  • BI em Cognos (poucos reports ativos)      • Sem Data Quality                     │
│                                                                                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🟢 Arquitetura Proposta (TO-BE)

> Data Lake em 3 camadas baseado no pattern [AWS InsuranceLake](https://github.com/aws-solutions-library-samples/aws-insurancelake-etl). Serverless, escalável, governado.

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                      ARQUITETURA PROPOSTA (TO-BE)                                     │
│                                                                                      │
│  FONTES                    INGESTÃO          PROCESSAMENTO         CONSUMO           │
│  ──────                    ────────          ─────────────         ───────           │
│                                                                                      │
│  ┌────────────┐                                                                      │
│  │ Guidewire  │──┐                                                                   │
│  │ (Policies) │  │     ┌──────────┐     ┌──────────────┐     ┌──────────────┐       │
│  └────────────┘  ├────▶│  S3      │────▶│  AWS Glue    │────▶│  S3          │       │
│  ┌────────────┐  │     │ COLLECT  │     │  (PySpark)   │     │  CLEANSE     │       │
│  │ Duck Creek │──┤     │          │     │              │     │  (Parquet)   │       │
│  │ (Claims)   │  │     │  CSV     │     │ • Transform  │     │              │       │
│  └────────────┘  │     │  Raw     │     │ • Validate   │     │ • Tipado     │       │
│  ┌────────────┐  │     │  As-Is   │     │ • Enrich     │     │ • Validado   │       │
│  │  SAP FI    │──┤     └──────────┘     │ • Quarantine │     │ • Snake_case │       │
│  │ (Billing)  │  │          │           └──────────────┘     └──────┬───────┘       │
│  └────────────┘  │          │                  │                    │               │
│  ┌────────────┐  │          │           ┌──────▼───────┐     ┌──────▼───────┐       │
│  │    CRM     │──┤          │           │  Quarantine  │     │  S3          │       │
│  │(Proposals) │  │          │           │  (Dados Ruins)│    │  CONSUME     │       │
│  └────────────┘  │          │           └──────────────┘     │  (Analytics) │       │
│  ┌────────────┐  │          │                                │              │       │
│  │    SIU     │──┘          │                                │ • KPIs       │       │
│  │  (Fraud)   │             │                                │ • Loss Ratio │       │
│  └────────────┘             │                                │ • Funil      │       │
│                             │                                └──────┬───────┘       │
│                             │                                       │               │
│  ORQUESTRAÇÃO               │            GOVERNANÇA                 │  ANALYTICS    │
│  ────────────               │            ──────────                 │  ─────────    │
│                             │                                       │               │
│  ┌──────────────┐     ┌─────▼──────┐     ┌──────────────┐   ┌──────▼───────┐       │
│  │Step Functions│     │  S3 Event  │     │   Glue       │   │   Amazon     │       │
│  │              │◀────│  + Lambda  │     │  Data Catalog│   │   Athena     │       │
│  │ • Sequência │     │  (Trigger) │     │              │   │   (SQL)      │       │
│  │ • Retry     │     └────────────┘     │ • Schema     │   │              │       │
│  │ • Error     │                        │ • Partitions │   │ Query em     │       │
│  └──────────────┘                        │ • Crawlers   │   │ segundos     │       │
│                                          └──────────────┘   └──────────────┘       │
│                                                                                      │
│  OBSERVABILIDADE              ALERTAS              INFRA AS CODE                     │
│  ───────────────              ───────              ──────────────                    │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────────┐                  │
│  │  CloudWatch  │      │     SNS      │      │    Terraform     │                  │
│  │  • Logs      │      │  • Email     │      │  • Módulos       │                  │
│  │  • Metrics   │      │  • Threshold │      │  • Multi-env     │                  │
│  │  • Alarms    │      │  • DQ Alerts │      │  • State remoto  │                  │
│  └──────────────┘      └──────────────┘      └──────────────────┘                  │
│                                                                                      │
│  CI/CD                                                                               │
│  ─────                                                                               │
│  ┌──────────────────────────────────────────────────────────────┐                   │
│  │                    GitHub Actions                             │                   │
│  │  PR → terraform plan → Review → Merge → terraform apply      │                   │
│  │  • OIDC (sem chaves estáticas)                                │                   │
│  │  • Destroy protection                                         │                   │
│  │  • Drift detection                                            │                   │
│  └──────────────────────────────────────────────────────────────┘                   │
│                                                                                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

### Comparativo AS-IS vs TO-BE

| Dimensão | AS-IS (Hoje) | TO-BE (Após Projeto) |
|---|---|---|
| **Tempo de resposta** | 5-15 dias úteis | **< 1 minuto** (Athena) |
| **Qualidade** | Desconhecida (sem validação) | **Medida e monitorada** (SLA > 99%) |
| **Provisionamento** | Manual (2-3 semanas) | **Automático** (< 30 min, Terraform) |
| **Ambientes** | Apenas produção | **Dev + Staging + Prod** |
| **Deploy** | Manual, sem revisão | **CI/CD** com aprovação via PR |
| **Rastreabilidade** | Inexistente | **100% auditável** (Git + CloudWatch) |
| **Custo de dados** | Desconhecido | **Monitorado** (pay-per-query) |
| **Bus factor** | 1 pessoa | **Documentado + automatizado** |
| **Formato** | CSV + Excel | **Parquet** (10x mais eficiente) |
| **Governança** | Nenhuma | **LGPD-ready** (audit trail + access control) |

---

## 🚀 Os 4 Sprints

O projeto é entregue em **16 semanas**, com evolução progressiva de maturidade:

```
  Sprint 1              Sprint 2              Sprint 3              Sprint 4
  ────────              ────────              ────────              ────────
  Console AWS      →    + Data Quality   →    Terraform        →    + CI/CD
  (manual)              + Alertas             (código)              (automático)

  "Funciona"            "Funciona CERTO"      "Replica em 30min"    "Governa tudo"
```

| Sprint | Nome | Gatilho | Entrega | Maturidade |
|:---:|---|---|---|---|
| **01** | O Regulador Bateu na Porta | SUSEP pede dados em 5 dias | Pipeline ETL funcional | Console AWS |
| **02** | Dados Sujos, Decisão Errada | CFO perdeu R$ 4,2M | Qualidade + Quarentena + Alertas | Console + Scripts |
| **03** | Escala e Repetibilidade | CTO quer staging e prod | Infra como código, multi-env | Terraform |
| **04** | Entrega Contínua | Compliance exige governança | CI/CD com approval e audit trail | GitHub Actions |

> Cada sprint **constrói sobre o anterior**. Você não joga fora — evolui.

---

## 🛤️ Trilhas de Execução

Escolha seu modo de trabalho:

<table>
<tr>
<td width="50%" valign="top">

### 🧑 Trilha Individual
**1 engenheiro** faz tudo sozinho.

Ideal para: aprendizado independente, visão end-to-end, revisão acelerada.

```
trilha-individual/
├── desafio-01-regulador.md
├── desafio-02-qualidade.md
├── desafio-03-terraform.md
└── desafio-04-cicd.md
```

Duração: ~6-8 semanas (intensivo)

</td>
<td width="50%" valign="top">

### 👥 Trilhas em Equipe (A-E)
**5 engenheiros**, cada um com 1 domínio.

Ideal para: formação em time, simulação de projeto real, colaboração com Git.

| Trilha | Domínio | Pergunta |
|---|---|---|
| **A** | Sinistros | "Quanto pagamos?" |
| **B** | Apólices | "Quanto ganhamos?" |
| **C** | Billing | "Quem não paga?" |
| **D** | Propostas | "Onde perdemos?" |
| **E** | Fraudes | "Quem rouba?" |

Duração: ~16 semanas (paralelo)

</td>
</tr>
</table>

> 📖 Detalhes completos em [`desafios/pleno/README-TRILHAS.md`](desafios/pleno/README-TRILHAS.md)

---

## 📊 Dados Disponíveis

Dados em `sample-data/` simulam extrações reais dos sistemas da SeguraTudo:

| Arquivo | Sistema Fonte | Registros | Chave Principal | Relacionamento |
|---|---|---|---|---|
| `policy-data.csv` | Guidewire PolicyCenter | 10 apólices | `PolicyNumber` | — (base) |
| `claim-data.csv` | Duck Creek Claims | 10 sinistros | `ClaimId` | → `PolicyNumber` |
| `billing-data.csv` | SAP FI | 32 parcelas | `BillingId` | → `PolicyNumber` |
| `proposal-data.csv` | CRM Interno | 20 propostas | `ProposalId` | → (LOB + State) |
| `fraud-data.csv` | SIU (Investigação) | 10 avaliações | `FraudAssessmentId` | → `ClaimId` |
| `lookup-data.json` | Tabelas internas | 8 categorias | — | Enriquecimento |

**Modelo de dados:**

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│  PROPOSALS   │       │   POLICIES   │       │    CLAIMS    │
│              │       │              │       │              │
│ ProposalId   │       │ PolicyNumber │◄──────│ PolicyNumber │
│ Status       │       │ Premium      │       │ ClaimId      │──┐
│ Channel      │       │ LOB          │       │ Incurred     │  │
│ QuotedPremium│       │ State        │       │ Status       │  │
└──────────────┘       └──────┬───────┘       └──────────────┘  │
                              │                                  │
                       ┌──────▼───────┐       ┌──────────────┐  │
                       │   BILLING    │       │    FRAUD     │  │
                       │              │       │              │  │
                       │ PolicyNumber │       │ ClaimId      │◄─┘
                       │ Installment  │       │ FraudScore   │
                       │ Status       │       │ RiskLevel    │
                       │ Amount       │       │ Indicators   │
                       └──────────────┘       └──────────────┘
```

Para volumes maiores (testes de performance):
```bash
python scripts/generate-sample-data-v2.py --policies 50000 --years 3 --dirty
```

---

## 📈 Progressão por Senioridade

<table>
<tr>
<td width="33%" valign="top">

### 🟢 Junior
**Em construção**

Mais guiado. Passo-a-passo. Foco em aprender cada serviço AWS individualmente.

**Perfil:** Migrando para dados. Python/SQL básico.

</td>
<td width="34%" valign="top">

### 🟡 Pleno ← _este programa_
**Disponível**

Sem código de solução. Problema + contexto + critérios. Decisão é do engenheiro.

**Perfil:** 2-4 anos. Quer evoluir para sênior.

</td>
<td width="33%" valign="top">

### 🔴 Senior
**Em construção**

Trade-offs de arquitetura. Multi-tenant. FinOps. Streaming. ML. DR.

**Perfil:** 5+ anos. Quer liderar projetos.

</td>
</tr>
</table>

---

## 📁 Estrutura do Repositório

```
.
├── 📄 README.md                               ← Você está aqui
├── 📂 sample-data/                            ← Dados dos sistemas do cliente
│   ├── policy-data.csv                        ← Guidewire (10 apólices)
│   ├── claim-data.csv                         ← Duck Creek (10 sinistros)
│   ├── billing-data.csv                       ← SAP FI (32 parcelas)
│   ├── proposal-data.csv                      ← CRM (20 propostas)
│   ├── fraud-data.csv                         ← SIU (10 avaliações)
│   └── lookup-data.json                       ← Tabelas de referência
├── 📂 desafios/
│   ├── CONTEXTO-EMPRESA.md                    ← Perfil completo do cliente
│   ├── CONTEXTO-PARA-OUTRA-SESSAO.md          ← Resumo para compartilhar contexto
│   ├── README.md                              ← Visão geral dos desafios
│   └── 📂 pleno/
│       ├── README-TRILHAS.md                  ← Mapa de todas as trilhas
│       ├── 📂 trilha-individual/              ← 🧑 Modo solo (4 desafios)
│       ├── 📂 trilha-a-sinistros/             ← 👥 Eng A (4 desafios)
│       ├── 📂 trilha-b-apolices/              ← 👥 Eng B (4 desafios)
│       ├── 📂 trilha-c-faturamento/           ← 👥 Eng C (4 desafios)
│       ├── 📂 trilha-d-propostas/             ← 👥 Eng D (4 desafios)
│       ├── 📂 trilha-e-fraudes/               ← 👥 Eng E (4 desafios)
│       └── 📂 integracao/                     ← 🤝 Desafio final (cross-domain)
└── 📂 scripts/
    ├── generate-sample-data-v2.py             ← Gerador de massa (5 bases integradas)
    ├── deploy-dev.ps1                         ← Deploy Terraform (Windows)
    ├── destroy-dev.ps1                        ← Destroy ambiente
    ├── load-sample-data.ps1                   ← Upload dados para S3
    ├── sync-etl-scripts.ps1                   ← Sync PySpark do InsuranceLake
    ├── setup-s3-trigger.ps1/.sh               ← Lambda trigger S3→Step Functions
    ├── setup-github-oidc-role.sh              ← OIDC para GitHub Actions
    └── full-deploy-from-scratch.sh            ← Deploy completo (CloudShell)
```

---

## ⚡ Quick Start

```bash
# 1. Clone o repositório
git clone https://github.com/edmicar/Aprendizado_DataA_Ed.git
cd Aprendizado_DataA_Ed

# 2. Leia o contexto do cliente
cat desafios/CONTEXTO-EMPRESA.md

# 3. Escolha sua trilha
cat desafios/pleno/README-TRILHAS.md

# 4. (Opcional) Gere massa de dados
python scripts/generate-sample-data-v2.py --policies 1000 --dirty

# 5. Comece pelo Sprint 1 da sua trilha
```

### Pré-requisitos

| Ferramenta | Versão Mínima | Quando Precisa |
|---|---|---|
| Conta AWS (sandbox) | — | Sprint 1+ |
| AWS CLI | 2.x | Sprint 1+ |
| Python | 3.9+ | Scripts auxiliares |
| Terraform | 1.5+ | Sprint 3+ |
| Git + GitHub | — | Sprint 4 |

---

## 📚 Referências

| Recurso | Uso |
|---|---|
| [AWS InsuranceLake Workshop](https://catalog.workshops.aws/workshops/0a85653e-07e9-41a8-960a-2d1bb592331b) | Arquitetura de referência |
| [InsuranceLake ETL (GitHub)](https://github.com/aws-solutions-library-samples/aws-insurancelake-etl) | Código fonte do pattern |
| [AWS Glue Developer Guide](https://docs.aws.amazon.com/glue/latest/dg/) | PySpark + Data Quality |
| [Amazon Athena User Guide](https://docs.aws.amazon.com/athena/latest/ug/) | SQL sobre S3 |
| [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) | IaC |
| [GitHub Actions Docs](https://docs.github.com/en/actions) | CI/CD |
| [SUSEP — Dados Abertos](https://www2.susep.gov.br/menuestatistica/SES/principal.aspx) | Mercado real de seguros |

---

## 🤝 Contribuição

Contribuições são bem-vindas! Se quiser adicionar:
- Desafios Junior ou Senior
- Novos domínios de dados (Subscrição, Resseguro, etc.)
- Dashboards (QuickSight, Grafana)
- Módulo de streaming (Kinesis)
- Módulo de ML (SageMaker)

Abra uma issue ou PR.

---

## 📄 Licença

Este material é de uso educacional. Dados são 100% fictícios. A SeguraTudo Seguros não existe.

---

<p align="center">
  <i>Baseado na arquitetura <a href="https://github.com/aws-solutions-library-samples/aws-insurancelake-etl">AWS InsuranceLake</a>.</i><br/>
  <i>Programa de formação para engenheiros de dados que querem evoluir resolvendo problemas reais.</i>
</p>

# Contexto para Outra Sessão / Outra Janela do Kiro

## O que é este repositório

Este é um **programa de formação para engenheiros de dados** que simula um engajamento real de consultoria. Uma consultoria foi "contratada" pela seguradora fictícia **SeguraTudo Seguros** para construir um Data Lake analítico na AWS.

## Estrutura Atual

```
Aprendizado_Insurance/
├── README.md                              ← Overview (com história, stakeholders, progressão)
├── sample-data/                           ← 5 CSVs + 1 JSON de lookup
│   ├── policy-data.csv                    ← 10 apólices (Guidewire)
│   ├── claim-data.csv                     ← 10 sinistros (Duck Creek)
│   ├── billing-data.csv                   ← 32 parcelas (SAP FI)
│   ├── proposal-data.csv                  ← 20 propostas (CRM)
│   ├── fraud-data.csv                     ← 10 avaliações de fraude (SIU)
│   └── lookup-data.json                   ← Mapeamentos código→nome (8 categorias)
├── desafios/
│   ├── CONTEXTO-EMPRESA.md                ← Perfil completo da SeguraTudo
│   ├── CONTEXTO-PARA-OUTRA-SESSAO.md      ← Este arquivo
│   ├── README.md                          ← Visão geral do programa
│   └── pleno/
│       ├── README-TRILHAS.md              ← Mapa das 5 trilhas (com resultados esperados)
│       ├── desafio-01-regulador.md        ← Sprint 1: ETL (5 sub-desafios: 1.1 a 1.5)
│       ├── desafio-02-qualidade.md        ← Sprint 2: DQ (5 sub-desafios: 2.1 a 2.5)
│       ├── desafio-03-terraform.md        ← Sprint 3: IaC (6 sub-desafios: 3.1 a 3.6)
│       ├── desafio-04-cicd.md             ← Sprint 4: CI/CD (6 sub-desafios: 4.1 a 4.6)
│       ├── trilha-a-sinistros/            ← Eng A: desafio-a1 a a4
│       ├── trilha-b-apolices/             ← Eng B: desafio-b1 a b4
│       ├── trilha-c-faturamento/          ← Eng C: desafio-c1 a c4
│       ├── trilha-d-propostas/            ← Eng D: desafio-d1 a d4
│       ├── trilha-e-fraudes/              ← Eng E: desafio-e1 a e4
│       └── integracao/                    ← Desafio final (cross-domain)
└── scripts/
    ├── generate-sample-data-v2.py         ← Gerador v2 (5 bases, integridade referencial)
    ├── deploy-dev.ps1 / destroy-dev.ps1   ← Deploy/destroy Terraform
    ├── load-sample-data.ps1               ← Upload dados para S3
    ├── sync-etl-scripts.ps1               ← Sync scripts PySpark do InsuranceLake
    ├── setup-s3-trigger.ps1/.sh           ← Lambda trigger S3→Step Functions
    ├── setup-github-oidc-role.sh          ← OIDC para GitHub Actions
    └── full-deploy-from-scratch.sh        ← Deploy completo (CloudShell)
```

## Progressão dos Desafios

| Sprint | Tema | Sub-desafios | Trilhas |
|---|---|---|---|
| 01 | O Regulador Bateu na Porta | 1.1 S3, 1.2 Glue, 1.3 Athena, 1.4 StepFn, 1.5 Loss Ratio | A1-E1 |
| 02 | Dados Sujos, Decisão Errada | 2.1 Regras, 2.2 Quarentena, 2.3 SNS, 2.4 Tabela, 2.5 Métricas | A2-E2 |
| 03 | Escala e Repetibilidade | 3.1 Backend, 3.2 S3, 3.3 IAM+Glue, 3.4 Athena, 3.5 Multi-env, 3.6 E2E | A3-E3 |
| 04 | Entrega Contínua | 4.1 Plan, 4.2 Apply, 4.3 OIDC, 4.4 Protection, 4.5 Destroy, 4.6 Drift | A4-E4 |

## Modalidades

- **Individual:** Os 4 desafios (01-04) funcionam para 1 engenheiro com todos os dados
- **Equipe (5 eng):** Cada engenheiro pega 1 trilha (A-E), trabalham em paralelo, integram no final
- **Junior:** Em construção (mais guiado)
- **Senior:** Em construção (arquitetura, trade-offs, FinOps)

## Princípios do Material

1. Simula trabalho real — E-mails, reuniões, stakeholders com personalidade
2. Sem código de solução — Apenas problema, contexto e critérios de aceite
3. Decisão é do engenheiro — Ele escolhe como resolver
4. Progressão incremental — Sub-desafios granulares (X.1, X.2, X.3...)
5. Resultados esperados — Cada trilha mostra o output final das queries
6. Integridade referencial — PolicyNumber conecta tudo entre trilhas

## Referência Técnica

- Baseado na arquitetura **AWS InsuranceLake** (3 camadas: collect → cleanse → consume)
- Stack: S3, Glue, Athena, CloudWatch, SNS, DynamoDB, Step Functions, Lambda
- IaC: Terraform
- CI/CD: GitHub Actions
- Domínio: Seguros (Loss Ratio, sinistralidade, apólices, regulação SUSEP)

## Gerador de Dados (v2)

`scripts/generate-sample-data-v2.py` gera todas as 5 bases com:
- Integridade referencial (PolicyNumber conecta tudo)
- Distribuições realistas (baseadas em dados públicos SUSEP)
- Sazonalidade e correlações de negócio
- Dados sujos opcionais (`--dirty`)
- Escalável de 10 a 1M+ registros

## Como usar em outra sessão Kiro

> "Leia o arquivo desafios/CONTEXTO-PARA-OUTRA-SESSAO.md para entender o contexto. 
> Este é um programa de formação que simula um engajamento real de consultoria 
> para uma seguradora fictícia (SeguraTudo Seguros). Tem 5 trilhas paralelas para 
> 5 engenheiros, progressão incremental (Console → Terraform → CI/CD), e gerador 
> de massa de dados com integridade referencial entre 5 tabelas."

## O que NÃO alterar sem contexto

- Os arquivos em `sample-data/` — são referenciados nos desafios
- O nome da empresa fictícia (SeguraTudo Seguros) — está em todos os documentos
- Os nomes dos stakeholders — são referenciados entre desafios
- A progressão Console → Terraform → CI/CD — é intencional e pedagógica
- A chave `PolicyNumber` — conecta todas as 5 tabelas

## Possíveis extensões futuras

- [ ] Desafios Junior (mais guiados, conceitos básicos)
- [ ] Desafios Senior (arquitetura, trade-offs, multi-tenant, FinOps)
- [ ] Módulo de streaming (Kinesis + near-real-time)
- [ ] Módulo de ML (detecção de fraude com SageMaker)
- [ ] Dashboard QuickSight pré-montado
- [ ] Data Mesh (cada trilha como data product)
- [ ] Gabarito privado (repo separado com soluções de referência)

# Trilha Individual — Missão Solo

## Para quem prefere resolver tudo sozinho

---

## Quando Usar Esta Trilha

Esta trilha é para **1 engenheiro trabalhando sozinho** com TODOS os 5 domínios de dados. Em vez de dividir entre 5 pessoas, você faz tudo: apólices, sinistros, billing, propostas e fraudes.

**Use esta trilha quando:**
- Há apenas 1 engenheiro no programa
- O engenheiro quer experiência end-to-end (não quer focar em 1 domínio só)
- É uma revisão/aceleração (já fez as trilhas A-E e quer consolidar)
- Quer fazer como preparação antes de liderar uma equipe

**Use as trilhas A-E quando:**
- São 5 engenheiros trabalhando em paralelo
- O objetivo é simular trabalho em equipe (conflitos de merge, dependências)
- Quer experiência mais profunda em 1 domínio específico

---

## A Diferença

| Aspecto | Trilha Individual | Trilhas A-E (equipe) |
|---|---|---|
| Engenheiros | 1 | 5 |
| Dados | Todos os 5 CSVs | 1 CSV por pessoa |
| Pipeline | 1 pipeline "monolito" | 5 pipelines separados |
| Sprint 3 | Você faz TODOS os módulos Terraform | Cada um faz 1 módulo |
| Sprint 4 | Você faz a esteira inteira | Cada um faz 1 peça |
| Conflitos de merge | Nenhum (você é o único) | Esperados e intencionais |
| Integração | Automática (você já tem tudo) | Desafio final em equipe |
| Duração | ~6-8 semanas (intensivo) | ~16 semanas (paralelo) |

---

## O Cenário

É o mesmo da equipe: Ricardo pediu urgente, SUSEP quer dados em 5 dias, Patricia precisa de números confiáveis. A diferença é que você é o **único engenheiro alocado**. Toda responsabilidade é sua.

> "Sei que é puxado pra uma pessoa só. Mas preciso que funcione. Depois a gente traz mais gente." — Ricardo Tanaka

---

## Estrutura

```
trilha-individual/
├── README.md                       ← Este arquivo
├── desafio-01-regulador.md         ← Sprint 1: Pipeline ETL (todos os dados)
├── desafio-02-qualidade.md         ← Sprint 2: Data Quality (todas as regras)
├── desafio-03-terraform.md         ← Sprint 3: IaC (todos os módulos)
└── desafio-04-cicd.md              ← Sprint 4: CI/CD (esteira completa)
```

---

## Os 4 Sprints

### Sprint 1 — O Regulador Bateu na Porta
**Arquivo:** `desafio-01-regulador.md`

Construir o pipeline ETL para TODOS os 5 domínios. Sub-desafios incrementais:
1. S3 (buckets + upload de todos os CSVs)
2. Glue Job (transformação de claims E policies)
3. Catalog + Athena (tabelas consultáveis)
4. Step Functions (orquestração)
5. Loss Ratio (query final que responde à SUSEP)

**Resultado esperado:**
```
| line_of_business | earned_premium | total_incurred | loss_ratio |
|-----------------|----------------|----------------|------------|
| Business        | 38.500,00      | 95.000,00      | 246,8%     |
| Home            | 21.766,67      | 52.200,00      | 239,8%     |
| Auto            | 19.083,33      | 27.200,00      | 142,5%     |
```

---

### Sprint 2 — Dados Sujos, Decisão Errada
**Arquivo:** `desafio-02-qualidade.md`

Adicionar qualidade de dados em TODOS os domínios. Você implementa regras para claims, policies, billing, proposals e fraud. Sub-desafios:
1. Regras de qualidade por domínio
2. Quarentena com metadados
3. Alertas SNS
4. Tabelas de quarentena no Athena
5. Evidência: métricas antes vs depois

**Resultado esperado:** Loss Ratio corrigido (sem dados sujos inflando) + alerta recebido por email.

---

### Sprint 3 — Escala e Repetibilidade
**Arquivo:** `desafio-03-terraform.md`

Codificar TODA a infraestrutura. Você cria todos os módulos:
1. Backend (state remoto)
2. Módulo S3
3. Módulos IAM + Glue ETL (para cada domínio)
4. Módulos Athena + Alerting + Catalog
5. Multi-environment (dev + staging)
6. Validação end-to-end

**Resultado esperado:** `terraform destroy` + `terraform apply` recria tudo em < 30 min.

---

### Sprint 4 — Entrega Contínua
**Arquivo:** `desafio-04-cicd.md`

Implementar a esteira CI/CD completa sozinho:
1. Workflow de plan (PR)
2. Workflow de apply (merge)
3. OIDC (segurança)
4. Branch protection + environments
5. Proteção contra destroy
6. Drift detection

**Resultado esperado:** PR → Plan auto → Review → Merge → Apply auto → Infra atualizada.

---

## Vantagens da Trilha Individual

1. **Visão end-to-end** — Você entende TUDO, de ponta a ponta
2. **Sem dependências** — Não espera ninguém entregar
3. **Integração nativa** — Como você fez tudo, as queries cross-domain funcionam de primeira
4. **Velocidade** — Sem overhead de coordenação
5. **Preparação para liderança** — Quando liderar a equipe de 5, você já sabe como tudo se conecta

## Desvantagens

1. **Volume de trabalho** — É 5x mais trabalho que 1 trilha
2. **Sem experiência de equipe** — Não pratica merge conflicts, code review, dependências
3. **Sem pressão de prazo real** — Ninguém está esperando pela sua entrega para começar a deles

---

## Dica de Execução

Se está fazendo sozinho, recomendo esta ordem por sprint:

**Sprint 1:**
1. Policies primeiro (é a base)
2. Claims segundo (depende de policies para Loss Ratio)
3. Billing (depende de policies)
4. Proposals (independente)
5. Fraud (depende de claims)

**Sprint 2:**
- Comece por claims (é onde a Patricia teve o problema)
- Depois policies (base para tudo)
- Billing, Proposals, Fraud em qualquer ordem

**Sprint 3:**
- Comece pelo módulo S3 (todos dependem)
- Depois IAM (Glue precisa)
- Depois os Glue Jobs (um por domínio)
- Por último Athena + Alerting

---

*"Sei que é puxado pra uma pessoa só. Mas se funcionar, você é o cara que entende o Data Lake inteiro de cabo a rabo." — Ricardo Tanaka*

# Trilhas — Escolha seu Modo de Jogo

## Duas Formas de Executar o Programa

| Modo | Engenheiros | Pasta | Quando usar |
|---|---|---|---|
| **Individual** | 1 | `trilha-individual/` | Um engenheiro faz tudo sozinho (visão end-to-end) |
| **Equipe** | 5 | `trilha-a/` a `trilha-e/` + `integracao/` | Cada um com seu domínio (simula projeto real) |

---

## Trilha Individual (Missão Solo)

Para **1 engenheiro** que quer (ou precisa) fazer tudo sozinho.

Você cuida de todos os 5 domínios: apólices, sinistros, billing, propostas e fraudes. É mais trabalho, mas dá visão completa do Data Lake. Sem dependências, sem esperar ninguém.

```
trilha-individual/
├── desafio-01-regulador.md     ← Sprint 1: Pipeline de TODOS os dados
├── desafio-02-qualidade.md     ← Sprint 2: DQ de TODOS os domínios
├── desafio-03-terraform.md     ← Sprint 3: TODOS os módulos Terraform
└── desafio-04-cicd.md          ← Sprint 4: Esteira CI/CD completa
```

Cada desafio tem sub-desafios incrementais (1.1, 1.2, 1.3...) para que você entregue valor a cada etapa. Veja o `README.md` dentro da pasta para detalhes.

**Prós:** Visão 360°, velocidade, sem coordenação.
**Contras:** Não pratica trabalho em equipe, 5x mais esforço.

---

## Trilhas em Equipe (5 Paralelas)

## A Primeira Reunião

Quinta-feira, 9h. Sala de reunião "Itaim" no 4º andar da SeguraTudo. Ricardo Tanaka projetou um slide com 5 caixas e olhou para vocês:

> "Pessoal, são 5 domínios de dados que precisam ir para o Data Lake. Cada um de vocês vai liderar um. São independentes no desenvolvimento, mas no final eles TÊM que conversar entre si. O `PolicyNumber` conecta tudo. Se o número de apólice da Trilha A não bate com o da Trilha B, nosso Loss Ratio vai para o espaço."

Ele virou para o quadro e desenhou:

```
         ┌─────────────────────────────────────────────────┐
         │            DATA LAKE SEGURATUDO                  │
         │                                                  │
    ┌────┴────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌┴────────┐
    │SINISTROS│  │APÓLICES │  │BILLING  │  │PROPOSTAS│  │ FRAUDES │
    │Eng. A   │  │Eng. B   │  │Eng. C   │  │Eng. D   │  │Eng. E   │
    │         │  │         │  │         │  │         │  │         │
    │"Quanto  │  │"Quanto  │  │"Quem não│  │"Onde    │  │"Quem nos│
    │pagamos?"│  │ganhamos?"│ │ paga?"  │  │perdemos?"│ │ rouba?" │
    └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘
         │            │            │            │            │
         └────────────┴────────────┴────────────┴────────────┘
                              │
                    PolicyNumber (chave)
                              │
                    ┌─────────▼──────────┐
                    │  VISÃO INTEGRADA    │
                    │  (Desafio Final)    │
                    │                     │
                    │  • Loss Ratio Real  │
                    │  • Risco por Cliente│
                    │  • Funil Completo   │
                    └─────────────────────┘
```

---

## Como Funciona

Cada engenheiro é **dono** do seu domínio. Isso significa:

1. **Sprint 1-2:** Você trabalha sozinho. Seu pipeline, suas regras, seus dados.
2. **Sprint 3:** Todos contribuem módulos Terraform para o MESMO repositório. Conflitos de merge são esperados.
3. **Sprint 4:** Uma esteira CI/CD ÚNICA para todo o time. Cada um implementa uma parte.
4. **Integração:** Queries que cruzam domínios. Só funciona se todos entregaram.

**Se um engenheiro atrasar, a integração não funciona.** Isso é intencional — simula projeto real.

---

## Trilha A — Sinistros (Claims)

### O Dia-a-Dia

Você chega às 9h e abre o Slack. Mensagem da Patricia (CFO):

> "O Loss Ratio deste mês bateu 142%. Mês passado era 89%. Isso é real ou tem dado errado de novo?"

Você precisa responder em 1 hora. Para isso, os dados de sinistros precisam estar limpos, tipados e disponíveis para query SQL em segundos.

### Sua Responsabilidade

O domínio de sinistros é o "quanto gastamos". Todo evento coberto por uma apólice gera um sinistro com um valor incorrido. O Loss Ratio (sinistros ÷ prêmio ganho) é A métrica que o regulador e o board olham todo mês.

### Os Dados (`claim-data.csv`)

```
ClaimId    | PolicyNumber  | AccidentDate | IncurredAmount | ClaimStatus | ClaimType
CLM-001    | POL-2024-001  | 2024-03-22   | 8,500.00       | Paid        | Collision
CLM-002    | POL-2024-001  | 2024-06-15   | 3,200.00       | Open        | Theft
CLM-003    | POL-2024-002  | 2024-04-10   | 12,000.00      | Paid        | Total Loss
CLM-004    | POL-2024-003  | 2024-02-28   | 45,000.00      | Paid        | Fire
CLM-005    | POL-2024-004  | 2024-05-20   | 5,500.00       | Paid        | Collision
...
```

### O que Esperar no Final

Após completar todos os sub-desafios, sua query no Athena deve retornar:

```
| claim_type         | total_claims | total_incurred | avg_incurred | status_paid |
|--------------------|-------------|----------------|--------------|-------------|
| Collision          | 3           | 23,800.00      | 7,933.33     | 3           |
| Fire               | 1           | 45,000.00      | 45,000.00    | 1           |
| Total Loss         | 1           | 12,000.00      | 12,000.00    | 1           |
| Business Interrupt.| 1           | 52,000.00      | 52,000.00    | 0           |
| Property Damage    | 1           | 15,000.00      | 15,000.00    | 1           |
| Theft              | 1           | 3,200.00       | 3,200.00     | 0           |
| Water Damage       | 1           | 7,200.00       | 7,200.00     | 1           |
```

**Total incorrido:** R$ 186.200,00 em 10 sinistros.

### Desafios da Trilha
- `desafio-a1.md` — Pipeline completo (S3 → Glue → Athena → Step Functions)
- `desafio-a2.md` — Qualidade (dados sujos, quarentena, alertas)
- `desafio-a3.md` — Terraform (módulo `glue-etl-claims`)
- `desafio-a4.md` — CI/CD (workflow de plan no PR)

---

## Trilha B — Apólices (Policies)

### O Dia-a-Dia

Ricardo te puxa para um café:

> "Olha, as apólices são a base de tudo. Se você não entregar a tabela de apólices limpa e correta, o Loss Ratio do engenheiro A vai estar errado, o billing do C não vai bater, e o D não vai saber o que converteu. Você é o alicerce."

Pressão? Sim. Mas é real — em qualquer empresa de seguros, a base de apólices é a "fonte da verdade".

### Sua Responsabilidade

O domínio de apólices é o "quanto ganhamos". Cada apólice tem um prêmio escrito (valor total da cobertura) e um prêmio ganho (proporcional ao tempo decorrido). É a base para TODO cálculo financeiro.

### Os Dados (`policy-data.csv`)

```
PolicyNumber | EffectiveDate | ExpirationDate | WrittenPremium | EarnedPremium | LOB      | State
POL-2024-001 | 01/15/2024    | 01/15/2025     | 12,000.00      | 6,000.00      | Auto     | SP
POL-2024-002 | 02/01/2024    | 02/01/2025     | 8,500.00       | 4,958.33      | Auto     | RJ
POL-2024-003 | 01/01/2024    | 01/01/2025     | 25,000.00      | 12,500.00     | Home     | SP
POL-2024-005 | 01/01/2024    | 01/01/2025     | 45,000.00      | 22,500.00     | Business | SP
...
```

**Atenção:** Datas em formato americano (`MM/DD/YYYY`) — o Guidewire exporta assim.

### O que Esperar no Final

```
| line_of_business | policies | total_written  | total_earned  | avg_premium | new | renewal |
|-----------------|----------|----------------|---------------|-------------|-----|---------|
| Auto            | 4        | 38,500.00      | 19,083.33     | 9,625.00    | 2   | 2       |
| Home            | 3        | 52,800.00      | 21,766.67     | 17,600.00   | 1   | 2       |
| Business        | 2        | 77,000.00      | 38,500.00     | 38,500.00   | 1   | 1       |
```

E combinado com Trilha A (Loss Ratio por ramo):

```
| line_of_business | earned_premium | total_incurred | loss_ratio_pct |
|-----------------|----------------|----------------|----------------|
| Auto            | 19,083.33      | 27,200.00      | 142.5%         |
| Home            | 21,766.67      | 52,200.00      | 239.8%         |
| Business        | 38,500.00      | 95,000.00      | 246.8%         |
```

### Desafios da Trilha
- `desafio-b1.md` — Pipeline de apólices + KPIs por ramo
- `desafio-b2.md` — Qualidade (datas impossíveis, prêmios negativos, duplicatas)
- `desafio-b3.md` — Terraform (módulos S3 + Catalog — lidera infraestrutura compartilhada)
- `desafio-b4.md` — CI/CD (workflow de apply no merge)

---

## Trilha C — Faturamento (Billing)

### O Dia-a-Dia

Patricia te chama na sala dela. Porta fechada. Ela fala baixo:

> "A gente só descobre que um segurado parou de pagar quando a apólice já cancelou. Aí ele bate o carro e tenta acionar o seguro. Vira processo jurídico. Estou perdendo dinheiro dos dois lados. Eu preciso saber quem está inadimplente AGORA, não daqui 90 dias."

Ela abre uma planilha com 50 mil linhas. Parcelas. Boletos. PIX. Cartão. Tudo misturado.

> "Organiza isso pra mim."

### Sua Responsabilidade

Faturamento é o "quem está pagando". Cada apólice gera 1, 4, ou 12 parcelas. Cada parcela tem um vencimento. Se passou do vencimento e não pagou → inadimplente. Inadimplência alta = risco para a empresa.

### Os Dados (`billing-data.csv`)

```
BillingId | PolicyNumber | Installment | Total | DueDate    | Amount   | Status  | Method
BILL-001  | POL-2024-001 | 1           | 4     | 2024-01-15 | 3,000.00 | Paid    | CreditCard
BILL-002  | POL-2024-001 | 2           | 4     | 2024-02-15 | 3,000.00 | Paid    | CreditCard
BILL-003  | POL-2024-001 | 3           | 4     | 2024-03-15 | 3,000.00 | Paid    | CreditCard
BILL-004  | POL-2024-001 | 4           | 4     | 2024-04-15 | 3,000.00 | Overdue | CreditCard
...
```

32 registros. Parcelas de 10 apólices. Mix de Paid, Pending, Overdue, Cancelled.

### O que Esperar no Final

```
| status    | parcelas | total_amount | pct_total |
|-----------|----------|--------------|-----------|
| Paid      | 21       | 68,279.67    | 65.4%     |
| Pending   | 5        | 16,325.00    | 15.6%     |
| Overdue   | 5        | 15,524.33    | 14.9%     |
| Cancelled | 1        | 4,500.00     | 4.3%      |
```

Inadimplência por método de pagamento:
```
| payment_method | total_parcelas | overdue | overdue_rate |
|----------------|---------------|---------|--------------|
| BankSlip       | 10            | 3       | 30.0%        |
| DirectDebit    | 7             | 2       | 28.6%        |
| CreditCard     | 10            | 1       | 10.0%        |
| PIX            | 5             | 0       | 0.0%         |
```

**Insight:** Boleto tem 3x mais inadimplência que cartão de crédito. Migrar segurados para débito automático ou PIX reduziria inadimplência.

### Desafios da Trilha
- `desafio-c1.md` — Pipeline de billing + métricas de inadimplência
- `desafio-c2.md` — Qualidade (parcela 5 de 4, valores negativos, status inconsistente)
- `desafio-c3.md` — Terraform (módulos Alerting + IAM — lidera alertas)
- `desafio-c4.md` — CI/CD (configurar OIDC — segurança)

---

## Trilha D — Propostas (Proposals)

### O Dia-a-Dia

Reunião com o diretor comercial. Ele está irritado:

> "O canal Digital deveria ser nosso futuro. Investimos R$ 2 milhões no app. Mas olho os números e a conversão é 35%. O corretor converte 65% gastando muito menos. Estou jogando dinheiro fora?"

Ricardo intervém:

> "O problema é que os dados de propostas estão em planilha do CRM antigo. Ninguém confia nos números. Pode ter duplicata, proposta teste, cotação sem valor..."

Você precisa dar ao comercial UMA resposta confiável: qual canal converte mais, a que custo.

### Sua Responsabilidade

Propostas são o funil comercial. Todo contrato começa como uma cotação. Nem toda cotação vira apólice. A taxa de conversão (propostas aceitas ÷ total de propostas) mede a eficiência comercial.

### Os Dados (`proposal-data.csv`)

```
ProposalId    | ProposalDate | ProspectName   | LOB      | State | QuotedPremium | Status   | Channel | Agent
PROP-2024-001 | 2024-01-10   | João Silva     | Auto     | SP    | 12,000.00     | Accepted | Direct  | AGT-101
PROP-2024-004 | 2024-01-18   | Roberto Dias   | Auto     | MG    | 14,500.00     | Rejected | Direct  | AGT-302
PROP-2024-006 | 2024-02-05   | Fernanda Lima  | Home     | RS    | 11,000.00     | Expired  | Digital | AGT-415
PROP-2024-014 | 2024-03-20   | Global Corp    | Business | SP    | 68,000.00     | Pending  | Partner | AGT-101
...
```

20 propostas. Mix de canais e status.

### O que Esperar no Final

```
| channel     | propostas | aceitas | conversao | premium_medio_cotado | premium_convertido |
|-------------|-----------|---------|-----------|---------------------|-------------------|
| Direct      | 6         | 4       | 66.7%     | 25,533.33           | 102,133.33        |
| Broker      | 6         | 4       | 66.7%     | 12,666.67           | 50,666.67         |
| Digital     | 5         | 2       | 40.0%     | 13,760.00           | 27,520.00         |
| Partnership | 3         | 2       | 66.7%     | 38,166.67           | 76,333.33         |
```

**Insight:** Digital converte 40% — quase metade dos outros canais. Mas o ticket médio é alto. Valor de prêmio convertido por proposta pode justificar o investimento. O comercial precisa decidir: volume (corretor) ou ticket (digital)?

### Desafios da Trilha
- `desafio-d1.md` — Pipeline de propostas + funil por canal
- `desafio-d2.md` — Qualidade (duplicatas inflam denominador, premium zerado)
- `desafio-d3.md` — Terraform (módulo Athena + Named Queries — lidera analytics)
- `desafio-d4.md` — CI/CD (branch protection + destroy protection)

---

## Trilha E — Fraudes (Fraud Detection)

### O Dia-a-Dia

E-mail da Dra. Fernanda (Compliance), marcado como confidencial:

> "Engenheiro E — preciso falar com você em particular. Os dados de fraude são SENSÍVEIS. Se vazar que estamos investigando o segurado X, ele destrói evidências. Quero que você trate este domínio com controle de acesso diferenciado. Nem todo engenheiro pode ver esta tabela. Entendido?"

Depois, no café:

> "Entre nós: estimamos que 8 a 12% dos sinistros têm algum componente fraudulento. Em R$, isso são R$ 180 milhões por ano. Se melhorarmos a detecção em 2 pontos percentuais, são R$ 36 milhões de economia. Seu pipeline vale ouro."

### Sua Responsabilidade

Fraude é o "quem está nos roubando". Cada sinistro recebe uma avaliação de fraude com score (0 a 1) e indicadores. Scores altos desencadeiam investigação formal. Os dados são sensíveis — exigem controle de acesso.

### Os Dados (`fraud-data.csv`)

```
AssessmentId | ClaimId | PolicyNumber | Date       | Score | Indicators                            | Status
FRD-001      | CLM-001 | POL-2024-001 | 2024-03-25 | 0.15  | none                                  | Cleared
FRD-002      | CLM-002 | POL-2024-001 | 2024-06-18 | 0.72  | multiple_claims;high_value_to_premium  | Under Investigation
FRD-003      | CLM-003 | POL-2024-002 | 2024-04-15 | 0.85  | total_loss_new_policy;inconsistent     | Under Investigation
FRD-008      | CLM-008 | POL-2024-007 | 2024-04-10 | 0.65  | new_policy_quick_claim;shop_flagged    | Under Investigation
...
```

10 avaliações vinculadas aos 10 sinistros.

### O que Esperar no Final

```
| risk_level | assessments | avg_score | investigation_rate |
|------------|------------|-----------|-------------------|
| Low        | 5          | 0.14      | 0%                |
| Medium     | 2          | 0.50      | 50%               |
| High       | 2          | 0.69      | 100%              |
| Critical   | 1          | 0.85      | 100%              |
```

Análise cruzada com sinistros (Trilhas A + E):
```
| risk_level | total_incurred | pct_of_total_claims | potencial_fraude |
|------------|---------------|--------------------|--------------------|
| High+Crit  | R$ 25,000     | 13.4%              | R$ 25,000 em risco |
| Low+Med    | R$ 161,200    | 86.6%              | Legítimo           |
```

**Insight:** 3 sinistros (13.4% do total) concentram R$ 25.000 com score de fraude elevado. Se confirmados, o Loss Ratio REAL da empresa é menor do que o reportado. A Patricia deveria tomar decisões excluindo estes valores.

### Desafios da Trilha
- `desafio-e1.md` — Pipeline de fraude + níveis de risco
- `desafio-e2.md` — Qualidade (score > 1.0 = HALT imediato, claim inexistente)
- `desafio-e3.md` — Terraform (módulo S3-Trigger + Security review)
- `desafio-e4.md` — CI/CD (drift detection)

---

## Cronograma de Sincronismo

| Semana | Sprint | Trabalho | Interação entre trilhas |
|---|---|---|---|
| 1-2 | Sprint 1 (parte 1) | Cada um cria S3 + Glue Job | Naming convention combinado (todos usam mesmo padrão) |
| 3-4 | Sprint 1 (parte 2) | Step Functions + Athena | Verificar que `PolicyNumber` é consistente entre trilhas |
| 5-6 | Sprint 2 (parte 1) | Regras de DQ específicas | Cada um define suas regras (domínios diferentes) |
| 7-8 | Sprint 2 (parte 2) | Quarentena + Alertas | Testar integração: claims + policies no Athena |
| 9-10 | Sprint 3 (parte 1) | Cada um cria seu módulo TF | Combinar naming, variáveis, outputs |
| 11-12 | Sprint 3 (parte 2) | Merge tudo no mesmo repo | **Conflitos de merge esperados** — resolver em equipe |
| 13-14 | Sprint 4 (parte 1) | Cada um implementa 1 peça da esteira | CI/CD unificada: plan, apply, OIDC, protection, drift |
| 15-16 | Sprint 4 (parte 2) | Demo integrada | Queries cross-domain + apresentação ao "board" |

---

## Regras de Convivência

1. **Naming convention** — Decidam no dia 1 e não mudem.
   - Sugestão: `{env}-insurancelake-{account}-{region}-{layer}`
2. **Branch strategy** — `feature/trilha-X-descricao` para cada um.
3. **PR reviews** — A revisa B, B revisa C, C revisa D, D revisa E, E revisa A.
4. **Conflitos** — Se dois engenheiros editam `main.tf` ao mesmo tempo: resolvam juntos. Sem rebase forçado.
5. **Documentação** — Cada um documenta seu módulo. README é responsabilidade de D.
6. **Demo** — Todos apresentam juntos na demo final. Cada um explica sua parte + a integração.

---

## Geração de Dados em Volume

Para testes de performance e cenários mais complexos:

```bash
# Massa padrão (1.000 apólices, ~5.000 registros total)
python scripts/generate-sample-data-v2.py

# Com dados sujos para Sprint 2
python scripts/generate-sample-data-v2.py --policies 5000 --dirty --dirty-rate 0.05

# Volume de produção
python scripts/generate-sample-data-v2.py --policies 100000 --years 5 --partitioned
```

O gerador mantém integridade referencial entre TODAS as tabelas. `PolicyNumber` sempre conecta tudo.

---

## O Desafio Final (Integração)

Após Sprint 2, o board quer uma demo com queries que cruzam todos os domínios. Ver `integracao/desafio-final.md` para detalhes.

Preview do que devem entregar:

```sql
-- "Qual o Loss Ratio REAL, excluindo fraudes de alto risco?"
-- "Inadimplentes fazem mais sinistros?"
-- "Qual canal comercial gera menos fraude?"
-- "Quais clientes são alto risco? (combina tudo)"
```

Se todas as 5 trilhas entregaram corretamente, essas queries funcionam. Se UMA falhou, a integração quebra.

**Isso é trabalho em equipe.**

---

## Comparativo: Individual vs Equipe

| Critério | Individual | Equipe (A-E) |
|---|---|---|
| **Duração total** | ~6-8 semanas (intensivo) | ~16 semanas (paralelo) |
| **Pipeline** | 1 monolito (tudo junto) | 5 pipelines independentes |
| **Terraform** | Você faz todos os módulos | Cada um faz 1 + lidera 1 compartilhado |
| **CI/CD** | Você faz a esteira inteira | Cada um implementa 1 peça |
| **Integração** | Já é integrado (você fez tudo) | Desafio extra: cruzar domínios |
| **Merge conflicts** | Zero | Esperados (parte do aprendizado) |
| **Responsabilidade** | Total | Compartilhada (mas sem entrega, time trava) |
| **Resultado** | Engenheiro generalista | Engenheiros especialistas que colaboram |

**Recomendação:** Se é a primeira vez e há equipe disponível, use as trilhas A-E. Se é revisão ou engenheiro solo, use a trilha individual.

---

*"Não me mostrem 5 pipelines separados. Me mostrem UM Data Lake que responde perguntas que nenhum sistema consegue responder sozinho." — Marcos Vilela, CTO*

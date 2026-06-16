# SeguraTudo Seguros S.A. — Perfil do Cliente

## Documento Interno — Não compartilhar com o cliente

---

## Visão Geral

| Campo | Informação |
|---|---|
| **Razão Social** | SeguraTudo Seguros S.A. |
| **CNPJ** | 12.345.678/0001-90 |
| **Fundação** | 1987 |
| **Sede** | Av. Paulista, 1842 — São Paulo, SP |
| **Funcionários** | ~1.200 (800 administrativos, 400 comerciais) |
| **Prêmios Emitidos (2023)** | R$ 2,3 bilhões |
| **Sinistralidade Geral (2023)** | 68% (meta: < 65%) |
| **Carteira Ativa** | 850 mil apólices |
| **Ramos de Atuação** | Auto (55%), Residencial (25%), Empresarial (20%) |
| **Regulador** | SUSEP (Superintendência de Seguros Privados) |

---

## História

A SeguraTudo foi fundada em 1987 como uma seguradora regional de São Paulo focada em seguro auto. Em 2015, iniciou um processo de expansão por aquisição:

- **2015** — Adquiriu a ResidencialSeg (carteira residencial no RJ e MG)
- **2018** — Adquiriu a EmpresaPlus (carteira empresarial em SP e RS)
- **2021** — Unificou as operações sob a marca SeguraTudo

Cada aquisição trouxe seus próprios sistemas de gestão. A integração tecnológica nunca foi completada. Hoje, operam com 3 sistemas core que não se comunicam nativamente.

---

## Stack Tecnológico Atual

### Sistemas Core

| Sistema | Função | Fornecedor | Dados |
|---|---|---|---|
| **Guidewire PolicyCenter** | Gestão de apólices | Guidewire | Apólices, prêmios, vigências, segurados |
| **Duck Creek Claims** | Gestão de sinistros | Duck Creek | Sinistros, valores, status, tipos |
| **SAP FI** | Financeiro/contábil | SAP | Faturamento, recebimentos, provisões |

### Infraestrutura

| Componente | Estado Atual |
|---|---|
| **Servidores** | On-premises (datacenter próprio em Barueri) |
| **Banco de dados** | Oracle 12c (Guidewire), SQL Server 2016 (Duck Creek), SAP HANA |
| **Integrações** | Arquivos CSV via FTP entre sistemas (schedule noturno) |
| **BI** | Cognos (poucos reports ativos), Excel (maioria dos relatórios) |
| **Data Warehouse** | Não existe formalmente. Existem "planilhões" compartilhados |

### Processo Atual de Geração de Relatórios

```
1. Analista abre ticket no ServiceNow pedindo extração
2. DBA executa query manual e gera CSV
3. CSV é enviado por email ou colocado em pasta compartilhada
4. Analista abre no Excel, faz VLOOKUP entre fontes
5. Gera tabela dinâmica e copia para PowerPoint
6. Apresenta para diretoria

Tempo médio: 5 a 15 dias úteis
Confiabilidade: baixa (erros frequentes, sem validação)
```

---

## Stakeholders Principais

### Marcos Vilela — CTO
- 52 anos, 8 anos na empresa
- Background: Infraestrutura e operações
- Dor principal: Time de dados é gargalo. 6 áreas pedem relatórios e só há 5 analistas.
- Posição: Favorável à cloud, mas cauteloso com custos. Quer ROI claro.
- Frase típica: *"Não quero mais um projeto que fica bonito no PowerPoint e nunca sai do piloto."*

### Patricia Moraes — CFO
- 47 anos, 3 anos na empresa (veio do mercado financeiro)
- Background: Finanças e gestão de risco
- Dor principal: Números inconsistentes entre relatórios. Tomou decisão errada com base em dados ruins.
- Posição: Quer dados confiáveis ontem. Não se importa com a tecnologia, quer resultado.
- Frase típica: *"Me diz que o número está certo. Não me explica como você calculou — me prova."*

### Ricardo Tanaka — Head de Dados
- 38 anos, 2 anos na empresa
- Background: BI e Analytics (ex-Accenture)
- Dor principal: Time pequeno, ferramentas desatualizadas, sem automação
- Posição: Aliado do projeto. Entende o problema e quer modernizar.
- Frase típica: *"Meu time gasta 80% do tempo extraindo e formatando dados, e 20% analisando. Preciso inverter isso."*

### Dra. Fernanda Lopes — Compliance Officer
- 44 anos, 5 anos na empresa
- Background: Direito e regulação de seguros
- Dor principal: Não tem rastreabilidade de quem acessou o quê. LGPD é risco real.
- Posição: Precisa de audit trail e controle de acesso. Não bloqueia o projeto, mas exige governança.
- Frase típica: *"Se o regulador perguntar como esse dado chegou nesse relatório, vocês conseguem mostrar o caminho?"*

---

## Dores Detalhadas

### Dor 1: Resposta Regulatória Lenta

**Contexto:** A SUSEP exige periodicamente informações consolidadas sobre sinistralidade, provisões técnicas e adequação de capital. A SeguraTudo tem prazo de 5 dias úteis para responder.

**Problema:** Os dados estão espalhados em 3 sistemas. A consolidação é manual (Excel + VLOOKUP). O último pedido da SUSEP levou 18 dias para ser respondido. A empresa recebeu notificação formal.

**Impacto:** Multa potencial de R$ 500 mil. Risco reputacional junto ao mercado. Possível intervenção regulatória se reincidente.

**Métrica-alvo:** Responder qualquer pergunta regulatória em < 1 hora (query + exportação).

---

### Dor 2: Qualidade de Dados Comprometida

**Contexto:** Os sistemas legados não têm validação consistente na entrada. Migração de dados das empresas adquiridas trouxe registros com formatos inconsistentes.

**Problemas conhecidos:**
- Datas em formatos diferentes (MM/DD/YYYY vs YYYY-MM-DD)
- Valores monetários como string com "R$" em alguns exports
- Sinistros referenciando apólices inexistentes (dados órfãos da migração)
- Registros de "TOTAL" misturados com dados transacionais
- CPFs sem máscara vs com máscara

**Impacto:** CFO tomou decisão de pricing baseada em Loss Ratio inflado (sinistros duplicados). Perda estimada de R$ 4,2 milhões em 6 meses.

**Métrica-alvo:** Zero registros inválidos chegando à camada analítica. 100% dos problemas detectados e quarentenados com alerta.

---

### Dor 3: Falta de Escalabilidade e Repetibilidade

**Contexto:** Todo novo relatório exige criar a infraestrutura do zero. Não há ambiente de homologação. Mudanças são feitas diretamente em produção.

**Problemas:**
- Criar um novo pipeline leva 2-3 semanas (provisionamento manual)
- Não há como replicar o ambiente para testes
- Mudanças em produção sem validação prévia
- Único ponto de falha: o analista que conhece o processo

**Impacto:** 6 áreas de negócio aguardando na fila de dados. Backlog de 4 meses. Time de dados visto como gargalo.

**Métrica-alvo:** Replicar ambiente completo em < 30 minutos. Toda mudança validada em staging antes de ir para produção.

---

### Dor 4: Ausência de Governança e Rastreabilidade

**Contexto:** Auditoria interna identificou 12 inconsistências em relatórios entregues à diretoria sem conseguir rastrear a origem dos erros.

**Problemas:**
- Sem registro de transformações aplicadas
- Sem controle de versão em queries e scripts
- Sem audit trail de acesso a dados sensíveis
- Dados pessoais (CPF, nome) acessíveis sem restrição

**Impacto:** Risco LGPD: multa de até 2% do faturamento (R$ 46 milhões). Perda de confiança da diretoria nos dados.

**Métrica-alvo:** 100% das transformações rastreáveis. Dados sensíveis tokenizados. Audit log de toda operação.

---

## Requisitos Regulatórios

### SUSEP (Superintendência de Seguros Privados)
- Relatórios periódicos de sinistralidade por ramo
- Demonstração de adequação de provisões técnicas
- Prazo de resposta: 5 dias úteis para pedidos ad-hoc
- Multa por descumprimento: até R$ 500 mil por ocorrência

### LGPD (Lei Geral de Proteção de Dados)
- Dados pessoais de segurados devem ser protegidos
- Consentimento documentado para uso de dados
- Direito ao esquecimento (exclusão de dados pessoais)
- Encarregado de dados (DPO) designado
- Registro de operações de tratamento obrigatório

---

## Estado Atual vs. Estado Desejado

| Dimensão | Hoje | Objetivo do Projeto |
|---|---|---|
| **Tempo de resposta** | 5-15 dias úteis | < 1 hora |
| **Qualidade dos dados** | Desconhecida (sem validação) | Medida e monitorada (SLA > 99%) |
| **Provisionamento** | Manual (2-3 semanas) | Automatizado (< 30 min) |
| **Ambientes** | Apenas produção | Dev + Staging + Produção |
| **Deploy** | Manual, sem revisão | CI/CD com aprovação |
| **Rastreabilidade** | Inexistente | Audit trail completo |
| **Custo de dados** | Desconhecido | Monitorado e otimizado |
| **Dependência de pessoas** | Alta (bus factor = 1) | Baixa (documentado, automatizado) |

---

## Premissas do Projeto

1. A consultoria tem acesso a uma conta AWS sandbox para desenvolvimento
2. Os dados de sample representam a estrutura real (simplificada)
3. O projeto entrega a arquitetura funcional — a migração completa de dados fica em fase posterior
4. Terraform é o padrão de IaC do projeto (não negociável)
5. GitHub é o repositório de código (cliente já possui licença Enterprise)
6. O time de dados da SeguraTudo será treinado para operar a solução após entrega

---

## Glossário de Negócio Relevante

| Termo | Definição |
|---|---|
| **Prêmio Emitido** | Valor cobrado do segurado pela apólice |
| **Prêmio Ganho** | Parte do prêmio proporcional ao período já decorrido |
| **Sinistro** | Evento coberto pela apólice que gera pagamento |
| **Loss Ratio (Sinistralidade)** | Sinistros Pagos ÷ Prêmio Ganho × 100 |
| **Ramo (Line of Business)** | Categoria do seguro: Auto, Residencial, Empresarial |
| **Provisão Técnica** | Reserva financeira para sinistros futuros |
| **SUSEP** | Regulador do mercado de seguros brasileiro |
| **LGPD** | Lei Geral de Proteção de Dados (Lei 13.709/2018) |
| **Quarentena** | Segregação de dados que falharam validação para análise posterior |

---

*Este documento é parte do kit de onboarding do projeto. Leia-o integralmente antes de começar qualquer desenvolvimento.*

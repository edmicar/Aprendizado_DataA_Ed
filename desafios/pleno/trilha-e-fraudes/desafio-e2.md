# Trilha E — Fraudes | Desafio E2: Qualidade de Dados de Fraud Assessments

### Sprint 2 | Maturidade: Console + Scripts | Engenheiro: E

---

## Contexto

A Dra. Fernanda (Compliance) encontrou inconsistências nos dados de fraude: assessments apontando para claims que não existem, scores fora do range (> 1.0), e avaliações duplicadas que fazem parecer que um claim foi investigado mais vezes do que realmente foi.

Além disso, ela exige que este domínio tenha regras MAIS RIGOROSAS de qualidade, porque decisões de investigação (que custam dinheiro e afetam reputação) dependem destes dados.

---

## Dados Sujos para Teste

Adicione ao `fraud-data.csv`:

```csv
FRD-BAD-001,CLM-999,POL-2024-001,2024-04-01,0.65,high_value_claim,Under Investigation,ASR-01,Claim inexistente
FRD-BAD-002,CLM-001,POL-2024-001,2024-03-25,1.50,none,Cleared,ASR-01,Score impossível
FRD-BAD-003,CLM-001,POL-2024-001,0000-00-00,0.45,none,Unknown_Status,ASR-99,Status inválido
FRD-BAD-004,CLM-002,POL-2024-001,2024-06-18,-0.30,none,Cleared,ASR-01,Score negativo
FRD-001,CLM-001,POL-2024-001,2024-03-25,0.15,none,Cleared,ASR-01,Duplicata
```

| Registro | Problema |
|---|---|
| FRD-BAD-001 | `claim_id` (CLM-999) não existe nos dados de claims |
| FRD-BAD-002 | `fraud_score` = 1.50 (range válido é 0.0 a 1.0) |
| FRD-BAD-003 | Data inválida + status desconhecido + assessor inexistente |
| FRD-BAD-004 | Score negativo (impossível) |
| FRD-001 duplicado | Assessment duplicado para o mesmo claim |

---

## Regras de Qualidade para Fraud (mais rigorosas)

| # | Regra | Ação | Justificativa |
|---|---|---|---|
| E-R1 | `assessment_date` formato válido | Quarantine | Obrigatório para audit trail |
| E-R2 | `fraud_score` ∈ [0.0, 1.0] | Halt | Score fora de range = bug no modelo, para tudo |
| E-R3 | `claim_id` não vazio | Halt | Assessment sem claim é inútil |
| E-R4 | `investigation_status` ∈ [Cleared, Under Investigation, Pending Review, Confirmed Fraud] | Quarantine | Status desconhecido |
| E-R5 | `assessment_id` é único | Quarantine (manter mais recente) | Duplicatas confundem status |
| E-R6 | `claim_id` existe na tabela de claims | Warn | Pode ser timing (claim ainda não processado) |
| E-R7 | `fraud_indicators` formato válido (separado por `;` ou "none") | Warn | Formato inesperado |

**Nota:** Regras E-R2 e E-R3 são HALT (não quarantine). A Dra. Fernanda exige: "Se o modelo de fraude está gerando scores impossíveis, o pipeline DEVE parar e alguém deve investigar o modelo."

---

## Sub-desafios

### E2.1 — Implementar regras no Glue Job
- Atenção: HALT para score fora de range (diferente das outras trilhas)
- Regra cross-reference: validar se `claim_id` existe (precisa ler tabela de claims)

### E2.2 — Quarentena com metadados
- Incluir campos extras: `_assessor_code` do registro que falhou (para rastrear quem avaliou)

### E2.3 — Alertas SNS para Fraud (alta prioridade)
- Subject: `[CRITICAL - FRAUD] Pipeline parado` (quando halt)
- Fernanda exige: alert deve chegar em < 5 minutos
- SNS com subscription para email E SMS

### E2.4 — Tabela de quarentena: `fraud_quarantine`
- Acesso restrito: apenas Compliance e Data Engineering podem consultar

### E2.5 — Evidência: Score distribution antes vs depois
- Mostrar que scores impossíveis (> 1.0) são bloqueados
- Mostrar que investigações baseadas em dados limpos são confiáveis

---

## Critérios de Aceite

- [ ] Score > 1.0 causa HALT no pipeline (não processa NADA)
- [ ] Score negativo causa HALT
- [ ] Assessment sem claim_id causa HALT
- [ ] Claim inexistente gera WARN (mas não bloqueia)
- [ ] Duplicatas tratadas (mantém mais recente por assessment_date)
- [ ] Alerta CRITICAL enviado quando HALT ocorre
- [ ] Tabela de quarentena documenta cada falha

---

## Consideração de Segurança

A Dra. Fernanda pediu:
> "Os dados de fraude são sensíveis. Se vazar que estamos investigando um segurado, ele pode destruir evidências. Quero controle de acesso."

Para Sprint 3 (Terraform): configurar IAM policies que restrinjam acesso à tabela `frauddata` apenas para roles autorizadas.

---

*"Se o modelo de fraude está gerando lixo, eu quero saber IMEDIATAMENTE. Não amanhã." — Dra. Fernanda Lopes*

# Trilha D — Propostas | Desafio D3: Módulo Terraform para Proposals

### Sprint 3 | Maturidade: Terraform | Engenheiro: D

---

## Seu Módulo: `modules/glue-etl-proposals/`

### Recursos:
- Glue Job: `proposals_collect_to_cleanse`
- Glue Crawler: `proposals_cleanse`
- Glue Crawler: `proposals_quarantine`
- Step Function: `proposals_pipeline`
- CloudWatch Log Group

### Variáveis e Outputs: Mesmo padrão das outras trilhas.

---

## Responsabilidade Extra (Engenheiro D)

Você lidera:
- **`modules/athena/`** — Workgroup + Named Queries (incluindo as queries integradas)
- **Documentação do README** — Como usar o projeto Terraform para novos membros

Razão: Propostas são o domínio mais orientado a "queries de negócio", então você entende bem o que o Athena precisa oferecer.

---

## Critérios de Aceite

- [ ] Módulo `glue-etl-proposals` funcional
- [ ] Módulo Athena com workgroup + named queries
- [ ] README.md do diretório terraform/ completo
- [ ] Branch: `feature/trilha-d-proposals-terraform`
- [ ] PR review: Engenheiro E revisa

---

*Você lidera Athena e Documentação. O board vai usar Athena para consultar — faça funcionar bem.*

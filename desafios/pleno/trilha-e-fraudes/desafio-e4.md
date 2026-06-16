# Trilha E — Fraudes | Desafio E4: CI/CD (Contribuição para Esteira Compartilhada)

### Sprint 4 | Maturidade: GitHub Actions | Engenheiro: E

---

## Sua Contribuição para a Esteira

### Responsabilidade do Engenheiro E:
- **Workflow `terraform-drift.yml`** — Detecção agendada de drift
- **Abertura automática de issue** quando drift é detectado
- **Notificação** para o time quando alguém mexe no Console

### Teste prático:
1. Criar workflow com schedule (cron) + workflow_dispatch
2. Fazer uma mudança manual no Console (ex: adicionar tag a um bucket)
3. Executar drift detection manualmente
4. Verificar que issue é aberta com detalhes

---

## Critérios de Aceite

- [ ] Workflow `terraform-drift.yml` funcional
- [ ] Detecta mudanças feitas fora do Terraform
- [ ] Abre issue automaticamente com detalhes do drift
- [ ] Labels `drift` e `infrastructure` na issue
- [ ] Demonstração: mudança manual → drift detectado → issue aberta

---

*Se alguém mexer na infra por fora, você detecta. É o guardião da consistência.*

# Trilha D — Propostas | Desafio D4: CI/CD (Contribuição para Esteira Compartilhada)

### Sprint 4 | Maturidade: GitHub Actions | Engenheiro: D

---

## Sua Contribuição para a Esteira

### Responsabilidade do Engenheiro D:
- **Branch Protection** — Configurar proteções na branch main
- **Proteção contra destroy** — Detectar destroys no plan e bloquear apply
- **Labels automáticos** — Adicionar ⚠️ has-destroy quando plan tem deleções

### Teste prático:
1. Configurar branch protection (require PR, require status check, require approval)
2. Criar PR que REMOVE um recurso Terraform
3. Verificar que label é adicionado e apply é bloqueado
4. Aprovar manualmente e verificar que funciona

---

## Critérios de Aceite

- [ ] Branch main protegida (no push direto)
- [ ] PR requer aprovação + status check
- [ ] Destroy detection funcional
- [ ] Label ⚠️ has-destroy adicionado automaticamente
- [ ] Apply bloqueado quando tem destroy (requer approval extra)

---

*Governança é sua responsabilidade. Nada vai para produção sem controle.*

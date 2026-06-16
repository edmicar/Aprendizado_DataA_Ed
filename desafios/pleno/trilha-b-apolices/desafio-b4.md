# Trilha B — Apólices | Desafio B4: CI/CD (Contribuição para Esteira Compartilhada)

### Sprint 4 | Maturidade: GitHub Actions | Engenheiro: B

---

## Sua Contribuição para a Esteira

### Responsabilidade do Engenheiro B:
- **Workflow `terraform-apply.yml`** — Criar o workflow que aplica no merge
- **Configurar GitHub Environments** — dev (auto), staging (approval)

### Teste prático:
1. Mergear o PR do Engenheiro A (que já tem o plan)
2. Verificar que apply executa automaticamente
3. Conferir no Console AWS que recurso foi criado/alterado
4. Configurar environment `staging` com required reviewer

---

## Critérios de Aceite

- [ ] Workflow `terraform-apply.yml` funcional
- [ ] Apply executa no merge para dev
- [ ] Environment staging configurado com gate
- [ ] Testado com merge real

---

*Sua parte é o deploy automático. Se der errado no merge, é aqui que pegamos.*

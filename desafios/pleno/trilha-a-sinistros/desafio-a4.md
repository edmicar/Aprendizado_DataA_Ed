# Trilha A — Sinistros | Desafio A4: CI/CD (Contribuição para Esteira Compartilhada)

### Sprint 4 | Maturidade: GitHub Actions | Engenheiro: A

---

## Sua Contribuição para a Esteira

O Sprint 4 é **colaborativo** — todos contribuem para a MESMA esteira CI/CD. Sua responsabilidade:

### Responsabilidade do Engenheiro A:
- **Workflow `terraform-plan.yml`** — Criar o workflow que roda plan no PR
- **Postar plan como comentário** — Implementar o step que comenta no PR

### Como colaborar:
1. Criar o workflow base
2. Abrir PR para a equipe revisar
3. Ajustar baseado no feedback
4. Testar com seu módulo (claims) como cobaia

### Teste prático:
1. Modificar `modules/glue-etl-claims/` (adicionar uma tag)
2. Abrir PR
3. Verificar que workflow executa e plan aparece como comentário
4. Pedir review do Engenheiro B

---

## Critérios de Aceite

- [ ] Workflow `terraform-plan.yml` funcional
- [ ] Plan aparece como comentário no PR
- [ ] fmt-check e validate incluídos
- [ ] Testado com mudança no módulo de claims

---

*Cada um constrói uma parte. Juntos, temos a esteira completa.*

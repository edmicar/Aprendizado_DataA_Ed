# Trilha C — Faturamento | Desafio C4: CI/CD (Contribuição para Esteira Compartilhada)

### Sprint 4 | Maturidade: GitHub Actions | Engenheiro: C

---

## Sua Contribuição para a Esteira

### Responsabilidade do Engenheiro C:
- **Configurar OIDC** — Criar Identity Provider + IAM Role para GitHub Actions
- **Migrar workflows** de access keys para OIDC
- **Documentar** o processo de setup para novos repositórios

Use `scripts/setup-github-oidc-role.sh` como referência.

### Teste prático:
1. Configurar OIDC na conta AWS
2. Atualizar workflows para usar role-to-assume
3. Remover access keys dos GitHub Secrets
4. Verificar que plan e apply funcionam sem credentials estáticas

---

## Critérios de Aceite

- [ ] OIDC Provider criado na AWS
- [ ] IAM Role com trust policy para o repositório
- [ ] Workflows migrados para OIDC
- [ ] Access keys removidas
- [ ] Zero credenciais nos logs

---

*Segurança é sua responsabilidade. Sem chaves estáticas.*

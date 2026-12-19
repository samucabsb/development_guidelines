# Checklist de Release (Go / No-Go)

- **Versão / Tag:** `vX.Y.Z` (`sha-<commit>`)
- **Ambiente destino:** `staging` → `produção`
- **Responsável pelo deploy:** `<nome>`

## Pré-Deploy
- [ ] CI completo verde (lint, tipos, testes, segurança, build, contratos).
- [ ] Evals de IA aprovados no Golden Set (se houve mudança de prompt/modelo/RAG).
- [ ] Teste de performance/carga dentro do SLO no Tier atual.
- [ ] Migration de banco é retrocompatível (*expand-and-contract*) e backup foi confirmado.
- [ ] `staging` validado com a **mesma imagem** que irá para `produção`.
- [ ] `README.md`, `CHANGELOG.md` e runbooks atualizados.

## Pós-Deploy (Smoke Test)
- [ ] `/health/ready` retorna `200 OK`.
- [ ] `/status` confirma o `commit_sha` esperado.
- [ ] Fluxo crítico executado com sucesso e sem pico de erro (`5xx` / latência P95) nos primeiros 10 min.

## Plano de Rollback (< 5 min)
- Comando / ação exata para voltar à tag anterior: `<ex.: reverter deploy para vX.Y.(Z-1)>`.
- Feature flag para desligar nova funcionalidade sem redeploy (se aplicável): `<nome_da_flag>`.

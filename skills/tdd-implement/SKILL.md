---
name: tdd-implement
description: Implementa uma tarefa ou spec aprovada seguindo estritamente o ciclo TDD (RED -> GREEN -> REFACTOR) com proteção de arquitetura, higiene de exceções, otimização de custo/latência e zero código morto.
---

# TDD Implement (RED → GREEN → REFACTOR)

Use **somente após** a spec e os critérios de aceite terem sido aprovados pelo humano (ver `sdd-propose`).

## Regras Inegociáveis
- **Uma tarefa atômica por vez** (a partir de `tasks.md`).
- **Sessões paralelas:** use `git worktree` isolado por tarefa.
- **Anti-alucinação de APIs:** para bibliotecas recentes, confira a doc local instalada ou oficial antes de escrever código.
- **Nunca** altere o teste para "fazer passar" um bug; ajuste o código.

## Loop por Critério de Aceite

1. **`RED` (Teste falha primeiro):**
   - Escreva testes unitários/de integração cobrindo o caminho feliz **e** edge cases (entrada vazia, valor limite, erro/timeout externo, permissão negada, tentativa de injeção quando aplicável).
   - **Não** mocke a própria regra de negócio testada; use stubs apenas para I/O externo (e APIs pagas de LLM).
   - Rode o teste e confirme que **falha pelo motivo esperado**.

2. **`GREEN` (Mínimo código para passar):**
   - Escreva **apenas** o código necessário para o teste passar. Zero código especulativo, zero abstração prematura, zero feature extra.
   - Respeite limites de arquitetura (zero import de `infrastructure` dentro de `domain`/`application`, zero `TestClient`/demo em código de produção).
   - Rode o teste e confirme verde.

3. **`REFACTOR` (Limpeza sem mudar comportamento):**
   - Remova duplicações, código morto e variáveis/imports não usados.
   - Quebre funções/arquivos que passaram do limite saudável de LOC (UI >250, CSS >400, rota >400, serviço >500).
   - Cheque custo/latência e runtime: zero `except Exception: pass`, zero `urllib` síncrono sem pool em hot-path, zero leitura de arquivo do disco por request, zero CPU-bound (`Argon2id`/`pypdf`) travando `async def`, `max_tokens` e timeouts alinhados (cliente ↔ servidor), cache/rate-limit com teto/TTL e zero artefato "de enfeite" (prompt/manifesto/SDK sem consumidor real).
   - Rode **toda** a verificação do projeto (ex.: `ruff`, `mypy --strict`, `import-linter`, testes, `tsc`/build).

4. **Fechamento (Verification Gate obrigatório):**
   - **Nunca** diga *"tudo pronto / testes passando"* sem **executar de fato** os comandos de validação após a **última edição** e mostrar a saída real (ex.: `make check`, `ruff`, `mypy`/`tsc`, `pytest`/`vitest`, `build`). Se algum comando não puder rodar, informe claramente o motivo.
   - Atualize `README.md`, `AGENTS.md`, ADRs e tipos gerados (`openapi.d.ts`) se o comportamento mudou (*anti-doc-drift*).
   - Abra **branch + PR** (zero push direto na `main` após o commit inicial) com resumo conciso do diff (≤ 400 linhas úteis quando possível) para **Revisão Humana (HITL)**.

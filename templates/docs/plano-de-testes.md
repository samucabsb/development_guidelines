# Plano & Estratégia de Testes

- **Projeto:** `<NOME>` | **Tier:** `T<2-5>`
- **Comando único de validação:** `<ex.: uv run ruff check . && uv run mypy . && uv run pytest>`

## 1. Escopo
- **Testado:** `<fluxos críticos, regras de domínio, contratos, segurança, acessibilidade, carga>`
- **Fora do escopo (risco residual assumido):** `<ex.: navegador Safari legado, teste multi-região>`

## 2. Matriz de Rastreabilidade
| Requisito / Jornada | Tipo de Teste | Arquivo / Suite | Ambiente |
|---|---|---|---|
| RF-01 `<descrição>` | Unidade / Integração | `tests/test_rf01.py` | CI (sem rede externa) |
| Jornada principal UI | E2E + `axe-core` | `tests/e2e/fluxo.spec.ts` | CI / Staging |
| Prompt Injection / PII | Segurança | `tests/security/test_injecao.py` | CI |
| Qualidade RAG / LLM | Eval (Golden Set) | `evals/` (`eval.yml`) | Sob demanda / noturno |
| Carga / Estresse | `k6` (`smoke`/`load`/`spike`) | `tests/perf/k6-load-test.js` | Local / Staging (c/ stub LLM) |

## 3. Critérios Objetivos de Aprovação
- [ ] 100% dos testes determinísticos verdes (sem *flaky* ignorado).
- [ ] 0 vulnerabilidades `HIGH`/`CRITICAL` sem exceção documentada.
- [ ] 0 violações críticas de acessibilidade (`WCAG 2.2 AA`).
- [ ] Performance dentro do SLO (`P95 < <X>ms`, taxa de erro `< 1%`).
- [ ] Apenas **dados sintéticos** usados em testes e capturas.

## 4. Validação com Usuários (quando aplicável)
- **Cenário / Tarefa observada:** ...
- **Resultado real (inclua falhas!):** ...

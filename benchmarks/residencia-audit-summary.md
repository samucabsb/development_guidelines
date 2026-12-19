# Síntese de Benchmark — Aprendizados dos 8 Repositórios Auditados

> Resumo técnico anônimo/objetivo consolidando os **padrões-ouro reais** e os **anti-padrões recorrentes** observados em auditoria estática de 8 projetos reais de IA/Engenharia de Software (dezembro/2026).

---

## O Que Realmente Separou os Projetos de Nota 8,5+ dos Demais

| Dimensão | Melhor Prática Observada (8,1–8,9) | Falha Recorrente Observada (6,2–7,8) | Regra Adotada Neste Guia |
|---|---|---|---|
| **Arquitetura** | Monorepo `uv` workspace **estritamente acíclico** (`contratos` → domínio → `api`) | Leaks de import em Clean Arch, God Files (1.800–9.800 LOC), legado vivo (*split-brain*) | `core/03` — Fitness functions (`import-linter`, `ESLint`, LOC caps) |
| **Workflow com IA** | OpenSpec com *planning boundary* + `AGENTS.md` + `CLAUDE.md` c/ `git worktree` + regras por subpasta | Mega-prompts manuais repetidos por sessão; ausência de fluxo SDD → TDD formal | `core/02` + `skills/sdd-propose` + `skills/tdd-implement` |
| **AppSec & Supply Chain** | **39/39 Actions SHA-pinned**, 11 tools de CI (`gitleaks`, `bandit`, `semgrep`, `trivy`, `pip-audit`, `schemathesis`), modelos HF pinados por revision SHA, fail-closed LLM | 0% Actions SHA-pinned, sem scan de segurança, Docker rodando como `root`, `/docs` + CORS `*` em prod, credenciais padrão no Compose | `core/06` + `templates/github-workflows/` |
| **Tipagem & Testes** | `mypy --strict` no repo inteiro, `ruff` estrito, E2E Playwright Chromium/WebKit + `axe-core`, revisão dupla no `HEAD` em contratos congelados | `mypy` em só 3 arquivos, `ruff` só com erros fatais, 0 testes de frontend, `except Exception: pass` (até 9 no mesmo repo!) | `core/03` + `templates/pyproject-python-strict.toml` |
| **MLOps & Observabilidade** | Airflow 3 orientado a Assets, MLflow, `evals/` isolado com lockfile próprio, **`promtool test rules`**, Loki/Alloy/Grafana/Jaeger | `pgvector` no schema mas JSON em memória no runtime; Jaeger no Compose sem `opentelemetry-exporter-otlp` no runtime; `requirements-*.txt` fragmentado | `core/04` + `core/07` |
| **Higiene de Git & Docs** | Fragmentos de status por PR, `git diff --exit-code` para artefatos derivados, pre-commit bloqueando binários sensíveis | Bloat de 34 MB a **120+ MB** no Git (`.webm` 46 MB, `.csv.gz` 74 MB, mascotes 17 MB, JSON vetorial 18 MB); `README` desatualizado e marca mista | `core/07` + `templates/pre-commit-config.yaml` |
| **FinOps & Performance** | Cache em `lifespan`, PyTorch CPU-only, cotas diárias de IA, `evals` separado do runtime | `urllib` síncrono sem pool, leitura de CSV do disco por GET, bibliotecas JS duplicadas (Leaflet + MapLibre sem SRI), imagens > 1,5 MB cada | `core/05` + `templates/k6-load-test.js` |

## Lição Principal
**Nenhum projeto tirou nota alta por ter mais ferramentas.** Os melhores foram os que escolheram o **menor conjunto certo** e colocaram **guardrails determinísticos automáticos** em volta de código, dados, contratos, custos, segurança e agentes de IA.

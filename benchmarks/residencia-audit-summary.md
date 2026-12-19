# Síntese de Benchmark — Aprendizados dos 13 Repositórios Auditados

> Resumo técnico consolidando os **padrões-ouro reais** e os **anti-padrões recorrentes** observados em auditoria estática de **13 projetos reais** de IA/Engenharia de Software (dezembro/2026).

---

## O Que Separou os Projetos de Nota 8,5+ (Top 6) dos Demais

| Dimensão | Melhor Prática Observada (8,6–9,1) | Falha Recorrente Observada (6,2–8,2) | Regra Adotada Neste Guia |
|---|---|---|---|
| **Arquitetura** | **9 contratos `import-linter`** (DDD), monorepo `uv` acíclico, hexagonal por AST, zero god-modules (maior arq. 452 LOC) | Leaks de import, God Files (1.800–9.800 LOC), legado vivo (*split-brain*), 25 `sys.path.insert` | `core/03` — Fitness functions + LOC caps + zero código morto |
| **Workflow com IA & SDD** | Gate CI exigindo `specs/` em PR `feat/*`, BDD (`25 .feature`), OpenSpec, `AGENTS.md`/`CLAUDE.md` c/ `git worktree` + anti-leakage (`GEMINI.md`) | Mega-prompts manuais repetidos; ausência de fluxo SDD → TDD formal; testes que espelham bug | `core/02` + `core/09` + `core/10` + `skills/` |
| **AppSec & Supply Chain** | **39/39 Actions SHA-pinned**, 11 tools de CI, **trava externa de runner self-hosted**, digest do Trivy pós-incidente, container OCR *air-gapped* (`--network none`), EXIF stripper em bytes, *stealth naming* | 0% Actions SHA-pinned, `@main` flutuante, baixar modelo `.joblib` sem conferir `.sha256`, Docker `root`, `/docs` + CORS `*` em prod, 14 `except: pass` | `core/06` + `templates/github-workflows/` |
| **Tipagem, Contratos & Testes** | `mypy --strict` repo todo, `fail_under=89%`, **Python → OpenAPI → TS travado no CI**, **CI 100% offline (`HF_HUB_OFFLINE=1`)**, smoke sem dev-deps, teste pré-fix (`a41b4db^`), **Lighthouse autenticado ≥ 98** | `mypy` em 3 arquivos, `ruff` só fatais, 0 testes de frontend, `except Exception: pass` | `core/03` + `core/09` + `templates/pyproject-python-strict.toml` |
| **MLOps, Evals & Justiça** | Lock **SHA-256 de holdouts**, catraca `falha_conhecida`/`piso_conhecido`, contexto oráculo + piso de ruído, **drift PSI c/ `amostra_minima`**, **CQR por subgrupo + Oaxaca-Blinder**, **CI anti-data-drift (`dvc pull`)**, Airflow 3 Assets + MLflow | `pgvector` no schema mas JSON 18 MB em runtime; `requirements-*.txt` fragmentado; golden set raso | `core/04` |
| **FinOps & Latência** | **Cache semântico c/ pares opostos (0 FP)**, backpressure `BoundedSemaphore` pré-body, sidecar `vigia` financeiro (saldo API), ADR de breakeven GPU, PyTorch CPU-only | `urllib` síncrono sem pool, leitura de CSV por GET, bibliotecas de mapas duplicadas sem SRI, imagens > 1,5 MB | `core/05` + `templates/k6-load-test.js` |
| **Prod, Docs & Anti-Bloat** | **Drill real de Backup & Restore no CI**, rollback com últimas 10 tags, closed-loop Langfuse, gate de segurança no site de docs, `promtool test rules`, repo **3,8–13,5 MB** com DVC | **242 MB** (PDFs 43 MB), **120+ MB** (`.csv.gz` 74 MB), **103 MB** (`data/`+`reports/`), `.webm` 46 MB, `.dockerignore` vazando `eval/`/`originais/`, doc-drift no `README`/`RIPD` | `core/07` + `core/08` + `templates/pre-commit-config.yaml` |

## Lição Principal
**Nenhum projeto tirou nota alta por ter mais ferramentas.** Os melhores escolheram o **menor conjunto certo** e cercaram código, dados, contratos, custos, segurança, docs e agentes de IA com **guardrails determinísticos automáticos** — mantendo o repositório leve, honesto e sem código morto.

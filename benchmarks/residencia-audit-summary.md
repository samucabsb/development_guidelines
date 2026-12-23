# Síntese de Benchmark — Aprendizados de 36 Projetos Reais (Challenge 1 + Challenge 2)

> Resumo técnico consolidando os **padrões-ouro reais** e os **anti-padrões recorrentes** observados em auditoria de **36 projetos reais** (`30` do lote inicial: `13` C1 + `17` C2, + `6` novos projetos auditados em dez/2026, além do benchmark pós-guidelines `inquilino-certo` `v1.1.0 → v1.2.1`).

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

---

## Evolução Challenge 1 vs. Challenge 2 (30 Projetos Analisados)

| Indicador | Challenge 1 *(10 repos públicos)* | Challenge 2 *(15 repos públicos)* | Variação |
|---|---:|---:|---|
| **Média (0–10)** | **6,9** *(faixa 4,8–7,9)* | **7,9** *(faixa 5,8–9,1)* | **+1,0 pt** |
| **Actions SHA-pinned** | 0/10 | 2/15 (`DESAFIO-2` 39/39) | Ainda raro |
| **AppSec completo** | 0/10 | 1/15 (`DESAFIO-2`) | Diferencial forte |
| **Maior bloat no Git** | **948,9 MB** (`SUSANNA`) / **21.686 arqs** (`C1 G7`) | **425,6 MB** (`Grupo-Up`) / **242,6 MB** (`Cultiva`) | Bloat segue erro nº 1 |

- **Novos padrões-ouro extraídos do C1 + novos C2:**
  - *ConfereAI (C1 G12):* teste anti-atalho de forma (*shortcut learning* — frase vs. manchete) e preferir modelo clássico calibrado (< 1 ms) quando o Transformer erra com alta confiança.
  - *Checa-AI (C1 G9):* CI desacoplando `prompts-staging` → `release` com aprovação manual → `production` e reindexação vetorial só quando o ponteiro DVC muda.
  - *Sophia (C1 G11):* **Tailscale efêmero (`tag:ci`) + SSH *forced command*** (`implantar|reverter|listar`), auto-rollback *champion/challenger* e runner fixo (`ubuntu-24.04`).
  - *FOMO/VeritAI (C1 G5):* Dockerfiles multi-arch `non_root` + `HEALTHCHECK` sem assar modelos na imagem (0,62 MB no Git).
- **Novos anti-padrões banidos:** commitar `.dvc/cache/` e `mlruns/` (*C1 G7*: 21.686 arqs), `main` vazia com 18 branches desconectadas (*FluIA*), 948,9 MB com `.agents/skills/` no repo (*SUSANNA* C1) e 690 testes sem CI (*Dona Checa* C1).

---

## Lições Diretas: `DESAFIO-2/development` (8,6) vs. Top 5 (8,7–9,1)

- **Onde `DESAFIO-2/development` já lidera todos os 36 projetos:** AppSec & Supply Chain (**39/39 Actions SHA-pinned**, 11 ferramentas de segurança/QA no CI), política *fail-closed* de LLM, `evals/` isolado com lockfile próprio e **zero** `except Exception: pass` em 24k LOC.
- **Evolução validada pós-guidelines (`inquilino-certo`):** `6,5` (C1 `SUSANNA`) → `8,6` (C2 `DESAFIO-2`) → **`9,1`** (`v1.1.0`, 0,76 MB, auditoria estática) → **`~9,6` em Engenharia de Repo/CI** (`v1.2.1`, `111 passed / 94,55%`, `1,8 MB`, auditoria dinâmica; Day 2 ainda fora de prod).
- **Os 6 pontos onde o Top 5 (`8,7–9,1`) pontuou mais alto — e que valem atenção constante nos próximos projetos:**
  1. **Doc-drift & marca:** manter `README.md`, ADRs e nome do produto 100% sincronizados no mesmo PR da mudança.
  2. **Arquitetura enforçada por código:** usar `import-linter` / teste AST para impedir vazamentos (`domain`/`application` → `infrastructure`) e manter scripts `demo*.py`/`TestClient` fora de `app/`.
  3. **Tamanho saudável de módulo:** evitar *god-modules* de 1.000–1.800 LOC (referência *Artemis*: maior arquivo de produção com 452 LOC).
  4. **Higiene de Git & Docker:** manter repositório leve com DVC/Releases (referência *Artemis* 3,8 MB / *EconoMIA* 13,5 MB, contra ~34 MB de snapshots/ZIPs) e `.dockerignore` limpo.
  5. **Observabilidade fechada no runtime:** nunca subir Jaeger/Prometheus no Compose sem `opentelemetry-exporter-otlp` nas dependências de runtime + endpoint `/metrics` real.
  6. **Confiança extra no CI:** testes 100% offline (`HF_HUB_OFFLINE=1`), *smoke check* sem dev-deps, drill de backup/restore com SHA-256 e `OpenAPI → TS` travado no CI.

---

## Lote Adicional — 6 Novos Projetos Auditados (dezembro/2026)

*Média do lote: **`6,9`** (faixa `5,3–7,9`), **`0/6`** com Actions SHA-pinned, **`0/6`** com AppSec completo. (`DUAT` não especifica C1/C2 no README.)*

| Projeto / Repositório | Nota | Worktree / >1 MB | Testes | CI / SHA-pin | `except:pass` / `sys.path` | Maior arq. (LOC) | Destaque Positivo / Principal Dívida |
|---|---:|---:|---:|---:|---:|---|---|
| [Íris — grupo-3/Iris](https://github.com/challenge-2-residencia-ia-grupo-3/Iris) | **7,9** | 32,75 MB / 4 | ~1.703 (131) | 5 wf / 0/16 | 38 / 81 | 1.906 | Fitness AST `audit_zero_database.py` (Zero-Student-DB), Postgres 16/`pgvector` no CI, `uv.lock`, `nightly-quality.yml`, `privacy_gate` *fail-closed* / sem AppSec, `62` `dangerHTML`, `.mp4` 4,82 MB + `.agents/` commitado |
| [RUmo — grupo-4](https://github.com/maykonjuso/residencia-grupo-4) | **7,6** | 17,45 MB / 3 | ~414 (32) | 4 wf / 0/20 | 26 / 34 | 2.593 | Portão determinístico BM25 sem GPU (`limiares_ci.json`), API leve sem `torch`/Chroma, fallback extrativo, `node --test`, `--no-access-log` / 6 `requirements*.txt`, sem lint/tipos/AppSec, `.mp4` 5,14 MB |
| [Ambiance (Trase RAG)](https://github.com/arthur-suares/Ambiance) | **7,5** | 135,17 MB / 16 | ~593 (63) | 1 wf / 0/6 | 16 / 8 | 4.391 | Text-to-SQL p/ números + `pgvector`/RRF p/ 29 leis, `seguranca.yml` (`bandit -lll` + `safety` c/ **`torch` CPU-only** + `eslint-plugin-security`), Alembic / `raw.zip` 56,6 MB, god-files 4,4k LOC, sem CI de testes, `pgadmin` senha default |
| [Destrava](https://github.com/PresetyX/Destrava) | **6,8** | 14,45 MB / 1 | ~533 (49) | 0 wf / 0/0 | 6 / 0 | 3.724 | Ferramentas Agenda JSON sem LLM + confirmação humana (*anti-Excessive Agency*), zero `sys.path`/`dangerHTML`, MLflow + PyTorch / zero CI/AppSec, `supervisor.py` 3.724 LOC, CSV 11,8 MB |
| [Niksen — Challenge-02](https://github.com/GuiPreventi/Residencia-IA-Challenge-02) | **6,1** | 0,85 MB / 0 | ~23 (2) | 0 wf / 0/0 | 1 / 4 | 2.369 | Git mais leve do lote (`0,85 MB`), aviso ético BAT-12 claro, `AGENTS.md` de branches / *split-brain* Python+`.mjs`, zero CI/Docker, poucos testes |
| [DUAT](https://github.com/minneh8/DUAT) | **5,3** | 101,82 MB / 3 | 0 | 0 wf / 0/0 | 0 / 1 | 469 | Avaliação cega anti-viés (usuário antes do SVM), HTML/JS enxuto / 101,8 MB em 17 arqs (CSVs + `.joblib`), zero testes/CI, `CORS *`, sem lockfile |

- **2 micro-padrões inéditos observados (sem inchar `core/`):**
  1. **Fitness function AST de invariante de produto/privacidade** (*Íris*: `scripts/audit_zero_database.py` bloqueando tabelas/ORMs de alunos no CI).
  2. **`torch` CPU-only também no CI de scan de segurança** (*Ambiance*: `seguranca.yml` evita baixar GBs de CUDA ao rodar `safety`/`pip-audit`).
- **O que propositalmente NÃO foi adotado (anti-over-engineering):** gate `dev → main` estilo GitFlow (*Íris* — mantemos Trunk-Based), `Langfuse + ClickHouse` (*Ambiance*) ou `MLflow` (*Destrava*) em projetos `T3` sem gatilho real.

# Catálogo de Templates & Workflows

Todos os arquivos abaixo são **copiáveis diretamente** do repositório principal — sem duplicação de código neste site.

---

## Governança & Setup Base

| Arquivo | Para que serve | Tier |
|---|---|---|
| [`AGENTS.md.template`](../templates/AGENTS.md.template) | Regras curtas e diretas para agentes de IA no repositório | T0–T5 |
| [`CLAUDE.md.template`](../templates/CLAUDE.md.template) | Atalho fino (`@AGENTS.md`) para Claude Code | T0–T5 |
| [`CODEOWNERS.template`](../templates/CODEOWNERS.template) | Protege caminhos críticos contra alterações acidentais | T3–T5 |
| [`SECURITY.md.template`](../templates/SECURITY.md.template) | Política de divulgação responsável de vulnerabilidades | T2–T5 |
| [`gitignore.template`](../templates/gitignore.template) | Bloqueia segredos, caches, artefatos grandes e dumps locais | T0–T5 |
| [`env.example.template`](../templates/env.example.template) | Documenta variáveis de ambiente sem segredos reais | T1–T5 |
| [`Makefile.template`](../templates/Makefile.template) | Golden Path único de comandos (`check`, `test`, `build`) | T1–T5 |
| [`pre-commit-config.yaml`](../templates/pre-commit-config.yaml) | Hooks locais (segredos, sintaxe, lint, formatação) | T1–T5 |

---

## Stack, Container & Performance

| Arquivo | Para que serve | Tier |
|---|---|---|
| [`pyproject-python-strict.toml`](../templates/pyproject-python-strict.toml) | `ruff`, `mypy --strict`, `pytest` e contratos `import-linter` | T1–T5 |
| [`tsconfig-strict.json`](../templates/tsconfig-strict.json) | TypeScript estrito sem `any` silencioso | T1–T5 |
| [`Dockerfile-python-nonroot`](../templates/Dockerfile-python-nonroot) | Multi-stage com `uv --frozen`, usuário non-root e healthcheck | T2–T5 |
| [`dockerignore-python`](../templates/dockerignore-python) | Impede vazamento de `.env`, `tests/`, `evals/` e dados brutos | T2–T5 |
| [`api-health-errors.py`](../templates/api-health-errors.py) | Referência FastAPI: `lifespan`, `/health/live`, `/health/ready` e erro RFC 9457 | T2–T5 |
| [`k6-load-test.js`](../templates/k6-load-test.js) | Perfis `smoke`, `load` e `spike` contra stub determinístico de IA | T2–T4 |

---

## GitHub Actions Workflows (SHAs Reais Verificados)

| Arquivo | Para que serve | Tier |
|---|---|---|
| [`ci-static-t0.yml`](../templates/github-workflows/ci-static-t0.yml) | CI ultraleve para sites estáticos HTML/CSS/JS | T0 |
| [`ci-node-ts.yml`](../templates/github-workflows/ci-node-ts.yml) | Lint, typecheck, testes e build Node/TypeScript | T1–T3 |
| [`ci-python-t2-t3.yml`](../templates/github-workflows/ci-python-t2-t3.yml) | `uv`, `ruff`, `mypy --strict`, `pytest`, `bandit`/`pip-audit` | T2–T3 |
| [`contratos-revisao.yml`](../templates/github-workflows/contratos-revisao.yml) | Revisão dupla humana no exato HEAD para contratos congelados | T3–T5 |

---

## Specs (SDD) & ADRs

| Arquivo | Para que serve | Tier |
|---|---|---|
| [`specs/proposal.md`](../templates/specs/proposal.md) | Proposta inicial com classificação de Tier e escopo | T1–T5 |
| [`specs/spec.md`](../templates/specs/spec.md) | Requisitos e critérios de aceite `Given / When / Then` | T1–T5 |
| [`specs/design.md`](../templates/specs/design.md) | Design técnico e trade-offs antes da implementação | T3–T5 |
| [`specs/tasks.md`](../templates/specs/tasks.md) | Checklist incremental `RED → GREEN → REFACTOR` | T1–T5 |
| [`specs/adr.md`](../templates/specs/adr.md) | Registro de Decisão Arquitetural curto e verificável | T2–T5 |

---

## Documentação de Engenharia & Operação

| Arquivo | Para que serve | Tier |
|---|---|---|
| [`docs/descoberta-e-duvidas.md`](../templates/docs/descoberta-e-duvidas.md) | Perguntas e decisões tomadas antes de congelar a spec | T1–T5 |
| [`docs/plano-de-testes.md`](../templates/docs/plano-de-testes.md) | Estratégia de testes proporcional ao Tier | T2–T5 |
| [`docs/pull-request-template.md`](../templates/docs/pull-request-template.md) | Template curto com `Autonomy`, `Agent` e evidência de teste | T1–T5 |
| [`docs/checklist-release.md`](../templates/docs/checklist-release.md) | Checklist Go / No-Go antes de produção | T2–T5 |
| [`docs/post-mortem.md`](../templates/docs/post-mortem.md) | Post-mortem *blameless* focado em guardrails sistêmicos | T2–T5 |

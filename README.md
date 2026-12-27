# Development Guidelines

Sistema modular de **diretrizes, prompts, skills e templates** para desenvolver com inteligência artificial no mesmo padrão de engenharia das grandes empresas — **sem over-engineering**.

> **Filosofia central:** Uma página HTML simples impecável é melhor do que um site simples entupido de React, Docker, Airflow e Kubernetes. Escolha o **menor Tier (T0–T5)** que resolve a dor real, otimize **custo e latência** desde o início e cerque a IA de **guardrails determinísticos** (**SDD → TDD → Revisão Humana**).

🌐 **Versão navegável (GitHub Pages):** [https://samucabsb.github.io/development_guidelines/](https://samucabsb.github.io/development_guidelines/)

---

## Qual Tier é o Seu Projeto? (Comece Aqui)

| Tier | Projeto | Ferramentas Mínimas |
|---|---|---|
| **T0** | HTML/CSS/JS estático, landing page, portfólio | Sem build desnecessário, WCAG 2.2 AA, CSP/SRI, Lighthouse ≥ 95 |
| **T1** | Script, CLI, automação, protótipo | `uv.lock` (ou `package-lock.json`), TDD, lint/tipos, `gitleaks` |
| **T2** | App Web / API enxuta (MVP real) | 1 backend + 1 banco (SQLite WAL/Postgres), Docker non-root, `/health`, smoke load test |
| **T3** | Produto em produção / SaaS / App com IA | Monólito modular acíclico, auth forte, AI Gateway, FinOps, `evals/`, OTel + `/metrics`, `k6` load/spike |
| **T4** | Plataforma de dados, ML & multi-serviço | Tudo do T3 + **Airflow 3 Assets**, **MLflow**, DVC, Outbox+Fila, `promtool`, soak test, IaC |
| **T5** | Alta escala / Big Tech | Tudo do T4 + Kubernetes (com ADR!), GitOps, Kafka, Canary/Feature Flags, Chaos, DORA/SPACE |

Detalhes completos e gatilhos de promoção: [`core/01-tiers-e-anti-overengineering.md`](core/01-tiers-e-anti-overengineering.md).

---

## Quickstart em 5 Minutos

1. **Iniciando projeto novo:** cole [`prompts/master-kickoff.md`](prompts/master-kickoff.md) no seu agente de IA + descreva a ideia. Ele vai classificar o Tier (T0–T5), cortar excessos, planejar custo/latência e **parar na spec (SDD)** antes de codar.
2. **Copie os arquivos-base do repositório:**
   - [`templates/AGENTS.md.template`](templates/AGENTS.md.template) → `AGENTS.md`
   - [`templates/CLAUDE.md.template`](templates/CLAUDE.md.template) → `CLAUDE.md`
   - [`templates/pre-commit-config.yaml`](templates/pre-commit-config.yaml) → `.pre-commit-config.yaml`
   - Conforme o Tier: `templates/pyproject-python-strict.toml`, `templates/github-workflows/*`, `templates/k6-load-test.js`, `templates/specs/*`.
3. **Use o loop da engenharia com IA:**
   - Planejar: [`skills/sdd-propose/SKILL.md`](skills/sdd-propose/SKILL.md)
   - Implementar (`RED → GREEN → REFACTOR`): [`skills/tdd-implement/SKILL.md`](skills/tdd-implement/SKILL.md)
   - Revisar pré-PR: [`prompts/pr-review-bigtech.md`](prompts/pr-review-bigtech.md)
   - Auditar repo existente: [`skills/bigtech-audit/SKILL.md`](skills/bigtech-audit/SKILL.md)
   - Otimizar custo/latência e testar estresse: [`skills/perf-stress-check/SKILL.md`](skills/perf-stress-check/SKILL.md) + [`prompts/optimize-cost-latency.md`](prompts/optimize-cost-latency.md)

---

## Mapa do Repositório

```text
core/
  01-tiers-e-anti-overengineering.md       # T0→T5, Orçamento de Complexidade e regra "Prove que Precisa"
  02-workflow-sdd-tdd-hitl.md              # SDD -> TDD (RED/GREEN/REFACTOR) -> Revisão Humana + git worktree
  03-arquitetura-codigo-limpo.md           # Clean Arch proporcional, fitness functions, LOC caps, zero código morto
  04-ia-evals-airflow-mlflow.md            # Determinismo > LLM, AI Gateway, evals, Airflow 3 Assets & MLflow
  05-finops-latencia-e-performance.md      # Corte de custo LLM/API, latência P50/P95/P99, testes de estresse T0–T5
  06-seguranca-privacidade-supplychain.md  # Cibersegurança T0–T5, OWASP Web/LLM, STRIDE, SHA-pins, LGPD, incidentes
  07-producao-sre-e-manutencao.md          # Produção (Day 2), OTel, Prometheus, migrations seguras, backup, DORA/SPACE
  08-documentacao-requisitos-e-diagramas.md # Diátaxis, descoberta/dúvidas, requisitos, Mermaid, Docs-as-Code, anti-drift
  09-testes-qa-e-pre-producao.md           # Pirâmide de testes T0–T5, plano de testes, staging/preview e Go/No-Go
  10-engenharia-de-prompt-e-contexto.md    # Prompt de produção, prefix cache, SHA-256 e Context Engineering p/ agentes
  11-scorecard-nota-10.md                  # Rubrica 0–10, hard caps e checklist Núcleo + Condicionais (T0–T5)
  12-produto-ux-e-acabamento.md            # Product Craft, 4 estados de UI, design tokens, ACID/locks/idempotência
prompts/                                   # master-kickoff.md, pr-review-bigtech.md, audit-existing-repo.md, optimize-cost-latency.md
skills/                                    # Skills reutilizáveis (sdd-propose, tdd-implement, bigtech-audit, perf-stress-check)
templates/
  docs/                                    # descoberta-e-duvidas, plano-de-testes, checklist-release, post-mortem, pull-request-template
  specs/                                   # proposal, spec, design, tasks, adr
  github-workflows/                        # ci-static-t0, ci-node-ts, ci-python-t2-t3, contratos-revisao (SHAs reais)
  Dockerfile-python-nonroot / dockerignore-python / api-health-errors.py
  Makefile.template / gitignore.template / env.example.template / CODEOWNERS.template
  AGENTS.md.template / CLAUDE.md.template / SECURITY.md.template
  pre-commit-config.yaml / pyproject-python-strict.toml / tsconfig-strict.json / k6-load-test.js
benchmarks/                                # residencia-audit-summary.md (36 projetos) + bigtech-oss-evidence.md (23 OSS + 20 estudos)
docs/                                      # Portal GitHub Pages (index.md, templates.md — sem duplicar core/, prompts/, skills/)
scripts/prepare_pages_docs.py              # Monta .pages-docs/ a partir da fonte única e reescreve links externos
mkdocs.yml                                 # Configuração do site (lida nativamente pelo Zensical — claro/escuro, busca PT-BR, Mermaid)
.github/workflows/pages.yml                # Build Zensical strict + gate de segurança estática (core/06) + deploy GitHub Pages
```

---

## Dogfooding (Aplicando as Próprias Regras Aqui)

Este repositório é **T0/T1** (documentação, prompts, skills e templates). Por isso ele **não** tem Docker, Airflow, banco de dados nem `node_modules` — apenas dois workflows ultraleves (Actions pinadas por SHA real): `.github/workflows/validate.yml` (valida JSON, YAML, TOML, sintaxe Python, SHA-40 em workflows, frontmatter de skills, links internos, arquivos vazios e tamanho ≤ 1 MB) e `.github/workflows/pages.yml` (build `zensical --strict`, gate de segurança e publicação no GitHub Pages).

## Licença

Distribuído sob licença **[MIT](LICENSE)**. Uso, cópia e adaptação livres dos guias, prompts, skills e templates.

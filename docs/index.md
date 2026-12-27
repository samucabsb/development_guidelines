# Development Guidelines

**Diretrizes, prompts, skills e templates** para desenvolver software com inteligência artificial no padrão das grandes empresas de engenharia — **sem over-engineering**.

> **Filosofia central:** Uma página HTML simples impecável é melhor do que um site simples entupido de React, Docker, Airflow e Kubernetes. Escolha o **menor Tier (T0–T5)** que resolve a dor real, otimize **custo e latência** desde o início e cerque a IA de **guardrails determinísticos** (**SDD → TDD → Revisão Humana**).

## Comece Agora

- **[Copiar Prompt Master (Kickoff)](../prompts/master-kickoff.md)** — classifique seu Tier, corte excessos e gere a spec antes de codar.
- **[Descobrir o Tier (T0 → T5)](../core/01-tiers-e-anti-overengineering.md)** — orçamento de complexidade e gatilhos numéricos de promoção.
- **[Ver Catálogo de Templates](templates.md)** — workflows com SHA-pin real, `AGENTS.md`, `pyproject.toml`, Dockerfile non-root, specs e `k6`.

---

## Evidências que Sustentam Este Guia

| Base analisada | Escopo real | Destaque medido |
|---|---|---|
| **Projetos da Residência** | **36** projetos reais (`C1` + `C2` + lote dez/2026) | Evolução `C1` média **6,9** → `C2` média **7,9**; lote novo média **6,9** ([detalhes](../benchmarks/residencia-audit-summary.md)) |
| **Gigantes Open-Source** | **23** repositórios `T4/T5` e nicho (via API) | Padrões de governança de IA + **`9/23`** ainda com `0%` SHA-pinning ([detalhes](../benchmarks/bigtech-oss-evidence.md)) |
| **Estudos Científicos & Big Tech** | **20** papers/posts (Google, Anthropic, OpenAI, Meta, Stripe, Spotify, ETH, METR, Veracode) | EGM *Goldfish*, Harness Engineering, anti-*slopsquatting*, *observation masking* ([detalhes](../benchmarks/bigtech-oss-evidence.md)) |
| **Caso em Produção (`inquilino-certo`)** | Deploy real Fly.io (`iad`) `T3` | Repo/CI **~9,7/10** (`125` testes, `94,91%`), rollback real MTTR **32,7 s**, `k6` **0% erro** (`P95 = 222 ms` BR→`iad`) |

---

## O Loop de Engenharia com IA

```mermaid
flowchart LR
    A["1. SDD + Goldfish (EGM)\nClassifica Tier T0-T5\nSpec revisada em sessão limpa"] --> B["2. TDD (RED -> GREEN -> REFACTOR)\nTeste falha antes do código\nNunca enfraquecer testes"]
    B --> C["3. Harness no CI\nLint, tipos, AST, AppSec\nSHA-40 + evals"]
    C --> D["4. Revisão Humana (HITL)\nDiff <= 500 LOC + fechamento honesto\nAnti-doc-drift no mesmo PR"]
    D -.->|"Novo requisito"| A
```

---

## Qual Tier é o Seu Projeto?

| Tier | Tipo de Projeto | Guardrails Mínimos |
|---|---|---|
| **T0** | HTML/CSS/JS estático, landing page, portfólio | Sem build desnecessário, WCAG 2.2 AA, CSP/SRI, Lighthouse ≥ 95 |
| **T1** | Script, CLI, automação, protótipo | Lockfile, TDD, lint/tipos, `gitleaks` |
| **T2** | App Web / API enxuta (MVP real) | 1 backend + 1 banco (SQLite WAL/Postgres), Docker non-root, `/health`, smoke load test |
| **T3** | Produto em produção / SaaS / App com IA | Monólito modular acíclico, auth forte, AI Gateway, FinOps, `evals/`, OTel + `/metrics`, `k6` load/spike |
| **T4** | Plataforma de dados, ML & multi-serviço | Tudo do T3 + **Airflow 3 Assets**, **MLflow**, DVC, Outbox+Fila, `promtool`, soak test, IaC |
| **T5** | Alta escala / Big Tech | Tudo do T4 + Kubernetes (com ADR), GitOps, Kafka, Canary/Feature Flags, Chaos, DORA/SPACE |

---

## Mapa de Leitura (Diátaxis)

### Fundamentos
- [01 — Tiers e Anti-Over-Engineering](../core/01-tiers-e-anti-overengineering.md)
- [02 — Workflow SDD → TDD → HITL](../core/02-workflow-sdd-tdd-hitl.md)
- [03 — Arquitetura, Código Limpo e Zero Código Morto](../core/03-arquitetura-codigo-limpo.md)

### IA, Contexto & Performance
- [04 — Engenharia de IA, Evals, Airflow 3 & MLflow](../core/04-ia-evals-airflow-mlflow.md)
- [10 — Engenharia de Prompt & Contexto](../core/10-engenharia-de-prompt-e-contexto.md)
- [05 — FinOps, Latência & Testes de Estresse](../core/05-finops-latencia-e-performance.md)

### Segurança & Qualidade
- [06 — Cibersegurança, Privacidade & Supply Chain](../core/06-seguranca-privacidade-supplychain.md)
- [09 — Testes, QA & Pré-Produção](../core/09-testes-qa-e-pre-producao.md)

### Produto, Operação & Avaliação
- [12 — Produto, UX & Concorrência de Dados](../core/12-produto-ux-e-acabamento.md)
- [08 — Documentação, Requisitos & Diagramas](../core/08-documentacao-requisitos-e-diagramas.md)
- [07 — Produção, Observabilidade & SRE (Day 2)](../core/07-producao-sre-e-manutencao.md)
- [11 — Scorecard & Checklist "Nota 10/10"](../core/11-scorecard-nota-10.md)

### Ação Rápida
- **Prompts:** [Kickoff](../prompts/master-kickoff.md) · [Code Review](../prompts/pr-review-bigtech.md) · [Auditoria](../prompts/audit-existing-repo.md) · [FinOps & Latência](../prompts/optimize-cost-latency.md)
- **Skills:** [sdd-propose](../skills/sdd-propose/SKILL.md) · [tdd-implement](../skills/tdd-implement/SKILL.md) · [bigtech-audit](../skills/bigtech-audit/SKILL.md) · [perf-stress-check](../skills/perf-stress-check/SKILL.md)
- **Templates:** [Catálogo completo de templates e workflows](templates.md)

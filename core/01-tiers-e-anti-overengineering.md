# 01 — Tiers de Projeto (T0 → T5) e Combate ao Over-Engineering

> **Regra #1:** Engenharia nível Big Tech **não** é colocar Kubernetes, Kafka, Airflow e MLflow em todo projeto. É aplicar **exatamente o rigor certo para o tamanho do problema** — com zero ferramenta sobrando, zero código morto e zero complexidade acidental.

---

## O Princípio do Orçamento de Complexidade (*Ponytail / Right-Sizing*)

Cada ferramenta nova que você adiciona a um projeto cobra um **imposto permanente**:
- **Tempo de setup e CI** (builds mais lentos, cache maior);
- **RAM/CPU e custo de nuvem** (containers parados custando dinheiro);
- **Superfície de ataque** (novos CVEs para atualizar);
- **Carga cognitiva** (humanos e agentes de IA precisam entender mais peças);
- **Modos de falha** (mais filas, redes e credenciais que podem cair às 3h da manhã).

### Regra "Prove que Precisa" (*Adopter's Tax*)
Antes de adicionar qualquer ferramenta, biblioteca ou serviço novo, responda:
1. Qual **dor mensurável e atual** ela resolve (não uma dor imaginária "daqui a 2 anos")?
2. Por que uma alternativa **já presente na stack** (stdlib, SQLite/Postgres, cron simples, HTML/CSS nativo) não resolve?
3. Qual o **gatilho objetivo** para adotar — e qual o **custo de remover** se ela deixar de compensar?
4. Se a resposta for *"porque Big Tech usa"* ou *"porque pode precisar um dia"*, **NÃO adicione**.

---

## Matriz Completa de Tiers (T0 → T5)

| Tier | Perfil do Projeto | Exemplos | Stack Recomendada (Mínima!) | Qualidade & Testes | Infra & Deploy | Custo & Performance | **PROIBIDO (Over-Engineering)** |
|---|---|---|---|---|---|---|---|
| **T0** | **Página / Ferramenta Estática** | Landing page, portfólio, docs, calculadora/jogo client-side | **HTML5 semântico + CSS (tokens/vars) + JS vanilla** (ou Vite/Astro só se >3 páginas/componentes) | HTML válido, links, **WCAG 2.2 AA** (`axe-core` se interativo), zero erros de console | GitHub Pages / Cloudflare Pages / Netlify (grátis) | Lighthouse ≥ 95, LCP < 2.5s, CLS < 0.1, imagens WebP/AVIF < 200 KB, CSP + SRI em CDNs | React/Next sem estado complexo, Docker, banco de dados, backend, CI com 10 jobs |
| **T1** | **Script / CLI / Automação / Protótipo** | Scraper, ETL pontual, CLI, notebook de validação, prova de conceito | Python (`uv` + `uv.lock`) **ou** TS/Node (`package-lock.json`); funções puras + entrypoint fino | `ruff` + `mypy --strict` (ou `eslint` + `tsc`), TDD (`pytest`/`vitest`), `gitleaks` no pre-commit | Execução local / release binário / cron simples (GitHub Actions schedule se público) | Micro-benchmark (`pytest-benchmark` ou timing assert) e limite de RAM | FastAPI, Docker multi-stage, PostgreSQL, Airflow, MLflow, Clean Arch com 6 camadas |
| **T2** | **App Web / API Enxuta (MVP Real)** | Ferramenta interna, CRUD com usuários, MVP validando mercado | FastAPI **ou** Hono/Express + **1 banco** (SQLite WAL ou Postgres único) + front simples ou SPA/SSR | Contratos Pydantic/Zod/OpenAPI, TDD, testes de integração de API, `ci.yml` rápido, `gitleaks` + `pip-audit`/`npm audit` | 1 `Dockerfile` non-root + Compose local ou PaaS simples (Cloud Run / Railway / Render / Fly) | Cache em memória/`lifespan`, pool HTTP/DB, **Smoke load test** (10–20 VUs por 30s) | Microsserviços, Airflow, MLflow, Redis/Celery (sem job pesado), Vector DB dedicado, Kubernetes, Terraform |
| **T3** | **Produto em Produção (SaaS / App com IA)** | App com clientes reais, RAG, agentes LLM, auth, dados pessoais (LGPD) | **Monólito modular acíclico** (`uv` workspace), Postgres (com `pgvector` se RAG pequeno/médio), auth forte (Argon2id/PBKDF2 600k), AI Gateway, `evals/` isolado | Tudo do T2 + `import-linter`, **E2E Playwright + `axe-core`**, AppSec completo (Actions SHA-pinned, `bandit`/`semgrep`, `trivy`), **Golden Dataset** + fail-closed LLM | Docker Compose em VM endurecida (Caddy TLS) ou PaaS gerenciado (`Cloud Run` / `Azure Container Apps`) | **FinOps de LLM** (routing, prompt cache, cotas, kill switch), OTel + `/metrics` Prometheus, **Load + Spike test** (`k6` c/ stub LLM) | Kubernetes, Kafka, múltiplos bancos especializados sem gargalo provado, Airflow (se só 1 sync simples via cron/CI) |
| **T4** | **Plataforma de Dados, ML & Multi-Serviço** | Pipelines contínuos de ETL/RAG/retreino, múltiplos workers assíncronos, SLA sério | Tudo do T3 + **Apache Airflow 3 (Asset-driven)**, **MLflow** (experimentos + Registry), DVC/Object Storage, **Outbox + Fila (Redis + RQ/Celery)**, Vector DB dedicado (`pgvector`/Qdrant), IaC (Terraform/OpenTofu) | Tudo do T3 + **data contracts** (Pandera/dbt tests), testes de DAGs (`checar_dags.py`), **`promtool test rules`**, revisão dupla em contratos congelados | Multi-container / PaaS gerenciado + Postgres gerenciado + Prometheus/Alertmanager/Loki/Grafana/Jaeger | **Soak test** (memory/pool leaks), *latency breakdown* por span, Batch API p/ evals/offline, budgets de P95/P99 no CI | Kubernetes sem gatilho real de escala multi-nó/HPA, Kafka se Redis Streams/RQ resolve |
| **T5** | **Alta Escala / Sistema Big Tech** | Centenas de rps/tps, múltiplos times independentes, alta disponibilidade multi-zona/região, impacto financeiro/crítico | Tudo do T4 + serviços desacoplados c/ escala independente, **Kubernetes (EKS/GKE/AKS + Helm/Kustomize + GitOps ArgoCD/Flux + HPA/KEDA)**, Kafka/streaming, Feature Store | Tudo do T4 + **Canary / Blue-Green + Feature Flags**, **Chaos / Fault Injection**, testes multi-região, SLOs & error budgets formais, DORA/SPACE | IaC completo + GitOps + observabilidade distribuída multi-tenant + DR automatizado | Stress distribuído, *capacity planning* contínuo, FinOps automatizado (auto-scaling down + spot/reserved + routing dinâmico) | Qualquer decisão estrutural sem **ADR + evidência numérica** |

---

## Como Subir de Tier (Regra de Promoção)

Um projeto **sempre nasce no menor Tier possível** e só sobe quando **um gatilho real** acontece:

- **T0 → T1:** precisa automatizar geração, processar dados externos ou testar lógica não-trivial.
- **T1 → T2:** precisa de estado compartilhado entre usuários, autenticação ou API HTTP.
- **T2 → T3:** tem usuários reais externos, dados pessoais (LGPD), pagamentos ou **qualquer chamada a LLM em produção**.
- **T3 → T4:** tem **≥ 2 pipelines recorrentes interdependentes** (justifica Airflow 3), **experimentos/retreino frequente** (justifica MLflow), **jobs > 5s bloqueando HTTP** (justifica Fila/Outbox), ou **corpus vetorial/carga onde Postgres/in-memory vira gargalo medido**.
- **T4 → T5:** múltiplos times/serviços com **ciclos de deploy e perfis de escala conflitantes** (ex.: GPU inference vs. API stateless), SLA ≥ 99,9% multi-zona ou necessidade comprovada de autoscaling complexo (K8s + KEDA).

> **Lembrete:** Um projeto **T0** perfeitamente semântico, acessível, rápido (< 50 KB), seguro e sem código morto **é mais "Big Tech"** do que um site simples entupido de React + Docker + Kubernetes.

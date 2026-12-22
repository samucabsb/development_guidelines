# 11 — Scorecard & Checklist "Nota 10/10" (Por Tier T0 → T5)

> Use este scorecard ao **planejar**, **revisar pré-PR** e **auditar** qualquer projeto. Um projeto **Nota 10** não é o que tem mais ferramentas — é o que cumpre **100% do Núcleo do seu Tier + apenas os Módulos Condicionais realmente aplicáveis**, com **zero over-engineering**, **zero código morto**, **zero doc drift**, **acabamento impecável** e **evidência verificável**.

---

## Como Calcular a Nota (0–10)

Avalie apenas as categorias **aplicáveis ao Tier e às capacidades do projeto** (cada categoria vale 1 ponto, normalizado para 0–10):

1. **Right-Sizing & Anti-Over-Engineering** *(T0–T5)* — zero ferramenta sem dor real comprovada; menor Tier possível.
2. **SDD, Requisitos & TDD** *(T0–T5)* — escopo `FAZ`/`NÃO FAZ`, critérios `Given/When/Then`, `RED → GREEN → REFACTOR`, classificação epistêmica (*aprovado / proposta / hipótese / medido*).
3. **Arquitetura, Tipagem & Zero Código Morto** *(T0–T5)* — limites respeitados + fitness functions (`import-linter`/ESLint/AST), tipagem estrita no repo inteiro, zero `except: pass`, zero god-module, zero legado vivo (*split-brain*).
4. **Produto, UX, Acabamento & Dados** *(T0–T5)* — *Product Craft* ([`core/12`](12-produto-ux-e-acabamento.md)): 4 estados de UI (*loading/empty/error/success*), responsividade, `WCAG 2.2 AA`, zero botão morto; em T2+, transações ACID, locks, idempotência, constraints e índices.
5. **Cibersegurança, Privacidade & Supply Chain** *(T0–T5)* — `gitleaks`, lockfile único, OWASP Web/LLM, SHA-40 em Actions, digest em scanners, non-root, `.sha256` em artefatos baixados, OIDC keyless em cloud, LGPD/RIPD quando sensível.
6. **Testes, QA, Acessibilidade & Pré-Produção** *(T0–T5)* — pirâmide completa do Tier, CI offline (`HF_HUB_OFFLINE=1`), smoke sem dev-deps, `axe-core`, staging paritário (*Build Once, Promote Many*), smoke pós-deploy conferindo `commit_sha`.
7. **Performance, Latência & FinOps** *(T0–T5)* — orçamento P50/P95/TTFT (ou LCP < 2,5s), pooling/paralelismo/`lifespan`, assets < 200 KB, teste de estresse proporcional (com stub p/ IA), escada de custo + cotas + kill switch.
8. **IA, Evals & Engenharia de Prompt/Contexto** *(condicional: só se houver IA)* — determinismo primeiro, prefix cache, shadow mode, lock SHA-256 de holdouts, catraca `falha_conhecida`/`piso_conhecido`, contexto oráculo, pares opostos no cache semântico, checagem de licença comercial de modelos/datasets, Airflow 3 / MLflow **só sob gatilho**.
9. **Produção, Observabilidade & Manutenção (Day 2)** *(T2–T5)* — logs JSON, OTel no runtime real + `/metrics`, `promtool test rules` (T4+), drill real de Backup & Restore com SHA-256, rollback testado, migrations versionadas (Alembic/Flyway), Dependabot, post-mortem blameless.
10. **Documentação, Higiene de Git & Agentes** *(T0–T5)* — Diátaxis, dúvidas com usuários, glossário, diagramas Mermaid reais, `README`/`AGENTS.md`/`ADRs` alinhados ao runtime, nenhum arquivo > 1 MB (DVC/Releases), `.dockerignore` limpo, Conventional Commits, `CODEOWNERS` (T3+), `AGENTS.md`/`CLAUDE.md` + `git worktree` + anti-leakage.

> **Trava de Nota Máxima (Hard Caps):** um projeto **não pode passar de 8,5** se tiver: segredo vazado, container `root` em produção (T2+), `except Exception: pass` engolindo erro crítico, Actions `@main` flutuante em deploy (T3+), bloat > 10 MB evitável no Git, doc/ADR mentindo sobre o que roda em produção **ou no CI** (ex.: declarar `gitleaks`/`trivy`/`evals/uv.lock` ausentes) ou produto inacabado (fluxo principal quebrado / estados de erro e vazio ignorados).

> **Padrão Universal vs. Solução Contextual (Anti-Over-Engineering):** itens como SDD, TDD, tipagem estrita, SHA-pinning, OTel, migrations *expand-and-contract*, *Product Craft*, ACID e FinOps são **universais em empresas reais**. Já técnicas como *sidecar `vigia` via Telegram*, *trava externa de runner self-hosted*, *stealth naming*, *EXIF stripper em bytes* e *CQR* são **soluções contextuais/nicho** — excelente ter no repertório, mas **não force** em projetos que não têm aquele problema!

> **Separação Honesta (Repo vs. Operação Real):** ao auditar um projeto ainda sem tráfego real, reporte separadamente **Engenharia de Repositório/CI** (código, testes, AppSec, evals) e **Maturação Operacional (Day 2)** (`staging`/prod ativos, volume persistente, collector OTLP real e rollback exercitado).

---

## Requisitos Exigíveis por Tier (Núcleo + Condicionais)

### T0 — Página / Ferramenta Estática (HTML/CSS/JS)
- [ ] HTML5 semântico + CSS tokens + zero framework/Docker sem justificativa.
- [ ] *Product Craft*: responsividade mobile-first, hierarquia limpa, zero botão morto/placeholder, estados de validação/feedback (se interativo).
- [ ] `WCAG 2.2 AA`, `CSP`, `integrity` (SRI) em CDNs externas (ou self-host), zero segredos.
- [ ] Lighthouse ≥ 95 (`LCP < 2,5s`, `CLS < 0,1`, `INP < 200ms`), imagens WebP/AVIF < 200 KB.
- [ ] Se tiver JS com lógica: testes automatizados leves (ex.: `node --test` ou `quickjs` sem bundler).
- [ ] `ci-static-t0.yml` (SHA-pinned): tamanho ≤ 1 MB, SRI bloqueante, links/assets locais válidos, zero arquivo morto.

### T1 — Script / CLI / Automação
- [ ] `uv.lock` (ou `package-lock.json`) único; lógica pura separada de I/O.
- [ ] `ruff` estrito (`S110`, `BLE001`, `F401`, `F841`) + `mypy --strict` (ou `eslint` + `tsc`).
- [ ] TDD (`pytest`/`vitest`) + micro-benchmark / verificação de memória se processar dados.
- [ ] `.pre-commit-config.yaml` (`gitleaks` + ≤ 1 MB + lint) + `README.md` objetivo com exemplos e `--help` claro.

### T2 — App Web / API Enxuta (MVP Real)
- [ ] Tudo do T1 + contratos explícitos (Pydantic `extra="forbid"` / Zod / OpenAPI).
- [ ] 1 banco (SQLite WAL ou Postgres único) + **migrations versionadas (Alembic / Flyway)** se Postgres + constraints (`NOT NULL`, `UNIQUE`, `CHECK`), índices básicos e transações ACID.
- [ ] *Product Craft*: os 4 estados (*loading, empty, error, success*) em toda jornada CRUD, mobile-first, proteção contra duplo clique.
- [ ] **1 `Dockerfile` non-root** com `HEALTHCHECK`, `.dockerignore` limpo, CORS restrito, SQL parametrizado.
- [ ] Smoke check de imports **sem dev-deps**, `pip-audit`/`npm audit`, logs JSON, `/health`.
- [ ] Smoke load test (`k6`, perfil `smoke`) + pooling HTTP/DB + carregamento único no `lifespan`.

### T3 — Produto em Produção (SaaS / App com IA)

#### Núcleo Obrigatório (T3)
- [ ] Tudo do T2 + **monólito modular acíclico** (`import-linter` / workspace / teste AST de camadas + `openapi.d.ts` travado no CI se houver front TS).
- [ ] **Auth forte:** Argon2id / PBKDF2 600k / `scrypt` + rehash automático + cookies `HttpOnly; SameSite=Strict; Secure`; `/docs` fechado em prod; **idempotência, locks e paginação por cursor** nos fluxos críticos.
- [ ] **Supply Chain & AppSec:** **100% Actions SHA-40**, `permissions: contents: read`, scanners por **digest `@sha256:`** (`trivy` bloqueante!), `bandit`/`semgrep`, `gitleaks`, exceções c/ CVE+data+dono+prazo, **deploy via OIDC (zero cloud secret de longa duração)**, `CODEOWNERS`, `SECURITY.md`.
- [ ] **QA, Docs & Day 2:** gate CI `feat/*` exige `specs/`, CI offline (`HF_HUB_OFFLINE=1`), `staging` paritário (*Build Once, Promote Many*), smoke pós-deploy conferindo `commit_sha`, **drill de Backup & Restore com SHA-256**, rollback testado (ex.: últimas 10 tags), OTel no runtime + `/metrics`, MkDocs Material + gate de segurança do site estático, `Conventional Commits`, **Lighthouse autenticado ≥ 90** + `axe-core`.

#### Módulos Condicionais T3 *(ative SOMENTE se o projeto tiver esta capacidade)*
- [ ] **Se houver IA/LLM:** *fail-closed* LLM policy, **OWASP LLM Top 10**, prefix cache, `max_tokens`, **model routing / shadow mode (`desligada | sombra | ligada`)**, cotas + kill switch, **lock SHA-256 de holdouts**, `evals/` isolado, **catraca `falha_conhecida`/`piso_conhecido`**, contexto oráculo + piso de ruído, **checagem de licença comercial** de modelos/datasets. *(Cache semântico com pares opostos — 0 FP — só se houver repetição relevante e sem PII!)*
- [ ] **Se houver dados sensíveis / LGPD / admin crítico:** **2FA/MFA (TOTP)**, `--no-access-log`, **RIPD** atualizado, privacidade-antes-dos-portões no tracing. *(Stealth naming só em apps de risco social.)*
- [ ] **Se houver multimodal / OCR / Mobile:** container OCR *air-gapped* (`--network none`) + `BoundedSemaphore` pré-body; EXIF/GPS stripper em bytes; Caddy HTTPS local (CA própria) para testar `getUserMedia` no celular; E2E **Web + Mobile**; verificação de `.sha256` em qualquer artefato ML baixado no Dockerfile.
- [ ] **Se rodar em VPS própria (sem PaaS gerenciado):** sidecar leve de monitoramento (`vigia` — CPU/disco/API/saldo) + limites de RAM e rotação de logs no Compose.

### T4 — Plataforma de Dados, ML & Multi-Serviço

#### Núcleo Obrigatório (T4)
- [ ] Tudo do T3 + **Observabilidade completa:** Prometheus + Alertmanager (**`promtool test rules`**) + Grafana (usuário DB *read-only*) + Loki + Alloy + Jaeger.
- [ ] **DVC / Object Storage** + **CI anti-data-drift** (`dvc pull` + `git diff --exit-code`) + **STRIDE** + **Soak test (`k6`)** + **IaC (Terraform/OpenTofu)** + **revisão dupla no `HEAD`** em contratos congelados.

#### Módulos Condicionais T4 *(ative SOMENTE sob gatilho real)*
- [ ] **Se ≥ 2 pipelines recorrentes interdependentes:** **Apache Airflow 3 (Asset-driven)** + teste de DAGs (`checar_dags.py`) + **data contracts** (Pandera/dbt).
- [ ] **Se experimentação/retreino recorrente:** **MLflow** (backend Postgres, aliases, alerta idade > 90d, ADR breakeven GPU/build-vs-buy) + **monitor de drift PSI c/ `amostra_minima`**.
- [ ] **Se jobs > 5s ou RAG grande:** **Transactional Outbox + Fila (Redis+RQ/Celery)** + **Vector DB dedicado** (`pgvector`/Qdrant c/ alias por hash & canário).
- [ ] **Se prompts em painel externo (Langfuse):** **closed-loop Langfuse alert → reavaliação (1×/h)** + teste diário de contratos do Prompt Registry.
- [ ] **Se modelo afetar pessoas / crédito / emprego:** **justiça algorítmica (CQR/contrafactual)**.
- [ ] **Se repo público com runner self-hosted:** **trava externa `ACTIONS_RUNNER_HOOK_JOB_STARTED`**.
- [ ] **Se expor ferramentas para agentes externos:** **servidor MCP**.

### T5 — Alta Escala / Sistema Big Tech
- [ ] Tudo do T4 + serviços independentes com **Kubernetes (EKS/GKE/AKS + Helm/Kustomize + GitOps ArgoCD/Flux + HPA/KEDA)** — *somente com ADR e gatilho numérico!*
- [ ] **Kafka/streaming**, Feature Store, **Canary / Blue-Green + Feature Flags**, **Chaos / Fault Injection**, **mTLS / Zero Trust**, Red Team contínuo / Bug Bounty, SIEM, compliance formal (SOC2/ISO 27001/LGPD), **SLOs & Error Budgets** formais e DR multi-região testado.

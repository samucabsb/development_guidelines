# 11 — Scorecard & Checklist "Nota 10/10" (Por Tier T0 → T5)

> Use este scorecard ao **planejar**, **revisar pré-PR** e **auditar** qualquer projeto. Um projeto **Nota 10** não é o que tem mais ferramentas — é o que cumpre **100% dos requisitos aplicáveis ao seu Tier**, com **zero over-engineering**, **zero código morto**, **zero doc drift** e **evidência verificável**.

---

## Como Calcular a Nota (0–10)

Avalie apenas as categorias **aplicáveis ao Tier do projeto** (cada categoria vale 1 ponto, normalizado para 0–10):

1. **Right-Sizing & Anti-Over-Engineering** *(T0–T5)* — zero ferramenta sem dor real comprovada; menor Tier possível.
2. **SDD, Requisitos & TDD** *(T0–T5)* — escopo `FAZ`/`NÃO FAZ`, critérios `Given/When/Then`, `RED → GREEN → REFACTOR`, classificação epistêmica (*aprovado / proposta / hipótese / medido*).
3. **Arquitetura, Tipagem & Zero Código Morto** *(T0–T5)* — limites respeitados + fitness functions (`import-linter`/ESLint/AST), tipagem estrita no repo inteiro, zero `except: pass`, zero god-module, zero legado vivo (*split-brain*).
4. **Cibersegurança, Privacidade & Supply Chain** *(T0–T5)* — `gitleaks`, lockfile único, OWASP Web/LLM, SHA-40 em Actions, digest em scanners, non-root, `.sha256` em artefatos baixados, OIDC keyless em cloud, LGPD/RIPD quando sensível.
5. **Testes, QA, Acessibilidade & Pré-Produção** *(T0–T5)* — pirâmide completa do Tier, CI offline (`HF_HUB_OFFLINE=1`), smoke sem dev-deps, `WCAG 2.2 AA`/`axe-core`, staging paritário (*Build Once, Promote Many*), smoke pós-deploy conferindo `commit_sha`.
6. **Performance, Latência & FinOps** *(T0–T5)* — orçamento P50/P95/TTFT (ou LCP < 2,5s), pooling/paralelismo/`lifespan`, assets < 200 KB, teste de estresse proporcional (com stub p/ IA), escada de custo + cotas + kill switch.
7. **IA, Evals & Engenharia de Prompt/Contexto** *(quando houver IA)* — determinismo primeiro, prefix cache, shadow mode, lock SHA-256 de holdouts, catraca `falha_conhecida`/`piso_conhecido`, contexto oráculo, pares opostos no cache semântico, checagem de licença comercial de modelos/datasets, Airflow 3 / MLflow **só sob gatilho**.
8. **Produção, Observabilidade & Manutenção (Day 2)** *(T2–T5)* — logs JSON, OTel no runtime real + `/metrics`, `promtool test rules` (T4+), drill real de Backup & Restore com SHA-256, rollback testado, migrations versionadas (Alembic/Flyway), Dependabot, post-mortem blameless.
9. **Documentação & Anti-Doc-Drift** *(T0–T5)* — Diátaxis, dúvidas tiradas com usuários, glossário, diagramas Mermaid reais, plano de testes, `README`/`AGENTS.md`/`ADRs` 100% alinhados ao runtime.
10. **Higiene de Git & Governança de Agentes** *(T0–T5)* — nenhum arquivo > 1 MB (DVC/Releases), `.dockerignore` limpo, Conventional Commits, `CODEOWNERS` (T3+), `AGENTS.md`/`CLAUDE.md` + `git worktree` + anti-leakage.

> **Trava de Nota Máxima (Hard Caps):** um projeto **não pode passar de 8,5** se tiver: segredo vazado, container `root` em produção (T2+), `except Exception: pass` engolindo erro crítico, Actions `@main` flutuante em deploy (T3+), bloat > 10 MB evitável no Git ou doc mentindo sobre o que roda em produção.

---

## Requisitos Exigíveis por Tier (Checklist Binário)

### T0 — Página / Ferramenta Estática (HTML/CSS/JS)
- [ ] HTML5 semântico + CSS tokens + zero framework/Docker sem justificativa.
- [ ] `WCAG 2.2 AA`, `CSP`, `integrity` (SRI) em CDNs externas (ou self-host), zero segredos.
- [ ] Lighthouse ≥ 95 (`LCP < 2,5s`, `CLS < 0,1`, `INP < 200ms`), imagens WebP/AVIF < 200 KB.
- [ ] Se tiver JS com lógica: testes automatizados leves (ex.: `node --test` ou `quickjs` sem bundler).
- [ ] `ci-static-t0.yml` (SHA-pinned): tamanho ≤ 1 MB, links/SRI, zero arquivo morto.

### T1 — Script / CLI / Automação
- [ ] `uv.lock` (ou `package-lock.json`) único; lógica pura separada de I/O.
- [ ] `ruff` estrito (`S110`, `BLE001`, `F401`, `F841`) + `mypy --strict` (ou `eslint` + `tsc`).
- [ ] TDD (`pytest`/`vitest`) + micro-benchmark / verificação de memória se processar dados.
- [ ] `.pre-commit-config.yaml` (`gitleaks` + ≤ 1 MB + lint) + `README.md` objetivo com exemplos.

### T2 — App Web / API Enxuta (MVP Real)
- [ ] Tudo do T1 + contratos explícitos (Pydantic `extra="forbid"` / Zod / OpenAPI).
- [ ] 1 banco (SQLite WAL ou Postgres único) + **migrations versionadas (Alembic / Flyway)** se Postgres.
- [ ] **1 `Dockerfile` non-root** com `HEALTHCHECK`, `.dockerignore` limpo, CORS restrito, SQL parametrizado.
- [ ] Smoke check de imports **sem dev-deps**, `pip-audit`/`npm audit`, logs JSON, `/health`.
- [ ] Smoke load test (`k6`, perfil `smoke`) + pooling HTTP/DB + carregamento único no `lifespan`.

### T3 — Produto em Produção (SaaS / App com IA)
- [ ] Tudo do T2 + **monólito modular acíclico** (`import-linter` / workspace / teste AST de camadas + `openapi.d.ts` travado no CI).
- [ ] **Auth forte:** Argon2id / PBKDF2 600k / `scrypt` + rehash automático + cookies `HttpOnly; SameSite=Strict; Secure` (+ **2FA/MFA** para admin/sensível); `/docs` fechado em prod; `--no-access-log` se sensível.
- [ ] **Supply Chain & AppSec completos:** **100% Actions SHA-40**, `permissions: contents: read`, scanners por **digest `@sha256:`** (`trivy` bloqueante!), `bandit`/`semgrep`, `gitleaks`, `.sha256` verificado em artefatos ML baixados, exceções c/ CVE+data+dono+prazo, **deploy via OIDC (zero cloud secret de longa duração)**, `CODEOWNERS`, `SECURITY.md`.
- [ ] **Se houver IA/LLM:** *fail-closed* LLM policy, **OWASP LLM Top 10**, prefix cache, `max_tokens`, **model routing / shadow mode (`desligada | sombra | ligada`)**, cotas + kill switch, **cache semântico testado c/ pares opostos (0 FP)**, **lock SHA-256 de holdouts**, `evals/` isolado, **catraca `falha_conhecida`/`piso_conhecido`**, contexto oráculo + piso de ruído, **checagem de licença comercial** de modelos/datasets e **RIPD** (se dados sensíveis).
- [ ] **Se houver multimodal/OCR/mobile:** container OCR *air-gapped* (`--network none`) + `BoundedSemaphore` pré-body; EXIF/GPS stripper em bytes; Caddy HTTPS local (CA própria) para testar `getUserMedia` no celular; E2E **Web + Mobile** (se houver app) + **Lighthouse autenticado ≥ 90**.
- [ ] **QA, Docs & Day 2:** gate CI `feat/*` exige `specs/`, CI offline (`HF_HUB_OFFLINE=1`), `staging` paritário (*Build Once, Promote Many*), smoke pós-deploy conferindo `commit_sha`, **drill de Backup & Restore com SHA-256**, rollback listando últimas 10 tags, sidecar `vigia` (incluindo saldo de API), OTel no runtime + `/metrics`, MkDocs Material + gate de segurança do site estático, `Conventional Commits`.

### T4 — Plataforma de Dados, ML & Multi-Serviço
- [ ] Tudo do T3 + **Apache Airflow 3 (Asset-driven)** + teste de DAGs (`checar_dags.py`) + **data contracts** (Pandera/dbt).
- [ ] **MLflow** (backend Postgres, aliases, alerta idade > 90d, ADR breakeven GPU/build-vs-buy).
- [ ] **DVC / Object Storage** + **CI anti-data-drift** (`dvc pull` + `git diff --exit-code`) + **monitor de drift PSI c/ `amostra_minima`**.
- [ ] **Transactional Outbox + Fila (Redis+RQ/Celery)** + **Vector DB dedicado** (`pgvector`/Qdrant c/ alias por hash & canário).
- [ ] **Observabilidade completa:** Prometheus + Alertmanager (**`promtool test rules`**) + Grafana (usuário DB *read-only*) + Loki + Alloy + Jaeger; **closed-loop Langfuse alert → reavaliação (1×/h)** + teste diário de contratos do Prompt Registry.
- [ ] **Revisão dupla no `HEAD`** em contratos congelados, **trava externa de runner self-hosted** (se repo público), **STRIDE**, **Soak test (`k6`)**, **justiça algorítmica (CQR/contrafactual)** se afetar pessoas, IaC (Terraform/OpenTofu) e **servidor MCP** (se expor tools a agentes).

### T5 — Alta Escala / Sistema Big Tech
- [ ] Tudo do T4 + serviços independentes com **Kubernetes (EKS/GKE/AKS + Helm/Kustomize + GitOps ArgoCD/Flux + HPA/KEDA)** — *somente com ADR e gatilho numérico!*
- [ ] **Kafka/streaming**, Feature Store, **Canary / Blue-Green + Feature Flags**, **Chaos / Fault Injection**, **mTLS / Zero Trust**, Red Team contínuo / Bug Bounty, SIEM, compliance formal (SOC2/ISO 27001/LGPD), **SLOs & Error Budgets** formais e DR multi-região testado.

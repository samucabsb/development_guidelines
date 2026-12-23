# 07 — Produção, Observabilidade, SRE & Manutenção (Day 2)

> **Entregar o projeto é só 20% da vida dele.** Os outros 80% são operar em produção com tranquilidade, detectar falhas antes do usuário, atualizar dependências sem quebrar e manter o código limpo ao longo dos meses. *(Para documentação, requisitos e diagramas, veja [`08-documentacao-requisitos-e-diagramas.md`](08-documentacao-requisitos-e-diagramas.md).)*

---

## 1. Observabilidade Proporcional por Tier

- **T0:** uptime simples + Lighthouse CI.
- **T1:** logging limpo (sem `print` em lib), exit codes claros e resumo da execução.
- **T2:** **logs estruturados em JSON** (`stdout`/`stderr`) com `request_id`/`trace_id`, duração e status + `/health`.
- **T3:** **OpenTelemetry (OTel)** *realmente nas dependências de runtime* (nunca só em `dev`!), `/health/live`, `/health/ready`, `/status` (expondo `commit_sha`) e **`/metrics` (Prometheus)**:
  - **RED** (Rate, Errors, Duration `P50`/`P95`/`P99`);
  - **USE** (Utilization, Saturation, Errors — CPU, RAM, pool DB, fila);
  - **Métricas de IA:** `tokens_in`, `tokens_out`, `cache_hit_ratio`, `usd_per_request`, `fallback_count`, `guardrail_blocks`;
  - **Tracing de LLM** (Langfuse / Arize Phoenix / MLflow Tracing) — **com PII redacted**.
- **T4–T5:** **Prometheus + Alertmanager + Grafana + Loki + Alloy + Jaeger/OTLP**, regras de alerta **testadas unitariamente com `promtool test rules`**, dashboards versionados como código, usuário Postgres *read-only* para métricas, **SLIs/SLOs & Error Budgets** formais.

> **Regra anti-armadilha (Anti-Checklist-Theater):** nunca instale `opentelemetry-sdk` ou suba Jaeger/Prometheus esperando OTLP/métricas se **não houver spans/exportador realmente emitidos** no runtime da imagem de produção. Se ainda não há collector nem uso real, não adicione o SDK.

---

## 2. Deploy, Rollback & Migrations Seguras (Zero Downtime)

- **Versionamento:** Trunk-Based Development — **zero push direto na `main` após o commit inicial**; toda fase/feature abre branch + PR atômico (≤ 400 linhas úteis) para ativar `CODEOWNERS` e revisão HITL. **SemVer** (`MAJOR.MINOR.PATCH`) + tags imutáveis (`sha-<commit>` + `vX.Y.Z`).
- **Estratégia proporcional ao risco:**
  - **T0–T2:** deploy atômico + smoke test + rollback imediato para tag anterior.
  - **T3:** *Rolling Update* + verificação automática de `/health/ready` e `commit_sha` em `/status` + **auto-rollback *champion/challenger*** se o portão de avaliação falhar + **workflow de rollback dedicado** (`dry_run=true` por padrão + regex estrita na imagem) listando as últimas 10 tags publicadas no `$GITHUB_STEP_SUMMARY` + **runner fixo alinhado ao SO de produção** (ex.: `ubuntu-24.04`, não `ubuntu-latest`). **SQLite WAL em PaaS:** force instância única (`--ha=false`), aplique `chown UID:GID` + `chmod 700` em `/data` e teste escrita nesse volume no CI Docker (*lição Inquilino Certo*).
  - **T4–T5:** *Blue-Green* ou *Canary* (1–5% → 25% → 100%) + **Feature Flags** (desacoplar deploy de lançamento!).
- **Fan-in obrigatório em CI com filtros:** quando jobs condicionais são pulados por path filter ou fork guard, mantenha um job agregador final (`if: always()`) para que o check obrigatório nunca fique travado como *pending*.
- **Migrations de banco versionadas (`Alembic` / `Flyway`, padrão *Expand and Contract* em T3+):**
  - **Nunca** renomeie ou apague uma coluna/tabela em uso num único deploy!
  - **Passo 1 (Expand):** adicione a nova coluna/tabela compatível com o código antigo.
  - **Passo 2 (Migrate):** faça backfill e passe o código novo a ler/escrever nela.
  - **Passo 3 (Contract):** só depois que 100% dos pods estiverem no código novo, remova a coluna antiga.
  - **Migrations *append-only* no CI:** bloqueie edição, rename ou duplicação de migration já commitada (*lição Infisical / Bitwarden*) e, em produtos *self-hosted* (T3+), prefira fragmentos `upgrade-impact/` por PR (evita conflito de changelog). Se houver pacote de protocolo/sync serializado (ex.: CRDT/offline-first), exija incremento estrito de SemVer (`sort -V`) no CI (*lição Actual*).

---

## 3. Manutenção Contínua (*Day 2 Engineering*)

| Rotina | Frequência Sugerida | Como Automatizar |
|---|---|---|
| **Atualização de dependências** | Semanal / quinzenal | **Dependabot / Renovate** agrupando patches (com CI verde antes do merge) |
| **Scan de vulnerabilidades (SCA/Container)** | Semanal (cron CI) | `pip-audit`, `npm audit`, `trivy` |
| **Backup & Restore TESTADO** | Backup diário; **drill no CI** ou mensal (T3+) | Postgres: `pg_dump` → `sha256sum -c` → restore descartável; **SQLite WAL:** use **`sqlite3.Connection.backup()`** sobre o **schema real** (proibido `shutil.copy2`, que pode perder frames no `-wal`!). **Zero upload de backup em GitHub Artifacts de repo público.** Documente RPO/RTO |
| **Watchdog operacional/financeiro (`vigia`)** | Contínuo (T3+) | Sidecar leve monitorando disco/CPU/API e **saldo de API LLM**, alertando só em mudança de estado |
| **Limpeza de dívida & código morto** | Mensal / por sprint | `vulture` / `knip`, remover feature flags antigas e código depreciado (*sunset*) |
| **Reavaliação de modelos/prompts (IA)** | Mensal / trimestral | Alerta de idade > 90 dias, re-run no Golden Set, comparar custo vs. novos modelos |
| **Revisão de custos (FinOps)** | Mensal | Checar `USD/task`, `cache_hit_ratio`, containers ociosos e bancos superdimensionados |

---

## 4. Incidentes, Post-Mortem & Métricas DORA/SPACE

- **Alertas acionáveis apenas:** se um alerta dispara e ninguém precisa agir, **apague ou ajuste o threshold** (anti-fadiga de alerta). Todo alerta crítico aponta para um **runbook**.
- **Post-Mortem *Blameless* (sem caça às bruxas):** todo incidente relevante (T3+) gera um registro curto em [`templates/docs/post-mortem.md`](../templates/docs/post-mortem.md): *o que aconteceu, linha do tempo, causa raiz, por que os guardrails não pegaram e ações concretas com dono e prazo*.
- **Métricas de saúde de engenharia (DORA / SPACE — nunca "linhas geradas por IA"):**
  - *Lead Time for Changes* (tempo de abertura até produção);
  - *Deployment Frequency*;
  - *Change Failure Rate* (% de deploys que causaram erro/rollback);
  - *MTTR* (tempo médio de recuperação);
  - Fricção / retrabalho / clareza do time (SPACE).

# 07 — Observabilidade, SRE, Versionamento & Anti-Doc-Drift

> **Se você não mede, você não otimiza.** E se a documentação mente sobre o que está em produção, ninguém (nem humanos, nem agentes de IA) consegue confiar no repositório.

---

## 1. Observabilidade Proporcional por Tier

- **T0:** analytics leve/sem cookies (opcional) + monitoramento de uptime simples e Lighthouse CI.
- **T1:** logging limpo (sem `print` solto em lib) + exit codes claros + resumo de execução (duração, itens processados, falhas).
- **T2:** **logs estruturados em JSON** em `stdout`/`stderr` com `request_id`/`trace_id`, duração e status + endpoint `/health`.
- **T3:** **OpenTelemetry (OTel)** *realmente incluído no runtime* (não apenas em `dev`!) + endpoints `/health/live`, `/health/ready` e **`/metrics` (Prometheus)** cobrindo:
  - **RED** (Rate, Errors, Duration `P50`/`P95`/`P99`);
  - **Métricas de IA:** `tokens_in`, `tokens_out`, `cache_hit_ratio`, `usd_per_request`, `fallback_count`, `guardrail_blocks`;
  - **Tracing de LLM** (Langfuse / Arize Phoenix / MLflow Tracing) — **com PII redacted**.
- **T4–T5:** stack completa **Prometheus + Alertmanager + Grafana + Loki + Alloy + Jaeger/OTLP**:
  - **Testes unitários de regras de alerta** no CI com `promtool test rules` (padrão *LexCLT*);
  - Dashboards versionados como código (JSON) e usuário Postgres *read-only* para métricas;
  - **SLIs/SLOs & Error Budgets** explícitos + runbooks curtos de resposta a incidentes.

> **Armadilha comum (evite!):** Não suba um `docker-compose.yml` com Jaeger esperando OTLP em `:4318` se `opentelemetry-exporter-otlp` não estiver nas dependências de runtime da imagem de produção.

---

## 2. Versionamento Universal

- **Git:** Trunk-Based Development (`feat/...`, `fix/...`, `chore/...`, `refactor/...`), PRs atômicos e revisáveis, **SemVer** (`MAJOR.MINOR.PATCH`) + tags de release.
- **Contratos & APIs:** prefixo explícito (`/v1/...`), schema versionado e `CHANGELOG.md` objetivo.
- **Deploy & Rollback:** tags de imagem imutáveis (`sha-<commit>` + `vX.Y.Z`), endpoint `/status` expondo o `commit_sha` em produção (para validação pós-deploy!), **Rolling Update / Blue-Green / Canary** + **Feature Flags** proporcionais ao risco.
- **Métricas de Engenharia (DORA / SPACE — nunca "linhas de código por IA"):**
  - *Lead time for changes* (ciclo de PR);
  - *Deployment frequency*;
  - *Change failure rate*;
  - *MTTR* (tempo de recuperação);
  - Satisfação/clareza do desenvolvedor (menos retrabalho e atrito).

---

## 3. Política Anti-Doc-Drift (Documentação que Não Mente)

Em **quase todos** os projetos auditados havia contradição entre `README.md` e código real (fases marcadas como "planejadas" já entregues, `pgvector` prometido mas não usado em runtime, `pytest` no README vs. `unittest` no CI, nomes de marca diferentes).

Regras obrigatórias:
1. **Fonte única de verdade:** nunca duplique números voláteis (contagem de testes, linhas, quantidade de ADRs, versões) manualmente em 5 arquivos diferentes.
2. **Mesmo PR, mesma verdade:** se um PR muda arquitetura, marca, comando de teste, stack ou status de fase, **o mesmo PR atualiza `README.md`, `AGENTS.md` e o ADR correspondente**.
3. **Verificação automática de sincronia:** quando um arquivo deriva de outro (ex.: JSON exportado, `openapi.d.ts`, `locais-encontros.json`), rode `git diff --exit-code` no CI após regenerar.
4. **Fragmentos de status por PR (para times com vários PRs paralelos):** em vez de todos editarem o mesmo `STATUS.md` e gerarem conflito, crie fragmentos pequenos em `docs/status/` (padrão *Grupo 7*).
5. **ADRs enxutos e honestos:** só escreva ADR para decisões com trade-off real (`contexto`, `decisão`, `alternativas descartadas`, `gatilho de revisão`). Nunca apague ADRs antigos — marque como `Superseded by ADR-XXXX`.

---

## 4. Política Anti-Git-Bloat (Repositório Sempre Leve)

Um clone rápido (`< 5–10s`) é higiene básica de engenharia:
- Limite padrão no pre-commit e CI: **nenhum arquivo novo > 1 MB** (exceções raras e justificadas).
- Vídeos `.mp4`/`.webm`, apresentações, `.zip` de relatórios e datasets pesados vão para **GitHub Releases**, **DVC** ou **Object Storage** — nunca no Git.
- Imagens de UI em `docs/` ou `public/` devem ser otimizadas (WebP/AVIF, tipicamente < 200 KB).
- Nunca commite `*.tsbuildinfo`, `node_modules/`, `__pycache__/`, `.env`, `.sqlite`, `.parquet` ou artefatos temporários de `output/`.

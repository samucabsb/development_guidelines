# 03 — Arquitetura, Código Limpo e Zero Código Morto

> **Lição real da auditoria:** mesmo em repositórios excelentes com "Clean Architecture" no `README.md`, vazamentos de imports, God Files (1.800–9.800 LOC) e código legado vivo apareceram sempre que **não havia verificação automatizada**.

---

## Arquitetura Proporcional por Tier

- **T0 (Estático):** `index.html`, `styles/` (`tokens.css`, `base.css`, componentes), `js/` (módulos ES pequenos e puros). Zero abstração sem uso.
- **T1 (Script/CLI):** 1 pacote simples com separação mínima: `core.py` (lógica pura, sem I/O) + `cli.py` (argumentos/I/O) + `tests/`.
- **T2 (MVP Web/API):** Monólito modular simples por feature/camada (`api/`, `domain/`, `services/`, `db/`). Interfaces apenas onde há troca real (ex.: banco ou provedor externo).
- **T3–T4 (Produção / Plataforma):** **Clean / Hexagonal Architecture** ou **Workspace Monorepo Acíclico** (padrão *Fatura Aberta*):
  ```text
  packages/contratos   -> só validação (Pydantic/Zod)
  packages/domain      -> zero framework, regras puras, modelos imutáveis
  packages/application -> casos de uso + ports (interfaces)
  packages/adapters    -> DB, HTTP, LLM, OCR, fila (implementam ports)
  apps/api             -> wiring/DI + rotas + middleware + DTOs
  apps/web             -> UI + cliente tipado gerado do OpenAPI
  ```
- **T5 (Alta Escala):** Serviços extraídos **apenas** quando há fronteira clara de escala, ownership de time ou isolamento de falha — nunca por estética.

---

## Fitness Functions Automatizadas (Não Confie Apenas em Prosa!)

Regras escritas apenas em docs são quebradas em 2 semanas. Automatize no CI:

- **Python:**
  - `import-linter` (ou `uv` workspace acíclico) bloqueando `domain -> infrastructure`, `application -> infrastructure` e `agents -> repos concretos`.
  - `mypy --strict` (com plugin `pydantic.mypy`) no **repositório inteiro** (nunca em "apenas 3 arquivos").
  - `ruff check` + `ruff format --check` incluindo:
    - `F401` / `F841` (imports/variáveis mortas)
    - `S110` / `BLE001` (proíbe `except: pass` silencioso!)
    - `E`, `F`, `I`, `B`, `UP`, `SIM`, `PERF`, `ASYNC`
  - `vulture` (com whitelist mínima) quando o codebase passar de T2.
- **TypeScript / JavaScript:**
  - `tsconfig.json` com `"strict": true`, `"noUncheckedIndexedAccess": true`, `"noUnusedLocals": true`.
  - ESLint `no-restricted-imports` garantindo fronteiras entre `domain/`, `application/`, `infrastructure/` e `presentation/`.
  - `knip` (ou equivalente) em T3+ para detectar arquivos/exports/dependências mortas.
- **Contratos entre camadas:**
  - `RequestDTO` / `ResponseDTO` nunca expõem entidades internas/tabelas do banco.
  - Em APIs com frontend TS, gere tipos automaticamente do OpenAPI (`openapi-typescript`) e valide sync no CI (`git diff --exit-code`).
  - Modelos Pydantic de borda com `ConfigDict(frozen=True, extra="forbid")`.
  - **Fronteiras entre agentes, classificadores e roteadores:** nunca passe rótulos/temas como `str` livre — compartilhe um **`Literal` / `Enum`** único e adicione um **teste de costura (*seam test*)** sempre que trocar um stub/heurística por modelo ML ou outro agente (evita rótulos incompatíveis que nunca ativam o branch certo).
  - **Ratchet / Ledger em código legado:** ao ligar lint/arquitetura/tipos estritos num repo já grande, congele a dívida existente numa catraca (`eslint-suppressions.json`, `.rubocop_todo`, `hoglint.ledger` — *PostHog/Grafana/GitLab*): código novo não pode piorar, legado é limpo aos poucos. Em monorepos TS, prefira imports diretos do arquivo em vez de *barrel files* (`index.ts` — *Cal.com*).

---

## Regras Anti-God-Module & Higiene de Código

### Orçamento de Tamanho (Guidelines com Gatilho de Refatoração)
| Tipo de Arquivo | Alvo Saudável | Limite de Alerta (Revisar/Quebrar) |
|---|---:|---:|
| Componente React / UI | ≤ 200 LOC | > 250–300 LOC |
| Router / Controller / Handler | ≤ 250 LOC | > 400 LOC |
| Serviço / Caso de Uso / Agente | ≤ 300 LOC | > 500 LOC |
| Módulo de Infra / Repositório | ≤ 350 LOC | > 600 LOC |
| Stylesheet CSS (por arquivo) | ≤ 250 LOC | > 400 LOC (separar `tokens` / `base` / componentes) |
| `__init__.py` | Só re-exports (≤ 50 LOC) | Qualquer lógica de negócio |

> **Regra de evolução (Fases 2–3+):** novas features continuam passando por `application/` (casos de uso), nunca despejando orquestração direto nas rotas apenas porque `api -> infrastructure` é permitido para wiring.

### Zero Código Morto & Zero *Split-Brain*
- **Regra da Migração Limpa:** ao substituir `src/` antigo, rota provisória (`POST /mensagem`) ou protótipo (`prototipo/`), **apague o legado no mesmo PR** (o histórico fica no Git — não em pastas mortas).
- **Código de demo/teste fora de produção:** scripts com `TestClient`, fixtures ou mocks **nunca** moram dentro de `app/` ou `src/`. Vão para `scripts/` ou `tests/`.
- **Zero artefato "de enfeite":** proibido manter `prompts/*.md` sem consumidor em `src/`, `versao_congelada.json` sem teste de checksum ou SDK de telemetria sem spans/exporter.
- **Zero duplicação de arquivos/datasets:** nunca commite `*_backup.*`, `locais.original-*.js`, `docs/docs/arquivo.docx` duplicado, ou JSONs gerados soltos na raiz.
- **Zero `sys.path.insert`:** use empacotamento real (`pyproject.toml` + `uv` editable install) e imports absolutos limpos.

### Higiene de Exceções & Qualidade de Dependências
- **Proibido** `except:` nu e `except Exception: pass`. Toda captura ampla deve ter justificativa, contexto estruturado em log (`trace_id`, tipo do erro — **sem PII**) e tratamento explícito (fail-fast, retry ou fallback tipado).
- **Lockfile obrigatório e único por runtime:** `uv.lock` (Python) e `package-lock.json` / `pnpm-lock.yaml` (Node). Proibido fragmentar em 10+ `requirements-*.txt` sem gerenciador ou misturar `pytest` / scrapers (`yt-dlp`) na imagem de produção.
- **Dependências separadas por grupo:** `dependencies` (runtime), `dev` (lint/tipos/testes), `evals` (RAGAS/DeepEval), `coleta` (scraping), `docs` (MkDocs).

---

## Erros Clássicos de IA (Invariantes `❌ → ✅`)

| Área | ❌ Errado (Bug Silencioso) | ✅ Certo (Padrão de Produção) |
|---|---|---|
| **Dinheiro** | `float` (`0.1 + 0.2`) | `Decimal` ou inteiro em centavos (`amount_cents: int`) |
| **Datas / Horas** | `datetime.now()` sem fuso | Sempre **UTC** (`datetime.now(timezone.utc)` + `TIMESTAMPTZ` no Postgres) |
| **Chamadas externas** | HTTP/DB/SDK sem timeout | `timeout` explícito em **toda** chamada (`httpx.AsyncClient(timeout=...)`) |
| **CPU-bound em async** | `Argon2id`/`bcrypt`/`pypdf` síncrono em `async def` (trava o event loop) | `def` (threadpool) ou `await asyncio.to_thread(...)` |
| **Métricas Prometheus** | Label com `request.url.path` bruto (explosão de cardinalidade) | Template da rota (`request.scope["route"].path`) |
| **Cache / Rate limit RAM** | `dict` em memória sem limite ou limpeza de chaves antigas | LRU/teto fixo + TTL (e IP real atrás de proxy se PaaS) |
| **Circuit breaker** | Contador que abre o circuito para sempre até reiniciar | Cooldown temporal + transição automática para *half-open* |
| **Erros de API** | JSON diferente por rota ou stack trace cru | **RFC 9457 (`Problem Details`)** (`type`, `title`, `status`, `detail`, `instance`) via handler global |
| **Shutdown / Deploy** | Cortar requisições e deixar pool aberto | *Graceful shutdown* no `lifespan`/`SIGTERM` fechando pools de DB/HTTP |
| **Arquivos & CSV** | `open(path)` dependendo do locale do SO | Sempre `encoding="utf-8"` explícito |

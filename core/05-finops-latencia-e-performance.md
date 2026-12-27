# 05 — FinOps (Redução de Custo), Latência & Testes de Estresse

> *"Tokens are money"* — hoje, nas Big Techs (iFood, Nubank, Mercado Livre, Google, Microsoft), **custo por requisição** e **latência P95/P99** são requisitos de arquitetura de primeira classe, não otimizações de última hora.

---

## 1. Redução de Custo de Modelos e APIs (FinOps de IA)

### A Escada de Custo (Resolva no Degrau Mais Barato Possível)
Antes de chamar um modelo *frontier*, tente resolver na ordem abaixo:

1. **Custo ~\$0 — Código determinístico / SQL / regex / lookup:** regras exatas, cálculos, datas, validação de schema.
2. **Custo mínimo — Cache exato (hash):** chave = `(prompt_version, model_id, corpus_version, normalized_input)`. Em FAQs e fluxos repetitivos, economiza 30–70% das chamadas.
3. **Custo baixíssimo — Cache semântico (com cautela!):** embedding local + similaridade cosseno com threshold conservador (ex.: `≥ 0.94`). **Sempre** inclua `corpus_version` e `prompt_version` na chave, **valide com um conjunto de pares opostos** (exige `0` falsos positivos!) e **nunca** use em respostas personalizadas, dados privados ou fluxos sensíveis.
4. **Custo baixo — Modelos clássicos / embeddings / reranker local:** classificação binária/multiclasse, detecção de intenção, guardrails leves e busca híbrida (BM25 + vetorial).
5. **Custo moderado — SLM / modelo rápido e barato (Model Routing / Cascading):** resolva 70–85% das requisições simples com modelo pequeno/barato e **escale para o modelo forte apenas** quando:
   - a confiança/validação falhar;
   - a consulta for classificada como complexa/ambígua/alto risco;
   - o usuário pedir aprofundamento explícito.
6. **Custo alto — LLM Frontier:** apenas para síntese complexa, raciocínio difícil ou desempate onde o valor de negócio paga o custo do token.

### Alavancas Práticas de Economia em Produção
- **Prompt Caching (prefix caching):** coloque sempre o conteúdo **estático primeiro** (system prompt, regras, schemas, exemplos *few-shot*) e o conteúdo **variável no final** (evidências RAG, pergunta do usuário). Nunca injete timestamp dinâmico ou `request_id` no início do system prompt — isso quebra o cache!
- **Context Pruning / Orçamento de Tokens:**
  - Defina `max_input_tokens` e `max_output_tokens` **explícitos** em toda chamada.
  - Recupere com `top_k` calibrado + reranking barato em vez de despejar 20k tokens "por garantia".
  - Saída JSON compacta (chaves curtas, sem repetir o enunciado, sem "certamente! aqui está...").
  - **Observation Masking > LLM Summary (agentes T3+):** em históricos longos de *tools*, substituir outputs antigos por placeholder curto (mantendo raciocínio e ações) **corta custo em `~50%`** com acerto igual/superior à sumarização por LLM (`JetBrains arXiv:2508.21433`). Aplique em **blocos tardios**, nunca a cada turno, para não invalidar o *prefix cache*.
- **Batch API (offline = ~50% mais barato):** evals, classificação em lote, enriquecimento de catálogo e reprocessamento no Airflow **devem** usar endpoints assíncronos/batch em vez de chamadas síncronas interativas.
- **FinOps de CI/CD:** em pipelines pesados/caros, abra PRs WIP como **Draft** (com path filters ou `[skip ci]` até ficar pronto — *lição GitLab*) e instale `torch` **CPU-only** também em jobs de scan (`safety`/`pip-audit` — *lição Ambiance*).
- **Avalie Break-Even de Self-Host / Quantização:**
  - Baixo volume (T1–T2 / MVP): API *serverless* paga por token quase sempre é mais barata e mais rápida que manter GPU parada.
  - Alto volume estável (T4–T5): quantização (INT8/FP8/GGUF/ONNX), PyTorch **CPU-only** para modelos pequenos (evita imagens Docker de 5 GB+ e GPUs desnecessárias!), `vLLM`/`SGLang` com *continuous batching*.
- **Cotas, Rate Limit & Kill Switch Financeiro (T3+):**
  - Limite por usuário/IP/dia + limite global/dia de tokens/dólares (`RATE_LIMIT_AI_PER_DAY`, `RATE_LIMIT_AI_GLOBAL_PER_DAY`).
  - *Circuit breaker* de orçamento que degrada graciosamente (modo busca/determinístico + aviso claro) antes de estourar a fatura.
- **Métricas obrigatórias de Unit Economics:**
  - `tokens_in`, `tokens_out`, `cached_tokens`, `cache_hit_ratio`
  - `usd_per_request` e **`cost_per_successful_task`** (uma resposta barata que erra e força 3 retries custa **mais**!)

---

## 2. Otimização de Latência (Do Navegador ao Banco/LLM)

### Orçamentos de Latência Sugeridos por Tier
| Fluxo | Alvo P50 | Alvo P95 | Observação |
|---|---:|---:|---|
| Página estática **T0** (LCP / INP) | LCP < 1,5s | LCP < 2,5s | INP < 200ms, CLS < 0,1 |
| Endpoint CRUD / leitura **T2–T4** | < 50ms | < 200ms | Com índices e pool de conexões |
| Busca híbrida RAG (sem LLM) | < 150ms | < 500ms | Lexical + vetorial + rerank leve |
| Resposta LLM com streaming (**TTFT**) | < 0,8s | < 1,8s | *Time to First Token* define a sensação de velocidade |
| Resposta LLM completa (não-streaming) | < 2,5s | < 6,0s | Timeout explícito + fallback |

### Checklist Técnico de Baixa Latência
- **Streaming (SSE / NDJSON / WebSocket):** envie tokens assim que saírem do provedor para reduzir **TTFT** percebido.
- **Paralelismo real (`asyncio.gather` / *fan-out* com timeout):** em pipelines multiagente ou busca híbrida (ex.: BM25 + vetorial + consulta SQL), rode etapas independentes **em paralelo**, nunca em série.
- **Early-Exit Guardrails:** execute regras determinísticas de segurança/cache/intenção (< 5ms) **antes** de acionar LLM ou reranker pesado.
- **Pooling de conexões (Proibido `urllib` síncrono em hot-path!):** reutilize `httpx.AsyncClient` (com HTTP/2 e *keep-alive*) e pool de banco (`psycopg_pool` / SQLAlchemy pool) criados no `lifespan`.
- **Carregamento único no `lifespan`:** modelos, índices, CSVs estáticos e configs são carregados **uma vez** na subida — **nunca** lidos do disco a cada requisição.
- **Deadline / Timeout Propagation:** passe um orçamento total de tempo (`deadline`) entre as camadas. O timeout do **frontend** (`AbortController`) deve ser compatível com o do servidor em rotas com IA — nunca aborte em `10s` uma rota cujo LLM local tem timeout de `30s`! Em uploads multipart, imponha teto de `Content-Length`/body **antes** do parser carregar o payload em RAM/`/tmp`.
- **Frontend & Payload Enxuto:**
  - Comprima imagens (WebP/AVIF; mascotes/banners de 1,5–2,5 MB devem virar < 100–200 KB);
  - Evite bibliotecas duplicadas (ex.: carregar *Leaflet* **e** *MapLibre* juntos);
  - Compressão `gzip`/`brotli`, *lazy loading*, fontes otimizadas (`@fontsource` self-hosted ou `font-display: swap`).
- **Banco de Dados:** índices nas chaves de filtro/join, **zero queries N+1**, paginação por cursor (nunca `OFFSET` gigante) e `EXPLAIN ANALYZE` em consultas lentas.

---

## 3. Estratégia de Testes de Performance & Estresse por Tier

> **Regra Anti-Desperdício (Crítica!):** **NUNCA** rode teste de estresse contra APIs pagas de LLM/provedores externos. Crie um **stub/mock determinístico** que reproduz a distribuição real de latência (`P50`/`P95`) e taxas de erro (`429`/`5xx`) para estressar **a sua** infraestrutura (CPU, RAM, pools, filas, rate limit, timeouts). Valide o throughput/custo real do provedor separadamente com orçamento travado!

| Tier | Tipo de Teste | Ferramenta Leve | O que Validar (Critério de Aprovação) |
|---|---|---|---|
| **T0** | Auditoria de Bundle & Web Vitals | **Lighthouse CI** / DevTools | LCP < 2,5s, CLS < 0,1, INP < 200ms, budget de peso JS/CSS/imagens |
| **T1** | Micro-benchmark & Memória | `pytest-benchmark` / `time.perf_counter` | Complexidade esperada (evitar O(n²)), tempo de execução e pico de RAM |
| **T2** | **Smoke Load Test** | `k6` (ou `autocannon`) — 10–20 VUs / 30s | Zero 5xx, P95 dentro do alvo, pool DB sem esgotamento |
| **T3** | **Load + Spike Test** | `k6` (template `templates/k6-load-test.js`) | Pico súbito (3–5× tráfego normal), rate limit e `429` amigável, erro < 1%, graceful degradation com LLM em stub lento/falhando |
| **T4** | **Load + Stress + Soak Test** | `k6` / `locust` (soak 15–60 min) | Detectar *memory leaks*, vazamento de conexões DB/HTTP, crescimento ilimitado de filas, *latency breakdown* via Jaeger/OTel |
| **T5** | **Stress Distribuído + Chaos / Fault Injection** | `k6` distribuído + toxiproxy / LitmusChaos | Queda de AZ/Redis/provedor LLM, latência injetada, disparo de circuit breaker + fallback, autoscaling (HPA/KEDA), *regression gate* de P95/P99 no CI |

### Diagnóstico Rápido de Gargalos (Antes de Escalar Máquina)
- **SLO real vs. `localhost`:** nunca presuma região de PaaS de memória (confira ao vivo, ex.: `flyctl platform regions`) e **separe `Server Time` de `RTT geográfico`** ao ler `P95` no `k6` (*lição Inquilino Certo*: `P95=222 ms` BR→`iad` com `~184 ms` só de RTT). Em scripts e comandos de agente/debug, passe sempre timeout explícito (ex.: `curl --max-time 15`).
Antes de pagar por uma instância maior, meça **onde está o tempo**:
1. **Rede / TTFB do provedor LLM?** → Prompt caching, model routing, streaming, menos tokens.
2. **Espera em fila / Lock de CPU (GIL)?** → I/O assíncrono (`async def` + `httpx`), worker separado para OCR/STT/embeddings.
3. **Banco de dados lento?** → Índice, remover N+1, pooling, cache curto (TTL).
4. **Serialização / payload gigante?** → Paginação, `gzip`/`brotli`, projeção explícita de colunas (nunca `SELECT *` em blobs).

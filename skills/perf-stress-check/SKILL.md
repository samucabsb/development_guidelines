---
name: perf-stress-check
description: Dimensiona e cria testes de performance, carga e estresse proporcionais ao Tier do projeto (Lighthouse T0, micro-bench T1, smoke T2, load+spike T3, soak T4, chaos T5), usando stubs determinísticos para não gastar em APIs pagas.
---

# Perf & Stress Check (Proporcional ao Tier T0–T5)

**Regra Anti-Desperdício:** **Nunca** execute testes de carga/estresse contra APIs pagas de LLM ou serviços de terceiros. Use um stub local que simule distribuição realista de latência (`P50`/`P95`) e taxas de erro (`429`/`5xx`).

## Passos

1. **Identifique o Tier (T0–T5) e defina metas objetivas (SLOs):**
   - **T0:** Lighthouse (LCP < 2,5s, CLS < 0,1, INP < 200ms) + budget de peso total/imagem (< 200 KB).
   - **T1:** `pytest-benchmark` ou `time.perf_counter()` + verificação de pico de memória e complexidade algorítmica.
   - **T2:** **Smoke load** com `k6` (`templates/k6-load-test.js`, perfil `smoke`: 10–20 VUs por 30s, P95 < 200ms CRUD, erro < 1%).
   - **T3:** **Load + Spike** (`k6`, pico 3–5× tráfego normal) validando rate limit (`429` amigável), pool DB/HTTP, timeouts e degradação graciosa com stub LLM lento/falhando.
   - **T4:** **Load + Stress + Soak** (15–60 min) monitorando RAM, conexões DB abertas, fila de workers e *latency breakdown* por span (OTel/Jaeger).
   - **T5:** Stress distribuído + **Chaos / Fault Injection** (latência injetada, queda de Redis/provedor LLM/AZ) validando circuit breaker, fallback e autoscaling.
2. **Garanta ambiente representativo:**
   - Nunca meça servidor em modo `--reload` / debug. Meça build de produção ou container real com limites de CPU/RAM declarados.
3. **Analise e relate com honestidade:**
   - Registre hardware, cenário, `P50`/`P95`/`P99`, `TTFT` (se streaming), taxa de erro, uso de CPU/RAM e o **gargalo real** encontrado.
   - Só escale infraestrutura depois de eliminar gargalos óbvios de código (pooling, cache, paralelismo, índices, payload, compressão).

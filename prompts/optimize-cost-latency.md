# Prompt de Otimização de Custo (FinOps) e Latência

> Use quando um projeto (com ou sem IA) está caro, lento ou prestes a receber tráfego real e precisa de um diagnóstico orientado por medição.

```markdown
Analise este projeto com foco obsessivo em **redução de custo de modelos/APIs** e **redução de latência (TTFT, P50, P95, P99)**.

**Regra:** não otimize no escuro. Primeiro identifique os gargalos com evidência no código/traces; depois proponha apenas otimizações com alto retorno e baixo risco (sem quebrar qualidade nem adicionar complexidade desnecessária).

## Etapas de Análise
1. **Mapeamento de Chamadas & Hot Paths:**
   - Liste cada chamada a LLM, embedding, reranker, STT/OCR, API paga ou query de banco no caminho crítico.
   - Estime (ou meça) tokens médios in/out, frequência e se rodam em série ou paralelo.
2. **Cortes de Custo (Escada FinOps):**
   - Quais chamadas de LLM podem virar **código determinístico / SQL / regex**?
   - Onde cabe **cache exato** (chave com `prompt_version` + `corpus_version` + `model_id`) ou **cache semântico conservador**?
   - Onde cabe **Model Routing / Cascading** (modelo barato para 70–85% dos casos, forte só para exceções)?
   - O prompt mantém **prefixo estático** para *prompt caching*? Há excesso de contexto (`top_k` alto demais, falta de reranking barato, falta de `max_tokens`)?
   - Quais jobs offline podem migrar para **Batch API**?
   - Existem **cotas por usuário/global e kill switch financeiro**?
3. **Cortes de Latência:**
   - Onde há I/O sequencial que pode rodar com `asyncio.gather` + timeout individual?
   - Há `urllib` síncrono, falta de pool HTTP/DB, leitura de disco/modelo por request (fora do `lifespan`), falta de streaming (SSE) ou falta de *early-exit* determinístico (<5ms)?
   - Há N+1 no banco, índices faltantes, payloads gigantes ou assets de frontend não comprimidos?
4. **Plano de Teste de Estresse (Sem Queimar API Paga!):**
   - Proponha o teste proporcional ao Tier (Lighthouse T0, micro-bench T1, smoke T2, load+spike T3, soak T4, chaos T5).
   - Use **stub determinístico** com latência P50/P95 realista para testar a infraestrutura sem custo de tokens.

## Entrega
- Tabela de otimizações ordenadas por **Impacto (custo/latência) × Esforço**, com estimativa realista de economia (`%`) e risco de regressão de qualidade (e como validar no Golden Set).
```

# Prompt de Code Review em Duas Camadas (Pré-PR / Big Tech Standard)

> Use antes de abrir ou aprovar um Pull Request. Ele complementa o CI automático procurando o que linters normalmente não pegam: **vazamento de arquitetura, desperdício de custo/latência, bugs sutis, doc drift e código morto**.

```markdown
Faça uma revisão técnica rigorosa do diff atual (ou da branch atual vs. `main`) como **Engenheiro Principal** antes do merge.

Seja direto, objetivo e cite **arquivo:linha** para cada achado. Não elogie à toa; foque em riscos reais.

## Checklist de Auditoria
1. **Escopo & Over-Engineering:**
   - Há alguma dependência, abstração, arquivo ou camada nova que **não** se justifica pelo Tier do projeto?
   - O diff passou de ~400 linhas úteis sem necessidade (deveria ser quebrado em PRs menores)?
2. **SDD & TDD:**
   - Todos os critérios de aceite estão cobertos por testes que realmente falhariam se a lógica quebrasse (incluindo edge cases: vazio, nulo, timeout, erro externo, permissão negada)?
   - Algum teste foi apagado/enfraquecido apenas para ficar verde, ou algum mock esconde o próprio comportamento testado?
3. **Arquitetura & Código Morto:**
   - Algum vazamento de camada (`domain`/`application` importando `infrastructure` ou repo concreto)?
   - Código de demo/teste/`TestClient` vazou para dentro de produção?
   - Algum arquivo/função/rota/configuração legado ficou órfão (*split-brain*)?
   - Algum arquivo virou God Module (UI >250 LOC, rota >400 LOC, serviço >500 LOC) ou `__init__.py` recebeu lógica?
4. **Custo & Latência:**
   - Alguma chamada a LLM/API paga poderia ser código determinístico, cache exato ou modelo menor?
   - Há I/O em loop (N+1 SQL/HTTP), leitura de arquivo do disco por request, `urllib` síncrono sem pool, chamadas independentes rodando em série em vez de paralelo, ou ausência de timeout/`max_tokens`?
   - O system prompt mantém prefixo estático para *prompt caching*?
   - Algum asset pesado (>200 KB imagem ou >1 MB arquivo) está entrando no Git?
5. **Segurança, Privacidade & Resiliência:**
   - Há segredo, token, PII em log, SQL por f-string, CORS `*` com credenciais, `except Exception: pass`, `/docs` exposto em prod, ou falta de sanitização de input/prompt injection?
   - Novas GitHub Actions / imagens / modelos externos estão pinados por SHA/digest?
   - Alguma dependência nova foi sugerida sem verificação de existência/reputação (*anti-slopsquatting*)?
6. **Doc Drift:**
   - `README.md`, `AGENTS.md`, ADRs, `openapi.d.ts` ou artefatos derivados ficaram desatualizados após esta mudança?
7. **Product Craft (UX) & Concorrência de Dados:**
   - Fluxos de UI tratam os 4 estados (*loading, empty c/ CTA, error acionável, success*), responsividade mobile-first, `WCAG 2.2 AA` e zero botão morto/placeholder?
   - Escritas compostas em banco usam transação ACID? Contadores/saldos/estoque têm proteção contra *race condition*, *idempotency keys* em rotas críticas, constraints no DB e paginação por cursor?
8. **Invariantes de Produção, Anti-Checklist-Theater & Verification Gate:**
   - Dinheiro sem `float` (`Decimal`/centavos)? Datas em `UTC`/`TIMESTAMPTZ`? Timeout compatível entre cliente e servidor? Erros padronizados (**RFC 9457**)? `encoding="utf-8"` em I/O? Pools fechados no *graceful shutdown*?
   - CPU-bound (`Argon2id`/`bcrypt`/`pypdf`) **ou I/O síncrono (`httpx.Client`, busca com lock que chama modelo externo)** fora de `async def`? Prometheus usando template `route.path` (nunca `url.path`)? Cache/rate-limit em memória com teto/TTL? Circuit breaker com cooldown *half-open*? Upload multipart com teto de body pré-parser?
   - **Seam & Cobertura Real:** ao trocar stub/heurística por ML ou outro agente, os rótulos compartilham `Literal`/`Enum` com teste de costura? Olhou a cobertura **por módulo crítico** (auth/login, AI gateway, parsers), não só o `%` global? Fallback de embedding preserva o mesmo espaço/dimensão vetorial e permite recuperação?
   - Se SQLite WAL: drill de backup usa `sqlite3.Connection.backup()` no schema real (nunca `shutil.copy2`)?
   - **Anti-Checklist-Theater:** todo `prompt.md`, `versao_congelada.json`, SDK de observabilidade (OTel) e controle citado em `SECURITY.md`/ADR **realmente roda e é validado**? Corpus RAG sem texto revogado/truncado e com `citacoes_ids` validados?
   - Os comandos reais de lint, tipo, teste e build foram **executados após a última edição** e o resultado está evidenciado?

## Formato de Saída
Classifique cada achado em:
- **BLOQUEANTE** (corrigir antes do merge)
- **IMPORTANTE** (deve corrigir ou criar issue com dono)
- **OPCIONAL / NIT** (melhoria simples)

Finalize sempre com:
1. **O que ainda parece frágil** (maior risco residual)
2. **O que não foi possível verificar** (ambiente, integração ou teste não executado)
3. Veredito claro: `APROVAR`, `APROVAR COM RESSALVAS` ou `BLOQUEAR`.
```

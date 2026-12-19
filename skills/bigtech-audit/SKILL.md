---
name: bigtech-audit
description: Audita um repositório existente com evidências reais (AST/imports, LOC, CI/CD, segurança, bloat no Git, FinOps, latência e doc drift), comparando o Tier real do problema com a complexidade construída.
---

# Big Tech Audit (Evidências Reais, Zero Achismo)

**Regra:** Nunca confie apenas no `README.md`. Toda afirmação deve citar **`arquivo:linha`** ou comando/métrica real.

## Procedimento

1. **Inventário Quantitativo:**
   - Contar arquivos rastreados, LOC por linguagem, testes reais, workflows CI/CD, lockfiles, ADRs e arquivos > 500 KB (`.zip`, `.mp4`, `.webm`, `.csv.gz`, `.json` vetorial, `.parquet`, imagens gigantes).
2. **Classificação de Tier Real vs. Construído:**
   - Compare o problema real com a matriz `core/01-tiers-e-anti-overengineering.md` (T0–T5).
   - Aponte **tanto** over-engineering (ferramentas caras/pesadas sem uso real) **quanto** sub-engenharia (falta de lockfile/auth/testes/segurança).
3. **Arquitetura & Código Morto:**
   - Audite imports reais (vazamentos de Clean Arch, `sys.path.insert`, `__init__.py` com lógica, `demo*.py`/`TestClient` em produção).
   - Liste God Modules (> 500 LOC em serviço/rota, > 250 LOC em UI), código legado paralelo (*split-brain*) e capturas `except Exception: pass`.
4. **AppSec, Supply Chain & Hardening:**
   - Verifique segredos no histórico/código, SHA-pinning em GitHub Actions e modelos HF, `permissions: contents: read`, `ruff`/`mypy --strict`, `gitleaks`, `pip-audit`/`npm audit`, `bandit`/`semgrep`, `trivy`, Docker non-root, `HEALTHCHECK`, `/docs` fechado fora de dev e CORS restrito.
5. **FinOps, Latência & Performance:**
   - Identifique chamadas LLM desnecessárias, falta de cache/routing/streaming/pooling/`max_tokens`, I/O síncrono por request, N+1 SQL, assets pesados e ausência de testes de carga proporcionais ao Tier.
6. **Doc Drift:**
   - Cruzar `README.md`, ADRs, schemas (`pgvector`?) e `docker-compose.yml` (Jaeger/OTel exporter?) contra o que realmente executa em runtime.

## Saída
Entregue tabela executiva com nota realista **0–10** baseada em `core/11-scorecard-nota-10.md` (incluindo *hard caps*), lista de **Pontos Fortes**, **Riscos/Dívidas** (`Crítico`/`Alto`/`Médio`) com `arquivo:linha`, e **Top 5 ações de maior retorno**.

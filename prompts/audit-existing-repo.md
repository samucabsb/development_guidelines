# Prompt de Auditoria Técnica de Repositório Existente

> Use para auditar um projeto existente (seu ou de terceiros) com evidências reais — nunca confiando apenas no `README.md`.

```markdown
Faça uma auditoria técnica profunda e honesta deste repositório. **Não confie no que o README promete** — valide cada afirmação no código-fonte, imports, Dockerfiles, workflows e dados commitados.

## O que inspecionar (com evidências `arquivo:linha` e números reais)
1. **Tier Real vs. Tier Construído:** qual o tamanho real do problema? Há over-engineering (ferramentas pesadas sem uso/gatilho) ou sub-engenharia (ex.: app em produção sem auth/lockfile/testes)?
2. **Arquitetura Real (AST/Imports):** existem leaks entre camadas, god-modules, `sys.path.insert`, `__init__.py` gigante, código legado duplicado (*split-brain*) ou demos dentro de produção?
3. **Dependências & Bloat no Git:** lockfile único? `pytest`/scrapers em runtime? Arquivos > 500 KB / vídeos / ZIPs / JSONs gigantes commitados?
4. **CI/CD, Qualidade & Segurança:** Actions pinadas por SHA? `ruff` (regras completas ou só fatais?) e `mypy --strict` no repo inteiro? `gitleaks`, `pip-audit`/`npm audit`, `bandit`/`semgrep`, `trivy`? Docker non-root + `HEALTHCHECK`? `/docs` fechado e CORS restrito? Algum `except Exception: pass`?
5. **Custo, Latência & Performance:** onde o sistema gasta dinheiro ou tempo à toa (chamadas LLM desnecessárias, falta de cache/routing/streaming/pooling, I/O em request, imagens gigantes, ausência de testes de carga/estresse)?
6. **Observabilidade & Evals (se IA):** OTel/Prometheus realmente ativos no runtime? `evals/` isolado com Golden Set? Falhas de eval preservadas com honestidade?
7. **Doc Drift:** contradições concretas entre `README.md` / ADRs / schema / runtime real (ex.: `pgvector` no schema mas JSON em memória; `pytest` no README vs. `unittest` no CI; marca diferente).

## Formato de Entrega
- Tabela resumo com nota realista **0–10** e métricas reais.
- **Top pontos fortes** (o que vale replicar em outros projetos).
- **Top dívidas/riscos** ordenados por impacto (`Crítico`, `Alto`, `Médio`).
- **Plano de correção enxuto** (Top 5 ações de maior retorno — sem reescrever o projeto à toa).
```

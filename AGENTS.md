# AGENTS.md

- **Projeto:** `development_guidelines` — guia modular, prompts, skills e templates de engenharia nível Big Tech com IA (T0 → T5).
- **Tier atual:** `T0/T1` (repositório de documentação e templates — **não** adicione Docker, Node, Airflow ou bancos aqui).
- **Validação rápida:** rode os checks de `.github/workflows/validate.yml` (sintaxe JSON/YAML/TOML, frontmatter de `skills/*/SKILL.md`, links Markdown locais e arquivos ≤ 1 MB).

## Regras
1. **Pragmatismo absoluto:** toda recomendação deve respeitar o Tier (T0–T5) e evitar over-engineering.
2. **Sem código/arquivo morto:** nenhum template vazio ou placeholder sem utilidade real.
3. **Supply chain real:** qualquer GitHub Action em workflows ou templates deve usar **SHA real verificado** (nunca SHA inventado).
4. **Coerência (anti-doc-drift):** ao renomear/adicionar arquivos em `core/`, `prompts/`, `skills/` ou `templates/`, atualize `README.md` no mesmo PR.

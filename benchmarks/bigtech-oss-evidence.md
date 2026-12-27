# Evidências de Mercado — 23 Repositórios OSS & 20 Estudos Big Tech (2022–2026)

> Análise direta via APIs oficiais (GitHub/GitLab) em **23/12/2026**, sem clonar ~17+ GB. Foco: **como times de engenharia de referência usam IA, validam mudanças, protegem supply chain e evitam over-engineering** — separando o que vale em T0–T3 do que é exclusivo de T4–T5.

---

## 1. Amostra Medida (10 Gigantes em Produção)

| Repositório | Stack / Stars | Tamanho | Workflows | SHA-pin *(amostra)* | IA nos últimos 100 commits *(piso)* | Governança de IA |
|---|---|---:|---:|---:|---:|---|
| [temporalio/temporal](https://github.com/temporalio/temporal) | Go • 25,2k | 186 MB | 24 | **95%** (`19/20`) | **52/100 (52%)** *(Claude)* | `AGENTS.md`, `copilot-instructions.md`, `claude-review-teams.yml`, `check-pr-placeholders.yml` |
| [PostHog/posthog](https://github.com/PostHog/posthog) | Py/TS • 41,7k | 7.780 MB | 162 | **100%** (`43/43`) | **47/100 (47%)** *(Claude)* | `AGENTS.md`, `CLAUDE.md`, `AI_POLICY.md`, `hoglint.ledger`, `.coderabbit.yaml`, `.greptile` |
| [getsentry/sentry](https://github.com/getsentry/sentry) | Py/TS • 46,0k | 1.033 MB | 40 | 77% (`64/83`) | **22/100 (22%)** *(Claude)* | `AGENTS.md`, `agents.toml`, `decisionModelLinter.config.ts`, `fast-revert.yml` |
| [grafana/grafana](https://github.com/grafana/grafana) | Go/TS • 78,7k | 2.217 MB | 108 | 57% (`4/7`) | **20/100 (20%)** *(15 Claude, 5 Cursor)* | `AGENTS.md`, `AI_POLICY.md`, `.github/AGENTS.md`, `eslint-suppressions.json`, `knip` |
| [keycloak/keycloak](https://github.com/keycloak/keycloak) | Java • 38,6k | 625 MB | 17 | **100%** (`65/65`) | **18/100 (18%)** *(15 Copilot, 3 Claude)* | `AGENTS.md`, `CLAUDE.md`, `copilot-instructions.md`, `.trivy`, `conformance.yml` |
| [Infisical/infisical](https://github.com/Infisical/infisical) | TS/Rust • 34,4k | 2.183 MB | 27 | **100%** (`15/15`) | **12/100 (12%)** *(Claude)* | `AGENTS.md`, `CLAUDE.md`, `.greptile`, `check-non-re2-regex.yml`, `check-migration-file-edited.yml` |
| [calcom/cal.diy](https://github.com/calcom/cal.diy) | TS • 51,1k | 1.134 MB | 50 | 0% (`0/2`) | **6/100 (6%)** *(5 Claude, 1 Copilot)* | `AGENTS.md`, `CLAUDE.md`, `.opencode`, `specs/`, `check-prisma-migrations.yml` |
| [bitwarden/server](https://github.com/bitwarden/server) | C# • 20,9k | 77 MB | 19 | 67% (`32/48`) | **5/100 (5%)** *(Claude)* | `.claude/`, `protect-files.yml`, `load-test-check.yml`, `enforce-pr-labels-sdlc.yml` |
| [discourse/discourse](https://github.com/discourse/discourse) | Ruby/JS • 48,2k | 1.324 MB | 24 | 0% (`0/13`) | 0/100 *(sem tag no commit)* | `AGENTS.md`, `AI-AGENTS.md`, `GEMINI.md`, `.skills/`, `check-pr-body.yml`, `lefthook.yml` |
| [gitlab-org/gitlab-foss](https://gitlab.com/gitlab-org/gitlab-foss) | Ruby/Go • 7,2k | — | GitLab CI | — | *(API GitLab)* | `AGENTS.md`, `.ai/`, `.claude/`, `.gitlab/duo/`, `.rubocop_todo`, `.eslint_todo`, `Dangerfile` |

> **Nota metodológica:** a contagem de IA detecta `Co-Authored-By:` / menções explícitas nos últimos 100 commits. É um **piso inferior medido** — ex.: `discourse` tem `0/100` na mensagem do commit, mas mantém `AI-AGENTS.md`, `.claude/`, `.cursor/` e `.skills/` ativos.

---

## 2. Padrões Universais Adotados Aqui (valem de T2 a T5)

| Padrão | Onde foi visto | Regra incorporada |
|---|---|---|
| **Contexto em árvore + auto-cura de drift** | PostHog, Sentry, Infisical, Grafana | Se `AGENTS.md` e o código divergirem, siga o código e corrija o `AGENTS.md` no mesmo diff (`core/02`). |
| **Autonomia declarada + anti-coverage-gaming** | PostHog, Grafana, Keycloak, Temporal | PR template com `Autonomy` (`Human-driven` vs `Fully autonomous`), `Agent: tool, model`, `Test rationale` e proibição de alegar teste manual não executado (`core/02`, `core/09`, `templates/docs/pull-request-template.md`). |
| **Orçamento de PR e WIP** | Grafana, Cal.com, GitLab | `≤ 500 LOC`, `≤ 10` arquivos de código, `≤ 3` PRs abertos simultaneamente; Draft + `[skip ci]` para WIP em pipelines caros (`core/02`, `core/05`). |
| **Área protegida (`CODEOWNERS`)** | Discourse | Agente de IA não altera código/framework protegido em `CODEOWNERS` sem aprovação explícita (`core/02`). |
| **Ratchet / Suppression Ledger** | PostHog (`hoglint.ledger`), Grafana (`eslint-suppressions.json`), GitLab (`.rubocop_todo`) | Em código legado, congele violações antigas numa lista-catraca para impedir regressão nova sem travar o time (`core/03`). |
| **Migrations *append-only* & anti-ReDoS** | Infisical, Bitwarden | Bloquear edição/rename/duplicação de migration já commitada (`core/07`) e evitar regex com backtracking catastrófico em rotas/parsers (`core/06`). |
| **Prova visual obrigatória em UI** | PostHog | Trabalho visual/UX não se confirma lendo JSX/CSS — renderize e compare antes/depois (`core/12`). |
| **`pull_request_target` seguro p/ bots de IA** | Temporal (`claude-review-teams.yml`) | `permissions: {}`, token efêmero de GitHub App com menor privilégio e gating por time/label confiável + feedback 👍/👎 (*PostHog*) (`core/06`, `core/02`). |
| **Permissão na página/endpoint (nunca só no layout)** | Cal.diy | Nunca dependa de `layout.tsx` compartilhado para autorização; valide na rota/página/handler (`core/06`). |

---

## 3. O Que **NÃO** Copiar para T0–T3 (Anti-Over-Engineering)

- **162 workflows / 600 jobs por MR** (*PostHog, GitLab*) — custo e latência injustificáveis sem centenas de devs.
- **Linter semântico via API LLM paga em cada PR** (*Sentry `decisionModelLinter.config.ts`*) e **suíte blackbox Go separada contra container** (*Infisical `tests/`*) — úteis em **T4/T5**, exagero em T0–T3 (registrados apenas como opcionais em `core/04` e `core/09`).
- **Backport matrix / `dev → main`** (*Keycloak, Discourse*) quando só existe uma versão em produção.
- **Relaxar SHA-pinning:** mesmo gigantes falham nisso (`Discourse` e `Cal.diy` `0%`, `Grafana` `57%`, `Bitwarden` `67%`, `Sentry` `77%`). Mantemos `100%` SHA-40 em T3+.

---

## 4. Recorte Dirigido — 5 Destaques de 13 Repos de Nicho (LLM/Evals, Rust+Py, Local-First)

*Medido em **23/12/2026** (via API GitHub). Somando os 23 gigantes OSS (`10` + `13`), **`9/23` ainda têm `0%` SHA-pinning** nas amostras (`Discourse`, `Cal.diy`, `DeepEval`, `Polars`, `pydantic-core`, `AFFiNE`, `SiYuan`, `Logseq`, `RxDB`). Os outros 8 repos do lote foram descartados por repetirem padrões já cobertos.*

| Repositório | Nicho / IA (100 commits) / SHA-pin | Padrão inédito aproveitado |
|---|---|---|
| [actualbudget/actual](https://github.com/actualbudget/actual) | Local-first • **34%** • **100%** | `crdt-version-check.yml`: bloqueia alteração em protocolo/sync sem incremento estrito de SemVer (`core/07`). |
| [pubkey/rxdb](https://github.com/pubkey/rxdb) | Local-first • **27%** • 0% | `.claudeignore` mantendo `!node_modules/**/{README,AGENTS,CLAUDE}.md` (`core/10`) + `test-without-fix.yml` rodando testes no `merge-base` (`core/09`). |
| [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) | LLM/Evals • **17%** • **100%** | Sandbox de agente em CI (`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` + `bubblewrap`/`socat` + `github_token` *read-only*) + proibição de pré-release PEP 440 em prod (`core/06`). |
| [pola-rs/polars](https://github.com/pola-rs/polars) | Rust/Py • **16%** • 0% | `AI_POLICY.md` anti-*slop*: não gerar código para plataforma sem teste real + remover comentários narrando o *antes/depois* (`core/02`). |
| [pydantic/pydantic-core](https://github.com/pydantic/pydantic-core) | Rust/Py • 0% • 0% | Referência viva de anti-over-engineering: **`8 MB`** e apenas **`2` workflows** (`ci.yml` + `codspeed.yml`). |

---

## 5. Síntese — 20 Estudos Científicos & Big Tech (2022–2026)

*Evidências primárias revisadas em **27/12/2026** (separando ganhos medidos de hype).*

| # | Fonte (Instituição / Ano) | Achado Medido | Onde Entrou |
|---:|---|---|---|
| 1 | [Google — Elephant-Goldfish Model](https://opensource.googleblog.com/2026/10/introducing-elephant-goldfish-model-plugin.html) (out/2026) | Sessão *Elefante* (sem código) + revisão *Goldfish* *stateless* (3 passos) | `core/02`, `sdd-propose` |
| 2 | [OpenAI — Harness Engineering](https://openai.com/index/harness-engineering/) (fev/2026) | ~1M LOC / 5 meses projetando ambiente (regras, feedback e contexto) | `core/02` |
| 3 | [Mitchell Hashimoto — My AI Adoption Journey](https://mitchellh.com/writing/my-ai-adoption-journey) (fev/2026) | Erro repetido do agente vira trava/ferramenta no ambiente (*harness*) | `core/02` |
| 4 | [Anthropic — Harness Design](https://www.anthropic.com/research/harness-design-long-running-apps) (mar/2026) | Auto-avaliação sofre viés de elogio; separe *Builder* vs. *Evaluator* | `core/02`, `pr-review` |
| 5 | [Anthropic — Context Engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) & [Harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) (2025) | Atenção escassa; *initializer* + *coding agent* com artefatos limpos | `core/02`, `core/10` |
| 6 | [Stripe — Minions](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) (fev/2026) | 1.300+ PRs/semana revisados por humanos, cercados de código determinístico | `core/02` |
| 7 | [Spotify — Honk (Partes 1–3)](https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1) (nov–dez/2025) | 1.500+ PRs com design por restrição e loops determinísticos | `core/02` |
| 8 | [Google/DeepMind/MIT — Scaling Agent Systems](https://arxiv.org/abs/2512.08296) (2025–2026) | Multiagente: **`+80,8%`** paralelizável vs. **`-39%` a `-70%`** sequencial | `core/04` |
| 9 | [UC Berkeley — MAST](https://arxiv.org/abs/2503.13657) (NeurIPS 2025) | 14 modos de falha MAS em 3 grupos (*design*, *desalinhamento*, *verificação*) | `core/04` |
| 10 | [JetBrains — Simple Observation Masking](https://arxiv.org/abs/2508.21433) (NeurIPS DL4Code 2025) | Mascarar outputs antigos de *tools* em blocos corta custo **`~50%`** | `core/05`, `core/10` |
| 11 | [Chroma — Context Rot](https://www.trychroma.com/research/context-rot) (jul/2025) | Queda real de precisão muito antes do limite da janela de contexto | `core/10` |
| 12 | [ETH Zurich — Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) (2026) | *Overviews*/`AGENTS.md` gerados por LLM encarecem **`>+20%`** sem ganho | `core/10`, `AGENTS.md` |
| 13 | [ICSE JAWs — Impact of AGENTS.md](https://arxiv.org/abs/2601.20404) (2026) | `AGENTS.md` curto humano: **`-28,64%`** tempo, **`-16,58%`** tokens saída | `core/10`, `AGENTS.md` |
| 14 | [Ling et al. — Process Requirements](https://arxiv.org/abs/2612.12229) (dez/2026) | Agentes seguem apenas **`38,4%–52,5%`** de regras só em texto | `core/02` |
| 15 | [Martin Fowler / Thoughtworks — SDD](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) (2025–2026) | SDD em ascensão; *"complacency with AI code"* em **Hold** no Radar | `core/02` |
| 16 | [METR — Experienced OS Dev RCT](https://arxiv.org/abs/2507.09089) (jul/2025 + upd. fev/2026) | Devs **19% mais lentos** achando que estavam 20% mais rápidos (*update* inconclusivo) | `core/09` |
| 17 | [Cui et al. (MS/Accenture) + DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report) & GitClear (2025–2026) | `+26%` tarefas, mas IA amplifica instabilidade e eleva duplicação/*churn* | `core/09` |
| 18 | [Meta — ACH Mutation Testing](https://engineering.fb.com/2025/09/30/security/llms-are-the-key-to-mutation-testing-and-better-compliance/) & *JiTTests* (FSE 2026) | Testes efêmeros no diff barraram 74 SEVs de privacidade (H1 2026) | `core/09` |
| 19 | [Perry et al. (CCS 2023)](https://arxiv.org/abs/2211.03622), [Veracode](https://www.veracode.com/blog/spring-2026-genai-code-security/) & USENIX *Slopsquatting* (2025) | **`45%`** código inseguro sem guia; **`5,2%–21,7%`** pacotes alucinados | `core/06` |
| 20 | [Anthropic — Skill Formation](https://arxiv.org/abs/2601.20245) & [MS/CMU (CHI 2025)](https://www.microsoft.com/en-us/research/publication/the-impact-of-generative-ai-on-critical-thinking-self-reported-reductions-in-cognitive-effort-and-confidence-effects-from-a-survey-of-knowledge-workers/) | Delegar cego cai **`-17 pp`** em debug/domínio; mais confiança = menos crítica | `core/02` |


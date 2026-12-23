# 02 — Workflow: SDD → TDD + IA → Revisão Humana

> O diferencial das Big Techs não é "gerar código mais rápido com IA". É cercar o agente de IA com **especificação clara antes**, **testes determinísticos durante** e **revisão humana responsável depois**.

```mermaid
flowchart LR
    S["1. SDD<br/>Spec & Critérios de Aceite<br/>(Planning Boundary)"] --> T["2. TDD + Agente de IA<br/>RED -> GREEN -> REFACTOR"]
    T -->|"Próximo critério"| T
    T --> H["3. Revisão Humana (HITL)<br/>Código, Testes, Segurança & Requisitos"]
```

---

## Fase 1 — SDD (*Spec-Driven Development*)

Antes de editar **qualquer arquivo de código** em uma feature ou projeto relevante (proporcional ao Tier!):

1. **Classifique o Tier (T0–T5)** e registre explicitamente **o que NÃO entra no escopo** (e quais ferramentas NÃO serão usadas).
2. **Escreva a especificação antes do código** (templates em `templates/specs/`):
   - **T0 / T1:** basta um bloco curto no topo da issue/PR ou `spec.md` de 15 linhas (objetivo, entradas/saídas, critérios de aceite).
   - **T2 / T3:** `proposal.md` + `spec.md` (critérios `Given/When/Then`) + `tasks.md` atômico (e `adr.md` para decisões arquiteturais relevantes).
   - **T4 / T5:** conjunto completo (`proposal.md`, `spec.md`, `design.md`, `tasks.md`, ADRs) + **contratos formais versionados** (OpenAPI / JSON Schema / Pydantic) aprovados antes da implementação.
3. **Planning Boundary (Fronteira de Planejamento):**
   - Ao propor uma mudança, o agente **gera apenas os artefatos de planejamento e PARA**.
   - Só começa a escrever código após aprovação humana explícita dos critérios de aceite e trade-offs.

---

## Fase 2 — TDD com Agente de IA (`RED → GREEN → REFACTOR`)

Nunca peça para a IA "implementar a feature e depois escrever testes". Testes escritos *depois* tendem a espelhar os bugs da implementação e dar falsa sensação de segurança.

1. **`RED` (Teste falha primeiro):**
   - Escreva um teste focado no próximo critério de aceite **incluindo edge cases** (entrada vazia, valor limite, timeout, falha de dependência, permissão negada, injeção).
   - Execute o teste e **confirme que ele falha pelo motivo esperado** (não por erro de sintaxe ou import).
2. **`GREEN` (Mínimo código para passar):**
   - Implemente **apenas o suficiente** para fazer o teste passar. Zero código especulativo, zero abstração prematura.
   - Execute o teste e confirme verde.
3. **`REFACTOR` (Melhorar sem quebrar comportamento):**
   - Elimine duplicação, extraia funções coesas, melhore nomes, cheque limites de LOC e remova código morto.
   - Re-execute a suíte + lint + typecheck.
4. **Loop:** repita para o próximo critério de aceite de `tasks.md`.

### Regras de Ouro ao Operar Agentes de IA
- **Sessões paralelas = `git worktree` isolado** (uma worktree por tarefa/branch, para um agente nunca sobrescrever o trabalho do outro).
- **Anti-alucinação de APIs novas:** se a biblioteca/framework tem versão recente (ex.: Next.js 16, Airflow 3, Pydantic v2, Zod v4), instrua o agente a **consultar a documentação local instalada ou oficial** antes de codar.
- **Anti-mock enganoso:** teste de unidade pode mockar I/O externo, mas **nunca** mocke a própria regra de negócio que você está testando. Em T2+, mantenha testes de integração reais (ex.: SQLite em memória ou Postgres efêmero no CI).
- **Tamanhos pequenos (PR Stacking):** quebre features grandes em PRs atômicos (**≤ 400 linhas úteis** de diff quando possível). Eficácia de revisão humana despenca após 60 minutos ou diffs gigantes.

---

## Fase 3 — Revisão Humana em Duas Camadas (HITL)

Nenhuma Big Tech faz *merge* automático de código gerado por IA direto para produção.

1. **Camada 1 — Triagem Automatizada (CI + Pré-PR):**
   - Linter, formatação, typecheck estrito, testes TDD, fitness functions de arquitetura, detecção de código morto, `gitleaks`, scan de dependências/container, checagem de tamanho de arquivos e evals (se IA).
   - **Revisão em sessão limpa (anti-viés de confirmação):** antes de fazer merge de um PR relevante ou gerado por IA, rode `prompts/pr-review-bigtech.md` em uma **conversa nova** contendo apenas o diff (sem o histórico de quem escreveu o código). Isso captura bugs silenciosos que escapam em merges em sequência rápida (ex.: labels divergentes entre PRs empilhados).
   - **Feedback loop em bots de review:** reaja com **👍 (válido) / 👎 (ruído)** nos comentários de bots de IA (*lição PostHog*) para medir sinal vs. ruído e calibrar regras.
2. **Camada 2 — Revisão Humana (*Human-in-the-Loop*):**
   - Quem abriu o PR é **100% responsável por cada linha** — inclusive as escritas pela IA (*"foi IA" não remove responsabilidade*). Use [`templates/docs/pull-request-template.md`](../templates/docs/pull-request-template.md) com **`Autonomy`** (`Human-driven` vs. `Fully autonomous`) e `Agent: <ferramenta>, <modelo>` em 1 linha curta.
   - **Orçamento de PR e fila humana:** mantenha PRs enxutos (**`≤ 500 LOC`, `≤ 10` arquivos de código** — excl. docs/lockfiles/gerados) e limite PRs abertos simultaneamente (ex.: **`≤ 3`** — *lição Grafana / Cal.com*).
   - Use **Conventional Commits** (`feat:`, `fix:`, `chore:`, `refactor:`) e vincule branch ↔ issue (em T3+, valide com `conventional-pre-commit` / workflow de convenções).
   - Mantenha **`CODEOWNERS`** (T3+) e exija revisão humana explícita no **exact `HEAD` commit** para contratos congelados (`templates/github-workflows/contratos-revisao.yml`). Agentes de IA **não devem editar código/frameworks protegidos em `CODEOWNERS` sem aprovação explícita** (*lição Discourse*).
   - **Auto-cura de instruções:** quando `AGENTS.md`/`CLAUDE.md` divergir do código real, siga o código e **corrija o arquivo de instrução no mesmo diff** (*lição PostHog*).
   - **Anti-*slop* (`AI_POLICY`):** não peça à IA código para plataformas/ambientes que você não consegue testar, e apague comentários que apenas narram o *antes/depois* do diff (comentários descrevem o **estado atual** — *lição Polars*).
   - Cheque o que IAs mais erram fora do diff: **regras de negócio, fronteiras de autorização, privacidade/LGPD, custo/latência, impacto em contratos e coerência com o `README.md`/ADRs**.

---

## Contexto Persistente em Camadas no Repositório

Em vez de colar um prompt gigante em toda conversa, versione o contexto dentro do próprio repositório:

1. **`AGENTS.md` (raiz, < 60 linhas):** propósito do repo, Tier atual, comandos exatos (`make check`, `make test`), regras inegociáveis e links para docs.
2. **`CLAUDE.md` (raiz, curto):** `@AGENTS.md` + regras específicas da ferramenta (ex.: `git worktree` para sessões paralelas).
3. **`<subpasta>/AGENTS.md` ou `CLAUDE.md`:** regras locais (ex.: `apps/web/CLAUDE.md` com regras de acessibilidade e tokens de UI), carregadas **só quando o agente trabalha naquela pasta**.
4. **`.agents/` ou `.claude/skills/`:** fluxos repetíveis empacotados como skills (`sdd-propose`, `tdd-implement`, `bigtech-audit`, `perf-stress-check`).

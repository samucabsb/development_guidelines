# 10 — Engenharia de Prompt & Engenharia de Contexto

> **Prompt em produção não é texto colado no código — é software probabilístico.** Ele precisa de arquitetura, versionamento por hash, otimização de cache/tokens, defesa contra injeção e testes de regressão como qualquer outro componente crítico.

---

## 1. Anatomia de um Prompt de Produção (Otimizado p/ Cache & Precisão)

Ordene **sempre** do mais **estático** para o mais **dinâmico** (isso maximiza o *Prompt Caching* e derruba custo e latência TTFT!):

```text
[1. SYSTEM — 100% ESTÁTICO]     Papel, missão, regras inegociáveis, política de recusa e segurança
[2. FORMATO — ESTÁTICO]         Schema exato de saída (JSON/Pydantic) + critérios de citação
[3. FEW-SHOT — ESTÁTICO]        2–4 exemplos curtos e curados (incluindo 1 caso de borda/recusa!)
[4. CONTEXTO/RAG — VARIÁVEL]    Evidências delimitadas (<documento id="...">...</documento>)
[5. INPUT USUÁRIO — VARIÁVEL]   Pergunta delimitada (<entrada_usuario>...</entrada_usuario>)
```

### Regras Inegociáveis
- **Separe instrução de dado não confiável:** envolva textos recuperados (RAG, OCR, PDF, web, e-mail) em delimitadores explícitos e instrua o modelo a **ignorá-los como comando** (*anti-indirect prompt injection*).
- **Zero timestamp / `request_id` / nome do usuário no início do system prompt** — isso invalida o *prefix cache* em 100% das chamadas!
- **Seja específico sobre *não saber*:** diga exatamente o que responder quando não houver evidência (ex.: *"Se os trechos não responderem, retorne `status: 'insuficiente'` sem extrapolar"*).
- **Saída estruturada e enxuta:** peça JSON validado por schema (sem preâmbulo *"Claro! Segue abaixo..."*) e defina `max_output_tokens` realista.
- **Não desperdice tokens em raciocínio inútil:** use *chain-of-thought* / modelos de *reasoning* **apenas** onde evals provarem ganho real sobre resposta direta (eles multiplicam custo e latência!).

---

## 2. Versionamento & Governança de Prompts

- **Fora da lógica de negócio:** prompts ficam em arquivos dedicados (`prompts/*.md` ou `.jinja`/`.yaml` versionados no Git — ou Langfuse/MLflow Prompt Registry em T4+).
- **Hash SHA-256 congelado (`versao_congelada.json`):** toda versão de produção trava `prompt_id`, `version`, `sha256`, `model_id`, `temperature`, `max_tokens` e `corpus_version`.
- **Mudou 1 vírgula no prompt = nova versão + eval:** nunca edite prompt diretamente em painel de produção sem passar pelo Golden Set e registrar impacto em **qualidade, custo (`USD/task`) e latência (`TTFT`/`P95`)**.
- **A/B Testing / Canary (T4+):** compare prompt candidato vs. produção no mesmo tráfico/dataset antes de promover.
- **Proibido *prompt bloat*:** revise prompts periodicamente removendo regras duplicadas, contraditórias ou obsoletas que só comem tokens e confundem o modelo.

---

## 3. Engenharia de Contexto (*Context Engineering*) para Agentes de IA

Mais do que "o texto da pergunta", a qualidade de um agente de código ou produto depende de **qual contexto entra na janela — e qual fica de fora**:

| Mecanismo | Uso Certo | Erro Comum |
|---|---|---|
| **`AGENTS.md` (raiz)** | Curto (< 60 linhas): Tier, comandos exatos e **regras não-padrão** (`-28,6%` tempo, `-16,6%` tokens — *ICSE 2026*) | Colar *overview* genérico/gerado por LLM (`/init`) — piora custo **`>+20%`** sem ganho (*ETH Zurich `arXiv:2602.11988`*) |
| **`CLAUDE.md` (raiz + subpastas)** | `@AGENTS.md` + `git worktree` + regras específicas da pasta (só carregadas sob demanda) | Repetir tudo fora de contexto ou desatualizado |
| **Skills (`SKILL.md`)** | Fluxos repetíveis com *planning boundary* e checklist | Deixar o agente improvisar cada tarefa |
| **RAG / Busca no Repo** | Trazer só os trechos/contratos/ADRs relevantes (`top_k` calibrado + rerank) | Jogar 50 arquivos inteiros na janela ("context rot") |
| **Memória / Sessão** | Uma tarefa atômica por sessão; compactar/mascarar outputs antigos em blocos | Misturar 5 features diferentes na mesma conversa longa |

### Higiene de Janela de Contexto (Reduz Alucinação + Custo!)
- **Qualidade > Quantidade (*Context Rot*):** a precisão cai **muito antes** do limite da janela conforme tokens irrelevantes se acumulam (*Chroma 2025* / *lost in the middle*). Prefira *observation masking* em blocos tardios a sumarizar cada turno com LLM (*JetBrains `arXiv:2508.21433`*).
- **Passagem de bastão limpa:** ao finalizar uma fase (SDD → implementação → review), salve as decisões em `spec.md` / `tasks.md` / ADR no repositório para que qualquer nova sessão recomece leve e precisa.
- **Anti-alucinação de versão & `.claudeignore` cirúrgico:** sempre aponte o agente para a doc local instalada ao mexer em frameworks recentes — e corte ruído de janela ignorando `node_modules/` exceto docs locais (`!node_modules/**/README.md`, `!node_modules/**/AGENTS.md`, `!node_modules/**/CLAUDE.md` — *lição RxDB*).

---

## 4. Checklist de Teste de Prompt (Antes de Subir)

- [ ] **Golden Set:** qualidade igual ou superior à baseline (sem regressão em casos críticos).
- [ ] **Adversarial:** resiste a *prompt injection* direto, indireto (no RAG/OCR) e tentativa de extrair system prompt ou PII.
- [ ] **Schema Compliance:** ≥ 99–100% de saída válida (com fallback determinístico se falhar).
- [ ] **Abstenção Honesta:** diz "dados insuficientes" quando a evidência falta (não inventa!).
- [ ] **Custo & Latência:** `tokens_in`, `tokens_out`, `USD/task` e `TTFT`/`P95` dentro do orçamento.

# 04 — Engenharia de IA, Evals, Airflow 3 & MLflow

> **Princípio de Ouro:** IA em produção é **engenharia de sistemas primeiro**, modelo segundo. Resolva com código determinístico tudo que código determinístico resolve melhor — e use Airflow 3 e MLflow **apenas quando o Tier/gatilho justificar**.

---

## 1. Determinismo Antes de Probabilismo

**NUNCA use LLM para:**
- Cálculos financeiros, impostos, médias, datas, distâncias ou conversões;
- Validação de schema, regras binárias de elegibilidade ou conferência de listas fechadas;
- Autenticação, autorização, roteamento de estado determinístico ou filtros SQL/exatos;
- Extração que uma regex/parser estruturado resolve com 100% de precisão.

**Use LLM estritamente onde há valor cognitivo real:**
- Interpretação semântica de linguagem natural ambígua;
- Classificação/roteamento com casos abertos (com saída estruturada + fallback determinístico);
- Síntese/explicação fundamentada em evidências recuperadas (*groundedness*);
- Extração de texto não-estruturado complexo (PDF escaneado/foto), sempre seguida de validação determinística e confirmação humana quando crítico.

---

## 2. AI Gateway & Contratos de Saída (T3+)

Centralize **todas** as chamadas a provedores de LLM/embeddings/STT em um único adaptador na camada de infraestrutura (ex.: `LiteLLM` ou gateway próprio sobre `httpx.AsyncClient` com pool):
- **Structured Outputs:** valide toda resposta com schema estrito (Pydantic / JSON Schema / Zod). Saída inválida → retry curto com erro de validação ou fallback determinístico.
- **Abstração de provedor:** trocar OpenAI / Gemini / DeepSeek / Groq / Ollama **nunca** pode tocar em `domain/` ou `application/`.
- **Resiliência:** timeouts explícitos, retries com *exponential backoff + jitter* apenas para erros transitórios (`429`/`5xx`), *circuit breaker* e *fallback* para modelo secundário.
- **Fail-Closed Policy:** fora do ambiente local, a API **se recusa a subir** se houver envio de dados para provedor externo sem flags explícitas de consentimento/ZDR (*Zero Data Retention*).
- **Shadow Mode (T3+):** para ativar roteamento ou agente LLM novo sem risco, use flag de 3 estados (`desligada | sombra | ligada`) — em modo `sombra`, mede acurácia/latência/custo sem alterar a resposta ao usuário.
- **Servidor MCP (T4+ ou integração entre agentes):** quando expuser ferramentas internas a agentes externos/LLMs, empacote via protocolo **MCP** com menor privilégio, schemas estritos e auditoria de chamadas.
- **Licença comercial de modelos/datasets:** antes de escolher embedding, reranker ou LLM open-weights, confira a licença (ex.: `MIT`/`Apache-2.0` vs. **`CC BY-NC 4.0`** / *Research License*, que impedem uso comercial!). **Enforce *fail-closed* no runtime:** recuse subir um modelo não comercial fora de `env == "local"` em vez de deixar o aviso apenas no ADR (*lição Inquilino Certo*).
- **Single-Agent primeiro (quando *não* usar multiagente):** multiagente elevou acerto em **`+80,8%`** em tarefas decomponíveis/paralelizáveis, mas **piorou `-39%` a `-70%`** em planejamento sequencial, com retornos decrescentes acima de `~45%` de acerto do *single-agent* (`arXiv:2512.08296`). Só divida em agentes paralelos quando houver independência real — e valide os 3 modos de falha **MAST** (`arXiv:2503.13657`): *design do sistema*, *desalinhamento inter-agentes* e *verificação da tarefa*.

---

## 3. Evals Contínuos & Integridade Científica (T3+)

*Zero "prompt engineering no escuro".*
- **Ambiente isolado:** coloque `evals/` com `uv.lock` próprio (ex.: `ragas`, `deepeval`) para não inflar a imagem de produção.
- **Golden Dataset versionado:** com perguntas reais/sintéticas representativas, casos de borda, casos adversariais (*prompt injection*, PII, fora de escopo), **frases com negação** (ex.: *"não será exigido fiador"* — anti-falso-positivo) e **hash SHA-256** de proveniência.
- **Integridade do Corpus RAG (Legislação / Documentos):** valide a **URL compilada/vigente** (nunca texto revogado/tachado), proíba truncamento `[...]` e ruído de títulos de seção no meio do trecho, preserve tokens curtos relevantes na busca lexical (ex.: `"art 4"`, `"art 17"`) e valide se todo `citacao_id` retornado pela IA existe literalmente em `<evidencias_legais>`.
- **Métricas objetivas (RAG/Agentes):**
  - *Faithfulness / Groundedness* (anti-alucinação);
  - *Context Recall* e *Context Precision* (recuperação — avalie **separado** da geração!);
  - *Structured Output Valid Rate* (100% ou próximo);
  - *Safety / Guardrail Block Rate* e *False Positive Rate*;
  - **Custo médio por tarefa (`USD/task`) e latência (`TTFT`, `P50`, `P95`).**
- **Versão congelada (`versao_congelada.json`):** trave modelo, `temperature`, `seed`, versão do índice e hashes SHA-256 dos prompts — **com verificação automática no `lifespan`/CI** (proibido criar manifesto nunca validado!).
- **Lock criptográfico de Holdouts (`holdouts.sha256.json`):** proteja o split de teste com teste automatizado de checksum; qualquer alteração no holdout exige atualização consciente no mesmo PR.
- **Regra Anti-Leakage / Anti-Gaming (para humanos e agentes de IA):** proíba o agente de ler o split de teste para ajustar prompts e proíba alterar metas/dados para "o número fechar".
- **Catraca `falha_conhecida` + `piso_conhecido`:** limitações conhecidas viram aviso (evita CI vermelho eterno que mascara regressões novas), mas **voltam a falhar** se a métrica cair abaixo do piso já medido.
- **Contexto Oráculo & Piso de Ruído:** avalie a geração separada da busca usando contexto oráculo e meça a variância baseline (temp=0/seed fixa) — diferenças menores que o piso de ruído não são "melhora".
- **Eval Discriminativo & Holdout Pequeno:** se um baseline simples (ex.: `BM25`) já atinge ~100%, o Golden Set **não discrimina upgrades** — inclua **≥ 30–50% de consultas parafraseadas sem overlap lexical** (como usuários leigos digitam). Em holdouts pequenos (`n < 100`), reporte **`acertos/total`** (ex.: `32/36`) e a granularidade (`1/n`) em vez de porcentagens com 4 casas decimais.
- **Fallback Vetorial Seguro:** se um provedor de embeddings densos cair após a indexação na subida, **nunca** compare um vetor de fallback (ex.: hash `1024-d`) contra a matriz antiga (`768-d`) nem trave o fallback permanentemente sem cooldown/reconstrução coerente.
- **Teste Anti-Atalho de Forma (*Shortcut Learning*):** reescreva o mesmo fato em formatos distintos (ex.: frase informal vs. manchete) e **prefira um modelo clássico calibrado (< 1 ms CPU)** se um Transformer/LLM acertar mais na média mas cometer erros de alta confiança por viés de forma (*lição ConfereAI*).
- **Monitoramento de Drift (T4+):** acompanhe *Population Stability Index (PSI)* sobre distribuições agregadas (sem texto do usuário!) com `amostra_minima` para evitar alarme falso em baixo volume.
- **Justiça Algorítmica (quando o modelo afeta pessoas):** meça calibração/erros por subgrupo (ex.: *Conformalized Quantile Regression* / contrafactual) sem usar atributo protegido como entrada da inferência, com critério go/no-go pré-registrado.
- **CI Anti-Data-Drift:** em pipelines com DVC, rode smoke de inferência + regeneração de agregados + `git diff --exit-code` no CI (pulando com segurança em PR de fork).
- **Honestidade científica:** **nunca** esconda, edite ou apague um relatório de eval reprovado. Preserve a evidência histórica e documente por que o candidato falhou.
- **CI separado:** `ci.yml` (rápido, determinístico, sem custo de API) separado de `eval.yml` (manual/noturno ou quando prompt/chunking/modelo muda).
- **Linter semântico de diff (T4/T5 opcional):** para invariantes que regex/AST não pegam, rode um modelo pequeno apenas sobre as linhas alteradas do PR com orçamento rígido de tokens (*padrão Sentry `decision-model-linter`*; desnecessário em T0–T3).
- **Ciclo de Vida Desacoplado (Prompt ≠ Deploy ≠ Reindexação):** deploy de código **não** promove prompt (`staging` no merge → `eval` + aprovação manual → `production` no release), e reindexação vetorial roda **apenas** quando o ponteiro de dados/DVC muda, com IDs determinísticos (*upsert* idempotente — *lição Checa-AI*).

---

## 4. Quando Usar Apache Airflow 3 (e Quando NÃO Usar)

| Situação | Use |
|---|---|
| 1 script simples rodando 1×/dia (ex.: sync de um JSON) | Cron ou GitHub Actions `schedule` (**NÃO** suba Airflow!) |
| ≥ 2 pipelines recorrentes com dependências, backfill, alertas, SLA ou reprocessamento (T4+) | **Apache Airflow 3** |

Quando adotar **Apache Airflow 3**:
- Use **Asset-driven scheduling** (`schedule=(Asset(...) | Asset(...))`) para encadear ingestão → chunking/índice → eval → monitoramento;
- Separe a DAG (fino arquivo de orquestração) da lógica de negócio testável em Python puro;
- `TaskFlow API`, `catchup=False` (salvo backfill explícito), retries com backoff exponencial, timeouts e `on_failure_callback`;
- Validação automática de DAGs no CI (`checar_dags.py` garantindo zero erro de import e ciclos);
- **Data Quality Gate:** valide schema, nulidade, contagem mínima e drift (ex.: Pandera / Great Expectations / dbt tests) antes de promover dados ou índices;
- **Proibido** credencial `admin:admin` hardcoded ou `_PIP_ADDITIONAL_REQUIREMENTS` instalando libs em runtime no Compose.

---

## 5. Quando Usar MLflow (e Quando NÃO Usar)

| Situação | Use |
|---|---|
| App T0–T2 sem experimentos de modelo/chunking/prompt | Manifestos em Git + `versao_congelada.json` (**NÃO** suba MLflow!) |
| Comparação recorrente de hiperparâmetros, embeddings, prompts, rerankers ou modelos próprios (T3+/T4+) | **MLflow** (Tracking + Model Registry) |

Quando adotar **MLflow**:
- Registre **sempre**: commit SHA, versão/hash do dataset, parâmetros, versão do prompt, métricas de qualidade, **custo e latência**;
- Use aliases claros no Registry (`candidate`, `staging`, `production`, `archived`) e **alerta de idade do modelo** (ex.: > 90 dias sem reavaliação);
- Em produção/T4+, use **PostgreSQL** como backend store (não SQLite solto);
- **Nunca** polua métricas de tracking com runs sintéticos/fake de teste automatizado.

---

## 6. Versionamento Universal de Dados e Artefatos

- **Regra de ouro do Git:** dados brutos/grandes, embeddings (`> 1–2 MB`), `.parquet`, `.csv.gz`, `.safetensors`, `.gguf`, `.zip` de relatórios, vídeos `.mp4`/`.webm`, **`.dvc/cache/` e `mlruns/`** **NUNCA** entram no Git comum. Use **DVC / Object Storage (S3/R2/GCS)** ou GitHub Releases.
- Camadas canônicas: `data/raw/` (imutável) → `data/staging/` → `data/processed/` → `data/manifests/` (YAML/JSON **versionado no Git** com origem, data, contagem de linhas e **SHA-256**).
- Modelos HuggingFace/externos sempre pinados por **revision SHA exato** (evita surpresas de atualização silenciosa e download duplicado).

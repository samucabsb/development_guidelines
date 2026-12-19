# 08 — Documentação, Engenharia de Requisitos & Diagramas (Docs-as-Code)

> **Documentação boa não é "texto bonito depois que acabou".** Nas Big Techs (Google, Stripe, Apple, Microsoft), documentação é uma **disciplina própria de engenharia**: clara, escaneável, versionada no Git junto com o código, testada automaticamente e proporcional ao Tier.

---

## 1. Framework Diátaxis (Nunca Misture os 4 Tipos de Documento!)

A maioria dos READMEs vira bagunça porque mistura explicação, tutorial, referência de API e receita de bolo na mesma página. Separe sempre por intenção:

| Tipo Diátaxis | Pergunta que Responde | Exemplo Prático |
|---|---|---|
| **Tutorial** | *"Como aprendo a usar do zero?"* | Quickstart passo a passo (5 min, funcionando do início ao fim) |
| **How-To (Guia / Runbook)** | *"Como resolvo esta tarefa agora?"* | "Como rotacionar chaves", "Como fazer rollback", "Como rodar evals" |
| **Referência Técnica** | *"Qual o contrato exato?"* | OpenAPI/Swagger, tabelas de env vars, flags de CLI, JSON Schema |
| **Explicação** | *"Por que foi feito assim?"* | ADRs (`docs/adr/`), arquitetura, trade-offs, limites conhecidos |

---

## 2. Descoberta com Usuários & Engenharia de Requisitos

Antes de desenhar solução, documente **o problema e as dúvidas reais**:
- **Dúvidas tiradas com usuários / stakeholders** (`templates/docs/descoberta-e-duvidas.md`): pergunta, resposta, fonte/data, impacto no escopo e *Open Questions* com responsável.
- **Glossário / Linguagem Ubíqua:** evite misturar 2 nomes para o mesmo conceito ou projeto (um dos problemas mais comuns de *doc drift*!).
- **Requisitos verificáveis:**
  - **Funcionais (RF):** comportamento observável em formato `Dado / Quando / Então` (sem termos vagos como "rápido", "intuitivo" ou "fácil").
  - **Não-funcionais (RNF):** sempre com número mensurável (ex.: `P95 < 250ms`, `LCP < 2,5s`, `WCAG 2.2 AA`, `erro < 1%`, `custo < $0,01/task`).
- **Classificação epistêmica explícita:** marque claramente em docs e specs o que é **`[Aprovado]`** (requisito fechado), **`[Medido]`** (evidência real com data/commit), **`[Proposta]`** ou **`[Hipótese]`** — nunca misture desejo futuro com fato em produção.
- **Matriz de Rastreabilidade (T3–T5):** conecte `Requisito (RF/RNF)` → `Spec` → `Módulo/PR` → `Teste` → `Evidência`.

---

## 3. Diagramas como Código (Mermaid, C4 & Fluxos)

**Prefira texto versionado (Mermaid) em vez de PNG/PDF/Figma estático que envelhece:**
- **Diff legível em PR**, atualização em segundos e zero bloat no Git!
- Use o diagrama certo para a pergunta:
  - **C4 / Contexto & Contêineres** (`flowchart LR`/`TD`): quem usa o sistema, serviços e fronteiras externas.
  - **Sequência** (`sequenceDiagram`): jornada de uma requisição crítica (auth, RAG, pagamento, webhook, timeout).
  - **Fluxo de Dados / Pipeline** (`flowchart TD`): ingestão → validação → índice → eval → entrega.
  - **Entidade-Relacionamento** (`erDiagram`): tabelas e cardinalidade do banco.
- **Legenda e escopo:** todo diagrama precisa de título curto, data/escopo real (**só desenhe o que existe em runtime** — nunca o que é apenas "plano futuro" sem avisar `Planejado`).

```mermaid
flowchart LR
    U["Usuário"] --> API["API (FastAPI / Hono)"]
    API --> DET["Regras Determinísticas<br/>(< 5ms)"]
    DET -->|"Se precisar IA"| GW["AI Gateway<br/>(Cache + Routing + Cota)"]
    GW --> DB[("Banco / Índice")]
```

---

## 4. Documentação Proporcional por Tier (T0 → T5)

| Tier | Documentação Mínima Impecável | Ferramenta / Publicação |
|---|---|---|
| **T0** | `README.md` curto e claro (o que faz, preview, como rodar/publicar, acessibilidade, licença) | Markdown puro no GitHub |
| **T1** | `README.md` (instalação, exemplos de CLI, entradas/saídas, limitações) + docstrings em funções públicas | Markdown puro |
| **T2** | Tudo do T1 + `docs/descoberta.md` + `docs/adr/` (decisões-chave) + `.env.example` comentado + **OpenAPI auto** (em dev) | Markdown + diagramas Mermaid |
| **T3** | Tudo do T2 + **`docs/plano-de-testes.md`**, `SECURITY.md`, `CONTRIBUTING.md`, **runbooks de operação** (deploy/rollback/incidentes), tipos TS gerados do OpenAPI, `CHANGELOG.md` | **MkDocs Material** (ou Starlight/Docusaurus) publicado no GitHub Pages |
| **T4** | Tudo do T3 + **catálogo de dados/manifestos** (`data/manifests/`), **documentação de DAGs e SLIs/SLOs**, **Model Cards / Prompt Registry**, fragmentos `docs/status/` por PR | Site Docs-as-Code com build + validação de links no CI |
| **T5** | Tudo do T4 + portal interno de engenharia (**Backstage / Golden Paths**), RFCs formais, matriz de compliance/auditoria, DR/BCP testado | Portal versionado + revisão periódica com dono (*doc owners*) |

---

## 5. Estética, Clareza & Qualidade Visual (Sem Poluir o Git)

- **Escaneabilidade:** parágrafos curtos (≤ 4 linhas), tabelas comparativas, listas com negrito no conceito principal e alertas estratégicos (`TIP`, `WARNING`, `IMPORTANT`).
- **Títulos objetivos e hierarquia limpa:** H1 único por arquivo; nunca pule níveis de heading.
- **Mídia enxuta:** screenshots apenas quando realmente ajudam (WebP/PNG otimizado < 200 KB); **vídeos `.mp4`/`.webm` e apresentações `.pdf` vão para GitHub Releases / CDN**, nunca no Git!
- **Coerência de idioma e voz:** escolha um idioma padrão do repo (ex.: PT-BR técnico claro) e mantenha consistência em docs, erros e UI.

---

## 6. Anti-Doc-Drift & Anti-Git-Bloat

Em quase todo repositório real, a documentação começa linda e em 1 mês já mente sobre o código. Regras inegociáveis:
1. **Fonte única de verdade:** nunca copie manualmente o mesmo número (contagem de testes, rotas, ADRs, versões) em 5 arquivos diferentes.
2. **Mesmo PR, mesma verdade:** mudou stack, comando, marca, contrato ou status de fase → **atualize `README.md`, `AGENTS.md` e ADR no mesmo PR**.
3. **Validação automática no CI:** cheque links Markdown relativos, build do site de docs (T3+), sincronia de artefatos derivados (`git diff --exit-code`) e limite de **≤ 1 MB por arquivo**.
4. **Fragmentos `docs/status/`:** em times com PRs paralelos, evite conflito de merge no mesmo `STATUS.md` usando um mini-arquivo por PR.
5. **Relatórios honestos:** preserve resultados antigos e testes/evals **reprovados** — nunca reescreva a história para "parecer 100%".

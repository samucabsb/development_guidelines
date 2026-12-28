# 12 — Produto, UX, Acabamento (*Product Craft*) & Concorrência de Dados

> **Minimalismo técnico não é desculpa para produto mal acabado.** Empresas como Apple, Nubank, Stripe e iFood são implacavelmente enxutas na complexidade de infraestrutura — e **obsessivas** no acabamento entregue ao usuário e na consistência dos dados.

---

## 1. *Product Craft* vs. Over-Engineering

Use esta régua para saber o que **cortar** e o que **nunca cortar**:

| Cortar (Over-Engineering) | Nunca Cortar (*Product Craft* & Qualidade Real) |
|---|---|
| Redis, Kafka, Airflow, K8s ou micro-frontends sem dor medida | Todos os requisitos do briefing entregues ponta a ponta |
| Wrapper/abstração genérica "para reutilizar um dia" | Fluxo principal completo, claro e prazeroso de usar |
| Framework pesado para página estática simples | Estados de interface tratados (*loading, empty, error, success*) |
| 10 bibliotecas competindo pela mesma tarefa | Responsividade mobile-first, `WCAG 2.2 AA` e microcopy humana |
| Configs e flags que ninguém pediu | Integridade de dados sob uso real simultâneo |

---

## 2. Os 4 Estados Obrigatórios de Interface (Todo Fluxo com Usuário)

Uma tela que só trata o "caminho feliz" parece protótipo inacabado. Implemente sempre:

1. **`Loading` (Carregamento):** skeleton leve, spinner contextual ou indicador de progresso com botão desabilitado para evitar duplo clique/envio. Em IA, use *streaming* (SSE) ou feedback por etapa.
2. **`Empty State` (Estado Vazio):** mensagem clara do motivo + **1 ação principal (CTA)** que ajuda o usuário a começar (ex.: *"Nenhum item salvo ainda — Criar primeiro item"*). Nunca deixe uma tela em branco.
3. **`Error State` (Erro Acionável):** linguagem humana (nunca stack trace ou `"Error 500"` cru), explicando o que houve e como tentar de novo (ex.: botão *Tentar novamente* ou fallback offline).
4. **`Success` (Feedback Imediato):** confirmação visual clara (toast discreto, atualização imediata/otimista com rollback se falhar, foco no resultado novo).

---

## 3. Fundamentos de Design Limpo & Acabamento (Sem Biblioteca Pesada)

- **Design Tokens nativos (CSS Custom Properties):** defina cores (fundo, superfície, texto, destaque, erro/sucesso), espaçamentos, raios e tipografia em um único lugar (`tokens.css`) — já garante consistência visual em T0 com 30 linhas de CSS.
- **Hierarquia & Escaneabilidade:** 1 ação primária por tela, alinhamento consistente, contraste ≥ 4.5:1 (`WCAG 2.2 AA`), áreas de toque ≥ 44×44 px no mobile.
- **Mobile-First Real:** projete primeiro para telas de ~360–390 px sem scroll horizontal acidental, e escale com CSS Grid/Flexbox limpo.
- **Onboarding sem Fricção:** primeiro uso autoexplicativo (ex.: dados de exemplo/demo quando fizer sentido), formulários curtos com validação inline clara no momento certo e foco de teclado visível (`:focus-visible`).
- **Zero Pontas Soltas:** nenhum botão morto, link `#`, texto `Lorem ipsum`, ícone sem `aria-label` ou contraste ilegível em modo escuro/claro.

### Proporcionalidade por Tier
- **T0–T1:** CSS tokens, HTML5 semântico, responsividade real, foco/teclado, estados de validação/erro claros (e help útil em CLI).
- **T2:** Tudo do T0 + os 4 estados em toda jornada CRUD + feedback de duplo clique + validação inline cliente + servidor.
- **T3–T5:** Tudo do T2 + testes `axe-core` (em tema claro **e** escuro, quando houver ambos) + Playwright mobile/desktop, **Lighthouse autenticado ≥ 90**, *dark/light mode* consistente (se previsto) e telemetria de fricção/erros reais. Fluxos HITL de revisão de documento/texto **nunca** devem enviar ao backend apenas um *preview* truncado. **Prova visual obrigatória (*Goldfish*):** mudança de UI/UX **não** é confirmada lendo JSX/CSS — renderize e revise **em sessão limpa** os screenshots reais (desktop + mobile, claro + escuro; *lições PostHog & Inquilino Certo*). **Microcopy limpa:** nunca vaze jargão/instrução de dev (`Ollama`, `stub`, `SQLite WAL`, `SHA-256`, `HITL`, `PII`, nome de modelo local) em fallbacks ou telas públicas, nem exiba selo verde de aprovação (*ex.: `CONFERE`*) quando faltar valor comparado.

---

## 4. Modelagem de Dados & Concorrência Real (T2 → T5)

Bugs de concorrência só aparecem quando usuários reais clicam ao mesmo tempo — e são caros de corrigir depois:

- **Transações ACID nas operações compostas:** nunca faça duas escritas dependentes fora de uma transação (ex.: debitar saldo e registrar lançamento). Em T4+ com fila/evento externo, use **Transactional Outbox**.
- **Locks & Race Conditions:** proteja contadores, estoque, cupons, saldos e limites diários contra *lost update* com `UPDATE ... WHERE saldo >= valor`, `SELECT ... FOR UPDATE` (pessimista) ou coluna `version` (otimista).
- **Idempotency Keys em escritas críticas:** toda rota de pagamento, webhook, criação de pedido ou job assíncrono deve aceitar chave de idempotência para que retry de rede ou duplo clique **não duplique** efeitos.
- **Constraints no banco (não só na API):** `NOT NULL`, `UNIQUE`, `CHECK` e chaves estrangeiras garantem integridade mesmo se outro serviço ou script escrever na tabela.
- **Índices & Paginação:** crie índices compostos alinhados às queries reais (`WHERE` + `ORDER BY`), evite `N+1` e use **paginação por cursor** (nunca `OFFSET` gigante em tabelas que crescem).

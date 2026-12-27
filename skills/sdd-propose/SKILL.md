---
name: sdd-propose
description: Planeja uma nova feature ou projeto usando Spec-Driven Development (SDD) com classificação de Tier (T0–T5), combate a over-engineering, orçamento de custo/latência e planning boundary estrito (gera specs e PARA antes de codar).
---

# SDD Propose (Spec-First com Planning Boundary)

**REGRA DE FRONTEIRA (Planning Boundary):**
Este fluxo autoriza **apenas planejamento**. **Não** edite arquivos de código-fonte, **não** instale dependências e **não** inicie implementação na mesma resposta. Apresente os artefatos, **pare** e aguarde aprovação humana explícita antes de entrar em `tdd-implement`.

## Passos

1. **Classificar o Tier (T0–T5):**
   - Consulte `core/01-tiers-e-anti-overengineering.md` e escolha o **menor Tier possível**.
   - Liste explicitamente quais ferramentas/frameworks **NÃO** serão adotados agora e qual gatilho numérico futuro justificaria adotá-los.
2. **Esclarecer ambiguidades materiais:**
   - Se requisitos de escopo, segurança, custo, latência ou comportamento observável estiverem ambíguos, faça perguntas objetivas antes de gravar a spec.
3. **Gerar artefatos proporcionais ao Tier** (use `templates/specs/`):
   - **T0 / T1:** 1 `spec.md` enxuto (objetivo, escopo `FAZ`/`NÃO FAZ`, critérios `Given/When/Then`, metas de tamanho/velocidade).
   - **T2 / T3:** `proposal.md` + `spec.md` + `tasks.md` (em ciclos TDD atômicos) + `adr.md` se houver trade-off relevante.
   - **T4 / T5:** conjunto completo + `design.md` (contratos formais, FinOps, latência P50/P95/P99, estratégia de rollback e teste de estresse).
4. **Checklist de validação da spec antes de parar:**
   - Escopo `FAZ` e `NÃO FAZ` explícitos?
   - Toda ferramenta proposta tem justificativa de dor atual?
   - Se houver IA/API paga: existe plano de custo (determinístico primeiro, cache, routing, `max_tokens`, cota) e stub para stress test?
   - Critérios de aceite são testáveis deterministicamente?
   - Tarefas quebradas em fatias pequenas (PR ≤ 400 linhas úteis)?
5. **Protocolo *Goldfish* (Google EGM — T2+):** recomende validar a spec em uma **sessão nova sem contexto** (*Comprehension*, *Antagonistic Review* e *Implementation Readiness*) antes de iniciar código.
6. **Parar e solicitar revisão humana.**

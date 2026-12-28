# 09 — Testes, QA, Documentação de Testes & Pré-Produção

> **Código sem teste é aposta. Deploy direto sem pré-produção é roleta russa.** A confiança das Big Techs para publicar dezenas de vezes por dia vem de uma **pirâmide de testes rápida, determinística e ambientes de pré-produção bem isolados**.

---

## 1. Estratégia & Pirâmide de Testes por Tier (T0 → T5)

| Camada de Teste | Objetivo | T0 | T1 | T2 | T3 | T4 | T5 |
|---|---|---|---|---|---|---|---|
| **Estático** (lint, tipos, links, CSP/SRI) | Pegar erros em < 5s antes de rodar | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Unidade (TDD)** | Regras puras, invariantes, edge cases | (se JS) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Integração Real** (DB/API/fila efêmera) | Validar SQL, migrations, contratos HTTP | — | — | ✅ | ✅ | ✅ | ✅ |
| **Contrato** (OpenAPI / JSON Schema / `schemathesis`) | Garantir que front/clientes não quebrem | — | — | (básico) | ✅ | ✅ | ✅ |
| **E2E + Acessibilidade** (Playwright + `axe-core`) | Validar jornadas reais e WCAG 2.2 AA | ✅ (a11y) | — | (fluxo core) | ✅ | ✅ | ✅ |
| **Segurança / Adversarial** (injeção, IDOR, auth, PII) | Tentar quebrar o próprio sistema | (CSP/SRI) | (gitleaks) | ✅ | ✅ | ✅ | ✅ |
| **Evals de IA** (Golden Set, groundedness, custo) | Evitar regressão silenciosa de prompt/modelo | — | — | — | ✅ | ✅ | ✅ |
| **Performance / Estresse** (`Lighthouse`/`k6`/soak/chaos) | Garantir SLOs sob carga e falha | Lighthouse | Micro-bench | Smoke | Load+Spike | Soak | Chaos |

### Regras de Qualidade dos Testes (Anti-Teste-Falso)
- **Herméticos, determinísticos e estritamente offline:** seed fixa, relógio congelado quando necessário e flags `HF_HUB_OFFLINE=1` / `TRANSFORMERS_OFFLINE=1` no CI para que qualquer download acidental falhe na hora.
- **Smoke check de imports sem dev-deps (T2+):** garanta no CI que importar o app funciona apenas com dependências de produção (pega pacotes vazados de `dev`).
- **Teste de discriminação contra commit pré-fix (gates críticos):** em bugs graves de segurança/triagem, valide que o novo teste realmente **reprova** a versão anterior ao fix — ou automatize em CI rodando testes alterados no `merge-base` sem o diff de `src/` (*lição RxDB `test-without-fix.yml`*; em T4/T5, padrão **Meta *JiTTests*** FSE 2026 gera testes efêmeros contra o diff).
- **IA acelera *throughput*, mas pode piorar estabilidade e *churn*:** **DORA 2025** confirma que a IA amplifica o que já existe (sem testes fortes, piora estabilidade), e **GitClear 2025–2026** mostra queda de refatoração e salto de código duplicado/revisado em 2 semanas — revise duplicação e nunca dispense SAST (modelos maiores não corrigiram os `45%` de falhas da Veracode).
- **Gate BDD / Spec-Driven (T3+):** PR `feat/*` que altera `src/` sem atualizar `specs/` (ou `.feature`) falha no CI (mantém spec viva!).
- **Lighthouse autenticado (T3+):** rode auditoria de performance/a11y também nas telas **logadas com dados sintéticos**, não só na landing page pública.
- **JS vanilla sem bundler (T0–T2):** teste lógica de browser com `node --test` ou `quickjs` em vez de pular testes.
- **E2E Web + Mobile (se houver app):** rode Playwright (Web + Expo Web ou Chromium/WebKit) e `axe-core` no CI.
- **Piso de cobertura (`fail_under` em T3+):** use meta realista (ex.: `80–89%`) só como proteção contra regressão, nunca como métrica de vaidade. **Cobertura global engana:** inspecione **por módulo** arquivos críticos (auth/login, AI gateway, parsers, upload) — ramos nunca atingidos (`missing lines`) costumam denunciar bugs silenciosos ou código morto. Quando uma rota ler `await request.form()` manualmente (anti-OOM pré-body), declare **`openapi_extra={"requestBody": ...}`** — senão `openapi.json` e `schemathesis` ficam cegos no upload (*lição Inquilino Certo*); se o fuzzing pular alguma rota de risco, documente no `plano-de-testes.md`. **Anti-coverage-gaming:** proibido criar teste só para inflar `%` — nomeie a regressão distinta e **nunca** alegue teste manual que o agente não executou (*lição PostHog*).
- **Testes caixa-preta HTTP contra container real (T4/T5 opcional):** em APIs críticas, complemente testes *in-process* com suíte blackbox falando só HTTP contra a imagem real (*lição Infisical*).
- **Teste comportamento, não implementação:** refatorar uma função interna não deve quebrar 20 testes se o resultado observável não mudou.
- **Nunca mocke o que você está testando:** mocke só fronteira externa (e API paga de LLM!).
- **Dados sintéticos sempre:** **jamais** use CPF, fatura, áudio, conversa ou documento real de cliente em testes, fixtures ou prints de PR.
- **Edge cases obrigatórios:** vazio/nulo, limite numérico, Unicode/acentos, duplicidade (idempotência), timeout/erro `429`/`5xx`, usuário sem permissão (401/403).

---

## 2. Documentação de Testes (Sem Burocracia)

Todo projeto **T2+** mantém um [`plano-de-testes.md`](../templates/docs/plano-de-testes.md) vivo (enxuto e objetivo) contendo:
1. **Escopo testado e explicitamente fora do escopo** (risco residual assumido);
2. **Matriz `Requisito / Jornada → Tipo de Teste → Arquivo de Teste → Comando`**;
3. **Critérios objetivos de aprovação** (ex.: 100% verde, 0 vulnerabilidade `HIGH/CRITICAL`, `P95 < 250ms`, WCAG AA sem erro crítico);
4. **Roteiro de validação humana / usabilidade** (quando houver usuários reais —ex.: tarefas observadas, SUS ou taxa de conclusão) + registro honesto do que falhou.

---

## 3. Ambientes de Pré-Produção (Pipeline de Promoção)

A quantidade de ambientes cresce com o risco — **sem criar custos à toa em projetos pequenos**:

- **T0–T1:** `local` → **preview automático por PR** (gratuito no Cloudflare Pages / Netlify / Vercel) → `produção`.
- **T2:** `local` → CI efêmero → `produção` (com backup antes de migration e smoke test pós-deploy).
- **T3:** `local` → `CI efêmero` → **`staging` (espelho enxuto de produção!)** → `produção` (com gate manual / aprovação humana).
- **T4–T5:** `local` → `dev`/preview efêmero por PR → **`staging` (dados sintéticos/mascarados, carga + evals + smoke E2E)** → **`canary` (1–5% do tráfego real com alerta automático)** → `produção` 100%.

### Regras de Ouro de Pré-Produção
- **Paridade de artefato (*Build Once, Promote Many*):** a **mesma imagem Docker** (mesmo `sha-<commit>`) validada em `staging` é a promovida para `produção`. Nunca faça rebuild diferente para prod!
- **Segredos e bancos 100% separados:** `staging` **nunca** compartilha banco, chave de API, bucket S3 ou fila com `produção`.
- **Dados mascarados/sintéticos:** é proibido copiar dump de produção com PII real para `local` ou `staging` sem anonimização rigorosa.
- **Smoke test pós-deploy obrigatório:** todo deploy valida `/health/ready`, **confere o `commit_sha` em `/status`** e executa 1–3 verificações críticas automaticamente — se falhar, rollback imediato.

---

## 4. Checklist de *Release Readiness* (Go / No-Go)

Use [`templates/docs/checklist-release.md`](../templates/docs/checklist-release.md) antes de lançamentos relevantes (T3+):
- [ ] Todos os checks do CI verdes (lint, tipos, testes, segurança, build, a11y, contratos).
- [ ] Evals de IA aprovados no Golden Set (se houve mudança de prompt/modelo/RAG).
- [ ] Teste de performance/estresse proporcional ao Tier executado e dentro do SLO.
- [ ] Migrations testadas (ida **e** compatibilidade *expand-and-contract* / rollback seguro).
- [ ] Kill switch / Feature Flag / plano de rollback em < 5 min confirmados.
- [ ] Alertas, dashboards e logs sem PII funcionando em `staging`.
- [ ] `README.md`, `CHANGELOG.md` e runbooks atualizados.

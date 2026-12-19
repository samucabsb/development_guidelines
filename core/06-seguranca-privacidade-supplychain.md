# 06 — Segurança, Privacidade & Supply Chain

> Estudos recentes mostram que código gerado por IA **sem guia explícito de segurança** falha em checks de AppSec em **~38% das tarefas**. Segurança não é etapa final — é *guardrail* automático desde o T0/T1.

---

## Checklist Proporcional por Tier

- **T0 (Estático):** sem segredos no JS/HTML, **CSP** (*Content-Security-Policy*), **`integrity` (SRI)** em qualquer recurso de CDN externo (ou self-host), `X-Content-Type-Options: nosniff`, `Referrer-Policy`.
- **T1 (Script/CLI):** `.env` fora do Git (`.env.example` sem valores reais), `gitleaks` no `.pre-commit-config.yaml`, validação de paths/inputs externos, lockfile travado.
- **T2 (MVP Web/API):** tudo do T1 + `pip-audit` / `npm audit` no CI, **SQL 100% parametrizado** (zero f-string em query com input de usuário), CORS restrito (nunca `*` com `allow_credentials=True`), container **não-root**.
- **T3–T5 (Produção / Plataforma / Alta Escala):** tudo do T2 + **GitHub Actions pinadas por SHA completo**, `permissions: contents: read` global, `bandit` / `semgrep`, `trivy` (container), fuzzing dinâmico de contrato (ex.: `schemathesis` em T3+), **autenticação robusta**, **hardening de produção** e **defesas específicas de IA**.

---

## Padrões Inegociáveis de AppSec & Hardening

### 1. Supply Chain (Zero Tag Mutável em Produção)
- **GitHub Actions:** sempre pinadas por **SHA completo de 40 caracteres** + comentário de versão (ex.: `uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`).
- **Imagens Docker base & proxies (ex.: Caddy/Nginx):** em T3+, prefira tags *slim*/*distroless* e **digest `@sha256:...`**.
- **Modelos HuggingFace / artefatos externos:** fixe sempre `revision="<commit_sha>"` (evita baixar atualização silenciosa ou pesos duplicados).
- **Exceções de scan documentadas:** todo ignore em `gitleaks`/`trivy`/`pip-audit` deve registrar **ID/CVE, data, justificativa técnica, prazo de revisão e responsável**.

### 2. Containers & Produção
- **Usuário não-root obrigatório** (`USER appuser`, UID ≥ 1000) + `no-new-privileges:true` + `init: true` + `mem_limit`.
- **`HEALTHCHECK`** real apontando para `/health/live` ou `/health/ready`.
- **Desative `/docs`, `/redoc` e `/openapi.json`** fora do ambiente local/dev.
- **Sanitize erros de borda:** nunca exponha stack traces, nomes de tabelas, variáveis internas ou erros crus de validação com eco de input sensível.
- **Rede isolada no Compose:** exponha só o proxy reverso (Caddy/Nginx) com TLS e headers (`HSTS`, `CSP`, `X-Frame-Options: DENY`, `nosniff`); banco/Redis/API ficam em rede interna (`internal: true`).

### 3. Autenticação & Criptografia
- **Hashing de senhas:** **Argon2id** (preferencial) ou **PBKDF2-HMAC-SHA256** (≥ 600.000 iterações) ou **`scrypt`** (`n=16384, r=8, p=1`), com **rehash automático** no login para hashes antigos.
- **Tokens / sessões / reset:** aleatoriedade criptográfica (`secrets.token_urlsafe`), armazenamento apenas do **hash SHA-256** no banco, comparação em tempo constante (`hmac.compare_digest`), cookies `HttpOnly; SameSite=Strict; Secure`.
- **Proibido** credenciais padrão (`admin:admin`, `dev_password`) em templates de produção ou Compose compartilhado.

### 4. Privacidade by Design (LGPD / GDPR)
- **Minimização:** não colete nem persista o que não é estritamente necessário. Se o fluxo é sensível (saúde, violência, finanças, voz), processe **em memória** e não grave áudio/documento bruto.
- **Zero PII em logs:** use `--no-access-log` no Uvicorn quando URLs podem carregar contexto sensível; mascare e-mail, CPF, telefone, endereço e tokens antes de logar ou enviar a tracing (Langfuse/OTel).
- **Pre-commit anti-vazamento de dados reais:** bloqueie commit de PDFs/imagens/planilhas reais fora de `dados/sinteticos/` ou `docs/assets/` (padrão *Fatura Aberta*).
- **Telemetria externa de IA travada por padrão:** em domínios altamente sensíveis, desative LangSmith/tracing externo **no código** (`enabled=False`) até aprovação explícita.

### 5. Segurança Específica para IA & Agentes (T3+)
- **Fail-Closed LLM Policy:** fora de `local`, a aplicação não inicia se enviar dados para LLM/STT externo sem confirmação explícita de termos/ZDR (*Zero Data Retention*).
- **Defesa contra Prompt Injection (texto e imagem/OCR):**
  - Trate todo documento, PDF, site recuperado e OCR como **dado não confiável**, nunca como instrução.
  - Valide saídas com schema estrito e **nunca** execute ações destrutivas (pagamento, SQL, escrita em arquivo, envio de e-mail) sem camada determinística de permissão + *Human-in-the-Loop*.
  - Mantenha suíte dedicada de testes de injeção e vazamento de PII (`tests/security/`).
- **Zero Data Retention & Filtro de Licenças:** use provedores/endpoints com política ZDR para código/dados privados; atenção a licenças copyleft restritivas (GPL/AGPL) em código gerado.

# 06 — Cibersegurança, Prevenção de Ataques, Privacidade & Supply Chain

> Estudos recentes mostram que código gerado por IA **sem guia explícito de segurança** falha em checks de AppSec em **~38% das tarefas**. Quanto maior o Tier, maior a superfície de ataque — segurança escala **junto** com o projeto.

---

## 1. Matriz de Segurança & Prevenção de Ataques (T0 → T5)

| Tier | Controles Obrigatórios | Ameaças Principais Cobertas |
|---|---|---|
| **T0** | CSP, `integrity` (SRI) em CDNs (ou self-host), `nosniff`, `Referrer-Policy`, zero segredos no front | XSS via script/CDN comprometido, vazamento de chave pública |
| **T1** | `.env` fora do Git, `gitleaks` no pre-commit, lockfile travado, validação de paths/inputs | Vazamento de token, *path traversal*, *command injection* |
| **T2** | Tudo do T1 + `pip-audit`/`npm audit`, SQL 100% parametrizado, CORS restrito, container non-root, rate limit básico | SQLi, CSRF/CORS indevido, CVEs conhecidos, força bruta |
| **T3** | Tudo do T2 + **Actions/imagens/modelos SHA-pinned**, `bandit`/`semgrep`, `trivy`, auth forte (Argon2id/PBKDF2 600k), `/docs` fechado em prod, **OWASP LLM + Fail-Closed**, `SECURITY.md`, testes adversariais | IDOR/Broken Access Control, Prompt Injection, vazamento de PII, *Denial of Wallet* (ataque de custo!), supply chain |
| **T4** | Tudo do T3 + **Threat Modeling leve (STRIDE)** por feature crítica, `schemathesis`/fuzzing, **gestão de segredos dedicada** (Vault/Secret Manager), WAF/DDoS protection, testes periódicos de invasão | SSRF, abuso distribuído, escalada de privilégio, envenenamento de corpus/RAG |
| **T5** | Tudo do T4 + **Red Team contínuo / Bug Bounty**, mTLS/Zero Trust entre serviços, rotação automática de chaves, SIEM, SOC/alertas de intrusão, compliance formal (SOC2/ISO 27001/LGPD) | Ameaças persistentes, movimento lateral, comprometimento de runtime |

---

## 2. Prevenção de Ataques — OWASP Web/API (Essencial)

- **Broken Access Control / IDOR:** toda rota autenticada valida **ownership/permissão no servidor** (nunca confie em `user_id` vindo do body ou da URL!). Negue por padrão (*default deny*).
- **Injection (SQL / Command / Template):** queries 100% parametrizadas; **proibido** `shell=True`, `eval`, `exec` e `f-string` em SQL.
- **XSS / HTML Injection:** escape automático no front, **zero** `dangerouslySetInnerHTML`/`innerHTML` com dado não sanitizado, `CSP` restritivo.
- **SSRF:** em qualquer feature que busca URL externa, bloqueie IPs privados/loopback/metadata de nuvem (`169.254.169.254`, `127.0.0.1`, `10.0.0.0/8`).
- **Rate Limit & Anti-Abuso:** limite por IP e por usuário/API key em login, reset de senha, upload e **toda rota cara (IA/OCR/STT)**.
- **Upload seguro:** valide extensão + **magic bytes**, limite tamanho máximo, processe em sandbox/memória com timeout e **nunca** execute arquivo enviado.

---

## 3. Prevenção de Ataques em IA — OWASP Top 10 for LLM

| Ataque / Risco | Defesa Prática no Sistema |
|---|---|
| **Prompt Injection Direto** | Delimitadores claros, system prompt imutável, validação determinística de saída, testes adversariais em `tests/security/` |
| **Prompt Injection Indireto (RAG / PDF / Foto / Web)** | Tratar todo conteúdo recuperado/OCR como **dado não confiável**; sanitizar texto extraído; nunca concatenar instruções |
| **Insecure Output Handling** | Validar JSON/schema (Pydantic/Zod); nunca renderizar HTML/SQL/shell gerado por LLM sem sanitização e allowlist |
| **Excessive Agency (Agente perigoso)** | Menor privilégio em *tools*; ações destrutivas (deletar, pagar, enviar e-mail, SQL de escrita) exigem camada determinística + **Human-in-the-Loop** |
| **Sensitive Info Disclosure (PII / System Prompt)** | Redaction/mascaramento antes de sair para provedor externo; zero PII em logs/traces; *fail-closed* sem confirmação ZDR |
| **Denial of Wallet (Ataque de Custo!)** | Rate limit + `max_input_tokens`/`max_output_tokens` + cotas diárias por usuário/global + *circuit breaker* financeiro |
| **Supply Chain / Model Poisoning** | Fixar `revision="<commit_sha>"` de modelos HuggingFace, verificar hash SHA-256 de datasets/manifests |

---

## 4. Supply Chain & Hardening de Infraestrutura

- **GitHub Actions:** pinadas por **SHA completo de 40 caracteres** + comentário de versão; `permissions: contents: read` global.
- **Containers:** usuário não-root (`UID ≥ 1000`), `no-new-privileges:true`, `init: true`, `mem_limit`, `HEALTHCHECK` real, imagens base *slim*/*distroless* (e digest `@sha256:` em T3+).
- **Borda de rede:** `/docs`, `/redoc` e `/openapi.json` desabilitados fora de dev; CORS explícito (nunca `*` com credenciais); headers `HSTS`, `X-Frame-Options: DENY`, `nosniff`; banco/Redis em rede interna (`internal: true`).
- **Exceções de scan documentadas:** todo ignore em `gitleaks`/`trivy`/`pip-audit` exige **ID/CVE, data, justificativa técnica, prazo de revisão e dono**.

---

## 5. Autenticação, Privacidade (LGPD) & Resposta a Incidentes

- **Senhas:** **Argon2id** (preferencial), **PBKDF2-HMAC-SHA256** (≥ 600.000 iterações) ou **`scrypt`** (`n=16384, r=8, p=1`), com **rehash automático** no login para formatos antigos.
- **Tokens & Sessões:** `secrets.token_urlsafe`, salvar só o **hash SHA-256** no banco, comparação `hmac.compare_digest`, cookies `HttpOnly; SameSite=Strict; Secure`.
- **LGPD / Privacidade by Design:** minimização de dados, processamento em memória para casos sensíveis (saúde, voz, violência, documentos), `--no-access-log` quando query strings tiverem contexto sensível, hook de pre-commit bloqueando PDFs/fotos reais.
- **Threat Modeling leve (STRIDE — T3+):** antes de lançar auth, pagamento ou agente com ferramentas, pergunte em 10 minutos: *Spoofing? Tampering? Repudiation? Info Disclosure? DoS/Wallet? Elevation of Privilege?*
- **Resposta a Incidentes:** mantenha [`SECURITY.md`](../templates/SECURITY.md.template) (como reportar vulnerabilidade + SLA), runbook de **rotação imediata de segredos** e fluxo claro para conter, remediar, comunicar e fazer *post-mortem*.

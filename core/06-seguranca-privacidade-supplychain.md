# 06 — Cibersegurança, Prevenção de Ataques, Privacidade & Supply Chain

> Estudos empíricos (Veracode 2025–2026) mostram que código gerado por IA **sem guia explícito de segurança** introduz vulnerabilidades em **~45% das tarefas** — e **modelos maiores/mais novos não corrigiram isso sozinhos**. Quanto maior o Tier, maior a superfície de ataque — segurança escala **junto** com o projeto.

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

- **Broken Access Control / IDOR:** toda rota autenticada valida **ownership/permissão no servidor** (nunca confie em `user_id` vindo do body ou da URL!). Negue por padrão (*default deny*). Em frameworks com layouts compartilhados (ex.: Next.js), faça a checagem de permissão na **página/endpoint (`page.tsx`/handler), nunca só no `layout.tsx`** (*lição Cal.com*).
- **Injection (SQL / Command / Template) & ReDoS:** queries 100% parametrizadas; **proibido** `shell=True`, `eval`, `exec` e `f-string` em SQL. Em parsers/rotas expostas, evite regex com backtracking catastrófico (use `RE2` ou limites rígidos de input — *lição Infisical*).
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

- **GitHub Actions:** pinadas por **SHA completo de 40 caracteres** + comentário de versão (nunca `@main` flutuante!); `permissions: contents: read` global.
- **Deploy keyless via OIDC (T3+):** prefira autenticação OIDC (Azure/GCP/AWS) em vez de salvar *secrets* de nuvem de longa duração no GitHub. Quando precisar gravar token via CLI (especialmente no Windows/PowerShell 5.1), **evite pipe por stdin** (pode injetar BOM/CRLF) — use `gh secret set --body <token>` e valide o token contra a API real antes de confiar no secret (*lição Inquilino Certo*).
- **Deploy seguro em VM própria (se não usar PaaS/OIDC):** prefira **Tailscale efêmero (`tag:ci`) + SSH *forced command*** restrito a verbos fixos (`implantar | reverter | listar`), evitando porta 22 exposta na internet ou shell irrestrito (*lição Sophia C1*).
- **Trava externa de runner self-hosted (repo público):** se usar runner próprio para deploy, proteja com hook `ACTIONS_RUNNER_HOOK_JOB_STARTED` **fora do repositório** recusando qualquer job que não seja o workflow oficial na branch protegida (anti-RCE via PR de fork).
- **Bots/agentes de IA em CI (`pull_request_target` / CLI):** **nunca** exponha secrets a forks sem gate prévio de usuário/time/label confiável, **`permissions: {}`** no job de triagem e token efêmero de GitHub App (*lição Temporal*); em agentes CLI, isole com `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` + `bubblewrap`/`socat` e passe `github_token` *read-only* para o OIDC não emitir token de escrita (*lição Phoenix*).
- **Dependências estáveis em produção (PEP 440):** proíba sufixos pré-release (`aN`, `bN`, `rcN`, `.devN`) nas dependências de produção do `pyproject.toml` (*lição Phoenix*).
- **Anti-*Slopsquatting* (pacotes alucinados pela IA):** modelos inventam **`5,2%` (comerciais) a `21,7%` (OSS)** de nomes de pacotes (`USENIX Security 2025`), e atacantes já registram nomes recorrentes com malware. Mantenha `pip/npm install` sob aprovação humana/allowlist, instale **sempre** via lockfile travado no CI (`uv sync --frozen`, `npm ci`) e verifique existência/idade/mantenedor antes de aceitar nova dependência.
- **Digest-pinning de scanners e imagens base:** prefira rodar scanners críticos (ex.: Trivy) via imagem **pinada por `@sha256:...`** em vez de action com tag mutável, e sempre mantenha **exit-code bloqueante** para `CRITICAL` com fix.
- **Verificação de checksum de modelos/artefatos:** se um Dockerfile baixar `.joblib`/`.onnx`/`.gguf` de release, **valide obrigatoriamente o arquivo `.sha256`** no build (nunca só publique o checksum sem conferi-lo!).
- **Containers:** usuário não-root (`UID ≥ 1000`), `no-new-privileges:true`, `init: true`, `mem_limit`, `HEALTHCHECK` real, imagens base *slim*/*distroless* (e `.dockerignore` excluindo `eval/`, `tests/`, `docs/` e PDFs brutos!).
- **Isolamento de OCR/multimodal & anti-OOM:** processe PDFs/imagens não confiáveis em container **air-gapped (`--network none`)** com `BoundedSemaphore` adquirido **antes** de ler o body da requisição (retornando `503 Retry-After` sob saturação).
- **Borda de rede:** `/docs`, `/redoc` e `/openapi.json` desabilitados fora de dev; CORS explícito (nunca `*` com credenciais); headers `HSTS`, `X-Frame-Options: DENY`, `nosniff`; banco/Redis em rede interna (`internal: true`). Para testar microfone/PWA (`getUserMedia`) no celular na LAN, use **Caddy HTTPS com CA local**.
- **Gate de segurança do site estático / Docs:** bloqueie publicação acidental de `.csv`, `.env`, `.key`, `.pem`, `.pkl`, `.joblib`, `.zip` ou pastas internas no workflow do site/docs.
- **Exceções de scan documentadas:** todo ignore em `gitleaks`/`trivy`/`pip-audit` exige **ID/CVE, data, justificativa técnica, prazo de revisão e dono**.

---

## 5. Autenticação, Privacidade (LGPD) & Resposta a Incidentes

- **Senhas & 2FA:** **Argon2id** (preferencial), **PBKDF2-HMAC-SHA256** (≥ 600.000 iterações) ou **`scrypt`** (`n=16384, r=8, p=1`), com **rehash automático** no login para formatos antigos; adicione **2FA/MFA (TOTP)** para contas admin ou ações críticas em T3+.
- **Tokens & Sessões:** `secrets.token_urlsafe`, salvar só o **hash SHA-256** no banco, comparação `hmac.compare_digest`, cookies `HttpOnly; SameSite=Strict; Secure`.
- **LGPD / Privacidade by Design & RIPD:**
  - Minimização de dados, processamento em memória para casos sensíveis (saúde, voz, violência, documentos), `--no-access-log` quando query strings tiverem contexto sensível e hook de pre-commit bloqueando PDFs/fotos reais fora de pastas sintéticas.
  - Em projetos T3+ com dados sensíveis, mantenha um **RIPD** (*Relatório de Impacto à Proteção de Dados*) atualizado com o runtime real.
  - **Stripper de metadados EXIF/GPS/XMP** (em nível de bytes, sem abrir superfície de `PIL`/`libvips`) antes de enviar foto do usuário a modelos de visão.
  - **Logger por allowlist** protegendo IDs opacos (`X-Request-ID`/UUID) para que regex de telefone/CEP não corrompam a correlação.
  - **Privacidade antes dos portões no Langfuse:** proíba auto-callback que envia mensagem crua antes da triagem de risco; abra o span raiz **sem** o texto do usuário.
  - **Stealth naming (apps de risco social):** avalie domínio/URL neutra para não expor o propósito sensível no histórico do navegador da vítima.
- **Threat Modeling leve (STRIDE — T3+):** antes de lançar auth, pagamento ou agente com ferramentas, pergunte em 10 minutos: *Spoofing? Tampering? Repudiation? Info Disclosure? DoS/Wallet? Elevation of Privilege?*
- **Resposta a Incidentes:** mantenha [`SECURITY.md`](../templates/SECURITY.md.template) (como reportar vulnerabilidade + SLA), runbook de **rotação imediata de segredos** e fluxo claro para conter, remediar, comunicar e fazer *post-mortem*.

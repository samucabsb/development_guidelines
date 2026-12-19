# Spec: `<capacidade>`

## Requisitos Funcionais & Critérios de Aceite

### RF-01 — `<título curto>`
- **Dado** `<contexto inicial>`
- **Quando** `<ação ou entrada>`
- **Então** `<resultado verificável e determinístico>`

### Casos de Borda & Falha (Obrigatórios)
- **Entrada vazia / inválida:** `<comportamento esperado>`
- **Dependência externa lenta / indisponível / timeout:** `<fallback ou erro seguro>`
- **Autorização / privacidade / injeção:** `<comportamento esperado>`

## Requisitos Não-Funcionais
- **Performance / Latência:** `P95 < <X>ms` (ou LCP `< 2,5s` para T0)
- **Custo (se IA/API):** `max_tokens = <N>`, cache/routing aplicável?
- **Segurança & LGPD:** dados sensíveis envolvidos? retenção?
- **Acessibilidade (se UI):** `WCAG 2.2 AA`

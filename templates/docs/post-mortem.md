# Post-Mortem: `<Título Curto do Incidente>`

> **Cultura *Blameless*:** o foco é corrigir **sistemas e guardrails**, nunca culpar pessoas.

- **Data / Duração:** `AAAA-MM-DD HH:MM–HH:MM UTC`
- **Severidade:** `SEV-1` | `SEV-2` | `SEV-3`
- **Impacto real:** `<usuários afetados, erros %, custo extra, dados afetados>`

## 1. Linha do Tempo (resumo)
- `HH:MM` — `<evento / detecção>`
- `HH:MM` — `<mitigação / rollback>`
- `HH:MM` — `<estabilização confirmada>`

## 2. Causa Raiz
Qual falha técnica ou de processo permitiu o incidente?

## 3. Por Que Nossos Guardrails Não Pegaram?
(Ex.: faltou alerta de latência, teste de carga não simulou `429`, migration quebrou código antigo.)

## 4. Ações Preventivas
| Ação | Tipo (`Código`/`Teste`/`Alerta`/`Doc`) | Dono | Prazo |
|---|---|---|---|
| `<ação concreta>` | `<tipo>` | `<nome>` | `<AAAA-MM-DD>` |

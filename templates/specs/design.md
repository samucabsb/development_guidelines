# Design Técnico: `<nome-da-mudanca>`

*(Obrigatório para T3–T5; opcional para T0–T2.)*

## 1. Contratos & Interfaces (Schema-First)
Descreva DTOs de entrada/saída, schemas (Pydantic/Zod/OpenAPI), códigos de erro e invariantes de domínio.

## 2. Arquitetura & Fluxo
Inclua diagrama Mermaid curto se houver ≥ 3 componentes envolvidos.

## 3. Alternativas Descartadas
- **Opção B:** por que não foi escolhida (complexidade, custo, latência, manutenção).

## 4. Plano de Performance, Rollback & Observabilidade
- **Logs/métricas adicionadas:** (sem PII)
- **Teste de carga/estresse (com stub se IA):** perfil `smoke`/`load`/`spike`/`soak`
- **Rollback seguro:** como desfazer em < 5 minutos se algo quebrar em produção.

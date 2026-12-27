---
paths:
  - "**/*.{ts,tsx}"
---
# TypeScript
O que o projeto já usa vence estas regras.

- Aspas duplas em strings.
- Objetos e props com `type`, não `interface` (salvo quando o projeto adotar `interface`).
- Sem `any`, sem `!` (non-null) e sem `eslint-disable` ou `@ts-ignore`. Corrija o tipo.
- Sem `enum`: use união de literais ou objeto `as const`.
- Exporte com `export function` nomeada. `export default` só onde o framework exige (ex.: arquivo de rota).
- Função utilitária tem tipo de retorno explícito. Componente dispensa.
- Importe outra feature só pelo `index.ts` dela: `@/features/x`, nunca `@/features/x/...`.
- Promise sem `await` leva `void`: `void load();`.
- Dê sufixo de camada aos tipos para localizar sem abrir o import:
  - `...Record` para forma persistida ou de domínio (IndexedDB, UI).
  - `...Schema` para contrato de rede em `snake_case`, espelhando o schema Pydantic correspondente do backend (quando o projeto usar Zod para validar, sinalize a convenção antes de misturar nomes).
  - Mappers no formato `xToSchema` / `xFromSchema`. Evite nomes soltos como `Dto`, `Payload` ou `Response` sem contexto.
  - Mantenha nomes sem sufixo livres quando um SDK já exportar tipos homônimos.
- Nunca leia `import.meta.env` ou `process.env` fora de `src/config/env.ts` (ou equivalente). Centralize todas as variáveis lá e importe como `import { env } from "@/config/env"`.

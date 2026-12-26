---
paths:
  - "**/*.{ts,tsx}"
---
# TypeScript
O que o projeto já usa vence estas regras.

- Objetos e props com `type`, não `interface`.
- Sem `any`, sem `!` (non-null) e sem `eslint-disable` ou `@ts-ignore`. Corrija o tipo.
- Sem `enum`: use união de literais ou objeto `as const`.
- Exporte com `export function` nomeada. `export default` só onde o framework exige (ex.: arquivo de rota).
- Função utilitária tem tipo de retorno explícito. Componente dispensa.
- Importe outra feature só pelo `index.ts` dela: `@/features/x`, nunca `@/features/x/...`.
- Promise sem `await` leva `void`: `void load();`.

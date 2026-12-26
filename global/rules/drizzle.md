---
paths:
  - "**/db/**/*.ts"
  - "**/schema/**/*.ts"
  - "**/*.repository.ts"
  - "drizzle/**"
  - "drizzle.config.ts"
---
# Drizzle e PostgreSQL
Só vale se o `package.json` tiver `drizzle-orm`. O que o projeto já usa vence estas regras.

## Schema
- Tabela no plural. `camelCase` no TypeScript e `snake_case` no banco: `createdAt: timestamp("created_at", ...)`.
- `id` serial é interno; para fora vai o `publicId` (uuidv7), único.
- `createdAt` e `updatedAt` vêm do helper `timestamps`, com `withTimezone: true`. Use `$onUpdate(() => new Date())` no `updatedAt`, senão ele nunca muda.
- Dinheiro em `numeric`, nunca `real`. O Drizzle devolve `numeric` como string: não some sem converter.
- Toda chave estrangeira define `onDelete`. O Postgres não cria índice nela: crie se for filtrar ou juntar por ela.
- Tipos por `$inferSelect` e `$inferInsert`, não escritos à mão.

## Queries
- Só o repository importa tabelas e monta query.
- Escritas que dependem uma da outra ficam em `db.transaction`, usando o `tx` em todas elas.
- Selecione só as colunas necessárias. Senha só na query de autenticação.
- Sem query dentro de loop: use join, `with` ou `inArray`.
- SQL manual só com o template `sql` parametrizado, nunca com string concatenada.

## Migrations
- Mude o schema, rode `drizzle-kit generate`, leia o SQL gerado e só então `migrate`.
- Não edite migration já aplicada nem mexa em `drizzle/meta`. Corrija com uma nova.
- Avise antes de qualquer migration que apague ou renomeie coluna, tabela ou enum.

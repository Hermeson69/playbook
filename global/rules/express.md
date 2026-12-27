---
paths:
  - "**/*.{controller,service,repository,routes,route,schema,model,middleware,interface,provider}.ts"
  - "src/server.ts"
  - "src/app.ts"
  - "src/{config,core,db,infra,routes,middlewares}/**/*.ts"
---
# Express
Só vale se o `package.json` tiver `express`. O que o projeto já usa vence estas regras.

## Layout de referência
Espelha a arquitetura em camadas do backend FastAPI (use o que o projeto já adota quando existir):
- `src/app.ts` (`express()`, middlewares, rotas, error handler) e `src/server.ts` (migrations/startup e `listen`).
- `src/core/` (`settings.ts`, `errors.ts`, `messages/`) ou `src/shared/`.
- `src/db/` (conexão/pool e migrations).
- `src/modules/<nome>/` (`<nome>.routes.ts`, `.controller.ts`, `.service.ts`, `.repository.ts`, `.schema.ts`, `.model.ts`) ou pastas por camada (`repositories/`, `services/`, `controllers/`, `routes/`).
- `src/middlewares/` (`auth.ts`, `api-key.ts`, `logger.ts`, `error-handler.ts`), `src/infra/` e `src/types/`.
- Prefira path alias `@/*` em vez de imports relativos longos.

## Camadas e injeção
- Controller só lê a requisição e responde. Regra de negócio no service. Só o repository fala com o banco.
- Dependências entram pelo construtor e são montadas no arquivo de rotas.
- Serviço externo (e-mail, storage) fica em `src/infra/`, atrás de uma interface.
- Classe em `PascalCase`: `AuthService`.

## Rotas, validação e erros
- Toda entrada (`body`, `params`, `query`) passa pelo middleware de validação com schema Zod antes do controller.
- Tipos saem do schema com `z.infer`. Não escreva o tipo à mão.
- Valide também a saída com o schema de resposta. Nunca devolva a senha nem o hash.
- Express 5: `req.query` é um getter recalculado a cada acesso. Guarde a query validada em `res.locals`; gravar em `req.query` se perde.
- Express 5 encaminha sozinho a promise rejeitada. Não precisa de `try/catch` só para chamar `next(error)`.
- Status: 201 só quando cria um recurso; login e consulta respondem 200; `DELETE` responde 204 sem corpo.
- Rota nova vai com a documentação `@swagger` / OpenAPI.
- Erro de negócio é lançado com código estável (`EMAIL_ALREADY_IN_USE`), com status e mensagem no mapa de erros. Error handler como último middleware monta `{ error: { code, message } }` (ou o envelope padrão do projeto). Erro 500 não expõe detalhe em produção.
- Variável de ambiente só pelo `env` validado com Zod, nunca `process.env` solto.
- Log com `pino`, não `console.log`. Nunca registre senha, token ou dado pessoal.
- Estado que precisa sobreviver a restart (reset de senha, sessão) vai para o banco ou cache, não para um `Map` em memória.
- Para PWA com notificações em tempo real, considere duplo canal: Web Push (app fechado) + SSE (aba aberta com heartbeat `: ping\n\n` e reconexão automática).

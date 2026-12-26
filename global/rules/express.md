---
paths:
  - "**/*.{controller,service,repository,routes,route,schema,model,middleware,interface,provider}.ts"
  - "src/server.ts"
  - "src/{config,infra,routes}/**/*.ts"
---
# Express
Só vale se o `package.json` tiver `express`. O que o projeto já usa vence estas regras.

## Camadas
- Um módulo por domínio em `src/modules/<nome>/`: `<nome>.routes.ts`, `.controller.ts`, `.service.ts`, `.repository.ts`, `.schema.ts`, `.model.ts`.
- Controller só lê a requisição e responde. Regra de negócio no service. Só o repository fala com o banco.
- Dependências entram pelo construtor e são montadas no arquivo de rotas.
- Serviço externo (e-mail, storage) fica em `src/infra/`, atrás de uma interface.
- Classe em `PascalCase`: `AuthService`.

## Rotas e validação
- Toda entrada (`body`, `params`, `query`) passa pelo middleware de validação com schema Zod antes do controller.
- Tipos saem do schema com `z.infer`. Não escreva o tipo à mão.
- Valide também a saída com o schema de resposta. Nunca devolva a senha nem o hash.
- Express 5: `req.query` é um getter recalculado a cada acesso. Guarde a query validada em `res.locals`; gravar em `req.query` se perde.
- Status: 201 só quando cria um recurso; login e consulta respondem 200.
- Rota nova vai com a documentação `@swagger`.

## Erros e config
- Erro de negócio é lançado com um código (`EMAIL_ALREADY_IN_USE`), com status e mensagem no mapa de erros. Só o handler central monta a resposta.
- Express 5 encaminha sozinho a promise rejeitada. Não precisa de `try/catch` só para chamar `next(error)`.
- Resposta de erro sempre `{ error: { code, message } }`. Erro 500 não expõe detalhe em produção.
- Variável de ambiente só pelo `env` validado com Zod, nunca `process.env` solto.
- Log com `pino`, não `console.log`. Nunca registre senha, token ou dado pessoal.
- Estado que precisa sobreviver a restart (reset de senha, sessão) vai para o banco ou cache, não para um `Map` em memória.

---
paths:
  - "**/*.{controller,service,repository,routes,route,schema,model,middleware,interface,provider}.ts"
  - "src/server.ts"
  - "src/app.ts"
  - "src/{config,core,db,infra,routes,middlewares}/**/*.ts"
---
# Express
Só vale se o `package.json` tiver `express`. O que o projeto já usa vence estas regras. Tipos e exports seguem a regra `typescript`.

## Ferramentas e tipagem
- Use o gerenciador do lockfile que existe (`npm ci`, `pnpm install`). Não misture dois.
- Tipos de entrada e saída saem do schema Zod com `z.infer`. Não escreva o tipo à mão nem use `as` para calar o compilador.
- Dado de fora (`body`, `params`, `query`, webhook, API de terceiro) é `unknown` até passar pelo schema.
- Dado do usuário autenticado em `req` ou `res.locals` tem tipo declarado em `src/types/`, nunca `any`.
- Sem wrapper pass-through (função que só repassa argumentos), salvo fronteira de abstração intencional.
- Código em inglês (identificadores, arquivos, migrations, branches e testes). Mensagem ao usuário em PT-BR.

## Estilo e organização
- `src/app.ts` monta o `express()` (middlewares, rotas e error handler por último); `src/server.ts` só inicia e encerra. Assim o teste importa o `app` sem abrir porta.
- `src/modules/<nome>/<nome>.{routes,controller,service,repository,schema,model}.ts`, ou pastas por camada se o projeto já usar. Uma classe por arquivo, em `PascalCase`: `AuthService`.
- Controller só lê a requisição e responde. Regra de negócio no service. Só o repository fala com o banco.
- Dependências entram pelo construtor e são montadas no arquivo de rotas. Serviço externo (e-mail, storage) fica em `src/infra/`, atrás de uma interface.
- Constante pública em `src/core/constants/<domínio>.ts`; função pura reutilizada em `src/utils/<tema>.ts`. Nada de número ou texto mágico na rota.
- TSDoc curto em service, repository e utilitário: uma linha de resumo e só o que não é óbvio. O porquê vai no TSDoc, não em comentário solto no código.
- Nenhum arquivo passa de 1000 linhas. Divida por responsabilidade.
- Path alias `@/*` em vez de import relativo longo.

## Rotas e contrato
- Toda entrada passa pelo middleware de validação com Zod antes do controller. Valide também a saída com o schema de resposta: nunca devolva senha nem hash.
- Express 5: `req.query` é um getter recalculado a cada acesso. Guarde a query validada em `res.locals`; gravar em `req.query` se perde.
- Status: `201` só quando cria; login e consulta, `200`; `DELETE`, `204` sem corpo; lista vazia, `200` com `[]`; recurso de outro dono, `404`.
- Rota nova vai com a documentação `@swagger` / OpenAPI.

## Tempo, erros, async e logs
- Data em UTC no banco (`timestamptz`) e em ISO 8601 na API. "Hoje" e prazo de negócio saem do fuso do usuário, nunca do fuso do servidor.
- Erro de negócio é lançado com código estável (`EMAIL_ALREADY_IN_USE`), com status e mensagem no mapa de erros. Só o error handler monta `{ error: { code, message } }`. Erro 500 não expõe detalhe.
- Não engula exceção: sem `catch` vazio. Ao trocar o erro, preserve a causa com `new Error("CODIGO", { cause: error })`.
- Express 5 encaminha sozinho a promise rejeitada. Não use `try/catch` só para chamar `next(error)`.
- Nada bloqueante na requisição: sem `fs.*Sync`, `hashSync` ou laço pesado. Chamadas independentes vão em `Promise.all`.
- Chamada a serviço externo tem timeout: `fetch(url, { signal: AbortSignal.timeout(5000) })`.
- No `SIGTERM`, pare de aceitar conexão, espere as abertas e feche o pool do banco.
- Estado que precisa sobreviver a restart (sessão, reset de senha) vai para o banco ou cache, não para um `Map`.
- Variável de ambiente só pelo `env` validado com Zod, nunca `process.env` solto.
- Log com `pino` e campos estruturados, nunca `console.log`. Nunca registre senha, token, dado pessoal ou conteúdo do usuário, nem em debug.
- Confira com `npx tsc --noEmit`, o lint do projeto e só os testes dos arquivos alterados.

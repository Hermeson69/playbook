---
name: api-endpoint
description: Use quando for criar endpoint, rota ou módulo novo em API Express ou FastAPI (organizada por camada ou em src/modules). Pedidos como "cria o endpoint de X", "faz o CRUD de produtos", "módulo de pedidos na API", "rota para listar Y". Não use para corrigir bug em endpoint existente nem para mudar só o banco.
---
# Endpoint ou módulo novo na API

`router -> controller -> service -> repository`, cada camada só chama a seguinte. Antes de escrever, leia inteiro um contexto ou módulo vizinho e copie a forma dele, inclusive o estilo dos nomes.

Veja no fim a parte da stack do projeto: Express ou FastAPI.

## Passos

1. **Acesso.** Defina se é público, autenticado, de papel específico (guard) ou restrito por vínculo/dono. Confira se o login atual **emite** esse papel no token; se não emite, a rota nega todo mundo: avise.
2. **Schemas** de entrada e de saída. A saída não tem `id` interno, senha, hash nem dados pessoais desnecessários. Use `extra="forbid"` em input sensível. Só entram campos e restrições que o pedido ou o projeto já trazem; o que você supôs vai no resumo.
3. **Tabela**, se precisar. A migration é **gerada pela ferramenta**, nunca escrita à mão. Se não puder rodar o comando, deixe sem migration e diga qual comando falta.
4. **Model, repository, service, controller, router**, nessa ordem, registrando as fábricas em `api/dependencies/` (FastAPI) ou no arquivo de rotas (Express).
5. **Erros:** cada caso novo vira exceção de domínio com `code` estável e status no mapa/handler de erros.
6. **Registro e documentação:** inclua o router sob `/api` (uma vez no agregador) e documente `summary`, `responses` de erro e schemas no OpenAPI/Swagger.
7. **Testes** cobrindo todas as camadas afetadas e os casos abaixo. Sem ferramenta de teste no projeto, não instale: diga no resumo e proponha uma.

## Casos a cobrir

| Caso | Espera |
|---|---|
| Sucesso (leitura / criação / remoção) | `200`, `201` ao criar, `204` sem corpo no `DELETE` |
| Listagem vazia | `200` com lista vazia `[]` (nunca `404`) |
| Entrada inválida | `400` no Express, `422` no FastAPI |
| Sem token / sem papel | `401` / `403` |
| Sem vínculo ou recurso inexistente | `404` com código próprio (evita vazar existência) |
| Conflito ou duplicidade | `409` com código próprio, tratado também em concorrência |

## Listagem

- Paginação no banco (`OFFSET/LIMIT` na rota; `id > after` em lote de worker).
- `page` começa em 1; tamanho padrão 20 e máximo 100, validados no schema.
- Ordem fixa com desempate: `created_at desc, id desc` (ou `createdAt desc, id desc`).
- Resposta traz itens, `page`, tamanho, total e total de páginas em classe concreta (`XPageSchema`). Se a API já lista algo, siga o mesmo formato.

## Conferir

Rode os testes das camadas afetadas, lint e checagem de tipos (`strict` se configurado), e chame a rota de verdade se o banco local estiver no ar. No resumo, diga o que não rodou.

## Express + Drizzle + Zod

```
src/modules/<nome>/<nome>.{routes,controller,service,repository,schema}.ts
src/db/schema.ts            tabela
src/routes/v1.route.ts      registro do router
src/shared/helpers/         mapa de erros
```

```ts
const repository = new ProductsRepository(db);
const service = new ProductsService(repository);
const controller = new ProductsController(service);

productsRoutes.post(
  "/products",
  AuthMiddleware,
  AdminMiddleware,
  validationMiddleware(CreateProductSchema),
  controller.create.bind(controller),
);
```

- Ordem na rota: autenticação, permissão, validação, controller.
- Query validada: leia de `res.locals`, não de `req.query` (no Express 5 a gravação se perde).
- `DELETE` responde `204` sem corpo.
- Erro de negócio: `throw new Error("CODIGO")`, com o código no mapa.
- Dinheiro: string decimal ou centavos inteiros. `z.number().multipleOf(0.01)` recusa valores válidos por arredondamento.
- Campo único: trate o erro `23505` do Postgres, não só a consulta prévia.
- Migration: `npm run migrate-new`. Leia o SQL antes do `migrate-up`.
- Tipos: `npx tsc --noEmit`.

## FastAPI + SQLAlchemy 2.0 async + Alembic

Prefira o layout que o repositório já usa. Para projetos novos no padrão por camadas (`src/` ou `app/`):

```
src/
├── api/
│   ├── dependencies/           resources.py, auth.py, permissions.py, repositories.py, services.py, controllers.py, tasks.py
│   └── routers/<contexto>/     uma rota/recurso por arquivo, re-exportado no __init__.py
├── controllers/<contexto>/     uma classe Controller por arquivo
├── services/<contexto>/        uma classe Service por arquivo
├── repositories/<contexto>/    uma classe Repository por arquivo (com map_to_response)
├── schemas/<contexto>/         XCreateSchema, XResponseSchema, XFilterSchema, XPageSchema
├── db/
│   ├── configs/                nomes de tabela e predicados de índice (fonte única)
│   └── models/<contexto>/      colunas puras + FK com ondelete="CASCADE", sem relationship()
├── core/
│   ├── constants/<domínio>.py  constantes públicas e summaries de rota
│   ├── enums/<contexto>.py
│   └── exceptions/             subclasses de AppException com sufixo Exception e code próprio
└── utils/                      helpers puros, públicos e testados
```

```python
@router.post(
    "",
    operation_id="products_create",
    response_model=ProductResponseSchema,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
    summary=PRODUCT_CREATE_SUMMARY,
    responses=raises(ProductAlreadyExistsException),
)
async def create_product(
    data: ProductCreateSchema,
    current_user: Annotated[UserResponseSchema, Depends(get_current_user)],
    controller: Annotated[ProductController, Depends(get_product_controller)],
) -> ProductResponseSchema:
    return await controller.create(current_user=current_user, data=data)
```

- Controller recebe services/resources (nunca a sessão); service recebe repositories (nunca a sessão nem outro service); repository não importa outro repository.
- Sem `relationship()`, `selectinload()` ou `joinedload()`: busque relações em lote no repository (`WHERE id IN` + `dict`).
- Filtro com lista na query: use `Annotated[ProductFilterSchema, Query()]` com `default=[]` (nunca `Depends()` com `default_factory=list`).
- `DELETE` retorna `None` e responde `204` na cadeia inteira (`router -> controller -> service`).
- Schema com `use_enum_values=True`: não chame `.value` no campo já validado.
- Todo campo de schema com `Field(title=..., description=..., examples=[...])`.
- Dinheiro em centavos inteiros ou `Decimal` com `Numeric(10, 2)`, nunca `float`.
- Campo único: capture `IntegrityError`, faça `rollback` e lance a `AppException` de conflito (`409`).
- Migration: gere pelo Alembic (slug em inglês, `snake_case` ASCII) e garanta o import do model no `env.py`.
- Quando o projeto usa `tempest-fastapi-sdk`, reutilize `BaseModel`, `BaseRepository`, `make_health_router`, `paginate`, `AppException`, `raises(...)`, `@requires(...)`, auth/MFA e valide com `tempest lint-layers --strict`, `tempest lint-schemas`, `tempest openapi-errors --check` e `tempest permissions --check`.
- Testes em todas as camadas afetadas (`schemas`, `models`, `repositories`, `services`, `controllers`), com docstring `Cenário:` / `Esperado:`, sem `def` aninhado nem `_helper` solto, e teste HTTP real (`TestClient`/`ASGITransport`).

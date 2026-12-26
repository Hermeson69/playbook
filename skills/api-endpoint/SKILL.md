---
name: api-endpoint
description: Use quando for criar endpoint, rota ou módulo novo em API Express ou FastAPI organizada em src/modules. Pedidos como "cria o endpoint de X", "faz o CRUD de produtos", "módulo de pedidos na API", "rota para listar Y". Não use para corrigir bug em endpoint existente nem para mudar só o banco.
---
# Endpoint ou módulo novo na API

`routes → controller → service → repository`, cada camada só chama a seguinte. Antes de escrever, leia inteiro um módulo vizinho e copie a forma dele, inclusive o estilo dos nomes.

Veja no fim a parte da stack do projeto: Express ou FastAPI.

## Passos

1. **Acesso.** Defina se é público, logado ou de um papel específico. Confira se o login atual **emite** esse papel no token; se não emite, a rota nega todo mundo: avise.
2. **Schemas** de entrada e de saída. A saída não tem `id` interno, senha nem hash. Só entram campos e restrições que o pedido ou o projeto já trazem; o que você supôs (campo, unicidade) vai no resumo.
3. **Tabela**, se precisar. A migration é **gerada pela ferramenta**, nunca escrita à mão. Se não puder rodar o comando, deixe sem migration e diga qual comando falta.
4. **Repository, service, controller, routes**, nessa ordem.
5. **Erros:** cada caso novo vira um código no mapa de erros, com status e mensagem.
6. **Registro** do router no arquivo central e documentação (Swagger ou OpenAPI) de cada resposta, inclusive as de erro.
7. **Testes** dos casos abaixo. Sem ferramenta de teste no projeto, não instale: diga no resumo e proponha uma.

## Casos a cobrir

| Caso | Espera |
|---|---|
| Sucesso | 200, ou 201 quando cria |
| Entrada inválida | 400 no Express, 422 no FastAPI |
| Sem token / sem permissão | 401 / 403 |
| Não existe | 404 com código próprio |
| Já existe, se a tabela tem campo único | código próprio, tratado também quando duas requisições chegam juntas |

## Listagem

- `page` começa em 1; tamanho padrão 20 e máximo 100, validados no schema.
- Ordem fixa com desempate: `createdAt desc, id desc`.
- A resposta traz os itens, `page`, o tamanho, o total e o total de páginas. Se a API já lista algo, use o mesmo formato.

## Conferir

Rode os testes do módulo e a checagem de tipos, depois chame a rota de verdade se o banco local estiver no ar. No resumo, diga o que não rodou.

## Express + Drizzle + Zod

```
src/modules/<nome>/<nome>.{routes,controller,service,repository,schema}.ts
src/db/schema.ts            tabela
src/routes/v1.route.ts      registro do router
src/shared/helpers/         mapa de erros
```

```ts
// <nome>.routes.ts — monta as dependências e declara a rota
const repository = new ProductsRepository(db);
const service = new ProductsService(repository);
const controller = new ProductsController(service);

productsRoutes.post(
  "/products",
  AuthMiddleware,
  AdminMiddleware, // sempre depois do AuthMiddleware
  validationMiddleware(CreateProductSchema),
  controller.create.bind(controller),
);
```

- Ordem na rota: autenticação, permissão, validação, controller.
- Query validada: leia de `res.locals`, não de `req.query` (no Express 5 a gravação se perde). Se o middleware do projeto ainda grava em `req.query`, corrija e avise.
- Erro de negócio: `throw new Error("CODIGO")`, com o código no mapa.
- Dinheiro: receba string decimal ou centavos inteiros. `z.number().multipleOf(0.01)` recusa valores válidos por arredondamento.
- Campo único: trate o erro `23505` do Postgres, não só a consulta prévia.
- Migration: `npm run migrate-new`. Leia o SQL antes do `migrate-up`.
- Tipos: `npx tsc --noEmit`.

## FastAPI + SQLAlchemy async + Alembic

```
src/modules/<nome>/
├── __init__.py                 exporta o router e o model
├── <nome>_{routes,controller,service,repository,schemas,models}.py
└── __test__/test_<nome>_routes.py
src/routes/routes.py            include_router
src/core/errors.py              ERROR_MAP
src/api/api.py                  tag em openapi_tags
migrations/env.py               import do model
```

Sem o import do model no `migrations/env.py`, o Alembic não vê a tabela e gera migration vazia.

```python
@products_router.post(
    "",
    operation_id="products_create",
    response_model=ProductResponseSchema,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
    summary="Criar produto",
    dependencies=[Depends(get_current_user)],
    responses={401: {"model": ErrorResponseSchema, "description": "Token ausente ou inválido"}},
)
async def create_product(
    data: CreateProductSchema,
    session: AsyncSession = Depends(get_async_session),
) -> ProductResponseSchema:
    return await _products_controller.create(session, data)
```

- Resposta: `ProductResponseSchema.model_validate(model)` com `ConfigDict(from_attributes=True)`.
- Erro de negócio: `raise AppError("CODIGO")`.
- Dinheiro em `Decimal` com `Numeric(10, 2)`.
- Campo único: capture `IntegrityError`, faça `rollback` e lance o `AppError`.
- Migration: `make migrate m="create_products"`. Leia o arquivo gerado antes do `make apply-migrate`.
- Teste: `TestClient` com o controller ou service trocado por `AsyncMock`. Rode `uv run pytest src/modules/<nome>`.
- Se o pytest der `Table ... is already defined` ou `beyond top-level package`, ele importou o módulo duas vezes: ponha `consider_namespace_packages = true` em `[tool.pytest.ini_options]`.

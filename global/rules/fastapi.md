---
paths:
  - "src/{api,core,db,infra,modules,routes,shared}/**/*.py"
  - "migrations/**/*.py"
---
# FastAPI
Só vale se o projeto usar `fastapi`. O que o projeto já usa vence estas regras.

## Camadas
- Um módulo por domínio em `src/modules/<nome>/`: `<nome>_routes.py`, `_controller.py`, `_service.py`, `_repository.py`, `_schemas.py`, `_models.py`.
- Rota declara HTTP, controller repassa, service tem a regra de negócio, repository é o único que fala com o banco.
- Dependências entram pelo `__init__` da classe e são montadas no arquivo de rotas.
- Serviço externo (cache, storage, e-mail) fica em `src/infra/`, atrás de um `Protocol`.

## Rotas e schemas
- Toda rota tem `response_model`, `status_code`, `operation_id`, `tags`, `summary` e os erros em `responses`.
- Entrada e saída são schemas Pydantic com `Field(description=..., examples=[...])`. Nunca devolva o model do banco nem o hash da senha.
- Sessão do banco por `Depends(get_async_session)`, passada adiante como argumento.

## Erros e config
- Erro de negócio: `raise AppError("CODIGO")`, com status e mensagem no `ERROR_MAP`. Não use `HTTPException` no service.
- Resposta de erro sempre `{"error": {"code", "message"}}`. Erro 500 não expõe detalhe interno.
- Variável de ambiente só pelo `env` (`pydantic-settings`), nunca `os.getenv` solto.

## Banco
- SQLAlchemy 2.0 async: `Mapped[...]`, `mapped_column` e `select()`.
- Para fora vai o `public_id`; o `id` sequencial é interno.
- Relação usada na resposta é carregada na query (`selectinload` ou `joinedload`); lazy load quebra em async.
- Escritas que dependem uma da outra ficam na mesma transação.
- Mudança de schema só por migration do Alembic. Revise o arquivo gerado e não edite migration já aplicada.

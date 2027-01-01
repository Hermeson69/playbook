---
paths:
  - "src/{api,controllers,services,repositories,schemas,db,core,utils,queue,tasks,modules,routes,infra,shared}/**/*.py"
  - "app/{api,controllers,services,repositories,schemas,db,core,utils,queue,tasks}/**/*.py"
---
# FastAPI
Só vale se o projeto usar `fastapi`. O que o projeto já usa vence estas regras.
Se o projeto usar `tempest-fastapi-sdk`, leia `~/.claude/skills/playbook/skills/api-endpoint/references/tempest-fastapi-sdk.md` antes de escrever código.

## Arquitetura e injeção de dependência
- Raiz de código `src/` ou `app/` (confira qual existe). Fluxo: `router -> controller -> service -> repository`. Omita pastas que não são usadas (sem pacote placeholder).
- Uma classe de camada por arquivo, agrupada por contexto: `<camada>/<contexto>/<arquivo>.py`, re-exportada no `__init__.py` do contexto e no da camada. Segunda classe ganha arquivo próprio.
- Módulo de service ou controller exporta apenas o Service ou Controller. Módulo de rota só tem `router` e handlers.
- `api/dependencies/` é sempre pacote: `resources.py` (singletons com `get_*`: db, cache, broker, email, storage), `auth.py`, `permissions.py`, `repositories.py` (por request), `services.py`, `controllers.py` e `tasks.py` (dispatchers).
- Router recebe controller (ou service quando não houver controller) via `Depends`, nunca constrói inline.
- Controller recebe services e resources, nunca a sessão. Service recebe repositories, nunca a sessão nem outro service. Repository não importa nem recebe outro repository.
- Lógica compartilhada entre services vira método do repository dono do aggregate; orquestração entre agregados sobe para o controller.
- Service e controller nunca importam `api/` (nem import local). Recursos de processo entram por parâmetro.
- Evite containers de DI além de `Depends`. Fora de request (tasks, scripts, workers), use `@classmethod from_session(cls, session)` explicitamente como composition root.
- `lifespan` conecta e desconecta os recursos (db, cache, broker, scheduler) e gerencia startup/shutdown.

## Rotas e contrato HTTP
- Prefixo `/api` posto uma vez em `build_api_router`; cada router declara apenas o prefixo do próprio domínio. Health checks na raiz (`/health/liveness` e `/health/readiness`).
- Router que guarda recurso na construção é fábrica chamada por `create_app`.
- Toda rota declara `response_model`, `status_code`, `operation_id`, `tags`, `summary` (constante nomeada) e `responses` de erro (via helper do SDK ou schema padrão, nunca dict improvisado repetido).
- `DELETE` responde `204` sem corpo (`-> None`) na cadeia inteira (`router -> controller -> service`). Não retorne mensagem de confirmação em `DELETE`.
- Coleção vazia é sucesso: `list_*`/`get_all_*`/`get_by_*` de múltiplos itens retornam `[]` (`200 []`), nunca `*NotFoundError`. `404` é só para lookup de recurso único.
- Escopo de acesso por vínculo ou dono responde `404` quando não há vínculo (nunca `403`, para não vazar existência).
- Listagem sempre paginada no banco: na rota, `OFFSET/LIMIT` com `XFilterSchema` (herdando paginação) e `XPageSchema` concreto (não genérico no ponto de uso); em lote de worker, leitura por chave (`id > after`, `limit`).
- Schema Pydantic com campo `list[X]` usado como query parameter: declare `Annotated[Schema, Query()]` (não `Depends()`) e mantenha `default=[]` no campo (FastAPI 0.115+ vaza sentinel com `default_factory=list` via `Depends()`).
- Router sempre retorna schema Pydantic, nunca model ORM.

## Schemas e erros
- Todo campo de schema tem `Field(title=..., description=..., examples=[...])`; campo que é outro schema leva só `title` e `description`. Não redeclare campo herdado.
- Input sensível usa schema estrito (`extra="forbid"`).
- Atenção a `use_enum_values=True` (ex.: `BaseSchema` do SDK): após validação, o campo enum vira `str`. Não chame `.value` no consumo; converta de volta com `Enum.from_value(...)` se precisar do membro.
- Schema nunca importa models. Mapeamento `model -> schema` mora no repository dono do model (`map_to_response` / `map_to_<schema>`).
- Exceção de domínio estende `AppException` (ou `AppError` do projeto), tem sufixo `Exception` e `code` próprio na classe. Não use `HTTPException` no service.
- Erro 500 não expõe detalhe interno. Mensagem de erro/validação cita o campo, nunca o valor.
- Título, descrição e versão do OpenAPI ficam no `Settings`, com versão tendo fonte única no `pyproject.toml`. Mudança de payload consumido por app é contrato: documente no `README.md`.
- Chave desconhecida em `filters` deve falhar com `422`: remova do dict campos de schema que não são colunas antes de repassar.
- Para fora vai o `public_id` quando o projeto usar `id` sequencial interno.

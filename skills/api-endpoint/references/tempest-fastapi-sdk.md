# `tempest-fastapi-sdk`

- Não reimplemente o que o SDK entrega: auth, MFA, `@requires(...)`, rate limit, health (`make_health_router`), paginação (`BasePaginationFilterSchema`/`BasePaginationSchema`/`paginate`), `BaseModel`, `BaseRepository[Model]`, `AppException`, `raises(...)`/`error_responses(...)`, redação de log, `session_dependency`, `TempestAPIRouter`.
- Instale só os extras usados (`uv add "tempest-fastapi-sdk[auth,...]>=..."`).
- Antes de escrever helper de infra, procure no SDK. Falta ou bug na fundação vira issue no SDK, não contorno local permanente.
- `Settings` compõe mixins do SDK sem redeclarar campo (nem para trocar default), é singleton em `core.settings.settings`, e sobrescreve `production_violations()` chamando `super()`.
- Use `sync_schema_async` no `lifespan` (recusa `drop_*` em banco com dados) quando adotado pelo projeto.
- Em CI e antes de concluir, rode os comandos do CLI `tempest` disponíveis: `lint`, `fmt-check`, `type` strict, `test`, `lint-layers --strict`, `lint-schemas`, `openapi-errors --check`, `permissions --check`.
- Rota que lista linhas ganha teste contra N+1 (SDK >= 1.20), com três linhas ou mais no banco: `with assert_no_repeated_queries(engine):`, de `tempest_fastapi_sdk.testing`.
- Ao mexer em query de rota existente (SDK >= 1.20), meça antes e depois: `tempest bench "GET /api/x" --save base.json` e `--compare base.json`, que falha se a rota passar a rodar mais queries. Use banco de desenvolvimento, e `--allow-writes` só se o usuário pedir.

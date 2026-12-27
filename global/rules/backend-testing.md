---
paths:
  - "tests/**/*.py"
  - "**/test_*.py"
  - "**/__test__/**/*.py"
  - "**/conftest.py"
---
# Testes de backend (pytest)
Regras para suítes Python/FastAPI. O que o projeto já usa vence estas regras.

## Execução e isolamento
- `pytest` + `pytest-asyncio`, banco de teste SQLite in-memory e serviços externos (Redis, RabbitMQ, gateways, e-mail, storage) mockados em testes unitários.
- Suíte roda em paralelo (`pytest -n auto` / `xdist`). Desligue migrations automáticas nos testes e crie tabelas via metadata (`create_tables`).
- Fixe as variáveis de ambiente necessárias no `conftest.py` para que um `.env` local de desenvolvimento não quebre a suíte (ex.: flags `*_ENABLED` desligadas ou URLs locais).
- Ao criar ou alterar um módulo em camadas, teste todas as camadas afetadas (`schemas`, `models`, `repositories`, `services`, `controllers`). Se alguma não mudar, deixe explícito no resumo.
- Ative em `[tool.pytest.ini_options]`:
  ```toml
  filterwarnings = [
      "error::RuntimeWarning",
      "error::pytest.PytestUnraisableExceptionWarning",
  ]
  ```
  Isso transforma `AsyncMock` não configurado ou corrotina nunca aguardada em falha imediata, em vez de passar silenciosamente.

## Estilo dos testes
- Docstring no formato cenário/esperado:
  ```python
  """
  Cenário: <arranjo: estado, entrada, o que foi semeado>
  Esperado: <o que as asserções conferem: status, valor, efeito>

  Parágrafo opcional com o porquê.
  """
  ```
- Todo `test_*` deve verificar algo real (`assert`, `pytest.raises`, `assert_awaited_*`, helper `assert_*` ou `raise AssertionError`). Teste que só garante "não levanta exceção" deve constar em lista explícita com o motivo.
- Proibido `pytest.raises(Exception)` ou `pytest.raises(BaseException)`, inclusive em tupla.
- Sem `def` aninhado nem função `_x` de módulo nos testes. Fake com estado é classe de módulo; rota falsa vai em `APIRouter` de módulo; argumento extra usa `functools.partial`; helpers compartilhados ficam em `tests/support.py`.
- Tipagem compatível com `mypy --strict`: monte test doubles com `cast(ColaboradorReal, fake)` em helpers dedicados.
- Se as asserções não conferem o que o nome do teste promete, adicione a asserção ou renomeie o teste.
- Testes repetitivos com variações de entrada viram `@pytest.mark.parametrize` com `id` descritivo.

## Casos e armadilhas importantes
- Rota HTTP com schema de entrada/saída deve ter teste via `TestClient`/`ASGITransport`, não só instanciação em Python (pega falhas de runtime como `use_enum_values=True` em campos enum).
- Teste de `DELETE` verifica `result is None` / `204` e confirma remoção (404 no getter ou coleção vazia), nunca mensagem fixa.
- Filtro de texto em português precisa de caso acentuado no teste (ex.: `"São Paulo"` / `"ç"`).
- Teste de agendamento (`cron`) valida que a declaração sobrevive à função usada pelo scheduler (ex.: `is_cron_task_now`), em vez de fixar uma string copiada da implementação.
- Ao usar `patch("modulo.Service")` em classe com `from_session`, configure `mock_cls.from_session.return_value`.
- Invariantes estruturais viram testes automáticos (AST ou varredura de `app.openapi()["paths"]`): layout de camadas, teto de 1000 linhas, metadados `Field` de schemas, guards declarados, `404` em rotas com escopo, chaves do `.env.example` sincronizadas com `Settings`, e identidade de sessão única no grafo de `Depends`.
- Evite teste-guard para código já removido sem importação nem dependência; foque em invariantes ativas.

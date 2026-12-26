---
paths:
  - "**/*.py"
---
# Python
O que o projeto já usa vence estas regras.

- Dependências e execução pelo `uv`: `uv add`, `uv sync`, `uv run`. Não use `pip install` direto.
- Todo parâmetro e retorno tem tipo. Evite `Any`.
- Nomes: `snake_case` em arquivo e função, `PascalCase` em classe, `UPPER_CASE` em constante.
- Data sempre com fuso: `datetime.now(timezone.utc)`, nunca `datetime.now()` nem `datetime.utcnow()`.
- Sem valor padrão mutável em função. Em dataclass, use `field(default_factory=...)`.
- Não engula exceção: sem `except:` vazio. Ao trocar o erro, preserve a causa com `raise X from err`.
- Em código async, nada bloqueante no event loop. CPU ou I/O síncrono vai em `asyncio.to_thread`.
- Log com `structlog` e campos nomeados, não `print`: `logger.warning("evento", error=str(err))`.
- Confira com `uv run ruff check`, `uv run mypy` e `uv run pytest <arquivo>`, se o projeto os tiver.

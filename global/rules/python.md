---
paths:
  - "**/*.py"
---
# Python
O que o projeto já usa vence estas regras.

## Ferramentas e tipagem
- Dependências e execução pelo `uv`: `uv add`, `uv sync`, `uv run`. Não use `pip install` direto.
- Todo parâmetro, retorno e variável relevante tem tipo. Evite `Any`: prefira tipo concreto, `Protocol` (com `runtime_checkable` quando precisar de `isinstance`), `Union` (`X | Y`) ou `TypeVar` limitado. Imports só de tipo vão em `if TYPE_CHECKING:`.
- `**kwargs` é só passthrough: nunca use `kwargs.pop("x")`. Promova a parâmetro keyword-only nomeado.
- Sem wrapper pass-through (função cujo corpo só repassa argumentos), salvo fronteira de abstração intencional.
- Nomes: `snake_case` em arquivo e função, `PascalCase` em classe, `UPPER_CASE` em constante.
- Código sempre em inglês (identificadores, nomes de arquivo, slugs de migration, nomes de branch e testes). Prosa (explicações, respostas e mensagens ao usuário) em PT-BR; em docstrings, siga a convenção do repositório (pacote publicado em inglês, serviço conforme o projeto; rótulos Google `Args:`, `Returns:`, `Raises:` sempre em inglês).

## Estilo e organização
- Aspas duplas em strings.
- Docstring Google em funções, métodos e classes: resumo de uma linha e no máximo um parágrafo curto com o que não é óbvio. Docstring de módulo curta (poucas linhas). Em classes, mantenha as seções `Attributes:` / `Methods:` atualizadas ao adicionar campos ou métodos.
- Zero comentário inline para explicar código (o porquê vai na docstring). Exceção só para marcador de máquina (`# noqa`, `# type: ignore`, licença, banner de codegen).
- Nenhum arquivo passa de 1000 linhas em serviço ou API (código e teste). Divida por responsabilidade ou tema.
- Sem `def` aninhado e sem função de módulo com prefixo `_` (em `src/` e em `tests/`). Helper vira função pública documentada em `utils/<tema>.py` ou método/staticmethod; closure vira objeto chamável pequeno. Método privado `_x` em classe é permitido.
- Constante pública em `core/constants/<domínio>.py` e enum em `core/enums/<contexto>.py`, ambos re-exportados. Dicionário com chave enum que cause ciclo de import vira propriedade no próprio enum.
- `Protocol`, type alias e dataclass de resultado vão em `core/types/<domínio>.py`.
- Em `__init__.py`, import relativo dos módulos vizinhos com `__all__` (em pacotes publicados, `from x import Y as Y` e `__all__`). Fora do `__init__.py`, import absoluto a partir do nível do pacote.

## Tempo, erros, async e logs
- Data sempre com fuso: `datetime.now(timezone.utc)`, nunca `datetime.now()` nem `datetime.utcnow()`.
- "Hoje" e prazos de negócio saem do fuso do usuário, nunca de `date.today()` nem do dia UTC.
- Sem valor padrão mutável em função. Em dataclass, use `field(default_factory=...)`.
- Não engula exceção: sem `except:` vazio. Ao trocar o erro, preserve a causa com `raise X from err`. Capture erros específicos, nunca `except Exception` para silenciar I/O.
- Em código async, nada bloqueante no event loop. CPU ou I/O síncrono vai em `asyncio.to_thread`.
- Log estruturado (`structlog` ou `logging` com `extra=` e chaves descritivas), nunca `print`. Nunca logue PII, segredos ou conteúdo de usuário, nem em DEBUG.
- Evite warnings sem ação possível.
- Confira com `uv run ruff check`, `uv run mypy` (strict quando configurado) e `uv run pytest <arquivo>`. Em projetos com `tempest-fastapi-sdk[cli]`, use os comandos do CLI `tempest`.

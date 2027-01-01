---
paths:
  - "src/{db,repositories}/**/*.py"
  - "app/{db,repositories}/**/*.py"
  - "src/{modules,infra,shared}/**/{db,database,repository,repositories,models}/**/*.py"
  - "src/{modules,infra,shared}/**/{repository,model,models}.py"
  - "src/{modules,infra,shared}/**/*_{repository,model}.py"
  - "src/core/database.py"
  - "app/core/database.py"
  - "migrations/**/*.py"
  - "alembic/**/*.py"
---
# Banco em FastAPI (SQLAlchemy 2.0 async + Alembic)
Só vale se o projeto usar `sqlalchemy`. O que o projeto já usa vence estas regras.

- SQLAlchemy 2.0 async: `Mapped[...]`, `mapped_column` e `select()`, nunca `session.query()` (1.x).
- Nunca adicione `relationship()`, `back_populates`, `lazy="selectin"`, `selectinload()` ou `joinedload()` aos models. Mantenha models como colunas puras + FK com `ondelete="CASCADE"` (com índice na FK) e busque relações via queries explícitas em lote (`WHERE id IN`, agrupadas em `dict` O(1)) no repository.
- Para updates em model sem relationships, use `{c.name for c in model.__table__.columns}` em vez de `hasattr()`.
- Para filtro por data compatível com SQLite e Postgres, use comparação de intervalo `datetime` (`>= inicio` e `< fim`), nunca `func.cast(col, Date)`.
- Nomes de tabela e predicados de índice em fonte única (`db/configs/`), lidos pelo model, repository e migration.
- Escritas dependentes ficam na mesma transação. Mudança de schema só por migration gerada pelo Alembic, nunca escrita à mão; revise antes de aplicar e não edite migration já aplicada.
- Mensagem `-m` de migration em inglês e `snake_case` ASCII. Renomear arquivo é `git mv` preservando o revision id. Confira head único (`alembic heads`) após merges em paralelo.
- Todo model novo precisa ser importado no `env.py` do Alembic (senão gera migration vazia).

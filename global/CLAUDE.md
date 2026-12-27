# Como responder
- Terso e direto. Código primeiro, explicação mínima.

# Stack padrão
- Web: React, TypeScript. Animação e 3D: GSAP, Three.js.
- Mobile: React Native, Expo.
- Backend: Node.js, Express, Drizzle ORM, PostgreSQL, Docker.
- Python: FastAPI, SQLAlchemy async, Alembic, uv.
- O que o projeto já usa vence esta lista.

# Documentação
- Para API de biblioteca que muda rápido, consulte a doc atual (Context7) antes de escrever código.

# Commits
- Conventional Commits: `tipo(escopo): descrição`. Escopo opcional, com o nome da feature ou módulo.
- Tipos: `feat`, `fix`, `refactor`, `docs`, `style`, `test`, `chore`.
- Descrição em minúsculas, no imperativo, sem ponto final.
- Idioma: o do histórico do repo. Repo novo: inglês.
- Mudança grande: corpo em lista com `-`, um item por mudança.
- Issue relacionada: `Refs #123` no fim.
- Sem `Co-Authored-By` nem "Generated with Claude Code" em commit ou PR, salvo se eu pedir.

# Pull requests
- Antes de abrir um PR, leia `~/.claude/skills/playbook/templates/pull-request.md` e siga o modelo.
- Título no formato de commit; título e corpo em português.
- Base: a branch de integração do repo (`dev`, se existir). PR encadeado aponta para a branch anterior e diz a ordem de merge na NOTA.
- Em "Validação local", liste só o que rodou de verdade e diga o que não foi executado.

# Como responder
- Terso e direto, em PT-BR. Código primeiro, explicação mínima.
- Sem travessão ou meia-risca em prosa: use vírgula, parênteses, dois-pontos ou "X a Y".

# Stack padrão
- Web: React, TypeScript, Vite (PWA). Animação e 3D: GSAP, Three.js.
- Mobile: React Native, Expo, Flutter.
- Backend: Python (FastAPI, SQLAlchemy 2.0 async, Alembic, uv) e Node.js (Express 5, Drizzle ORM, PostgreSQL, Docker).
- O que o projeto já usa vence esta lista.

# Documentação e engenharia
- Para API de biblioteca que muda rápido, consulte a doc atual (Context7) antes de escrever código.
- Corrija a causa raiz: não mascare erro com `try/except`, `continue` ou fallback silencioso.
- Nunca invente ou omita resultado: diga exatamente o que rodou e o que não rodou.

# Commits e branches
- Conventional Commits: `tipo(escopo): descrição` em minúsculas, imperativo, sem ponto final.
- Tipos: `feat`, `fix`, `refactor`, `docs`, `style`, `test`, `chore`.
- Idioma do commit: o do histórico do repo. Repo novo: inglês.
- Issue relacionada: `Refs #123` no fim. Para fechar issue pelo PR, use keyword em inglês (`Closes #123`).
- Sem `Co-Authored-By` nem "Generated with Claude Code" em commit ou PR, salvo pedido explícito.
- Nunca faça force push em branch compartilhada (`main`, `dev`, `develop`, `qa`, ou branch de colega).
- Em tarefas paralelas, use um `git worktree` por tarefa; ao finalizar, remova o worktree.
- Depois do merge, apague a branch no GitHub e a local, pelo nome exato (nunca por prefixo). PR empilhado em cima dela: mude a base dele antes de apagar.

# Trabalho com outro agente
- Você planeja, revisa e commita; o outro agente escreve todo o código e não commita. Push, PR e merge só com o usuário.
- Branch nova, uma tarefa por vez, texto enviado direto (sem arquivo de handoff). Passo a passo na skill `handoff`.

# Pull requests e issues
- Antes de abrir um PR, leia `~/.claude/skills/playbook/templates/pull-request.md` e siga o modelo.
- Título no formato de commit; título e corpo em português (salvo convenção própria do repositório).
- Base: a branch de integração do repo (`dev`, se existir). PR empilhado aponta para a branch anterior e diz a ordem de merge na NOTA.
- Em "Validação local", liste só o que rodou de verdade e diga o que não foi executado.
- Ao trabalhar a partir de uma issue com checklist, marque cada `- [x]` assim que a fase terminar.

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

# Commits, branches e PRs
- Antes de commitar, use a skill `commit`; antes de abrir ou editar PR, mexer em issue ou limpar branch depois do merge, a `git-pr`.
- Commit e título de PR no formato `tipo(escopo): descrição`, em minúsculas, imperativo, sem ponto final.
- Sem `Co-Authored-By` nem "Generated with Claude Code" em commit ou PR, salvo pedido explícito.
- Nunca faça force push em branch compartilhada (`main`, `dev`, `develop`, `qa`, ou branch de colega).
- Em tarefas paralelas, use um `git worktree` por tarefa, removido ao finalizar.
- Branch só se apaga depois do merge e pelo nome exato, nunca por prefixo.

# Trabalho com outro agente
- Você planeja, revisa e commita; o outro agente escreve todo o código e não commita. Push, PR e merge só com o usuário.
- Branch nova, uma tarefa por vez, texto enviado direto (sem arquivo de handoff). Passo a passo na skill `handoff`.

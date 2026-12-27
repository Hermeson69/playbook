---
name: delegate-pane
description: Abre uma pane ao lado (Herdr ou tmux) num git worktree próprio e delega uma tarefa a outro agente (opencode, Claude Code ou Antigravity) com briefing escrito em arquivo. Dispara quando o usuário pedir "delega pro opencode", "manda o opencode implementar", "abre uma pane com o claude", "delega pro antigravity", "manda o agy fazer", "delega numa pane ao lado", "/delegate-pane".
allowed-tools:
  - Bash
  - Read
  - Write
  - Grep
  - Glob
---

# delegate-pane

Entrega uma tarefa a outro agente rodando em uma pane ao lado, em um `git worktree` isolado. Prosa ao usuário em PT-BR.

## 1. Detecte o multiplexer

```bash
test "${HERDR_ENV:-}" = 1 && echo herdr || { test -n "${TMUX:-}" && echo tmux; } || echo none
```

- `herdr`: caminho preferido.
- `tmux`: caminho alternativo.
- `none`: avise e ofereça criar sessão tmux destacada ou entregar o comando pronto.

Confira se o binário do agente existe (`which opencode`, `which claude`, `which agy`). Se faltar, pare e avise.

## 2. Crie um worktree próprio (obrigatório)

Nunca delegue na árvore compartilhada da sessão atual:

```bash
git fetch -q origin
git worktree add -b <tipo>/<slug> ../<repo>-<slug> origin/<base>
git -C ../<repo>-<slug> branch --unset-upstream
```

- `--unset-upstream` evita que um `git push` sem destino caia direto na branch base.
- Se a suíte precisar de `.env`, copie manualmente e avise o usuário.
- Para `agy` em repositório com `.claude/skills/`, crie `<worktree>/.agents/skills.json` apontando para `.claude/skills` e adicione `.agents/` em `info/exclude`.

## 3. Escreva o briefing em arquivo

Salve `<worktree>/.agent-task.md` e exclua do git via `info/exclude`:

```bash
grep -qxF ".agent-task.md" "$(git rev-parse --git-common-dir)/info/exclude" \
  || echo ".agent-task.md" >> "$(git rev-parse --git-common-dir)/info/exclude"
```

Inclua no briefing:
1. Contexto (worktree, branch, base, arquivos/docs/issue a ler).
2. Escopo e fora de escopo explícitos.
3. O que implementar (`arquivo:linha`, símbolos e decisões já tomadas).
4. Regras do repositório que mais impactam (estilo, camadas, testes, migrations).
5. Comandos exatos de validação antes de commitar.
6. Commits esperados e limite: não fazer push nem abrir PR sem pedido explícito.
7. Resumo final esperado.

## 4. Inicie o agente na pane

**Herdr:**
```bash
herdr pane split --current --direction right --cwd <worktree> --no-focus
herdr agent start <nome> --kind <opencode|claude|agy> --pane <pane-id>
herdr agent prompt <nome> "Leia o arquivo .agent-task.md na raiz deste diretório e execute a tarefa descrita nele, do início ao fim." --wait --timeout 60000
```

Não passe flags que pulem aprovação sem pedido explícito. Se o agente ficar `agent_not_ready` ou `blocked`, leia a saída e pergunte ao usuário antes de responder.

**tmux:**
```bash
tmux split-window -h -d -c <worktree> -P -F '#{pane_id}'
tmux send-keys -t <pane-id> '<agente> "Leia o arquivo .agent-task.md na raiz deste diretório e execute a tarefa descrita nele, do início ao fim."' Enter
```

## 5. Acompanhamento e limpeza

- Acompanhe sem polling curto (`herdr agent wait` em background ou `tmux capture-pane`).
- Ao terminar, revise o diff (`git -C <worktree> diff origin/<base>..`), rode os testes você mesmo e só então ofereça PR.
- Não feche pane nem remova worktree sem confirmação; após merge/descarte, ofereça remover worktree e apagar a branch pelo nome exato.

---
name: delegate-pane
description: Abre uma aba ou pane ao lado (Herdr ou tmux) e entrega uma tarefa a outro agente (opencode, Claude Code ou Antigravity), direto pelo terminal. Dispara quando o usuário pedir "delega pro opencode", "manda o opencode implementar", "abre uma pane com o claude", "delega pro antigravity", "manda o agy fazer", "delega numa pane ao lado", "/delegate-pane".
allowed-tools:
  - Bash
  - Read
  - Write
  - Grep
  - Glob
---

# delegate-pane

Só o transporte. Papéis, branch, plano, texto da tarefa, permissões, revisão e commit: leia e siga `~/.claude/skills/playbook/skills/handoff/SKILL.md`. Prosa ao usuário em PT-BR.

## 1. Detecte o terminal

```bash
if [ -n "${HC_TERMINAL_ID:-}" ]; then echo hc
elif [ "${HERDR_ENV:-}" = 1 ]; then echo herdr
elif [ -n "${TMUX:-}" ]; then echo tmux
else echo none; fi
```

`hc` é o Herdr atual; `herdr`, o antigo. Com `none`, entregue o texto para colar. Confira se o agente existe (`command -v agy`); se faltar, pare e avise.

## 2. Abra e envie

Um agente por vez, na pasta do projeto. Em paralelo, um worktree por agente (`git worktree add --no-track -b <branch> ../<repo>-<slug> origin/<base>`).

**hc** (sintaxe completa: `hc --skill` e `herdr-app --skill`):

```bash
herdr-app do tab.new --name <nome> --folder <pasta> --argv '["agy"]' --focus false  # devolve o terminal
hc wait <t> --timeout 60
hc send <t> "<texto da tarefa>"
hc wait <t>
hc read <t> --lines 100
```

- Um `hc wait` por chamada, sem laço nem `sleep`. Ele volta com `idle`, `blocked` ou por tempo.
- `blocked` é pedido de permissão: leia a tela e, se o plano cobre, responda com `hc keys <t> enter`.
- "Interrupted" na tela ou aba fechada sem você ter feito isso: foi o usuário. Pare e pergunte.

**herdr:** `herdr pane split --current --direction right --cwd <pasta> --no-focus`, `herdr agent start <nome> --kind <agente> --pane <id>` e `herdr agent prompt <nome> "<texto>" --wait --timeout 60000`.

**tmux:** `tmux split-window -h -d -c <pasta> -P -F '#{pane_id}' <agente>`; com o agente pronto, `tmux send-keys -t <id> -l "<texto>"` e `tmux send-keys -t <id> Enter`. Leia com `tmux capture-pane -p -J -t <id> -S -200`.

## 3. Feche

Não feche aba nem remova worktree sem ok do usuário. Depois do merge, ofereça remover o worktree e apagar a branch pelo nome exato.

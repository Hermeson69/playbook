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

`hc` é o Herdr atual; `herdr`, o antigo. Com `none`, entregue o texto para colar. Confira se o `<agente>` (`agy`, `claude` ou `opencode`) existe (`command -v <agente>`); se faltar, pare e avise.

## 2. Abra e envie

Um agente por vez, na pasta do projeto. Em paralelo, um worktree por agente (`git worktree add --no-track -b <tipo>/<slug> ../<repo>-<slug> origin/<base>`).

**hc** (sintaxe completa: `hc --skill` e `herdr-app --skill`). Uma chamada por bloco (`tab.new` devolve JSON; `<t>` é o campo `terminal`):

Abrir:
```bash
herdr-app do tab.new --name <nome> --folder <pasta> --argv '["<agente>"]' --focus false
```

Esperar pronto:
```bash
hc wait <t> --timeout 60
```

Enviar e esperar:
```bash
hc send --wait <t> "<texto da tarefa>"
```

Ler:
```bash
hc read <t> --lines 100
```

- Um `hc wait` por chamada, sem laço nem `sleep`. Ele volta com `idle`, `blocked` ou por tempo.
- `blocked` é pedido de permissão: leia a tela, confira qual opção está marcada e aprove só uma vez (nunca "sempre permitir") com `hc keys <t>` só no que o plano cobre; o resto, pergunte ao usuário. Se a tela esconder parte do comando ("lines hidden"), recuse e peça para o agente gravar o script num arquivo temporário para ler antes; nunca aprove o que não dá para ler.
- "Interrupted" na tela ou aba fechada sem você ter feito isso: foi o usuário. Pare e pergunte.

**herdr:** `herdr pane split --current --direction right --cwd <pasta> --no-focus`, `herdr agent start <nome> --kind <agente> --pane <id>` e `herdr agent prompt <nome> "<texto>" --wait --timeout 60000`.

**tmux:** `tmux split-window -h -d -c <pasta> -P -F '#{pane_id}' <agente>`; com o agente pronto, `tmux send-keys -t <id> -l "<texto>"` e `tmux send-keys -t <id> Enter`. Leia com `tmux capture-pane -p -J -t <id> -S -200`.

## 3. Feche

Não feche aba nem remova worktree sem ok do usuário. Depois do merge, ofereça remover o worktree e apagar a branch pelo nome exato.

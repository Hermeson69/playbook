#!/usr/bin/env bash
# Liga o playbook ao ~/.claude. Pode rodar mais de uma vez.
set -euo pipefail

CLAUDE_DIR="$HOME/.claude"
PLAYBOOK="$CLAUDE_DIR/skills/playbook"
CLAUDE_MD="$CLAUDE_DIR/CLAUDE.md"
IMPORT_LINE='@~/.claude/skills/playbook/global/CLAUDE.md'
RULES_LINK="$CLAUDE_DIR/rules"
RULES_TARGET="$PLAYBOOK/global/rules"

changed=()
unchanged=()

# Confere tudo antes de alterar qualquer coisa.
if [[ ! -f "$PLAYBOOK/global/CLAUDE.md" || ! -d "$RULES_TARGET" ]]; then
  echo "ERRO: o repo precisa estar em $PLAYBOOK" >&2
  exit 1
fi

if [[ -e "$RULES_LINK" || -L "$RULES_LINK" ]]; then
  if [[ ! -L "$RULES_LINK" || "$(readlink "$RULES_LINK")" != "$RULES_TARGET" ]]; then
    echo "ERRO: $RULES_LINK já existe e não aponta para $RULES_TARGET." >&2
    echo "Nada foi alterado. Resolva o conflito e rode de novo." >&2
    exit 1
  fi
fi

if [[ -f "$CLAUDE_MD" ]] && grep -qxF -- "$IMPORT_LINE" "$CLAUDE_MD"; then
  unchanged+=("import em $CLAUDE_MD")
else
  if [[ -s "$CLAUDE_MD" ]]; then
    # Garante uma quebra de linha no fim antes de acrescentar.
    [[ -z "$(tail -c1 "$CLAUDE_MD")" ]] || echo >> "$CLAUDE_MD"
    echo >> "$CLAUDE_MD"
  fi
  printf '%s\n' "$IMPORT_LINE" >> "$CLAUDE_MD"
  changed+=("import acrescentado em $CLAUDE_MD")
fi

if [[ -L "$RULES_LINK" ]]; then
  unchanged+=("symlink $RULES_LINK")
else
  ln -s "$RULES_TARGET" "$RULES_LINK"
  changed+=("symlink $RULES_LINK -> $RULES_TARGET")
fi

echo "Mudou:"
if ((${#changed[@]})); then printf '  - %s\n' "${changed[@]}"; else echo "  (nada)"; fi
echo "Já estava certo:"
if ((${#unchanged[@]})); then printf '  - %s\n' "${unchanged[@]}"; else echo "  (nada)"; fi

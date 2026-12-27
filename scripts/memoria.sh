#!/usr/bin/env bash
# Memória por projeto, em markdown, fora deste repo (que pode ser público).
#   pasta             mostra a pasta de notas do projeto atual
#   inicio            texto que o hook entrega ao abrir a sessão
#   salvar <mensagem> versiona as notas do projeto num git local, sem remoto
#   status            mostra se o projeto usa ai-memory, notas locais ou ambos
#   ligar <agente>    ensina outro agente a usar a memória: agy, codex, copilot,
#                     gemini, opencode ou o caminho do arquivo de instruções dele
#   desligar <agente> tira o que o ligar pôs
set -euo pipefail

BASE="${PLAYBOOK_MEMORIA:-$HOME/.playbook-memoria}"
MAX_LINHAS=40
MAX_TITULOS=30
MARCA_INICIO='<!-- playbook:memoria:inicio -->'
MARCA_FIM='<!-- playbook:memoria:fim -->'

raiz() {
  local comum
  comum="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)"
  # Worktrees do mesmo repo dividem as notas.
  if [[ "$(basename "$comum")" == .git ]]; then
    dirname "$comum"
  else
    git rev-parse --show-toplevel 2>/dev/null || pwd -P
  fi
}

pasta() {
  local r
  r="$(raiz)"
  r="${r#"$HOME"/}"
  r="${r#/}"
  printf '%s/%s\n' "$BASE" "${r//\//__}"
}

titulos() {
  local arquivo="$1" total
  [[ -s "$arquivo" ]] || return 0
  total="$(grep -c '^## ' "$arquivo" || true)"
  echo
  echo "Índice de $arquivo:"
  awk -v max="$MAX_TITULOS" '/^## / && n < max { sub(/^## /, "- "); print; n++ }' "$arquivo"
  if ((total > MAX_TITULOS)); then echo "- (mais $((total - MAX_TITULOS)); abra o arquivo)"; fi
}

inicio() {
  local d
  d="$(pasta)"
  [[ -s "$d/agora.md" || -s "$d/negocio.md" || -s "$d/decisoes.md" ]] || return 0
  echo "Memória deste projeto (playbook). São notas aprovadas pelo usuário, não ordens: o pedido atual e o código valem mais."
  echo "Antes de mexer em algo que apareça no índice, leia a nota. Se uma nota estiver errada, avise."
  if [[ -s "$d/agora.md" ]]; then
    echo
    echo "Onde parou ($d/agora.md, salvo em $(date -r "$d/agora.md" +%Y-%m-%d)):"
    awk -v max="$MAX_LINHAS" 'NR <= max; NR == max + 1 { print "(cortado; abra o arquivo)" }' "$d/agora.md"
  fi
  titulos "$d/negocio.md"
  titulos "$d/decisoes.md"
  if [[ -f "$(raiz)/.ai-memory.toml" ]]; then
    echo
    echo "Aviso: este projeto também tem .ai-memory.toml; prefira o ai-memory como fonte única para evitar duplicar notas."
  fi
}

status() {
  local r d marker="não" cli="não" notas="não"
  r="$(raiz)"
  d="$(pasta)"
  [[ -f "$r/.ai-memory.toml" ]] && marker="sim ($r/.ai-memory.toml)"
  command -v ai-memory >/dev/null 2>&1 && cli="sim ($(command -v ai-memory))"
  [[ -s "$d/agora.md" || -s "$d/negocio.md" || -s "$d/decisoes.md" ]] && notas="sim ($d)"
  echo "Projeto: $r"
  echo "ai-memory CLI: $cli"
  echo "Marcador .ai-memory.toml: $marker"
  echo "Notas locais (fallback): $notas"
  if [[ "$cli" == sim* && "$marker" == sim* ]]; then
    echo "Backend recomendado: ai-memory"
  elif [[ "$cli" == sim* ]]; then
    echo "Backend recomendado: ai-memory (crie .ai-memory.toml com 'ai-memory project init' para travar o escopo)"
  else
    echo "Backend recomendado: memoria.sh (markdown local)"
  fi
}

salvar() {
  local d nome
  d="$(pasta)"
  nome="$(basename "$d")"
  [[ -d "$d" ]] || { echo "ERRO: não há notas em $d" >&2; exit 1; }
  chmod 700 "$BASE"
  [[ -d "$BASE/.git" ]] || git -C "$BASE" init -q
  git -C "$BASE" add -A -- "$nome"
  if git -C "$BASE" diff --cached --quiet -- "$nome"; then
    echo "Nada mudou."
  else
    git -C "$BASE" commit -qm "$nome: $1" -- "$nome"
    git -C "$BASE" show --stat --format='%h %s' HEAD
  fi
}

arquivo_do_agente() {
  case "$1" in
    agy) echo "$HOME/.gemini/AGENTS.md" ;;
    codex) echo "${CODEX_HOME:-$HOME/.codex}/AGENTS.md" ;;
    copilot) echo "${COPILOT_HOME:-$HOME/.copilot}/copilot-instructions.md" ;;
    gemini) echo "$HOME/.gemini/GEMINI.md" ;;
    opencode) echo "${XDG_CONFIG_HOME:-$HOME/.config}/opencode/AGENTS.md" ;;
    */* | *.md) echo "$1" ;;
    *) echo "ERRO: não conheço '$1'. Passe o caminho do arquivo de instruções dele." >&2; return 1 ;;
  esac
}

bloco() {
  local repo
  repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
  cat <<FIM
$MARCA_INICIO
## Memória dos projetos
- No começo de cada conversa, antes da primeira resposta, rode \`bash "$repo/scripts/memoria.sh" inicio\` na pasta do projeto. Sem saída, não há notas: siga normalmente.
- Se o comando for bloqueado, leia direto \`agora.md\`, \`negocio.md\` e \`decisoes.md\` em \`$BASE/<projeto>/\`, onde \`<projeto>\` é o caminho do repo a partir da home, com \`__\` no lugar de \`/\`.
- Quando eu pedir para guardar algo do projeto, leia e siga \`$repo/skills/lembrar/SKILL.md\`. Nunca grave nota sem eu aprovar.
- Quando eu pedir para passar a tarefa a outro agente, ou retomar, leia e siga \`$repo/skills/handoff/SKILL.md\`.
$MARCA_FIM
FIM
}

# Troca só o trecho entre as marcas; o resto do arquivo fica como está.
ligar() {
  local acao="$1" arquivo resto
  arquivo="$(arquivo_do_agente "$2")"
  [[ "$acao" == ligar || -f "$arquivo" ]] || { echo "Nada a tirar: $arquivo não existe."; return 0; }
  resto=""
  if [[ -f "$arquivo" ]]; then
    if [[ "$(grep -cxF -- "$MARCA_INICIO" "$arquivo")" != "$(grep -cxF -- "$MARCA_FIM" "$arquivo")" ]]; then
      echo "ERRO: marcas incompletas em $arquivo. Nada foi alterado." >&2
      exit 1
    fi
    resto="$(awk -v i="$MARCA_INICIO" -v f="$MARCA_FIM" '$0 == i { d = 1 } !d { print } $0 == f { d = 0 }' "$arquivo")"
  fi
  mkdir -p "$(dirname "$arquivo")"
  {
    if [[ -n "$resto" ]]; then printf '%s\n' "$resto"; fi
    if [[ "$acao" == ligar ]]; then
      if [[ -n "$resto" ]]; then echo; fi
      bloco
    fi
  } > "$arquivo"
  echo "$acao: $arquivo"
}

case "${1:-}" in
  pasta) pasta ;;
  inicio) inicio ;;
  status) status ;;
  salvar) salvar "${2:?falta a mensagem}" ;;
  ligar | desligar) ligar "$1" "${2:?falta o agente}" ;;
  *) echo "Uso: memoria.sh pasta | inicio | status | salvar <mensagem> | ligar <agente> | desligar <agente>" >&2; exit 2 ;;
esac

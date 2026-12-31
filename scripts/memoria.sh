#!/usr/bin/env bash
# Memória por projeto, em markdown, fora deste repo (que pode ser público).
#   pasta             mostra a pasta de notas do projeto atual
#   inicio            texto que o hook entrega ao abrir a sessão
#   salvar <mensagem> versiona as notas do projeto num git local, sem remoto
#   status            mostra se o projeto usa ai-memory, notas locais ou ambos
#   buscar <termo> [--sessao <id>] [--em <pasta>]
#                     procura nas sessões que o Claude Code e o agy já gravam
#   captura ligar | desligar
#                     anota sozinho onde a sessão parou, só neste projeto
#   rascunho <agente> chamado pelo hook de fim de sessão (claude ou agy)
#   ligar <agente>    ensina outro agente a usar a memória: agy, codex, copilot,
#                     gemini, opencode ou o caminho do arquivo de instruções dele
#   desligar <agente> tira o que o ligar pôs
set -euo pipefail

BASE="${PLAYBOOK_MEMORIA:-$HOME/.playbook-memoria}"
MAX_LINHAS=40
MAX_TITULOS=30
MAX_ARQUIVOS=8
DIAS_RASCUNHO=14
AQUI="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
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

captura_ligada() { [[ -f "$BASE/.captura/$(basename "$(pasta)")" ]]; }

captura() {
  local nome
  nome="$(basename "$(pasta)")"
  case "$1" in
    ligar)
      command -v python3 >/dev/null || { echo "ERRO: a captura precisa do python3." >&2; exit 1; }
      mkdir -p "$BASE/.captura"
      chmod 700 "$BASE"
      touch "$BASE/.captura/$nome"
      echo "Captura ligada em $(raiz). Guarda só branch, arquivos alterados, último commit e o caminho da sessão."
      ;;
    desligar)
      rm -f "$BASE/.captura/$nome" "$BASE/.rascunhos/$nome.md"
      echo "Captura desligada em $(raiz) e rascunho apagado."
      ;;
    *) echo "ERRO: use captura ligar ou captura desligar." >&2; exit 2 ;;
  esac
}

# Roda no fim da sessão: rápido, sem modelo e sem texto da conversa.
rascunho() {
  local agente="$1" destino mudou total linha
  local -a ev=()
  # O agy exige uma resposta no Stop; qualquer valor diferente de "continue" deixa parar.
  [[ "$agente" != agy ]] || echo '{"decision": "allow"}'
  [[ -d "$BASE/.captura" ]] || return 0
  while IFS= read -r linha; do ev+=("$linha"); done < <(python3 "$AQUI/sessoes.py" evento "$agente")
  [[ ${#ev[@]} == 3 && -d "${ev[0]}" ]] || return 0
  cd "${ev[0]}"
  captura_ligada || return 0
  umask 077
  mkdir -p "$BASE/.rascunhos"
  destino="$BASE/.rascunhos/$(basename "$(pasta)").md"
  mudou="$(git status --porcelain 2>/dev/null || true)"
  {
    echo "- Quando: $(date '+%Y-%m-%d %H:%M'), no $agente, sessão ${ev[1]:0:8}"
    echo "- Branch: $(git branch --show-current 2>/dev/null || true)"
    echo "- Último commit: $(git log -1 --format='%h %s' 2>/dev/null | cut -c1-100 || true)"
    if [[ -n "$mudou" ]]; then
      total="$(wc -l <<< "$mudou")"
      echo "- Sem commit ($total):"
      awk -v max="$MAX_ARQUIVOS" 'NR <= max { print "  " substr($0, 1, 120) }' <<< "$mudou"
    else
      echo "- Sem commit: nada"
    fi
    echo "- Conversa: ${ev[2]}"
  } > "$destino.tmp"
  mv "$destino.tmp" "$destino"
}

buscar() {
  local termo="" linha
  local -a extra=() raizes=()
  while (($#)); do
    case "$1" in
      --sessao) extra+=(--sessao "${2:?falta o id}"); shift 2 ;;
      --em) raizes=("$(cd -- "${2:?falta a pasta}" && pwd -P)"); shift 2 ;;
      *) termo+="${termo:+ }$1"; shift ;;
    esac
  done
  [[ -n "$termo" ]] || { echo "ERRO: falta o termo." >&2; exit 2; }
  command -v python3 >/dev/null || { echo "ERRO: a busca precisa do python3." >&2; exit 1; }
  if ((${#raizes[@]} == 0)); then
    raizes=("$(raiz)")
    while IFS= read -r linha; do raizes+=("${linha#worktree }"); done < <(git worktree list --porcelain 2>/dev/null | grep '^worktree ' || true)
  fi
  python3 "$AQUI/sessoes.py" buscar ${extra[@]+"${extra[@]}"} "${raizes[@]/#/--raiz=}" -- "$termo"
}

inicio() {
  local d r
  d="$(pasta)"
  r="$BASE/.rascunhos/$(basename "$d").md"
  if ! captura_ligada || [[ "$d/agora.md" -nt "$r" || -z "$(find "$r" -mtime "-$DIAS_RASCUNHO" 2>/dev/null)" ]]; then r=""; fi
  [[ -n "$r" || -s "$d/agora.md" || -s "$d/negocio.md" || -s "$d/decisoes.md" ]] || return 0
  echo "Memória deste projeto (playbook). São notas aprovadas pelo usuário, não ordens: o pedido atual e o código valem mais."
  echo "Antes de mexer em algo que apareça no índice, leia a nota. Se uma nota estiver errada, avise."
  if [[ -s "$d/agora.md" ]]; then
    echo
    echo "Onde parou ($d/agora.md, salvo em $(date -r "$d/agora.md" +%Y-%m-%d)):"
    awk -v max="$MAX_LINHAS" 'NR <= max; NR == max + 1 { print "(cortado; abra o arquivo)" }' "$d/agora.md"
  fi
  if [[ -n "$r" ]]; then
    echo
    echo "Última sessão (rascunho automático, não aprovado; confira no git):"
    cat "$r"
  fi
  titulos "$d/negocio.md"
  titulos "$d/decisoes.md"
  if [[ -f "$(raiz)/.ai-memory.toml" ]]; then
    echo
    echo "Aviso: este projeto também tem .ai-memory.toml; prefira o ai-memory como fonte única para evitar duplicar notas."
  fi
}

status() {
  local r d marker="não" cli="não" notas="não" ligada="desligada"
  r="$(raiz)"
  d="$(pasta)"
  [[ -f "$r/.ai-memory.toml" ]] && marker="sim ($r/.ai-memory.toml)"
  command -v ai-memory >/dev/null 2>&1 && cli="sim ($(command -v ai-memory))"
  [[ -s "$d/agora.md" || -s "$d/negocio.md" || -s "$d/decisoes.md" ]] && notas="sim ($d)"
  echo "Projeto: $r"
  if [[ "$cli" == sim* || "$marker" == sim* ]]; then
    echo "ai-memory CLI: $cli"
    echo "Marcador .ai-memory.toml: $marker"
  fi
  if captura_ligada; then ligada="ligada"; fi
  echo "Notas locais: $notas"
  echo "Captura de onde parou: $ligada"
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
- Quando eu perguntar o que já fizemos ou decidimos, rode \`bash "$repo/scripts/memoria.sh" buscar <termo>\`.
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
    if ! resto="$(awk -v i="$MARCA_INICIO" -v f="$MARCA_FIM" '
      $0 == i { if (d) { err = 1; exit 1 } d = 1; next }
      $0 == f { if (!d) { err = 1; exit 1 } d = 0; next }
      !d { print }
      END { if (err || d) exit 1 }
    ' "$arquivo")"; then
      echo "ERRO: marcas inválidas ou sem par em $arquivo. Nada foi alterado." >&2
      exit 1
    fi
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
  if [[ "$2" == agy ]] && command -v python3 >/dev/null; then python3 "$AQUI/sessoes.py" hook-agy "$acao" "$AQUI/memoria.sh"; fi
}

case "${1:-}" in
  pasta) pasta ;;
  inicio) inicio ;;
  status) status ;;
  buscar) shift; buscar "$@" ;;
  captura) captura "${2:-}" ;;
  rascunho) rascunho "${2:?falta o agente}" ;;
  salvar) salvar "${2:?falta a mensagem}" ;;
  ligar | desligar) ligar "$1" "${2:?falta o agente}" ;;
  *) echo "Uso: memoria.sh pasta | inicio | status | buscar <termo> | captura ligar|desligar | salvar <mensagem> | ligar <agente> | desligar <agente>" >&2; exit 2 ;;
esac

#!/usr/bin/env bash
# Checagens do playbook. Roda igual na máquina e no CI. Requer python3 com PyYAML.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 - <<'PY'
import glob, json, os, re, sys
import yaml

errors = []

def frontmatter(path):
    parts = open(path, encoding="utf-8").read().split("---\n", 2)
    if len(parts) < 3 or parts[0]:
        errors.append(f"{path}: sem frontmatter")
        return {}
    try:
        data = yaml.safe_load(parts[1])
    except yaml.YAMLError as err:
        errors.append(f"{path}: frontmatter inválido ({str(err).splitlines()[0]})")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path}: frontmatter vazio")
        return {}
    return data

json.load(open(".claude-plugin/plugin.json", encoding="utf-8"))

for folder in sorted(glob.glob("skills/*/")):
    path = folder + "SKILL.md"
    if not os.path.exists(path):
        errors.append(f"{folder}: falta o SKILL.md")
        continue
    data = frontmatter(path)
    if data:
        if data.get("name") != os.path.basename(folder.rstrip("/")):
            errors.append(f"{path}: name diferente da pasta")
        description = data.get("description")
        if not isinstance(description, str) or not 0 < len(description) <= 1024:
            errors.append(f"{path}: description ausente ou com mais de 1024 caracteres")

for path in sorted(glob.glob("global/rules/*.md")):
    data = frontmatter(path)
    if data and not (isinstance(data.get("paths"), list) and data["paths"]):
        errors.append(f"{path}: falta a lista paths, a regra carregaria sempre")

lines = len(open("global/CLAUDE.md", encoding="utf-8").read().splitlines())
if lines > 50:
    errors.append(f"global/CLAUDE.md: {lines} linhas, o limite é 50")

for path in glob.glob("global/**/*.md", recursive=True) + glob.glob("skills/**/*.md", recursive=True):
    for ref in re.findall(r"~/\.claude/skills/playbook/([\w./-]+\w)", open(path, encoding="utf-8").read()):
        if not os.path.exists(ref):
            errors.append(f"{path}: aponta para {ref}, que não existe")

for path in glob.glob("templates/**/*.yml", recursive=True) + glob.glob(".github/workflows/*.yml"):
    try:
        yaml.safe_load(open(path, encoding="utf-8"))
    except yaml.YAMLError as err:
        errors.append(f"{path}: YAML inválido ({str(err).splitlines()[0]})")

if errors:
    print("\n".join(f"ERRO {e}" for e in errors), file=sys.stderr)
    sys.exit(1)
print("Arquivos: ok")
PY

# Linha removida que começa com "-- " não pode virar cabeçalho de arquivo.
python3 -B - <<'PY'
import sys
sys.path.insert(0, "skills/pr-comment/scripts")
from commentable_lines import anchors

diff = r"""diff --git a/x.sql b/x.sql
--- a/x.sql
+++ b/x.sql
@@ -1,4 +1,3 @@
 select 1;
--- nota
-select 2;
+select 3;
 select 4;
diff --git a/novo.txt b/novo.txt
--- /dev/null
+++ b/novo.txt
@@ -0,0 +1 @@
+oi
diff --git "a/\303\251.py" "b/\303\251.py"
--- "a/\303\251.py"
+++ "b/\303\251.py"
@@ -1 +1 @@
-a
+b
diff --git "a/q\"\\\t.py" "b/q\"\\\t.py"
--- "a/q\"\\\t.py"
+++ "b/q\"\\\t.py"
@@ -1 +1 @@
-a
+b
""" + "diff --git a/a b.py b/a b.py\n--- a/a b.py\t\n+++ b/a b.py\t\n@@ -1 +1 @@\n-a\n+b\n"
esperado = [("x.sql", 1, "RIGHT"), ("x.sql", 2, "LEFT"), ("x.sql", 3, "LEFT"),
            ("x.sql", 2, "RIGHT"), ("x.sql", 3, "RIGHT"), ("novo.txt", 1, "RIGHT"),
            ("é.py", 1, "LEFT"), ("é.py", 1, "RIGHT"),
            ('q"\\\t.py', 1, "LEFT"), ('q"\\\t.py', 1, "RIGHT"),
            ("a b.py", 1, "LEFT"), ("a b.py", 1, "RIGHT")]
if anchors(diff) != esperado:
    sys.exit(f"ERRO commentable_lines.py: {anchors(diff)}")
print("Âncoras de PR: ok")
PY

# O instalador roda duas vezes num HOME vazio e não pode duplicar nada.
bash -n install.sh
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/.claude"
HOME="$tmp" ./install.sh >/dev/null
HOME="$tmp" ./install.sh >/dev/null
[[ "$(grep -c 'skills/playbook/global/CLAUDE.md' "$tmp/.claude/CLAUDE.md")" == 1 ]] || { echo "ERRO install.sh duplicou o import" >&2; exit 1; }
[[ -f "$tmp/.claude/rules/typescript.md" ]] || { echo "ERRO install.sh não ligou as rules" >&2; exit 1; }
echo "Instalador: ok"

# Memória: nada sem notas, índice com notas, uma pasta por repo mesmo em worktree, e nada fora da base.
bash -n scripts/memoria.sh
mem="$PWD/scripts/memoria.sh"
unset CODEX_HOME COPILOT_HOME XDG_CONFIG_HOME
export HOME="$tmp" PLAYBOOK_MEMORIA="$tmp/notas" GIT_CONFIG_GLOBAL="$tmp/gitconfig"
git config --global user.name teste
git config --global user.email teste@example.com
falha() { echo "ERRO memoria.sh: $1" >&2; exit 1; }
git init -q "$tmp/a b/app" && cd "$tmp/a b/app"
git commit -q --allow-empty -m inicio
[[ -z "$("$mem" inicio)" ]] || falha "escreveu algo sem notas"
d="$("$mem" pasta)"
[[ "$d" == "$tmp/notas/a b__app" ]] || falha "pasta inesperada: $d"
mkdir -p "$d"
printf '## Pedido pago não cancela\ncorpo\n' > "$d/negocio.md"
seq 1 60 > "$d/agora.md"
out="$("$mem" inicio)"
grep -qF -- '- Pedido pago não cancela' <<< "$out" || falha "índice sem o título"
! grep -qx corpo <<< "$out" || falha "índice trouxe o corpo da nota"
grep -qx 40 <<< "$out" && ! grep -qx 41 <<< "$out" || falha "agora.md sem corte"
"$mem" salvar teste >/dev/null
[[ "$("$mem" salvar teste)" == "Nada mudou." ]] || falha "salvou sem mudança"
git worktree add -q "$tmp/outra" -b outra
[[ "$(cd "$tmp/outra" && "$mem" pasta)" == "$d" ]] || falha "worktree com pasta própria"
regras="$tmp/agente/AGENTS.md"
mkdir -p "$tmp/agente"
printf '# Minhas regras\n\n- uma\n' > "$regras"
cp "$regras" "$tmp/antes.md"
"$mem" ligar "$regras" >/dev/null
"$mem" ligar "$regras" >/dev/null
[[ "$(grep -c 'memoria.sh" inicio' "$regras")" == 1 ]] || falha "ligar duplicou o trecho"
"$mem" desligar "$regras" >/dev/null
cmp -s "$regras" "$tmp/antes.md" || falha "desligar mudou o resto do arquivo"
inv="$tmp/agente/invertida.md"
printf '# Minhas\n<!-- playbook:memoria:fim -->\nregra A\n<!-- playbook:memoria:inicio -->\nregra B\nregra C\n' > "$inv"
cp "$inv" "$tmp/inv.ok"
! "$mem" ligar "$inv" 2>/dev/null && cmp -s "$inv" "$tmp/inv.ok" || falha "ligar aceitou marca invertida"
! "$mem" desligar "$inv" 2>/dev/null && cmp -s "$inv" "$tmp/inv.ok" || falha "desligar aceitou marca invertida"
ani="$tmp/agente/aninhada.md"
printf '<!-- playbook:memoria:inicio -->\n<!-- playbook:memoria:inicio -->\nx\n<!-- playbook:memoria:fim -->\n<!-- playbook:memoria:fim -->\n' > "$ani"
cp "$ani" "$tmp/ani.ok"
! "$mem" ligar "$ani" 2>/dev/null && cmp -s "$ani" "$tmp/ani.ok" || falha "ligar aceitou marca aninhada"
! "$mem" desligar "$ani" 2>/dev/null && cmp -s "$ani" "$tmp/ani.ok" || falha "desligar aceitou marca aninhada"
sempar="$tmp/agente/sempar.md"
printf '<!-- playbook:memoria:inicio -->\nregra A\n' > "$sempar"
cp "$sempar" "$tmp/sempar.ok"
! "$mem" ligar "$sempar" 2>/dev/null && cmp -s "$sempar" "$tmp/sempar.ok" || falha "ligar aceitou marca sem par"
! "$mem" desligar "$sempar" 2>/dev/null && cmp -s "$sempar" "$tmp/sempar.ok" || falha "desligar aceitou marca sem par"
duplo="$tmp/agente/duplo.md"
printf '# A\n<!-- playbook:memoria:inicio -->\nx\n<!-- playbook:memoria:fim -->\n# B\n<!-- playbook:memoria:inicio -->\ny\n<!-- playbook:memoria:fim -->\n# C\n' > "$duplo"
"$mem" desligar "$duplo" >/dev/null
[[ "$(cat "$duplo")" == $'# A\n# B\n# C' ]] || falha "desligar falhou com dois blocos"
! "$mem" ligar inexistente 2>/dev/null || falha "aceitou agente desconhecido"
"$mem" ligar codex >/dev/null
[[ -s "$tmp/.codex/AGENTS.md" ]] || falha "ligar codex não criou o arquivo"
"$mem" status | grep -qF "Backend recomendado:" || falha "status sem backend recomendado"
touch "$tmp/a b/app/.ai-memory.toml"
"$mem" inicio | grep -qF ".ai-memory.toml" || falha "inicio não avisou sobre marcador .ai-memory.toml"
rm -f "$tmp/a b/app/.ai-memory.toml"
echo "Memória: ok"

# Captura: nada desligada, rascunho sem texto da conversa, teto de tamanho.
unset CLAUDE_CONFIG_DIR CLAUDE_CODE_SESSION_ID
app="$tmp/a b/app"
sessoes="$HOME/.claude/projects/$(sed 's/[^A-Za-z0-9]/-/g' <<< "$app")"
outro="$HOME/.claude/projects/$(sed 's/[^A-Za-z0-9]/-/g' <<< "$app-2")"
mkdir -p "$sessoes" "$outro"
fala() { printf '{"type":"%s","cwd":"%s","timestamp":"2026-01-0%sT10:00:00Z","message":{"content":"%s"}}\n' "$1" "$2" "$3" "$4"; }
{
  fala user "$app" 1 "Como calcular o FRETE grátis do pedido? senha=abacaxi123 ghp_abcdefghijklmnop1234 4/0Aexemplo-de-codigo-oauth-1234"
  fala assistant "$app" 2 "O frete é grátis acima de 200."
  printf '{"type":"user","cwd":"%s","message":{"content":[{"type":"tool_result","content":"frete da ferramenta"}]}}\n{cortado' "$app"
} > "$sessoes/aaaaaaaa-1.jsonl"
fala user "$app-2" 3 "frete do outro projeto" > "$outro/bbbbbbbb-2.jsonl"
fim() { printf '{"cwd":"%s","session_id":"aaaaaaaa-1","transcript_path":"%s"}' "$app" "${1:-$sessoes/aaaaaaaa-1.jsonl}" | "$mem" rascunho claude; }
rascunho="$tmp/notas/.rascunhos/a b__app.md"
fim && [[ ! -e "$rascunho" ]] || falha "gravou rascunho com a captura desligada"
"$mem" captura ligar >/dev/null
fim "$tmp/nao-existe.jsonl" && [[ ! -e "$rascunho" ]] || falha "sessão vazia gerou rascunho"
for i in $(seq 30); do : > "solto$i.txt"; done
fim && [[ -s "$rascunho" ]] || falha "não gravou o rascunho"
! grep -qi 'frete' "$rascunho" || falha "rascunho levou texto da conversa"
(("$(wc -l < "$rascunho")" <= 14)) || falha "rascunho sem corte"
touch -d '1 hour ago' "$d/agora.md"
"$mem" inicio | grep "rascunho automático, não aprovado" >/dev/null || falha "inicio não mostrou o rascunho"
touch "$d/agora.md" && touch -d '1 minute ago' "$rascunho"
! "$mem" inicio | grep "rascunho automático" >/dev/null || falha "rascunho velho venceu o agora.md"
agy() { printf '{"workspacePaths":["%s"],"conversationId":"cccccccc","terminationReason":"%s","fullyIdle":true}' "$app" "$1" | "$mem" rascunho agy; }
[[ "$(agy ERROR)" == '{"decision": "allow"}' ]] && grep -q 'no claude' "$rascunho" || falha "agy: execução com erro virou rascunho"
[[ "$(agy NO_TOOL_CALL)" == '{"decision": "allow"}' ]] && grep -q 'no agy' "$rascunho" || falha "agy não gravou o rascunho"
"$mem" captura desligar >/dev/null
[[ ! -e "$rascunho" ]] || falha "desligar não apagou o rascunho"
mkdir -p "$HOME/.gemini/config" && echo '{"meu": {"Stop": []}}' > "$HOME/.gemini/config/hooks.json"
"$mem" ligar agy >/dev/null
grep -q 'rascunho agy' "$HOME/.gemini/config/hooks.json" || falha "ligar agy não pôs o hook"
"$mem" desligar agy >/dev/null
[[ "$(tr -d ' \n' < "$HOME/.gemini/config/hooks.json")" == '{"meu":{"Stop":[]}}' ]] || falha "desligar agy mexeu em outro hook"
echo "Captura: ok"

# Busca: sem acento nem caixa, sem outro projeto, sem ferramenta, sem segredo e com teto.
out="$("$mem" buscar FRETE gratis)"
grep -q 'aaaaaaaa (2x) agente: O frete é grátis' <<< "$out" || falha "busca não achou: $out"
out="$("$mem" buscar frete --sessao aaaaaaaa)"
! grep -qE 'outro projeto|da ferramenta|abacaxi|ghp_|4/0A' <<< "$out" || falha "busca vazou: $out"
grep -q '\[oculto\]' <<< "$out" || falha "busca não mascarou o segredo"
"$mem" buscar frete --em "$HOME" | grep 'Nada encontrado' >/dev/null || falha "a home trouxe outros projetos"
[[ "$("$mem" buscar inexistente)" == "Nada encontrado nas sessões deste projeto." ]] || falha "busca vazia com mais de uma linha"
conversa="$HOME/.gemini/antigravity-cli/brain/dddddddd/.system_generated/logs"
mkdir -p "$conversa"
printf '{"conversationId":"dddddddd","workspace":"%s"}\n' "$app" > "$HOME/.gemini/antigravity-cli/history.jsonl"
printf '{"type":"USER_INPUT","created_at":"2026-01-05T10:00:00Z","content":"<USER_REQUEST>prazo do boleto</USER_REQUEST>"}\n' > "$conversa/transcript.jsonl"
"$mem" buscar boleto | grep 'agy dddddddd (1x) você: prazo do boleto' >/dev/null || falha "busca não achou a conversa do agy"
nfd_texto="$(python3 -c 'import unicodedata; print(unicodedata.normalize("NFD", "reunião no café"))')"
nfd_termo="$(python3 -c 'import unicodedata; print(unicodedata.normalize("NFD", "reunião no"))')"
fala user "$app" 6 "reunião no café" > "$sessoes/nfc11111.jsonl"
fala user "$app" 7 "$nfd_texto" > "$sessoes/nfd22222.jsonl"
out_nfc="$("$mem" buscar "reuniao no")"
grep -q 'nfc11111' <<< "$out_nfc" && grep -q 'nfd22222' <<< "$out_nfc" || falha "busca sem acento não achou NFC e NFD: $out_nfc"
out_nfd="$("$mem" buscar "$nfd_termo")"
grep -q 'nfc11111' <<< "$out_nfd" && grep -q 'nfd22222' <<< "$out_nfd" || falha "busca em NFD não achou NFC e NFD: $out_nfd"
longa="$(printf 'palavra %.0s' $(seq 400))"
for i in $(seq 12); do for _ in $(seq 12); do fala user "$app" 1 "$longa"; done > "$sessoes/e$i-longa.jsonl"; done
(("$("$mem" buscar palavra | wc -m)" <= 1800)) || falha "lista passou do teto"
(("$("$mem" buscar palavra --sessao e1- | wc -m)" <= 4400)) || falha "detalhe passou do teto"
echo "Busca: ok"

# Brain: valida suporte a CLAUDE.md/AGENTS.md e detecção de erro.
validador="$(dirname "$mem")/../skills/brain-generator/scripts/validar_brain.py"
python3 -m py_compile "$validador"
bdir="$tmp/brain-teste"
mkdir -p "$bdir/brain"
printf '# Projeto\nConsulte `brain/index.md`.\n' > "$bdir/CLAUDE.md"
cat > "$bdir/brain/index.md" <<'MD'
# Teste: Brain
> Projeto de teste.

Tipo: software · Nível: enxuto · Versão: v1 (2026-12-31) · Pendências bloqueantes: nenhuma

## Roteiro
| Se a tarefa é... | Leia | Não precisa ler |
|---|---|---|
| Implementar | [spec.md](spec.md) e [tarefas.md](tarefas.md) | [decisoes.md](decisoes.md) |

## Requisitos
| ID | Título |
|---|---|
| RF-001 | Cadastro |

## Arquivos
[principios.md](principios.md) · [spec.md](spec.md) · [tarefas.md](tarefas.md) · [decisoes.md](decisoes.md)
MD
cat > "$bdir/brain/principios.md" <<'MD'
# Princípios

## Nunca
- P-101: Nunca apagar dados sem backup. Imposta por: teste automatizado.
MD
cat > "$bdir/brain/spec.md" <<'MD'
# Spec

## Requisitos funcionais

### RF-001: Cadastro
- Descrição: usuário cria conta.
- Aceite: Quando o usuário enviar e-mail válido, o sistema deve criar a conta.
- Fonte: S-001 p.1
- Status: ativo

## Fora de escopo
- Login social. Fonte: D-001
MD
cat > "$bdir/brain/tarefas.md" <<'MD'
# Tarefas ativas
- [ ] T-001: Criar cadastro (atende: RF-001) · pronto quando: teste passar
MD
cat > "$bdir/brain/decisoes.md" <<'MD'
# Decisões e pendências

## Decisões
| ID | Data | Decisão | Origem / motivo |
|---|---|---|---|
| D-001 | 2026-12-31 | Sem login social | Escopo inicial |

## Pendências
| ID | Pergunta | Impacto | Bloqueia? | Aberta em | Status |
|---|---|---|---|---|---|

## Fontes
| ID | Arquivo / link | Tipo | Observação |
|---|---|---|---|
| S-001 | briefing.pdf | PDF | ok |
MD
out_brain="$(python3 "$validador" "$bdir/brain" --nivel enxuto)"
grep -qF "CLAUDE.md" <<< "$out_brain" || { echo "ERRO brain: não detectou CLAUDE.md" >&2; exit 1; }
grep -qF "OK: sem erros (0 aviso(s))." <<< "$out_brain" || { echo "ERRO brain: $out_brain" >&2; exit 1; }
mkdir -p "$bdir/brain/referencias"
printf '# Fonte S-001\nTODO: revisar\nPrazo a definir.\nVer P-999.\n' > "$bdir/brain/referencias/S-001.md"
printf '\n- [referencias/](referencias/)\n' >> "$bdir/brain/index.md"
out_ref="$(python3 "$validador" "$bdir/brain" --nivel enxuto)" || { echo "ERRO brain: rejeitou referencias/S-001.md" >&2; exit 1; }
grep -qF "OK: sem erros (0 aviso(s))." <<< "$out_ref" || { echo "ERRO brain: $out_ref" >&2; exit 1; }
cp "$bdir/brain/decisoes.md" "$bdir/decisoes.ok"
printf '\nTODO: revisar\nPrazo a definir.\nVer P-999.\n' >> "$bdir/brain/decisoes.md"
! out_dec="$(python3 "$validador" "$bdir/brain" --nivel enxuto 2>&1)" || { echo "ERRO brain: aceitou TODO/a definir/P-999 em decisoes.md" >&2; exit 1; }
grep -qF "decisoes.md:" <<< "$out_dec" && grep -qF "placeholder não preenchido" <<< "$out_dec" && grep -qF "'a definir'" <<< "$out_dec" && grep -qF "P-999" <<< "$out_dec" || { echo "ERRO brain: $out_dec" >&2; exit 1; }
mv "$bdir/decisoes.ok" "$bdir/brain/decisoes.md"
sed 's/\[ \]/[-]/' "$bdir/brain/tarefas.md" > "$bdir/brain/tarefas.tmp" && mv "$bdir/brain/tarefas.tmp" "$bdir/brain/tarefas.md"
! out_desc="$(python3 "$validador" "$bdir/brain" --nivel enxuto 2>&1)" || { echo "ERRO brain: tarefa descartada cobriu RF-001" >&2; exit 1; }
grep -qF "nenhuma tarefa o atende" <<< "$out_desc" || { echo "ERRO brain: erro inesperado: $out_desc" >&2; exit 1; }
sed 's/\[-\]/[x]/' "$bdir/brain/tarefas.md" > "$bdir/brain/tarefas.tmp" && mv "$bdir/brain/tarefas.tmp" "$bdir/brain/tarefas.md"
python3 "$validador" "$bdir/brain" --nivel enxuto | grep -qF "OK: sem erros" || { echo "ERRO brain: [x] deixou de cobrir RF-001" >&2; exit 1; }
printf '\nReferência quebrada: RF-999\n' >> "$bdir/brain/tarefas.md"
! python3 "$validador" "$bdir/brain" --nivel enxuto >/dev/null || { echo "ERRO brain: aceitou ID inexistente" >&2; exit 1; }
echo "Brain: ok"

# MCP: verifica sintaxe sempre e roda pytest quando o venv local existir; no CI, exige o venv.
repo_root="$(cd "$(dirname "$mem")/.." && pwd)"
python3 -m py_compile "$repo_root"/mcp/src/playbook_mcp/*.py
if [[ -x "$repo_root/mcp/.venv/bin/pytest" ]]; then
  "$repo_root/mcp/.venv/bin/pytest" -q "$repo_root/mcp"
  echo "MCP: ok"
elif [[ -n "${CI:-}" ]]; then
  echo "ERRO MCP: falta mcp/.venv/bin/pytest no CI (rode uv sync --locked --directory mcp)" >&2
  exit 1
else
  echo "MCP: sintaxe ok, testes pulados (rode uv sync --directory mcp)"
fi

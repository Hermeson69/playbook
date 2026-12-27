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
        tools = data.get("allowed-tools") or []
        if isinstance(tools, str):
            tools = re.split(r",\s*", tools)
        if "Bash" in tools:
            errors.append(f"{path}: allowed-tools libera qualquer Bash, use Bash(comando) ou tire")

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

diff = """diff --git a/x.sql b/x.sql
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
"""
esperado = [("x.sql", 1, "RIGHT"), ("x.sql", 2, "LEFT"), ("x.sql", 3, "LEFT"),
            ("x.sql", 2, "RIGHT"), ("x.sql", 3, "RIGHT"), ("novo.txt", 1, "RIGHT")]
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
! "$mem" ligar inexistente 2>/dev/null || falha "aceitou agente desconhecido"
"$mem" ligar codex >/dev/null
[[ -s "$tmp/.codex/AGENTS.md" ]] || falha "ligar codex não criou o arquivo"
"$mem" status | grep -qF "Backend recomendado:" || falha "status sem backend recomendado"
touch "$tmp/a b/app/.ai-memory.toml"
"$mem" inicio | grep -qF ".ai-memory.toml" || falha "inicio não avisou sobre marcador .ai-memory.toml"
rm -f "$tmp/a b/app/.ai-memory.toml"
echo "Memória: ok"

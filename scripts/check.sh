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

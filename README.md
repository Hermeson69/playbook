# playbook

Minhas regras e skills para o Claude Code, usadas em todos os projetos.

## Instalar

O repo precisa ficar em `~/.claude/skills/playbook`.

```bash
git clone <url-do-repo> ~/.claude/skills/playbook
~/.claude/skills/playbook/install.sh
```

O `install.sh` importa o `global/CLAUDE.md` no `~/.claude/CLAUDE.md` e cria o symlink `~/.claude/rules`. Pode rodar mais de uma vez. No Windows, symlink exige admin ou modo desenvolvedor.

As skills carregam direto da pasta, com prefixo: `/playbook:nome-da-skill`.

## Onde cada conteúdo entra

| Conteúdo | Lugar |
|---|---|
| Vale em toda conversa | `global/CLAUDE.md` (até 50 linhas) |
| Vale para um tipo de arquivo | `global/rules/` com `paths` |
| Passo a passo de uma tarefa | `skills/` |
| Só existe em um projeto | `CLAUDE.md` daquele projeto |

Modelos prontos em `templates/`: `CLAUDE.projeto.md` e `pull-request.md`.

Só entra regra que o Claude errou ou que já foi explicada duas vezes. Nunca segredo, token ou dado de cliente.

## Desinstalar

1. Apague a linha `@~/.claude/skills/playbook/global/CLAUDE.md` do `~/.claude/CLAUDE.md`.
2. Remova o symlink: `rm ~/.claude/rules`.
3. Apague a pasta `~/.claude/skills/playbook`.

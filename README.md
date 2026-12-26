# playbook

Minhas regras e skills para o Claude Code, usadas em todos os projetos.

## Instalar

O repo pode ficar em qualquer pasta. O `install.sh` liga ele ao Claude Code:

```bash
git clone <url-do-repo> ~/Projetos/rules
~/Projetos/rules/install.sh
```

Ele cria os symlinks `~/.claude/skills/playbook` e `~/.claude/rules` e importa o `global/CLAUDE.md` no `~/.claude/CLAUDE.md`. Pode rodar mais de uma vez e para se houver conflito. No Windows, symlink exige admin ou modo desenvolvedor.

Edite sempre os arquivos na pasta do repo, não pelos symlinks.

As skills carregam direto da pasta, com prefixo: `/playbook:nome-da-skill`.

Depois de corrigir o Claude numa conversa, rode `/playbook:aprender`: ele propõe as regras novas e só grava as que você aprovar.

## Onde cada conteúdo entra

| Conteúdo | Lugar |
|---|---|
| Vale em toda conversa | `global/CLAUDE.md` (até 50 linhas) |
| Vale para um tipo de arquivo | `global/rules/` com `paths` |
| Passo a passo de uma tarefa | `skills/` |
| Só existe em um projeto | `CLAUDE.md` daquele projeto |

Modelos prontos em `templates/`: `CLAUDE.projeto.md`, `pull-request.md` e `workflows/eas-build-submit.yml`.

Só entra regra que o Claude errou ou que já foi explicada duas vezes. Nunca segredo, token ou dado de cliente.

## Desinstalar

1. Apague a linha `@~/.claude/skills/playbook/global/CLAUDE.md` do `~/.claude/CLAUDE.md`.
2. Remova os symlinks: `rm ~/.claude/rules ~/.claude/skills/playbook`.
3. Apague a pasta do repo, se quiser.

---
name: git-pr
description: 'Gerencia PRs, issues no GitHub e limpeza pós-merge. Use antes de abrir ou editar PR, escrever título ou body de PR, comentar, ler ou fechar issue, e para limpar branches depois do merge.'
---

# PR, issue e workarounds do `gh`

Use sempre antes de abrir ou editar PR, comentar ou fechar issue no GitHub.

## Template e título de PR

- Leia o modelo em `~/.claude/skills/playbook/templates/pull-request.md` e mantenha a ordem das seções.
- Título no formato `tipo(escopo): descrição` em minúsculas, imperativo e sem ponto final; título e corpo do PR em português, salvo convenção própria do repositório no `CLAUDE.md` dele.
- Base: branch de integração do repositório (`dev`, se existir). PR empilhado aponta para a branch anterior e informa a ordem de merge na NOTA.
- A tabela `Tem Script? | Novas Env Vars` é a primeira linha do body, com valores `Sim` ou `Não`.
- O bloco `> :warning: **NOTA**` resume o que importa antes do merge (migration, ordem de PR empilhado, restrição, o que não foi testado).
- Preencha sempre as três listas finais (`Novas Variáveis de Ambiente`, `Novos Scripts e/ou Tarefas de Background`, `Novas Dependências`), mesmo com `Nenhuma`.
- Em "Validação local executada", liste apenas o que realmente rodou e diga explicitamente o que não foi executado.
- Nunca termine o PR com selo de ferramenta ou atribuição de IA.
- Ao trabalhar a partir de uma issue com checklist, marque cada `- [x]` assim que a fase terminar.

## Keyword de fechamento de issue

O GitHub só fecha issue com keyword em inglês (`close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved`). Escrever "Fecha #123" é apenas prosa e deixa a issue aberta.

Use a keyword inglesa em linha própria mantendo o resto do body em PT-BR:

```markdown
Closes #123
```

## Depois do merge

Só faça merge quando o usuário pedir. Com o PR mergeado, limpe na mesma hora, nesta ordem:

1. Confirme: `gh api /repos/<owner>/<repo>/pulls/<num> --jq .merged` devolve `true`.
2. PR empilhado em cima dessa branch: mude a base dele **antes** de apagar, senão ele pode ser fechado.
   ```bash
   gh pr list --base <branch> --json number,title
   gh api -X PATCH /repos/<owner>/<repo>/pulls/<num-do-empilhado> -f base=<base>
   ```
3. Apague no GitHub, pelo nome exato: `gh api -X DELETE /repos/<owner>/<repo>/git/refs/heads/<branch>`.
4. Atualize e apague a local:
   ```bash
   git switch <base> && git pull --ff-only && git fetch --prune
   git worktree remove <dir>   # se a branch tinha worktree
   git branch -d <branch>
   ```
   Se o `-d` recusar (squash ou rebase), confira que a branch não tem commit fora do PR antes de usar `-D`.

Numa pilha, faça merge de baixo para cima e repita os passos a cada PR. Nunca apague `main`, `dev` ou a branch de integração.

## Workaround para Projects classic deprecado

Em repositórios com GitHub Projects (classic) ainda habilitado, `gh pr edit`, `gh issue view` e `gh issue close` falham com erro GraphQL citando `projectCards`.

Quando isso acontecer, troque imediatamente para a API REST:

```bash
gh api -X PATCH /repos/<owner>/<repo>/pulls/<num> \
  -f title="<novo título>" \
  -F body=@<arquivo-do-body.md> \
  --jq '{number, title, html_url}'
```

Notas:
- Use `-F body=@<arquivo>` (com `@`) para ler o conteúdo do arquivo; com `-f`, o texto `@<arquivo>` vai literal.
- Use `-f` para strings simples (`title`, `state`, `base`).
- Para conferir depois: `gh api /repos/<owner>/<repo>/pulls/<num> --jq '.title, .body'`.

Para issues:

```bash
gh api /repos/<owner>/<repo>/issues/<num> --jq '.title, "---", .body'
gh api -X POST /repos/<owner>/<repo>/issues/<num>/comments -F body=@<arquivo-comentario.md>
gh api -X PATCH /repos/<owner>/<repo>/issues/<num> -f state=closed -f state_reason=completed
```

`state_reason` aceita `completed`, `not_planned` ou `reopened`.

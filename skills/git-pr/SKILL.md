---
name: git-pr
description: Use antes de abrir ou editar PR, escrever título ou body de PR, comentar, ler ou fechar issue no GitHub. Traz o template global de PR em PT-BR, a keyword de fechamento em inglês e o workaround REST para o erro de Projects classic no gh pr edit / gh issue view|close.
---

# PR, issue e workarounds do `gh`

Use sempre antes de abrir ou editar PR, comentar ou fechar issue no GitHub.

## Template e título de PR

- Leia o modelo em `~/.claude/skills/playbook/templates/pull-request.md` e mantenha a ordem das seções.
- Título padrão: `<tipo>: <descrição em minúsculas>` (Conventional Commits), salvo convenção própria do repositório no `CLAUDE.md` dele.
- A tabela `Tem Script? | Novas Env Vars` é a primeira linha do body, com valores `Sim` ou `Não`.
- O bloco `> :warning: **NOTA**` resume o que importa antes do merge (migration, ordem de PR empilhado, restrição, o que não foi testado).
- Preencha sempre as três listas finais (`Novas Variáveis de Ambiente`, `Novos Scripts e/ou Tarefas de Background`, `Novas Dependências`), mesmo com `Nenhuma`.
- Em "Validação local executada", liste apenas o que realmente rodou e diga explicitamente o que não foi executado.
- Nunca termine o PR com selo de ferramenta ou atribuição de IA.

## Keyword de fechamento de issue

O GitHub só fecha issue com keyword em inglês (`close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved`). Escrever "Fecha #123" é apenas prosa e deixa a issue aberta.

Use a keyword inglesa em linha própria mantendo o resto do body em PT-BR:

```markdown
Closes #123
```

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

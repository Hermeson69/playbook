---
paths:
  - "**/*.{py,ts,tsx,js,jsx,dart,md}"
  - ".github/**"
---
# Workflow, Git, revisão de código e hábitos
O que o projeto já usa vence estas regras.

## Causa raiz e qualidade
- Ao corrigir um bug, rastreie de onde vem o dado ou estado inválido e conserte na origem. Não mascare sintoma com `try/except` largo, `continue` que descarta, fallback que devolve tudo ou apenas logar e seguir.
- Pergunte "por que esse valor chegou assim?" antes de "como impeço o erro?".

## Git, worktrees e trabalho paralelo
- Nunca faça `git push --force` ou `--force-with-lease` em `main`, `dev`, `develop` ou qualquer branch compartilhada. Só é aceitável `--force-with-lease` em branch própria e isolada de PR.
- Use um `git worktree` por tarefa/agente paralelo. Ao concluir e fazer merge/push, remova o worktree (`git worktree remove <dir>`), apague a branch pelo nome exato (nunca por prefixo/grep) e rode `git worktree prune`. Antes de apagar uma branch, confirme `git merge-base --is-ancestor <tip> origin/<base>`.
- Worktree isola arquivos e `HEAD`, mas não isola tudo:
  - `git stash` é compartilhado entre worktrees (prefira commit WIP ou `stash push -m` + `apply <sha>`).
  - Browser MCP, portas de dev/preview e scratchpad podem colidir entre agentes paralelos. Dê porta e nome de arquivo únicos a cada agente e confira os `Closes` de cada PR após criar.
- Branches paralelas colidem em arquivos lineares sem gerar conflito no git: confira sempre `alembic heads` (deve retornar apenas um), seções do `CHANGELOG.md` e número de versão antes de abrir/mergear o segundo PR.

## Issues e pull requests
- Keyword de fechamento do GitHub funciona só em inglês (`Closes #123`, `Fixes #123`, `Resolves #123`) em linha própria.
- Ao executar uma issue com checklist (`- [ ]`), marque cada item como concluído (`- [x]`) assim que a fase terminar e estiver verificada no código.
- Se `gh pr edit`, `gh issue view` ou `gh issue close` falharem por deprecação de Projects classic, use a API REST (`gh api`).

## Formato de code review (quando pedido para avaliar código)
- Sem emojis e sem elogio genérico antes de listar bugs.
- Abertura em uma linha com link clicável `arquivo:linha`.
- `## Bugs`: apenas falhas reais, numeradas, com severidade (`crítico` para falha imediata em produção), snippet curto, consequência concreta e linha `Correção:`.
- `## Outros pontos`: melhorias e riscos não bloqueantes (numeração contínua).
- `## Versão sugerida`: bloco completo pronto para aplicar.
- `## Resumo`: 1 a 2 frases com veredicto direto e contagem de bugs com links.

## Comentários inline em PR
- Sem emojis. Poste uma única review agrupada (`event: "COMMENT"`), não comentários soltos.
- Corpo geral da review em uma linha neutra (ex.: "Segue algumas observações que percebi revisando o código."). O conteúdo técnico fica nos comentários inline.
- Cada comentário inline traz header curto (`arquivo:metodo` ou `arquivo:linha`), trecho quando útil, referências cruzadas explícitas (`path:linha`) e classificação clara (bloqueante vs sugestão vs observação menor).

## Verificação de achados de subagente
- Nunca repasse achados de subagentes em bloco. Antes de publicar ou reportar, confirme os mais graves diretamente no código:
  - Contrato de serviço externo: leia o endpoint real em vez de supor o status.
  - "É regressão": compare com `origin/<base>`.
  - "Não é hipotético": confira a fonte citada (prompt, docstring, migration).
  - Descarte o que o autor já declarou no corpo do PR ou no código.
- Classifique cada achado como confirmado, enfraquecido ou derrubado.

## Prosa limpa
- Em qualquer texto voltado a pessoas (respostas, README, docs, bodies de PR, issues), evite travessão, meia-risca e dashes tipográficos. Use vírgula, parênteses, dois-pontos, ponto ou palavras ("de 50 a 150 ms").

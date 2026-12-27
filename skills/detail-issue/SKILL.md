---
name: detail-issue
description: Expande uma issue curta do GitHub/GitLab em uma especificação detalhada e ancorada no código. Dispara quando o usuário pedir "detalhar uma issue", "detalhar essa issue", "analisar e detalhar", "expandir a issue", "detail this issue", "flesh out the issue", ou colar um link/número de issue pedindo mais detalhe. Investiga o código, expõe defeitos, pergunta decisões de produto, escreve o body em PT-BR e atualiza a issue.
allowed-tools:
  - Bash
  - Read
  - Grep
  - Glob
  - AskUserQuestion
---

# detail-issue

Transforma uma issue curta em uma especificação ancorada em `arquivo:linha`, pronta para implementação sem reinvestigação. Prosa e body da issue sempre em PT-BR.

## Fluxo

1. **Ler a issue** (incluindo comentários):
   ```bash
   gh issue view <num> --repo <owner>/<repo> --json number,title,body,labels,author,assignees,comments
   ```
   Se `gh issue view` falhar por Projects classic deprecado, use:
   ```bash
   gh api /repos/<owner>/<repo>/issues/<num> --jq '.title, "---", .body'
   ```
2. **Investigar o código (obrigatório)**: mapeie o fluxo com `arquivo:linha`, leia os 2 a 4 arquivos mais críticos e confira assinaturas reais antes de propor qualquer mudança.
3. **Identificar defeitos com precisão**: descreva o comportamento atual (`arquivo:linha`), diferencie "feature ausente" de "feature errada" e aponte bugs latentes adjacentes.
4. **Perguntar decisões de produto**: qualquer decisão não derivável do código vai para o usuário (2 a 4 perguntas focadas, opção recomendada primeiro). Não pergunte se o plano está pronto.
5. **Escrever o body** (nesta ordem):
   - `## Resumo` (obrigatório e primeiro: apenas o problema em linguagem simples, sem `arquivo:linha` e sem solução).
   - `## Contexto`
   - `## Comportamento atual` + `### Defeitos` (com `arquivo:linha`).
   - `## Solução proposta` (`### A.`, `### B.`, ...).
   - `## Arquivos afetados` (tabela Arquivo | Mudança).
   - `## Passos de implementação` (obrigatório quando há código; blocos isolados, bloco `0` para bloqueios, último bloco `Fechamento` com docs, testes e spin-offs; nunca duplique os critérios de aceite).
   - `## Critérios de aceite` (resultados observáveis e casos de borda).
   - `## Fora de escopo` (somente quando algo foi cortado explicitamente).
   Verifique se todo caminho citado nos passos realmente existe antes de escrever.
6. **Atualizar a issue** com arquivo temporário no scratchpad:
   ```bash
   gh issue edit <num> --repo <owner>/<repo> --title "<título claro>" --body-file <tmpfile>
   ```
   Em caso de erro de Projects classic:
   ```bash
   gh api -X PATCH /repos/<owner>/<repo>/issues/<num> -f title="<título>" -F body=@<tmpfile> --jq '{number, title, html_url}'
   ```
7. **Reportar e oferecer implementar**: resuma o escopo detalhado e só comece a codar quando pedido.

## Não faça

- Não escreva especificação de memória sem ler o código.
- Não invente decisão de produto.
- Não use o template de PR em uma issue.
- Não coloque a solução dentro de `## Resumo`.
- Não confunda passos de implementação (ações) com critérios de aceite (resultados observáveis).

---
name: pr-comment
description: "Posta os achados de uma revisão como comentários inline no PR do GitHub, ancorados nas linhas, em tom direto e um parágrafo curto por comentário. Dispara quando o usuário pedir \"comenta no PR\", \"posta os comentários\", \"manda os achados pro PR\", \"comenta inline\", \"deixa review no PR\". Não faz a revisão: recebe achados prontos e os publica."
argument-hint: "<PR_NUMBER|link> (opcional; sem argumento usa o PR da branch atual)"
allowed-tools:
  - Bash
  - Read
  - Grep
---

# pr-comment

Publica achados de revisão já produzidos como **comentários inline** num PR do GitHub. Se não houver achados na conversa, pergunte qual revisão publicar em vez de inventar.

## Tom

Cada comentário tem **um parágrafo de 1 a 5 linhas**, em PT-BR, sem emojis, sem bullets, sem títulos, sem bloco de código longo (trecho curto inline é aceito).

- Descreva o efeito concreto, não a culpa.
- Feche com uma saída acionável (a linha, o helper existente, o teste faltante).
- Pergunte quando for dúvida real; afirme quando for bug confirmado.
- Elogio só quando carrega informação útil. Sem "Ótimo PR!" nem encerramentos genéricos.

## Passo a passo

1. **Resolver o PR e o repo alvo**:
   ```bash
   gh pr view --json number,headRepositoryOwner,headRepository --jq '.number'
   gh repo view --json nameWithOwner --jq .nameWithOwner
   ```
2. **Levantar as linhas ancoráveis (obrigatório)**:
   O GitHub devolve `422` sem dizer qual âncora errou quando a linha não está no diff. Rode antes:
   ```bash
   python3 ~/.claude/skills/playbook/skills/pr-comment/scripts/commentable_lines.py <owner/repo> <pr> [trecho_do_path]
   ```
   Toda âncora usada precisa aparecer nessa saída (`RIGHT` para linha adicionada ou contexto, `LEFT` para linha removida).
3. **Achado fora do diff**: ancore na linha do diff que criou a contradição citando o outro `arquivo:linha`, ou use o `body` geral apenas para achados sobre o PR inteiro.
4. **Publicar uma única review agrupada** (nunca um `POST` por comentário):
   ```bash
   gh api -X POST /repos/<owner>/<repo>/pulls/<pr>/reviews \
     --input <arquivo-json> \
     --jq '{id, state, html_url}'
   ```
   Use sempre `"event": "COMMENT"` (nunca `APPROVE` nem `REQUEST_CHANGES` sem pedido explícito). O campo `body` geral é uma linha neutra (ex.: `"Segue algumas observações que percebi revisando o código."`). Escreva o JSON em arquivo dedicado (não via `echo`) para preservar acentos e aspas.
5. **Conferir e reportar**:
   ```bash
   gh api /repos/<owner>/<repo>/pulls/<pr>/comments \
     --jq '.[] | {path, line, body: .body[0:60]}'
   ```
   Devolva o link do review e uma linha por comentário (`arquivo:linha: resumo`).

## Fronteiras

- Se a revisão tiver mais de ~8 achados, mostre a lista e confirme antes de postar.
- Não posta em PR de terceiros sem pedido explícito para aquele PR.
- Não reescreve o código do PR.

---
name: commit
description: 'Agrupa mudanças em commits lógicos no padrão do repositório. Pedidos: "commita", "organiza os commits", "gera a mensagem de commit", "/commit".'
allowed-tools:
  - Bash
  - Read
  - Grep
  - Glob
---

# commit

Transforma a árvore de trabalho em commits organizados. Prosa ao usuário em PT-BR; a mensagem de commit segue a convenção do repositório.

Nunca adicione atribuição de IA (`Co-Authored-By` ou selo "Generated with...").

## 1. Descubra a convenção do repositório

Nesta ordem, o primeiro que existir vence:

1. `CLAUDE.md` do repositório (e o do subdiretório da área tocada, se houver).
2. `git log --oneline -30` para seguir o padrão real do histórico.
3. Default global: Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `style:`, `test:`, `chore:`), descrição em minúsculas, no imperativo e sem ponto final. Idioma do commit: o do histórico do repo; repo novo: inglês.

## 2. Agrupe por responsabilidade

- Arquivos que servem ao mesmo propósito vão no mesmo commit.
- Responsabilidades diferentes viram commits diferentes, mesmo dentro da mesma feature.
- Cada commit deve ser uma unidade lógica completa (de preferência passando as checagens do repo sozinho).
- Prefira vários commits focados a um grande com mudanças desconexas.

## 3. Processo

1. Rode `git status --short`, `git diff` e `git diff --staged` para inspecionar tudo.
2. Proponha o agrupamento: para cada commit, liste os arquivos e a mensagem exata.
3. Mostre a proposta e aguarde aprovação antes de executar.
4. Commite na ordem proposta, usando `git add <paths>` explícito (nunca `git add -A` quando há mais de um grupo).

## 4. Regras gerais

- Não commite na branch default sem pedido explícito. Se estiver nela, crie branch (`feat/`, `fix/`, `ref/`).
- Não commite arquivos gerados, `__pycache__`, `.env`, artefatos de build ou segredos. Avise se aparecerem no diff.
- Corpo do commit apenas quando o porquê não for óbvio pelo assunto.
- Mudança docs-only em pacote publicado: prefixo `docs:`, sem bump de versão nem tag.
- Issue relacionada: `Refs #123` no fim da mensagem quando houver issue.
- Nunca faça force push em branch compartilhada (`main`, `dev`, `develop`, `qa`, ou branch de colega).
- Push apenas quando o usuário pedir.

---
paths:
  - "**/pyproject.toml"
  - "**/Makefile"
  - "**/mkdocs.yml"
  - "**/CHANGELOG.md"
  - "**/README.md"
  - "docs/**/*.md"
---
# Pacotes, SDKs e documentação
Vale para bibliotecas e SDKs publicados. O que o projeto já usa vence estas regras.

## Layout e publicação local
- Pacote Python publicado usa layout flat (pacote na raiz, sem `src/`), docstrings em inglês e re-export duplo no `__init__.py` (`from x import Y as Y` e `__all__`).
- Todo pacote ativo publicado deve oferecer no `Makefile` os alvos locais (sem depender de GitHub Actions):
  - `make publish VERSION=X.Y.Z [DRY_RUN=1]`: executa `scripts/publish.py` em checkout limpo da tag; confere tag, versões, `CHANGELOG.md`, lock e auditoria; builda, valida a wheel, publica no PyPI e cria a GitHub Release. Token via prompt ou stdin, nunca exportado nem em argumento de linha de comando.
  - `make docs-deploy [DRY_RUN=1]`: executa `scripts/deploy_docs.py` em checkout limpo de `origin/main`; roda `mkdocs build --strict`, confere idiomas e publica na branch `gh-pages`.
- Teste de smoke da wheel instalada sempre com `python -I`: rodar `python -c` na raiz importa o checkout local e pode passar com a wheel quebrada.

## Documentação e README de SDK
- Mudança de superfície pública, instalação, configuração ou versão atualiza `README.md` e docs no mesmo commit. Mudança docs-only não bumpa versão nem cria tag.
- Todo pacote publicado mantém site bilíngue (PT-BR default e EN-US), com tutorial progressivo, exemplo completo e executável, admonitions e resumo.
- Aviso de perigo na doc sobre passo mecânico que o consumidor precisa escrever à mão sinaliza falta de superfície na própria biblioteca.
- Estrutura recomendada de README de SDK (15 seções, nessa ordem):
  1. Título e badges (versão, licença, runtimes, tipos, tamanho).
  2. Parágrafo introdutório (o que é e de onde surgiu).
  3. Sumário detalhado (cada receita e referência).
  4. Instalação (snippet básico + constraint de runtime).
  5. Tabela de peer dependencies / extras (qual feature exige cada um).
  6. Import de CSS / assets estáticos (quando aplicável).
  7. Tabela "What's inside" (um módulo por linha, todos os exports públicos).
  8. Visão geral de arquitetura (diagrama ASCII e responsabilidade por camada).
  9. Quickstart (arquivo completo copiável e executável).
  10. Receitas (uma por módulo/feature cobrindo todo export público).
  11. Referência (tokens, mixins de settings, campos de schema).
  12. Convenções realmente impostas pelo repo (lint, tipos, docstrings, exports).
  13. Desenvolvimento (comandos e estado atual de testes/cobertura).
  14. Release (fluxo de publicação, versionamento e garantias de API).
  15. Licença.
- Em tabelas Markdown do MkDocs, use code span duplo para escapar `|` em tipos union (ex.: `` ``str | None`` ``).

---
paths:
  - "**/pyproject.toml"
  - "**/uv.lock"
  - "**/package.json"
  - "**/package-lock.json"
  - "**/*.py"
  - "**/*.{ts,tsx}"
---
# Dependências, SDKs e bibliotecas base
O que o projeto já usa vence estas regras.

## Depender vs implementar
- Implemente antes de depender quando o valor da biblioteca é pequeno perto do que ela restringe (upper bound em pacote publicado trava todo consumidor).
- Antes de adicionar dependência nova, verifique: o que ela faz que não fazemos, o que restringe em `requires-dist` (não só o README), quanto da superfície será usada e se a suíte exercita.
- Aceite engenharia real (protocolo, criptografia, parser, binding nativo); rejeite wrapper fino ou tabela de preset. Valor portado vira constante nomeada com atribuição da origem e teste fixando.

## Estender bibliotecas base
- Ao criar subclasse, wrapper ou interface sobre uma biblioteca base, leia o código-fonte do caminho quente da lib para garantir que não desativa fast paths, caches ou otimizações internas (ex.: checagens estritas `type(x) is ...` em vez de `isinstance`).
- Se encontrar perda de fast path, meça com benchmark antes de complicar o design ou propor ajuste upstream.

## Versões, pins e SDKs próprios
- Prefira manter versões atuais em toda a cadeia de dependências. Ao resolver conflito de peer dependency, suba a cadeia em vez de travar versão antiga ou usar `--legacy-peer-deps`.
- Ao publicar nova versão de um SDK consumido pelo projeto, suba o pin no `pyproject.toml` (não confie apenas no `>=` anterior) e commite `pyproject.toml` + `uv.lock` juntos, registrando contra qual versão o projeto foi validado.
- Lacuna ou bug em SDK mantido pelo próprio time vira issue (com reprodução medida: versão, stack trace, caminho de código) e PR no repo do SDK, em vez de contorno local permanente.

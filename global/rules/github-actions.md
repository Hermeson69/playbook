---
paths:
  - ".github/workflows/*.{yml,yaml}"
  - ".eas/workflows/*.{yml,yaml}"
  - "eas.json"
---
# GitHub Actions e EAS
O que o projeto já usa vence estas regras. Modelo de build iOS + Android: `~/.claude/skills/playbook/templates/workflows/eas-build-submit.yml`.

## Política de uso e custo
- Em repositórios onde o uso de Actions é restrito por custo, prefira release, publicação e deploy de docs locais pelo `Makefile` (`make publish`, `make docs-deploy`).
- Exceção comum: GitHub Pages em repositório público servindo a branch `gh-pages` via `pages-build-deployment`, com build feito localmente e actions restritas às oficiais do GitHub.

## Todo workflow
- `permissions` mínimo (`contents: read`) e `timeout-minutes` em cada job.
- `concurrency` por branch. Em teste, cancele o anterior; em build de loja, não.
- Node com versão fixa e igual à do projeto, `cache: npm` e `npm ci`.
- Segredo só em `secrets`, no passo que o usa. Nunca em `echo`, no `eas.json` ou em arquivo commitado.
- Não use `${{ github.event... }}` dentro de `run`: passe por `env`.
- Action de terceiros com versão fixa, nunca `@main`.
- Teste, tipos e lint passam antes do build de loja.

## EAS (iOS e Android)
- Build e envio: `eas build --platform <ios|android> --profile production --non-interactive --auto-submit`.
- Um job por plataforma, com `fail-fast: false`: falha em uma não derruba a outra.
- `--no-wait` libera o runner; o resultado passa a aparecer só no painel do Expo.
- Antes do primeiro CI, rode `eas build` uma vez no terminal para cada plataforma. O CI não cria credencial.
- Loja recusa número de build repetido. Use `appVersionSource: "remote"` com `autoIncrement: true`; com `"local"`, suba o número no commit.
- Ao mudar de `local` para `remote`, sincronize antes com `eas build:version:set`.

## iOS
- `submit.production.ios` precisa de `ascAppId`.
- Credencial: chave da App Store Connect guardada no EAS, ou `appleId` com o segredo `EXPO_APPLE_APP_SPECIFIC_PASSWORD`.

## Android
- O app já existe no Play Console e tem uma Service Account do Google com permissão de lançamento.
- Guarde a chave dela no EAS (`eas credentials --platform android`), não no repo.
- `submit.production.android` define `track` e `releaseStatus`. O CI envia para `internal`; `production` só com o meu ok.
- A keystore de upload fica no EAS. `signingConfigs.debug` no release serve só para build local.
- A loja recebe `.aab`; `.apk` só no profile `preview`.

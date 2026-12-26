---
name: expo-screen
description: Use somente quando a tela ainda não existe e precisa ser criada do zero em app Expo ou React Native com pastas por feature. Pedidos como "cria a tela de X", "faz a tela de detalhes", "adiciona uma aba de Y", "nova screen no app". Cor, texto, botão, layout ou bug de tela que já existe não é caso desta skill, nem página web.
---
# Tela nova no app

A tela mora na feature; a rota só reexporta. Antes de escrever, leia inteira uma tela parecida do projeto e copie a forma dela, inclusive os componentes do SDK que ela usa.

## Arquivos

```
src/app/<rota>.tsx                              só reexporta
src/core/constants/routes.ts                    caminho novo
src/features/<feature>/
├── index.ts                                    exporta a tela
├── data.ts                                     textos em <NOME>_TEXTS
├── screens/<Nome>Screen/index.tsx
├── screens/<Nome>Screen/styles.module.ts
├── components/<Parte>/                         só se a tela ficar grande
└── __tests__/<Nome>Screen.test.tsx
```

## Passos

1. **Origem dos dados.** Ache quem grava e quem lê. Se nada grava esses dados ainda, avise no resumo; não invente registros de exemplo.
2. **Textos** no `data.ts`, incluindo os de vazio e de erro.
3. **Tela com todos os estados** da tabela abaixo.
4. **Rota:** caminho em `routes`, arquivo em `src/app/` e `Stack.Screen` ou aba no layout, se o projeto registrar ali.
5. **Entrada:** o botão ou a linha que leva até a tela, e o voltar funcionando quando não há histórico.
6. **Teste** da tela, no padrão dos testes vizinhos.

```tsx
// src/app/notifications.tsx
export { NotificationsScreen as default } from '@/features/notifications';
export { RouteErrorBoundary as ErrorBoundary } from '@/shared/components';
```

## Estados obrigatórios

| Estado | O que mostra | Caso no teste |
|---|---|---|
| Carregando | Spinner ou skeleton | sim |
| Erro | Mensagem e botão de tentar de novo, que refaz a leitura | sim, tocando no botão |
| Vazio | O que fazer para ter o primeiro item | sim |
| Vazio por filtro | Outro texto: nada corresponde à busca | se houver filtro |
| Com dados | Conteúdo; lista com `FlatList` ou `SectionList` | sim, com a navegação do item |

Dado salvo no aparelho também falha ao ler: o estado de erro vale para ele. Tela sem leitura de dados (ex.: formulário) troca a tabela por: enviando, erro e sucesso.

## Conferir

```bash
npx jest <arquivo do teste> --maxWorkers=2
npx tsc --noEmit
npx expo lint
```

No resumo, diga o que não rodou e que falta ver no aparelho.

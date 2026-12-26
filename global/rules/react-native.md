---
paths:
  - "src/app/**/*.tsx"
  - "src/features/**/*.tsx"
  - "src/shared/**/*.tsx"
  - "**/styles.module.ts"
---
# React Native
Só vale se o `package.json` tiver `expo` ou `react-native`. Em projeto web, ignore este arquivo.
O que o projeto já usa vence estas regras.

- Arquivo de rota só reexporta a tela da feature e o `ErrorBoundary`. Layouts são exceção.
- Tela ou componente fica em pasta própria: `Nome/index.tsx` + `styles.module.ts`.
- Estilo em `createStyles(theme)` com `StyleSheet.create`, sem `style={{ }}` no JSX.
- Cor fixa (hex) só no arquivo de tokens. No resto, use o tema.
- Textos da tela no `data.ts` da feature, em constante `NOME_TEXTS`.
- Navegação pela constante `routes`, nunca com string solta.
- Store sempre com seletor: `useStore((state) => state.campo)`.
- Use `Pressable`, não `Touchable*`, e `Image` do `expo-image`.

---
paths:
  - "src/{components,layout,layouts,modules,pages,shared}/**/*.{tsx,jsx}"
  - "src/App.{tsx,jsx}"
  - "src/styles/**/*.css"
---
# React web e Tailwind
Só vale em projeto web. Se o `package.json` tiver `expo` ou `react-native`, ignore. O que o projeto já usa vence estas regras.

## Estrutura
- Tela em `src/modules/<nome>/pages`, com as partes dela em `src/modules/<nome>/components`. Só vai para `src/shared` o que duas telas usam.
- Textos e listas da página ficam no `data.ts` do módulo; os usados em mais de uma página, em `src/shared/data`. Nada de texto fixo no JSX.

## React
- `useEffect` só para sincronizar com algo externo. Valor que dá para calcular no render não vira estado.
- Todo efeito com listener, timer ou observer devolve a limpeza.
- `key` é um id estável, não o índice, quando a lista muda.
- `useMemo` e `useCallback` só com motivo medido ou exigido por dependência.

## Tailwind
- Cores pelos tokens do tema (`bg-background`, `text-foreground`), não hex solto na classe.
- Classe dinâmica vem de um mapa com nomes completos. `bg-${cor}` não é gerada.
- Mobile primeiro; confira em 375, 768 e 1440 px.

## Acessibilidade e performance
- HTML nativo antes de ARIA: `button`, `a`, `dialog`. Nada de `div` com `onClick`.
- Foco visível em tudo que é clicável. `alt` em imagem com conteúdo e `alt=""` na decorativa.
- Imagem com largura e altura definidas, em webp ou avif. `loading="lazy"` só abaixo da dobra.

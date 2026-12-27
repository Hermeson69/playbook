---
paths:
  - "src/{components,layout,layouts,modules,pages,shared,config}/**/*.{tsx,jsx,ts}"
  - "src/App.{tsx,jsx}"
  - "src/styles/**/*.css"
---
# React web e Tailwind
Só vale em projeto web. Se o `package.json` tiver `expo` ou `react-native`, ignore. O que o projeto já usa vence estas regras.

## Estrutura e configuração
- Tela em `src/modules/<nome>/pages` (ou `src/pages/` quando o projeto adotar pastas por camada), com as partes dela em `components`. Só vai para `src/shared` o que duas telas usam.
- Textos e listas da página ficam no `data.ts` do módulo; os usados em mais de uma página, em `src/shared/data`. Nada de texto fixo no JSX.
- Variáveis de ambiente entram apenas por `src/config/env.ts` (`import { env } from "@/config/env"`), nunca `import.meta.env` espalhado em componentes ou serviços.
- Com CSS Modules, mantenha `index.tsx` + `styles.module.css` em pastas `PascalCase` e re-exporte módulos por `index.ts`.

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

## Verificação visual obrigatória
- Mudança que afeta UI renderizada (CSS, layout JSX/TSX, componente, tema, responsividade) deve ser validada em browser real (ex.: Playwright MCP) antes de declarar concluída. Type-check e lint checam código, não pixel.
- Confira: carregamento sem erro de console/rede, layout desktop e mobile, estados de carregando/erro/vazio, contraste e navegação principal.
- Se o browser MCP estiver indisponível no ambiente, diga isso explicitamente em vez de afirmar que funciona.

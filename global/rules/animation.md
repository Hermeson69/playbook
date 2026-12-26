---
paths:
  - "src/{components,layout,layouts,modules,pages,shared}/**/*.{tsx,jsx}"
  - "src/App.{tsx,jsx}"
  - "**/use*{Lenis,Gsap,GSAP,Scroll,Three}*.{ts,tsx}"
---
# GSAP, Lenis e Three.js
Só vale para arquivo que use uma dessas bibliotecas. O que o projeto já usa vence estas regras.

## GSAP
- Registre os plugins uma vez, num módulo só, e importe `gsap` e plugins dele (ex.: `@/shared/utils/useLenis`).
- Animação em `useGSAP(() => {...}, { scope: ref })`, nunca em `useEffect` solto. O `scope` limita os seletores ao componente.
- Animação criada depois (clique, timeout) vai em `contextSafe`, senão não é limpa.
- Selecione por `data-*` ou `ref`, não por classe do Tailwind.
- Anime `transform`, `opacity` e `clip-path`. Evite `top`, `left`, `width` e `height`.
- Partes que se seguem ficam numa `timeline`, não em vários `delay`.
- Respeite `prefers-reduced-motion` com `gsap.matchMedia()`: sem movimento, o conteúdo final aparece direto.

## ScrollTrigger e SplitText
- Valor que depende do layout é função, com `invalidateOnRefresh: true`.
- `scrub` pede `ease: "none"`. `markers` não vai para o commit.
- Chame `ScrollTrigger.refresh()` depois do que muda a altura: fonte, imagem, conteúdo assíncrono.
- `SplitText` só depois de `document.fonts.ready`, ou com `autoSplit` e a animação devolvida no `onSplit`.

## Lenis
- Uma instância só, na raiz, movida pelo `gsap.ticker` (`autoRaf: false`) e ligada ao `ScrollTrigger.update`.
- Modal ou menu aberto: `stop()`. Ao fechar ou desmontar: `start()`.

## Three.js
- Na limpeza: `cancelAnimationFrame`, `dispose()` de geometria, material, textura, composer e renderer, e remova o canvas.
- `setPixelRatio(Math.min(window.devicePixelRatio, 2))`.
- Não crie objeto (`new Vector3`) dentro do loop. Reaproveite.
- Pause o loop fora da tela ou com a aba oculta.
- Carregue a cena com `import()` dinâmico e tenha uma alternativa sem WebGL.
- Canvas decorativo leva `aria-hidden="true"`.

---
paths:
  - "**/vite.config.{ts,js,mjs}"
  - "**/sw.{ts,js}"
  - "src/workers/**/*.{ts,js}"
  - "src/routers/**/*.{ts,tsx}"
  - "src/storage/**/*.{ts,tsx}"
  - "src/styles/tokens.{ts,css}"
  - "public/manifest.{json,webmanifest}"
---
# PWA (React + Vite)
Só vale para projetos web PWA. O que o projeto já usa vence estas regras.

## Stack de referência
- React 19 + TypeScript estrito + Vite (`vite-plugin-pwa` com `generateSW` + `autoUpdate`, ou `injectManifest` quando precisar de Service Worker customizado para Web Push).
- React Router (v7 em projetos novos) com roteamento centralizado em `src/routers/{routes.ts,Coordinator.ts,Routers.tsx}`: `routes.ts` como fonte única de paths, `Coordinator.ts` expondo funções `goToX`, e `Routers.tsx` com `lazy + Suspense + ErrorBoundary` por rota.
- Estado global com Zustand; cache e requisições de servidor com TanStack Query; formulários complexos com Formik + Yup (ou a lib já adotada pelo projeto).
- CSS Modules + design tokens em `src/styles/tokens.ts` gerando `tokens.css` por script (ex.: `scripts/gen-tokens-css.mjs`).
- Path alias `@/` apontando para `src/`.

## Estrutura e recursos offline
- Estrutura sugerida: `src/{components,config,contexts,hooks,pages,routers,services,storage,store,styles,types,utils,workers}`.
- Storage persistido: wrapper tipado de `LocalStorage` em `@/storage` com `STORAGE_KEYS`; para Blobs e dados estruturados, IndexedDB (`idb-keyval` ou nativo).
- Tema via `ThemeContext` com modos `system`, `light` e `dark` e atributo `data-theme` no `<html>`.
- Layout shell com navegação inferior em mobile e `InstallBanner` apoiado em hook `useInstallPrompt`.
- Registro do Service Worker isolado em `src/workers/index.ts`.
- Para notificações em tempo real, considere duplo canal: Web Push (app fechado) e SSE (aba aberta, com heartbeat e reconexão).
- Ícones PWA placeholder podem ser gerados por script Node sem dependências nativas (ex.: `scripts/gen-pwa-icons.mjs`).

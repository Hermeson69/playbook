---
name: web-page
description: Use somente quando a página ou rota ainda não existe e precisa ser criada em site React (Vite, React Router) organizado em src/modules. Pedidos como "cria a página de contato", "nova rota /sobre", "faz a página de produtos do site". Seção, texto ou estilo de página que já existe não é caso desta skill, nem tela de app Expo.
---
# Página nova no site

A página monta seções; cada seção é um componente do módulo. Antes de escrever, leia inteira uma página do projeto, o layout e o CSS de tokens.

## Arquivos

```
src/App.tsx                                rota nova, antes do path="*"
src/modules/<nome>/
├── pages/index.tsx                        layout + seções, export default
├── components/<secao>.tsx                 uma seção ou formulário por arquivo
└── data.ts                                textos, rótulos e listas da página
src/shared/data/                           só o que mais de uma página usa
```

## Passos

1. **Textos** em `data.ts`: título, rótulos, botões e mensagens de estado. O JSX só referencia.
2. **Seções** em `components/`. O `pages/index.tsx` só monta, sem lógica.
3. **Rota** com `lazy(() => import(...))`, no padrão do `App.tsx`.
4. **Entrada:** ache os links do menu e do rodapé e ligue a página. Se o pedido não disser onde, coloque no rodapé e avise.
5. **Cabeçalho:** um `h1` só, e `title` da aba se o projeto já trocar por página.

```tsx
import Layout from "@/layout/base";
import ContactForm from "@/modules/contact/components/contactForm";
import { CONTACT_TEXTS } from "@/modules/contact/data";

const Contact = () => (
  <Layout>
    <section data-theme="dark" className="min-h-dvh bg-background px-5 pt-28 pb-10 text-foreground md:px-7">
      <h1 className="text-5xl font-medium md:text-8xl">{CONTACT_TEXTS.title}</h1>
      <ContactForm />
    </section>
  </Layout>
);

export default Contact;
```

## Estados

| A página tem | Precisa ter |
|---|---|
| Dados da API | carregando, erro com tentar de novo, vazio e com dados |
| Formulário | erro no campo, enviando (botão desabilitado), sucesso e falha sem perder o que foi digitado |

Mensagem de estado em `role="status"` ou `role="alert"`. Formulário sem backend no projeto: diga isso no resumo e proponha a opção; não simule um envio que não acontece.

## Conferir

`npm run build` e `npm run lint`, se existirem. Depois veja em 375, 768 e 1440 px e navegue só com o teclado. No resumo, diga o que não foi verificado.

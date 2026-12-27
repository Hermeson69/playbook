---
paths:
  - "**/*.{test,spec}.{tsx,jsx}"
  - "src/{app,components,features,hooks,pages,shared,storage,store}/**/*.{test,spec}.ts"
  - "src/test/**/*.{ts,tsx}"
  - "**/vitest.{config,setup}.*"
  - "**/jest.{config,setup}.*"
---
# Testes de frontend
Só vale em projeto React ou React Native. O que o projeto já usa vence estas regras.

## Execução
- Web: Vitest + Testing Library. Mobile: Jest com `jest-expo` + React Native Testing Library. Sem ferramenta de teste no projeto, não instale: avise.
- Rode só o arquivo alterado: `npx vitest run <arquivo>` ou `npx jest <arquivo> --maxWorkers=2`.
- Teste fica junto do código, como `Nome.test.tsx` ou em `__tests__/`, igual aos vizinhos.
- Nenhum teste depende de rede, relógio, fuso, ordem ou de outro teste. Limpe mocks, stores e storage no `beforeEach`.

## O que testar
- Comportamento que a pessoa vê, não detalhe interno: nada de conferir estado do componente, classe CSS ou quantas vezes renderizou.
- Tela com dados: carregando, erro (com tentar de novo), vazio e sucesso. Formulário: campo inválido, envio, envio em andamento e erro do servidor.
- Regra e formatação ficam em função pura, testada sem renderizar. Variações viram `it.each`.
- Correção de bug vem com um teste que falha sem ela.

## Como escrever
- `describe` com o nome da unidade e `it` com o resultado esperado, no idioma dos testes vizinhos. Se as asserções não provam o nome, mude um dos dois.
- Busque por `getByRole` com `name`, depois `getByLabelText` e `getByText`. `getByTestId` só quando não houver texto nem papel.
- Interação com `userEvent` se já estiver instalado; senão, `fireEvent`.
- Espera com `findBy*` ou `waitFor`, nunca com `setTimeout`. Ausência com `queryBy*`. Uma asserção por `waitFor`, sem interação dentro dele.
- Sem snapshot de tela: quebra por qualquer coisa e não diz o que importa.
- Mock só na fronteira: rede, storage, navegação, câmera e módulo nativo. Não faça mock do componente ou hook em teste.
- Mock tem o tipo do original (`vi.fn<typeof save>()`), sem `any`. Dado de teste sai de uma função `makeX(overrides)`.
- Tempo: relógio falso com data fixa e volta ao real no `afterEach`.
- Aviso de `act(...)` ou erro no console é defeito a corrigir, não a silenciar.

## Armadilhas
- React Native Testing Library 14: `render`, `renderHook`, `rerender`, `unmount` e `fireEvent` são assíncronos. Sem `await`, o teste passa ou falha por acaso.
- `jest.mock` sobe para o topo do arquivo: variável usada dentro dele começa com `mock`. No Vitest, use `vi.hoisted`.
- Store global (Zustand) guarda estado entre testes: volte ao estado inicial antes de cada um.
- `jsdom` e `happy-dom` não calculam layout. Teste verde não valida visual: confira no navegador ou aparelho.

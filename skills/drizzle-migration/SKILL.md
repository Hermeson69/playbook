---
name: drizzle-migration
description: Use quando for mudar o banco em projeto com Drizzle, como criar tabela, adicionar, renomear ou remover coluna, enum ou índice, ou quando o drizzle-kit gerar SQL estranho. Pedidos como "adiciona a coluna X", "renomeia o campo Y", "cria a tabela Z", "gera a migration". Não use para query nem para Alembic.
---
# Mudança de banco com Drizzle

O SQL sai do `drizzle-kit generate` e é lido antes de aplicar. O perigo é o `DROP` + `ADD` no lugar de um `RENAME`: apaga os dados.

## Passos

1. **Confira o histórico.** O dialeto do `drizzle.config.ts` tem que bater com os `.sql` e o `drizzle/meta/_journal.json`. Se não bater (ex.: histórico SQLite com config Postgres), **pare e mostre**: não gere por cima nem apague a pasta sem o meu ok.
2. **Classifique** a mudança na tabela abaixo e avise antes se for destrutiva.
3. **Edite** o schema e todo uso do campo: repository, model, seed e schemas Zod. Diga se o JSON da API muda.
4. **Gere** com o script do projeto (`npm run migrate-new`).
5. **Leia o SQL** inteiro e mostre.
6. **Aplique** (`npm run migrate-up`) só no banco local, e só depois do meu ok. Confira antes para onde aponta o `DATABASE_URL`.

## Tipos de mudança

| Mudança | Como fazer |
|---|---|
| Tabela, coluna opcional ou índice | Direto |
| Coluna obrigatória em tabela com dados | Crie opcional, preencha, depois `NOT NULL` |
| Renomear | O `generate` pergunta se é rename e **precisa de terminal interativo**. Peça para eu rodar `! npm run migrate-new` e escolher "rename". O SQL tem que ter `RENAME COLUMN` |
| Renomear com a API no ar | Crie a nova, grave nas duas, copie, troque a leitura e só depois remova a antiga |
| Mudar tipo | Confira o `USING` e se algum dado não converte |
| Remover coluna ou tabela | Só depois que nenhum código usa, e com o meu ok |
| Valor novo em enum | Direto. Remover valor exige recriar o tipo |

## Se deu errado

- **Ainda não aplicada:** `npx drizzle-kit drop` e gere de novo. Não apague o `.sql` à mão.
- **Já aplicada:** crie outra migration que corrige.
- Não use `drizzle-kit push` em banco que tem migrations.

## Conferir

`npx tsc --noEmit`, busca pelo nome antigo no código e o SQL lido. No resumo, diga se a migration foi gerada, se foi aplicada e em qual banco.

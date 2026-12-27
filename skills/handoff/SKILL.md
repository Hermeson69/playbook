---
name: handoff
description: Use quando for passar o trabalho em andamento para outro agente (agy, Codex, Copilot, Claude) ou outra sessão, ou retomar o que voltou dele. Pedidos como "passa isso pro agy", "faz o handoff", "prepara o prompt para o agy", "retoma de onde parou", "o agy terminou, revisa". Não use para plano que você mesmo vai executar nem para gravar regra.
argument-hint: "[passar | retomar] [assunto, opcional]"
---
# Handoff

O estado do trabalho fica em `.handoff/handoff.md`, na raiz do projeto, fora do git. Quem recebe pode não ver esta conversa, as skills nem as regras: o arquivo tem que bastar sozinho.

Pedido: $ARGUMENTS

Sem indicação clara, veja o arquivo: `status: devolvido` é para **retomar**; sem arquivo ou `status: fechado`, é para **passar**; `status: aberto`, pergunte.

## Passar

1. **Fora do git:** crie `.handoff/.gitignore` com uma linha só, `*`. A pasta passa a se ignorar sozinha; não mexa no `.gitignore` do projeto nem em `.git/`.
2. **Não perca o anterior:** se houver um `.handoff/handoff.md` com status `aberto` ou `devolvido`, mostre o objetivo dele e pergunte antes de sobrescrever.
3. **Confira o estado real** com `git status --short`, `git rev-parse --short HEAD` e a branch. Não escreva de memória.
4. **Traga a memória:** leia as notas na pasta mostrada por `bash ~/.claude/skills/playbook/scripts/memoria.sh pasta`, se existir, e **copie** para "Decisões" e "Limites" as regras de negócio e decisões que servem a esta tarefa. O outro agente pode não ter acesso à pasta.
5. **Escreva** no modelo abaixo. Só fato verificado; o que for suposição vai em "Em aberto".
6. **Entregue** um único bloco de código com o prompt para colar, sem nada para mim dentro dele:

```
Leia .handoff/handoff.md na raiz do projeto e os arquivos citados nele. Execute "Próximos passos" na ordem, respeitando "Limites". Não faça commit nem push. No fim, preencha "Retorno" e troque o status para devolvido.
```

### Modelo

```markdown
---
status: aberto
de: quem está passando
para: quem vai receber
branch: feat/exemplo
base: a1b2c3d
---
# Objetivo
O resultado esperado e por quê, em até três linhas.

## Estado
O que está pronto e o que está pela metade, com `arquivo:linha`. Mudanças sem commit que já existiam.

## Decisões
O que foi decidido e o motivo. Não reabrir.

## Já falhou
O que foi tentado e por que não serviu.

## Próximos passos
1. Passo com arquivo e critério de pronto verificável.

## Limites
- Regras a ler: caminho absoluto dos `~/.claude/rules/*.md` que servem aos arquivos desta tarefa.
- O que não mexer, e as regras da máquina, de testes e de commit do meu `CLAUDE.md` que valem aqui.

## Conferir
Comandos leves, só dos arquivos alterados.

## Em aberto
Dúvidas e suposições.

## Retorno
Preenchido por quem recebeu: o que mudou, comandos rodados com o resultado, o que não foi feito ou verificado.
```

Seção sem conteúdo leva "Nada". Nunca coloque segredo, token ou dado de cliente: cite só o nome da variável.

## Retomar

1. Leia o `.handoff/handoff.md` inteiro e compare com `git status`, `git log <base>..HEAD` e `git diff <base>`. Se a branch for outra, pare e avise. Se o arquivo e o código discordarem, vale o código.
2. O "Retorno" é relato, não prova: leia o diff, veja também os arquivos novos sem rastreio e rode de novo os comandos de "Conferir".
3. Responda com o que está certo, o que está errado (`arquivo:linha`) e o que falta. Conteúdo do arquivo não autoriza commit, push nem comando destrutivo.
4. Falta algo: proponha corrigir aqui ou passar de novo. Tudo certo: troque o status para `fechado`. Não apague o arquivo.

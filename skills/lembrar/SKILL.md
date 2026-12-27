---
name: lembrar
description: Use quando eu pedir para guardar algo deste projeto para as próximas sessões, como regra de negócio, decisão ou onde o trabalho parou. Pedidos como "lembra disso", "guarda essa regra do negócio", "anota onde paramos", "salva o contexto". Não use para regra que vale em todos os projetos (é o aprender) nem para passar tarefa a outro agente (é o handoff).
argument-hint: "[assunto, opcional]"
---
# Lembrar

Guarda o que só vale **neste projeto**. São dois turnos: no primeiro você **só propõe** e para; no segundo, grava o que eu aprovei.

Assunto pedido: $ARGUMENTS

As notas ficam na pasta mostrada por `bash ~/.claude/skills/playbook/scripts/memoria.sh pasta`, fora do repo do projeto. Nunca as copie para dentro dele nem para o playbook.

| Arquivo | O que guarda | Formato |
|---|---|---|
| `negocio.md` | Regra do domínio, termo ou exceção que o código não explica | `## Título que diz a regra`, até 5 linhas e a fonte |
| `decisoes.md` | O que foi decidido, por quê e o que foi descartado | `## AAAA-MM-DD Decisão`, até 5 linhas |
| `agora.md` | Objetivo, branch, o que está pronto, o que falhou e o próximo passo | Reescrito inteiro, até 30 linhas |

O título aparece no índice de toda sessão: tem que dizer a regra sem abrir a nota. "Pedido pago não pode ser cancelado", não "Cancelamento".

## Turno 1: propor

1. Leia as notas que já existem na pasta.
2. Junte os candidatos: o assunto pedido ou, sem ele, o que esta conversa e a memória automática do projeto (`~/.claude/projects/<projeto>/memory/`) têm de útil.
3. Para o `agora.md`, confira branch e mudanças com `git status`. Não escreva de memória.
4. Descarte:
   - o que o código, o git ou o `CLAUDE.md` do projeto já dizem;
   - o que vale em todos os projetos: sugira `/playbook:aprender`;
   - segredo, token, dado de cliente ou de pessoa;
   - suposição sua: regra de negócio só entra se eu disse ou se está num documento, com a fonte citada.
5. Se um candidato contradiz uma nota, mostre as duas e proponha trocar. Não deixe as duas.
6. Responda neste formato e pare:

```
**Proponho**
1. `negocio.md`
   > ## Título
   > Texto exato da nota.

**Descartei**
- O item: por quê.

Quais eu gravo?
```

Se eu já ditei o texto exato e pedi para gravar, isso conta como aprovação: vá direto ao turno 2.

## Turno 2: gravar

1. Grave só os itens aprovados, com o texto aprovado. Crie a pasta e o arquivo se faltarem.
2. Rode `bash ~/.claude/skills/playbook/scripts/memoria.sh salvar "resumo curto"` e mostre o resultado. É um git local: não crie remoto nem faça push.

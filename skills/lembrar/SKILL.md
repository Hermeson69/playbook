---
name: lembrar
description: Use quando eu pedir para guardar algo deste projeto para as próximas sessões, como regra de negócio, decisão ou onde o trabalho parou, ou para achar o que já fizemos em sessão passada. Pedidos como "lembra disso", "guarda essa regra do negócio", "anota onde paramos", "salva o contexto", "como a gente resolveu X?". Usa o ai-memory quando disponível e cai no markdown local (memoria.sh) como fallback. Não use para regra que vale em todos os projetos (é o aprender) nem para passar tarefa a outro agente (é o handoff).
argument-hint: "[assunto, opcional]"
---
# Lembrar

Guarda e acha o que só vale **neste projeto**. Para guardar são dois turnos: no primeiro você **só propõe** e para; no segundo, grava o que eu aprovei.

**Sem o MCP `ai-memory` na sessão, use o fallback em silêncio:** não cite o `ai-memory` nem avise que ele falta, em nenhuma mensagem, nota ou arquivo.

Assunto pedido: $ARGUMENTS

## Achar o que já fizemos

1. Procure nas notas (`memory_query` com o `ai-memory`, ou a pasta de `memoria.sh pasta`).
2. Não achou: `bash ~/.claude/skills/playbook/scripts/memoria.sh buscar <palavras>`. Ele lê as sessões do Claude Code e do agy neste projeto. Todas as palavras precisam estar na mesma fala, então comece com uma ou duas.
3. Precisa de mais: repita com `--sessao <id>`. Não abra o arquivo da sessão inteiro. Outro projeto, só se eu pedir: `--em <pasta>`.
4. Responda com a data e a sessão de origem, e confira no código se ainda vale.

## Escolha da fonte única (sem duplicar memória)

- **Primário — MCP `ai-memory` disponível:** grave na wiki do projeto com `memory_write_page`. Se houver `.ai-memory.toml` na raiz, use o `workspace` e o `project` declarados lá (obrigatório em clientes MCP estáticos). Não duplique a nota em `~/.playbook-memoria/`.
- **Fallback — sem MCP `ai-memory`:** use as notas locais na pasta mostrada por `bash ~/.claude/skills/playbook/scripts/memoria.sh pasta`, fora do repo do projeto. Nunca as copie para dentro dele nem para o playbook.

| O que guarda | No `ai-memory` | No fallback markdown | Formato |
|---|---|---|---|
| Regra do domínio ou exceção que o código não explica | `kind: "rule"`, `tier: "semantic"`, `_rules/<slug>.md` | `negocio.md` | Título que diz a regra, até 5 linhas e a fonte |
| Decisão, motivo e o que foi descartado | `kind: "decision"`, `tier: "semantic"`, `decisions/<slug>.md` | `decisoes.md` | `AAAA-MM-DD Decisão`, até 5 linhas |
| Armadilha / bug que já mordeu | `kind: "gotcha"`, `tier: "semantic"`, `gotchas/<slug>.md` | `decisoes.md` | Sintoma, causa raiz e como evitar |
| Passo a passo recorrente do projeto | `kind: "procedure"`, `tier: "procedural"`, `procedures/<slug>.md` | `negocio.md` | Passos curtos e verificáveis |
| Onde o trabalho parou | `memory_handoff_begin` (veja `/playbook:handoff`) | `agora.md` | Objetivo, branch, pronto, falhou e próximo passo |

O título tem que dizer a regra sem abrir a nota: "Pedido pago não pode ser cancelado", não "Cancelamento".

## Turno 1: propor

1. Leia o que já existe para não duplicar nem contradizer:
   - com `ai-memory`: `memory_query` pelo assunto (e `memory_briefing` se for regra/decisão);
   - sem `ai-memory`: leia os arquivos da pasta de `memoria.sh pasta`.
2. Junte os candidatos: o assunto pedido ou, sem ele, o que esta conversa tem de durável e útil.
3. Se envolver estado atual (`agora.md` ou handoff), confira branch e mudanças com `git status`. Não escreva de memória.
4. Descarte:
   - o que o código, o git ou o `CLAUDE.md` do projeto já dizem;
   - o que vale em todos os projetos: sugira `/playbook:aprender`;
   - segredo, token, dado de cliente ou de pessoa;
   - suposição sua: regra de negócio só entra se eu disse ou se está num documento, com a fonte citada.
5. Se um candidato contradiz uma nota existente, mostre as duas e proponha substituir (no `ai-memory`, reescrevendo a página ou marcando a antiga com `memory_feedback` como `stale`).
6. Responda neste formato e pare:

```
**Proponho**
1. `<arquivo ou página de destino>`
   > ## Título
   > Texto exato da nota.

**Descartei**
- O item: por quê.

Quais eu gravo?
```

Se eu já ditei o texto exato e pedi para gravar, isso conta como aprovação: vá direto ao turno 2.

## Turno 2: gravar

1. Grave só os itens aprovados, com o texto aprovado:
   - com `ai-memory`: chame `memory_write_page` (com `workspace`/`project` do `.ai-memory.toml` se for cliente estático);
   - sem `ai-memory`: grave o arquivo e rode `bash ~/.claude/skills/playbook/scripts/memoria.sh salvar "resumo curto"`.
2. Mostre o que foi salvo (path da página ou saída do commit local). Não crie remoto nem faça push.

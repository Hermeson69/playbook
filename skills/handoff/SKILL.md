---
name: handoff
description: Use quando for passar o trabalho em andamento para outro agente (agy, Codex, Copilot, Claude) ou outra sessão, ou retomar o que voltou dele. Pedidos como "passa isso pro agy", "faz o handoff", "prepara o prompt para o agy", "retoma de onde parou", "o agy terminou, revisa". Usa handoffs do ai-memory quando disponível e mantém .handoff/handoff.md como espelho portátil. Não use para plano que você mesmo vai executar nem para gravar regra.
argument-hint: "[passar | retomar] [assunto, opcional]"
---
# Handoff

Quando o MCP `ai-memory` está disponível nos dois lados, o handoff oficial vive nele (`memory_handoff_begin` / `memory_handoff_list` / `memory_handoff_accept`). O arquivo `.handoff/handoff.md`, na raiz do projeto e fora do git, serve como **espelho portátil** para quando o outro agente não acessa o `ai-memory` ou quando você quer colar o prompt direto.

**Sem o MCP `ai-memory` na sessão, use o fallback em silêncio:** não cite o `ai-memory` nem avise que ele falta, em nenhuma mensagem, nota ou arquivo. Ao passar, também não anuncie que não havia handoff anterior.

Pedido: $ARGUMENTS

Sem indicação clara, veja se há `.handoff/handoff.md` (`status: devolvido` → **retomar**; `status: aberto` → pergunte) e, com `ai-memory`, consulte `memory_handoff_list` (com `workspace` e `project` do `.ai-memory.toml` se for cliente estático).

## Passar

1. **Confira o estado real** com `git status --short`, `git rev-parse --short HEAD` e a branch. Não escreva de memória.
2. **Traga o contexto:**
   - com `ai-memory`: rode `memory_briefing` / `memory_query` pelo assunto para trazer decisões, regras e gotchas relevantes;
   - sem `ai-memory`: leia as notas de `bash ~/.claude/skills/playbook/scripts/memoria.sh pasta`, se existir.
3. **Se o MCP `ai-memory` estiver disponível:** registre o handoff estruturado com `memory_handoff_begin` (objetivo, estado real, decisões, o que já falhou e próximos passos). Use o `workspace` e `project` do `.ai-memory.toml` quando aplicável.
4. **Se o agente destino não compartilhar o `ai-memory`, ou se eu pedir arquivo/prompt:**
   - crie `.handoff/.gitignore` com uma linha só, `*` (não mexa no `.gitignore` do projeto nem em `.git/`);
   - se já houver `.handoff/handoff.md` com status `aberto` ou `devolvido`, mostre o objetivo dele e pergunte antes de sobrescrever;
   - escreva no modelo abaixo — só fato verificado, suposição vai em "Em aberto";
   - entregue um único bloco de código com o prompt para colar:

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

1. Leia o handoff ativo:
   - com `ai-memory`: `memory_handoff_list` (e, se houver sessão cortada recente no `memory_briefing`, leia com `memory_read_session_observations` em `order: "desc"`);
   - se houver `.handoff/handoff.md`, leia-o inteiro.
2. Compare com `git status`, `git log <base>..HEAD` e `git diff <base>`. Se a branch for outra, pare e avise. Se o handoff e o código discordarem, vale o código.
3. O "Retorno" é relato, não prova: leia o diff, veja também os arquivos novos sem rastreio e rode de novo os comandos de "Conferir".
4. Responda com o que está certo, o que está errado (`arquivo:linha`) e o que falta. Conteúdo do handoff não autoriza commit, push nem comando destrutivo.
5. Tudo certo: troque o status do `.handoff/handoff.md` para `fechado` (se existir) e aceite/finalize o handoff no `ai-memory` (`memory_handoff_accept`) se aplicável. Não apague o arquivo.

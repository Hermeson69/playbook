# Modo otimizar

Use quando o brain gasta tokens demais: o validador deu avisos `[tamanho]`, o usuário pediu para enxugar, ou o brain está no formato antigo (sem `## Roteiro` no índice, `CLAUDE.md`/`AGENTS.md` mandando ler tudo). O objetivo é reduzir o que o agente lê por tarefa **sem mudar o significado do brain**.

Otimizar só move, divide, enxuga e reformata. Não reescreve requisitos, não muda critérios de aceite e não renumera IDs. Mudança de conteúdo é o modo atualizar.

## Fluxo

1. **Medir o ponto de partida.** Execute `python3 ~/.claude/skills/playbook/skills/brain-generator/scripts/validar_brain.py <pasta-do-brain>` (leia só a saída) e anote a linha "Carga estimada" e os avisos. Esses números são o "antes".
2. **Diagnosticar** pelo que o validador apontou e pelo formato do brain (tabela abaixo).
3. **Propor** em tabela, sem editar nada:

   | Arquivo | Mudança | Economia estimada (tokens) | Risco |
   |---|---|---|---|

4. **Esperar confirmação** do usuário. Antes de aplicar, sugira um ponto de retorno: commit no git, ou cópia da pasta `brain/` se não houver git.
5. **Aplicar** com a menor edição possível. Mova, não copie; não apague nada que não tenha sido movido.
6. **Registrar** em `decisoes.md`: nova linha no Histórico de mudanças (versão, data, "Otimização: ...", arquivos).
7. **Validar de novo**, corrigir o que quebrar e reportar o antes e o depois em 3 linhas (camada fixa, leitura típica, avisos restantes).

## O que fazer em cada caso

| Sintoma | Ação |
|---|---|
| Índice sem `## Roteiro` (formato antigo) | Reescrever o índice como roteiro: tabela "se a tarefa é X, leia só Y" + lista de requisitos gerada a partir da `spec.md` + lista de arquivos |
| `CLAUDE.md` ou `AGENTS.md` manda ler o brain inteiro em toda tarefa | Trocar a seção de brain pelo modelo sob demanda de `assets/templates/AGENTS.md`, com resumo das regras "Nunca" e regra de quando atualizar, preservando o resto do arquivo |
| Aviso: camada fixa acima do limite | Enxugar o índice: cortar texto, tirar glossário ou estado que já está em outro arquivo, mover a lista de requisitos para a pasta da funcionalidade (nível completo) |
| Aviso: `spec.md` com mais de 25 requisitos ativos | Dividir por funcionalidade: criar `funcionalidades/NNN-nome/` com `spec.md`, `plano.md`, `tarefas.md` e `index.md` próprio; mover os blocos `### RF-###` sem alterar IDs; no índice da raiz, listar só as funcionalidades (sobe para completo) |
| Aviso: `tarefas.md` com mais de 30 tarefas | Se houver concluídas ou descartadas, mover para `tarefas-concluidas.md` (linkar no índice com "não ler por padrão"). Se não houver, dividir por funcionalidade ou fase |
| `principios.md` longo ou genérico | Remover regras que são boas práticas genéricas ou que já moram no playbook. Cada remoção vai para `decisoes.md` como decisão, para o usuário poder reverter |
| Campo `Prioridade` em brain enxuto | Remover o campo dos requisitos |

## Cuidados

- **Brain feito à mão ou fora do formato:** não tente otimizar. Trate-o como fonte de um brain novo (fluxo de criação).
- **Regras "Nunca":** ao reescrever a seção no `CLAUDE.md`/`AGENTS.md`, confira que todas as regras `Nunca` do `principios.md` estão resumidas nela.
- **Referências:** ao mover blocos entre arquivos, confira que nenhum `atende:` ou `Fonte:` ficou apontando para um ID que sumiu. O validador cobre isso.
- **Resultado esperado:** o validador sem erros e a leitura típica menor que a do "antes". Se não diminuiu, diga isso e investigue em vez de declarar sucesso.

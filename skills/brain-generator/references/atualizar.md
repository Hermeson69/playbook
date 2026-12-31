# Modo atualizar

Use quando já existe um `brain/` e chega material novo: reunião, PDF revisado, mudança de escopo, decisão estrutural ou resultado de teste. Spec desatualizada é pior do que nenhuma, porque o agente confia nela.

## Fluxo

1. **Ler o estado atual.** Comece por `index.md` e `principios.md`, depois os arquivos relacionados ao assunto. Anote a versão e os IDs existentes.
2. **Ingerir o material novo** conforme `ingestao.md`. Registre como novas fontes `S-###` (continue a numeração).
3. **Comparar** o novo com o brain atual e classificar cada achado:
   - **Novo:** não existe no brain.
   - **Alterado:** existe, mas mudou.
   - **Cancelado:** o material diz que não vale mais.
   - **Conflito:** contradiz o brain, um princípio ou outra fonte.
   - **Sem efeito:** já está coberto.
4. **Mostrar o diff antes de aplicar**, em tabela:

   | Arquivo | IDs afetados | Mudança proposta | Motivo (fonte) |
   |---|---|---|---|

   Destaque conflitos e qualquer coisa que toque em `principios.md`. Faça grilling sobre conflitos, uma pergunta por vez.
5. **Esperar confirmação** do usuário. Sem confirmação, não edite.
6. **Aplicar com a menor edição possível.** Altere só os arquivos afetados.
   - Nunca renumere nem reaproveite IDs. Requisito cancelado ganha `Status: descartado` e fica no arquivo.
   - Requisito alterado mantém o ID; a mudança vai para o histórico.
   - Requisito novo recebe o próximo ID livre e uma tarefa que o atenda (ou link para issue `#123`).
   - Atualize `index.md`: versão, data, pendências, **a lista de requisitos** (refaça a partir da `spec.md`) e links de arquivos novos.
7. **Registrar** em `decisoes.md`: nova linha em Histórico de mudanças (data, o que mudou, motivo, arquivos), decisões estruturais `D-###` e pendências `Q-###` novas ou resolvidas. Não copie gotchas operacionais para cá (eles pertencem ao `ai-memory` ou `~/.playbook-memoria/`).
8. **Validar** executando `python3 ~/.claude/skills/playbook/skills/brain-generator/scripts/validar_brain.py <pasta-do-brain> --nivel <nivel>` (leia só a saída), corrigir e reportar. Se houver avisos `[tamanho]`, ofereça `otimizar.md`.
9. **Reavaliar o nível.** Se o brain passou dos critérios do nível atual (`niveis.md`), proponha subir e explique o que será criado.

## Atalho: fechamento de fase ou sessão

Use quando as mudanças já foram feitas ou decididas na conversa ou no código (sem nova fonte para ingerir e sem alteração de requisitos ou princípios):

1. Mover tarefas `[x]` e `[-]` de `tarefas.md` para `tarefas-concluidas.md` (criar se não existir e linkar no `index.md` com "não ler por padrão").
2. Fechar `Q-###` resolvidas em `decisoes.md` (marcar `resolvida` e apontar `D-###`); preencher `Aberta em` (`vN`) em `Q-###` novas.
3. Adicionar `D-###` em 1 linha (se houver decisão estrutural nova) e 1 linha no `Histórico de mudanças`.
4. Atualizar a versão (`vN`) e a data no `index.md`.
5. Rodar `python3 ~/.claude/skills/playbook/skills/brain-generator/scripts/validar_brain.py <pasta-do-brain>` e reportar avisos `[drift]` ou `[tamanho]`.

**Limite do atalho:** dispensa a tabela de diff e a pausa de confirmação **apenas** para arquivamento mecânico e decisões já confirmadas na conversa. Qualquer mudança em `spec.md`, `principios.md` ou conflito volta para o fluxo completo acima.

## Versionamento

Use versão simples no `index.md`: `v1`, `v2`... Incremente a cada atualização aplicada. O histórico em `decisoes.md` diz o que mudou em cada versão.

## Cuidados

- Atualização que muda o objetivo do projeto é mudança grande: confirme se não é, na verdade, um projeto novo.
- Se o material novo for só conversa ou opinião, pergunte o que foi decidido antes de transformar em requisito.
- Pendência `Q-###` resolvida não é apagada: marque como resolvida e aponte para a decisão `D-###` que a respondeu.

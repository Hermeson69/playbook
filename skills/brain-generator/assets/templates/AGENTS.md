# Instruções para agentes (seção Brain)

Este projeto tem um brain em `brain/`: spec SDD, regras específicas e tarefas (versionado no git).
Use esta seção no `CLAUDE.md` (padrão Claude Code) ou em `AGENTS.md` (múltiplos agentes). Não duplique nos dois arquivos.

## Quando consultar
- Criar, alterar ou revisar algo do projeto: leia `brain/index.md` e siga o roteiro dele.
- Dúvida sobre o que o projeto deve fazer: busque o requisito pelo ID (`### RF-###`) em `brain/spec.md` e leia só esse bloco.
- Conversa, explicação de código ou pergunta geral: não abra o brain.

## Nunca (resumo de brain/principios.md)
- {{P-###: regra em uma linha}}

## Quando atualizar o brain
- Atualize quando um requisito for criado, alterado ou cancelado, quando surgir um princípio específico novo ou quando uma decisão estrutural mudar o rumo. Registre em `brain/decisoes.md`, em uma única edição, no fim da sessão.
- `brain/` guarda intenção, fontes, decisões estruturais, pendências e histórico: não duplique o contrato de `README.md`, gotchas do `ai-memory` (ou memória local) nem detalhes já escritos em GitHub Issues.
- No fim de fase ou sessão, use o atalho de fechamento para arquivar tarefas `[x]`/`[-]` em `brain/tarefas-concluidas.md`.
- Marcar uma tarefa como feita pode ser a qualquer momento.
- Não atualize em refatoração, correção de bug que não muda requisito ou ajuste de texto.
- Nunca renumere IDs.
- Se algo estiver ambíguo ou ausente, pergunte. Não presuma.

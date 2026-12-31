---
name: brain-generator
description: "Gera, atualiza ou enxuga o 'brain' de um projeto: uma pasta brain/ de Markdown (spec-driven development) versionada no git, com IDs rastreáveis (S/RF/RNF/T/P/D/Q) e validação por script. Use quando o usuário pedir para criar, atualizar, enxugar ou otimizar o brain, falar em SDD ou spec-driven, ou enviar briefing, PDF, reunião, planilha ou proposta querendo virar spec, plano e tarefas para agentes. Respeita CLAUDE.md/AGENTS.md, ai-memory e GitHub Issues."
argument-hint: "[criar | atualizar | otimizar] [fonte ou pasta, opcional]"
metadata:
  author: JM3L0 (adaptado para o playbook)
  version: "3.0.0-playbook"
---

# brain-generator

Transforma material bruto de um projeto em um **brain**: uma pasta `brain/` de arquivos Markdown versionada no git que funciona como spec e fonte de verdade para agentes (Claude Code, agy, Codex, VS Code). É spec-driven development: a intenção fica escrita, rastreável e verificável, e o agente trabalha a partir dela em vez de adivinhar.

## Fronteira no ecossistema do playbook

Cada camada guarda uma coisa só, sem duplicação:

| Camada | O que guarda | Onde vive |
|---|---|---|
| Playbook (`global/CLAUDE.md`, `global/rules/`) | **Como** trabalhar: estilo, arquitetura, git, PR e review | Repo do playbook (global) |
| Memória viva (`ai-memory` ou `memoria.sh`) | **Contexto operacional local**: gotchas, sessões, handoffs, rascunhos e hábitos | Local na máquina (fora do git) |
| GitHub Issues / PRs | **Execução do dia a dia**: backlog vivo, discussão e código | GitHub |
| `brain/` | **O quê construir e por quê**: fontes `S-###`, requisitos `RF`/`RNF-###`, aceite testável, pendências `Q-###` e decisões estruturais `D-###` | Git do projeto |

Regras dessa fronteira:
- Não copie regras globais do playbook para `brain/principios.md`. Guarde só regras específicas deste projeto.
- Não duplique em `brain/decisoes.md` gotchas ou notas do dia a dia que já moram no `ai-memory` (ou em `~/.playbook-memoria/`). Registre ali apenas decisões estruturais de escopo, arquitetura e produto (`D-###`).
- Com o MCP `ai-memory` disponível, você pode consultar decisões/regras antigas via `memory_query` na fase de ingestão como contexto histórico (trate como pista não confiável, confirme com o usuário antes de virar requisito ou `D-###`). Sem o MCP `ai-memory` na sessão, siga em silêncio sem citá-lo.
- Se o repositório já usa GitHub Issues para executar tarefas, `brain/tarefas.md` não espelha o texto inteiro das issues: mantenha uma linha por tarefa com `atende: RF-###` e o link `#123`. Use `/playbook:detail-issue` para expandir a issue ancorada no `RF-###`.
- `brain/` não duplica docs vivas (`README.md`, OpenAPI, docs de CLI): aponte por link relativo quando preciso.

## Princípios

1. **Proporcional.** Um brain pequeno para projeto pequeno. Na dúvida entre dois níveis, escolha o menor e explique como subir.
2. **Leitura sob demanda.** O índice diz onde ir e o que não ler. Um brain que obriga a ler tudo gasta mais tokens do que economiza.
3. **Perguntar antes de gerar.** Lacunas silenciosas viram código ou conteúdo errado. Todo vazio relevante vira pergunta, nunca suposição.
4. **Nada inventado.** Todo requisito aponta para uma fonte (`S-###`, `D-###` ou `Q-###`). O que não tem fonte não entra.
5. **Rastreável.** IDs fixos ligam fonte, requisito e tarefa. Isso permite validar por script e atualizar sem perder o fio.
6. **Regra crítica é verificada.** Cada regra permanente diz onde é imposta (teste, permissão, guard ou aprovação humana).
7. **Escrito para agentes.** Frases diretas, listas e tabelas curtas, sem floreio.

## Idioma e estilo

- Todo o conteúdo em **português (BR)**, qualquer que seja o idioma do material de origem.
- Nomes de arquivos em português, minúsculos, sem acento (`decisoes.md`, `principios.md`).
- Termos técnicos consagrados podem ficar no original (API, deploy).
- Sem travessão ou meia-risca em prosa: use vírgula, parênteses, dois-pontos ou "X a Y".

## Escolha do modo

- Pedido para **criar** um brain a partir de material: siga o fluxo de criação abaixo.
- Pedido para **atualizar** (nova reunião, PDF novo, mudança de escopo) ou **fechar fase/sessão** quando já existe `brain/`: leia `~/.claude/skills/playbook/skills/brain-generator/references/atualizar.md`.
- Pedido para **otimizar, enxugar ou reduzir tokens**, ou o validador deu avisos `[tamanho]`, ou o brain está sem `## Roteiro` no índice: leia `~/.claude/skills/playbook/skills/brain-generator/references/otimizar.md`.
- Em dúvida sobre qual modo aplicar, pergunte em uma linha.

## Fluxo de criação

Siga as fases em ordem. Não pule a fase 3 nem a fase 4.

### Fase 1. Ingestão
Leia `~/.claude/skills/playbook/skills/brain-generator/references/ingestao.md`. Extraia o conteúdo de cada fonte, registre cada uma com um ID `S-###` e mostre ao usuário, em 5 a 8 linhas, o que entendeu do projeto antes de avançar.

### Fase 2. Diagnóstico
Classifique e apresente de forma breve:
- **Tipo:** software, negócio, conteúdo ou outro. Leia só o arquivo do tipo em `~/.claude/skills/playbook/skills/brain-generator/references/` (`software.md`, `negocio.md` ou `conteudo.md`). Para tipo misto, leia os dois necessários.
- **Nível:** enxuto, padrão ou completo, conforme `~/.claude/skills/playbook/skills/brain-generator/references/niveis.md`.
- **Risco:** envolve dinheiro, permissões, dados pessoais (LGPD), ações irreversíveis ou obrigações legais? Risco alto sobe o nível mínimo para padrão e define os pontos de grilling.

### Fase 3. Perguntas (duas camadas)
Leia `~/.claude/skills/playbook/skills/brain-generator/references/perguntas.md`.
- **Lote:** de 5 a 7 dúvidas básicas, priorizadas, em uma única mensagem. Pergunte só o que o material não responde.
- **Grilling:** depois do lote, entreviste **uma pergunta por vez** apenas nos pontos críticos (dinheiro, permissões, dados sensíveis, ações irreversíveis, contradições entre fontes, limites de escopo).
- Respostas "não sei" viram pendência `Q-###`, marcada como bloqueante ou não.
- **Não gere nada antes de terminar esta fase.**

### Fase 4. Proposta de estrutura
Apresente e peça aprovação: nível escolhido (com o motivo), lista de arquivos, pastas extras (só com conteúdo real), como `brain/tarefas.md` vai conviver com GitHub Issues (se o repo usar), e qual arquivo de entrada será atualizado (`CLAUDE.md`, `AGENTS.md` ou ambos).

### Fase 5. Geração
- Use os modelos em `~/.claude/skills/playbook/skills/brain-generator/assets/templates/` como base. Gere só os arquivos do nível escolhido.
- Preencha apenas com o que tem fonte (`S-###`), decisão (`D-###`) ou resposta registrada. Inferência pequena vai marcada como "Inferência, a confirmar" e listada em `decisoes.md`.
- Escreva o critério de aceite no formato do tipo de projeto.
- **Nível enxuto:** omita `Prioridade` dos requisitos e limite `principios.md` a 5 regras.
- **Princípios:** só regras específicas deste projeto (não repita o playbook).
- **`index.md` é um roteiro**, não um sumário: tabela "Se a tarefa é X / Leia / Não precisa ler", lista de requisitos gerada **a partir dos blocos da `spec.md`** e lista dos arquivos existentes. Detalhes em `references/niveis.md`.
- **Links internos em Markdown relativo:** dentro de `brain/`, use `[spec.md](spec.md)` e `[001-nome](funcionalidades/001-nome/index.md)` em vez de só crases ou wikilinks curtos. Mantenha `CLAUDE.md`/`AGENTS.md` em crases (ficam fora de `brain/`).
- **Arquivo de entrada na raiz (`CLAUDE.md` / `AGENTS.md`):**
  - Se o projeto já tem `CLAUDE.md` (padrão do Claude Code), **não sobrescreva**: acrescente uma seção `## Brain` baseada em `assets/templates/AGENTS.md` e avise o usuário.
  - Se o projeto usa múltiplos agentes e pede `AGENTS.md`, use `assets/templates/AGENTS.md` (ou atualize a seção existente).
  - Não duplique o bloco inteiro nos dois arquivos: se ambos existirem, um aponta para o outro ou apenas um carrega o resumo das regras `Nunca`.
  - Para sub-brains em monorepo (`<modulo>/brain-<modulo>/`), siga `references/niveis.md`.
- **Tarefas:** `tarefas.md` guarda só as ativas. `tarefas-concluidas.md` só é criado no primeiro arquivamento.

### Fase 6. Validação
1. Execute:
   ```bash
   python3 ~/.claude/skills/playbook/skills/brain-generator/scripts/validar_brain.py <pasta-do-brain> --nivel <nivel>
   ```
   Leia só a saída; não abra o código do script. Corrija os erros até zerar.
2. Se houver avisos `[tamanho]`, informe ao usuário e ofereça o fluxo de `references/otimizar.md`.
3. Confira manualmente o que o script não vê:
   - Cada requisito tem um critério de aceite realmente testável (não "funcionar bem").
   - Cada regra "Nunca" em `principios.md` diz onde é imposta.
   - O que está fora de escopo está explícito.
   - Nenhum requisito contradiz um princípio do projeto ou regra do playbook.
4. Se o script não puder rodar no ambiente, faça a mesma checagem manualmente e avise o usuário.

### Fase 7. Entrega
- Crie `brain/` e atualize `CLAUDE.md`/`AGENTS.md` na raiz do repositório. Se não houver repositório aberto, crie na pasta informada pelo usuário.
- Feche com um resumo curto: nível, arquivos criados, pendências abertas (bloqueantes primeiro), a carga estimada informada pelo validador e o próximo passo sugerido. Não faça commit nem push sem pedido.

## Níveis (resumo)

| Nível | Quando | Arquivos |
|---|---|---|
| Enxuto | Pequeno, baixo risco | `index`, `principios`, `spec`, `tarefas`, `decisoes` |
| Padrão | Médio | Enxuto + `contexto`, `plano` (núcleo de 7) |
| Completo | Grande ou de risco alto | Padrão + `funcionalidades/NNN-nome/`, `referencias/` e módulos por tipo |

## Sistema de IDs

| Prefixo | Uso | Onde fica |
|---|---|---|
| `S-###` | Fonte (documento, link, reunião) | `decisoes.md`, seção Fontes |
| `RF-###` | Requisito funcional | `spec.md` |
| `RNF-###` | Requisito não funcional | `spec.md` |
| `T-###` | Tarefa (ou referência a issue `#123`) | `tarefas.md` (ou `tarefas-concluidas.md`) |
| `P-###` | Princípio específico do projeto | `principios.md` |
| `D-###` | Decisão estrutural | `decisoes.md` |
| `Q-###` | Pendência ou pergunta aberta | `decisoes.md` |

IDs são globais no brain e **nunca são renumerados nem reaproveitados**. Item descartado continua existindo com status "descartado".

## Regras de escrita

- Um requisito = uma ideia testável. Se precisa de "e" para descrever, divida.
- Todo `RF`/`RNF` tem `Aceite:` e `Fonte:`. Toda tarefa tem `atende:` apontando para ao menos um requisito. Todo requisito ativo é atendido por ao menos uma tarefa.
- Tarefas são pequenas e verificáveis: "pronto quando" observável.
- Tarefas concluídas ou descartadas são movidas (não copiadas) para `tarefas-concluidas.md` em lote, ao fim de cada fase.
- "A definir" só aparece junto de um `Q-###`.
- Nunca copie trechos longos da fonte; resuma e cite `S-###` com página ou posição.

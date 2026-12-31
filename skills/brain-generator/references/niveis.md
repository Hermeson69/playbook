# Níveis do brain e estrutura de pastas

## Como escolher o nível

Avalie os sinais abaixo. O nível é o **maior** indicado por qualquer sinal de risco ou de complexidade, mas na dúvida entre dois níveis fique com o menor e diga como subir depois.

| Sinal | Enxuto | Padrão | Completo |
|---|---|---|---|
| Material de origem | até ~10 páginas | 10 a 40 páginas | mais de 40 páginas ou muitas fontes |
| Requisitos esperados | até ~8 | 9 a 25 | mais de 25 |
| Pessoas / áreas envolvidas | 1 a 2 | 3 a 5 ou 2+ áreas | várias equipes ou fases |
| Integrações com terceiros | nenhuma | algumas | muitas ou críticas |
| Risco (dinheiro, permissões, dados sensíveis, irreversível, regulação) | baixo | médio | alto |
| Funcionalidades independentes | 1 | até 3 | 4 ou mais, ou evoluem em paralelo |

Risco alto sobe para **pelo menos padrão**, mesmo em projeto pequeno. Várias funcionalidades independentes pedem **completo**.

O usuário pode sobrescrever o nível. Respeite, mas avise uma vez se achar que vai pesar demais ou ficar curto demais.

## Estrutura por nível

### Enxuto
```text
brain/
├── index.md
├── principios.md      (curto: no máximo 5 regras específicas do projeto)
├── spec.md            (contexto breve e abordagem em seções curtas; sem campo Prioridade)
├── tarefas.md
└── decisoes.md
```

### Padrão
```text
brain/
├── index.md
├── contexto.md
├── principios.md
├── spec.md
├── plano.md
├── tarefas.md
└── decisoes.md
```

### Completo
```text
brain/
├── index.md
├── contexto.md
├── principios.md
├── spec.md                         (visão, mapa das funcionalidades, requisitos transversais)
├── plano.md                        (abordagem geral e riscos)
├── tarefas.md                      (fases, ordem e tarefas transversais)
├── decisoes.md
├── funcionalidades/
│   └── 001-nome/
│       ├── spec.md
│       ├── plano.md
│       └── tarefas.md
├── referencias/                    (texto extraído de cada fonte: S-001.md ...)
└── <módulos do tipo de projeto>/
```

Nas funcionalidades, use os mesmos modelos de `spec`, `plano` e `tarefas`. Os IDs continuam globais (não reinicie a numeração por pasta). A `spec.md` da raiz só lista as funcionalidades e guarda o que vale para todas.

## Módulos extras (só no completo)

Escolha apenas os que terão conteúdo real:

| Tipo | Módulos possíveis |
|---|---|
| Software | `arquitetura/`, `api/`, `dados/`, `testes/` |
| Negócio | `mercado/`, `financeiro/`, `operacao/`, `riscos/`, `pessoas/` |
| Conteúdo | `publico/`, `tom-e-voz/`, `calendario/`, `canais/` |
| Qualquer | `stakeholders/`, `glossario/`, `anexos/` |

Para tipos que não estão na tabela, monte os módulos a partir do que o material exige e proponha na fase 4.

## Regras para pastas extras

1. **Só cria pasta com conteúdo real.** Nada de pasta vazia "por garantia".
2. **Toda pasta e arquivo é linkado no `index.md`**, com links Markdown relativos (`[nome](caminho.md)`) em vez de apenas crases. Isso mantém o brain navegável no Obsidian, VS Code e GitHub.
3. Pasta com mais de 2 ou 3 arquivos ganha um `index.md` curto próprio.
4. O usuário aprova a estrutura antes da geração.
5. Pastas novas surgidas em atualizações seguem as mesmas regras.

## Subir de nível

Proponha subir quando, ao atualizar, o brain ultrapassar os critérios do nível atual. Ao subir: crie só os arquivos que faltam, mova conteúdo sem renumerar IDs e registre a mudança em `decisoes.md`.

## Tarefas concluídas

`tarefas.md` guarda só as tarefas ativas. Ao fim de cada fase, mova (não copie) as `[x]` e `[-]` para `tarefas-concluidas.md`, que é criado no primeiro arquivamento. O índice o lista com "não ler por padrão". Os IDs não mudam.

## Convivência com GitHub Issues

Se o repositório usa GitHub Issues como fila de execução:
- `tarefas.md` mantém uma linha curta por entrega (`- [ ] T-001: resumo (#123) (atende: RF-001) · pronto quando: ...`).
- O detalhamento de código e checklist de implementação ficam na issue (use `/playbook:detail-issue`), não duplicados em `tarefas.md`.

## `index.md`: um roteiro, não um sumário

O índice é a porta de entrada e é lido com frequência, então precisa ser curto:

1. **Resumo e estado** (3 linhas): o que é o projeto, tipo, nível, versão, pendências bloqueantes.
2. **Roteiro:** tabela "Se a tarefa é... / Leia / Não precisa ler". Use só as linhas dos arquivos que existem no nível (no enxuto, "Mudar o rumo do projeto" aponta para a seção Objetivo da `spec.md`). Cite as regras "Nunca" (resumo no `CLAUDE.md`/`AGENTS.md`) e os requisitos transversais, se houver.
3. **Requisitos:** tabela de ID e título, gerada a partir dos blocos `### RF-###` / `### RNF-###` da `spec.md`. O validador confere se a lista bate com a spec.
4. **Arquivos:** uma linha com os arquivos e pastas que existem.

**Metas de tamanho:**
- Cerca de 40 linhas, sem contar a lista de requisitos.
- Arquivo de entrada (`CLAUDE.md` ou `AGENTS.md`) + `index.md` somando até ~800 tokens. Acima disso o validador avisa.
- Até ~25 requisitos ativos por `spec.md`. Acima disso, divida por funcionalidade (nível completo).

**No nível completo:** o índice da raiz lista as funcionalidades (uma linha cada). A lista de requisitos de cada funcionalidade fica no `index.md` da pasta dela, e a spec geral lista só os requisitos transversais.

## Sub-brains (monorepo ou laboratório)

- **Quando usar:** módulos ou pacotes dentro de um repositório que já tem `brain/` e `CLAUDE.md`/`AGENTS.md` na raiz.
- **Nome recomendado:** `<modulo>/brain-<modulo>/`, sem `CLAUDE.md`/`AGENTS.md` próprio.
- **Herança:** o `index.md` do sub-brain declara explicitamente que valem as regras `Nunca` do arquivo de entrada da raiz e o `principios.md` local (sem duplicar regras nem contradizer a raiz).
- **Validador:** `validar_brain.py` detecta o `CLAUDE.md` ou `AGENTS.md` ancestral automaticamente (basta que ele aponte para o caminho do sub-brain ou para o padrão `brain-<nome>/index.md`).

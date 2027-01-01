<div align="center">

<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="doc/img/playbook-logo-branco.svg">
    <img alt="playbook" src="doc/img/playbook-logo-preto.svg" width="360">
  </picture>
</h1>

**Explique uma vez. Seus agentes lembram.**

Regras e skills que levam o seu jeito de trabalhar a todos os projetos do Claude Code, e uma memória por projeto que ele divide com os outros agentes.

[![Validate](https://github.com/Hermeson69/playbook/actions/workflows/validate.yml/badge.svg)](https://github.com/Hermeson69/playbook/actions/workflows/validate.yml)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Markdown](https://img.shields.io/badge/feito%20em-markdown-1f6feb)

[Instalar](#instalar) · [Skills](#skills) · [Regras](#regras) · [Memória](#memória) · [Como funciona](#como-funciona) · [Personalizar](#personalizar)

</div>

---

## O problema

Você corrige o Claude num projeto. No projeto seguinte, ele erra igual. O `CLAUDE.md` vira um texto enorme, copiado de repo em repo, que ocupa contexto até quando você só quer mudar um botão.

E quando você troca de sessão ou de agente, explica tudo de novo: a regra do negócio, o que foi decidido, onde parou.

## A solução

- **Uma fonte só.** Corrija aqui e vale em todos os projetos.
- **Contexto leve.** A regra de Drizzle só entra quando você abre um arquivo de banco. A de Docker, só no `Dockerfile`.
- **Aprende com você.** `/playbook:aprender` lê suas correções, propõe a regra e só grava o que você aprovar.
- **O projeto manda.** O que o código já usa vence o playbook.
- **Lembra do projeto.** Regras do negócio, decisões e onde você parou voltam na próxima sessão.
- **Serve a vários agentes.** Claude Code, `agy`, Codex e outros leem as mesmas notas do projeto.
- **Markdown e scripts curtos.** Dá para ler, editar e versionar tudo.

## Instalar

```bash
git clone https://github.com/Hermeson69/playbook.git ~/Projetos/playbook
~/Projetos/playbook/install.sh
```

Abra uma sessão nova do Claude Code e pronto. Para conferir, digite `/memory`: o `global/CLAUDE.md` aparece na lista.

O instalador cria dois symlinks e acrescenta uma linha ao seu `~/.claude/CLAUDE.md`. Pode rodar mais de uma vez e, se houver conflito, ele para sem mudar nada. No Windows, symlink exige admin ou modo desenvolvedor.

## Skills

Peça do seu jeito. Não precisa citar o nome da skill.

| Skill | Você diz | Você recebe |
|---|---|---|
| **`expo-screen`** | "cria a tela de notificações" | Rota, tela, estilos, textos, estados de carregando, erro e vazio, e o teste |
| **`web-page`** | "quero uma página /contato" | Rota, seções em componentes, estados do formulário e o link no site |
| **`api-endpoint`** | "preciso de um CRUD de pedidos" | Módulo em camadas no Express ou FastAPI, validação, erros, paginação e documentação |
| **`drizzle-migration`** | "renomeia a coluna phone" | Schema e usos atualizados, com aviso antes de qualquer passo que apague dados |
| **`lembrar`** | "guarda essa regra do negócio", "como a gente resolveu X?" | Nota do projeto para você aprovar, ou o trecho da sessão antiga que responde |
| **`handoff`** | "passa isso pro agy" | O texto da tarefa enviado direto ao agente, com estado, decisões e limites, e a revisão na volta |
| **`aprender`** | `/playbook:aprender` | Lista de regras novas para você aprovar, sem repetir as que já existem |
| **`ensinar`** | "me ensina o que você fez fora do padrão" | Cada desvio com a regra (`arquivo:linha`), o porquê e o jeito certo, sem alterar nada |
| **`commit`** | "commita isso" | Agrupa o diff em commits lógicos no padrão do repo e pede aprovação antes de executar |
| **`git-pr`** | "abre o PR" | Template de PR em PT-BR, keyword `Closes #N` em inglês e fallback REST do `gh` e limpeza da branch depois do merge |
| **`contestar`** | "contesta o que foi feito" | Ataque read-only em 5 eixos (lógica, custo, código, legibilidade, usabilidade) com repro |
| **`detail-issue`** | "detalha a issue #42" | Especificação ancorada em `arquivo:linha` com passos e critérios de aceite |
| **`brain-generator`** | "gera o brain desse projeto" | Spec SDD em `brain/` versionada no git, com IDs rastreáveis, aceite EARS e validação por script |
| **`pr-comment`** | "posta os comentários no PR" | Review agrupada com comentários inline ancorados só em linhas válidas do diff |
| **`delegate-pane`** | "delega pro opencode numa pane" | Agente aberto numa aba do Herdr ou pane do tmux, com a tarefa enviada direto |
| **`read-pane`** | "vê como está a pane ao lado" | Leitura read-only de outra pane ou agente em Herdr/tmux |

### O que muda na prática

Mesmo pedido e mesmo projeto, com as regras ativas, sem e com a skill. Uma execução de cada:

| Pedido | Sem a skill | Com a skill |
|---|---|---|
| Tela mobile | Sem estado de erro e sem teste da tela nova | Erro com "Tentar novamente" e teste dos estados |
| Página web | Textos soltos no JSX e nenhum link para a página | Textos no `data.ts` e link no rodapé |
| Módulo FastAPI | Migration escrita à mão | Migration deixada para o Alembic, com o comando a rodar |

## Regras

Cada arquivo entra no contexto só quando o Claude abre um arquivo que combina.

| Regra | Carrega em |
|---|---|
| `typescript` | `.ts` e `.tsx` (sufixos `Record`/`Schema`, `env` centralizado, tipos estritos) |
| `react-native` | Rotas, features e estilos de app Expo |
| `react-web` | Páginas e componentes React, Tailwind, acessibilidade e verificação visual |
| `pwa` | Stack PWA (React + Vite, routers, storage tipado, tokens e Service Worker) |
| `flutter` | Apps Flutter (`.dart`, `pubspec.yaml` e locales com `AppLocalizations`) |
| `animation` | Componentes web e hooks com GSAP, Lenis ou Three.js |
| `express` | API Express 5: tipagem, camadas, contrato HTTP, tempo, erros, async e logs |
| `drizzle` | Schema, repositories e migrations |
| `python` | `.py` (tipagem, docstrings, estrutura, tempo, erros, async e logs) |
| `fastapi` | Camadas, DI, contrato HTTP, schemas, erros e ponteiro para `tempest-fastapi-sdk` |
| `fastapi-database` | Models SQLAlchemy 2.0 async sem `relationship()`, queries em lote, repositories e migrations Alembic |
| `backend-patterns` | Transações, outbox, webhooks, fluxos financeiros, storage, filas e Web Push + SSE |
| `backend-security` | Auth, escopo 404, guards, LGPD, auditoria e logs sem PII |
| `backend-testing` | Suíte pytest, docstring `Cenário`/`Esperado`, test doubles e invariantes estruturais |
| `frontend-testing` | Testes React e React Native: o que testar, buscas, mocks e armadilhas |
| `django` | CBVs, OO e `querysets.py` como repository em projetos Django/DRF |
| `packages-and-docs` | Pacotes publicados, `make publish`/`docs-deploy`, smoke `python -I` e README de SDK |
| `dependencies` | Depender vs implementar, leitura da fonte de libs base, pins e issues em SDKs próprios |
| `workflow-and-review` | Causa raiz, worktrees, arquivos lineares, code review, comentários inline e verificação de achados |
| `docker` | `Dockerfile` e compose (incluindo profiles multiambiente) |
| `github-actions` | Workflows e `eas.json`, com build de iOS e Android |

O que vale em toda conversa, como estilo de resposta, commits e pull requests, fica no `global/CLAUDE.md`, com no máximo 50 linhas.

**Modelos prontos** em `templates/`: [pull request](templates/pull-request.md), [`CLAUDE.md` de projeto](templates/CLAUDE.projeto.md) e [workflow do EAS para iOS e Android](templates/workflows/eas-build-submit.yml).

## Memória

As regras valem em todos os projetos. A memória guarda o que só vale em **um**:

| Nota | Guarda |
|---|---|
| `negocio.md` | Regras do domínio, termos e exceções |
| `decisoes.md` | O que foi decidido e por quê |
| `agora.md` | Onde o trabalho parou e o próximo passo |

- **Gravar:** `/playbook:lembrar` propõe e só grava o que você aprovar. Nada é capturado sem você ligar.
- **Ler:** ao abrir a sessão, um hook entrega o `agora.md` e só os títulos das outras notas. O Claude abre a nota quando a tarefa pede.
- **Onde fica:** em `~/.playbook-memoria/<projeto>/`, com git local e sem remoto. Nunca neste repo.

Os comandos abaixo são do `~/.claude/skills/playbook/scripts/memoria.sh`. Rode na pasta do projeto.

### Buscar em sessões antigas

Pergunte "como a gente resolveu X?" ou rode:

```bash
memoria.sh buscar frete grátis            # todas as palavras na mesma fala
memoria.sh buscar frete --sessao 1a2b3c4d # mais trechos de uma sessão
memoria.sh buscar frete --em ~/outro/repo # outro projeto, só quando você pede
```

Lê as conversas que o Claude Code e o agy já guardam em disco. Não copia nada, esconde o que parece segredo e devolve no máximo uns 450 tokens (1.100 com `--sessao`). O Claude Code apaga conversas com mais de 30 dias; para guardar por mais tempo, aumente `cleanupPeriodDays` no `~/.claude/settings.json`.

### Anotar sozinho onde parou

```bash
memoria.sh captura ligar      # só neste projeto; vem desligada
memoria.sh captura desligar   # desliga e apaga o rascunho
```

No fim da sessão, um script anota a branch, os arquivos sem commit, o último commit e o caminho da conversa. Não guarda texto da conversa e não gasta token para gravar. A próxima sessão mostra esse rascunho como não aprovado. Só o último fica, e ele some depois de 14 dias ou quando o `agora.md` for mais novo.

No agy, que não tem evento de fim de sessão, o rascunho é refeito a cada resposta terminada. Lá é preciso rodar `memoria.sh ligar agy` uma vez.

### Usar em outros agentes

As notas são as mesmas para todos. O Claude Code já vem ligado; para os outros, rode uma vez:

```bash
~/.claude/skills/playbook/scripts/memoria.sh ligar agy       # ou codex, copilot, gemini, opencode
~/.claude/skills/playbook/scripts/memoria.sh ligar <arquivo> # qualquer agente com arquivo de instruções e terminal
```

O comando acrescenta um trecho marcado ao arquivo de instruções do agente, sem mexer no resto. No agy, também põe o hook da captura. `desligar` tira os dois. No Claude, um hook entrega a memória; nos outros, o agente é instruído a buscá-la e pode pedir permissão para rodar o script.

O OpenCode deixa de ler o `~/.claude/CLAUDE.md` quando tem um `AGENTS.md` global próprio.

### Passar para outro agente

A skill `handoff` monta o texto da tarefa e envia direto, por uma aba do Herdr, pane do tmux ou bloco para colar. Nenhum arquivo é criado no projeto. Antes, ela lê sozinha o `agora.md` e o que mudou no git. Com o ai-memory, o handoff também fica guardado para outra sessão.

O modelo é o mesmo em qualquer projeto:

1. O Claude planeja, numa branch nova, e divide em tarefas.
2. O outro agente escreve o código de uma tarefa e para, sem commitar.
3. O Claude lê o diff, roda as checagens leves e devolve o que falhou ou faz um commit pequeno.
4. Push, PR e merge são seus.

### Usar o ai-memory no lugar da nossa memória

A memória do playbook já resolve para um dev com poucos agentes. Se você quer mais automação ou divide a memória com um time, troque pelo [ai-memory](https://github.com/akitaonrails/ai-memory), um servidor que roda na sua máquina:

| | Memória do playbook | ai-memory |
|---|---|---|
| Instalar | Já vem | À parte |
| Notas | Markdown em `~/.playbook-memoria` | Wiki e banco em `~/.local/share/ai-memory` |
| Captura | Só onde parou, se você ligar | Seus pedidos e trechos do uso de ferramentas |
| Busca | `memoria.sh buscar` | `memory_query` ou `http://127.0.0.1:49374/web` |

**Como os dois trabalham juntos:** com o ai-memory conectado, `lembrar`, `handoff` e `aprender` passam a usar ele sozinhos, sem configurar nada no playbook. As regras e as skills continuam as nossas. O `memoria.sh buscar` também continua funcionando.

**Para não duplicar:**

- Rode `memoria.sh captura desligar` nos projetos em que o ai-memory captura.
- As notas antigas não são copiadas. Peça ao agente para levar as que importam com o `lembrar` e depois apague a pasta do projeto em `~/.playbook-memoria`.
- Confira com `memoria.sh status` qual está valendo.

O que ele captura é pista, não regra: só vira regra do playbook pelo `/playbook:aprender`, com o seu ok.

<details>
<summary><b>Instalar o ai-memory</b></summary>

Por padrão ele captura todos os projetos. Para capturar só os que você marcar, [instale o binário](https://github.com/akitaonrails/ai-memory/blob/main/docs/install.md), rode `ai-memory init` e ajuste o `~/.local/share/ai-memory/config.toml` **antes** do `setup`. Se a chave ou a seção já existir, edite em vez de repetir:

```toml
# no topo, antes de qualquer [seção]
embedding_provider = "none"        # sem baixar o modelo de busca

[profile]
inject_on_session_start = false    # preferência só vira regra pelo /playbook:aprender
```

Depois ligue os hooks em modo allowlist e conecte os agentes que você usa:

```bash
ai-memory install-hooks --agent claude-code --apply --capture-mode allowlist
ai-memory install-hooks --agent antigravity-cli --apply --capture-mode allowlist
ai-memory setup --agent claude-code --agent antigravity-cli --plan   # só mostra
ai-memory setup --agent claude-code --agent antigravity-cli
ai-memory project init             # em cada projeto que quiser capturar
```

Reinicie os agentes e confira com `ai-memory doctor`. O modelo do marcador está em [templates/ai-memory.toml.example](templates/ai-memory.toml.example).

</details>

<details>
<summary><b>Remover o ai-memory</b></summary>

1. **Veja o que vai sair.** Sem `--apply`, nada muda:

   ```bash
   ai-memory uninstall
   ```

2. **Guarde o que quiser manter.** A wiki é Markdown comum:

   ```bash
   cp -r ~/.local/share/ai-memory/wiki ~/ai-memory-wiki
   ```

3. **Desligue dos agentes.** Tira os hooks, a entrada MCP, as skills `ai-memory-*` e o serviço. O resto da configuração fica:

   ```bash
   ai-memory uninstall --apply
   ```

4. **Apague os dados e o programa.** Não tem volta, e só vale para a instalação pelo `install.sh` dele no Linux:

   ```bash
   rm -r ~/.local/share/ai-memory ~/.local/lib/ai-memory
   rm ~/.local/bin/ai-memory
   ```

5. **Tire o marcador** `.ai-memory.toml` da raiz de cada projeto que você marcou.
6. **Reinicie os agentes** e confira: `systemctl --user status ai-memory` não deve achar o serviço, e `claude mcp list` não deve listar o `ai-memory`.

Para só parar por um tempo, sem remover: `systemctl --user disable --now ai-memory`. Para voltar: `systemctl --user enable --now ai-memory`.

Sem ele, `lembrar` e `handoff` voltam a usar as notas locais. As notas gravadas no ai-memory não são copiadas para lá.

</details>

### Servidor MCP unificado (opcional)

Em [`mcp/`](mcp/README.md) há um gateway MCP (`playbook-mcp`) em Python + `uv` que coloca **playbook**, **`brain/`** e **`ai-memory`** (com fallback silencioso para `memoria.sh`) atrás de **8 ferramentas orientadas à linguagem natural**: `context_brief`, `playbook_consult`, `brain_inspect`, `memory_search`, `memory_save` (dry-run até aprovação), `handoff` (dry-run até aprovação), `learn_review` e `stack_status`.

```bash
uv sync --directory mcp
claude mcp add playbook -- uv run --frozen --directory ~/Projetos/playbook/mcp playbook-mcp
agy mcp add playbook -- uv run --frozen --directory ~/Projetos/playbook/mcp playbook-mcp
```

## Como funciona

```mermaid
%%{init: {"theme": "base", "themeVariables": {"lineColor": "#768390", "textColor": "#ffffff", "edgeLabelBackground": "#1f2937"}}}%%
flowchart LR
  A["Você explica"] -->|vale em todos| C["aprender"]
  A -->|só neste projeto| D["lembrar"]
  C -->|você aprova| G["Regra"]
  D -->|você aprova| H["Nota do projeto"]
  G --> I["Claude Code"]
  H --> I
  H --> J["Outros agentes"]
  I <-->|handoff| J
  I -->|trabalho feito| E["ensinar"]
  E -->|vale virar regra| C
  I -->|fim da sessão| M["Sessões e rascunho"]
  J --> M
  M -->|buscar, onde parou| I

  classDef step fill:#1f2937,stroke:#768390,color:#ffffff
  classDef main fill:#9a3412,stroke:#768390,color:#ffffff
  classDef good fill:#166534,stroke:#768390,color:#ffffff
  class A step
  class C,D,E main
  class G,H,I,J,M good
  linkStyle default stroke:#768390,stroke-width:2px,color:#ffffff
```

O que você não aprova é descartado. A `ensinar` mostra onde o trabalho fugiu das regras. As sessões antigas voltam pela busca, e o rascunho de onde parou, se você ligar a captura. As regras carregam no Claude Code; as notas do projeto, em qualquer agente que você ligar.

| Conteúdo | Lugar | Quando carrega |
|---|---|---|
| Vale em toda conversa | `global/CLAUDE.md` | Sempre |
| Vale para um tipo de arquivo | `global/rules/` | Ao abrir um arquivo do `paths` |
| Passo a passo de uma tarefa | `skills/` | Quando o pedido combina |
| Só existe em um projeto | `CLAUDE.md` do projeto | Naquele projeto |
| Memória de um projeto | `~/.playbook-memoria/` | Onde parou e os títulos, ao abrir a sessão; a nota, quando servir |
| Tarefa passada a outro agente | Direto no agente; no ai-memory, se você usa | Ao passar ou retomar |

## Personalizar

Estas regras refletem o meu jeito de trabalhar. Para usar o seu, faça um fork e troque `global/CLAUDE.md` e `global/rules/`.

Só entra regra que o Claude errou ou que você já explicou duas vezes. Nunca segredo, token ou dado de cliente.

```bash
./scripts/check.sh           # frontmatter, limites, instalador e memória
claude plugin validate .     # formato do plugin
```

O `check.sh` precisa de Python 3 com PyYAML. O CI roda os dois a cada push e, todo dia 1º, abre uma issue de revisão para apagar regra velha e juntar as repetidas.

## Perguntas

**Vai pesar no meu contexto?**
O `global/CLAUDE.md` e as descrições das skills entram sempre. As regras e o corpo das skills, só quando servem. Da memória entram no máximo 40 linhas de onde você parou e 30 títulos de cada outra nota.

**E se contradisser o meu projeto?**
As regras dizem que o que o projeto já usa vence. Se notar um conflito, corrija a regra aqui.

**Por que não instalar por marketplace?**
Um plugin não carrega `CLAUDE.md` nem `rules/`. O `install.sh` liga as três partes.

**Como atualizo?**
`git pull` na pasta do repo. Os symlinks já apontam para ela. Se mudar a pasta de lugar, apague o symlink `~/.claude/skills/playbook` e rode de novo o `install.sh` e o `memoria.sh ligar`.

## Desinstalar

1. Se ligou outros agentes, rode `~/.claude/skills/playbook/scripts/memoria.sh desligar <agente>` para cada um.
2. Apague a linha `@~/.claude/skills/playbook/global/CLAUDE.md` do `~/.claude/CLAUDE.md`.
3. Rode `rm ~/.claude/rules ~/.claude/skills/playbook`. São só symlinks.
4. Apague a pasta do repo, se quiser.
5. As notas continuam em `~/.playbook-memoria`. Apague só se não precisar mais delas.

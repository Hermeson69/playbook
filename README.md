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
| **`lembrar`** | "guarda essa regra do negócio" | Nota do projeto para você aprovar, que volta nas próximas sessões |
| **`handoff`** | "passa isso pro agy" | Um `.handoff/handoff.md` com estado, decisões e próximos passos, o prompt para colar e a revisão na volta |
| **`aprender`** | `/playbook:aprender` | Lista de regras novas para você aprovar, sem repetir as que já existem |
| **`ensinar`** | "me ensina o que você fez fora do padrão" | Cada desvio com a regra (`arquivo:linha`), o porquê e o jeito certo, sem alterar nada |
| **`commit`** | "commita isso" | Agrupa o diff em commits lógicos no padrão do repo e pede aprovação antes de executar |
| **`git-pr`** | "abre o PR" | Template de PR em PT-BR, keyword `Closes #N` em inglês e fallback REST do `gh` e limpeza da branch depois do merge |
| **`contestar`** | "contesta o que foi feito" | Ataque read-only em 5 eixos (lógica, custo, código, legibilidade, usabilidade) com repro |
| **`detail-issue`** | "detalha a issue #42" | Especificação ancorada em `arquivo:linha` com passos e critérios de aceite |
| **`pr-comment`** | "posta os comentários no PR" | Review agrupada com comentários inline ancorados só em linhas válidas do diff |
| **`delegate-pane`** | "delega pro opencode numa pane" | Worktree isolado, briefing `.agent-task.md` e agente iniciado em Herdr ou tmux |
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
| `fastapi` | Camadas, DI, contrato HTTP, SQLAlchemy sem `relationship()` e seção opcional do `tempest-fastapi-sdk` |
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

- **Gravar:** `/playbook:lembrar` propõe e só grava o que você aprovar. Nada é capturado escondido.
- **Ler:** ao abrir a sessão, um hook entrega o `agora.md` e só os títulos das outras notas. O Claude abre a nota quando a tarefa pede.
- **Onde fica:** em `~/.playbook-memoria/<projeto>/`, com git local e sem remoto. Nunca neste repo.

### Usar em outros agentes

As notas são as mesmas para todos. O Claude Code já vem ligado; para os outros, rode uma vez:

```bash
~/.claude/skills/playbook/scripts/memoria.sh ligar agy       # ou codex, copilot, gemini, opencode
~/.claude/skills/playbook/scripts/memoria.sh ligar <arquivo> # qualquer agente com arquivo de instruções e terminal
```

O comando acrescenta um trecho marcado ao arquivo de instruções do agente, sem mexer no resto. `desligar` tira. No Claude, um hook entrega a memória; nos outros, o agente é instruído a buscá-la e pode pedir permissão para rodar o script.

O OpenCode deixa de ler o `~/.claude/CLAUDE.md` quando tem um `AGENTS.md` global próprio.

### Passar para outro agente

A skill `handoff` escreve um `.handoff/handoff.md` na raiz do projeto, fora do git, com as notas que servem à tarefa. O outro agente lê, executa e preenche o "Retorno"; o Claude confere o diff na volta.

### O básico do ai-memory

O [ai-memory](https://github.com/akitaonrails/ai-memory) é opcional. É um servidor que roda na sua máquina e dá a mesma memória a vários agentes:

1. **Captura:** hooks no Claude Code, no agy e em outros agentes registram o começo da sessão, seus pedidos e trechos do uso de ferramentas.
2. **Guarda:** tudo fica em `~/.local/share/ai-memory`, num banco local e numa wiki em Markdown separada por projeto.
3. **Devolve:** o agente consulta a memória pelas ferramentas MCP (`memory_query`, `memory_briefing`), e uma sessão nova recebe o handoff que a anterior deixou.

| Você quer | Faça |
|---|---|
| Capturar um projeto (no modo allowlist) | `ai-memory project init` na raiz dele |
| Ver o que ele sabe | Pergunte "o que você lembra deste projeto?" ou abra `http://127.0.0.1:49374/web` |
| Conferir se está capturando | `ai-memory doctor` |
| Guardar uma regra ou decisão | `/playbook:lembrar` |

O que ele captura é pista, não regra: só vira regra do playbook pelo `/playbook:aprender`, com o seu ok.

<details>
<summary><b>Instalar e integrar o ai-memory ao playbook</b></summary>

Quando o [ai-memory](https://github.com/akitaonrails/ai-memory) está instalado, ele assume o papel de **única memória persistente** (captura automática de sessões, busca híbrida, wiki por projeto, handoffs, lint e perfil global), enquanto o playbook cuida dos **padrões curados e aprovados por você** e do **refino evolutivo**:

- **`ai-memory`** guarda sessões, `_rules/`, `decisions/`, `gotchas/`, `procedures/` e handoffs.
- **`/playbook:lembrar`** grava direto no `ai-memory` (`memory_write_page`) quando o MCP está disponível e cai para `~/.playbook-memoria/` só quando não está — evitando duas memórias paralelas.
- **`/playbook:handoff`** usa `memory_handoff_begin` / `memory_handoff_list` / `memory_handoff_accept` e gera `.handoff/handoff.md` como espelho portátil para agentes sem MCP.
- **`/playbook:aprender`** lê correções da conversa, `rule_suggestion` do `memory_lint`, páginas `_rules/`/`gotchas/`/`decisions/` e `ai-memory profile review`. Cada item aprovado vira regra em `global/rules/` / `CLAUDE.md`, **guard automático** no projeto (quando verificável por código/teste) ou descarte — e a página de origem recebe `memory_feedback` (`helpful` / `stale`) para fechar o ciclo.

Para travar o escopo do projeto (especialmente em clientes MCP estáticos como `--no-session-id`), copie [templates/ai-memory.toml.example](templates/ai-memory.toml.example) para `.ai-memory.toml` na raiz do repositório ou rode `ai-memory project init`. Confira o modo ativo em qualquer pasta com:

```bash
bash ~/.claude/skills/playbook/scripts/memoria.sh status
```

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

Sem ele, `lembrar` e `handoff` voltam a usar as notas locais e o `.handoff/handoff.md`. As notas gravadas no ai-memory não são copiadas para lá.

</details>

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
  I -.->|sessões| M["ai-memory (opcional)"]
  J -.->|sessões| M
  M -.->|pistas| C

  classDef step fill:#1f2937,stroke:#768390,color:#ffffff
  classDef main fill:#9a3412,stroke:#768390,color:#ffffff
  classDef good fill:#166534,stroke:#768390,color:#ffffff
  classDef opt fill:#1e3a8a,stroke:#768390,color:#ffffff,stroke-dasharray:4 3
  class A step
  class C,D,E main
  class G,H,I,J good
  class M opt
  linkStyle default stroke:#768390,stroke-width:2px,color:#ffffff
```

O que você não aprova é descartado. A `ensinar` mostra onde o trabalho fugiu das regras. A linha tracejada só existe com o ai-memory instalado: ele guarda as sessões, e a nota do `lembrar` passa a ficar nele. As regras carregam no Claude Code; as notas do projeto, em qualquer agente que você ligar.

| Conteúdo | Lugar | Quando carrega |
|---|---|---|
| Vale em toda conversa | `global/CLAUDE.md` | Sempre |
| Vale para um tipo de arquivo | `global/rules/` | Ao abrir um arquivo do `paths` |
| Passo a passo de uma tarefa | `skills/` | Quando o pedido combina |
| Só existe em um projeto | `CLAUDE.md` do projeto | Naquele projeto |
| Memória de um projeto | `~/.playbook-memoria/` | Onde parou e os títulos, ao abrir a sessão; a nota, quando servir |
| Tarefa passada a outro agente | `.handoff/handoff.md` do projeto | Ao passar ou retomar |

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

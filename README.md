<div align="center">

<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="doc/img/playbook-logo-branco.svg">
    <img alt="playbook" src="doc/img/playbook-logo-preto.svg" width="360">
  </picture>
</h1>

**Explique uma vez. O Claude Code lembra em todos os projetos.**

Regras que carregam sozinhas pelo tipo de arquivo, skills que criam telas e endpoints na sua arquitetura e um comando que transforma correção em regra.

[![Validate](https://github.com/Hermeson69/playbook/actions/workflows/validate.yml/badge.svg)](https://github.com/Hermeson69/playbook/actions/workflows/validate.yml)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Markdown](https://img.shields.io/badge/feito%20em-markdown-1f6feb)

[Instalar](#instalar) · [Skills](#skills) · [Regras](#regras) · [Memória](#memória) · [Como funciona](#como-funciona) · [Personalizar](#personalizar)

</div>

---

## O problema

Você corrige o Claude num projeto. No projeto seguinte, ele erra igual. O `CLAUDE.md` vira um texto enorme, copiado de repo em repo, que ocupa contexto até quando você só quer mudar um botão.

## A solução

- **Uma fonte só.** Corrija aqui e vale em todos os projetos.
- **Contexto leve.** A regra de Drizzle só entra quando você abre um arquivo de banco. A de Docker, só no `Dockerfile`.
- **Aprende com você.** `/playbook:aprender` lê suas correções, propõe a regra e só grava o que você aprovar.
- **O projeto manda.** O que o código já usa vence o playbook.
- **Lembra do projeto.** Regras do negócio, decisões e onde você parou voltam sozinhas na próxima sessão.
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
| `typescript` | `.ts` e `.tsx` |
| `react-native` | Rotas, features e estilos de app Expo |
| `react-web` | Páginas e componentes React, com Tailwind e acessibilidade |
| `animation` | Componentes web e hooks com GSAP, Lenis ou Three.js |
| `express` | Rotas, controllers, services e schemas |
| `drizzle` | Schema, repositories e migrations |
| `python` | `.py` |
| `fastapi` | Módulos da API e migrations |
| `docker` | `Dockerfile` e compose |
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

### Opcional: ai-memory

O [ai-memory](https://github.com/akitaonrails/ai-memory) captura as sessões por hooks e entrega o contexto ao próximo agente sozinho. O `install.sh` não instala nem depende dele.

Esta configuração só captura os projetos que você marcar e não injeta preferência que você não aprovou. Depois de [instalar o binário](https://github.com/akitaonrails/ai-memory/blob/main/docs/install.md), rode `ai-memory init` e ajuste o `~/.local/share/ai-memory/config.toml`. Se a chave ou a seção já existir, edite em vez de repetir:

```toml
# no topo, antes de qualquer [seção]
embedding_provider = "none"        # sem baixar o modelo de busca

[profile]
inject_on_session_start = false    # preferência só vira regra pelo /playbook:aprender
```

Ligue os hooks em modo allowlist **antes** do `setup`:

```bash
ai-memory install-hooks --agent claude-code --apply --capture-mode allowlist
ai-memory install-hooks --agent antigravity --apply --capture-mode allowlist
ai-memory setup --agent claude-code --agent antigravity --plan   # só mostra
ai-memory setup --agent claude-code --agent antigravity
touch .ai-memory.toml              # em cada projeto que quiser capturar
```

Com ele instalado, o `/playbook:aprender` também lê o `ai-memory profile review`. Nada é gravado sem o seu ok. Para remover: `ai-memory uninstall --apply`.

## Como funciona

```mermaid
%%{init: {"theme": "base", "themeVariables": {"lineColor": "#768390", "textColor": "#ffffff", "edgeLabelBackground": "#1f2937"}}}%%
flowchart LR
  A["Você corrige o Claude"] --> B["/playbook:aprender"]
  B --> C{"Você aprova?"}
  C -->|sim| D["Regra no playbook"]
  C -->|não| E["Descartada"]
  D --> F["Vale em todos os projetos"]
  F --> A

  classDef step fill:#1f2937,stroke:#768390,color:#ffffff
  classDef main fill:#9a3412,stroke:#768390,color:#ffffff
  classDef good fill:#166534,stroke:#768390,color:#ffffff
  class A,C,E step
  class B main
  class D,F good
  linkStyle default stroke:#768390,stroke-width:2px
```

| Conteúdo | Lugar | Quando carrega |
|---|---|---|
| Vale em toda conversa | `global/CLAUDE.md` | Sempre |
| Vale para um tipo de arquivo | `global/rules/` | Ao abrir um arquivo do `paths` |
| Passo a passo de uma tarefa | `skills/` | Quando o pedido combina |
| Só existe em um projeto | `CLAUDE.md` do projeto | Naquele projeto |
| Memória de um projeto | `~/.playbook-memoria/` | Ao abrir a sessão |
| Tarefa passada a outro agente | `.handoff/handoff.md` do projeto | Ao passar ou retomar |

## Personalizar

Estas regras refletem o meu jeito de trabalhar. Para usar o seu, faça um fork e troque `global/CLAUDE.md` e `global/rules/`.

Só entra regra que o Claude errou ou que você já explicou duas vezes. Nunca segredo, token ou dado de cliente.

```bash
./scripts/check.sh           # frontmatter, limites, caminhos e instalador
claude plugin validate .     # formato do plugin
```

O `check.sh` precisa de Python 3 com PyYAML. O CI roda os dois a cada push e, todo dia 1º, abre uma issue de revisão para apagar regra velha e juntar as repetidas.

## Perguntas

**Vai pesar no meu contexto?**
O `global/CLAUDE.md` e as descrições das skills entram sempre. As regras e o corpo das skills, só quando servem.

**E se contradisser o meu projeto?**
As regras dizem que o que o projeto já usa vence. Se notar um conflito, corrija a regra aqui.

**Por que não instalar por marketplace?**
Um plugin não carrega `CLAUDE.md` nem `rules/`. O `install.sh` liga as três partes.

**Como atualizo?**
`git pull` na pasta do repo. Os symlinks já apontam para ela.

## Desinstalar

1. Apague a linha `@~/.claude/skills/playbook/global/CLAUDE.md` do `~/.claude/CLAUDE.md`.
2. Rode `rm ~/.claude/rules ~/.claude/skills/playbook`. São só symlinks.
3. Apague a pasta do repo, se quiser.
4. Se ligou outros agentes, rode antes `scripts/memoria.sh desligar <agente>` para cada um.
5. As notas continuam em `~/.playbook-memoria`. Apague só se não precisar mais delas.

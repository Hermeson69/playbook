# playbook-mcp

Servidor MCP unificado (gateway único em `stdio`) que interliga **playbook** (regras e skills), **`brain/`** (spec SDD versionada no git) e **`ai-memory`** (com fallback silencioso para `scripts/memoria.sh` e `scripts/sessoes.py`).

## Ferramentas expostas (8)

| Tool | Intenção em linguagem natural | Escrita? |
|---|---|---|
| `context_brief` | "entenda este projeto", "o que preciso saber antes de mexer nisso?" | Não |
| `playbook_consult` | "qual padrão vale aqui?", "como abro PR?", "lê a skill X" | Não |
| `brain_inspect` | "como está o brain?", "lê o RF-001", "valida a spec" | Não |
| `memory_search` | "como a gente resolveu X?", "lembra da conversa sobre Y?" | Não |
| `memory_save` | "lembra disso", "salva essa decisão" | **Dry-run até `approved=True`** |
| `handoff` | "passa isso pro agy", "retoma de onde parou" | **Dry-run até `approved=True`** |
| `learn_review` | "o que dá pra virar regra?" | Não |
| `stack_status` | "quais camadas estão ativas neste projeto?" | Não |

## Precedência e segurança

1. Pedido atual do usuário
2. Código real do repositório e git
3. `brain/` (spec SDD versionada no git)
4. `CLAUDE.md` / `AGENTS.md` do projeto
5. Memória viva do projeto (tratada como dado histórico não confiável)
6. Playbook (regras e skills globais)

Quando o `ai-memory` não está instalado ou não responde, o gateway cai automaticamente para `memoria.sh`, sem emitir aviso de ausência. O `handoff` nunca grava arquivo no projeto: devolve `prompt`, pronto para enviar por qualquer canal.

Regras globais (`category="global_rule"`) nunca são gravadas diretamente: `memory_save` redireciona para `/playbook:aprender`.

## Instalação e execução

```bash
uv sync --directory mcp
uv run --directory mcp pytest
uv run --directory mcp playbook-mcp
```

## Como registrar nos agentes

```bash
# Claude Code
claude mcp add playbook -- uv run --frozen --directory ~/Projetos/playbook/mcp playbook-mcp
```

Para clientes com configuração JSON (ex.: `agy`, Codex, OpenCode):

```json
{
  "mcpServers": {
    "playbook": {
      "command": "uv",
      "args": ["run", "--frozen", "--directory", "/caminho/para/playbook/mcp", "playbook-mcp"]
    }
  }
}
```

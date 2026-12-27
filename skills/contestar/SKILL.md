---
name: contestar
description: "Ataca o que acabou de ser implementado (lógica, custo, codificação, legibilidade e usabilidade) e devolve achados com repro, não opinião. Dispara quando o usuário pedir \"contesta\", \"contestar o que foi feito\", \"critica isso\", \"ataca essa implementação\", \"revisa com desconfiança\", \"o que está errado aqui\", \"/contestar\". Read-only: relata, propõe e só edita depois que o usuário mandar."
allowed-tools:
  - Bash
  - Read
  - Grep
  - Glob
  - AskUserQuestion
---

# contestar

Adversário do código recém-escrito (quase sempre o seu). O objetivo não é listar preferências: é achar o que quebra, o que custa caro, o que engana o próximo leitor e o que dificulta o uso.

Prosa ao usuário em PT-BR. Identificador, comando e saída de ferramenta ficam como são.

## Regra de ouro: achado sem repro é opinião

Cada achado precisa de um comando que o reproduziu. Sem isso, separe em *trade-off* ou *suspeita não reproduzida*.

- **Defeito**: tem comando, entrada e saída.
- **Trade-off**: ambas as opções são defensáveis; nomeie as duas e justifique qual escolheria.
- **Suspeita**: não reproduziu; diga o que tentou e o que faltou.

## Escopo padrão

Sem alvo explícito, conteste o que mudou:

```bash
git status --short
git diff
git diff --stat HEAD~1
```

Alvo explícito (arquivo, PR, função) vence o default.

## Os cinco eixos

Percorra todos. Eixo sem achado ganha uma linha dizendo isso (silêncio não prova que foi olhado).

1. **Lógica**: concorrência, ordem, reentrada, retry, sessão/transação após commit/rollback, N+1, fronteiras (vazio, `None`, timezone, unicode), precedência questionável e erros escondidos por `except` largo ou fallback silencioso.
2. **Custo**: dependência nova (ler `requires-dist` e upper bounds), round-trips extras, queries em laço, serialização dupla, tamanho de artefato, tempo de import/CI e superfície pública desnecessária.
3. **Codificação**: lógica duplicada já existente no repo, `Any` ou tipagem mais estreita que o contrato, wrapper pass-through, `kwargs.pop`, comentário inline com o porquê que deveria estar na docstring, e regra nova sem guard/teste.
4. **Legibilidade**: nome enganoso, saltos excessivos entre arquivos, docstring desatualizada e prosa que ensina o modelo errado.
5. **Usabilidade**: aceitação por outro type-checker, breaking change no default sem alavanca, mensagem de erro acionável e exemplos de doc que rodam copiados e colados.

## Provar contra a versão anterior

Para separar defeito introduzido de pré-existente, rode o mesmo repro contra o código antes da mudança (materializando com `git archive HEAD` em um diretório temporário, pois install editável vence `PYTHONPATH`).

## Formato da saída

Ordene por severidade:

```markdown
## 1. <o defeito em uma frase>

<repro: comando e saída literal curta>

| Versão | O que acontece |
| --- | --- |
| antes | <saída> |
| agora | <saída> |

**Pré-existente** ou **Introduzido**. <consequência concreta>
```

Finalize sempre com:
- **O que sobreviveu ao ataque**: o que foi testado e resistiu, com comando.
- **Proposta**: o que corrigir agora, o que precisa de decisão do usuário e o que vira issue.

## Limites

- Read-only: não edite durante a contestação. Espere aprovação explícita.
- Não invente severidade para preencher seção. Zero achado é resultado válido.
- Conteste a execução, não uma decisão já fechada pelo usuário (se a premissa parecer errada, diga em uma frase e siga).
- Nunca fabrique saída de ferramenta; se truncou, avise.

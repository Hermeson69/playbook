---
name: ensinar
description: Use quando eu quiser entender onde o trabalho que você acabou de fazer fugiu das regras de convenção (código, commit, branch ou PR). Pedidos como "me ensina o que você fez fora do padrão", "o que não segue as convenções?", "por que isso está fora da regra?", "/playbook:ensinar". Não use para caçar bug (é o contestar) nem para criar regra nova (é o aprender).
argument-hint: "[arquivo, commit ou PR, opcional]"
---
# Ensinar

Mostra onde o que você fez fugiu das convenções e ensina a regra por trás. Só leitura: não corrija nada antes do meu ok.

Alvo: $ARGUMENTS

## Passos

1. **Junte o que foi feito.** Sem alvo, é o trabalho desta conversa: arquivos editados, commits, branches e PRs. Sem conversa anterior, use o último commit e o que está sem commit. Confira no git, não de memória:
   - `git status --short`, `git diff HEAD` e `git show <commit>`; arquivo novo sem rastreio, leia inteiro;
   - `git branch` e `git log --oneline -10`: em qual branch o commit entrou e qual é o padrão do histórico.
2. **Leia as regras que valem ali**, com o número da linha: o `CLAUDE.md` do projeto, `~/.claude/skills/playbook/global/CLAUDE.md` e os `~/.claude/rules/*.md` cujo `paths` combina com os arquivos. Para commit, branch e PR, também `~/.claude/skills/playbook/skills/{commit,git-pr}/SKILL.md`. O que o projeto já usa vence o playbook.
3. **Compare os dois lados:** o código (tipos, nomes, exports, erros, estrutura) e o processo (mensagem de commit, branch, PR, limpeza depois do merge).
4. **Separe** o que é desvio do que eu pedi assim. Pedido meu não é erro: vai em "Fora da regra a pedido".
5. **Responda no formato abaixo**, do mais grave para o mais leve, e pare.

## Formato

````
**N desvios** em <alvo>

### 1. <o desvio em uma frase> (`arquivo:linha`, commit ou PR)
**Regra:** <a regra> (`arquivo-da-regra:linha`)
**Por quê:** <o problema concreto que ela evita aqui>
**Fiz:** <trecho curto>
**Certo:** <trecho curto>

**Fora da regra a pedido**
- <o que foi e quando você pediu>, ou "Nada".

**Para lembrar:** <o padrão que se repetiu, em uma frase>

Quais eu corrijo?
````

- Todo desvio cita a regra com arquivo e linha. Sem regra escrita, é opinião: fica de fora, ou vira sugestão de `/playbook:aprender` se for hábito que vale guardar.
- Desvio igual em vários lugares é um item só, com a lista de lugares.
- Commit ou PR já publicado: diga o que dá para corrigir agora e o que só vale para o próximo. Não proponha reescrever histórico compartilhado.
- Zero desvio é resposta válida: diga quais regras conferiu.

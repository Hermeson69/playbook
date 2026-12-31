# Perguntas: lote e grilling

A fase de perguntas existe porque o material nunca está completo. O objetivo não é fazer muitas perguntas, e sim as certas, na ordem certa, sem repetir o que o material já responde.

## Regras gerais

- Antes de perguntar, mostre em uma linha o que já entendeu. Isso evita perguntas redundantes e deixa o usuário corrigir você.
- Para cada pergunta: diga **por que importa** em meia frase e, quando possível, ofereça opções com uma recomendação sua.
- Se o ambiente tiver ferramenta de múltipla escolha, use-a para perguntas com opções fechadas. Caso contrário, use lista numerada e aceite respostas curtas ("1b, 2a").
- Perguntas abertas só quando não dá para listar opções.

## Camada 1: lote (5 a 7 perguntas)

Envie todas em uma única mensagem, ordenadas da que mais bloqueia para a que menos bloqueia. Cobrem o básico que quase todo projeto precisa:

- **Objetivo e sucesso:** o que muda se o projeto der certo? Como medir?
- **Público / usuários / cliente:** quem usa ou recebe o resultado?
- **Escopo:** o que está dentro e, principalmente, o que está fora?
- **Restrições:** prazo, orçamento, equipe, tecnologia ou ferramentas obrigatórias.
- **Entrega:** em que formato e em que ponto se considera "pronto"?
- **Dependências:** de quem ou de que o projeto depende (pessoas, sistemas, aprovações)?
- **Estado atual:** já existe algo (código, conteúdo, processo, issues) que deve ser aproveitado?

Acrescente as perguntas específicas do tipo de projeto (`software.md`, `negocio.md`, `conteudo.md`), respeitando o teto de 7. Se houver mais dúvidas, as menos importantes viram pendências `Q-###` não bloqueantes.

## Camada 2: grilling (uma por vez)

Entre no grilling quando aparecer qualquer gatilho abaixo. Faça **uma pergunta por vez**, espere a resposta, e deixe a resposta guiar a próxima.

**Gatilhos críticos:**
- Dinheiro: cobrança, pagamento, preço, orçamento, contrato.
- Permissões e acessos: quem pode ver, alterar ou aprovar o quê.
- Dados pessoais ou sensíveis (LGPD), saúde, financeiro, menores de idade.
- Ações irreversíveis: apagar, publicar, enviar a clientes, migrar dados.
- Contradições entre fontes ou dentro de uma fonte.
- Fronteira de escopo difusa ("e também poderia...").
- Obrigações legais, regulatórias ou de marca.
- Qualquer requisito do material que não dá para testar como está escrito.

**Como conduzir:**
1. Nomeie o gatilho em uma frase ("Aqui há uma cobrança recorrente").
2. Faça a pergunta mais específica possível, com opções e sua recomendação.
3. Pare quando a ambiguidade estiver resolvida, não quando o assunto acabar. Em geral são até 5 perguntas de grilling por projeto; passe disso só se a resposta revelar novo risco.
4. Registre cada resposta como `D-###` em `decisoes.md`, com a data.

## Respostas incompletas

- **"Não sei":** registre `Q-###` com a pergunta, o impacto e se bloqueia (sim/não). Requisitos que dependem dela ganham a marca "bloqueado por Q-###". Diga quais partes do brain ficam provisórias.
- **"Decide você":** decida, registre como `D-###` com origem "delegado, a confirmar" e destaque na entrega.
- **Respostas contraditórias:** aponte a contradição citando as duas respostas e pergunte qual vale. Não escolha por conta própria.
- **Usuário sem paciência para perguntas:** reduza ao mínimo bloqueante, deixe o resto como pendência e deixe claro o risco de gerar com lacunas.

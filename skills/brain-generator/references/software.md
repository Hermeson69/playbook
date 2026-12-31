# Projetos de software

Aplicativos, sistemas, APIs, automações, integrações e qualquer coisa que vira código.

## Vocabulário
- `RF` = comportamento que o sistema deve ter. `RNF` = qualidade ou restrição (desempenho, segurança, compatibilidade, prazo).
- Escreva do ponto de vista do comportamento observável, não da implementação ("o usuário consegue redefinir a senha", não "criar endpoint /reset").

## Perguntas específicas (entram no lote, respeitando o teto de 7)
- **Projeto novo ou existente?** Se existe repositório, qual a stack e o que não pode quebrar?
- **Stack e ambiente:** linguagens, frameworks, banco, hospedagem; obrigatórios ou livres?
- **Usuários e perfis:** quem acessa, com quais permissões?
- **Integrações:** sistemas externos, APIs, pagamentos, e-mail, autenticação.
- **Dados:** que dados são guardados, por quanto tempo, e há dado pessoal (LGPD)?
- **Testes:** testes automatizados são portão obrigatório antes de dar uma tarefa por pronta? (A resposta vira um princípio em `principios.md` se for específico ou já não estiver no `global/rules/`.)
- **Escala e desempenho:** quantos usuários, que tempo de resposta é aceitável?

Gatilhos de grilling típicos: pagamentos, autenticação e permissões, dados pessoais, exclusão de dados, integrações com efeito colateral (enviar e-mail, cobrar, publicar), migração de dados.

## Formato do critério de aceite: EARS em português

Use um dos padrões, escolhendo o que descreve o requisito:

| Padrão | Modelo |
|---|---|
| Sempre ativo | "O sistema deve <resposta>." |
| Por evento | "Quando <evento>, o sistema deve <resposta>." |
| Por estado | "Enquanto <estado>, o sistema deve <resposta>." |
| Funcionalidade opcional | "Onde <funcionalidade existir>, o sistema deve <resposta>." |
| Comportamento indesejado | "Se <condição indesejada>, então o sistema deve <resposta>." |

Exemplo:
```markdown
### RF-004: Redefinição de senha
- Descrição: usuário que esqueceu a senha recupera o acesso por e-mail.
- Aceite: Quando o usuário solicitar redefinição com um e-mail cadastrado, o sistema deve enviar um link válido por 30 minutos. Se o link estiver expirado, então o sistema deve recusar a troca e oferecer novo envio.
- Fonte: S-001 p.6
- Prioridade: alta
- Status: ativo
```

Se o aceite tiver mais de duas frases EARS, o requisito provavelmente deve ser dividido.

## Plano (em `plano.md`)
Stack, arquitetura em alto nível, modelo de dados, contratos de integração, riscos técnicos. Registre cada escolha estrutural relevante como `D-###` com o motivo. No nível completo, detalhe em `arquitetura/`, `api/`, `dados/` e `testes/`.

## Tarefas
Ordene para entregar valor cedo e deixar riscos técnicos no começo. Se o repositório já usa GitHub Issues, vincule `#123` em cada tarefa e evite duplicar o checklist da issue.

## Princípios candidatos (só o que for específico deste projeto e não estiver no playbook)
- Nunca apagar dados de produção sem aprovação humana (imposta por: aprovação explícita e permissão restrita).
- Sempre exigir idempotência nos webhooks de pagamento (imposta por: teste de integração).

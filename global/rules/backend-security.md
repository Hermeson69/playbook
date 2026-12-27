---
paths:
  - "src/**/*.py"
  - "app/**/*.py"
  - "**/*{auth,permission,guard,security,log,audit,push,notif,admin}*.py"
  - "**/*.{controller,service,repository,routes,route,middleware}.ts"
  - "src/middlewares/**/*.ts"
---
# Segurança, autorização, privacidade e logs
Regras para APIs e serviços backend. O que o projeto já usa vence estas regras.

## Autenticação e autorização
- Reutilize o serviço/router de auth do SDK ou framework. Nunca decodifique JWT nem carregue a conta manualmente fora da dependência central (`strict=True` quando disponível). Exija MFA pela dependência pronta, nunca lendo claim `amr` na mão.
- Escopo de acesso por vínculo ou dono responde `404` sem vínculo (nunca `403`, para não confirmar existência de recurso). Valide em função de permissão chamada pelo controller.
- Guard de papel é função pura (recebe a conta, levanta exceção para negar, retorna `None` para permitir) aplicada via decorator (`@requires(...)`) no método do controller. Retornar a conta no guard pode disparar aviso de contrato se o projeto usar schemas Pydantic em vez de models ORM.
- Posse sobre recurso já buscado no banco é checada após o carregamento no corpo do método (decorators rodam antes da busca).
- Credenciais de máquina (API key interna, assinatura de webhook) ficam separadas da autorização de usuário.
- Conta privilegiada (`staff`/`admin`) nasce apenas pelo CLI, exige MFA e não entra por link de e-mail.
- Painel admin exibe apenas tabelas técnicas em modo leitura e exclui colunas de pessoa. Se habilitar escrita no painel, coloque invariantes críticas em constraints do banco, porque o painel contorna o service.

## Privacidade (LGPD) e auditoria
- Colete o mínimo: todo campo pessoal novo exige justificar por que é necessário.
- Mudança em dado pessoal é auditada na mesma transação (`add_audited` / `update_audited` / `record_event`), registrando ator, origem e titular.
- Tabela nova com dado do titular tem FK `ondelete="CASCADE"` para a raiz do titular, entrando automaticamente em exportação e exclusão (LGPD). Exceções devem ser declaradas e justificadas.
- Push e notificação usam somente tipos de um catálogo com parâmetros tipados. Nunca envie texto livre, saída de IA ou conteúdo do usuário no payload. Falha de envio nunca altera estado de domínio.
- Token de dispositivo já registrado por outra conta não troca de dono; responda igual ao sucesso para evitar enumeração.

## Logs e mensagens de erro
- Nunca logue PII, credenciais, tokens ou conteúdo do usuário, nem em nível DEBUG. Redação automática é rede de segurança, não licença.
- Passe contexto em campos estruturados (`extra=` com chaves descritivas no Python, campos no `pino`/`structlog`), nunca interpolado na mensagem.
- Ao introduzir nova chave sensível, inclua na política de redação no mesmo PR com teste.
- Mensagens de erro e de validação citam o nome do campo, nunca o valor recebido.

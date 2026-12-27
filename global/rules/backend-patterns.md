---
paths:
  - "src/**/*.py"
  - "app/**/*.py"
  - "**/*.{controller,service,repository,routes,route}.ts"
  - "tasks/**/*.py"
  - "queue/**/*.py"
  - "scripts/**/*.py"
  - "**/webhook*.{py,ts}"
  - "**/payment*.py"
---
# Padrões transacionais, integrações e filas
Regras de arquitetura de domínio e confiabilidade para backends. O que o projeto já usa vence estas regras.

## Estado, eventos e concorrência
- Estado de entidade só muda por método de transição validado contra uma tabela de transições permitidas (responda `409` fora dela).
- Evento de domínio vai para a outbox na mesma transação da mudança de estado, com payload mínimo (IDs, estados e datas). Um relay agendado publica usando `event_id` como chave de deduplicação.
- Varredura concorrente (worker/cron) lê dentro da transação com `FOR UPDATE SKIP LOCKED` e revalida o estado relido antes de escrever.
- Entitlement ou plano é sempre calculado a partir de assinaturas/permissões vigentes, nunca persistido como flag booleana (`is_premium`).

## Webhooks e fluxos financeiros
- Webhook de terceiro: valide a assinatura/segredo (segredo vazio recusa tudo), grave o payload cru, responda `200` rápido e processe na fila. Nunca processe regra pesada na rota nem confie em status vindo no body (releia na API do provedor quando aplicável). Tentativa falha incrementa `attempts` até um limite máximo.
- Dinheiro sempre em centavos inteiros ou `Decimal`/`Numeric(10, 2)`, nunca `float`.
- Fluxo que custa dinheiro: checar cota, gravar registro e consumir saldo na mesma transação, fazer `commit` e só então enfileirar. Nunca enfileire antes de checar.
- Saldo/carteira nunca usa read-modify-write no ORM (`wallet += total`). Use ledger de entradas + `UPDATE ... SET wallet = wallet + :delta ... RETURNING` atômico ou claim único em settlement/saque para evitar crédito duplo ou saque duplicado.

## Settings, produção e integrações externas
- Guard de produção: derrube o boot com `ENV=production` listando valores de desenvolvimento ou segredos vazios. Recuse SQLite em produção.
- Cada integração externa tem interruptor (`*_ENABLED`, default `True`). Desligada, o guard não a exige e o uso responde `503 INTEGRATION_DISABLED`. Em rotas que gravam antes de chamar a integração, aplique o gate depois das checagens de papel e vínculo.
- Object storage é S3-compatível: não acople o código a um fornecedor específico. Capture erro de I/O específico (nunca `except Exception`). Falha ao apagar objeto registra pendência para retry em task, nunca apenas log.
- Rate limit por rota apoiado em Redis. IP do cliente vem de `TRUSTED_IP_HEADER`, obrigatório em produção.

## Filas, agendamento e tempo real
- Agenda de task (`cron`/intervalo) e nome de task ficam em constantes, nunca string mágica no decorator.
- `cron_offset` no TaskIQ (e bibliotecas equivalentes) vai como `timedelta` (ex.: `timedelta(hours=-3)`), nunca string `"-03:00"`. String é interpretada como chave IANA (`ZoneInfo`) e pode derrubar o loop do scheduler inteiro com `ZoneInfoNotFoundError`.
- Task só chama função de `scripts/` (ou serviço de domínio) passando banco, storage e broker por parâmetro. Envio para a fila passa por objeto dispatcher injetado por dependência.
- Em PWAs com notificações em tempo real, use duplo canal: Web Push para alertas com app fechado (inscrição com `endpoint UNIQUE` e upsert) e SSE (`text/event-stream` com heartbeat `: ping\n\n` e reconexão automática) para atualizar a UI com aba aberta.

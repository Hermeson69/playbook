---
paths:
  - "**/{Dockerfile,dockerfile}*"
  - "**/{docker-compose,compose}*.{yml,yaml}"
---
# Docker
O que o projeto já usa vence estas regras.

- Build em estágios: um compila, o final leva só o resultado e as dependências de produção (`npm ci --omit=dev`, `uv sync --frozen --no-dev`).
- Copie o manifesto e o lockfile antes do código, para aproveitar o cache.
- Imagem com versão fixa (`postgres:17-alpine`), nunca `latest`.
- Rode a aplicação com usuário sem root.
- Segredo entra em tempo de execução por variável de ambiente, nunca com `COPY .env`, `ARG` ou `ENV`. Mantenha o `.env` no `.dockerignore`.
- `HEALTHCHECK` usa a mesma porta em que a aplicação escuta. No compose, `depends_on` com `condition: service_healthy`.
- Dados em volume nomeado. Defina `mem_limit` nos serviços locais.
- Nunca rode `docker system prune`, `down -v` ou remoção de volumes e imagens sem pedir.

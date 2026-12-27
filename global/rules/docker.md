---
paths:
  - "**/{Dockerfile,dockerfile}*"
  - "**/{docker-compose,compose}*.{yml,yaml}"
---
# Docker
O que o projeto já usa vence estas regras.

## Imagem e segurança
- Build em estágios: um compila, o final leva só o resultado e as dependências de produção (`npm ci --omit=dev`, `uv sync --frozen --no-dev`).
- Copie o manifesto e o lockfile antes do código, para aproveitar o cache.
- Imagem com versão fixa (`postgres:17-alpine`), nunca `latest`.
- Rode a aplicação com usuário sem root.
- Segredo entra em tempo de execução por variável de ambiente, nunca com `COPY .env`, `ARG` ou `ENV`. Mantenha o `.env` no `.dockerignore`.
- `HEALTHCHECK` usa a mesma porta em que a aplicação escuta. No compose, `depends_on` com `condition: service_healthy`.
- Dados em volume nomeado. Defina `mem_limit` nos serviços locais.
- Nunca rode `docker system prune`, `down -v` ou remoção de volumes e imagens sem pedir.

## Múltiplos ambientes com Compose profiles
- Para separar `prod` e `homolog` (ou similares), prefira `profiles:` em um único `docker-compose.yml` em vez de vários arquivos override.
- Use nomes de variável distintos por ambiente no mesmo `.env` (ex.: `VITE_API_URL` e `VITE_API_URL_HOMOLOG`) com fallback seguro por ambiente, em vez de reutilizar o mesmo nome com `--env-file`.
- Sem profile padrão, `docker compose up` puro não sobe nada (força escolha explícita). Valide com `docker compose config --services`.
- Mantenha a mudança de compose na branch de integração do repo (nunca só em `homolog`).
- Atenção ao bind `127.0.0.1` vs `0.0.0.0`: em WSL2 com `networkingMode=mirrored` e Docker >= 28, portas publicadas com prefixo `127.0.0.1:` podem dar timeout no próprio host; avalie publicar sem prefixo apenas em serviços dev/LAN ou ajustar firewall/loopback conforme o ambiente.

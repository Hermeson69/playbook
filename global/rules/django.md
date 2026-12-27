---
paths:
  - "**/manage.py"
  - "**/views.py"
  - "**/querysets.py"
  - "**/serializers.py"
  - "**/urls.py"
  - "**/models.py"
  - "**/settings*.py"
---
# Django
Só vale se o projeto usar `django`. O que o projeto já usa vence estas regras.

- Prefira class-based views (CBVs), mixins, generic views e orientação a objetos em vez de function-based views.
- Organize por apps modulares. Queries reutilizáveis e nomeadas ficam em `querysets.py` (`class XQuerySet(models.QuerySet["X"])` ligado ao model via `Manager.from_queryset`), funcionando como camada de repository.
- Views, serializers e services chamam métodos nomeados do QuerySet em vez de espalhar filtros complexos.
- Métodos tipados com docstrings Google curtas (resumo e só o não óbvio) e composição em vez de grandes blocos condicionais.
- Em middlewares globais que bloqueiam ou redirecionam rotas, mantenha exceções explícitas e testadas também para endpoints DRF (não só views HTML).
- Testes com `pytest-django`; inclua casos acentuados em filtros de texto PT-BR e rode a suíte apenas dos apps afetados em mudanças isoladas (e suíte completa quando mexer no grafo de migrations ou em módulos compartilhados).

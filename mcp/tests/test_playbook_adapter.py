"""Testes do adaptador de regras e skills do playbook."""

import json
from pathlib import Path

import pytest

from playbook_mcp.playbook_adapter import PlaybookAdapter, expand_braces, matches_any_pattern

PLAYBOOK_ROOT = Path(__file__).resolve().parents[2]


def test_expand_braces_handles_multiple_groups() -> None:
    """Expande corretamente grupos {a,b} encadeados em um único padrão."""
    result = expand_braces("src/{api,services}/**/*.{py,pyi}")
    assert result == [
        "src/api/**/*.py",
        "src/api/**/*.pyi",
        "src/services/**/*.py",
        "src/services/**/*.pyi",
    ]


def test_matches_any_pattern_supports_recursive_globs_and_braces() -> None:
    """Casa caminhos aninhados e diretórios com expansão de chaves."""
    patterns = (
        "src/{api,services}/**/*.py",
        "**/*.{ts,tsx}",
    )
    assert matches_any_pattern("src/services/user.py", patterns) > 0
    assert matches_any_pattern("src/services/users/service.py", patterns) > 0
    assert matches_any_pattern("web/src/App.tsx", patterns) > 0
    assert matches_any_pattern("README.md", patterns) == 0


def test_playbook_consult_matches_real_rules_and_skills() -> None:
    """Seleciona regras reais do repositório e encontra skills por intenção."""
    adapter = PlaybookAdapter(PLAYBOOK_ROOT)
    result = adapter.consult(
        query="criar spec e validar requisitos",
        file_paths=["src/services/orders/service.py", "src/components/Button.tsx"],
    )
    rule_names = {rule["name"] for rule in result["rules"]}
    glob_names = set(result["glob_matched_names"])
    assert "python" in rule_names
    assert "typescript" in rule_names
    assert "fastapi" in glob_names
    assert "react-web" in glob_names

    skill_result = adapter.consult(query="quero gerar o brain do projeto com SDD")
    skill_names = [skill["name"] for skill in skill_result["skills"]]
    assert "brain-generator" in skill_names


def test_playbook_consult_exact_skill_name() -> None:
    """Busca exata por nome de skill retorna o conteúdo completo do SKILL.md."""
    adapter = PlaybookAdapter(PLAYBOOK_ROOT)
    result = adapter.consult(skill_name="brain-generator")
    assert len(result["skills"]) == 1
    assert result["skills"][0]["name"] == "brain-generator"
    assert "brain/" in result["skills"][0]["content"]


@pytest.mark.parametrize(
    "path",
    [".github/workflows/ci.yml", "./.github/workflows/ci.yml", "/abs/x/.github/workflows/ci.yml"],
)
def test_consult_matches_dotted_and_absolute_paths(path: str) -> None:
    """Pasta com ponto e caminho absoluto acham a regra."""
    result = PlaybookAdapter(PLAYBOOK_ROOT).consult(file_paths=[path])
    assert "github-actions" in result["glob_matched_names"]


@pytest.mark.parametrize(
    ("query", "skill"),
    [
        ("como abro PR?", "git-pr"),
        ("passa isso pro agy", "handoff"),
        ("delega pro agy numa pane", "delegate-pane"),
        ("contesta o que foi feito", "contestar"),
    ],
)
def test_consult_ranks_the_right_skill_first(query: str, skill: str) -> None:
    """Compara por palavra, não por pedaço de palavra."""
    assert PlaybookAdapter(PLAYBOOK_ROOT).consult(query=query)["skills"][0]["name"] == skill


def test_consult_by_text_returns_pointers_not_bodies() -> None:
    """Achado só por texto traz o caminho; o corpo vem por arquivo ou nome."""
    adapter = PlaybookAdapter(PLAYBOOK_ROOT)
    by_text = adapter.consult(query="passa isso pro agy")
    assert len(by_text["rules"]) <= 3
    assert all("content" not in item for item in by_text["rules"] + by_text["skills"])
    assert len(json.dumps(by_text, ensure_ascii=False)) < 6000

    by_file = adapter.consult(file_paths=["src/app.py"])
    assert all(rule["content"] for rule in by_file["rules"])


@pytest.mark.parametrize(
    ("path", "expects_fastapi", "expects_database"),
    [
        ("src/api/routers/orders.py", True, False),
        ("app/api/routers/orders.py", True, False),
        ("src/services/orders.py", True, False),
        ("src/schemas/orders.py", True, False),
        ("src/repositories/orders.py", True, True),
        ("app/repositories/orders.py", True, True),
        ("src/db/models/order.py", True, True),
        ("app/db/models/order.py", True, True),
        ("src/modules/orders/repository.py", True, True),
        ("src/modules/orders/models.py", True, True),
        ("src/modules/orders/models/order.py", True, True),
        ("src/modules/orders/repository/order.py", True, True),
        ("src/infra/database/session.py", True, True),
        ("src/shared/db/base.py", True, True),
        ("src/core/database.py", True, True),
        ("app/core/database.py", True, True),
        ("src/modules/orders/service.py", True, False),
        ("src/core/config.py", True, False),
        ("migrations/versions/a.py", False, True),
        ("alembic/versions/a.py", False, True),
    ],
)
def test_consult_separates_fastapi_and_database_rules_by_layer(
    path: str, expects_fastapi: bool, expects_database: bool
) -> None:
    """Separa regra geral do FastAPI e regra de banco conforme a camada do arquivo."""
    matched = set(PlaybookAdapter(PLAYBOOK_ROOT).consult(file_paths=[path])["glob_matched_names"])
    assert ("fastapi" in matched) is expects_fastapi
    assert ("fastapi-database" in matched) is expects_database


def test_consult_matches_monorepo_relative_and_absolute_paths() -> None:
    """Caminho relativo em monorepo casa as mesmas regras do absoluto."""
    adapter = PlaybookAdapter(PLAYBOOK_ROOT)
    relative = adapter.consult(file_paths=["apps/api/src/services/orders.py"])[
        "glob_matched_names"
    ]
    dotted_relative = adapter.consult(file_paths=["./apps/api/src/services/orders.py"])[
        "glob_matched_names"
    ]
    absolute = adapter.consult(file_paths=["/repo/apps/api/src/services/orders.py"])[
        "glob_matched_names"
    ]
    assert relative == dotted_relative == absolute
    assert {"fastapi", "backend-patterns", "backend-security"}.issubset(relative)


@pytest.mark.parametrize(
    "file_path",
    [
        "src/db/base.py",
        "src/repositories/orders.py",
        "src/modules/orders/models/order.py",
        "src/modules/orders/repository/order.py",
        "src/infra/database/session.py",
        "src/shared/db/base.py",
        "src/core/database.py",
        "app/core/database.py",
    ],
)
def test_consult_returns_content_for_all_glob_matched_rules(file_path: str) -> None:
    """
    Cenário: consulta ao playbook para arquivos que casam com regras de banco e backend.
    Esperado: todas as regras em glob_matched_names retornam com content preenchido.
    """
    result = PlaybookAdapter(PLAYBOOK_ROOT).consult(file_paths=[file_path])
    rules_with_content = {
        rule["name"] for rule in result["rules"] if rule.get("content")
    }
    assert rules_with_content == set(result["glob_matched_names"])


def test_consult_rewrites_playbook_prefix_in_rule_content() -> None:
    """
    Cenário: consult para src/services/orders.py retornando a regra fastapi.
    Esperado: content não tem o prefixo do Claude Code e aponta para arquivo existente sob PLAYBOOK_ROOT.
    """
    result = PlaybookAdapter(PLAYBOOK_ROOT).consult(file_paths=["src/services/orders.py"])
    fastapi_rule = next(rule for rule in result["rules"] if rule["name"] == "fastapi")
    expected_ref = PLAYBOOK_ROOT / "skills/api-endpoint/references/tempest-fastapi-sdk.md"
    assert "~/.claude/skills/playbook/" not in fastapi_rule["content"]
    assert str(expected_ref) in fastapi_rule["content"]
    assert expected_ref.is_file()


def test_consult_rewrites_playbook_prefix_in_skill_content() -> None:
    """
    Cenário: consult com skill_name='git-pr'.
    Esperado: content não tem o prefixo do Claude Code e aponta para template existente sob PLAYBOOK_ROOT.
    """
    result = PlaybookAdapter(PLAYBOOK_ROOT).consult(skill_name="git-pr")
    skill = result["skills"][0]
    expected_template = PLAYBOOK_ROOT / "templates/pull-request.md"
    assert "~/.claude/skills/playbook/" not in skill["content"]
    assert str(expected_template) in skill["content"]
    assert expected_template.is_file()

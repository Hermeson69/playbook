"""Testes do adaptador de regras e skills do playbook."""

from pathlib import Path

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

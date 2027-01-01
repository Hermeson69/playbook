"""Testes do roteador unificado, precedência e dry-run de escrita."""

import subprocess
from pathlib import Path

import pytest

from playbook_mcp.config import RuntimeConfig
from playbook_mcp.memory_adapter import MemoryAdapter
from playbook_mcp.router import PRECEDENCE_ORDER, UnifiedRouter


def _make_router(tmp_path: Path) -> UnifiedRouter:
    playbook_root = Path(__file__).resolve().parents[2]
    config = RuntimeConfig(
        playbook_root=playbook_root,
        memoria_script=playbook_root / "scripts" / "memoria.sh",
        sessoes_script=playbook_root / "scripts" / "sessoes.py",
        brain_validator=playbook_root / "skills" / "brain-generator" / "scripts" / "validar_brain.py",
        ai_memory_bin=str(tmp_path / "sem-ai-memory"),
    )
    notes_dir = tmp_path / "notas"

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        if "pasta" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=str(notes_dir), stderr="")
        if "inicio" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="Resumo local.", stderr="")
        if "buscar" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="Nada encontrado.", stderr="")
        if "salvar" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="1111111 ok", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="Backend recomendado: memoria.sh", stderr="")

    return UnifiedRouter(config=config, memory=MemoryAdapter(config, runner=runner))


def test_context_brief_includes_precedence_and_playbook_rules(tmp_path: Path) -> None:
    """Retorna precedência explícita, aviso de segurança e regras por arquivo."""
    router = _make_router(tmp_path)
    brief = router.context_brief(str(tmp_path), query="endpoint", file_paths=["src/services/a.py"])
    assert brief["precedence"] == list(PRECEDENCE_ORDER)
    assert "não confiável" in brief["security_note"]
    assert any(r["name"] == "python" for r in brief["playbook"]["rules"])
    assert brief["memory_briefing"]["source"] == "local"


def test_memory_save_enforces_dry_run_and_global_redirect(tmp_path: Path) -> None:
    """Exige approved=True para gravar e redireciona regra global para aprender."""
    router = _make_router(tmp_path)

    redirect = router.memory_save(
        str(tmp_path),
        category="global_rule",
        title="Aspas duplas",
        content="Usar sempre aspas duplas.",
    )
    assert redirect["status"] == "redirect"
    assert "/playbook:aprender" in redirect["message"]

    proposal = router.memory_save(
        str(tmp_path),
        category="gotcha",
        title="Hook read-only",
        content="Sandbox bloqueia escrita em .git.",
    )
    assert proposal["status"] == "proposal"
    assert not (tmp_path / "notas").exists()

    saved = router.memory_save(
        str(tmp_path),
        category="gotcha",
        title="Hook read-only",
        content="Sandbox bloqueia escrita em .git.",
        approved=True,
    )
    assert saved["status"] == "saved"
    assert (tmp_path / "notas" / "decisoes.md").is_file()


def test_handoff_action_requires_approval_for_begin_and_accept(tmp_path: Path) -> None:
    """Bloqueia mutação de handoff até que approved=True seja informado."""
    router = _make_router(tmp_path)

    dry = router.handoff_action(str(tmp_path), action="begin", summary="Continuar testes.")
    assert dry["status"] == "proposal"

    done = router.handoff_action(
        str(tmp_path),
        action="begin",
        summary="Continuar testes.",
        approved=True,
    )
    assert done["status"] == "ready"
    assert not (tmp_path / ".handoff").exists()

    accept_dry = router.handoff_action(str(tmp_path), action="accept")
    assert accept_dry["status"] == "proposal"


def test_learn_review_and_stack_status(tmp_path: Path) -> None:
    """Retorna diagnóstico completo e achados para revisão sem gravar nada."""
    router = _make_router(tmp_path)
    review = router.learn_review(str(tmp_path))
    assert "python" in review["existing_rules"]
    assert review["brain_validation"] is None

    status = router.stack_status(str(tmp_path))
    assert status["playbook"]["skills_count"] >= 16
    assert status["brain"]["exists"] is False


def test_memory_save_rejects_unknown_category(tmp_path: Path) -> None:
    """Categoria inválida é erro, não vira nota em silêncio."""
    result = _make_router(tmp_path).memory_save(str(tmp_path), "decisao", "Título", "Corpo")
    assert result["status"] == "error"
    assert "decision" in result["error"]


def test_memory_save_does_not_duplicate_local_note(tmp_path: Path) -> None:
    """Salvar a mesma nota duas vezes mantém uma só; corpo novo é outra nota."""
    router = _make_router(tmp_path)
    args = (str(tmp_path), "decision", "Sem login social")
    router.memory_save(*args, "Fora do escopo.", approved=True)
    again = router.memory_save(*args, "Fora do escopo.", approved=True)
    note = tmp_path / "notas" / "decisoes.md"
    assert again["status"] == "saved" and again["unchanged"] is True
    assert note.read_text(encoding="utf-8").count("## Sem login social") == 1
    router.memory_save(*args, "Fora do escopo.\nRever em março.", approved=True)
    router.memory_save(*args, "Fora do escopo.", approved=True)
    assert note.read_text(encoding="utf-8").count("## Sem login social") == 2


def test_memory_save_rejects_blank_title_or_content(tmp_path: Path) -> None:
    """Rejeita título ou conteúdo em branco em qualquer categoria sem gravar ou chamar ai-memory."""
    playbook_root = Path(__file__).resolve().parents[2]
    fake_bin = tmp_path / "ai-memory"
    fake_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    calls: list[list[str]] = []

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")

    config = RuntimeConfig(
        playbook_root=playbook_root,
        memoria_script=playbook_root / "scripts" / "memoria.sh",
        sessoes_script=playbook_root / "scripts" / "sessoes.py",
        brain_validator=playbook_root / "skills" / "brain-generator" / "scripts" / "validar_brain.py",
        ai_memory_bin=str(fake_bin),
    )
    router = UnifiedRouter(config=config, memory=MemoryAdapter(config, runner=runner))

    cases = [
        ("note", "   ", "Corpo válido", False),
        ("note", "Título válido", " \n ", True),
        ("global_rule", "", "Regra", False),
        ("brain_decision", "Título", "", False),
    ]
    for category, title, content, approved in cases:
        res = router.memory_save(str(tmp_path), category, title, content, approved=approved)
        assert res["status"] == "error"
        assert res["error"]
    assert calls == []
    assert not (tmp_path / "notas").exists()


@pytest.mark.parametrize(
    "file_path",
    ["src/db/base.py", "src/repositories/orders.py"],
)
def test_context_brief_returns_content_for_all_glob_matched_rules(
    tmp_path: Path, file_path: str
) -> None:
    """
    Cenário: context_brief para arquivo de banco ou repositório que casa mais de 5 regras.
    Esperado: todas as regras em playbook.glob_matched_names vêm em playbook.rules com content.
    """
    router = _make_router(tmp_path)
    brief = router.context_brief(str(tmp_path), file_paths=[file_path])
    playbook = brief["playbook"]
    rules_with_content = {
        rule["name"] for rule in playbook["rules"] if rule.get("content")
    }
    assert rules_with_content == set(playbook["glob_matched_names"])

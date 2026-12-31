"""Testes do handoff entre agentes, sem arquivo no projeto."""

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from playbook_mcp.config import RuntimeConfig
from playbook_mcp.memory_adapter import MemoryAdapter
from playbook_mcp.router import UnifiedRouter

PLAYBOOK_ROOT = Path(__file__).resolve().parents[2]


def _git(cwd: Path, *args: str) -> None:
    cmd = ["git", "-c", "user.name=teste", "-c", "user.email=teste@example.com", *args]
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)


def _make_repo(path: Path) -> Path:
    path.mkdir()
    _git(path, "init", "-q", "-b", "main")
    (path / "a.txt").write_text("1", encoding="utf-8")
    _git(path, "add", ".")
    _git(path, "commit", "-qm", "inicio")
    return path


def _make_router(
    tmp_path: Path, replies: dict[str, Any] | None
) -> tuple[UnifiedRouter, list[tuple[str, dict[str, Any]]]]:
    """Cria o roteador com um ``ai-memory`` falso (``None``: binário ausente)."""
    binary = tmp_path / "ai-memory-falso"
    if replies is not None:
        binary.write_text("", encoding="utf-8")
    config = RuntimeConfig(
        playbook_root=PLAYBOOK_ROOT,
        memoria_script=tmp_path / "sem-memoria.sh",
        sessoes_script=tmp_path / "sem-sessoes.py",
        brain_validator=PLAYBOOK_ROOT / "skills/brain-generator/scripts/validar_brain.py",
        ai_memory_bin=str(binary),
    )
    calls: list[tuple[str, dict[str, Any]]] = []

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        tool = cmd[2]
        calls.append((tool, json.loads(cmd[3])))
        reply = (replies or {}).get(tool)
        return subprocess.CompletedProcess(cmd, 0 if reply is not None else 1, json.dumps(reply), "")

    return UnifiedRouter(config=config, memory=MemoryAdapter(config, runner=runner)), calls


def test_begin_without_ai_memory_returns_prompt_and_writes_nothing(tmp_path: Path) -> None:
    """Sem ai-memory, devolve o texto pronto e não cria arquivo no projeto."""
    repo = _make_repo(tmp_path / "app")
    (repo / "a.txt").write_text("2", encoding="utf-8")
    router, _ = _make_router(tmp_path, None)

    result = router.handoff_action(
        str(repo),
        action="begin",
        summary="Finalizar camada MCP.",
        next_steps=["Rodar pytest"],
        files_touched=["mcp/router.py"],
        approved=True,
    )

    assert result["status"] == "ready"
    assert "ai-memory" not in json.dumps(result, ensure_ascii=False)
    for expected in (
        "Finalizar camada MCP.",
        "Branch: main",
        " M a.txt",
        "`mcp/router.py`",
        "1. Rodar pytest",
        "## Em aberto\nNada",
        "- Não faça commit nem push.",
    ):
        assert expected in result["prompt"]
    assert not (repo / ".handoff").exists()


def test_begin_dry_run_shows_prompt_without_calling_ai_memory(tmp_path: Path) -> None:
    """A proposta mostra o texto e não grava nada."""
    repo = _make_repo(tmp_path / "app")
    router, calls = _make_router(tmp_path, {"memory_handoff_begin": {"handoff_id": "h1"}})
    result = router.handoff_action(str(repo), action="begin", summary="Continuar.")
    assert result["status"] == "proposal"
    assert "Continuar." in result["prompt"]
    assert calls == []


def test_begin_saves_in_ai_memory_without_sharing(tmp_path: Path) -> None:
    """Com ai-memory, grava lá e não publica o handoff para outros operadores."""
    repo = _make_repo(tmp_path / "app")
    router, calls = _make_router(tmp_path, {"memory_handoff_begin": {"handoff_id": "h1"}})
    result = router.handoff_action(str(repo), action="begin", summary="Continuar.", approved=True)
    assert result["status"] == "saved"
    assert result["remote"] == {"handoff_id": "h1"}
    assert "shared" not in calls[0][1]


def test_begin_reports_failed_write(tmp_path: Path) -> None:
    """Falha na gravação vira erro, com o texto pronto para não perder o trabalho."""
    repo = _make_repo(tmp_path / "app")
    router, _ = _make_router(tmp_path, {})
    result = router.handoff_action(str(repo), action="begin", summary="Continuar.", approved=True)
    assert result["status"] == "error"
    assert "Continuar." in result["prompt"]


@pytest.mark.parametrize(
    "replies",
    [
        None,
        {},
        {"memory_handoff_accept": {"handoff": None, "status": "none_pending"}},
        {"memory_handoff_accept": {"status": "consumed_by_hook"}},
    ],
)
def test_accept_without_handoff_is_error(tmp_path: Path, replies: dict[str, Any] | None) -> None:
    """Aceitar sem handoff pendente não pode responder ``accepted``."""
    repo = _make_repo(tmp_path / "app")
    router, _ = _make_router(tmp_path, replies)
    assert router.handoff_action(str(repo), action="accept", approved=True)["status"] == "error"


def test_accept_returns_the_handoff(tmp_path: Path) -> None:
    """Aceita e devolve o handoff que veio do ai-memory."""
    repo = _make_repo(tmp_path / "app")
    reply = {"handoff": {"id": "h1", "summary": "Continuar."}}
    router, calls = _make_router(tmp_path, {"memory_handoff_accept": reply})
    result = router.handoff_action(str(repo), action="accept", handoff_id="h1", approved=True)
    assert result["status"] == "accepted"
    assert result["remote"] == reply
    assert calls[0][1]["handoff_id"] == "h1"


def test_worktree_uses_its_own_branch_and_brain(tmp_path: Path) -> None:
    """Num worktree, git e brain vêm dele, não do checkout principal."""
    repo = _make_repo(tmp_path / "app")
    worktree = tmp_path / "wt"
    _git(repo, "worktree", "add", "-q", str(worktree), "-b", "outra")
    (worktree / "brain").mkdir()
    (worktree / "brain" / "index.md").write_text("# Brain\n", encoding="utf-8")
    router, _ = _make_router(tmp_path, None)
    assert router.handoff_action(str(worktree))["git"]["branch"] == "outra"
    assert router.stack_status(str(worktree))["brain"]["path"] == str(worktree / "brain")
    assert router.stack_status(str(repo))["brain"]["exists"] is False

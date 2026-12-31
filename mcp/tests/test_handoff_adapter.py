"""Testes do adaptador de handoff portátil e integração com memória."""

from pathlib import Path

from playbook_mcp.config import ProjectScope, RuntimeConfig
from playbook_mcp.handoff_adapter import HandoffAdapter
from playbook_mcp.memory_adapter import MemoryAdapter


def _make_adapter(tmp_path: Path) -> tuple[HandoffAdapter, ProjectScope]:
    playbook_root = Path(__file__).resolve().parents[2]
    config = RuntimeConfig(
        playbook_root=playbook_root,
        memoria_script=playbook_root / "scripts" / "memoria.sh",
        sessoes_script=playbook_root / "scripts" / "sessoes.py",
        brain_validator=playbook_root / "skills" / "brain-generator" / "scripts" / "validar_brain.py",
        ai_memory_bin=str(tmp_path / "sem-ai-memory"),
    )
    memory = MemoryAdapter(config)
    scope = ProjectScope(
        requested_path=tmp_path,
        root=tmp_path,
        workspace=None,
        project=None,
        has_marker=False,
    )
    return HandoffAdapter(memory), scope


def test_handoff_begin_and_accept_portable_lifecycle(tmp_path: Path) -> None:
    """Cria espelho portátil com .gitignore e fecha o status ao aceitar."""
    adapter, scope = _make_adapter(tmp_path)

    created = adapter.begin(
        scope,
        summary="Finalizar camada MCP.",
        next_steps=["Rodar pytest"],
        open_questions=["Publicar no PyPI?"],
        files_touched=["mcp/src/playbook_mcp/router.py"],
        target_agent="agy",
    )
    assert created["saved"] is True
    handoff_file = tmp_path / ".handoff" / "handoff.md"
    assert handoff_file.is_file()
    assert (tmp_path / ".handoff" / ".gitignore").read_text(encoding="utf-8") == "*\n"
    assert "status: aberto" in handoff_file.read_text(encoding="utf-8")

    state = adapter.status(scope)
    assert state["portable"]["status"] == "aberto"

    accepted = adapter.accept(scope)
    assert accepted["accepted"] is True
    assert accepted["portable_closed"] is True
    assert "status: fechado" in handoff_file.read_text(encoding="utf-8")

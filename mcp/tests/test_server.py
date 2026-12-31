"""Testes de registro e chamada de ferramentas no servidor FastMCP."""

from pathlib import Path

from playbook_mcp.config import RuntimeConfig
from playbook_mcp.router import UnifiedRouter
from playbook_mcp.server import create_server


async def test_server_registers_all_eight_tools(tmp_path: Path) -> None:
    """Garante que todas as ferramentas unificadas estejam expostas e operantes."""
    playbook_root = Path(__file__).resolve().parents[2]
    config = RuntimeConfig(
        playbook_root=playbook_root,
        memoria_script=playbook_root / "scripts" / "memoria.sh",
        sessoes_script=playbook_root / "scripts" / "sessoes.py",
        brain_validator=playbook_root / "skills" / "brain-generator" / "scripts" / "validar_brain.py",
        ai_memory_bin=str(tmp_path / "sem-ai-memory"),
    )
    server = create_server(router=UnifiedRouter(config=config))

    tools = await server.list_tools()
    names = {tool.name for tool in tools}
    assert names == {
        "context_brief",
        "playbook_consult",
        "brain_inspect",
        "memory_search",
        "memory_save",
        "handoff",
        "learn_review",
        "stack_status",
    }

    result = await server.call_tool(
        "playbook_consult",
        {"query": "brain", "skill_name": "brain-generator"},
    )
    structured = result.structured_content
    assert isinstance(structured, dict)
    assert structured["skills"][0]["name"] == "brain-generator"

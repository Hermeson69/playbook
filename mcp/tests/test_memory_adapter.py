"""Testes do gateway de memória com mock de ai-memory e fallback silencioso."""

import json
import subprocess
from pathlib import Path

from playbook_mcp.config import ProjectScope, RuntimeConfig
from playbook_mcp.memory_adapter import MemoryAdapter, slugify


def _make_config(tmp_path: Path, ai_memory_bin: str) -> RuntimeConfig:
    playbook_root = Path(__file__).resolve().parents[2]
    return RuntimeConfig(
        playbook_root=playbook_root,
        memoria_script=playbook_root / "scripts" / "memoria.sh",
        sessoes_script=playbook_root / "scripts" / "sessoes.py",
        brain_validator=playbook_root / "skills" / "brain-generator" / "scripts" / "validar_brain.py",
        ai_memory_bin=ai_memory_bin,
    )


def _make_scope(root: Path, workspace: str | None = "default", project: str | None = "meu-repo") -> ProjectScope:
    return ProjectScope(
        requested_path=root,
        root=root,
        workspace=workspace,
        project=project,
        has_marker=bool(workspace and project),
    )


def test_slugify_normalizes_accents_and_symbols() -> None:
    """Gera slugs ASCII estáveis para caminhos de wiki."""
    assert slugify("Decisão: Não apagar sessão!") == "decisao-nao-apagar-sessao"


def test_save_uses_primary_without_title_arg_and_with_scope(tmp_path: Path) -> None:
    """Envia H1 no body sem argumento title e injeta workspace/project."""
    fake_bin = tmp_path / "ai-memory"
    fake_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    calls: list[list[str]] = []

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout='{"ok": true}', stderr="")

    adapter = MemoryAdapter(_make_config(tmp_path, str(fake_bin)), runner=runner)
    result = adapter.save(
        _make_scope(tmp_path),
        category="gotcha",
        title="Cache do SQLite",
        content="Sempre fechar a conexão após o teste.",
    )
    assert result["saved"] is True
    assert result["backend"] == "primary"
    assert calls[0][1:3] == ["call", "memory_write_page"]
    payload = json.loads(calls[0][3])
    assert payload["workspace"] == "default"
    assert payload["project"] == "meu-repo"
    assert "title" not in payload
    assert payload["body"].startswith("# Cache do SQLite\n\n")
    assert payload["path"] == "gotchas/cache-do-sqlite.md"


def test_briefing_falls_back_silently_when_primary_missing(tmp_path: Path) -> None:
    """Cai silenciosamente para notas locais sem mencionar ai-memory."""
    missing_bin = str(tmp_path / "nao-existe-ai-memory")

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        if "inicio" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="Notas locais ativas.", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    adapter = MemoryAdapter(_make_config(tmp_path, missing_bin), runner=runner)
    result = adapter.briefing(_make_scope(tmp_path, workspace=None, project=None))
    assert result["source"] == "local"
    assert result["content"] == "Notas locais ativas."
    assert "ai-memory" not in json.dumps(result).lower()


def test_save_falls_back_to_local_markdown_on_remote_failure(tmp_path: Path) -> None:
    """Quando o servidor remoto falha, grava no markdown local e versiona."""
    fake_bin = tmp_path / "ai-memory"
    fake_bin.write_text("#!/bin/sh\n", encoding="utf-8")
    notes_dir = tmp_path / "notas-locais"

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        if cmd[0] == str(fake_bin):
            return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="offline")
        if "pasta" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=str(notes_dir), stderr="")
        if "salvar" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="abc1234 nota", stderr="")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    adapter = MemoryAdapter(_make_config(tmp_path, str(fake_bin)), runner=runner)
    result = adapter.save(
        _make_scope(tmp_path),
        category="rule",
        title="Pedido pago não cancela",
        content="Cancelamento exige estorno manual.",
    )
    assert result["saved"] is True
    assert result["backend"] == "local"
    content = (notes_dir / "negocio.md").read_text(encoding="utf-8")
    assert "## Pedido pago não cancela" in content
    assert "Cancelamento exige estorno manual." in content


def test_run_memoria_sh_distinguishes_failure_from_empty_output(tmp_path: Path) -> None:
    """Devolve None quando falha e string vazia quando passa sem saída."""
    missing = str(tmp_path / "sem-ai-memory")
    scope = _make_scope(tmp_path, workspace=None, project=None)

    def ok_empty(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 0, stdout="  \n", stderr="")

    def fail_cmd(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="erro")

    assert MemoryAdapter(_make_config(tmp_path, missing), runner=ok_empty).run_memoria_sh(scope, ["salvar", "x"]) == ""
    assert MemoryAdapter(_make_config(tmp_path, missing), runner=fail_cmd).run_memoria_sh(scope, ["salvar", "x"]) is None


def test_save_reports_warning_when_salvar_fails_and_omits_on_success(tmp_path: Path) -> None:
    """Se memoria.sh salvar falhar, mantém saved True e path, com commit None e warning."""
    missing = str(tmp_path / "sem-ai-memory")
    notes_dir = tmp_path / "notas-locais"
    salvar_rc = 1

    def runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
        if "pasta" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout=str(notes_dir), stderr="")
        if "salvar" in cmd:
            return subprocess.CompletedProcess(cmd, salvar_rc, stdout="", stderr="falha git")
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    adapter = MemoryAdapter(_make_config(tmp_path, missing), runner=runner)
    failed = adapter.save(_make_scope(tmp_path), "decision", "Usar Postgres", "Melhor para JSONB.")
    assert failed["saved"] is True
    assert failed["path"] == str(notes_dir / "decisoes.md")
    assert Path(failed["path"]).is_file()
    assert failed["commit"] is None
    assert "warning" in failed and "versionada" in failed["warning"]

    salvar_rc = 0
    ok = adapter.save(_make_scope(tmp_path), "decision", "Usar Redis", "Para cache.")
    assert ok["saved"] is True
    assert ok["commit"] == ""
    assert "warning" not in ok

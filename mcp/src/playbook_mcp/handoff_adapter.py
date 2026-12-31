"""Adaptador de handoff entre agentes unindo ``ai-memory``, git e ``.handoff/``."""

import re
import subprocess
from pathlib import Path
from typing import Any

from playbook_mcp.config import ProjectScope
from playbook_mcp.memory_adapter import MemoryAdapter

STATUS_RE: re.Pattern[str] = re.compile(r"^status:\s*(\S+)", re.MULTILINE)


def collect_git_snapshot(project_root: Path) -> dict[str, Any]:
    """Coleta branch, commit atual e mudanças sem commit direto do git.

    Args:
        project_root (Path): Raiz do projeto.

    Returns:
        dict[str, Any]: Estado real do repositório.
    """
    def _run(cmd: list[str]) -> str:
        try:
            proc = subprocess.run(
                cmd,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            return proc.stdout.strip() if proc.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            return ""

    return {
        "branch": _run(["git", "branch", "--show-current"]),
        "head": _run(["git", "rev-parse", "--short", "HEAD"]),
        "status_short": _run(["git", "status", "--short"]),
        "recent_commits": _run(["git", "log", "--oneline", "-5"]),
    }


def _portable_file(project_root: Path) -> Path:
    return project_root / ".handoff" / "handoff.md"


def _read_portable(project_root: Path) -> dict[str, Any]:
    path = _portable_file(project_root)
    if not path.is_file():
        return {"exists": False, "path": str(path), "status": None, "content": ""}
    content = path.read_text(encoding="utf-8")
    match = STATUS_RE.search(content)
    return {
        "exists": True,
        "path": str(path),
        "status": match.group(1) if match else "desconhecido",
        "content": content,
    }


def _render_portable_markdown(
    branch: str,
    head: str,
    target_agent: str,
    summary: str,
    next_steps: list[str],
    open_questions: list[str],
    files_touched: list[str],
) -> str:
    steps_md = "\n".join(f"{i}. {item}" for i, item in enumerate(next_steps, 1)) or "Nada"
    questions_md = "\n".join(f"- {item}" for item in open_questions) or "Nada"
    files_md = "\n".join(f"- `{item}`" for item in files_touched) or "Nada"
    return (
        "---\n"
        "status: aberto\n"
        "de: playbook-mcp\n"
        f"para: {target_agent or 'proximo-agente'}\n"
        f"branch: {branch or 'desconhecida'}\n"
        f"base: {head or 'desconhecido'}\n"
        "---\n"
        "# Objetivo\n"
        f"{summary.strip()}\n\n"
        "## Arquivos tocados\n"
        f"{files_md}\n\n"
        "## Próximos passos\n"
        f"{steps_md}\n\n"
        "## Em aberto\n"
        f"{questions_md}\n\n"
        "## Retorno\n"
        "Preenchido por quem recebeu: o que mudou, comandos rodados e pendências.\n"
    )


class HandoffAdapter:
    """Gerencia handoffs entre agentes preservando espelho portátil fora do git.

    Attributes:
        memory (MemoryAdapter): Gateway de memória subjacente.
    """

    def __init__(self, memory: MemoryAdapter) -> None:
        """Inicializa o adaptador de handoff.

        Args:
            memory (MemoryAdapter): Gateway de memória.
        """
        self.memory = memory

    def status(self, scope: ProjectScope) -> dict[str, Any]:
        """Consulta handoffs pendentes, estado do git e espelho portátil.

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            dict[str, Any]: Visão consolidada para retomar ou passar trabalho.
        """
        git = collect_git_snapshot(scope.root)
        portable = _read_portable(scope.root)
        remote = self.memory.call_ai_memory(
            scope, "memory_handoff_list", {"state": "open"}
        )
        return {
            "git": git,
            "portable": portable,
            "remote_handoffs": remote,
        }

    def begin(
        self,
        scope: ProjectScope,
        summary: str,
        next_steps: list[str] | None = None,
        open_questions: list[str] | None = None,
        files_touched: list[str] | None = None,
        target_agent: str = "",
        write_portable_mirror: bool = True,
    ) -> dict[str, Any]:
        """Registra um novo handoff estruturado e atualiza o espelho portátil.

        Args:
            scope (ProjectScope): Escopo do projeto.
            summary (str): Resumo curto de estado e objetivo.
            next_steps (list[str] | None): Próximos passos acionáveis.
            open_questions (list[str] | None): Dúvidas em aberto.
            files_touched (list[str] | None): Arquivos envolvidos.
            target_agent (str): Agente de destino opcional.
            write_portable_mirror (bool): Se ``True``, grava ``.handoff/handoff.md``.

        Returns:
            dict[str, Any]: Resultado das gravações realizadas.
        """
        steps = next_steps or []
        questions = open_questions or []
        files = files_touched or []
        git = collect_git_snapshot(scope.root)

        remote = self.memory.call_ai_memory(
            scope,
            "memory_handoff_begin",
            {
                "summary": summary.strip(),
                "next_steps": steps,
                "open_questions": questions,
                "files_touched": files,
                "cwd": str(scope.root),
                "shared": True,
            },
        )

        portable_result: dict[str, Any] | None = None
        if write_portable_mirror or remote is None:
            path = _portable_file(scope.root)
            path.parent.mkdir(parents=True, exist_ok=True)
            gitignore = path.parent / ".gitignore"
            if not gitignore.exists():
                gitignore.write_text("*\n", encoding="utf-8")
            content = _render_portable_markdown(
                branch=git["branch"],
                head=git["head"],
                target_agent=target_agent,
                summary=summary,
                next_steps=steps,
                open_questions=questions,
                files_touched=files,
            )
            path.write_text(content, encoding="utf-8")
            portable_result = {"saved": True, "path": str(path)}

        return {
            "saved": True,
            "git": git,
            "remote": remote,
            "portable": portable_result,
        }

    def accept(self, scope: ProjectScope, handoff_id: str = "") -> dict[str, Any]:
        """Aceita um handoff aberto e fecha o espelho portátil, se existir.

        Args:
            scope (ProjectScope): Escopo do projeto.
            handoff_id (str): Identificador exato opcional.

        Returns:
            dict[str, Any]: Resultado da aceitação.
        """
        args: dict[str, Any] = {}
        if handoff_id.strip():
            args["handoff_id"] = handoff_id.strip()
        remote = self.memory.call_ai_memory(scope, "memory_handoff_accept", args)

        portable_path = _portable_file(scope.root)
        portable_closed = False
        if portable_path.is_file():
            content = portable_path.read_text(encoding="utf-8")
            updated, count = STATUS_RE.subn("status: fechado", content, count=1)
            if count > 0:
                portable_path.write_text(updated, encoding="utf-8")
                portable_closed = True

        return {
            "accepted": True,
            "remote": remote,
            "portable_closed": portable_closed,
        }

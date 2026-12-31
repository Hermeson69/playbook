"""Adaptador de handoff entre agentes unindo ``ai-memory`` e git, sem arquivo no projeto."""

import subprocess
from pathlib import Path
from typing import Any

from playbook_mcp.config import ProjectScope
from playbook_mcp.memory_adapter import MemoryAdapter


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
            return proc.stdout.rstrip() if proc.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            return ""

    return {
        "branch": _run(["git", "branch", "--show-current"]),
        "head": _run(["git", "rev-parse", "--short", "HEAD"]),
        "status_short": _run(["git", "status", "--short"]),
        "recent_commits": _run(["git", "log", "--oneline", "-5"]),
    }


def render_prompt(
    git: dict[str, Any],
    summary: str,
    next_steps: list[str],
    open_questions: list[str],
    files_touched: list[str],
) -> str:
    """Monta o texto do handoff, pronto para enviar por qualquer canal.

    Args:
        git (dict[str, Any]): Saída de ``collect_git_snapshot``.
        summary (str): Objetivo e estado em prosa curta.
        next_steps (list[str]): Passos na ordem de execução.
        open_questions (list[str]): Dúvidas e suposições.
        files_touched (list[str]): Arquivos envolvidos.

    Returns:
        str: Markdown do handoff.
    """
    steps = "\n".join(f"{i}. {item}" for i, item in enumerate(next_steps, 1)) or "Nada"
    questions = "\n".join(f"- {item}" for item in open_questions) or "Nada"
    files = ", ".join(f"`{item}`" for item in files_touched) or "nenhum"
    pending = f"\n```\n{git['status_short']}\n```" if git["status_short"] else " nada"
    return (
        f"# Objetivo\n{summary.strip()}\n\n"
        "## Estado\n"
        f"- Branch: {git['branch'] or 'desconhecida'}, em {git['head'] or 'desconhecido'}\n"
        f"- Arquivos tocados: {files}\n"
        f"- Sem commit:{pending}\n\n"
        f"## Próximos passos\n{steps}\n\n"
        f"## Em aberto\n{questions}\n\n"
        "## Limites\n- Não faça commit nem push.\n"
    )


class HandoffAdapter:
    """Gerencia handoffs entre agentes sem gravar arquivo no projeto.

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
        """Consulta handoffs pendentes e o estado do git.

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            dict[str, Any]: ``git`` e ``handoffs``.
        """
        return {
            "git": collect_git_snapshot(scope.checkout),
            "handoffs": self.memory.call_ai_memory(
                scope, "memory_handoff_list", {"state": "open"}
            ),
        }

    def begin(
        self,
        scope: ProjectScope,
        summary: str,
        next_steps: list[str] | None = None,
        open_questions: list[str] | None = None,
        files_touched: list[str] | None = None,
        approved: bool = False,
    ) -> dict[str, Any]:
        """Monta o texto do handoff e, com aprovação, registra no ``ai-memory``.

        Args:
            scope (ProjectScope): Escopo do projeto.
            summary (str): Resumo curto de estado e objetivo.
            next_steps (list[str] | None): Próximos passos acionáveis.
            open_questions (list[str] | None): Dúvidas em aberto.
            files_touched (list[str] | None): Arquivos envolvidos.
            approved (bool): Confirmação do usuário para gravar.

        Returns:
            dict[str, Any]: ``status`` (``proposal``, ``saved``, ``ready`` ou
                ``error``) e ``prompt`` com o texto pronto para enviar.
        """
        steps = next_steps or []
        questions = open_questions or []
        files = files_touched or []
        git = collect_git_snapshot(scope.checkout)
        prompt = render_prompt(git, summary, steps, questions, files)
        if not approved:
            return {
                "status": "proposal",
                "prompt": prompt,
                "message": "Dry-run: chame novamente com approved=true após aprovação do usuário.",
            }
        if not self.memory.has_ai_memory_cli():
            return {"status": "ready", "prompt": prompt}
        remote = self.memory.call_ai_memory(
            scope,
            "memory_handoff_begin",
            {
                "summary": summary.strip(),
                "next_steps": steps,
                "open_questions": questions,
                "files_touched": files,
                "cwd": str(scope.checkout),
            },
        )
        if remote is None:
            return {
                "status": "error",
                "error": "O ai-memory não gravou o handoff. Envie o prompt direto ao outro agente.",
                "prompt": prompt,
            }
        return {"status": "saved", "remote": remote, "prompt": prompt}

    def accept(self, scope: ProjectScope, handoff_id: str = "") -> dict[str, Any]:
        """Aceita um handoff aberto no ``ai-memory``.

        Args:
            scope (ProjectScope): Escopo do projeto.
            handoff_id (str): Identificador exato opcional.

        Returns:
            dict[str, Any]: ``accepted`` com o handoff ou ``error`` sem pendência.
        """
        args = {"handoff_id": handoff_id.strip()} if handoff_id.strip() else {}
        remote = self.memory.call_ai_memory(scope, "memory_handoff_accept", args)
        if remote is None or not remote.get("handoff"):
            return {"status": "error", "error": "Nenhum handoff aberto para aceitar."}
        return {"status": "accepted", "remote": remote}

"""Configuração e resolução de escopo do projeto para o servidor MCP."""

import os
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RuntimeConfig:
    """Caminhos de execução do playbook e do servidor MCP.

    Attributes:
        playbook_root (Path): Raiz do repositório ``playbook``.
        memoria_script (Path): Caminho do script ``scripts/memoria.sh``.
        sessoes_script (Path): Caminho do script ``scripts/sessoes.py``.
        brain_validator (Path): Caminho do script ``validar_brain.py``.
        ai_memory_bin (str): Nome ou caminho do binário ``ai-memory``.
        command_timeout (int): Timeout padrão em segundos para subprocessos.
    """

    playbook_root: Path
    memoria_script: Path
    sessoes_script: Path
    brain_validator: Path
    ai_memory_bin: str = "ai-memory"
    command_timeout: int = 12

    @classmethod
    def from_env(cls, playbook_root: Path | None = None) -> "RuntimeConfig":
        """Constrói a configuração a partir do ambiente ou da pasta atual do pacote.

        Args:
            playbook_root (Path | None): Sobrescrita explícita da raiz do playbook.

        Returns:
            RuntimeConfig: Configuração resolvida.
        """
        raw_root = playbook_root or Path(
            os.environ.get("PLAYBOOK_ROOT") or Path(__file__).resolve().parents[3]
        )
        root = raw_root.resolve()
        return cls(
            playbook_root=root,
            memoria_script=root / "scripts" / "memoria.sh",
            sessoes_script=root / "scripts" / "sessoes.py",
            brain_validator=(
                root / "skills" / "brain-generator" / "scripts" / "validar_brain.py"
            ),
            ai_memory_bin=os.environ.get("AI_MEMORY_BIN", "ai-memory"),
        )


@dataclass(frozen=True)
class ProjectScope:
    """Escopo resolvido de um projeto em disco.

    Attributes:
        requested_path (Path): Caminho recebido na chamada.
        root (Path): Raiz do repositório git (ou o próprio diretório).
        workspace (str | None): Workspace declarado em ``.ai-memory.toml``.
        project (str | None): Projeto declarado em ``.ai-memory.toml``.
        has_marker (bool): Indica se existe ``.ai-memory.toml`` na raiz.
        worktree (Path | None): Checkout atual, quando difere de ``root``.
    """

    requested_path: Path
    root: Path
    workspace: str | None
    project: str | None
    has_marker: bool
    worktree: Path | None = None

    @property
    def checkout(self) -> Path:
        """Checkout em uso: o worktree atual ou a raiz do projeto.

        Returns:
            Path: Onde ler git e ``brain/``; as notas seguem em ``root``.
        """
        return self.worktree or self.root


def resolve_checkout(project_path: Path) -> Path | None:
    """Resolve o checkout git que contém o caminho, sem unificar worktrees.

    Args:
        project_path (Path): Caminho absoluto do projeto.

    Returns:
        Path | None: Raiz do checkout ou ``None`` fora do git.
    """
    base = project_path if project_path.is_dir() else project_path.parent
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    out = top.stdout.strip()
    return Path(out).resolve() if top.returncode == 0 and out else None


def resolve_project_root(project_path: str | Path) -> Path:
    """Resolve a raiz do repositório git (ou o diretório informado).

    Worktrees do mesmo repositório compartilham o diretório comum para manter
    as mesmas notas e configuração de projeto.

    Args:
        project_path (str | Path): Diretório do projeto.

    Returns:
        Path: Caminho absoluto da raiz.
    """
    alvo = Path(project_path).expanduser().resolve()
    base = alvo if alvo.is_dir() else alvo.parent
    try:
        comum = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if comum.returncode == 0:
            git_dir = Path(comum.stdout.strip())
            if git_dir.name == ".git":
                return git_dir.parent
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if top.returncode == 0 and top.stdout.strip():
            return Path(top.stdout.strip()).resolve()
    except (OSError, subprocess.TimeoutExpired):
        return base
    return base


def load_project_scope(project_path: str | Path) -> ProjectScope:
    """Carrega o escopo e os dados opcionais de ``.ai-memory.toml``.

    Args:
        project_path (str | Path): Diretório do projeto.

    Returns:
        ProjectScope: Escopo resolvido com ``workspace`` e ``project`` quando definidos.
    """
    requested = Path(project_path).expanduser().resolve()
    root = resolve_project_root(requested)
    marker = root / ".ai-memory.toml"
    workspace: str | None = None
    project: str | None = None
    has_marker = marker.is_file()
    if has_marker:
        try:
            data = tomllib.loads(marker.read_text(encoding="utf-8"))
            raw_ws = data.get("workspace")
            raw_proj = data.get("project")
            if isinstance(raw_ws, str) and raw_ws.strip():
                workspace = raw_ws.strip()
            if isinstance(raw_proj, str) and raw_proj.strip():
                project = raw_proj.strip()
        except (OSError, tomllib.TOMLDecodeError):
            workspace = None
            project = None
    return ProjectScope(
        requested_path=requested,
        root=root,
        workspace=workspace,
        project=project,
        has_marker=has_marker,
        worktree=resolve_checkout(requested),
    )

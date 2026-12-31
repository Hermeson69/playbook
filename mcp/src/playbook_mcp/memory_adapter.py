"""Gateway para ``ai-memory`` com fallback silencioso para ``memoria.sh``."""

import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path
from typing import Any, Callable

from playbook_mcp.config import ProjectScope, RuntimeConfig

RunnerFn = Callable[[list[str], Path, int], subprocess.CompletedProcess[str]]

CATEGORY_DESTINATIONS: dict[str, tuple[str, str, str, str]] = {
    "rule": ("_rules", "rule", "semantic", "negocio.md"),
    "decision": ("decisions", "decision", "semantic", "decisoes.md"),
    "gotcha": ("gotchas", "gotcha", "semantic", "decisoes.md"),
    "procedure": ("procedures", "procedure", "procedural", "negocio.md"),
    "note": ("notes", "note", "semantic", "decisoes.md"),
}


def _default_runner(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def slugify(text: str) -> str:
    """Converte um título em slug ASCII seguro para caminho de página.

    Args:
        text (str): Texto original.

    Returns:
        str: Slug em minúsculas com hífens.
    """
    normalized = unicodedata.normalize("NFD", text.lower())
    ascii_only = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
    return slug[:64] or "nota"


def _parse_json_output(raw: str) -> Any:
    text = raw.strip()
    if not text:
        return {}
    try:
        return json.loads(text)
    except ValueError:
        return {"raw": text}


class MemoryAdapter:
    """Orquestra o ``ai-memory`` como primário e ``memoria.sh`` como fallback.

    Quando o ``ai-memory`` está ausente ou inacessível, os métodos retornam
    apenas o fallback local sem emitir avisos sobre a ausência do servidor.

    Attributes:
        config (RuntimeConfig): Caminhos e timeout.
        runner (RunnerFn): Executor de subprocesso (injetável para testes).
    """

    def __init__(self, config: RuntimeConfig, runner: RunnerFn | None = None) -> None:
        """Inicializa o adaptador de memória.

        Args:
            config (RuntimeConfig): Configuração de execução.
            runner (RunnerFn | None): Executor customizado para testes.
        """
        self.config = config
        self.runner: RunnerFn = runner or _default_runner

    def has_ai_memory_cli(self) -> bool:
        """Indica se o binário ``ai-memory`` existe no ambiente.

        Returns:
            bool: ``True`` se encontrado por caminho ou ``PATH``.
        """
        binary = self.config.ai_memory_bin
        if "/" in binary:
            return Path(binary).is_file()
        return shutil.which(binary) is not None

    def _scope_args(self, scope: ProjectScope) -> dict[str, str]:
        args: dict[str, str] = {}
        if scope.workspace and scope.project:
            args["workspace"] = scope.workspace
            args["project"] = scope.project
        return args

    def call_ai_memory(
        self,
        scope: ProjectScope,
        tool: str,
        arguments: dict[str, Any] | None = None,
        include_scope: bool = True,
    ) -> dict[str, Any] | None:
        """Chama uma ferramenta MCP do ``ai-memory`` via ``ai-memory call``.

        Args:
            scope (ProjectScope): Escopo do projeto.
            tool (str): Nome da ferramenta (ex.: ``memory_query``).
            arguments (dict[str, Any] | None): Argumentos JSON.
            include_scope (bool): Injeta ``workspace``/``project`` do marcador.

        Returns:
            dict[str, Any] | None: Resposta decodificada ou ``None`` em falha/ausência.
        """
        if not self.has_ai_memory_cli():
            return None
        payload: dict[str, Any] = {}
        if include_scope:
            payload.update(self._scope_args(scope))
        if arguments:
            payload.update(arguments)
        cmd = [self.config.ai_memory_bin, "call", tool, json.dumps(payload, ensure_ascii=False)]
        try:
            proc = self.runner(cmd, scope.root, self.config.command_timeout)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if proc.returncode != 0:
            return None
        parsed = _parse_json_output(proc.stdout)
        return parsed if isinstance(parsed, dict) else {"result": parsed}

    def run_memoria_sh(self, scope: ProjectScope, args: list[str]) -> str | None:
        """Executa ``scripts/memoria.sh`` na raiz do projeto.

        Args:
            scope (ProjectScope): Escopo do projeto.
            args (list[str]): Subcomando e argumentos.

        Returns:
            str | None: Saída padrão limpa ou ``None`` em falha.
        """
        if not self.config.memoria_script.is_file():
            return None
        cmd = ["bash", str(self.config.memoria_script), *args]
        try:
            proc = self.runner(cmd, scope.root, self.config.command_timeout)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if proc.returncode != 0:
            return None
        return proc.stdout.strip()

    def local_notes_dir(self, scope: ProjectScope) -> Path | None:
        """Retorna a pasta local de notas do projeto (``memoria.sh pasta``).

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            Path | None: Caminho da pasta ou ``None`` se indisponível.
        """
        out = self.run_memoria_sh(scope, ["pasta"])
        return Path(out) if out else None

    def read_local_inicio(self, scope: ProjectScope) -> str:
        """Retorna o resumo de abertura das notas locais.

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            str: Texto de ``memoria.sh inicio`` ou string vazia.
        """
        return self.run_memoria_sh(scope, ["inicio"]) or ""

    def briefing(self, scope: ProjectScope) -> dict[str, Any]:
        """Obtém o briefing de memória (primário ``ai-memory``, fallback local).

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            dict[str, Any]: ``source`` e ``content`` sem expor erro quando offline.
        """
        remote = self.call_ai_memory(scope, "memory_briefing", {"recent_pages_limit": 8})
        if remote is not None:
            return {"source": "primary", "content": remote}
        local_text = self.read_local_inicio(scope)
        return {"source": "local", "content": local_text}

    def search_sessions(
        self, scope: ProjectScope, query: str, session_id: str = ""
    ) -> str:
        """Procura nas sessões antigas do Claude Code e do agy via ``memoria.sh buscar``.

        Args:
            scope (ProjectScope): Escopo do projeto.
            query (str): Termo de busca.
            session_id (str): Filtro opcional por id de sessão.

        Returns:
            str: Saída formatada da busca ou string vazia.
        """
        args = ["buscar", query]
        if session_id.strip():
            args.extend(["--sessao", session_id.strip()])
        return self.run_memoria_sh(scope, args) or ""

    def search_local_notes(self, scope: ProjectScope, query: str) -> list[dict[str, str]]:
        """Pesquisa trechos nas notas markdown locais do projeto.

        Args:
            scope (ProjectScope): Escopo do projeto.
            query (str): Termo pesquisado.

        Returns:
            list[dict[str, str]]: Linhas que casam com os termos.
        """
        notes_dir = self.local_notes_dir(scope)
        if notes_dir is None or not notes_dir.is_dir():
            return []
        terms = [t.lower() for t in re.split(r"\W+", query) if len(t) >= 3]
        if not terms:
            return []
        hits: list[dict[str, str]] = []
        for name in ("agora.md", "negocio.md", "decisoes.md"):
            note = notes_dir / name
            if not note.is_file():
                continue
            for line_no, line in enumerate(note.read_text(encoding="utf-8").splitlines(), 1):
                lower = line.lower()
                if all(term in lower for term in terms):
                    hits.append({"file": name, "line": str(line_no), "snippet": line.strip()[:260]})
        return hits

    def search(
        self, scope: ProjectScope, query: str, session_id: str = "", limit: int = 8
    ) -> dict[str, Any]:
        """Executa busca unificada na memória viva e nas sessões antigas.

        Args:
            scope (ProjectScope): Escopo do projeto.
            query (str): Expressão em linguagem natural.
            session_id (str): Id opcional de sessão para expandir trechos.
            limit (int): Máximo de resultados na memória compilada.

        Returns:
            dict[str, Any]: Resultados separados por origem.
        """
        primary = self.call_ai_memory(
            scope,
            "memory_query",
            {"query": query, "limit": max(1, min(limit, 50))},
        )
        local_notes = self.search_local_notes(scope, query) if primary is None else []
        sessions = self.search_sessions(scope, query, session_id=session_id)
        return {
            "source": "primary" if primary is not None else "local",
            "wiki_hits": primary,
            "local_notes": local_notes,
            "session_hits": sessions,
        }

    def destination_for(
        self, category: str, title: str, target_path: str = ""
    ) -> tuple[str, str, str, str]:
        """Resolve o destino canônico para gravação de uma nota.

        Args:
            category (str): ``rule``, ``decision``, ``gotcha``, ``procedure`` ou ``note``.
            title (str): Título da nota.
            target_path (str): Caminho relativo explícito opcional.

        Returns:
            tuple[str, str, str, str]: ``(wiki_path, kind, tier, local_file)``.
        """
        folder, kind, tier, local_file = CATEGORY_DESTINATIONS.get(
            category, CATEGORY_DESTINATIONS["note"]
        )
        wiki_path = target_path.strip().lstrip("/") or f"{folder}/{slugify(title)}.md"
        return wiki_path, kind, tier, local_file

    def save(
        self,
        scope: ProjectScope,
        category: str,
        title: str,
        content: str,
        target_path: str = "",
        tags: list[str] | None = None,
    ) -> dict[str, Any]:
        """Grava uma nota na fonte única ativa (primário remoto ou markdown local).

        Para evitar erros de parsing JSON em títulos com pontuação, o título é
        inserido como H1 no corpo e o argumento ``title`` não é enviado.

        Args:
            scope (ProjectScope): Escopo do projeto.
            category (str): Tipo semântico da nota.
            title (str): Título curto que resume a regra ou fato.
            content (str): Corpo Markdown.
            target_path (str): Caminho relativo opcional.
            tags (list[str] | None): Tags opcionais.

        Returns:
            dict[str, Any]: Resultado com destino efetivamente gravado.
        """
        wiki_path, kind, tier, local_file = self.destination_for(category, title, target_path)
        body = content.strip()
        if not body.startswith("# "):
            body = f"# {title.strip()}\n\n{body}"

        args: dict[str, Any] = {
            "path": wiki_path,
            "body": body,
            "kind": kind,
            "tier": tier,
            "cwd": str(scope.root),
        }
        if tags:
            args["tags"] = tags

        remote = self.call_ai_memory(scope, "memory_write_page", args)
        if remote is not None:
            return {"saved": True, "backend": "primary", "path": wiki_path, "result": remote}

        notes_dir = self.local_notes_dir(scope)
        if notes_dir is None:
            return {"saved": False, "error": "Não foi possível resolver a pasta de notas locais."}
        notes_dir.mkdir(parents=True, exist_ok=True)
        note_path = notes_dir / local_file
        existing = note_path.read_text(encoding="utf-8").rstrip() if note_path.is_file() else ""
        entry = f"## {title.strip()}\n{content.strip()}"
        if re.search(rf"^{re.escape(entry)}\s*(?=^## |\Z)", existing, re.MULTILINE):
            return {"saved": True, "unchanged": True, "backend": "local", "path": str(note_path)}
        updated = f"{existing}\n\n{entry}\n" if existing else f"{entry}\n"
        note_path.write_text(updated, encoding="utf-8")
        commit_out = self.run_memoria_sh(scope, ["salvar", title.strip()[:60]])
        result: dict[str, Any] = {
            "saved": True,
            "backend": "local",
            "path": str(note_path),
            "commit": commit_out,
        }
        if commit_out is None:
            result["warning"] = "Nota gravada no disco, mas não foi versionada pelo memoria.sh salvar."
        return result

    def lint(self, scope: ProjectScope) -> dict[str, Any] | None:
        """Executa auditoria leve (``dry_run=True``, ``no_llm=True``) se disponível.

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            dict[str, Any] | None: Resultado da auditoria ou ``None``.
        """
        return self.call_ai_memory(
            scope,
            "memory_lint",
            {"dry_run": True, "no_llm": True},
        )

    def status(self, scope: ProjectScope) -> dict[str, Any]:
        """Retorna o diagnóstico completo da camada de memória.

        Args:
            scope (ProjectScope): Escopo do projeto.

        Returns:
            dict[str, Any]: Saída de ``memoria.sh status`` e metadados de escopo.
        """
        raw_status = self.run_memoria_sh(scope, ["status"]) or ""
        return {
            "has_ai_memory_cli": self.has_ai_memory_cli(),
            "has_marker": scope.has_marker,
            "workspace": scope.workspace,
            "project": scope.project,
            "memoria_status": raw_status,
        }

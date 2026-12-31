"""Adaptador para inspeção, validação e proposta de edição de ``brain/``."""

import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any

ID_RE: re.Pattern[str] = re.compile(r"^(RNF|RF|T|P|D|Q|S)-(\d{3,})$")
REQ_HEAD_RE: re.Pattern[str] = re.compile(r"^###\s+((?:RNF|RF)-\d{3,})\b")
HEADING_RE: re.Pattern[str] = re.compile(r"^#{1,3}\s")
TABLE_ID_RE: re.Pattern[str] = re.compile(r"^\|\s*((?:D|Q|S)-\d{3,})\s*\|")
DECISION_ID_RE: re.Pattern[str] = re.compile(r"^\|\s*D-(\d{3,})\s*\|")


def find_brain_dir(project_root: Path) -> Path | None:
    """Localiza ``brain/`` ou um sub-brain ``brain-*/`` na raiz do projeto.

    Args:
        project_root (Path): Raiz do projeto.

    Returns:
        Path | None: Caminho da pasta do brain ou ``None``.
    """
    principal = project_root / "brain"
    if principal.is_dir() and (principal / "index.md").is_file():
        return principal
    candidatos = sorted(
        p for p in project_root.glob("brain-*") if p.is_dir() and (p / "index.md").is_file()
    )
    if candidatos:
        return candidatos[0]
    return None


def _extract_req_block(text: str, target_id: str) -> str | None:
    lines: list[str] = []
    collecting = False
    for line in text.splitlines():
        match = REQ_HEAD_RE.match(line)
        if match:
            if collecting:
                break
            if match.group(1) == target_id:
                collecting = True
                lines.append(line)
                continue
        elif collecting and HEADING_RE.match(line):
            break
        elif collecting:
            lines.append(line)
    return "\n".join(lines).strip() if lines else None


class BrainAdapter:
    """Opera sobre a pasta ``brain/`` de um projeto via leitura e validador.

    Attributes:
        validator_script (Path): Caminho para ``validar_brain.py``.
        timeout (int): Timeout em segundos para execução do validador.
    """

    def __init__(self, validator_script: Path, timeout: int = 12) -> None:
        """Inicializa o adaptador.

        Args:
            validator_script (Path): Caminho do script ``validar_brain.py``.
            timeout (int): Timeout em segundos.
        """
        self.validator_script = validator_script
        self.timeout = timeout

    def inspect(
        self,
        project_root: Path,
        action: str = "status",
        ref: str = "",
        level: str = "",
    ) -> dict[str, Any]:
        """Executa leitura ou validação sobre o ``brain/`` do projeto.

        Args:
            project_root (Path): Raiz do projeto.
            action (str): ``status``, ``index``, ``read_id``, ``tasks`` ou ``validate``.
            ref (str): ID (ex.: ``RF-001``, ``D-001``) para ``read_id``.
            level (str): Nível opcional (``enxuto``, ``padrao`` ou ``completo``).

        Returns:
            dict[str, Any]: Resultado estruturado da inspeção.
        """
        brain = find_brain_dir(project_root)
        if brain is None:
            return {"exists": False, "path": None, "action": action}

        if action == "status":
            files = sorted(p.relative_to(brain).as_posix() for p in brain.rglob("*.md"))
            validation = self.validate(brain, level=level)
            return {
                "exists": True,
                "path": str(brain),
                "files": files,
                "validation": validation,
            }
        if action == "index":
            index_file = brain / "index.md"
            return {
                "exists": True,
                "path": str(index_file),
                "content": index_file.read_text(encoding="utf-8") if index_file.is_file() else "",
            }
        if action == "tasks":
            tasks_file = brain / "tarefas.md"
            return {
                "exists": True,
                "path": str(tasks_file),
                "content": tasks_file.read_text(encoding="utf-8") if tasks_file.is_file() else "",
            }
        if action == "validate":
            return {"exists": True, "path": str(brain), **self.validate(brain, level=level)}
        if action == "read_id":
            target = ref.strip().upper()
            if not ID_RE.match(target):
                return {
                    "exists": True,
                    "found": False,
                    "error": f"ID inválido: {ref!r}. Use RF/RNF/T/P/D/Q/S-###.",
                }
            return {"exists": True, **self.read_id(brain, target)}

        return {
            "exists": True,
            "error": (
                f"Ação desconhecida: {action!r}. "
                "Use status, index, read_id, tasks ou validate."
            ),
        }

    def read_id(self, brain: Path, target_id: str) -> dict[str, Any]:
        """Localiza e extrai apenas o trecho que define um ID do brain.

        Args:
            brain (Path): Pasta do brain.
            target_id (str): Identificador em maiúsculas (ex.: ``RF-001``).

        Returns:
            dict[str, Any]: Resultado com ``found``, ``file`` e ``content``.
        """
        for path in sorted(brain.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            if target_id.startswith(("RF-", "RNF-")) and path.name == "spec.md":
                block = _extract_req_block(text, target_id)
                if block:
                    return {
                        "found": True,
                        "id": target_id,
                        "file": str(path),
                        "content": block,
                    }
            elif target_id.startswith(("D-", "Q-", "S-")) and path.name == "decisoes.md":
                for line in text.splitlines():
                    match = TABLE_ID_RE.match(line)
                    if match and match.group(1) == target_id:
                        return {
                            "found": True,
                            "id": target_id,
                            "file": str(path),
                            "content": line,
                        }
            elif target_id.startswith("T-") and path.name in (
                "tarefas.md",
                "tarefas-concluidas.md",
            ):
                for line in text.splitlines():
                    if re.search(rf"\b{re.escape(target_id)}\b", line):
                        return {
                            "found": True,
                            "id": target_id,
                            "file": str(path),
                            "content": line.strip(),
                        }
            elif target_id.startswith("P-") and path.name == "principios.md":
                for line in text.splitlines():
                    if re.search(rf"\b{re.escape(target_id)}\b", line):
                        return {
                            "found": True,
                            "id": target_id,
                            "file": str(path),
                            "content": line.strip(),
                        }
        return {"found": False, "id": target_id, "file": None, "content": ""}

    def search_text(self, brain: Path, query: str, limit: int = 6) -> list[dict[str, str]]:
        """Busca trechos simples por palavra-chave dentro dos arquivos do brain.

        Args:
            brain (Path): Pasta do brain.
            query (str): Texto a pesquisar.
            limit (int): Máximo de resultados.

        Returns:
            list[dict[str, str]]: Lista de achados com arquivo e trecho.
        """
        terms = [t.lower() for t in re.split(r"\W+", query) if len(t) >= 3]
        if not terms:
            return []
        hits: list[dict[str, str]] = []
        for path in sorted(brain.rglob("*.md")):
            for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                lower = line.lower()
                if all(term in lower for term in terms):
                    hits.append(
                        {
                            "file": path.relative_to(brain).as_posix(),
                            "line": str(line_no),
                            "snippet": line.strip()[:260],
                        }
                    )
                    if len(hits) >= limit:
                        return hits
        return hits

    def validate(self, brain: Path, level: str = "") -> dict[str, Any]:
        """Executa ``validar_brain.py`` e devolve saída estruturada.

        Args:
            brain (Path): Pasta do brain.
            level (str): Nível opcional.

        Returns:
            dict[str, Any]: ``ok``, ``returncode``, ``output``, ``warnings`` e ``errors``.
        """
        if not self.validator_script.is_file():
            return {
                "ok": False,
                "returncode": 1,
                "output": f"Validador não encontrado: {self.validator_script}",
                "warnings": [],
                "errors": [f"Validador não encontrado: {self.validator_script}"],
            }
        cmd = [sys.executable, str(self.validator_script), str(brain)]
        if level.strip():
            cmd.extend(["--nivel", level.strip()])
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {
                "ok": False,
                "returncode": 1,
                "output": str(exc),
                "warnings": [],
                "errors": [str(exc)],
            }
        output = proc.stdout.strip()
        warnings = [line for line in output.splitlines() if line.startswith("AVISO:")]
        errors = [line for line in output.splitlines() if line.startswith("ERRO:")]
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "output": output,
            "warnings": warnings,
            "errors": errors,
        }

    def next_decision_id(self, brain: Path) -> str:
        """Calcula o próximo ID ``D-###`` livre em ``decisoes.md``.

        Args:
            brain (Path): Pasta do brain.

        Returns:
            str: Próximo identificador disponível (ex.: ``D-002``).
        """
        decisoes = brain / "decisoes.md"
        max_num = 0
        if decisoes.is_file():
            for line in decisoes.read_text(encoding="utf-8").splitlines():
                match = DECISION_ID_RE.match(line)
                if match:
                    max_num = max(max_num, int(match.group(1)))
        return f"D-{max_num + 1:03d}"

    def append_decision(
        self,
        brain: Path,
        decision: str,
        origin: str,
        decision_id: str | None = None,
    ) -> dict[str, Any]:
        """Acrescenta uma linha ``D-###`` na tabela ``## Decisões`` de ``decisoes.md``.

        Args:
            brain (Path): Pasta do brain.
            decision (str): Texto curto da decisão estrutural.
            origin (str): Origem ou motivo.
            decision_id (str | None): ID pré-calculado opcional.

        Returns:
            dict[str, Any]: ID gravado, arquivo e linha inserida.
        """
        decisoes = brain / "decisoes.md"
        if not decisoes.is_file():
            return {"saved": False, "error": f"Arquivo ausente: {decisoes}"}
        did = decision_id or self.next_decision_id(brain)
        today = date.today().isoformat()
        clean_decision = " ".join(decision.replace("|", "/").split())
        clean_origin = " ".join((origin or "conversa").replace("|", "/").split())
        new_row = f"| {did} | {today} | {clean_decision} | {clean_origin} |"

        lines = decisoes.read_text(encoding="utf-8").splitlines()
        insert_at = len(lines)
        in_section = False
        last_table_line = -1
        for idx, line in enumerate(lines):
            if re.match(r"^##\s+Decis[õo]es\b", line):
                in_section = True
                continue
            if in_section and line.startswith("## "):
                insert_at = (last_table_line + 1) if last_table_line >= 0 else idx
                break
            if in_section and line.strip().startswith("|"):
                last_table_line = idx
        else:
            if in_section and last_table_line >= 0:
                insert_at = last_table_line + 1

        lines.insert(insert_at, new_row)
        decisoes.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {"saved": True, "id": did, "file": str(decisoes), "row": new_row}

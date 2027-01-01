"""Adaptador para leitura de regras globais e skills do playbook."""

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

BRACE_RE: re.Pattern[str] = re.compile(r"\{([^{}]+)\}")
STOPWORDS: frozenset[str] = frozenset(
    "como que para pro isso uma esse essa com por dos das foi".split()
)
MAX_TEXT_RULES = 3
CLAUDE_PLAYBOOK_PREFIX = "~/.claude/skills/playbook/"


@dataclass(frozen=True)
class RuleEntry:
    """Representa uma regra em ``global/rules/*.md``.

    Attributes:
        name (str): Nome do arquivo sem extensão.
        path (Path): Caminho absoluto da regra.
        patterns (tuple[str, ...]): Globs de ``paths`` do frontmatter.
        body (str): Corpo Markdown sem o frontmatter.
    """

    name: str
    path: Path
    patterns: tuple[str, ...]
    body: str


@dataclass(frozen=True)
class SkillEntry:
    """Representa uma skill em ``skills/*/SKILL.md``.

    Attributes:
        name (str): Nome da skill.
        path (Path): Caminho absoluto do ``SKILL.md``.
        description (str): Descrição do frontmatter.
        body (str): Corpo Markdown da skill.
    """

    name: str
    path: Path
    description: str
    body: str


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _parse_frontmatter(raw: str) -> tuple[dict[str, Any], str]:
    if not raw.startswith("---\n"):
        return {}, raw
    parts = raw.split("---\n", 2)
    if len(parts) < 3:
        return {}, raw
    try:
        parsed = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return {}, parts[2]
    data = parsed if isinstance(parsed, dict) else {}
    return data, parts[2].strip()


def expand_braces(pattern: str) -> list[str]:
    """Expande expressões de chave ``{a,b}`` em padrões glob.

    Args:
        pattern (str): Padrão com zero ou mais grupos ``{a,b}``.

    Returns:
        list[str]: Lista de padrões expandidos.
    """
    match = BRACE_RE.search(pattern)
    if not match:
        return [pattern]
    prefix = pattern[: match.start()]
    suffix = pattern[match.end() :]
    options = [opt.strip() for opt in match.group(1).split(",")]
    expanded: list[str] = []
    for option in options:
        expanded.extend(expand_braces(f"{prefix}{option}{suffix}"))
    return expanded


def _glob_to_regex(pattern: str) -> re.Pattern[str]:
    escaped: list[str] = ["^"]
    index = 0
    length = len(pattern)
    while index < length:
        char = pattern[index]
        if char == "*":
            if index + 1 < length and pattern[index + 1] == "*":
                if index + 2 < length and pattern[index + 2] == "/":
                    escaped.append("(?:.*/)?")
                    index += 3
                    continue
                escaped.append(".*")
                index += 2
                continue
            escaped.append("[^/]*")
            index += 1
            continue
        if char == "?":
            escaped.append("[^/]")
            index += 1
            continue
        escaped.append(re.escape(char))
        index += 1
    escaped.append("$")
    return re.compile("".join(escaped))


def _pattern_specificity(pattern: str) -> int:
    normalized = pattern.replace("\\", "/")
    expanded_count = len(expand_braces(normalized))
    literal_segments = sum(
        1 for part in normalized.split("/") if part and "*" not in part and "{" not in part
    )
    if expanded_count == 1:
        breadth_bonus = 4
    elif expanded_count <= 3:
        breadth_bonus = 2
    else:
        breadth_bonus = 0
    return 10 + literal_segments * 3 + breadth_bonus


def matches_any_pattern(file_path: str, patterns: tuple[str, ...]) -> int:
    """Retorna a maior especificidade entre os globs que casam com o caminho.

    Args:
        file_path (str): Caminho relativo ou absoluto do arquivo.
        patterns (tuple[str, ...]): Padrões glob do frontmatter ``paths``.

    Returns:
        int: Pontuação positiva de especificidade ou ``0`` quando nada casa.
    """
    normalized = file_path.replace("\\", "/").removeprefix("./")
    parts = normalized.strip("/").split("/")
    candidates = ["/".join(parts[i:]) for i in range(len(parts))]
    best = 0
    for raw_pattern in patterns:
        specificity = _pattern_specificity(raw_pattern)
        for expanded in expand_braces(raw_pattern.replace("\\", "/")):
            regex = _glob_to_regex(expanded)
            if any(regex.match(candidate) for candidate in candidates):
                best = max(best, specificity)
    return best


def _score_text(query_tokens: list[str], haystack: str) -> int:
    if not query_tokens:
        return 0
    words = set(re.split(r"\W+", _normalize(haystack)))
    score = 0
    for token in query_tokens:
        if token in words or (len(token) >= 4 and any(w.startswith(token) for w in words)):
            score += 2 if len(token) >= 5 else 1
    return score


class PlaybookAdapter:
    """Acesso somente leitura às regras e skills do repositório ``playbook``.

    Attributes:
        playbook_root (Path): Raiz do repositório ``playbook``.
    """

    def __init__(self, playbook_root: Path) -> None:
        """Inicializa o adaptador.

        Args:
            playbook_root (Path): Raiz do repositório ``playbook``.
        """
        self.playbook_root = playbook_root

    def read_global_guide(self) -> str:
        """Lê o arquivo ``global/CLAUDE.md``.

        Returns:
            str: Conteúdo do guia global ou string vazia se ausente.
        """
        guide = self.playbook_root / "global" / "CLAUDE.md"
        return guide.read_text(encoding="utf-8").strip() if guide.is_file() else ""

    def list_rules(self) -> list[RuleEntry]:
        """Carrega todas as regras em ``global/rules/*.md``.

        Returns:
            list[RuleEntry]: Regras ordenadas por nome.
        """
        rules_dir = self.playbook_root / "global" / "rules"
        if not rules_dir.is_dir():
            return []
        entries: list[RuleEntry] = []
        for path in sorted(rules_dir.glob("*.md")):
            data, body = _parse_frontmatter(path.read_text(encoding="utf-8"))
            raw_paths = data.get("paths")
            patterns = (
                tuple(str(item) for item in raw_paths if isinstance(item, str))
                if isinstance(raw_paths, list)
                else ()
            )
            entries.append(RuleEntry(name=path.stem, path=path, patterns=patterns, body=body))
        return entries

    def list_skills(self) -> list[SkillEntry]:
        """Carrega todas as skills em ``skills/*/SKILL.md``.

        Returns:
            list[SkillEntry]: Skills ordenadas por nome.
        """
        skills_dir = self.playbook_root / "skills"
        if not skills_dir.is_dir():
            return []
        entries: list[SkillEntry] = []
        for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
            data, body = _parse_frontmatter(skill_file.read_text(encoding="utf-8"))
            name = str(data.get("name") or skill_file.parent.name)
            description = str(data.get("description") or "")
            entries.append(
                SkillEntry(name=name, path=skill_file, description=description, body=body)
            )
        return entries

    def _rewrite_playbook_paths(self, content: str) -> str:
        """Reescreve referências ``~/.claude/skills/playbook/`` para ``playbook_root``."""
        root = str(self.playbook_root).rstrip("/")
        return content.replace(CLAUDE_PLAYBOOK_PREFIX, f"{root}/")

    def consult(
        self,
        query: str = "",
        file_paths: list[str] | None = None,
        skill_name: str = "",
        max_rules: int = 8,
        max_skills: int = 3,
    ) -> dict[str, Any]:
        """Seleciona regras e skills aderentes aos arquivos e à intenção.

        O corpo (``content``) só vem em regra que casou por arquivo e em skill
        pedida por ``skill_name``, com o prefixo ``~/.claude/skills/playbook/``
        convertido para ``playbook_root``; o resto traz o ``path`` para ler sob
        demanda.

        Args:
            query (str): Pedido em linguagem natural.
            file_paths (list[str] | None): Caminhos de arquivo envolvidos.
            skill_name (str): Nome exato de skill, quando solicitado.
            max_rules (int): Máximo de regras retornadas.
            max_skills (int): Máximo de skills retornadas.

        Returns:
            dict[str, Any]: Regras e skills ranqueadas com caminhos de origem.
        """
        tokens = [
            tok
            for tok in re.split(r"\W+", _normalize(query))
            if len(tok) >= 2 and tok not in STOPWORDS
        ]
        paths = file_paths or []

        scored_rules: list[tuple[int, RuleEntry]] = []
        glob_matched_names: list[str] = []
        for rule in self.list_rules():
            glob_score = sum(matches_any_pattern(fp, rule.patterns) for fp in paths)
            if glob_score > 0:
                glob_matched_names.append(rule.name)
            text_score = _score_text(tokens, f"{rule.name} {rule.body[:1200]}")
            total = glob_score + text_score
            if total > 0:
                scored_rules.append((total, rule))
        scored_rules.sort(key=lambda item: (-item[0], item[1].name))

        by_file = [item for item in scored_rules if item[1].name in glob_matched_names]
        by_text = [item for item in scored_rules if item[1].name not in glob_matched_names]
        matched_rules: list[dict[str, Any]] = [
            {
                "name": rule.name,
                "path": str(rule.path),
                "score": score,
                "content": self._rewrite_playbook_paths(rule.body),
            }
            for score, rule in by_file[:max_rules]
        ]
        text_slots = min(MAX_TEXT_RULES, max_rules - len(matched_rules))
        matched_rules += [
            {"name": rule.name, "path": str(rule.path), "score": score}
            for score, rule in by_text[:text_slots]
        ]

        matched_skills: list[dict[str, Any]] = []
        skills = self.list_skills()
        if skill_name.strip():
            alvo = skill_name.strip().lower()
            for skill in skills:
                if skill.name.lower() == alvo:
                    matched_skills.append(
                        {
                            "name": skill.name,
                            "path": str(skill.path),
                            "description": skill.description,
                            "content": self._rewrite_playbook_paths(skill.body),
                        }
                    )
                    break
        elif tokens:
            scored_skills: list[tuple[int, SkillEntry]] = []
            for skill in skills:
                score = _score_text(tokens, f"{skill.name} {skill.description}")
                score += _score_text(tokens, skill.name)
                if skill.name.lower() in _normalize(query):
                    score += 6
                if score > 0:
                    scored_skills.append((score, skill))
            scored_skills.sort(key=lambda item: (-item[0], item[1].name))
            for score, skill in scored_skills[:max_skills]:
                matched_skills.append(
                    {
                        "name": skill.name,
                        "path": str(skill.path),
                        "description": skill.description,
                        "score": score,
                    }
                )

        return {
            "rules": matched_rules,
            "glob_matched_names": glob_matched_names,
            "skills": matched_skills,
            "available_rule_names": [r.name for r in self.list_rules()],
            "available_skill_names": [s.name for s in skills],
        }

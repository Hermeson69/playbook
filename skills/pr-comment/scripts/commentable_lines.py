#!/usr/bin/env python3
"""List the lines of a pull request diff that can carry an inline comment.

GitHub rejects a review comment whose anchor is not part of the diff with a
422, and the error body does not say which line was wrong. Running this first
turns that failure into a check: every anchor the review wants is either in
this output or it cannot be posted.

Usage:
    commentable_lines.py <owner/repo> <pr_number> [path_substring]

Output is one ``path:line:side`` per line, plus a trailing summary on stderr.
``RIGHT`` anchors a line as it exists after the change (the common case),
``LEFT`` anchors a line the diff deleted.
"""

import re
import subprocess
import sys

HUNK = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
_C_ESCAPES = {
    "a": b"\a",
    "b": b"\b",
    "t": b"\t",
    "n": b"\n",
    "v": b"\v",
    "f": b"\f",
    "r": b"\r",
    '"': b'"',
    "\\": b"\\",
}


def _parse_diff_path(raw: str, prefix: str) -> str:
    """Decode a ``--- `` or ``+++ `` diff header path and strip ``prefix``.

    Git appends a trailing tab to paths containing spaces and wraps paths
    with non-ASCII bytes or escapes in double quotes using C-style octal and
    backslash escapes.

    Args:
        raw (str): The path portion after ``--- `` or ``+++ ``.
        prefix (str): Expected prefix such as ``"a/"`` or ``"b/"``.

    Returns:
        str: The unquoted path without ``prefix``, or ``""`` when ``prefix``
        is absent (such as ``/dev/null``).
    """
    spec = raw.rstrip("\t")
    if len(spec) >= 2 and spec.startswith('"') and spec.endswith('"'):
        inner = spec[1:-1]
        buf = bytearray()
        i = 0
        while i < len(inner):
            ch = inner[i]
            if ch != "\\" or i + 1 >= len(inner):
                buf.extend(ch.encode("utf-8"))
                i += 1
                continue
            nxt = inner[i + 1]
            if nxt in _C_ESCAPES:
                buf.extend(_C_ESCAPES[nxt])
                i += 2
            elif i + 3 < len(inner) and all("0" <= c <= "7" for c in inner[i + 1 : i + 4]):
                buf.append(int(inner[i + 1 : i + 4], 8))
                i += 4
            else:
                buf.extend(nxt.encode("utf-8"))
                i += 2
        spec = bytes(buf).decode("utf-8", errors="surrogateescape")
    return spec[len(prefix) :] if spec.startswith(prefix) else ""


def diff_of(repo: str, pr: str) -> str:
    """Return the unified diff of a pull request.

    Args:
        repo (str): The ``owner/repo`` slug.
        pr (str): The pull request number.

    Returns:
        str: The raw unified diff.

    Raises:
        SystemExit: When the ``gh`` call fails.
    """
    result = subprocess.run(
        ["gh", "pr", "diff", pr, "--repo", repo],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.exit(f"gh pr diff failed: {result.stderr.strip()}")
    return result.stdout


def anchors(diff: str) -> list[tuple[str, int, str]]:
    """Extract every commentable anchor from a unified diff.

    The hunk header says how many lines the hunk has, so a removed ``-- x``
    (``--- x`` in the diff) is not mistaken for a file header.

    Args:
        diff (str): The raw unified diff.

    Returns:
        list[tuple[str, int, str]]: ``(path, line, side)`` triples.
    """
    found: list[tuple[str, int, str]] = []
    old_path = new_path = ""
    old_line = new_line = 0
    old_left = new_left = 0

    for raw in diff.splitlines():
        if old_left > 0 or new_left > 0:
            if raw.startswith("+"):
                found.append((new_path, new_line, "RIGHT"))
                new_line += 1
                new_left -= 1
            elif raw.startswith("-"):
                found.append((old_path, old_line, "LEFT"))
                old_line += 1
                old_left -= 1
            elif not raw.startswith("\\"):
                found.append((new_path, new_line, "RIGHT"))
                old_line += 1
                new_line += 1
                old_left -= 1
                new_left -= 1
        elif raw.startswith("--- "):
            old_path = _parse_diff_path(raw[4:], "a/")
        elif raw.startswith("+++ "):
            new_path = _parse_diff_path(raw[4:], "b/")
        elif match := HUNK.match(raw):
            old_line, new_line = int(match[1]), int(match[3])
            old_left = int(match[2] or 1)
            new_left = int(match[4] or 1)

    return found


def main() -> None:
    """Print the commentable anchors, optionally filtered by path."""
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    repo, pr = sys.argv[1], sys.argv[2]
    needle = sys.argv[3] if len(sys.argv) > 3 else ""

    rows = [a for a in anchors(diff_of(repo, pr)) if needle in a[0]]
    for path, line, side in rows:
        print(f"{path}:{line}:{side}")
    print(f"{len(rows)} anchors", file=sys.stderr)


if __name__ == "__main__":
    main()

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

import subprocess
import sys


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

    Args:
        diff (str): The raw unified diff.

    Returns:
        list[tuple[str, int, str]]: ``(path, line, side)`` triples.
    """
    found: list[tuple[str, int, str]] = []
    old_path = new_path = ""
    old_line = new_line = 0

    for raw in diff.splitlines():
        if raw.startswith("diff --git"):
            old_path = new_path = ""
            continue
        if raw.startswith("--- "):
            old_path = raw[6:] if raw.startswith("--- a/") else ""
            continue
        if raw.startswith("+++ "):
            new_path = raw[6:] if raw.startswith("+++ b/") else ""
            continue
        if raw.startswith("@@"):
            header = raw.split("@@")[1].strip()
            old_part, new_part = header.split(" ")
            old_line = int(old_part[1:].split(",")[0])
            new_line = int(new_part[1:].split(",")[0])
            continue
        if not old_path and not new_path:
            continue
        if raw.startswith("+"):
            if new_path:
                found.append((new_path, new_line, "RIGHT"))
            new_line += 1
        elif raw.startswith("-"):
            if old_path:
                found.append((old_path, old_line, "LEFT"))
            old_line += 1
        elif raw.startswith(" "):
            if new_path:
                found.append((new_path, new_line, "RIGHT"))
            old_line += 1
            new_line += 1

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

#!/usr/bin/env python3
"""Check public Markdown against Git and manuscript HTML against staged files.

The Markdown check skips code examples and requires destinations to be present
and tracked. Rendered links resolve from their pages under output/web/.

Anchor-only targets (``#section``) need no file, and fragment suffixes
(``other.md#section``) are checked for the file only — heading anchors are not
resolved here. Absolute URLs are out of scope; the scholarship and course-material
validators own external locators.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.docs_links import tracked_link_exists, web_link_issues

# Public Markdown includes generated docs/todo/ pages. The web bundle is checked
# separately at its published depth.
SCAN_ROOTS = (
    "docs",
    "scripts",
    "src",
    "tests",
    "data",
    "gnn",
    "vendor",
    ".github",
)
SCAN_FILES = (
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "DESIGN.md",
    "ISA.md",
    "THIRD_PARTY_NOTICES.md",
    "TODO.md",
    "vendor/README.md",
)
SKIP_DIR_NAMES = {".git", ".venv", "__pycache__", "node_modules"}

FENCE_RE = re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
REFERENCE_DEF_RE = re.compile(r"^\[[^\]\n]+\]:\s*(\S+)", re.MULTILINE)


def _markdown_files(root: Path) -> list[Path]:
    files: set[Path] = set()
    for name in SCAN_FILES:
        path = root / name
        if path.is_file():
            files.add(path)
    for entry in SCAN_ROOTS:
        base = root / entry
        if not base.exists():
            continue
        for path in base.rglob("*.md"):
            if SKIP_DIR_NAMES & set(path.parts):
                continue
            files.add(path)
    return sorted(files)


def _targets(text: str) -> list[str]:
    stripped = FENCE_RE.sub("", text)
    stripped = INLINE_CODE_RE.sub("", stripped)
    found = LINK_RE.findall(stripped) + REFERENCE_DEF_RE.findall(stripped)
    return found


def _is_out_of_scope(target: str) -> bool:
    if not target or target.startswith("#"):
        return True
    lowered = target.lower()
    if lowered.startswith(("http://", "https://", "mailto:", "tel:", "ftp://")):
        return True
    # Template placeholders and shell-substituted paths are not links.
    return "{{" in target or "$" in target or target.startswith("<")


def _tracked_paths(root: Path) -> set[Path]:
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    files = {Path(os.fsdecode(name)) for name in names.split(b"\0") if name}
    return files | {parent for path in files for parent in path.parents}


def markdown_link_issues(root: Path) -> list[str]:
    tracked = _tracked_paths(root)
    issues: list[str] = []
    for path in _markdown_files(root):
        for target in _targets(path.read_text(encoding="utf-8")):
            if _is_out_of_scope(target):
                continue
            if not tracked_link_exists(root, path, target, tracked):
                issues.append(
                    f"{path.relative_to(root)}: missing or untracked link -> {target}"
                )
    return sorted(set(issues))


def check() -> list[str]:
    return markdown_link_issues(ROOT) + web_link_issues(ROOT)


def main() -> int:
    issues = check()
    if issues:
        for issue in issues:
            print(issue, file=sys.stderr)
        print(f"\n{len(issues)} documentation link issue(s)", file=sys.stderr)
        return 1
    print(
        f"checked {len(_markdown_files(ROOT))} Markdown files and staged manuscript web links"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

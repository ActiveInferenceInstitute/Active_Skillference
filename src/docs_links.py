"""Local file links in public documentation and the deposited manuscript."""

import os
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


def _destination(root: Path, page: Path, path: str) -> Path:
    base = root if path.startswith("/") else page.parent
    return base / path.lstrip("/")


def tracked_link_exists(root: Path, page: Path, link: str, tracked: set[Path]) -> bool:
    """Check the public path, including directories containing tracked files."""
    target = _destination(root, page, link.split("#", 1)[0])
    return target.exists() and Path(os.path.relpath(target, root)) in tracked


def stage_web_bibliography(root: Path) -> bool:
    """Keep the relative BibTeX link intact in both web editions."""
    source = root / "docs" / "manuscript" / "references.bib"
    target = root / "output" / "web" / source.name
    content = source.read_bytes()
    if target.is_symlink():
        raise OSError(f"expected a regular bibliography file at {target}")
    if target.is_file() and target.read_bytes() == content:
        return False
    target.write_bytes(content)
    return True


class _PageLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.targets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name in {"href", "src"} and value:
                self.targets.append(value)


def web_link_issues(root: Path) -> list[str]:
    """Resolve file links from the published pages, independently of source paths."""
    web = root / "output" / "web"
    issues = []
    for name in ("index.html", "manuscript__99_references.html"):
        if not (web / name).is_file():
            issues.append(f"missing web page: output/web/{name}")
    for page in sorted(web.glob("*.html")):
        links = _PageLinks()
        links.feed(page.read_text(encoding="utf-8"))
        links.close()
        for link in links.targets:
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path:
                continue
            target = _destination(root, page, unquote(url.path)).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                issues.append(
                    f"{page.relative_to(root)}: unresolved web link -> {link}"
                )

    source = root / "docs" / "manuscript" / "references.bib"
    companion = web / source.name
    if not companion.is_file() or companion.is_symlink():
        issues.append("missing regular file: output/web/references.bib")
    elif not source.is_file() or companion.read_bytes() != source.read_bytes():
        issues.append(
            "output/web/references.bib differs from docs/manuscript/references.bib"
        )
    return issues

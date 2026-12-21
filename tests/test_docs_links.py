"""Public authoring links and staged manuscript links have different roots."""

import subprocess
from pathlib import Path

import pytest

from scripts.check_docs_links import markdown_link_issues
from src.docs_links import stage_web_bibliography, web_link_issues

ROOT = Path(__file__).resolve().parents[1]


def test_shipped_web_pages_link_the_authored_bibliography() -> None:
    manuscript = ROOT / "docs" / "manuscript"
    web = ROOT / "output" / "web"
    assert "](references.bib)" in (manuscript / "99_references.md").read_text()
    for name in ("index.html", "manuscript__99_references.html"):
        assert 'href="references.bib"' in (web / name).read_text()
    assert web_link_issues(ROOT) == []
    assert (web / "references.bib").read_bytes() == (
        manuscript / "references.bib"
    ).read_bytes()


def test_public_link_requires_a_tracked_target(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    docs = tmp_path / "docs"
    docs.mkdir()
    (tmp_path / "README.md").write_text("[Guide](docs/) [Data](local.json)")
    (docs / "guide.md").write_text("[Home](../README.md#section)")
    (tmp_path / "local.json").write_text("{}")
    subprocess.run(["git", "add", "README.md", "docs"], cwd=tmp_path, check=True)
    assert markdown_link_issues(tmp_path) == [
        "README.md: missing or untracked link -> local.json"
    ]
    subprocess.run(["git", "add", "local.json"], cwd=tmp_path, check=True)
    assert markdown_link_issues(tmp_path) == []
    (tmp_path / "local.json").unlink()
    assert markdown_link_issues(tmp_path)


def test_web_links_use_the_staged_directory_and_detect_stale_bytes(
    tmp_path: Path,
) -> None:
    source = tmp_path / "docs" / "manuscript" / "references.bib"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"@book{example, title={Example}}\r\n")
    web = tmp_path / "output" / "web"
    web.mkdir(parents=True)
    pages = ("index.html", "manuscript__99_references.html")
    html = '<a href="references.bib">BibTeX</a><a href="#top">Top</a>'
    for name in pages:
        (web / name).write_text(html)

    # An authored file exists, but neither published page can reach it yet.
    issues = web_link_issues(tmp_path)
    for name in pages:
        assert f"output/web/{name}: unresolved web link -> references.bib" in issues
    assert stage_web_bibliography(tmp_path)
    assert not stage_web_bibliography(tmp_path)
    assert web_link_issues(tmp_path) == []
    source.write_bytes(b"@book{new, title={New edition}}\n")
    assert any("differs" in issue for issue in web_link_issues(tmp_path))
    stage_web_bibliography(tmp_path)
    assert web_link_issues(tmp_path) == []
    assert all((web / name).read_text() == html for name in pages)

    (web / "index.html").write_text(html + '<img src="../figures/plot.png?v=1">')
    assert web_link_issues(tmp_path) == [
        "output/web/index.html: unresolved web link -> ../figures/plot.png?v=1"
    ]
    (web / "manuscript__99_references.html").unlink()
    assert any("missing web page" in issue for issue in web_link_issues(tmp_path))


def test_web_bibliography_must_be_a_standalone_file(tmp_path: Path) -> None:
    source = tmp_path / "docs" / "manuscript" / "references.bib"
    source.parent.mkdir(parents=True)
    source.write_text("source")
    web = tmp_path / "output" / "web"
    web.mkdir(parents=True)
    (web / "references.bib").symlink_to(source)
    with pytest.raises(OSError, match="regular bibliography file"):
        stage_web_bibliography(tmp_path)
    assert "missing regular file: output/web/references.bib" in web_link_issues(
        tmp_path
    )

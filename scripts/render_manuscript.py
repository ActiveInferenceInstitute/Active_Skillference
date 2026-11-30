#!/usr/bin/env python3
"""Render the manuscript to PDF with the repository's own toolchain.

This is the project's authoritative render path. It hydrates the authored sections
through ``scripts/z_generate_manuscript_variables.py`` (so every ``{{claim:NAME}}``
and count token comes from ``manuscript_variables.json``, never from prose),
assembles the hydrated sections in lexicographic order with page breaks and a
generated title page, and then runs the standard LaTeX citation cycle:

    pandoc --natbib → xelatex → bibtex → xelatex → xelatex

``docs/manuscript/config.yaml`` supplies metadata (title, subtitle, authors, DOI,
keywords), ``docs/manuscript/preamble.md`` supplies the LaTeX packages, and
``docs/manuscript/references.bib`` supplies the bibliography. ``pandoc-crossref``
resolves the manuscript's ``[@fig:label]`` / ``[@sec:label]`` references, which
the preamble's ``cleveref`` prints.

Output: ``output/pdf/Active_Skillference_combined.pdf``.

Everything intermediate (the combined Markdown, the ``.tex``, ``.aux``, ``.log``,
``.bbl``, the bibliography copy, and the first two PDF passes) stays in a scratch
directory directly under ``output/``. The scratch directory shares the
source and hydrated manuscripts’ depth, so links to ``../../output/figures/``
resolve during typesetting.

Requires ``pandoc``, ``pandoc-crossref`` built for the same Pandoc major version,
``xelatex``, and ``bibtex`` on ``PATH``. A missing tool is named and the run stops;
no partial PDF is written.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "docs" / "manuscript"
OUTPUT_MANUSCRIPT = ROOT / "output" / "manuscript"
OUTPUT_PDF = ROOT / "output" / "pdf"
# Log lines that mean the PDF would ship with broken references or citations. A LaTeX
# "Font Warning: ... undefined" line must not be read as a broken reference, so a match
# needs both the subject ("Citation"/"Reference") and the word "undefined".
BROKEN_LOG_SUBJECTS = ("Citation", "Reference")


sys.path.insert(0, str(ROOT))

from src.manuscript.pdf_receipt import (
    PDF_NAME,
    add_pdf_assets,
    capture_pdf_inputs,
    hydrated_section_files,
    latex_asset_paths,
    validate_pdf_inputs,
    write_pdf_receipt,
)


def _require(tool: str) -> str:
    found = shutil.which(tool)
    if found is None:
        raise SystemExit(
            f"{tool} is required to render the manuscript and is not on PATH; "
            "install it (pandoc 3.x, pandoc-crossref for that Pandoc version, and a "
            "TeX Live with xelatex and bibtex) and re-run"
        )
    return found


def _hydrate(skip_kernels: bool) -> None:
    command = [
        sys.executable,
        str(ROOT / "scripts" / "z_generate_manuscript_variables.py"),
    ]
    if skip_kernels:
        command.append("--skip-kernels")
    subprocess.run(command, cwd=ROOT, check=True)


def _latex_preamble() -> str:
    """Return the ```latex fenced block from docs/manuscript/preamble.md."""
    text = (MANUSCRIPT / "preamble.md").read_text(encoding="utf-8")
    marker = "```latex"
    start = text.find(marker)
    if start == -1:
        raise SystemExit("docs/manuscript/preamble.md has no ```latex block")
    start = text.find("\n", start) + 1
    end = text.find("```", start)
    if end == -1:
        raise SystemExit(
            "docs/manuscript/preamble.md has an unterminated ```latex block"
        )
    return text[start:end]


def _config() -> dict[str, object]:
    import yaml  # type: ignore[import-untyped]

    payload = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise SystemExit("docs/manuscript/config.yaml did not parse as a mapping")
    return payload


def _latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


def _titlepage(config: dict[str, object]) -> str:
    """Return the raw-LaTeX title page built from docs/manuscript/config.yaml."""
    paper = config.get("paper") or {}
    book = config.get("book") or {}
    publication = config.get("publication") or {}
    authors = config.get("authors") or []
    paper = paper if isinstance(paper, dict) else {}
    book = book if isinstance(book, dict) else {}
    publication = publication if isinstance(publication, dict) else {}
    cover = (book.get("cover") or {}) if isinstance(book.get("cover"), dict) else {}
    title = str(paper.get("title") or book.get("title") or "")
    subtitle = str(paper.get("subtitle") or book.get("subtitle") or "")
    version = str(paper.get("version") or book.get("edition") or "")
    metadata_lines = [r"{\Huge\bfseries " + _latex_escape(title) + r"\par}"]
    if subtitle:
        metadata_lines.append(
            r"\vspace{0.6em}{\Large\itshape " + _latex_escape(subtitle) + r"\par}"
        )
    for author in authors if isinstance(authors, list) else []:
        if not isinstance(author, dict):
            continue
        name = _latex_escape(str(author.get("name", "")))
        affiliation = _latex_escape(str(author.get("affiliation", "")))
        orcid = _latex_escape(str(author.get("orcid", "")))
        metadata_lines.append(r"\vspace{1.2em}{\large " + name + r"\par}")
        if affiliation:
            metadata_lines.append(r"{\normalsize " + affiliation + r"\par}")
        if orcid:
            metadata_lines.append(r"{\footnotesize ORCID " + orcid + r"\par}")
    doi = str(publication.get("doi", ""))
    if doi:
        metadata_lines.append(
            r"\vspace{1em}{\normalsize \texttt{" + _latex_escape(doi) + r"}\par}"
        )
    if version:
        metadata_lines.append(
            r"{\normalsize version " + _latex_escape(version) + r"\par}"
        )
    lines = ["```{=latex}", r"\begin{titlepage}", r"\centering"]
    image_name = cover.get("image")
    if isinstance(image_name, str) and image_name:
        image = (OUTPUT_MANUSCRIPT / image_name).resolve()
        if not image.is_file():
            raise SystemExit(
                "book.cover.image does not resolve to a file: "
                f"{image_name} (resolved from {OUTPUT_MANUSCRIPT})"
            )
        lines += [
            # Measure the wrapped metadata at its final width before sizing the cover.
            r"\newsavebox{\skillferenceCoverMetadata}",
            r"\begin{lrbox}{\skillferenceCoverMetadata}",
            r"\begin{minipage}{\textwidth}\centering",
            *metadata_lines,
            r"\end{minipage}",
            r"\end{lrbox}",
            r"\newlength{\skillferenceCoverImageHeight}",
            (
                r"\setlength{\skillferenceCoverImageHeight}{\dimexpr"
                r"\textheight-\ht\skillferenceCoverMetadata"
                r"-\dp\skillferenceCoverMetadata-2\baselineskip\relax}"
            ),
            r"\ifdim\skillferenceCoverImageHeight>0.72\textheight",
            r"\setlength{\skillferenceCoverImageHeight}{0.72\textheight}",
            r"\fi",
            r"\ifdim\skillferenceCoverImageHeight<1pt",
            (
                r"\PackageError{active-skillference}{Cover metadata leaves no space for the image}"
                r"{Reduce the cover metadata to fit on the title page.}"
            ),
            r"\fi",
            r"\noindent\includegraphics[width=\textwidth,height=\skillferenceCoverImageHeight,keepaspectratio]{"
            + image.as_posix()
            + r"}\par",
            r"\vfill",
            r"\noindent\usebox{\skillferenceCoverMetadata}\par",
        ]
    else:
        lines += metadata_lines
    lines += [r"\end{titlepage}", "```", ""]
    return "\n".join(lines)


def _page_two_visual(config: dict[str, object]) -> str:
    front = config.get("front_matter")
    if not isinstance(front, dict) or "page_two_visual" not in front:
        return ""
    visual = front["page_two_visual"]
    if not isinstance(visual, dict):
        raise SystemExit("front_matter.page_two_visual must be a mapping")
    image_name, title, caption = (
        visual.get(key) for key in ("image", "title", "caption")
    )
    if not all(
        isinstance(value, str) and value.strip()
        for value in (image_name, title, caption)
    ):
        raise SystemExit(
            "front_matter.page_two_visual requires image, title and caption"
        )
    image = (OUTPUT_MANUSCRIPT / str(image_name)).resolve()
    if not image.is_file():
        raise SystemExit(
            f"front_matter.page_two_visual.image does not resolve to a file: {image}"
        )
    return "\n".join(
        [
            "```{=latex}",
            r"\thispagestyle{empty}",
            r"\begin{center}",
            r"{\Large\bfseries " + _latex_escape(str(title)) + r"\par}",
            r"\vspace{0.6em}",
            r"\includegraphics[width=\textwidth,height=0.75\textheight,keepaspectratio]{"
            + image.as_posix()
            + "}",
            r"\par\vspace{0.6em}",
            _latex_escape(str(caption)),
            r"\end{center}",
            r"\clearpage",
            "```",
            "",
        ]
    )


def _section_files() -> list[Path]:
    return hydrated_section_files(OUTPUT_MANUSCRIPT)


def _assemble(config: dict[str, object], destination: Path) -> list[Path]:
    sections = _section_files()
    if not sections:
        raise SystemExit(
            f"no hydrated sections in {OUTPUT_MANUSCRIPT}; run "
            "`uv run python scripts/z_generate_manuscript_variables.py`"
        )
    parts = [
        _titlepage(config),
        _page_two_visual(config),
        "```{=latex}\n\\setcounter{tocdepth}{2}\n\\tableofcontents\n\\clearpage\n```\n",
    ]
    for index, path in enumerate(sections):
        if index:
            parts.append("```{=latex}\n\\newpage\n```\n")
        parts.append(path.read_text(encoding="utf-8").rstrip() + "\n")
    destination.write_text("\n".join(parts), encoding="utf-8")
    return sections


def _metadata(config: dict[str, object]) -> list[str]:
    paper = config.get("paper") or {}
    book = config.get("book") or {}
    metadata = config.get("metadata") or {}
    paper = paper if isinstance(paper, dict) else {}
    book = book if isinstance(book, dict) else {}
    metadata = metadata if isinstance(metadata, dict) else {}
    title = str(paper.get("title") or book.get("title") or "")
    subtitle = str(paper.get("subtitle") or book.get("subtitle") or "")
    language = str(metadata.get("language") or "en")
    keywords = config.get("keywords") or []
    args = ["--metadata", f"title={title}", "--metadata", f"lang={language}"]
    if subtitle:
        args += ["--metadata", f"subtitle={subtitle}"]
    if keywords:
        args += ["--metadata", "keywords=" + ", ".join(str(word) for word in keywords)]
    return args


def _run(command: list[str], *, cwd: Path, what: str) -> None:
    result = subprocess.run(
        command,
        check=False,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode != 0:
        tail = "\n".join((result.stdout or "").splitlines()[-25:])
        raise SystemExit(f"{what} failed (exit {result.returncode}):\n{tail}")


def _check_log(log: Path) -> None:
    if not log.is_file():
        raise SystemExit(f"no LaTeX log at {log}; the render did not run")
    text = log.read_text(encoding="utf-8", errors="replace")
    broken = [
        line
        for line in text.splitlines()
        if "undefined" in line
        and any(subject in line for subject in BROKEN_LOG_SUBJECTS)
    ]
    if broken:
        raise SystemExit(
            "the rendered PDF would carry unresolved references or citations:\n"
            + "\n".join(broken[:10])
        )


def _write_pdf_receipt(target: Path, *, root: Path, inputs: dict[str, object]) -> Path:
    """Record final PDF bytes and the actual pre-render input manifest."""
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    return write_pdf_receipt(
        target,
        root=root,
        source_revision=revision,
        inputs=inputs,
    )


def _render_pdf(
    scratch: Path,
    config: dict[str, object],
    *,
    inputs: dict[str, object],
) -> Path:
    pandoc = _require("pandoc")
    crossref = _require("pandoc-crossref")
    xelatex = _require("xelatex")
    bibtex = _require("bibtex")

    preamble = scratch / "preamble.tex"
    preamble.write_text(_latex_preamble(), encoding="utf-8")
    source = scratch / "combined.md"
    sections = _assemble(config, source)
    # bibtex resolves the emitted \bibliography{references} against the build cwd.
    shutil.copy2(MANUSCRIPT / "references.bib", scratch / "references.bib")
    tex = scratch / "combined.tex"

    _run(
        [
            pandoc,
            str(source),
            "--to=latex",
            "--standalone",
            "--number-sections",
            "--filter",
            crossref,
            "--include-in-header",
            str(preamble),
            "--natbib",
            "--bibliography",
            "references.bib",
            "--metadata",
            "documentclass=article",
            *_metadata(config),
            "--variable",
            "title=",
            "-o",
            str(tex),
        ],
        cwd=scratch,
        what="pandoc",
    )
    inputs = add_pdf_assets(
        ROOT,
        inputs,
        latex_asset_paths(tex, build_directory=scratch, root=ROOT),
    )

    latex = [xelatex, "-interaction=nonstopmode", "-halt-on-error", tex.name]
    _run(latex, cwd=scratch, what="the first xelatex pass")
    _run([bibtex, "combined"], cwd=scratch, what="bibtex")
    _run(latex, cwd=scratch, what="the second xelatex pass")
    _run(latex, cwd=scratch, what="the final xelatex pass")
    _check_log(scratch / "combined.log")
    validate_pdf_inputs(ROOT, inputs)

    produced = scratch / "combined.pdf"
    if not produced.is_file() or produced.stat().st_size == 0:
        raise SystemExit(f"xelatex reported success but wrote no PDF ({produced})")
    OUTPUT_PDF.mkdir(parents=True, exist_ok=True)
    target = OUTPUT_PDF / PDF_NAME
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=OUTPUT_PDF, prefix=f".{PDF_NAME}.", delete=False
        ) as stream:
            temporary = Path(stream.name)
            with produced.open("rb") as source_stream:
                shutil.copyfileobj(source_stream, stream)
        shutil.copystat(produced, temporary)
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    _write_pdf_receipt(target, root=ROOT, inputs=inputs)
    print(f"rendered {len(sections)} sections -> {target.relative_to(ROOT)}")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-kernels",
        action="store_true",
        help="render the already-generated variables instead of re-running the kernels",
    )
    args = parser.parse_args(argv)

    _require("pandoc")
    _require("pandoc-crossref")
    _require("xelatex")
    _require("bibtex")
    _hydrate(args.skip_kernels)
    inputs = capture_pdf_inputs(ROOT, _section_files())
    config = _config()

    with tempfile.TemporaryDirectory(
        dir=OUTPUT_MANUSCRIPT.parent, prefix=".render-"
    ) as scratch:
        _render_pdf(Path(scratch), config, inputs=inputs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

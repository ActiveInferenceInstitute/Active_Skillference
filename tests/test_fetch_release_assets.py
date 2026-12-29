"""Exercise the release manifest and both digest checks using local file URLs."""

import hashlib
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/fetch_release_assets.sh"


def test_restore_verifies_cached_and_downloaded_files(tmp_path: Path) -> None:
    release = tmp_path / "release"
    release.mkdir()
    asset = release / "paper.pdf"
    content = b"fixture\n" * 150_000
    asset.write_bytes(content)
    digest = hashlib.sha256(content).hexdigest()
    destination = tmp_path / "papers/my paper.pdf"
    (tmp_path / "release-manifest.tsv").write_text(
        "asset\tbytes\tsha256\tpath\n"
        f"paper.pdf\t{len(content)}\t{digest}\tpapers/my paper.pdf\n",
        encoding="utf-8",
    )

    def restore() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "bash",
                "-c",
                'source "$1" && fetch_release_assets "$2"',
                "restore",
                str(SCRIPT),
                release.as_uri(),
            ],
            cwd=tmp_path,
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )

    fetched = restore()
    assert fetched.returncode == 0, fetched.stderr
    assert destination.read_bytes() == content

    # A verified copy is usable even when the release asset is unavailable.
    asset.unlink()
    cached = restore()
    assert cached.returncode == 0, cached.stderr
    assert not cached.stdout

    destination.write_bytes(b"previous")
    asset.write_bytes(content[:-1] + b"!")
    failed = restore()
    assert failed.returncode != 0
    assert "checksum mismatch" in failed.stderr
    assert destination.read_bytes() == b"previous"
    assert not destination.with_suffix(".pdf.part").exists()

#!/usr/bin/env bash
# fetch_release_assets.sh — download the files listed in release-manifest.tsv from the
# `archive-v1.0.0` GitHub release to their paths (gitignored on main), checking each SHA-256.
#   scripts/fetch_release_assets.sh            every file
#   scripts/fetch_release_assets.sh <pattern>  only paths matching a grep -E pattern

verify_sha256() {
  python3 - "$1" "$2" <<'PY'
import hashlib
import sys

digest = hashlib.sha256()
with open(sys.argv[1], "rb") as stream:
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
sys.exit(digest.hexdigest() != sys.argv[2].lower())
PY
}

fetch_release_assets() (
  set -euo pipefail
  local base=$1 pattern=${2:-.} asset bytes sha path
  command -v python3 >/dev/null || { echo "Python 3 is required for SHA-256 verification" >&2; exit 1; }
  tail -n +2 release-manifest.tsv | grep -E -- "$pattern" | while IFS=$'\t' read -r asset bytes sha path; do
    if [ -f "$path" ] && verify_sha256 "$path" "$sha"; then continue; fi
    mkdir -p "$(dirname "$path")"
    curl -fsSL --retry 3 -o "$path.part" "$base/$asset"
    if ! verify_sha256 "$path.part" "$sha"; then
      echo "checksum mismatch: $asset" >&2
      rm -f "$path.part"
      exit 1
    fi
    mv "$path.part" "$path"
    echo "fetched $path ($bytes bytes)"
  done
)

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
  cd "$(dirname "$0")/.." || exit 1
  base=https://github.com/ActiveInferenceInstitute/Active_Skillference/releases/download/archive-v1.0.0
  fetch_release_assets "$base" "${1:-.}"
fi

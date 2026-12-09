#!/usr/bin/env bash
# fetch_release_assets.sh — download the files listed in release-manifest.tsv from the
# `archive-v1.0.0` GitHub release to their paths (gitignored on main), checking each SHA-256.
#   scripts/fetch_release_assets.sh            every file
#   scripts/fetch_release_assets.sh <pattern>  only paths matching a grep -E pattern
set -euo pipefail
cd "$(dirname "$0")/.."
base=https://github.com/ActiveInferenceInstitute/Active_Skillference/releases/download/archive-v1.0.0
tail -n +2 release-manifest.tsv | grep -E -- "${1:-.}" | while IFS=$'\t' read -r asset bytes sha path; do
  if [ -f "$path" ] && echo "$sha  $path" | sha256sum -c --status; then continue; fi
  mkdir -p "$(dirname "$path")"
  curl -fsSL --retry 3 -o "$path.part" "$base/$asset"
  echo "$sha  $path.part" | sha256sum -c --status || { echo "checksum mismatch: $asset" >&2; rm -f "$path.part"; exit 1; }
  mv "$path.part" "$path"; echo "fetched $path ($bytes bytes)"
done

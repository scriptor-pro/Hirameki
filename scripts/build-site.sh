#!/usr/bin/env bash
# Assemble the project page into build/site: site/ + the app's fonts and
# favicon, with {{VERSION}} replaced by the VERSION file.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/build/site"
VERSION="$(tr -d '[:space:]' < "$ROOT/VERSION")"

rm -rf "$ROOT/build/site"
mkdir -p "$OUT"
cp -a "$ROOT/site/." "$OUT/"
cp -a "$ROOT/web/fonts" "$OUT/fonts"
cp -a "$ROOT/assets/icon.svg" "$OUT/favicon.svg"
cp -a "$ROOT/assets/favicon/favicon.ico" "$ROOT/assets/favicon/apple-touch-icon.png" "$OUT/"
sed -i "s/{{VERSION}}/$VERSION/g" "$OUT/index.html"

if grep -q '{{' "$OUT/index.html"; then
  echo "Unreplaced placeholder in index.html" >&2
  exit 1
fi
echo "$OUT"

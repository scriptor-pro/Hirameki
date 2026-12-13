#!/usr/bin/env bash
# Render the app icon from assets/icon.svg (and icon-small.svg for <= 24 px):
#   assets/icons/hicolor/  freedesktop icon theme tree (scalable SVG + PNGs),
#                          installed as-is under /usr/share/icons/ by the packages
#   assets/icon.png        512 px, used by the macOS build
#   assets/favicon/        favicon.ico (16/32/48) and apple-touch-icon.png for the site
# Needs: rsvg-convert, ImageMagick (magick or convert).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SVG="$ROOT/assets/icon.svg"
SMALL="$ROOT/assets/icon-small.svg"
THEME="$ROOT/assets/icons/hicolor"
IM="$(command -v magick || command -v convert)"

rm -rf "$ROOT/assets/icons/hicolor"
install -Dm644 "$SVG" "$THEME/scalable/apps/hirameki.svg"
for size in 16 22 24 32 48 64 96 128 256 512; do
  src="$SVG"
  [[ $size -le 24 ]] && src="$SMALL"
  mkdir -p "$THEME/${size}x${size}/apps"
  rsvg-convert -w "$size" -h "$size" "$src" -o "$THEME/${size}x${size}/apps/hirameki.png"
done

cp "$THEME/512x512/apps/hirameki.png" "$ROOT/assets/icon.png"

mkdir -p "$ROOT/assets/favicon"
"$IM" "$THEME/16x16/apps/hirameki.png" "$THEME/32x32/apps/hirameki.png" \
  "$THEME/48x48/apps/hirameki.png" "$ROOT/assets/favicon/favicon.ico"
rsvg-convert -w 180 -h 180 "$SVG" -o "$ROOT/assets/favicon/apple-touch-icon.png"

find "$THEME" -type f | sort

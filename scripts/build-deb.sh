#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -z "${VERSION:-}" ]]; then
  if [[ -f "$ROOT_DIR/VERSION" ]]; then
    VERSION="$(cat "$ROOT_DIR/VERSION")"
  else
    VERSION="0.1.0"
  fi
fi
ARCH="all"  # pure Python + web files, pywebview from Debian
BUILD_DIR="$ROOT_DIR/dist"
STAGE_DIR="$BUILD_DIR/hirameki_${VERSION}_${ARCH}"

rm -rf "$STAGE_DIR"
mkdir -p \
  "$STAGE_DIR/DEBIAN" \
  "$STAGE_DIR/opt/hirameki" \
  "$STAGE_DIR/usr/bin" \
  "$STAGE_DIR/usr/share/applications" \
  "$STAGE_DIR/usr/share/icons"

cp -a "$ROOT_DIR/hirameki.py" "$STAGE_DIR/opt/hirameki/"
cp -a "$ROOT_DIR/i18n.py" "$STAGE_DIR/opt/hirameki/"
cp -a "$ROOT_DIR/VERSION" "$STAGE_DIR/opt/hirameki/"
cp -a "$ROOT_DIR/web" "$STAGE_DIR/opt/hirameki/"

# pywebview comes from Debian (python3-webview, see control): no venv, no pip.
cat > "$STAGE_DIR/usr/bin/hirameki" <<'LAUNCHER'
#!/bin/sh
exec /usr/bin/python3 /opt/hirameki/hirameki.py "$@"
LAUNCHER
chmod 755 "$STAGE_DIR/usr/bin/hirameki"

sed \
  -e "s/__VERSION__/${VERSION}/" \
  -e "s/__ARCH__/${ARCH}/" \
  "$ROOT_DIR/packaging/deb/control" \
  > "$STAGE_DIR/DEBIAN/control"

if [[ -f "$ROOT_DIR/packaging/deb/postinst" ]]; then
  install -m 755 "$ROOT_DIR/packaging/deb/postinst" "$STAGE_DIR/DEBIAN/postinst"
fi

install -m 644 "$ROOT_DIR/packaging/deb/hirameki.desktop" \
  "$STAGE_DIR/usr/share/applications/hirameki.desktop"
cp -a "$ROOT_DIR/assets/icons/hicolor" "$STAGE_DIR/usr/share/icons/"

# Licence and changelog where Debian tools look for them.
install -Dm644 "$ROOT_DIR/LICENSE" "$STAGE_DIR/usr/share/doc/hirameki/copyright"
gzip -9n < "$ROOT_DIR/CHANGELOG.md" > "$STAGE_DIR/usr/share/doc/hirameki/changelog.gz"

# Installed files must belong to root with standard modes, whoever builds the
# package (CI runs as "runner", uid 1001): otherwise that uid could edit the app.
find "$STAGE_DIR" -type d -exec chmod 755 {} +
find "$STAGE_DIR/opt" "$STAGE_DIR/usr/share" -type f -exec chmod 644 {} +

mkdir -p "$BUILD_DIR"
dpkg-deb --root-owner-group --build "$STAGE_DIR" "$BUILD_DIR/hirameki_${VERSION}_${ARCH}.deb"

echo "Built: $BUILD_DIR/hirameki_${VERSION}_${ARCH}.deb"

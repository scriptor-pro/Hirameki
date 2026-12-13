#!/bin/bash
# Build AppImage for Hirameki

set -e

# Get the directory of this script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Read version
VERSION=$(cat "$PROJECT_DIR/VERSION" | tr -d '\n')

echo "Building AppImage for Hirameki v$VERSION"

# Create AppDir structure
APPDIR="$PROJECT_DIR/dist/Hirameki.AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR"

# Create directory structure
mkdir -p "$APPDIR/usr/bin"
mkdir -p "$APPDIR/usr/lib/hirameki"
mkdir -p "$APPDIR/usr/share/applications"
mkdir -p "$APPDIR/usr/share/pixmaps"

# Copy application files
cp "$PROJECT_DIR/hirameki.py" "$APPDIR/usr/lib/hirameki/"
cp "$PROJECT_DIR/i18n.py" "$APPDIR/usr/lib/hirameki/"
cp -r "$PROJECT_DIR/web" "$APPDIR/usr/lib/hirameki/"

# Install dependencies into AppDir
echo "Installing Python dependencies..."
mkdir -p "$APPDIR/usr/lib/hirameki/lib"
pip3 install --target "$APPDIR/usr/lib/hirameki/lib" pywebview --quiet

# Copy icon
cp "$PROJECT_DIR/assets/icon.png" "$APPDIR/usr/share/pixmaps/hirameki.png"
cp "$PROJECT_DIR/assets/icon.png" "$APPDIR/hirameki.png"

# Create launcher script
cat > "$APPDIR/usr/bin/hirameki" << 'EOF'
#!/bin/bash
# Hirameki AppImage launcher

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$SCRIPT_DIR")/lib/hirameki"

# Set PYTHONPATH to include our app directory and bundled libs
export PYTHONPATH="$APP_DIR:$APP_DIR/lib:$PYTHONPATH"

# Change to app directory and run
cd "$APP_DIR"
exec python3 hirameki.py "$@"
EOF
chmod +x "$APPDIR/usr/bin/hirameki"

# Create AppRun
cat > "$APPDIR/AppRun" << 'EOF'
#!/bin/bash
# AppImage entry point for Hirameki

# Get the directory where this AppImage is mounted
APPDIR="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"

# Set up environment
export PATH="$APPDIR/usr/bin:$PATH"
export PYTHONPATH="$APPDIR/usr/lib/hirameki:$APPDIR/usr/lib/hirameki/lib:$PYTHONPATH"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not found"
    echo "Please install Python 3 to use Hirameki"
    exit 1
fi

# Run the application
cd "$APPDIR/usr/lib/hirameki"
exec python3 hirameki.py "$@"
EOF
chmod +x "$APPDIR/AppRun"

# Create desktop file
cat > "$APPDIR/hirameki.desktop" << EOF
[Desktop Entry]
Type=Application
Name=Hirameki
Comment=Capture a single idea locally
Exec=hirameki
Icon=hirameki
Terminal=false
Categories=Utility;Office;
StartupWMClass=Hirameki
EOF

# Copy desktop file to applications directory
cp "$APPDIR/hirameki.desktop" "$APPDIR/usr/share/applications/"

# Download appimagetool if not available
if [ ! -f "/tmp/appimagetool" ]; then
    echo "Downloading AppImage tools..."
    wget -q https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage -O /tmp/appimagetool
    chmod +x /tmp/appimagetool
fi

# Build the AppImage
echo "Building AppImage..."
OUTPUT_DIR="$PROJECT_DIR/dist"
cd "$OUTPUT_DIR"

# Create AppImage
ARCH=x86_64 /tmp/appimagetool Hirameki.AppDir "hirameki-${VERSION}-x86_64.AppImage"

echo "AppImage built successfully: $OUTPUT_DIR/hirameki-${VERSION}-x86_64.AppImage"
echo ""
echo "You can now run: ./dist/hirameki-${VERSION}-x86_64.AppImage"
echo ""
echo "Note: This AppImage requires:"
echo "- Python 3.10+"
echo "- pywebview package"
echo "- GTK3 and WebKit2 system libraries"
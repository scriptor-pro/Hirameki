# Hirameki

**Version:** see `VERSION` | **Releases:** see GitHub Releases

Hirameki is a tiny desktop app to capture a single idea and store it locally as plain text.

**Available in English and French** | **Universal keyboard shortcuts** | **Cross-platform**

## 📥 Download

Download installers/packages from GitHub Releases:

- https://github.com/scriptor-pro/Hirameki/releases/latest

Local builds (from source):

- Arch Linux (PKGBUILD): `bash scripts/build-arch.sh`
- Debian/Ubuntu (.deb): `bash scripts/build-deb.sh`
- AppImage: `bash scripts/build-appimage.sh`
- RPM: `bash scripts/build-rpm.sh`

RPM build prerequisites:

- Debian/Ubuntu/MX:
  - `sudo apt install -y rpm python3 python3-venv python3-pip`
- Fedora/RHEL:
  - `sudo dnf install -y rpm-build rpmdevtools python3 python3-pip`
- Arch:
  - `sudo pacman -S --needed rpm-tools python python-pip`

Docs:

- `QUICKSTART.md`
- `docs/README.md`

**System Requirements:**
- .deb: Debian 13+, Ubuntu 24.04+ (uses Debian's python3-webview); .rpm: Fedora with webkit2gtk4.1
- Python 3.10+, GTK3, WebKitGTK (WebKit2 4.1)

## 🚀 Quick Start

**1. Install:**
```bash
sudo apt install ./hirameki_<version>_all.deb
```

**2. Set up keyboard shortcut (optional):**
```bash
bash scripts/setup-keyboard-shortcut.sh
```

**3. Launch:** Press **Super+M** or search for "Hirameki" in your app launcher!

**Complete guide:** [QUICKSTART.md](QUICKSTART.md) | [Full documentation](docs/README.md) | [Installation Guide](docs/INSTALLATION_GUIDE.md)

---

## 🌟 Highlights

- 🌍 **Bilingual** - Full English and French support with automatic detection
- ⌨️ **Quick Launch** - Press Super+M from anywhere (auto-configurable)
- 🚀 **Simple** - One text field, save, view list, delete
- 🔒 **Private** - Everything stored locally as plain text
- 🖥️ **Cross-Platform** - Linux (7+ DEs) and Windows support

## What it does

- One text field (up to 5000 characters)
- Save the idea to a local file
- View the full list of ideas (newest first)
- Delete ideas with a confirmation
- Available in English and French
- Window title displays current version
- Keyboard shortcut (Super+M) for instant access

No editing, no search, no metadata, no sync.

## Tech

- Python + pywebview (GTK on Linux)
- Embedded HTML/CSS/JS (no frontend framework)
- Storage: UTF-8 plain text with `---` separators

## Requirements for running from source (Debian 13 / Ubuntu 24.04)

System packages:

```bash
sudo apt update
sudo apt install -y python3-webview python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1
```

## Linux compatibility

Hirameki targets Linux distributions that provide GTK3 + WebKit2 + Python 3.

Known compatible families:

- Debian 13+ and derivatives (Ubuntu 24.04+, Linux Mint 22+)
- Fedora 36+
- Arch / Manjaro

Package hints:

Debian / Ubuntu / Mint / MX:

```bash
sudo apt install -y python3-venv python3-pip python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.0
```

Note: on Debian/MX, use the system Python 3.11 for the venv if your default `python3` points to a newer version:

```bash
/usr/bin/python3.11 -m venv --system-site-packages .venv
```

Fedora:

```bash
sudo dnf install -y python3 python3-pip python3-gobject gtk3 webkit2gtk4.0
```

Arch / Manjaro:

```bash
sudo pacman -S python python-pip python-gobject gtk3 webkit2gtk
```

## Windows (installer)

Prerequisites on Windows:

- Python 3.10+ installed and on PATH
- WebView2 Runtime installed (usually preinstalled on Windows 11)
- Inno Setup installed (so `iscc.exe` is on PATH)

Build the installer from PowerShell:

```powershell
cd C:\path\to\hirameki
.\scripts\build-windows-installer.ps1
```

Output:

```
dist\hirameki-<version>-setup.exe
```

## macOS (.app)

Prerequisites on macOS:

- Python 3.10+ installed (python3)
- Xcode Command Line Tools (for `iconutil` and `sips`)

Build the .app from Terminal:

```bash
cd /path/to/hirameki
bash scripts/build-macos-app.sh
```

Output:

```
dist/Hirameki.app
```

## Versioning

The version is stored in the `VERSION` file at the project root. Set the `VERSION` environment variable to override it for a single build.

## Install

```bash
cd /path/to/hirameki
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
pip install -r requirements.txt
```

If your system `python3` is not Debian's 3.11, use it explicitly:

```bash
/usr/bin/python3.11 -m venv --system-site-packages .venv
```

## Run

```bash
cd /path/to/hirameki
. .venv/bin/activate
python3 hirameki.py
```

**Language options:**
- Auto-detect from system: `python3 hirameki.py` (default)
- Force English: `HIRAMEKI_LANG=en python3 hirameki.py`
- Force French: `HIRAMEKI_LANG=fr python3 hirameki.py`

See [Localization Guide](docs/LOCALIZATION.md) for more details.

## Desktop integration

To add Hirameki to your app launcher:

```bash
mkdir -p ~/.local/share/applications
cp hirameki.desktop ~/.local/share/applications/
```

## Keyboard shortcut (Linux)

**Quick setup (30 seconds):**

Run the setup script to automatically configure **Super+M** as the keyboard shortcut:

```bash
cd /path/to/hirameki
bash scripts/setup-keyboard-shortcut.sh
```

The script auto-detects your desktop environment and configures the shortcut automatically.

**Supported desktop environments:**
- XFCE
- GNOME / Unity / Budgie
- Cinnamon
- MATE
- KDE Plasma
- i3 / Sway
- LXDE / LXQt (Openbox-based)

**📚 Documentation:**

- **[Keyboard Shortcuts Guide](docs/KEYBOARD_SHORTCUTS.md)** - Complete guide with troubleshooting and manual setup instructions
- **[Quick Reference](docs/QUICK_REFERENCE.md)** - One-page cheat sheet

**Manual setup:**

If the automatic setup doesn't work, see the [manual configuration section](docs/KEYBOARD_SHORTCUTS.md#manual-configuration) in the guide.

## Data format

Ideas are stored in:

- Linux: `~/.local/share/hirameki/ideas.txt` (or `$XDG_DATA_HOME/hirameki/ideas.txt`)
- macOS: `~/Library/Application Support/hirameki/ideas.txt`
- Windows: `%APPDATA%\\hirameki\\ideas.txt`

using plain text blocks separated by a line containing:

```
---
```

Example:

```
First idea text
---
Second idea text
```

The 300-character preview is only visual. The full text is stored.

To override the storage location, set `HIRAMEKI_DATA_DIR` before launch.

## Project structure

- `hirameki.py` - Python entrypoint and storage logic
- `web/index.html` - UI markup
- `web/style.css` - UI styles
- `web/app.js` - UI logic
- `data/ideas.txt` - local data file

## License

MIT

The bundled typefaces B612 (© The B612 Project Authors), Literata (© The Literata
Project Authors) and Noto Serif JP (© Adobe) are licensed under the SIL Open Font
License 1.1, subset and with a narrow no-break space added to Literata — see
`web/fonts/LICENSE.txt`.

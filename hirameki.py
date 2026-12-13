import os
import sys
from pathlib import Path

import webview

from i18n import detect_language, get_translations

BASE_DIR = Path(__file__).resolve().parent
RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", BASE_DIR))
APP_ID = "hirameki"


def _resource_path(*parts: str) -> Path:
    """Return a path to a bundled resource (PyInstaller-friendly)."""
    rel = Path(*parts)
    candidate = RESOURCE_DIR / rel
    if candidate.exists():
        return candidate
    return BASE_DIR / rel


# Read version from VERSION file
VERSION_FILE = _resource_path("VERSION")
try:
    VERSION = VERSION_FILE.read_text(encoding="utf-8").strip()
except (FileNotFoundError, IOError):
    VERSION = "0.0.0"

# Detect language at startup
LANGUAGE = detect_language()
TRANSLATIONS = get_translations(LANGUAGE)


def _resolve_data_dir():
    env_dir = os.environ.get("HIRAMEKI_DATA_DIR")
    if env_dir:
        return Path(env_dir).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_ID
    if sys.platform.startswith("win"):
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / APP_ID
        return Path.home() / "AppData" / "Roaming" / APP_ID
    xdg_data_home = os.environ.get("XDG_DATA_HOME")
    if xdg_data_home:
        base_dir = Path(xdg_data_home)
    else:
        base_dir = Path.home() / ".local" / "share"
    return base_dir / APP_ID


LEGACY_APP_ID = "memo-tori"  # the app's name before 0.3.0


def _migrate_legacy_data(data_dir):
    """Bring ideas saved under the old name into data_dir.

    Returns the directory to use: the old one if the file can't be moved,
    so that no idea ever seems to disappear.
    """
    if os.environ.get("HIRAMEKI_DATA_DIR"):
        return data_dir
    legacy_file = data_dir.parent / LEGACY_APP_ID / "ideas.txt"
    if (data_dir / "ideas.txt").exists() or not legacy_file.exists():
        return data_dir
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        legacy_file.rename(data_dir / "ideas.txt")
    except OSError:
        return legacy_file.parent
    try:
        legacy_file.parent.rmdir()  # only if now empty
    except OSError:
        pass
    return data_dir


DATA_DIR = _resolve_data_dir()
DATA_FILE = DATA_DIR / "ideas.txt"
SEPARATOR = "\n---\n"
MAX_CHARS = 5000


def _load_ideas():
    if not DATA_FILE.exists():
        return []
    text = DATA_FILE.read_text(encoding="utf-8")
    if text == "":
        return []
    return text.split(SEPARATOR)


def _save_ideas(ideas):
    if not DATA_DIR.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = SEPARATOR.join(ideas)
    DATA_FILE.write_text(payload, encoding="utf-8")


class Api:
    def list_ideas(self):
        ideas = _load_ideas()
        return list(reversed(ideas))

    def save_idea(self, text):
        if text is None:
            return {"ok": False, "error": "empty"}
        if len(text) > MAX_CHARS:
            return {"ok": False, "error": "too_long"}
        if text.strip() == "":
            return {"ok": False, "error": "empty"}
        ideas = _load_ideas()
        ideas.append(text)
        _save_ideas(ideas)
        return {"ok": True}

    def delete_idea(self, index_from_newest):
        ideas = _load_ideas()
        try:
            idx = int(index_from_newest)
        except (TypeError, ValueError):
            return {"ok": False}
        if idx < 0 or idx >= len(ideas):
            return {"ok": False}
        original_index = len(ideas) - 1 - idx
        ideas.pop(original_index)
        _save_ideas(ideas)
        return {"ok": True}

    def get_translations(self):
        """Return translations for the frontend."""
        return TRANSLATIONS


def _set_linux_identity():
    """Make the window match hirameki.desktop and carry the theme icon.

    Panels and docks (XFCE, GNOME, KDE, Cinnamon, MATE) pair a window with its
    launcher through WM_CLASS (X11) or app_id (Wayland), both derived from the
    program name. It must be set before GTK initialises, i.e. before
    Gtk is imported here or by pywebview.
    """
    if not sys.platform.startswith("linux"):
        return
    try:
        import gi
        from gi.repository import GLib

        GLib.set_prgname("hirameki")  # WM_CLASS "hirameki", "Hirameki"; Wayland app_id
        GLib.set_application_name("Hirameki")
        gi.require_version("Gtk", "3.0")
        from gi.repository import Gtk

        Gtk.Window.set_default_icon_name("hirameki")
    except (ImportError, ValueError):
        pass  # no GTK: pywebview will pick another backend


if __name__ == "__main__":
    _set_linux_identity()
    DATA_DIR = _migrate_legacy_data(DATA_DIR)
    DATA_FILE = DATA_DIR / "ideas.txt"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    html_path = _resource_path("web", "index.html").as_uri()
    window_title = f"{TRANSLATIONS.get('window_title', 'Hirameki')} {VERSION}"
    webview.create_window(
        window_title, html_path, js_api=Api(), width=640, height=560, min_size=(360, 320)
    )
    webview.start()

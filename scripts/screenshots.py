#!/usr/bin/env python3
"""Capture the real app (WebKitGTK, X11) into site/images/: ecrire.png, relire.png.

Drives the window from inside with evaluate_js (no mouse or keyboard, so it can
run while someone uses the desktop) and sample ideas in a temporary data folder.
Needs: python3-webview, xdotool, ImageMagick. Usage: python3 scripts/screenshots.py
"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "images"
os.environ["HIRAMEKI_DATA_DIR"] = tempfile.mkdtemp(prefix="hirameki-shots-")
os.environ.setdefault("HIRAMEKI_LANG", "fr")
sys.path.insert(0, str(ROOT))
import webview  # noqa: E402
import hirameki as h  # noqa: E402

# Oldest first, as stored; the list shows them newest first.
IDEAS = [
    "Atelier d’écriture : partir d’un objet trouvé dans la rue, le décrire sans le nommer, "
    "puis raconter qui l’a perdu, et pourquoi il ne reviendra jamais le chercher. "
    "Variante : le faire raconter par l’objet lui-même, qui attend sur un banc depuis trois jours "
    "et observe les passants en se demandant lequel le reconnaîtra.",
    "Livre à lire : « L’Éloge de l’ombre » de Tanizaki.",
    "Article : pourquoi les petites applis qui ne font qu’une chose durent plus longtemps que les autres ?",
    "Planter du basilic sur le rebord de la fenêtre de la cuisine.",
]
DRAFT = "Un carnet de recettes où chaque plat est noté avec le souvenir du jour où on l’a mangé."


def shot(name):
    time.sleep(1)
    wid = subprocess.run(["xdotool", "search", "--pid", str(os.getpid()), "--name", "Hirameki"],
                         capture_output=True, text=True, check=True).stdout.split()[-1]
    subprocess.run(["import", "-window", wid, str(OUT / f"{name}.png")], check=True)
    print(OUT / f"{name}.png")


def steps(window):
    time.sleep(2)
    window.evaluate_js(f"textarea.value = {DRAFT!r}; updateCounter(); textarea.focus();")
    shot("ecrire")
    window.evaluate_js("document.getElementById('show-list').click()")
    shot("relire")
    window.destroy()


h._save_ideas(IDEAS)
h._set_linux_identity()
window = webview.create_window(f"Hirameki {h.VERSION}", h._resource_path("web", "index.html").as_uri(),
                               js_api=h.Api(), width=640, height=620)
webview.start(steps, window)

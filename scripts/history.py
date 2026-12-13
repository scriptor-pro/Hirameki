#!/usr/bin/env python3
"""Write build/history.html: the interface of each major iteration, oldest first.

Each iteration's web/ folder is taken from git as it was at that commit and shown
in two frames (capture, list) with a fake pywebview backend, at that version's
window size. Usage: python3 scripts/history.py
"""
import html
import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "history"

# (commit, title, what changed) — oldest first. "HEAD" is the current branch.
ITERATIONS = [
    ("981a5fb", "0.1.0 — Memo Tori, première version publique", "Formulaire et liste, police à empattements, textes sans accents."),
    ("eeedebd", "0.1.2 — couleurs accessibles", "Contrastes corrigés, bouton vert, accents rétablis, police sans empattements."),
    ("a3977c2", "0.1.4 « Beaufix »", "Bouton bleu, « Liste des idées », fond gris clair."),
    ("a21c0cd", "0.1.7 — français et anglais", "Interface traduite (fr/en), suivant la langue du système."),
    ("4a831b2", "0.2.1 — avant le passage à trixie", "Bouton vert d’eau, sur-titre « Capture rapide » : la dernière interface sous le nom Memo Tori."),
    ("2040c5d", "Hirameki — nouvelle mise en page", "Le nom Hirameki, une colonne pleine hauteur, raccourci Ctrl+Entrée."),
    ("9dc2447", "0.3.0 — washi, sumi, ai", "B612 et Literata, palette washi-sumi-ai, invite visible, icônes."),
    ("HEAD", "0.4.0 en préparation", "Confirmation dans la carte, liste vide, fondu, fenêtre plus haute, mode sombre."),
]

IDEAS = [
    "Rappeler le plombier pour la fuite sous l’évier avant vendredi.",
    "Article : pourquoi les petites applis qui font une seule chose durent plus longtemps que les autres ?",
    "Livre à lire",
    "Atelier d’écriture : partir d’un objet trouvé dans la rue, le décrire sans le nommer, "
    "puis raconter qui l’a perdu. " * 4,
]

MONTHS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def extract(commit, dest):
    """Unpack web/ and i18n.py (if any) as they were at commit."""
    files = git("ls-tree", "--name-only", commit).decode().split()
    paths = ["web"] + (["i18n.py"] if "i18n.py" in files else [])
    with tarfile.open(fileobj=io.BytesIO(git("archive", commit, *paths))) as tar:
        tar.extractall(dest, filter="data")


def translations(dest):
    if not (dest / "i18n.py").exists():
        return None
    code = "import sys, json; sys.path.insert(0, sys.argv[1]); import i18n; print(json.dumps(i18n.get_translations('fr')))"
    return json.loads(subprocess.run([sys.executable, "-I", "-c", code, str(dest)],
                                     check=True, capture_output=True, text=True).stdout)


def window_size(commit):
    files = git("ls-tree", "--name-only", commit).decode().split()
    main = next(f for f in ("hirameki.py", "memo-tori.py", "app.py") if f in files)
    match = re.search(r"width=(\d+), height=(\d+)", git("show", f"{commit}:{main}").decode())
    return int(match[1]), int(match[2])


def write_state(dest, name, tr, after_ready):
    api = {
        "list_ideas": f"async () => ({json.dumps(IDEAS, ensure_ascii=False)})",
        "save_idea": "async () => ({ ok: true })",
        "delete_idea": "async () => ({ ok: true })",
    }
    if tr is not None:
        api["get_translations"] = f"async () => ({json.dumps(tr, ensure_ascii=False)})"
    backend = "<script>window.pywebview = { api: {" + ",".join(f"{k}: {v}" for k, v in api.items()) + "} };</script>"
    ready = ("<script>window.addEventListener('load', () => {"
             "window.dispatchEvent(new Event('pywebviewready'));" + after_ready + "});</script>")
    index = (dest / "web" / "index.html").read_text(encoding="utf-8")
    page = re.sub(r"</body>", ready + "</body>", index.replace("<head>", "<head>" + backend, 1), count=1)
    (dest / "web" / f"_{name}.html").write_text(page, encoding="utf-8")


def french_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)}{'er' if d == '01' else ''} {MONTHS[int(m) - 1]} {y}"


sections = []
for commit, title, note in ITERATIONS:
    sha = git("rev-parse", "--short", commit).decode().strip()
    date = git("log", "-1", "--format=%ad", "--date=short", commit).decode().strip()
    dest = OUT / sha
    extract(commit, dest)
    tr = translations(dest)
    write_state(dest, "form", tr, "")
    write_state(dest, "list", tr, "setTimeout(() => document.getElementById('show-list').click(), 50);")
    w, h = window_size(commit)
    frames = "".join(
        f'<figure><figcaption>{label}</figcaption>'
        f'<iframe src="history/{sha}/web/_{state}.html" width="{w}" height="{h}" '
        f'title="{html.escape(title)} — {label}" loading="lazy"></iframe></figure>'
        for state, label in (("form", "Capture"), ("list", "Liste"))
    )
    sections.append(
        f'<section><h2>{html.escape(title)}</h2>'
        f'<p class="meta"><time datetime="{date}">{french_date(date)}</time> · commit <code>{sha}</code>'
        f' · fenêtre {w}×{h}</p><p>{html.escape(note)}</p><div class="row">{frames}</div></section>'
    )

page = f"""<!DOCTYPE html>
<html lang="fr">
<meta charset="utf-8">
<title>Hirameki — les itérations de l’interface</title>
<style>
  body {{ margin: 24px; background: #2b2a27; color: #eee; font-family: system-ui, sans-serif; }}
  section {{ margin: 0 0 56px; }}
  h2 {{ margin: 0; font-size: 1.4rem; }}
  .meta {{ margin: 4px 0; color: #cfc9bf; }}
  .row {{ display: flex; gap: 24px; align-items: flex-start; }}
  figure {{ margin: 12px 0 0; }}
  figcaption {{ margin-bottom: 6px; font-weight: 600; }}
  iframe {{ border: 1px solid #555; border-radius: 6px; background: #fff; }}
</style>
<h1>Hirameki — les itérations de l’interface, de la plus ancienne à la plus récente</h1>
{"".join(sections)}
</html>
"""
(ROOT / "build" / "history.html").write_text(page, encoding="utf-8")
print(ROOT / "build" / "history.html")

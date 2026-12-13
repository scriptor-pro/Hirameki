#!/usr/bin/env python3
"""Write build/preview.html: the real UI (form + idea list) side by side.

Each view is the unmodified web/index.html in an iframe, with a fake
pywebview backend so it renders without the desktop app.
Usage: python3 scripts/preview.py [fr|en]
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from i18n import get_translations  # noqa: E402

lang = sys.argv[1] if len(sys.argv) > 1 else "fr"
translations = get_translations(lang)

# Sample ideas, newest first (as Api.list_ideas returns them).
IDEAS = [
    "Rappeler le plombier pour la fuite sous l’évier avant vendredi.",
    "Article\u00a0: pourquoi les petites applis qui font une seule chose durent plus longtemps que les autres ?",
    "Livre à lire",
    "Atelier d’écriture\u00a0: partir d’un objet trouvé dans la rue, le décrire sans le nommer, "
    "puis raconter qui l’a perdu. " * 4,
]

FAKE_BACKEND = f"""<script>
window.pywebview = {{ api: {{
  get_translations: async () => ({json.dumps(translations, ensure_ascii=False)}),
  list_ideas: async () => ({json.dumps(IDEAS, ensure_ascii=False)}),
  save_idea: async () => ({{ ok: true }}),
  delete_idea: async () => ({{ ok: true }}),
}} }};
</script>"""

READY = """<script>
window.dispatchEvent(new Event("pywebviewready"));
%s
</script>"""

index = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
app_tag = '<script src="app.js"></script>'
assert app_tag in index, "index.html no longer loads app.js the expected way"


SAMPLE_TEXT = (
    "Tester la nouvelle barre du bas.\\n\\n"
    "Une idée tient parfois en une ligne\u202f; parfois elle déborde, s’étire sur plusieurs "
    "paragraphes et mérite qu’on la relise\u00a0: «\u00a0est-ce vraiment ce que je voulais dire\u202f?\u00a0»"
)
TYPE_TEXT = 'setTimeout(() => { textarea.value = "%s"; updateCounter(); }, 0);' % SAMPLE_TEXT


def web_url(name):
    # srcdoc frames resolve relative URLs against this page (build/): point them at web/.
    # The ?v= stamp makes browsers reload the file after each change.
    return f"../web/{name}?v={int((ROOT / 'web' / name).stat().st_mtime)}"


def frame(after_ready, extra_css=""):
    doc = index.replace(
        app_tag, FAKE_BACKEND + app_tag.replace("app.js", web_url("app.js")) + READY % after_ready
    ).replace('<link rel="stylesheet" href="style.css" />',
              f'<link rel="stylesheet" href="{web_url("style.css")}" />' + extra_css)
    assert "../web/style.css" in doc, "index.html no longer links style.css the expected way"
    return html.escape(doc, quote=True)


# The list view waits one macrotask so it runs after the ready handler's showForm().
STATES = [
    ("Capture d’une idée", ""),
    ("Capture — texte saisi", TYPE_TEXT),
    ("Liste des idées", "setTimeout(showList, 0);"),
    ("Liste — confirmation", "setTimeout(async () => { await showList(); "
     "const box = document.querySelector('.idea-card input'); box.checked = true; "
     "box.dispatchEvent(new Event('change')); }, 0);"),
    ("Liste vide", "window.pywebview.api.list_ideas = async () => []; setTimeout(showList, 0);"),
]

def write_page(name, heading, columns):
    """One column per (label, css), one row per state."""
    figures = "\n".join(
        f'<figure><figcaption>{label} — {title}</figcaption>'
        f'<iframe width="640" height="620" title="{label} — {title}" '
        f'srcdoc="{frame(after_ready, css)}"></iframe></figure>'
        for title, after_ready in STATES
        for label, css in columns
    )
    page = f"""<!DOCTYPE html>
<html lang="fr">
<meta charset="utf-8">
<title>Hirameki — {heading}</title>
<style>
  body {{ margin: 24px; background: #2b2a27; color: #eee; font-family: system-ui, sans-serif; }}
  main {{ display: grid; grid-template-columns: repeat({len(columns)}, max-content); gap: 32px; }}
  figure {{ margin: 0; }}
  figcaption {{ margin-bottom: 8px; font-weight: 600; }}
  iframe {{ border: 1px solid #555; border-radius: 6px; background: #fff; }}
</style>
<h1>Hirameki — {heading} ({lang}, fenêtre 640×620)</h1>
<main>
{figures}
</main>
</html>
"""
    out = ROOT / "build" / name
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(out)


write_page("preview.html", "aperçu de l’interface", [("Interface", "")])

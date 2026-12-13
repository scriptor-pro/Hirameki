#!/usr/bin/env python3
"""Build web/fonts/*.woff2: B612 (interface), Literata (ideas' text) and
Noto Serif JP reduced to the two characters of 閃き (the app's tagline).

All are SIL OFL 1.1 fonts with no Reserved Font Name. Changes made:
- subset to Latin (U+0020-024F), general punctuation (U+2000-206F),
  arrows and a few symbols, converted to WOFF2;
- Literata 3.103 has no glyph for U+202F (narrow no-break space, needed by
  French typography): it is mapped to its existing thin space (U+2009).
  B612 has neither; style.css borrows Literata's U+202F for it.
- Noto Serif JP: only 閃 (U+9583) and き (U+304D) are kept.

Usage: python3 scripts/build-fonts.py /path/to/B612/dir /path/to/Literata-Regular.ttf /path/to/NotoSerifJP
  (any Noto Serif JP file holding 閃き, e.g. fonts.bunny.net's
  noto-serif-jp-japanese-400-normal.woff2)
Needs: fonttools, brotli.
"""
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

b612_dir, literata, noto_jp = (Path(a) for a in sys.argv[1:4])
out = Path(__file__).resolve().parent.parent / "web" / "fonts"
out.mkdir(exist_ok=True)

UNICODES = (
    list(range(0x20, 0x250))
    + list(range(0x2000, 0x2070))
    + [0x20AC, 0x2122, 0x2190, 0x2191, 0x2192, 0x2193, 0x2212]
)


def build(src, dest, patch=None, unicodes=UNICODES):
    font = TTFont(src)
    if patch:
        patch(font)
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=unicodes)
    subsetter.subset(font)
    font.flavor = "woff2"
    font.save(out / dest)
    print(out / dest)
    return font


def narrow_nbsp(font):
    for table in font["cmap"].tables:
        if table.isUnicode() and 0x2009 in table.cmap:
            table.cmap.setdefault(0x202F, table.cmap[0x2009])


build(b612_dir / "B612_Regular.ttf", "B612-Regular.woff2")
build(b612_dir / "B612_Bold.ttf", "B612-Bold.woff2")
text = build(literata, "Literata-Regular.woff2", narrow_nbsp)
cmap = text.getBestCmap()
assert cmap.get(0x202F) == cmap.get(0x2009) is not None, "Literata lost its narrow no-break space"
jp = build(noto_jp, "NotoSerifJP-hirameki.woff2", unicodes=[ord(c) for c in "閃き"])
assert {0x9583, 0x304D} <= set(jp.getBestCmap()), "Noto Serif JP lacks 閃き"

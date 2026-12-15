"""Writes css/fallback.css: "Satelit Sans Fallback", a system face that takes Satelit.md Sans's room.

    python fallback.py [path/to/arial.ttf]      (after build.py; default C:/Windows/Fonts/arial.ttf, or ARIAL=...)

size-adjust scales Arial to Satelit.md Sans's average letter width over a ro/en/ru sample; ascent-override and
descent-override give it Satelit.md Sans's line box. With font-display: swap the text keeps its place when the web
font arrives after the first paint. Helvetica (macOS, iOS) and Roboto (Android) have widths close to Arial's.
"""
import json
import os
import pathlib
import sys

from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
FONT = json.loads((HERE / "font.json").read_text(encoding="utf-8"))
SAMPLE = (
    "Compară prețurile din magazinele din Moldova într-un singur loc, 24,90 lei. "
    "The quick brown fox jumps over the lazy dog 0123456789. Сравните цены в магазинах Молдовы."
)


def width(font):
    cmap, hmtx, upm = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
    ws = [hmtx[cmap[ord(c)]][0] / upm for c in SAMPLE if ord(c) in cmap]
    return sum(ws) / len(ws)


def main(argv):
    arial = argv[0] if argv else os.environ.get("ARIAL", "C:/Windows/Fonts/arial.ttf")
    ours = TTFont(HERE / "fonts" / "static" / f"{FONT['family'].replace(' ', '').replace('.', '')}-Regular.ttf")
    adj = width(ours) / width(TTFont(arial))
    upm, hhea = ours["head"].unitsPerEm, ours["hhea"]
    pct = lambda v: f"{v / upm / adj * 100:.2f}%"
    css = (
        f"/* The metric-matched fallback of {FONT['family']} (fallback.py): put it right after the font in font-family. */\n"
        '@font-face { font-family: "Satelit Sans Fallback"; src: local("Arial"), local("ArialMT"), local("Helvetica Neue"), '
        'local("Helvetica"), local("Roboto"); '
        f"size-adjust: {adj * 100:.2f}%; ascent-override: {pct(hhea.ascent)}; descent-override: {pct(-hhea.descent)}; "
        f"line-gap-override: {pct(hhea.lineGap)}; }}\n"
    )
    (HERE / "css" / "fallback.css").write_text(css, encoding="utf-8", newline="\n")
    print(css)


if __name__ == "__main__":
    main(sys.argv[1:])

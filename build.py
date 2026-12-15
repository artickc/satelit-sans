"""Builds Satelit.md Sans from the source in sources/ with one command.

    python build.py              # reuses build/base.ttf when it is there
    python build.py --clean      # compiles the source again (about a minute)

fontmake compiles the upstream Commissioner source into a variable TTF; fontTools pins the axes we do not ship
(font.json "pin") and limits weight to font.json "wght"; the names become Satelit.md Sans; the letters Satelit needs
are checked (a missing one stops the build). Written:
    fonts/variable/SatelitmdSans[wght].ttf    the whole variable font (desktop, apps)
    fonts/static/SatelitmdSans-<Weight>.ttf   one TTF per weight in font.json "static" (tools without variable fonts)
    fonts/webfonts/satelit-sans-<subset>.woff2 one per subset in subsets.json, and satelit-sans.woff2 with everything
    css/satelit-sans.css                      the @font-face rules with the credit comment
    fonts/sizes.json                          the woff2 sizes in KB
Needs the packages in requirements.txt in a venv of its own (README.md).
"""
import json
import os
import pathlib
import sys

# the same source gives the same bytes: fontTools stamps head.modified from SOURCE_DATE_EPOCH (15.12.2026 00:00 UTC)
os.environ.setdefault("SOURCE_DATE_EPOCH", "1797292800")

from fontTools import subset
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib import instancer

HERE = pathlib.Path(__file__).resolve().parent
FONT = json.loads((HERE / "font.json").read_text(encoding="utf-8"))
_SUB = json.loads((HERE / "subsets.json").read_text(encoding="utf-8"))
SUBSETS, SUB_FEATURES = _SUB["subsets"], _SUB["features"]
VERSION = FONT["version"]
FAMILY = FONT["family"]
PS = FAMILY.replace(" ", "").replace(".", "")  # SatelitmdSans

# every letter and sign Satelit shows in ro, ru, uk, en (a missing one fails the build)
REQUIRED = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    "ăâîșțĂÂÎȘȚ"
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюяАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    "іїєґІЇЄҐʼ’"
    "€$₴₽«»„“”\"'—–…№°×%+−=.,:;!?()[]/@&*#"
)
WEIGHT_NAMES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
FEATURES = ("tnum", "pnum", "case", "locl", "kern")  # must survive the build (kern: GPOS)


def ranges(spec):
    out = set()
    for part in spec.split(","):
        part = part.strip().upper().removeprefix("U+")
        a, _, b = part.partition("-")
        out.update(range(int(a, 16), int(b or a, 16) + 1))
    return out


def compile_master(clean):
    # the upstream source as it is: fontmake, no edits
    out = HERE / "build" / "base.ttf"
    src = HERE / FONT["source"]
    if out.exists() and not clean:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    from fontmake.font_project import FontProject
    print(f"fontmake {src.name}")
    FontProject().run_from_glyphs(str(src), output=("variable",), output_path=str(out))
    return out


def limit_axes(font):
    lo, hi = FONT["wght"]
    axes = {a.axisTag: a for a in font["fvar"].axes}
    limits = dict(FONT["pin"])
    default = min(max(axes["wght"].defaultValue, lo), hi)
    limits["wght"] = (lo, max(400, default) if lo <= 400 <= hi else default, hi)
    return instancer.instantiateVariableFont(font, limits, updateFontNames=False)


def set_names(font, sub="Regular", legacy=None):
    # legacy: (family, style) for name IDs 1/2 of a static weight; typographic family/style go in 16/17
    name = font["name"]
    ps = f"{PS}-{sub.replace(' ', '')}"
    records = {
        0: f"{FONT['base_copyright']}. {FONT['copyright']}.",
        1: legacy[0] if legacy else FAMILY,
        2: legacy[1] if legacy else "Regular",
        3: f"{VERSION};{ps};{FONT['commit'][:10]}",
        4: f"{FAMILY} {sub}" if sub != "Regular" else f"{FAMILY} Regular",
        5: f"Version {VERSION}; derived from {FONT['base']} ({FONT['upstream']} {FONT['commit'][:10]})",
        6: ps,
        8: "Satelit.md",
        9: f"{FONT['base_designer']} ({FONT['base']}); changes: Satelit.md",
        10: f"{FAMILY}: {FONT['idea']}.",
        11: "https://satelit.md",
        12: FONT["upstream"],
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
    }
    if legacy and legacy != (FAMILY, sub):
        records[16], records[17] = FAMILY, sub
    for nid, text in records.items():
        name.setName(text, nid, 3, 1, 0x409)


def rename(font):
    name = font["name"]
    keep = {r.nameID for r in name.names if r.nameID >= 256}
    name.names = [r for r in name.names if r.nameID in keep and r.platformID == 3]
    set_names(font)
    name.setName(PS, 25, 3, 1, 0x409)
    # the named weights and STAT (pinning an axis drops the base's named instances)
    lo, hi = FONT["wght"]
    weights = [(w, n) for w, n in WEIGHT_NAMES.items() if lo <= w <= hi]
    font["fvar"].instances = []
    for w, sub in weights:
        inst = NamedInstance()
        inst.coordinates = {"wght": w}
        inst.subfamilyNameID = name.addName(sub, platforms=((3, 1, 0x409),))
        inst.postscriptNameID = name.addName(f"{PS}-{sub}", platforms=((3, 1, 0x409),))
        font["fvar"].instances.append(inst)
    values = [dict(value=w, name=n, **({"flags": 2, "linkedValue": 700} if w == 400 else {})) for w, n in weights]
    buildStatTable(font, [dict(tag="wght", name="Weight", values=values)], elidedFallbackName=2)
    font["head"].fontRevision = float(VERSION)
    font["OS/2"].achVendID = "NONE"
    stale = [r.toUnicode() for r in name.names if "Commissioner" in r.toUnicode() and r.nameID not in (0, 5, 9, 10, 12)]
    if stale:
        raise SystemExit(f"the base's name is still in the name table: {stale}")


def centre(font):
    # vertical metrics: the same line box as the base (ascent + descent), split so that capitals sit in its middle
    # (ascent - descent = cap height + font.json "lift"): a one-line label in a button or a chip is centred by the box
    # alone. The base put them 0.05 em low. "lift" (0.012 em) raises the box a little over the capitals' middle, so
    # in a box that clips at line-height 1.3 neither the breve of Ă nor the comma of ș is cut once Chrome rounds the
    # metrics to whole pixels (measured at 12-32 px, 1x and 2x). usWin* stay at the glyphs' extremes, so Windows
    # clips no accent.
    hhea, os2 = font["hhea"], font["OS/2"]
    total = hhea.ascent - hhea.descent + hhea.lineGap
    asc = round((total + os2.sCapHeight + FONT["lift"]) / 2)
    hhea.ascent, hhea.descent, hhea.lineGap = asc, asc - total, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, asc - total, 0
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS
    os2.usWinAscent = max(os2.usWinAscent, font["head"].yMax)
    os2.usWinDescent = max(os2.usWinDescent, -font["head"].yMin)


def check(font, what):
    cmap = font.getBestCmap()
    missing = [c for c in REQUIRED if ord(c) not in cmap]
    if missing:
        raise SystemExit(f"[{what}] missing letters: {''.join(missing)}")
    if cmap[0x0219] == cmap[0x015F] or cmap[0x021B] == cmap[0x0163]:
        raise SystemExit(f"[{what}] ș/ț draw the cedilla, not the comma below")
    tags = {r.FeatureTag for t in ("GSUB", "GPOS") if t in font for r in font[t].table.FeatureList.FeatureRecord}
    lost = [f for f in FEATURES if f not in tags]
    if lost:
        raise SystemExit(f"[{what}] features missing: {lost}")


def static(var_path, w):
    # one weight as a plain TTF: the outlines at that wght, the names of a static family
    sub = WEIGHT_NAMES[w]
    font = instancer.instantiateVariableFont(TTFont(var_path), {"wght": w}, updateFontNames=False)
    for t in ("STAT",):
        if t in font:
            del font[t]
    legacy = (FAMILY, sub) if sub in ("Regular", "Bold") else (f"{FAMILY} {sub}", "Regular")
    set_names(font, sub, legacy)
    font["name"].names = [r for r in font["name"].names if r.nameID < 256]
    font["OS/2"].usWeightClass = w
    bold = sub == "Bold"
    font["OS/2"].fsSelection = (font["OS/2"].fsSelection & ~0b1100001) | (0b100000 if bold else 0b1000000)
    font["head"].macStyle = 1 if bold else 0
    check(font, f"static {w}")
    out = HERE / "fonts" / "static" / f"{PS}-{sub}.ttf"
    out.parent.mkdir(parents=True, exist_ok=True)
    font.save(out)
    return out


def woff2(src, dst, unicodes=None):
    # unicodes None: the whole font with every feature; else one subset with SUB_FEATURES
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"] if unicodes is None else SUB_FEATURES
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.glyph_names = False
    opts.hinting = False
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    have = set(font.getBestCmap())
    sub.populate(unicodes=(have & unicodes) if unicodes is not None else have)
    sub.subset(font)
    dst.parent.mkdir(parents=True, exist_ok=True)
    font.flavor = "woff2"
    font.save(dst)
    return round(dst.stat().st_size / 1024, 1)


def css(files):
    lo, hi = FONT["wght"]
    lines = [
        f"/* {FAMILY}, version {VERSION}. Source: Satelit.md (https://satelit.md).",
        f"   Derived from {FONT['base']} ({FONT['upstream']}). SIL Open Font License 1.1 (OFL.txt), Reserved Font Name \"Satelit\".",
        "   Please keep this comment and the name when you use the font: a request for credit, not a licence condition. */",
    ]
    for sub_name, path in files:
        lines.append(
            f'@font-face {{ font-family: "{FAMILY}"; src: url("../fonts/webfonts/{path.name}") format("woff2"); '
            f"font-weight: {lo} {hi}; font-style: normal; font-display: swap; unicode-range: {SUBSETS[sub_name]}; }}"
        )
    out = HERE / "css" / "satelit-sans.css"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv):
    base = compile_master("--clean" in argv)
    font = limit_axes(TTFont(base))
    rename(font)
    centre(font)
    check(font, "variable")
    var = HERE / "fonts" / "variable" / f"{PS}[wght].ttf"
    var.parent.mkdir(parents=True, exist_ok=True)
    font.save(var)
    for w in FONT["static"]:
        static(var, w)
    web = HERE / "fonts" / "webfonts"
    sizes = {"full": woff2(var, web / "satelit-sans.woff2")}
    files = []
    for sub_name, spec in SUBSETS.items():
        path = web / f"satelit-sans-{sub_name}.woff2"
        sizes[sub_name] = woff2(var, path, ranges(spec))
        files.append((sub_name, path))
    # the subsets together still hold every required letter, each in the file its range sends it to
    for c in REQUIRED:
        home = [p for n, p in files if ord(c) in ranges(SUBSETS[n])]
        if len(home) != 1 or ord(c) not in TTFont(home[0]).getBestCmap():
            raise SystemExit(f"{c} (U+{ord(c):04X}) is not in exactly one subset that has it")
    css(files)
    (HERE / "fonts" / "sizes.json").write_text(json.dumps(sizes, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{FAMILY}: " + ", ".join(f"{k} {v} KB" for k, v in sizes.items()))


if __name__ == "__main__":
    main(sys.argv[1:])

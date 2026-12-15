# Satelit.md Sans

The typeface of [Satelit](https://satelit.md) for Romanian, Russian, Ukrainian and English. One variable font, weights
300 to 800, with tabular and proportional figures and the signs Satelit shows (€ $ ₴ ₽ « » „ “ — – … № ° ×). Romanian
ș ț Ș Ț have the comma below, never the cedilla.

It is not drawn from zero. It is a Modified Version of [Commissioner](https://github.com/kosbarts/Commissioner) by
Kostas Bartsokas, built from Commissioner's own source with the flare axis fixed half way: a humanist sans with soft,
flared stroke ends. What changed is in `FONTLOG.txt`.

Romanian version: [README.ro.md](README.ro.md).

## Use it on a web page

Copy `fonts/webfonts/` and `css/` to your site, keep their relative paths, and link the CSS:

```html
<link rel="stylesheet" href="css/satelit-sans.css">
<link rel="stylesheet" href="css/fallback.css">
```

```css
body { font-family: "Satelit.md Sans", "Satelit Sans Fallback", system-ui, sans-serif; }
```

`css/satelit-sans.css` loads one woff2 per script through `unicode-range`, so a page downloads only the files its
letters need:

| File | Letters | Size |
|---|---|---|
| `satelit-sans-latin.woff2` | Basic Latin and Latin-1, punctuation, € | 49.0 KB |
| `satelit-sans-ro.woff2` | ă â î ș ț Ă Â Î Ș Ț (with ş ţ for old texts) | 4.8 KB |
| `satelit-sans-cyrillic.woff2` | Russian, Ukrainian (є і ї ґ), №, ₴, ₽ | 36.7 KB |
| `satelit-sans-latin-ext.woff2` | Other Latin letters (Turkish, Polish, Vietnamese and more) | 36.4 KB |
| `satelit-sans.woff2` | Everything, every OpenType feature | 142 KB |

Preload the files a page needs on its first screen (`latin` always, `ro` on Romanian pages, `cyrillic` on Russian and
Ukrainian ones):

```html
<link rel="preload" href="fonts/webfonts/satelit-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
```

`font-display: swap` shows the text at once in the fallback face, then in Satelit.md Sans. `css/fallback.css` defines
"Satelit Sans Fallback": the system's Arial (or Helvetica, or Roboto) scaled to Satelit.md Sans's width and line box,
so the swap moves no line.

## Use it on a computer or in an app

- `fonts/variable/SatelitmdSans[wght].ttf`: the variable font, every weight from 300 to 800 in one file.
- `fonts/static/SatelitmdSans-<Weight>.ttf`: Light, Regular, Medium, SemiBold, Bold, ExtraBold, for tools without
  variable fonts.

## Files

| Path | What |
|---|---|
| `sources/commissioner/` | The upstream source (Glyphs 3) as it was at commit `7fbf3f7d18`, with its OFL.txt and AUTHORS.txt |
| `font.json` | The base, its commit, the axes fixed, the weight range, the names |
| `subsets.json` | The web subsets, their unicode-ranges, and the OpenType features they keep |
| `build.py` | Source -> variable TTF (fontmake) -> fixed axes, names, metrics, checks -> static TTFs, woff2 files, CSS |
| `fallback.py` | Measures the font against Arial and writes `css/fallback.css` |
| `preview.py` | Writes Satelit's design-system preview page from the built files (it only works inside Satelit's repository) |
| `fonts/`, `css/` | The built files; `fonts/sizes.json` lists the woff2 sizes |
| `OFL.txt`, `FONTLOG.txt` | The licence, and the change log against the base |
| `requirements.txt` | The Python packages, pinned |

## Build

From this folder, in a virtual environment of its own:

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt    # .venv/bin/python on Linux and macOS
.venv/Scripts/python build.py --clean
.venv/Scripts/python fallback.py
```

A first build takes about a minute; `build/` keeps the compiled base (not in git), and `build.py` without `--clean`
reuses it. The build stops when a letter Satelit needs is missing, when ș or ț draws the cedilla, when `tnum`, `pnum`,
`case`, `locl` or `kern` is lost, or when a letter is not in exactly one web subset.

## Extending

- **A weight:** Commissioner goes from 100 to 900. Change `"wght"` and `"static"` in `font.json` and build.
- **A language Commissioner already draws** (Greek, Turkish, Polish, Serbian Cyrillic and more): add a subset to
  `subsets.json` if it needs a file of its own, and add its letters to `REQUIRED` in `build.py`, so a missing one fails
  the build.
- **A letter Commissioner lacks:** draw it in `sources/commissioner/` in every master, with anchors and kerning, and
  record it in `FONTLOG.txt`.
- **A new upstream release:** replace `sources/commissioner/` with the new files, update `commit` in `font.json`,
  build, and compare.

## Licence

SIL Open Font License 1.1 (`OFL.txt`), with the Reserved Font Name "Satelit".

- You may use, study, change and share the font, also in commercial work. You may not sell the font by itself.
- A copy you change must not be called Satelit.md Sans or use the name "Satelit". Satelit.md gives written permission
  in `OFL.txt` for one exception: copies that differ from the released files only by subsetting or by conversion to
  another format (WOFF, WOFF2, TTF, OTF) may keep the name Satelit.md Sans. So you may serve your own subset under this
  name.
- Every copy keeps the copyright lines and the licence. The font files carry them in their metadata.
- `css/satelit-sans.css` starts with a comment that names the font and its source. Please keep it. This is a request,
  not a licence condition.

Copyright 2019 The Commissioner Project Authors (https://github.com/kosbarts/Commissioner)
Copyright 2026 Satelit.md (https://satelit.md), with Reserved Font Name "Satelit".

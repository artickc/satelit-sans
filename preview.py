"""Writes shared/design-system/fonts-preview.html: Satelit.md Sans beside its metric-matched fallback.

    python preview.py      (after build.py)

The page stands alone: the font is inside it (base64, the same subset files and unicode-ranges the fronts use),
the colours come from shared/tokens.css. It checks itself in the browser: every test letter drawn by the font, not by
a fallback, and the tabular figures of equal width; the result is in #verdict and window.fontCheck.
"""
import base64
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
APP = HERE.parents[2]
FONT = json.loads((HERE / "font.json").read_text(encoding="utf-8"))
SUB = json.loads((HERE / "subsets.json").read_text(encoding="utf-8"))
SIZES = json.loads((HERE / "fonts" / "sizes.json").read_text(encoding="utf-8"))
OUT = APP / "shared" / "design-system" / "fonts-preview.html"
FALLBACK = (HERE / "css" / "fallback.css").read_text(encoding="utf-8", newline="\n")

TEXTS = {
    "ro": "Ștefan și Țața Ileana din Bălți compară „pâine de casă” la cinci magazine: 24,90 lei față de 27,50 lei. Înainte de plată, aplicația arată coșul întreg, iar Ăsta, Âncă și Îndoiala rămân în urmă.",
    "ru": "Съешь же ещё этих мягких французских булок, да выпей чаю. Цена в «Ёлке»: 1 250,00 ₽ или 312,40 лей, заказ № 17, температура −3 °C.",
    "uk": "Чуєш їх, доцю, га? Кумедна ж ти, прощайся без ґольфів! Ґанок, Єва, Їжак, Іван; пʼять, мʼята, обʼєкт. Ціна 99,90 ₴ × 2 = 199,80 ₴.",
    "en": "The quick brown fox jumps over the lazy dog — 24.90 € × 3 = 74.70 €, $12.40, 100% of prices, 25 °C… «quoted» and “quoted”.",
}
PRICES = [
    ("Lapte 2,5% 1 l", "Linella", "24,90"),
    ("Pâine albă 500 g", "Nr. 1", "7,50"),
    ("Brânză de vaci 9%", "METRO", "119,00"),
    ("Ulei de floarea-soarelui", "Fourchette", "41,15"),
    ("Cafea boabe 1 kg", "Kaufland", "1 388,80"),
]
FLIGHTS = [
    ("09:05", "RO 7202", "București", "09:05", "La timp", "pos"),
    ("11:40", "W6 3712", "Londra Luton", "12:25", "+45 min", "neg"),
    ("14:15", "TK 268", "Istanbul", "14:10", "Îmbarcare", "pos"),
    ("18:30", "H4 1711", "Frankfurt", "21:00", "+2 h 30 min", "neg"),
]
CHECK = "".join(TEXTS.values()) + "€$₴₽«»„“”—–…№°×%0123456789ăâîșțĂÂÎȘȚіїєґІЇЄҐʼ"


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def faces():
    out = [FALLBACK]
    lo, hi = FONT["wght"]
    for sub, rng in SUB["subsets"].items():
        f = HERE / "fonts" / "webfonts" / f"satelit-sans-{sub}.woff2"
        out.append(f'@font-face{{font-family:"{FONT["family"]}";src:url(data:font/woff2;base64,{b64(f)}) format("woff2");font-weight:{lo} {hi};font-display:block;unicode-range:{rng}}}')
    return "\n".join(out)


def tokens():
    css = (APP / "shared" / "tokens.css").read_text(encoding="utf-8", newline="\n")
    dark = re.search(r':root\[data-theme="dark"\]\s*\{(.*?)\n\}', css, re.S).group(1)
    return css + "\n.theme-dark{" + dark + "}\n"


def kb(v):
    return f"{v:.1f}".replace(".", ",")


def nb(t):
    # a sum never breaks across lines: no-break spaces inside numbers and before their unit
    t = re.sub(r"(?<=\d) (?=\d)", "\u00a0", t)
    t = re.sub(r"(?<=\d) (?=(lei|лей|€|₴|₽|°C|h|min)\b|[€₴₽$×=]|°)", "\u00a0", t)
    return re.sub(r"(?<=[€₴₽$×=]) (?=[\d=])", "\u00a0", t)


def column(fam, title, note, sizes):
    e = html.escape
    rows_p = "".join(f"<tr><td>{e(n)}</td><td class=shop>{e(s)}</td><td class='num amt'>{p} lei</td></tr>" for n, s, p in PRICES)
    rows_f = "".join(
        f"<tr><td class=num>{t}</td><td class=fl>{e(c)}</td><td>{e(d)}</td><td class=num>{n}</td><td class='st {k}'>{e(st)}</td></tr>"
        for t, c, d, n, st, k in FLIGHTS
    )
    paras = "".join(f"<p lang={l}><b class=lg>{l}</b> {e(nb(t))}</p>" for l, t in TEXTS.items())
    cur = " · ".join(nb(x) for x in ("1 € = 19,42 lei", "1 $ = 17,86 lei", "1 ₴ = 0,43 lei", "1 ₽ = 0,22 lei"))
    sz = "".join(f"<div style='font-size:{s}px'><span class=px>{s}</span> Prețuri în Moldova, 24,90 lei</div>" for s in (12, 14, 16, 20, 24, 32, 40))
    lo, hi = FONT["wght"]
    wt = "".join(f"<div style='font-weight:{w}'><span class=px>{w}</span> Șase prețuri · Цены · 1 388,80 lei</div>" for w in range(lo, hi + 1, 100))
    size_line = " · ".join(f"{k} {kb(v)} KB" for k, v in sizes.items())
    chk = " data-check" if sizes else ""
    return f"""<section class=col style='font-family:"{fam}", monospace' data-fam="{e(fam)}"{chk}>
<header class=ch><h2>{e(title)}</h2><p class=note>{e(note)}</p>{f"<p class='note num'>{e(size_line)}</p><p class=ok data-ok>…</p>" if sizes else ""}</header>
<div class=site><div class=bar><span class=mark aria-hidden=true></span><b class=wm>Satelit</b>
<nav><a class=on>Prețuri</a><a>Zboruri</a><a>Știri</a><a>Companii</a><a>Vremea</a><a>Bani</a></nav></div>
<h1>Coșul săptămânii, cu 18% mai ieftin</h1><p class=lead>Compară prețurile din magazinele din Moldova într-un singur loc.</p>
<p class=btns><span class=btn>Deschide aplicația</span><span class='btn ghost'>Vezi prețurile</span></p></div>
<h3>Zboruri, Aeroportul Chișinău</h3><table class=t><thead><tr><th>Ora</th><th>Zbor</th><th>Spre</th><th>Estimat</th><th>Stare</th></tr></thead><tbody>{rows_f}</tbody></table>
<h3>Prețuri, cifre tabulare</h3><table class=t>{rows_p}<tr class=tot><td>Total</td><td></td><td class='num amt'>1 581,35 lei</td></tr></table>
<p class=cur>{cur}</p>
<h3>ro · ru · uk · en</h3>{paras}
<h3>Mărimi 12–40 px</h3><div class=sizes>{sz}</div>
<h3>Greutăți {lo}–{hi}</h3><div class=weights>{wt}</div>
</section>"""


CSS = """
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--text);font:16px/1.5 "Satelit.md Sans","Satelit Sans Fallback",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.page{padding:var(--space-8)}
.top{display:flex;flex-wrap:wrap;gap:var(--space-4);align-items:end;justify-content:space-between;margin-bottom:var(--space-6)}
.top h1{margin:0;font-size:2rem;line-height:1.2;letter-spacing:-0.022em}.top p{margin:var(--space-1) 0 0;color:var(--text-2)}
.seg{display:inline-flex;gap:var(--space-1);padding:var(--space-1);border-radius:999px;background:var(--bg-sunken)}
.seg button{font:inherit;font-weight:600;border:0;border-radius:999px;padding:var(--space-1) var(--space-4);background:transparent;color:var(--text-2);cursor:pointer;line-height:1.5}
.seg button[aria-pressed=true]{background:var(--accent);color:var(--on-accent)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--space-4)}
.col{background:var(--bg-elev);border:1px solid var(--line);border-radius:18px;padding:var(--space-5);min-width:0;font-feature-settings:normal}
.ch h2{margin:0;font-size:1.25rem;line-height:1.3}.note{margin:var(--space-1) 0 0;color:var(--text-2);font-size:.875rem;line-height:1.45}
.ok{margin:var(--space-2) 0 0;font-size:.8125rem;font-weight:600;display:inline-block;padding:2px var(--space-2);border-radius:8px;background:var(--bg-sunken);color:var(--text-2);line-height:1.5}
.ok.good{background:var(--positive-soft);color:var(--positive)}.ok.bad{background:var(--negative-soft);color:var(--negative)}
.site{margin-top:var(--space-4);padding:var(--space-4);border-radius:12px;background:var(--bg)}
.bar{display:flex;flex-wrap:wrap;align-items:center;gap:var(--space-2) var(--space-4)}
.mark{width:14px;height:20px;background:var(--accent);clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%)}
.wm{font-weight:700;font-size:1.25rem;letter-spacing:-0.022em;line-height:1.3}
nav{display:flex;flex-wrap:wrap;gap:var(--space-1) var(--space-3)}nav a{font-weight:600;font-size:.9375rem;color:var(--text-2);line-height:1.5}
nav a.on{color:var(--text);box-shadow:inset 0 -2px 0 var(--accent)}
.site h1{margin:var(--space-4) 0 0;font-size:1.75rem;line-height:1.2;font-weight:700;letter-spacing:-0.022em}
.lead{margin:var(--space-2) 0 0;color:var(--text-2);font-size:1.0625rem}
.btns{display:flex;flex-wrap:wrap;gap:var(--space-2);margin:var(--space-4) 0 0}
.btn{display:inline-flex;align-items:center;height:40px;padding:0 var(--space-4);border-radius:12px;background:var(--accent);color:var(--on-accent);font-weight:600;white-space:nowrap;line-height:1.5}
.btn.ghost{background:var(--bg-elev);color:var(--text);border:1px solid var(--line)}
h3{margin:var(--space-6) 0 var(--space-2);font-size:.8125rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--text-3);line-height:1.4}
.t{width:100%;border-collapse:collapse;font-size:.9375rem}.t th{text-align:left;font-size:.8125rem;color:var(--text-3);font-weight:600;padding:0 var(--space-2) var(--space-1) 0}
.t td{padding:var(--space-1) var(--space-2) var(--space-1) 0;border-top:1px solid var(--line);line-height:1.4;vertical-align:baseline}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}td.amt{text-align:right;padding-right:0}
.shop,.fl{color:var(--text-2)}.st{font-weight:600;white-space:nowrap}.st.pos{color:var(--positive)}.st.neg{color:var(--negative)}
.tot td{font-weight:700}.cur{font-variant-numeric:tabular-nums;margin:var(--space-3) 0 0;font-size:.9375rem;color:var(--text-2)}
p[lang]{margin:0 0 var(--space-2);line-height:1.55}.lg{display:inline-block;min-width:2em;color:var(--accent-strong);font-weight:700;text-transform:uppercase;font-size:.75rem}
.sizes div,.weights div{line-height:1.3;padding:1px 0}
.px{display:inline-block;min-width:3.2em;font-size:12px;color:var(--text-3);font-weight:400;font-variant-numeric:tabular-nums}
.legal{margin-top:var(--space-6);color:var(--text-2);font-size:.875rem;line-height:1.55}.legal p{margin:0 0 var(--space-2)}
"""

SCRIPT = r"""
const CHECK = __CHECK__;
function drawn(fam, ch) {
  // the same letter, once with a wide and once with a narrow fallback: equal widths mean the font drew it
  const c = drawn.c || (drawn.c = document.createElement('canvas').getContext('2d'));
  c.font = `40px "${fam}", monospace`; const a = c.measureText(ch).width;
  c.font = `40px "${fam}", serif`; const b = c.measureText(ch).width;
  return Math.abs(a - b) < 0.01;
}
async function run() {
  const out = {};
  for (const col of document.querySelectorAll('.col[data-check]')) {
    const fam = col.dataset.fam;
    await Promise.all([300, 400, 700, 800].map((w) => document.fonts.load(`${w} 40px "${fam}"`, CHECK)));
    const chars = [...new Set([...CHECK].filter((c) => c.trim()))];
    const missing = chars.filter((c) => !drawn(fam, c));
    const span = document.createElement('span'); span.style.cssText = `position:absolute;visibility:hidden;font:400 40px "${fam}";font-variant-numeric:tabular-nums;white-space:pre`;
    document.body.append(span);
    const widths = [...'0123456789'].map((d) => { span.textContent = d.repeat(10); return span.getBoundingClientRect().width; });
    span.style.fontVariantNumeric = 'proportional-nums';
    const pw = [...'0123456789'].map((d) => { span.textContent = d.repeat(10); return span.getBoundingClientRect().width; });
    span.remove();
    const tab = Math.max(...widths) - Math.min(...widths) < 0.5;
    const prop = Math.max(...pw) - Math.min(...pw) >= 0.5;
    out[fam] = { missing: missing.join(''), tabular: tab, proportional: prop };
    const ok = col.querySelector('[data-ok]');
    const good = !missing.length && tab;
    ok.className = 'ok ' + (good ? 'good' : 'bad');
    ok.textContent = (missing.length ? `Lipsesc: ${missing.join(' ')}` : `Toate cele ${chars.length} semne în font`) + (tab ? ' · cifre tabulare egale' : ' · cifre tabulare inegale') + (prop ? ' · și proporționale' : '');
  }
  window.fontCheck = out;
  document.documentElement.dataset.checked = '1';
}
for (const b of document.querySelectorAll('.seg button')) b.onclick = () => setTheme(b.dataset.t);
function setTheme(t) {
  document.body.classList.toggle('theme-dark', t === 'dark');
  document.documentElement.style.colorScheme = t;
  for (const b of document.querySelectorAll('.seg button')) b.setAttribute('aria-pressed', String(b.dataset.t === t));
}
setTheme(new URLSearchParams(location.search).get('theme') === 'dark' ? 'dark' : 'light');
document.fonts.ready.then(run);
"""


def main():
    sizes = {k: v for k, v in SIZES.items() if k != "full"}
    fam = FONT["family"]
    cols = [
        column(fam, fam, f"{FONT['idea_ro']}. Bază: {FONT['base']}, OFL 1.1. Greutăți {FONT['wght'][0]}–{FONT['wght'][1]}.", sizes),
        column("Satelit Sans Fallback", "Rezerva, până vine fontul", "Arial (Segoe UI, Roboto) ajustat la lățimea și înălțimea lui Satelit.md Sans: textul nu se mută când fontul se încarcă.", {}),
    ]
    legal = """<section class=legal><h3>Licența</h3>
<p>Satelit.md Sans e o versiune modificată a lui Commissioner (Copyright 2019 The Commissioner Project Authors), sub SIL Open Font License 1.1, cu Reserved Font Name „Satelit”. Copiile doar decupate (subset) ori convertite (WOFF, WOFF2, TTF, OTF) pot păstra numele, cu permisiunea scrisă din README; o copie schimbată altfel primește alt nume.</p>
<p>Comentariul cu sursa din .css e o rugăminte, nu o condiție. Ce cere OFL: textul licenței și drepturile de autor merg cu fontul (sunt și în metadatele fișierului).</p></section>"""
    doc = f"""<!DOCTYPE html>
<html lang="ro" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fonts / Satelit.md Sans</title>
<style>{tokens()}</style><style>{faces()}</style><style>{CSS}</style></head>
<body><main class=page>
<div class=top><div><h1>Fonts / Satelit.md Sans</h1><p>Fontul platformei, lângă rezerva lui. Același text, aceleași mărimi, fontul e în pagină.</p></div>
<div class=seg role=group aria-label="Tema"><button data-t=light aria-pressed=true>Luminos</button><button data-t=dark aria-pressed=false>Întunecat</button></div></div>
<div class=grid>{''.join(cols)}</div>{legal}
</main><script>{SCRIPT.replace('__CHECK__', json.dumps(CHECK, ensure_ascii=False))}</script></body></html>
"""
    OUT.write_text(doc, encoding="utf-8", newline="\n")
    print(f"{OUT} {round(OUT.stat().st_size / 1024)} KB")


if __name__ == "__main__":
    main()

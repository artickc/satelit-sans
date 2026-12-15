# Satelit.md Sans

Fontul [Satelit](https://satelit.md) pentru română, rusă, ucraineană și engleză. Un font variabil, grosimi de la 300
la 800, cu cifre tabulare și proporționale și semnele pe care le arată Satelit (€ $ ₴ ₽ « » „ “ — – … № ° ×). Literele
românești ș ț Ș Ț au virgula dedesubt, niciodată sedila.

Nu e desenat de la zero. E o versiune modificată a fontului [Commissioner](https://github.com/kosbarts/Commissioner),
de Kostas Bartsokas, construită din sursa lui, cu axa „flare” fixată la jumătate: un sans umanist, cu capete de linie
ușor evazate. Ce s-a schimbat scrie în `FONTLOG.txt`.

Versiunea în engleză: [README.md](README.md).

## Pe o pagină web

Copiați `fonts/webfonts/` și `css/` pe site, cu aceleași căi relative, și legați CSS-ul:

```html
<link rel="stylesheet" href="css/satelit-sans.css">
<link rel="stylesheet" href="css/fallback.css">
```

```css
body { font-family: "Satelit.md Sans", "Satelit Sans Fallback", system-ui, sans-serif; }
```

`css/satelit-sans.css` încarcă câte un fișier woff2 pentru fiecare alfabet, prin `unicode-range`, așa că pagina descarcă
doar fișierele de care au nevoie literele ei:

| Fișier | Litere | Mărime |
|---|---|---|
| `satelit-sans-latin.woff2` | latina de bază și Latin-1, punctuația, € | 49,0 KB |
| `satelit-sans-ro.woff2` | ă â î ș ț Ă Â Î Ș Ț (și ş ţ pentru textele vechi) | 4,8 KB |
| `satelit-sans-cyrillic.woff2` | rusa, ucraineana (є і ї ґ), №, ₴, ₽ | 36,7 KB |
| `satelit-sans-latin-ext.woff2` | alte litere latine (turcă, poloneză, vietnameză și altele) | 36,4 KB |
| `satelit-sans.woff2` | tot, cu toate funcțiile OpenType | 142 KB |

Preîncărcați fișierele de care are nevoie primul ecran (`latin` mereu, `ro` pe paginile în română, `cyrillic` pe cele
în rusă și ucraineană):

```html
<link rel="preload" href="fonts/webfonts/satelit-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
```

`font-display: swap` arată textul imediat în fontul de rezervă, apoi în Satelit.md Sans. `css/fallback.css` definește
„Satelit Sans Fallback”: Arial-ul sistemului (sau Helvetica, sau Roboto) potrivit la lățimea și înălțimea rândului din
Satelit.md Sans, așa că schimbul nu mișcă niciun rând.

## Pe calculator sau într-o aplicație

- `fonts/variable/SatelitmdSans[wght].ttf`: fontul variabil, toate grosimile de la 300 la 800 într-un fișier.
- `fonts/static/SatelitmdSans-<Weight>.ttf`: Light, Regular, Medium, SemiBold, Bold, ExtraBold, pentru programele
  fără fonturi variabile.

## Fișiere

| Cale | Ce este |
|---|---|
| `sources/commissioner/` | sursa originală (Glyphs 3) la commit-ul `7fbf3f7d18`, cu OFL.txt și AUTHORS.txt ale ei |
| `font.json` | baza, commit-ul ei, axele fixate, grosimile, numele |
| `subsets.json` | subseturile web, intervalele lor unicode și funcțiile OpenType păstrate |
| `build.py` | sursă -> TTF variabil (fontmake) -> axe fixate, nume, metrici, verificări -> TTF statice, woff2, CSS |
| `fallback.py` | măsoară fontul față de Arial și scrie `css/fallback.css` |
| `preview.py` | scrie pagina de previzualizare din sistemul de design Satelit (merge doar în depozitul Satelit) |
| `fonts/`, `css/` | fișierele construite; `fonts/sizes.json` are mărimile woff2 |
| `OFL.txt`, `FONTLOG.txt` | licența și jurnalul schimbărilor față de bază |
| `requirements.txt` | pachetele Python, cu versiuni fixe |

## Construirea

Din acest dosar, într-un mediu virtual separat:

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt    # .venv/bin/python pe Linux și macOS
.venv/Scripts/python build.py --clean
.venv/Scripts/python fallback.py
```

Prima construire durează cam un minut; `build/` păstrează baza compilată (nu e în git), iar `build.py` fără `--clean` o
refolosește. Construirea se oprește când lipsește o literă de care are nevoie Satelit, când ș sau ț au sedilă, când se
pierde `tnum`, `pnum`, `case`, `locl` sau `kern`, ori când o literă nu e în exact un subset web.

## Extinderea

- **O grosime:** Commissioner merge de la 100 la 900. Schimbați `"wght"` și `"static"` în `font.json` și construiți.
- **O limbă pe care Commissioner o desenează deja** (greacă, turcă, poloneză, sârbă chirilică și altele): adăugați un
  subset în `subsets.json` dacă îi trebuie un fișier separat și literele ei în `REQUIRED` din `build.py`, ca o literă
  lipsă să oprească construirea.
- **O literă pe care Commissioner nu o are:** desenați-o în `sources/commissioner/` în fiecare master, cu ancore și
  kerning, și notați-o în `FONTLOG.txt`.
- **O versiune nouă a bazei:** înlocuiți `sources/commissioner/` cu fișierele noi, schimbați `commit` în `font.json`,
  construiți și comparați.

## Licența

SIL Open Font License 1.1 (`OFL.txt`), cu numele de font rezervat „Satelit”.

- Fontul poate fi folosit, studiat, modificat și distribuit, și în lucrări comerciale. Nu poate fi vândut de unul singur.
- O copie modificată nu se poate numi Satelit.md Sans și nu poate folosi numele „Satelit”. Satelit.md dă în `OFL.txt`
  permisiunea scrisă pentru o excepție: copiile care diferă de fișierele publicate doar prin subsetare sau prin
  conversie în alt format (WOFF, WOFF2, TTF, OTF) pot păstra numele Satelit.md Sans. Deci puteți servi propriul subset
  sub acest nume.
- Fiecare copie păstrează rândurile de copyright și licența. Fișierele fontului le au în metadate.
- `css/satelit-sans.css` începe cu un comentariu care numește fontul și sursa lui. Vă rugăm să-l păstrați. E o rugăminte,
  nu o condiție a licenței.

Copyright 2019 The Commissioner Project Authors (https://github.com/kosbarts/Commissioner)
Copyright 2026 Satelit.md (https://satelit.md), with Reserved Font Name "Satelit".

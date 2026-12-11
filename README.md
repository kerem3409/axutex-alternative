# AXUTEX – alternative design (review copy)

Independent alternative to `kerem3409/axutex-site`. The live main site is not affected by this repository.

- Preview: https://kerem3409.github.io/axutex-alternative/
- English is the default language (root), German in `de/`, Turkish in `tr/`.
- All pages carry `noindex, nofollow` during the review period.

Build: `python3 _src/build.py` (needs Python 3 and Pillow). Sources live in `_src/`:
`layout.html`, `pages/*.html`, `copy.py` (new texts EN/DE/TR), `strings.json` (texts from the main site), `katalog.json`, `harita.json`.
Fonts (Archivo, Instrument Serif, SIL OFL) are self-hosted in `fonts/`. Web-optimised images are in `images/alt/`.

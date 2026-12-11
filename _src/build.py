# AXUTEX – alternative premium design. Static site generator.
# Sources in _src/: layout.html (frame), pages/*.html (bodies, pages/_*.html are {{INC:_name}} snippets),
# copy.py (new texts EN/DE/TR), strings.json (texts carried over from the main site), katalog.json, harita.json.
# Run from the repo root:  python3 _src/build.py
# English is the default language (site root); German in de/, Turkish in tr/.
# Every page carries <meta name="robots" content="noindex, nofollow"> during the review period.
import html, json, math, os, re, sys, time
from urllib.parse import quote

BASE = "https://kerem3409.github.io/axutex-alternative/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src")
sys.path.insert(0, SRC)
import importlib.util
_sp = importlib.util.spec_from_file_location('axcopy', os.path.join(SRC, 'copy.py'))
_m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m); K = _m.K

rd = lambda *p: open(os.path.join(SRC, *p), encoding="utf-8").read()
T = json.loads(rd("strings.json"))
LANGS = ("en", "de", "tr")
for k, v in K.items():
    for i, l in enumerate(LANGS):
        T[l][k] = v[i]
KAT = json.loads(rd("katalog.json"))
MAP = json.loads(rd("harita.json"))
LAYOUT = rd("layout.html")
VER = time.strftime("%Y%m%d%H%M")
DIR = {"en": "", "de": "de/", "tr": "tr/"}
LOCALE = {"tr": "tr_TR", "en": "en_GB", "de": "de_DE"}
esc = lambda s: html.escape(s, quote=True)

PAGES = {  # id: (template, nav label key, file per language)
    "home": ("home", "nav_home", {"en": "index.html", "de": "index.html", "tr": "index.html"}),
    "about": ("about", "nav_about", {"en": "about.html", "de": "ueber-uns.html", "tr": "hakkimizda.html"}),
    "fashion": ("fashion", "nav_fashion", {"en": "fashion-private-label.html", "de": "mode-private-label.html", "tr": "moda-ozel-uretim.html"}),
    "workwear": ("workwear", "nav_work", {"en": "corporate-workwear.html", "de": "corporate-berufsbekleidung.html", "tr": "kurumsal-is-elbiseleri.html"}),
    "mfg": ("mfg", "nav_mfg", {"en": "manufacturing.html", "de": "produktion.html", "tr": "uretim.html"}),
    "contact": ("contact", "nav_contact", {"en": "contact.html", "de": "kontakt.html", "tr": "iletisim.html"}),
    "quote": ("quote", "nav_quote", {"en": "request-a-quote.html", "de": "angebot-anfordern.html", "tr": "teklif-al.html"}),
}
NAV = ("home", "about", "fashion", "workwear", "mfg", "contact")

META = {
    "home": {
        "en": ("AXUTEX | Textile Manufacturer in Türkiye – Fashion, Private Label & Workwear", "Textile manufacturer in Aydın, Türkiye since 2009: fashion and private label production, corporate wear and workwear. Small quantities welcome, 20,000 pieces a month, contact person in Germany."),
        "de": ("AXUTEX | Textilhersteller in der Türkei – Mode, Private Label & Berufsbekleidung", "Textilhersteller in Aydın, Türkei, seit 2009: Mode- und Private-Label-Fertigung, Corporate Wear und Berufsbekleidung. Kleine Stückzahlen möglich, 20.000 Teile im Monat, Ansprechpartner in Deutschland."),
        "tr": ("AXUTEX | Türkiye’de Tekstil Üreticisi – Moda, Özel Üretim ve İş Giyimi", "2009’dan beri Aydın’da tekstil üretimi: moda ve markaya özel üretim, kurumsal giyim ve iş elbiseleri. Küçük adetler, aylık 20.000 adet kapasite, Almanya’da irtibat."),
    },
    "about": {
        "en": ("About Us | AXUTEX – Textile Production since 2009", "Textile production since 2009, under the AXUTEX name since 2026. Integrated garment manufacturing in Aydın, Türkiye."),
        "de": ("Über uns | AXUTEX – Textilproduktion seit 2009", "Textilproduktion seit 2009, seit 2026 unter dem Namen AXUTEX. Integrierte Bekleidungsfertigung in Aydın, Türkei."),
        "tr": ("Hakkımızda | AXUTEX – 2009’dan beri tekstil üretimi", "2009’dan beri tekstil üretimi, 2026’dan beri AXUTEX çatısı altında. Aydın’da entegre hazır giyim üretimi."),
    },
    "fashion": {
        "en": ("Fashion & Private Label Manufacturing | AXUTEX, Türkiye", "Womenswear, menswear and brand collections: product development, pattern and sample, embroidery, labels and packing. Stock items with your own label."),
        "de": ("Mode & Private-Label-Fertigung | AXUTEX, Türkei", "Damen-, Herrenmode und Markenkollektionen: Produktentwicklung, Schnitt und Muster, Stickerei, Etiketten und Verpackung. Lagerware mit Ihrem eigenen Label."),
        "tr": ("Moda ve Markaya Özel Üretim | AXUTEX", "Kadın, erkek giyim ve marka koleksiyonları: ürün geliştirme, kalıp ve numune, nakış, etiket ve paketleme. Kendi etiketinizle stok ürünler."),
    },
    "workwear": {
        "en": ("Corporate Wear & Workwear with Your Logo | AXUTEX", "Staff uniforms and workwear for hotels, restaurants and businesses: ready collection with product codes or production for your company, logo embroidered or printed."),
        "de": ("Corporate Wear & Berufsbekleidung mit Logo | AXUTEX", "Personal- und Arbeitskleidung für Hotels, Gastronomie und Unternehmen: fertige Kollektion mit Artikelnummern oder Fertigung für Ihr Unternehmen, Logo gestickt oder gedruckt."),
        "tr": ("Kurumsal Giyim ve İş Elbiseleri | AXUTEX", "Oteller, restoranlar ve işletmeler için personel kıyafetleri ve iş elbiseleri: ürün kodlu hazır koleksiyon veya firmanıza özel üretim, logo nakış veya baskı."),
    },
    "mfg": {
        "en": ("Manufacturing | AXUTEX – Cutting, Embroidery, Sewing, Packing", "From fabric to finished garment in Aydın, Türkiye: product development, cutting, embroidery and print, sewing, quality control and packing. 20,000 pieces a month."),
        "de": ("Produktion | AXUTEX – Zuschnitt, Stickerei, Nähen, Verpackung", "Vom Stoff zum fertigen Kleidungsstück in Aydın, Türkei: Produktentwicklung, Zuschnitt, Stickerei und Druck, Nähen, Qualitätskontrolle und Verpackung. 20.000 Teile im Monat."),
        "tr": ("Üretim | AXUTEX – Kesim, Nakış, Dikim, Paketleme", "Aydın’da kumaştan bitmiş ürüne: ürün geliştirme, kesim, nakış ve baskı, dikim, kalite kontrol ve paketleme. Aylık 20.000 adet."),
    },
    "contact": {
        "en": ("Contact | AXUTEX – Türkiye & Germany", "Contact AXUTEX in Türkiye and Germany by email, phone or WhatsApp."),
        "de": ("Kontakt | AXUTEX – Türkei & Deutschland", "Kontakt zu AXUTEX in der Türkei und in Deutschland per E-Mail, Telefon oder WhatsApp."),
        "tr": ("İletişim | AXUTEX – Türkiye ve Almanya", "Türkiye ve Almanya’da AXUTEX ile e-posta, telefon veya WhatsApp üzerinden iletişime geçin."),
    },
    "quote": {
        "en": ("Request a Quote | AXUTEX", "Send us your model, quantity and target date – we will prepare your quote."),
        "de": ("Angebot anfordern | AXUTEX", "Senden Sie uns Modell, Stückzahl und Wunschtermin – wir erstellen Ihr Angebot."),
        "tr": ("Teklif Alın | AXUTEX", "Modelinizi, adedinizi ve hedef tarihinizi gönderin – teklifinizi hazırlayalım."),
    },
}


def href(page, lang, from_lang):
    up = "" if from_lang == "en" else "../"
    f = PAGES[page][2][lang]
    target = DIR[lang] + ("" if f == "index.html" else f)
    return (up + target) or "./"


def absurl(page, lang):
    f = PAGES[page][2][lang]
    return BASE + DIR[lang] + ("" if f == "index.html" else f)


def catalog(lang):
    t = T[lang]
    tabs = ['<button type="button" class="on" aria-pressed="true" data-c="all">%s</button>' % esc(t["wk_all"])]
    tabs += ['<button type="button" aria-pressed="false" data-c="%s">%s</button>' % (c["id"], esc(c[lang])) for c in KAT["cats"]]
    cards = []
    for it in KAT["items"]:
        c0 = it["colors"][0]
        name = it["name"][lang]
        meta = ""
        if "fabric" in it:
            meta += '<div class="kmeta"><b>%s:</b> %s</div>' % (esc(t["wk_f"]), esc(it["fabric"][lang]))
        if "size" in it:
            meta += '<div class="kmeta"><b>%s:</b> %s</div>' % (esc(t["wk_s"]), esc(it["size"][lang]))
        sw = ""
        if len(it["colors"]) > 1:
            sw = '<div class="sw" role="group" aria-label="%s">%s</div>' % (esc(t["wk_c"]), "".join(
                '<button type="button"%s aria-pressed="%s" title="%s" aria-label="%s" style="background:%s" data-img="{{P}}images/katalog/%s.webp" data-alt="%s"></button>' % (
                    ' class="on"' if i == 0 else "", "true" if i == 0 else "false", esc(c[lang]), esc(c[lang]), c["hex"], c["img"],
                    esc("%s %s – %s" % (it["code"], name, c[lang]))) for i, c in enumerate(it["colors"])))
        cards.append(
            '<article class="kcard" data-cat="%s"><figure><img loading="lazy" width="600" height="720" src="{{P}}images/katalog/%s.webp" alt="%s"></figure>'
            '<div class="kb"><span class="kcode">%s</span><h3>%s</h3><p>%s</p>%s%s<div class="kcol">%s</div>'
            '<a class="lnk" href="{{U:quote}}?urun=%s">%s <i>→</i></a></div></article>' % (
                it["cat"], c0["img"], esc("%s %s – %s" % (it["code"], name, c0[lang])), it["code"], esc(name), esc(it["desc"][lang]),
                meta, sw, esc(c0[lang]) if len(it["colors"]) > 1 else esc(t["wk_c"] + ": " + c0[lang]), it["code"], esc(t["wk_q"])))
    return '<div class="ktabs" role="group">%s</div>\n<div class="kgrid">\n%s\n</div>' % ("".join(tabs), "\n".join(cards))




def reach_map(lang, p, variant):
    t = T[lang]
    W, H = MAP["W"], MAP["H"]
    ox, oy = MAP["origin"]
    cities = MAP["cities"]
    eu = [c["xy"] for c in cities.values() if c["g"] != "tr"]
    angs = sorted(math.atan2(oy - y, x - ox) for x, y in eu)
    mid = (angs[0] + angs[-1]) / 2

    def curve(x, y, group):
        # European routes fan out: the farther from the middle direction, the more a route bows outwards
        dx, dy = x - ox, y - oy
        L = math.hypot(dx, dy)
        k = 0.25 if group == "tr" else 0.06 - 1.1 * (math.atan2(-dy, dx) - mid)
        nx, ny = dy / L, -dx / L
        cx, cy = (ox + x) / 2 - nx * L * k, (oy + y) / 2 - ny * L * k
        return "M%.1f,%.1fQ%.1f,%.1f %.1f,%.1f" % (ox, oy, cx, cy, x, y)

    routes, dots, labels = [], [], []
    for n, (key, c) in enumerate(cities.items()):
        x, y = c["xy"]
        d = curve(x, y, c["g"])
        delay = "%.2fs" % (n * 0.28 % 5.6)
        cls = "rt-base de" if c["g"] in ("de", "tr") else "rt-base"
        routes.append('<path class="%s" d="%s" marker-end="url(#ra)"/><path class="rt-glow" d="%s" pathLength="1000" style="--d:%s"/>' % (cls, d, d, delay))
        dots.append('<circle class="rt-city" cx="%.1f" cy="%.1f" r="%s" style="--d:%s"/>' % (x, y, "5" if c["lvl"] == "big" else "3.6", delay))
        dx, dy, anc = c["off"]
        labels.append('<text class="rt-label %s" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (c["lvl"], x + dx, y + dy, anc, esc(t["m_" + key])))
    labels.append('<text class="rt-label org" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (ox, oy + 30, esc(t["c_or"])))
    svg = ('<svg viewBox="0 0 %d %d" aria-hidden="true"><defs><marker id="ra" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
           '<path d="M1,1L9,5L1,9" fill="none" class="rt-arrow" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>'
           '<g>%s</g><g>%s</g><circle class="rt-ring" cx="%.1f" cy="%.1f" r="7"/><circle class="rt-origin" cx="%.1f" cy="%.1f" r="6"/><g>%s</g></svg>') % (
        W, H, "".join(routes), "".join(dots), ox, oy, ox, oy, "".join(labels))
    return '<div class="reach-map" role="img" aria-label="%s"><img src="%simages/alt/map-%s.svg" alt="" width="%d" height="%d" loading="lazy">%s</div>' % (
        esc(t["re_a"]), p, variant, W, H, svg)




IMPRESSUM = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Impressum und Datenschutz | AXUTEX</title><meta name="robots" content="noindex, nofollow">
<link rel="icon" type="image/png" href="images/favicon.png">
<style>body{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1b2333;background:#fff}
.w{max-width:760px;margin:0 auto;padding:32px 20px 60px}h1{font-size:30px;margin:24px 0 8px}h2{font-size:21px;margin:34px 0 6px}
a{color:#1f3b73}.back{display:inline-block;margin-bottom:8px}img{display:block}</style></head>
<body><div class="w">
<a class="back" href="de/">← Zur Startseite</a>
<img src="images/logo.png" alt="AXUTEX" width="203" height="38">
<h1>Impressum</h1>
<p><b>AXUTEX</b><br>Rechtsform: Limited Şirketi (Gesellschaft mit beschränkter Haftung nach türkischem Recht)<br>Ortaklar Mah. 1424. Sokak No: 38 D<br>09330 Germencik / Aydın<br>Türkei</p>
<p>Telefon (Türkei): <a href="tel:+905367040944">+90 536 704 09 44</a><br>
Ansprechpartner in Deutschland: <a href="tel:+491776066511">+49 177 6066511</a><br>
E-Mail: <a href="mailto:info@axutex.com">info@axutex.com</a></p>

<h1>Datenschutzerklärung</h1>
<h2>Verantwortlicher</h2>
<p>AXUTEX, Ortaklar Mah. 1424. Sokak No: 38 D, 09330 Germencik / Aydın, Türkei, E-Mail: <a href="mailto:info@axutex.com">info@axutex.com</a></p>
<h2>Hosting</h2>
<p>Diese Website wird über GitHub Pages (GitHub, Inc., USA) bereitgestellt. Beim Aufruf der Seiten verarbeitet GitHub technisch notwendige Daten, insbesondere Ihre IP-Adresse, Datum und Uhrzeit des Zugriffs sowie Browserangaben, um die Website auszuliefern und abzusichern. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einem sicheren und stabilen Betrieb). Weitere Informationen: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">Datenschutzerklärung von GitHub</a>.</p>
<h2>Keine Cookies, kein Tracking</h2>
<p>Wir setzen keine Cookies und keine Analyse- oder Tracking-Werkzeuge ein. Ihre Sprachauswahl wird nur im lokalen Speicher Ihres Browsers abgelegt und nicht an uns übertragen.</p>
<h2>Kontaktaufnahme</h2>
<p>Wenn Sie uns per E-Mail, Telefon oder WhatsApp kontaktieren, verarbeiten wir Ihre Angaben (z. B. Name, Firma, Kontaktdaten, Nachricht) zur Bearbeitung Ihrer Anfrage und für mögliche Folgegeschäfte. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO (Anbahnung oder Erfüllung eines Vertrags) bzw. lit. f DSGVO. Das Kontaktformular auf dieser Website übermittelt selbst keine Daten; es öffnet lediglich Ihr E-Mail-Programm oder WhatsApp mit einer vorbereiteten Nachricht. Bei WhatsApp gelten zusätzlich die Datenschutzbestimmungen von WhatsApp Ireland Ltd. (Meta). Wir löschen Ihre Daten, sobald sie für den Zweck nicht mehr erforderlich sind und keine gesetzlichen Aufbewahrungspflichten bestehen.</p>
<h2>Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung und Einschränkung der Verarbeitung, auf Datenübertragbarkeit sowie das Recht, der Verarbeitung zu widersprechen. Wenden Sie sich dazu an <a href="mailto:info@axutex.com">info@axutex.com</a>. Außerdem können Sie sich bei einer Datenschutz-Aufsichtsbehörde beschweren.</p>
<p style="margin-top:40px;color:#5b6475;font-size:14px">Stand: Dezember 2026</p>
</div></body></html>
"""


_dims = {}
def img_dims(m):
    tag, path = m.group(0), m.group(1)
    if " width=" in tag:
        return tag
    full = os.path.join(ROOT, path)
    if path.endswith(".svg") or not os.path.exists(full):
        return tag
    if path not in _dims:
        from PIL import Image
        _dims[path] = Image.open(full).size
    w, h = _dims[path]
    return tag[:-1] + ' width="%d" height="%d">' % (w, h)


def render(page, lang):
    tpl, _, files = PAGES[page]
    t = T[lang]
    p = "" if lang == "en" else "../"
    body = rd("pages", tpl + ".html")
    body = re.sub(r"\{\{INC:(\w+)\}\}", lambda m: rd("pages", m.group(1) + ".html"), body)
    if page != "home":  # section numbers belong to the home page story only
        body = re.sub(r'<span class="no">\d+</span> ', "", body)
    if "{{CATALOG}}" in body:
        body = body.replace("{{CATALOG}}", catalog(lang))
    if "{{MAP}}" in body:
        body = body.replace("{{MAP}}", reach_map(lang, p, "dark" if page == "mfg" else "light"))
    s = LAYOUT.replace("{{BODY}}", body)

    nav = "".join('<a href="{{U:%s}}"%s>%s</a>' % (n, ' aria-current="page"' if n == page else "", esc(t[PAGES[n][1]])) for n in NAV)
    nav += '<a class="nav-q" href="{{U:quote}}"%s>%s</a>' % (' aria-current="page"' if page == "quote" else "", esc(t["nav_quote"]))
    foot = "".join('<li><a href="{{U:%s}}">%s</a></li>' % (n, esc(t[PAGES[n][1]])) for n in NAV + ("quote",))
    sw = '<div class="lang" role="group" aria-label="%s">%s</div>' % (esc(t["lang"]), "".join(
        '<span aria-current="true">%s</span>' % l.upper() if l == lang else
        '<a data-l="%s" href="%s" hreflang="%s" lang="%s">%s</a>' % (l, href(page, l, lang), l, l, l.upper()) for l in LANGS))

    title, desc = META[page][lang]
    alts = "\n".join('<link rel="alternate" hreflang="%s" href="%s">' % (l, absurl(page, l)) for l in LANGS)
    extra = [
        '<link rel="canonical" href="%s">' % absurl(page, lang), alts,
        '<link rel="alternate" hreflang="x-default" href="%s">' % absurl(page, "en"),
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="AXUTEX">',
        '<meta property="og:title" content="%s">' % esc(title),
        '<meta property="og:description" content="%s">' % esc(desc),
        '<meta property="og:url" content="%s">' % absurl(page, lang),
        '<meta property="og:image" content="%simages/hero.jpg">' % BASE,
        '<meta property="og:locale" content="%s">' % LOCALE[lang],
    ]
    if page == "home":
        extra.append('<script type="application/ld+json">%s</script>' % json.dumps({
            "@context": "https://schema.org", "@type": "Organization", "name": "AXUTEX", "url": BASE,
            "logo": BASE + "images/logo.png", "email": "info@axutex.com", "foundingDate": "2026",
            "address": {"@type": "PostalAddress", "streetAddress": "Ortaklar Mah. 1424. Sokak No: 38 D", "postalCode": "09330",
                        "addressLocality": "Germencik", "addressRegion": "Aydın", "addressCountry": "TR"},
            "contactPoint": [{"@type": "ContactPoint", "telephone": "+90-536-704-0944", "contactType": "sales", "areaServed": "TR"},
                             {"@type": "ContactPoint", "telephone": "+49-177-6066511", "contactType": "sales", "areaServed": "DE",
                              "availableLanguage": ["German", "English"]}]}, ensure_ascii=False))
    if lang == "en":  # first visit from a German or Turkish browser -> same page in that language (not for crawlers)
        extra.append('<script>try{var s=localStorage.getItem("axl");if(!s&&!/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent))'
                     's=(navigator.language||"").slice(0,2);var u={de:"%s",tr:"%s"}[s];if(u)location.replace(u+location.search+location.hash)}catch(x){}</script>'
                     % (href(page, "de", "en"), href(page, "tr", "en")))

    if lang == "tr":  # Turkish visitors: WhatsApp first
        s = s.replace('<button class="btn btn-ink" type="submit" id="sm">', '<button class="btn btn-line" style="order:2" type="submit" id="sm">')
        s = s.replace('<button class="btn btn-line" type="submit" id="sw">', '<button class="btn btn-ink" style="order:1" type="submit" id="sw">')

    ax = {k: t[k] for k in ("wg", "we", "ms", "wq", "f_lab_a", "f_lab_q")}
    rep = {
        "{{LANG}}": lang, "{{PAGE}}": page, "{{TITLE}}": esc(title), "{{DESC}}": esc(desc), "{{HEAD_EXTRA}}": "\n".join(extra),
        "{{NAV}}": nav, "{{FOOTNAV}}": foot, "{{LANGSW}}": sw, "{{VER}}": VER,
        "{{WATXT}}": html.escape(quote(t["wat"])),
        "{{AXJSON}}": json.dumps(ax, ensure_ascii=False).replace("</", "<\\/"),
        "{{U:imp}}": p + "impressum.html",
    }
    for k, v in rep.items():
        s = s.replace(k, v)
    s = re.sub(r"\{\{U:(\w+)\}\}", lambda m: href(m.group(1), lang, lang), s)
    s = re.sub(r"\{\{T:(\w+)\}\}", lambda m: esc(t[m.group(1)]), s)
    s = s.replace("{{P}}", p)
    s = re.sub(r'<img [^>]*?src="(?:\.\./)?(images/[^"?]+)"[^>]*>', img_dims, s)
    left = re.findall(r"\{\{[^}]*\}\}", s)
    assert not left, (page, lang, left[:5])
    return s


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


for page, (_, _, files) in PAGES.items():
    for lang in LANGS:
        write(DIR[lang] + files[lang], render(page, lang))
write("impressum.html", IMPRESSUM)
urls = "".join("<url><loc>%s</loc></url>\n" % absurl(pg, l) for pg in PAGES for l in LANGS)
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
write(".nojekyll", "")
print("built %d pages + impressum, sitemap, robots" % (len(PAGES) * len(LANGS)))

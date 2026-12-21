# AXUTEX site build. Sources live in _src/:
#   layout.html            shared page frame (header, footer, scripts)
#   pages/*.html           page bodies; pages/_*.html are snippets used as {{INC:_name}}
#   strings.json           every text in TR / EN / DE (data-t="key" in templates)
#   katalog.json           workwear collection (AXU codes)
#   harita.json            projected points for the Europe shipping map
# Run from the repo root:  python3 _src/build.py
# When the domain moves to axutex.com, change BASE and rebuild.
import html, json, math, os, re, time

BASE = "https://kerem3409.github.io/axutex-site/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src")
rd = lambda *p: open(os.path.join(SRC, *p), encoding="utf-8").read()
T = json.loads(rd("strings.json"))
KAT = json.loads(rd("katalog.json"))
MAP = json.loads(rd("harita.json"))
URN = json.loads(rd("urunler.json"))  # products shown on the products page
LAYOUT = rd("layout.html")
VER = time.strftime("%Y%m%d%H%M")
LANGS = ("tr", "en", "de")
DIR = {"tr": "", "en": "en/", "de": "de/"}
LOCALE = {"tr": "tr_TR", "en": "en_GB", "de": "de_DE"}
esc = lambda s: html.escape(s, quote=True)

PAGES = {  # id: (template, nav label key, file name per language)
    "home": ("home", "n0", {"tr": "index.html", "en": "index.html", "de": "index.html"}),
    "products": ("products", "n5", {"tr": "urunler.html", "en": "products.html", "de": "produkte.html"}),
    "workwear": ("workwear", "nw", {"tr": "is-elbiseleri.html", "en": "workwear.html", "de": "arbeitskleidung.html"}),
    "about": ("about", "n6", {"tr": "hakkimizda.html", "en": "about.html", "de": "ueber-uns.html"}),
    "contact": ("contact", "n4", {"tr": "iletisim.html", "en": "contact.html", "de": "kontakt.html"}),
}
NAV = ("home", "products", "workwear", "about", "contact")

META = {
    "home": {
        "tr": ("AXUTEX | Tekstil Üretimi · Aydın", "AXUTEX: Aydın’da kesim, nakış, dikim, ütü ve paketleme. Markalara özel üretim, marka geliştirme ve kurumlara özel iş kıyafetleri. Küçük adetler, aylık 20.000 adet kapasite."),
        "en": ("AXUTEX | Clothing Manufacturer in Türkiye – Private Label & Workwear", "Clothing manufacturer in Aydın, Türkiye: private label and contract manufacturing, cutting, embroidery, sewing and packing, custom workwear and stock products. Small quantities welcome."),
        "de": ("AXUTEX | Bekleidungshersteller in der Türkei – Private Label & Lohnfertigung", "Bekleidungshersteller in Aydın, Türkei: Private Label und Lohnfertigung, Zuschnitt, Stickerei, Nähen und Verpackung, individuelle Arbeitskleidung und Lagerware. Kleine Stückzahlen möglich, Ansprechpartner in Deutschland."),
    },
    "products": {
        "tr": ("Ürünlerimiz | AXUTEX Tekstil Üretimi", "Tişört, sweatshirt, alt giyim ve takımlar; renkler ve kumaş detayları. Stoktan etiketsiz veya kendi etiketinizle hemen teslim ürünler."),
        "en": ("Products | AXUTEX Clothing Manufacturer in Türkiye", "T-shirts, sweatshirts, bottoms and sets with colours and fabric details. Stock items without a label or with your own label, ready to ship."),
        "de": ("Produkte | AXUTEX Bekleidungshersteller in der Türkei", "T-Shirts, Sweatshirts, Hosen und Sets mit Farben und Stoffdetails. Lagerware ohne Label oder mit Ihrem eigenen Label, sofort lieferbar."),
    },
    "workwear": {
        "tr": ("İş Elbiseleri | Kurumlara Özel İş Kıyafetleri · AXUTEX", "Kurumlara ve özel işletmelere iş elbiseleri: polo, tişört, polar, yelek, softshell ve iş güvenliği ürünleri. Logo nakış ve baskı, firmaya özel üretim."),
        "en": ("Workwear with Your Logo | AXUTEX, Türkiye", "Workwear for institutions and businesses: polos, T-shirts, fleece, vests, softshell and hi-vis. Logo embroidery and printing, made-to-order production."),
        "de": ("Arbeitskleidung mit Logo aus der Türkei | AXUTEX", "Arbeitskleidung für Institutionen und Unternehmen: Poloshirts, T-Shirts, Fleece, Westen, Softshell und Warnschutz. Logo gestickt oder gedruckt, individuelle Fertigung."),
    },
    "about": {
        "tr": ("Hakkımızda | AXUTEX · 2009’dan beri tekstil üretimi", "2009’dan bu yana tekstil üretimi. Aydın’daki tesisimizde markalara özel üretim, toptan satış ve iş kıyafetleri; aylık 20.000 adet kapasite."),
        "en": ("About us | AXUTEX, textile production since 2009", "Textile production since 2009. Private label manufacturing, wholesale and workwear at our facility in Aydın, Türkiye; 20,000 pieces a month."),
        "de": ("Über uns | AXUTEX, Textilproduktion seit 2009", "Textilproduktion seit 2009. Private-Label-Fertigung, Großhandel und Arbeitskleidung in unserem Werk in Aydın, Türkei; 20.000 Teile pro Monat."),
    },
    "contact": {
        "tr": ("İletişim ve Teklif | AXUTEX", "Modelinizi ve adedinizi yazın, teklifinizi hazırlayalım. E-posta, telefon ve WhatsApp; Almanya’da irtibat kişisi."),
        "en": ("Contact & Quote | AXUTEX", "Send us your model and quantity and we will prepare a quote. Email, phone and WhatsApp; contact person in Germany."),
        "de": ("Kontakt & Angebot | AXUTEX", "Senden Sie uns Modell und Stückzahl, wir erstellen Ihr Angebot. E-Mail, Telefon und WhatsApp; Ansprechpartner in Deutschland."),
    },
}


def href(page, lang, from_lang):
    """Relative link from a page in from_lang to `page` in `lang`."""
    up = "" if from_lang == "tr" else "../"
    f = PAGES[page][2][lang]
    target = DIR[lang] + ("" if f == "index.html" else f)
    return up + target if (up + target) else "./"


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
            '<a class="btn" href="{{U:contact}}?urun=%s">%s</a></div></article>' % (
                it["cat"], c0["img"], esc("%s %s – %s" % (it["code"], name, c0[lang])), it["code"], esc(name), esc(it["desc"][lang]),
                meta, sw, esc(c0[lang]) if len(it["colors"]) > 1 else esc(t["wk_c"] + ": " + c0[lang]), it["code"], esc(t["wk_q"])))
    return '<div class="ktabs" role="group">%s</div>\n<div class="kgrid">\n%s\n</div>' % ("".join(tabs), "\n".join(cards))


def products(lang):
    t = T[lang]
    img = lambda n: "{{P}}images/urunler/" + n
    cat = {c["id"]: c[lang] for c in URN["cats"]}
    tabs = ['<button type="button" class="on" aria-pressed="true" data-c="all">%s</button>' % esc(t["u_all"])]
    tabs += ['<button type="button" aria-pressed="false" data-c="%s">%s</button>' % (k, esc(v)) for k, v in cat.items()]
    cards, data = [], {}
    for it in URN["items"]:
        i, name = it["id"], it["name"][lang]
        meta = ""
        if it["colors"]:
            meta = '<span class="uk-meta">%s<small>%d %s</small></span>' % (
                "".join('<i style="background:%s"></i>' % c["hex"] for c in it["colors"][:8]), len(it["colors"]), esc(t["u_colors"]))
        badge = '<span class="uk-badge">%s</span>' % esc(t["u_stock"]) if it["stock"] else ""
        cards.append(
            '<button type="button" class="uk-card" id="%s" data-id="%s" data-cat="%s">%s<img loading="lazy" width="600" height="720" src="%s" alt="%s">'
            '<span class="uk-body"><span class="uk-cat">%s</span><span class="uk-name">%s</span>%s</span></button>' % (
                i, i, it["cat"], badge, img(it["card"]), esc(name), esc(cat[it["cat"]]), esc(name), meta))
        data[i] = {
            "cat": cat[it["cat"]], "name": name, "desc": it["desc"][lang], "note": it["note"][lang] if it["note"] else "",
            "specs": [[a[lang], b[lang]] for a, b in it["specs"]], "imgs": [img(n) for n in it["imgs"]],
            "colors": [{"name": c["name"][lang], "hex": c["hex"], "imgs": [img(n) for n in c["imgs"]]} for c in it["colors"]]}
    js = json.dumps({"msg": t["u_msg"], "colour": t["u_colour"], "p": data}, ensure_ascii=False).replace("</", "<\\/")
    return ('<div class="uk-tabs" role="group">%s</div>\n<div class="uk-grid">\n%s\n</div>\n'
            '<dialog id="uk-dlg" aria-labelledby="uk-n"><button type="button" class="uk-x" aria-label="%s">×</button>'
            '<div class="uk-gal"><img id="uk-img" src="data:," alt=""><div id="uk-th"></div></div>'
            '<div class="uk-info"><span class="uk-cat" id="uk-c"></span><h2 id="uk-n"></h2><p id="uk-d"></p>'
            '<p id="uk-cl" class="uk-cl"></p><div id="uk-sw"></div><dl id="uk-s"></dl><p id="uk-no" class="uk-note"></p>'
            '<a class="btn" id="uk-wa" target="_blank" rel="noopener">%s</a> <a class="uk-form" href="{{U:contact}}">%s</a></div></dialog>\n'
            '<script type="application/json" id="uk-data">%s</script>') % (
        "".join(tabs), "\n".join(cards), esc(t["u_close"]), esc(t["u_wa"]), esc(t["u_form"]), js)


def reach_map(lang, p):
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
           '<path d="M1,1L9,5L1,9" fill="none" stroke="#7ff0f8" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>'
           '<g>%s</g><g>%s</g><circle class="rt-ring" cx="%.1f" cy="%.1f" r="7"/><circle class="rt-origin" cx="%.1f" cy="%.1f" r="6"/><g>%s</g></svg>') % (
        W, H, "".join(routes), "".join(dots), ox, oy, ox, oy, "".join(labels))
    return '<div class="reach-map" role="img" aria-label="%s"><img src="%simages/avrupa-harita.svg" alt="" width="%d" height="%d" loading="lazy">%s</div>' % (
        esc(t["re_a"]), p, W, H, svg)


IMPRESSUM = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Impressum und Datenschutz | AXUTEX</title><meta name="robots" content="noindex">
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

def render(page, lang):
    tpl, _, files = PAGES[page]
    t = T[lang]
    p = "" if lang == "tr" else "../"
    body = rd("pages", tpl + ".html")
    body = re.sub(r"\{\{INC:(\w+)\}\}", lambda m: rd("pages", m.group(1) + ".html"), body)
    if "{{CATALOG}}" in body:
        body = body.replace("{{CATALOG}}", catalog(lang))
    if "{{URUNLER}}" in body:
        body = body.replace("{{URUNLER}}", products(lang))
    if "{{MAP}}" in body:
        body = body.replace("{{MAP}}", reach_map(lang, p))
    s = LAYOUT.replace("{{BODY}}", body)

    nav = "".join('<a href="{{U:%s}}"%s>%s</a>' % (n, ' class="active" aria-current="page"' if n == page else "", esc(t[PAGES[n][1]])) for n in NAV)
    foot = "".join('<li><a href="{{U:%s}}">%s</a></li>' % (n, esc(t[PAGES[n][1]])) for n in NAV)
    sw = '<div class="header-lang" role="group" aria-label="Language">%s</div>' % "".join(
        '<span class="is-current" aria-current="true">%s</span>' % l.upper() if l == lang else
        '<a data-l="%s" href="%s" hreflang="%s" lang="%s">%s</a>' % (l, href(page, l, lang), l, l, l.upper()) for l in LANGS)

    title, desc = META[page][lang]
    alts = "\n".join('<link rel="alternate" hreflang="%s" href="%s">' % (l, absurl(page, l)) for l in LANGS)
    extra = [
        '<link rel="canonical" href="%s">' % absurl(page, lang), alts,
        '<link rel="alternate" hreflang="x-default" href="%s">' % absurl(page, "tr"),
        '<meta property="og:type" content="website">',
        '<meta property="og:title" content="%s">' % esc(title),
        '<meta property="og:description" content="%s">' % esc(desc),
        '<meta property="og:url" content="%s">' % absurl(page, lang),
        '<meta property="og:image" content="%simages/hero.jpg">' % BASE,
        '<meta property="og:locale" content="%s">' % LOCALE[lang],
    ]
    if lang == "tr":  # first visit from a German/English browser -> same page in that language (not for crawlers)
        extra.append('<script>try{var s=localStorage.getItem("axl");if(!s&&!/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent))'
                     's=(navigator.language||"").slice(0,2);var u={en:"%s",de:"%s"}[s];if(u)location.replace(u+location.search+location.hash)}catch(x){}</script>'
                     % (href(page, "en", "tr"), href(page, "de", "tr")))

    tr_first = lang == "tr"   # Turkish visitors: WhatsApp first; others: e-mail first
    s = s.replace('<button class="btn" type="submit" id="sm"', '<button class="%s" style="order:%d" type="submit" id="sm"' % ("btn alt2" if tr_first else "btn", 2 if tr_first else 1))
    s = s.replace('<button class="btn alt2" type="submit" id="sw"', '<button class="%s" style="order:%d" type="submit" id="sw"' % ("btn" if tr_first else "btn alt2", 1 if tr_first else 2))

    ax = {k: t[k] for k in ("wg", "we", "ms", "wq")}
    rep = {
        "{{LANG}}": lang, "{{TITLE}}": esc(title), "{{DESC}}": esc(desc), "{{HEAD_EXTRA}}": "\n".join(extra),
        "{{NAV}}": nav, "{{FOOTNAV}}": foot, "{{LANGSW}}": sw, "{{VER}}": VER,
        "{{TEL}}": "+491776066511" if lang == "de" else "+905367040944",
        "{{WATXT}}": html.escape(__import__("urllib.parse").parse.quote(t["wat"])),
        "{{AXJSON}}": json.dumps(ax, ensure_ascii=False).replace("</", "<\\/"),
        "{{U:imp}}": p + "impressum.html",
    }
    for k, v in rep.items():
        s = s.replace(k, v)
    s = re.sub(r"\{\{U:(\w+)\}\}", lambda m: href(m.group(1), lang, lang), s)
    s = re.sub(r"\{\{T:(\w+)\}\}", lambda m: esc(t[m.group(1)]), s)
    s = s.replace("{{P}}", p)
    # prerender texts and image alt texts
    s = re.sub(r'(<(\w+)[^>]*\sdata-t="(\w+)"[^>]*>)(</\2>)', lambda m: m.group(1) + html.escape(t[m.group(3)], quote=False) + m.group(4), s)
    s = re.sub(r'alt="" data-alt="(\w+)"', lambda m: 'alt="AXUTEX – %s"' % esc(t[m.group(1)]), s)
    left = re.findall(r"\{\{[^}]*\}\}|data-t=\"\w+\"></", s)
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
print("built %d pages + impressum, sitemap, robots" % (len(PAGES) * len(LANGS)))

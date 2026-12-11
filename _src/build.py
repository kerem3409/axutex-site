# AXUTEX site build: _src/index.html (template) -> index.html (TR), en/index.html, de/index.html,
# impressum.html, sitemap.xml, robots.txt.  Run from the repo root:  python3 _src/build.py
# When the domain moves to axutex.com, change BASE and rebuild.
import html, json, os, re

BASE = "https://kerem3409.github.io/axutex-site/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(ROOT, "_src", "index.html"), encoding="utf-8").read()

META = {
    "tr": ("AXUTEX | Tekstil Üretimi · Aydın",
           "AXUTEX: Aydın’da kesim, nakış, dikim, ütü ve paketleme. Markalara özel üretim, marka geliştirme ve kurumlara özel iş kıyafetleri. Küçük adetler, aylık 20.000 adet kapasite."),
    "en": ("AXUTEX | Clothing Manufacturer in Türkiye – Private Label & Workwear",
           "Clothing manufacturer in Aydın, Türkiye: private label and contract manufacturing, cutting, embroidery, sewing and packing, custom workwear and stock products. Small quantities welcome."),
    "de": ("AXUTEX | Bekleidungshersteller in der Türkei – Private Label & Lohnfertigung",
           "Bekleidungshersteller in Aydın, Türkei: Private Label und Lohnfertigung, Zuschnitt, Stickerei, Nähen und Verpackung, individuelle Arbeitskleidung und Lagerware. Kleine Stückzahlen möglich, Ansprechpartner in Deutschland."),
}
PATH = {"tr": "", "en": "en/", "de": "de/"}
LOCALE = {"tr": "tr_TR", "en": "en_GB", "de": "de_DE"}


def dictionary():
    """Read the T={tr:{...},en:{...},de:{...}} object from the template's script."""
    body = re.search(r"var T=\{(.*?)\n\};", SRC, re.S).group(1)
    out = {}
    for lang in ("tr", "en", "de"):
        m = re.search(r"(?m)^" + lang + r":\{(.*?)\}(?:,\s*$|\s*$)", body + "\n", re.S)
        obj = re.sub(r"([{,]\s*)([A-Za-z0-9]+):", r'\1"\2":', "{" + m.group(1) + "}")
        out[lang] = json.loads(obj)
    return out


T = dictionary()


def page(lang):
    p = "" if lang == "tr" else "../"
    s = SRC
    t = T[lang]
    # prerender every translated element and the image alt texts
    s = re.sub(r'(<(\w+)[^>]*\sdata-t="(\w+)"[^>]*>)(</\2>)',
               lambda m: m.group(1) + html.escape(t[m.group(3)], quote=False) + m.group(4), s)
    s = re.sub(r'alt="" data-alt="(\w+)"', lambda m: 'alt="AXUTEX – %s"' % html.escape(t[m.group(1)]), s)
    alt = "\n".join('<link rel="alternate" hreflang="%s" href="%s%s">' % (l, BASE, PATH[l]) for l in PATH)
    extra = [
        '<link rel="canonical" href="%s%s">' % (BASE, PATH[lang]),
        alt,
        '<link rel="alternate" hreflang="x-default" href="%s">' % BASE,
        '<meta property="og:type" content="website">',
        '<meta property="og:title" content="%s">' % html.escape(META[lang][0]),
        '<meta property="og:description" content="%s">' % html.escape(META[lang][1]),
        '<meta property="og:url" content="%s%s">' % (BASE, PATH[lang]),
        '<meta property="og:image" content="%simages/hero.jpg">' % BASE,
        '<meta property="og:locale" content="%s">' % LOCALE[lang],
    ]
    if lang == "tr":  # first visit from a German/English browser -> that language's page (not for crawlers)
        extra.append('<script>try{var s=localStorage.getItem("axl");if(!s&&!/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent))'
                     's=(navigator.language||"").slice(0,2);if(s==="de"||s==="en")location.replace(s+"/"+location.hash)}catch(x){}</script>')
    rep = {
        "{{LANG}}": lang, "{{TITLE}}": html.escape(META[lang][0]), "{{DESC}}": html.escape(META[lang][1]),
        "{{HEAD_EXTRA}}": "\n".join(extra), "{{P}}": p,
        "{{U_tr}}": p or "./", "{{U_en}}": p + "en/", "{{U_de}}": p + "de/", "{{U_imp}}": p + "impressum.html",
    }
    for k, v in rep.items():
        s = s.replace(k, v)
    assert "{{" not in s, re.findall(r"\{\{\w+\}\}", s)
    return s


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


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


write("index.html", page("tr"))
write("en/index.html", page("en"))
write("de/index.html", page("de"))
write("impressum.html", IMPRESSUM)
urls = "".join("<url><loc>%s%s</loc></url>\n" % (BASE, PATH[l]) for l in PATH)
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % BASE)
print("built: index.html, en/, de/, impressum.html, sitemap.xml, robots.txt")

"""Sistemazioni SEO su tutte le pagine del mockup, senza cambiare l'aspetto.

Uso: python3 tools/seo.py   (lo lancia anche finalize.py alla fine)

- toglie il primo blocco di meta (descrizione/og/twitter) lasciato da un vecchio plugin:
  sul live ogni pagina ne ha due, vale quello di Rank Math che viene dopo <title>
- rimette il canonical con l'indirizzo definitivo
- titolo e descrizione giusti per le pagine legali (sul live erano copiati da Contact)
- un solo H1 per pagina: cambia solo il tag dei titoli elencati in HEADINGS.
  Lo stile resta identico: tools/seo_css.js misura cosa cambierebbe (di solito l'interlinea)
  e lo salva in tools/seo-css.json, che qui viene inserito come CSS della pagina.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://www.thebreathworkway.com/'

# (pagina, inizio del testo, tag attuale, tag nuovo)
HEADINGS = [
    # articoli e pagine legali: il titolo della pagina era H2 e mancava l'H1
    ('behind-the-guilt-of-slowing-down', 'Guilt of Slowing Down is not', 'h2', 'h1'),
    ('breathwork-for-stress-and-anxiety-science', 'Breathwork for Stress and Anxiety:', 'h2', 'h1'),
    ('breathwork-vs-meditation-for-executives', 'Breathwork vs Meditation:', 'h2', 'h1'),
    ('privacy-policy', 'Privacy Policy', 'h2', 'h1'),
    ('cookies-policy', 'Cookie Policy', 'h2', 'h1'),
    ('terms-conditions', 'Terms &amp; Conditions', 'h2', 'h1'),
    # Corporate Breathwork aveva 8 H1
    ('corporate-breathwork', 'Breathwork for Companies', 'h1', 'h2'),
    ('corporate-breathwork', 'SINGLE SESSION', 'h1', 'h3'),
    ('corporate-breathwork', 'DEEP IMMERSION', 'h1', 'h3'),
    ('corporate-breathwork', 'WEEKLY RESET PROGRAM', 'h1', 'h3'),
    ('corporate-breathwork', 'ONE DAY FORMAT', 'h1', 'h3'),
    ('corporate-breathwork', 'MULTI-DAY FORMAT', 'h1', 'h3'),
    ('corporate-breathwork', 'questions', 'h1', 'h2'),
    # due H1 nella stessa pagina
    ('breathwork-lisbon', 'The Breathwork Way Offerings', 'h1', 'h2'),
    ('retreats-events', 'FEATURED RETREAT - RITIRI ITINERANTI', 'h1', 'h2'),
    # titoli degli articoli in Insights: erano H6 (salto di livelli)
    ('insights', 'The Guilt of Slowing Down', 'h6', 'h2'),
    ('insights', 'Breathwork for Stress and Anxiety', 'h6', 'h2'),
    ('insights', 'Breathwork vs Meditation', 'h6', 'h2'),
]

META = {
    'privacy-policy': ('Privacy Policy | The Breathwork Way',
                       'Privacy Policy of The Breathwork Way: what personal data is collected, how it is used and how it is protected.'),
    'cookies-policy': ('Cookie Policy | The Breathwork Way',
                       'Cookie Policy of The Breathwork Way: which cookies the website uses and how you can manage them.'),
    'terms-conditions': ('Terms & Conditions | The Breathwork Way',
                         'Terms and Conditions for using The Breathwork Way website, sessions, digital products and online courses.'),
}


def pages():
    yield 'home', os.path.join(ROOT, 'index.html')
    for d in sorted(os.listdir(ROOT)):
        f = os.path.join(ROOT, d, 'index.html')
        if os.path.isfile(f) and d not in ('assets', 'tools', 'it', 'es', 'dist', 'standalone', 'breathwork-for-athletes', '2027-journaling'):
            yield d, f


def fix_head(slug, t):
    hi = t.index('</head>')
    head, rest = t[:hi], t[hi:]
    ti = head.find('<title>')
    # blocco doppio prima di <title> (solo se dopo c'è quello buono di Rank Math)
    if ti > 0 and 'name="description"' in head[ti:]:
        pre = re.sub(r'<meta\b[^>]*(name="description"|property="og:[^"]*"|name="twitter:[^"]*")[^>]*>', '', head[:ti])
        head = pre + head[ti:]
    # canonical
    head = re.sub(r'<link\b[^>]*rel="canonical"[^>]*>', '', head)
    url = LIVE if slug == 'home' else LIVE + slug + '/'
    head = head.replace('</title>', '</title><link rel="canonical" href="%s">' % url, 1)
    if slug in META:
        title, desc = META[slug]
        te, de = html.escape(title, quote=True), html.escape(desc, quote=True)
        head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % te, head, count=1)
        head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + de, head)
        head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', r'\g<1>' + te, head)
        head = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*', r'\g<1>' + de, head)
    return head + rest


def fix_headings(slug, t):
    n = 0
    for pg, txt, old, new in HEADINGS:
        if pg != slug:
            continue
        n += 1
        cls = 'tbw-hfix-%d' % n
        if cls in t:
            continue
        m = None
        for m in re.finditer(r'<%s\b([^>]*)>(.*?)</%s>' % (old, old), t, re.S):
            text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(2))).strip()
            if text.startswith(txt):
                break
        else:
            raise SystemExit('titolo non trovato: %s %s' % (slug, txt))
        attrs = m.group(1)
        if 'class="' in attrs:
            attrs = attrs.replace('class="', 'class="%s ' % cls, 1)
        else:
            attrs += ' class="%s"' % cls
        attrs += ' data-tbw-orig="%s"' % old
        t = t[:m.start()] + '<%s%s>%s</%s>' % (new, attrs, m.group(2), new) + t[m.end():]
    return t


# solo Antonio e Archivo: gli altri font (vecchi stili WordPress) diventano Archivo
OLD_FONTS = r"Cormorant Garamond|Cormorant|Assistant|Inter|Lato|Lora|Montserrat|Open Sans|Roboto"
TEXT_FONTS = re.compile(r"^\s*[\"']?(Antonio|Archivo|%s)[\"']?\s*$" % OLD_FONTS, re.I)
FONT_FACES = """@font-face{font-family:Antonio;font-style:normal;font-display:swap;font-weight:100 700;src:url("{up}assets/fonts/antonio-latin-wght-normal.woff2") format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:Antonio;font-style:normal;font-display:swap;font-weight:100 700;src:url("{up}assets/fonts/antonio-latin-ext-wght-normal.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Archivo;font-style:normal;font-display:swap;font-weight:100 900;src:url("{up}assets/fonts/archivo-latin-wght-normal.woff2") format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:Archivo;font-style:normal;font-display:swap;font-weight:100 900;src:url("{up}assets/fonts/archivo-latin-ext-wght-normal.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Archivo;font-style:italic;font-display:swap;font-weight:100 900;src:url("{up}assets/fonts/archivo-latin-wght-italic.woff2") format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:Archivo;font-style:italic;font-display:swap;font-weight:100 900;src:url("{up}assets/fonts/archivo-latin-ext-wght-italic.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
"""


def fix_fonts(slug, t):
    up = '' if slug == 'home' else '../'
    def face(m):
        fam = re.search(r'font-family:\s*([^;]+);', m.group(0))
        return '' if fam and TEXT_FONTS.match(fam.group(1)) else m.group(0)
    t = re.sub(r'@font-face\s*\{[^}]*\}\n?', face, t)
    def decl(m):
        return re.sub(r'(?<![\w-])(%s)(?![\w-])' % OLD_FONTS, 'Archivo', m.group(0), flags=re.I)
    t = re.sub(r'font-family\s*:(?:[^;}"<]|"[^"]*"|&quot;)*', decl, t)
    t = re.sub(r'<style id="tbw-fonts">.*?</style>', '', t, flags=re.S)
    t = t.replace('<style id="tbw-used-css">', '<style id="tbw-fonts">%s</style><style id="tbw-used-css">' % FONT_FACES.replace('{up}', up), 1)
    return t


MEDIA_RE = re.compile(r'(?:https?:)?//(?:www\.)?thebreathworkway\.com/wp-content/(uploads|plugins)/([^"\'\s)<>,]+)')


def fix_media(slug, t):
    """immagini nel repo (assets/media): solo quelle usate davvero, copiate una volta"""
    up = '' if slug == 'home' else '../'
    def rep(m):
        rel = m.group(2) if m.group(1) == 'uploads' else 'plugins/' + m.group(2)
        if not os.path.exists(os.path.join(ROOT, 'assets', 'media', rel.replace('&amp;', '&'))):
            return m.group(0)
        start = m.start()
        # nei meta (og:image, twitter:image) serve l'indirizzo completo
        before = t[max(0, start - 60):start]
        if 'content="' in before.split('<')[-1]:
            return LIVE + 'assets/media/' + rel
        return up + 'assets/media/' + rel
    return MEDIA_RE.sub(rep, t)


LD_RENAMED = {'cookie-policy-copy': 'privacy-policy', 'contact-copy': 'cookies-policy', 'terms-conditions-2': 'terms-conditions',
              'behind-the-guild-of-slowing-down': 'behind-the-guilt-of-slowing-down', 'category/uncategorized': 'insights'}
SAME_AS = ['https://www.instagram.com/thebreathworkway/', 'https://www.youtube.com/@thebreathworkway', 'https://www.linkedin.com/in/cancognifabio/']


def fix_ld(slug, t):
    """dati strutturati per Google (da Rank Math, ripuliti: indirizzi nuovi, immagini locali, niente ricerca WordPress)"""
    t = re.sub(r'<script[^>]*id="tbw-ld"[^>]*>.*?</script>', '', t, flags=re.S)
    f = os.path.join(ROOT, 'tools', 'ld', slug + '.json')
    if not os.path.exists(f):
        return t
    txt = open(f, encoding='utf-8').read()
    for a, b in LD_RENAMED.items():
        txt = txt.replace(LIVE + a + '/', LIVE + b + '/')
    txt = txt.replace('wp-content/uploads/2025/09/cropped-icon.png', 'wp-content/uploads/2025/09/cropped-icon-1-270x270.png')
    def media(m):
        rel = m.group(1)
        for r in (rel, rel + '.webp'):
            if os.path.exists(os.path.join(ROOT, 'assets', 'media', r)):
                return LIVE + 'assets/media/' + r
        return m.group(0)
    txt = re.sub(r'https://www\.thebreathworkway\.com/wp-content/uploads/([^"\\]+)', media, txt)
    j = json.loads(txt)
    def unesc(o):
        if isinstance(o, dict):
            return {k: unesc(v) for k, v in o.items()}
        if isinstance(o, list):
            return [unesc(x) for x in o]
        return html.unescape(o) if isinstance(o, str) else o
    j = unesc(j)
    for n in j.get('@graph', []):
        n.pop('potentialAction', None) if n.get('@type') == 'WebSite' else None
        types = n.get('@type') if isinstance(n.get('@type'), list) else [n.get('@type')]
        if 'Organization' in types:
            n['sameAs'] = SAME_AS
            if isinstance(n.get('logo'), dict):
                n['logo'].update({'width': '270', 'height': '270'})
        if n.get('@type') == 'BreadcrumbList':
            for it in n.get('itemListElement', []):
                if it.get('item', {}).get('@id', '').rstrip('/').endswith('/insights') and it['item'].get('name', '').lower() == 'uncategorized':
                    it['item']['name'] = 'Insights'
        if n.get('@type') == 'WebPage' and slug in META:
            n['name'], n['description'] = META[slug]
    js = json.dumps(j, ensure_ascii=False).replace('</', '<\\/')
    return t.replace('</head>', '<script type="application/ld+json" id="tbw-ld">%s</script></head>' % js, 1)


def fix_icon(slug, t):
    # icona della scheda: il logo tondo THE BWK WAY (al posto dell'icona rimasta dall'estrazione)
    up = '' if slug == 'home' else '../'
    t = re.sub(r'<link\b[^>]*rel="(?:shortcut )?icon"[^>]*/?>', '', t)
    t = re.sub(r'<link\b[^>]*rel="apple-touch-icon"[^>]*/?>', '', t)
    m = up + 'assets/media/2025/09/cropped-icon-1-'
    tags = ('<link href="%s32x32.png" rel="icon" sizes="32x32" type="image/png"/>'
            '<link href="%s192x192.png" rel="icon" sizes="192x192" type="image/png"/>'
            '<link href="%s180x180.png" rel="apple-touch-icon"/>') % (m, m, m)
    return t.replace('</head>', tags + '</head>', 1)


def fix_css(slug, t):
    t = re.sub(r'<style id="tbw-seo-css">.*?</style>', '', t, flags=re.S)
    t = re.sub(r'<style id="tbw-quality">.*?</style>', '', t, flags=re.S)
    t = re.sub(r'<style id="tbw-space">.*?</style>', '', t, flags=re.S)
    q = open(os.path.join(ROOT, 'tools', 'quality.css'), encoding='utf-8').read()
    # impaginazione su iPad e telefono (richieste di Fabio, nov 2026)
    r = os.path.join(ROOT, 'tools', 'responsive.css')
    if os.path.exists(r):
        q += '\n' + open(r, encoding='utf-8').read()
    t = t.replace('</head>', '<style id="tbw-quality">%s</style></head>' % q, 1)
    f = os.path.join(ROOT, 'tools', 'seo-css.json')
    css = json.load(open(f)).get(slug, '') if os.path.exists(f) else ''
    # comportamenti (scroll a step, tab, lingua): tools/ux.js in fondo alla pagina
    t = re.sub(r'<script id="tbw-ux">.*?</script>', '', t, flags=re.S)
    u = os.path.join(ROOT, 'tools', 'ux.js')
    if os.path.exists(u):
        js = open(u, encoding='utf-8').read().replace('</', '<\\/')
        i = t.rfind('</body>')
        t = t[:i] + '<script id="tbw-ux">%s</script>' % js + t[i:]
    if css:
        t = t.replace('</head>', '<style id="tbw-seo-css">%s</style></head>' % css, 1)
    # spaziature coerenti tra i testi, solo le regole di questa pagina (tools/spacefix.py)
    sp = os.path.join(ROOT, 'tools', 'spacefix.json')
    sc = json.load(open(sp)).get(slug, '') if os.path.exists(sp) else ''
    if sc:
        t = t.replace('</head>', '<style id="tbw-space">%s</style></head>' % sc, 1)
    return t


for slug, f in pages():
    t = open(f, encoding='utf-8').read()
    t = fix_head(slug, t)
    t = fix_headings(slug, t)
    t = fix_fonts(slug, t)
    t = fix_media(slug, t)
    t = fix_ld(slug, t)
    t = fix_icon(slug, t)
    t = fix_css(slug, t)
    open(f, 'w', encoding='utf-8').write(t)
print('seo ok')

"""Versione italiana del sito: /it/... con gli stessi file, testi tradotti.

Uso:
  python3 tools/i18n.py extract   -> tools/i18n/en.json (tutti i testi da tradurre, senza doppioni)
  python3 tools/i18n.py build     -> crea it/..., aggiunge il pulsante EN/IT e gli hreflang
Le traduzioni stanno in tools/i18n/it.json ({testo inglese: testo italiano}).
Un testo senza traduzione resta in inglese e viene segnalato.
"""
import json, os, re, sys, copy
from bs4 import BeautifulSoup, NavigableString, Comment, Tag

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://www.thebreathworkway.com/'
DIR = os.path.join(ROOT, 'tools', 'i18n')
INLINE = {'a', 'abbr', 'b', 'bdi', 'bdo', 'br', 'cite', 'code', 'em', 'i', 'kbd', 'mark', 'q', 's', 'small',
          'span', 'strong', 'sub', 'sup', 'u', 'wbr', 'time', 'font'}
SKIP = {'script', 'style', 'noscript', 'svg', 'template', 'head', 'iframe', 'video', 'audio', 'canvas', 'math'}
ATTRS = ('alt', 'title', 'placeholder', 'aria-label', 'data-label', 'data-placeholder')
META = ('description', 'og:title', 'og:description', 'twitter:title', 'twitter:description', 'og:image:alt')
# script con testi da tradurre (quiz, messaggi dei moduli); le altre stringhe JS restano com'erano
JS_MIN = re.compile(r'[A-Za-zÀ-ÿ]{2,}')
JS_BAD = re.compile(r'[{}<>]|\.(querySelector|style)|^[.#\[]|https?:|\$\{|^[a-z]+(-[a-z0-9]+)+$|^(btn|nav|build-row|svg|Layer)\b|^\(prefers|px |^[a-z_]+$|;|=')
NOT_TEXT = re.compile(r'^[\s\d.,:;·•|/\\\-–—+*#@%&()\[\]→←↓↑✓✔×€$"\'’“”…!?]*$')


# pagine a sé, senza versioni tradotte
NO_IT = {'sandys-retreat'}
# lingue tradotte (dic 2026: niente Lisbona in italiano e spagnolo)
LANGS = {
    'it': {'slug': {'breathwork-lisbon': 'percorsi', 'about-me': 'chi-sono', 'behind-the-guilt-of-slowing-down': 'il-senso-di-colpa-quando-rallenti', 'box-breathing': 'respirazione-quadrata', 'breathwork-ceremony': 'cerimonia-di-breathwork', 'breathwork-for-stress-and-anxiety-science': 'breathwork-per-stress-e-ansia', 'breathwork-vs-meditation-for-executives': 'breathwork-o-meditazione-per-manager', 'centering-process': 'processo-di-centratura', 'coherent-breathing': 'respirazione-coerente', 'contact': 'contatti', 'cookies-policy': 'cookie-policy', 'corporate-breathwork': 'breathwork-aziendale', 'breathwork-for-athletes': 'breathwork-per-atleti', 'framework': 'metodo', 'insights': 'blog', 'nervous-system-test': 'test-sistema-nervoso', 'privacy-policy': 'informativa-privacy', 'registration-form-bw-ceremony': 'iscrizione-cerimonia', 'retreats': 'ritiri', 'retreats-events': 'ritiri-ed-eventi', 'terms-conditions': 'termini-e-condizioni'}, 'html': 'it-IT', 'locale': 'it_IT', 'aria': 'Versione italiana',
           'ld_desc': ('Breathwork e regolazione del sistema nervoso per chi si fa carico di tanto '
                       'e vuole rallentare, online e in presenza. Teoria polivagale, psicologia somatica '
                       'e breathwork consapevole connesso.')},
    'es': {'slug': {'breathwork-lisbon': 'programas', 'about-me': 'sobre-mi', 'behind-the-guilt-of-slowing-down': 'la-culpa-de-bajar-el-ritmo', 'box-breathing': 'respiracion-cuadrada', 'breathwork-ceremony': 'ceremonia-de-breathwork', 'breathwork-for-stress-and-anxiety-science': 'breathwork-para-el-estres-y-la-ansiedad', 'breathwork-vs-meditation-for-executives': 'breathwork-o-meditacion-para-directivos', 'centering-process': 'proceso-de-centrado', 'coherent-breathing': 'respiracion-coherente', 'contact': 'contacto', 'cookies-policy': 'politica-de-cookies', 'corporate-breathwork': 'breathwork-para-empresas', 'breathwork-for-athletes': 'breathwork-para-deportistas', 'framework': 'metodo', 'insights': 'blog', 'nervous-system-test': 'test-del-sistema-nervioso', 'privacy-policy': 'politica-de-privacidad', 'registration-form-bw-ceremony': 'inscripcion-ceremonia', 'retreats': 'retiros', 'retreats-events': 'retiros-y-eventos', 'terms-conditions': 'terminos-y-condiciones'}, 'html': 'es-ES', 'locale': 'es_ES', 'aria': 'Versión en español',
           'ld_desc': ('Breathwork y regulación del sistema nervioso para quien carga con mucho y quiere bajar el ritmo, '
                       'online y en persona en España. Teoría polivagal, psicología somática y respiración consciente conectada.')},
}
ORDER = ['en', 'it', 'es']
ARIA_EN = 'English version'
IT_SLUG = LANGS['it']['slug']


def lang_path(lang, slug):
    if slug == 'home':
        return ''
    return (slug if lang == 'en' else LANGS[lang]['slug'].get(slug, slug)) + '/'


def lang_url(lang, slug):
    return LIVE + ('' if lang == 'en' else lang + '/') + lang_path(lang, slug)


def it_path(slug):
    return lang_path('it', slug)


def page_files():
    out = [('home', 'index.html')]
    for d in sorted(os.listdir(ROOT)):
        if d in ('it', 'es', 'dist', 'assets', 'tools', 'golive', 'standalone', 'breathwork-for-athletes', '2027-journaling'):
            continue
        if os.path.isfile(os.path.join(ROOT, d, 'index.html')):
            out.append((d, d + '/index.html'))
    return out


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def bare(el):
    """contenuto dell'elemento con i tag ma senza attributi (quello che vede chi traduce)"""
    parts = []
    for c in el.children:
        if isinstance(c, Comment):
            continue
        if isinstance(c, NavigableString):
            parts.append(str(c).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
        elif isinstance(c, Tag):
            if c.name in ('br', 'wbr'):
                parts.append('<%s>' % c.name)
            else:
                parts.append('<%s>%s</%s>' % (c.name, bare(c), c.name))
    return ''.join(parts)


def is_inline_only(el):
    for d in el.descendants:
        if isinstance(d, Tag) and (d.name not in INLINE or d.name in SKIP):
            return False
    return True


def has_text(el):
    return any(isinstance(d, NavigableString) and not isinstance(d, Comment) and d.strip() for d in el.descendants)


def units(body):
    """(nodo, chiave): elementi con solo testo e tag in linea, oppure testi sciolti"""
    out = []

    def walk(el):
        for c in list(el.children):
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                if c.strip() and not NOT_TEXT.match(str(c)):
                    out.append((c, norm(str(c)).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')))
                continue
            if not isinstance(c, Tag) or c.name in SKIP:
                continue
            if c.name in ('textarea',):
                continue
            if has_text(c) and is_inline_only(c) and c.name not in ('br',):
                k = norm(bare(c))
                if not NOT_TEXT.match(re.sub(r'<[^>]+>', '', k)):
                    out.append((c, k))
                continue
            walk(c)
    walk(body)
    return out


def js_strings(soup):
    found = []
    for s in soup.find_all('script'):
        if s.get('src') or (s.get('type') and s['type'] != 'text/javascript') or s.get('id') == 'tbw-ux':
            continue
        js = s.string or ''
        for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", js):
            v = m.group(1) if m.group(1) is not None else m.group(2)
            vt = re.sub(r'</?(em|strong|b|i|br|span)>', '', v) if v else v
            if v and JS_MIN.search(vt) and not JS_BAD.search(vt):
                found.append(v)
    return found


def attr_texts(soup):
    out = []
    for el in soup.find_all(True):
        if el.name in SKIP:
            continue
        for a in ATTRS:
            v = el.get(a)
            if isinstance(v, str) and JS_MIN.search(v) and not v.startswith(('http', '/', '.')):
                out.append(norm(v))
        if el.name == 'input' and el.get('type') in ('submit', 'button') and el.get('value'):
            out.append(norm(el['value']))
    head = soup.head
    if head:
        if head.title and head.title.string:
            out.append(norm(head.title.string))
        for m in head.find_all('meta'):
            if (m.get('name') or m.get('property')) in META and m.get('content'):
                out.append(norm(m['content']))
    return out


def extract():
    keys = {}
    for slug, f in page_files():
        if slug in NO_IT:
            continue
        soup = BeautifulSoup(open(os.path.join(ROOT, f), encoding='utf-8').read(), 'html.parser')
        for old in soup.select('.tbw-lang, .tbw-lang-m'):
            old.decompose()
        for _, k in units(soup.body):
            keys.setdefault(k, []).append(slug)
        for k in attr_texts(soup):
            keys.setdefault(k, []).append(slug)
        for k in js_strings(soup):
            keys.setdefault('js:' + k, []).append(slug)
    os.makedirs(DIR, exist_ok=True)
    data = {k: sorted(set(v)) for k, v in keys.items()}
    json.dump(data, open(os.path.join(DIR, 'en.json'), 'w'), ensure_ascii=False, indent=0)
    for lg in LANGS:
        f_ = os.path.join(DIR, lg + '.json')
        tr = json.load(open(f_)) if os.path.exists(f_) else {}
        print(lg, len(data), 'testi;', sum(1 for k in data if k not in tr), 'da tradurre')


# ---------- build ----------

def fill(el, it_html):
    """mette la traduzione nell'elemento, ridando ai tag gli attributi originali (in ordine)"""
    pool = {}
    for d in el.find_all(True):
        pool.setdefault(d.name, []).append(d.attrs)
    frag = BeautifulSoup(it_html, 'html.parser')
    for d in frag.find_all(True):
        q = pool.get(d.name)
        if q:
            d.attrs = copy.deepcopy(q.pop(0))
    el.clear()
    for c in list(frag.contents):
        el.append(c)


def lead_trail(s):
    m = re.match(r'^(\s*).*?(\s*)$', s, re.S)
    return m.group(1), m.group(2)


TOGGLE_CSS = ('.tbw-lang>a.menu-link{font-size:.8em;letter-spacing:.08em;opacity:.75}'
              '.tbw-lang>a.menu-link:hover{opacity:1}'
              '.tbw-lang .tbw-lang-on{font-weight:700}')
LANG_NAME = {'en': 'English', 'it': 'Italiano', 'es': 'Español'}
LANG_LABEL = {'en': 'Language: English', 'it': 'Lingua: italiano', 'es': 'Idioma: español'}
_F = '<svg class="tbw-flag" viewBox="0 0 30 20" width="20" height="14" aria-hidden="true">%s</svg>'
FLAG = {
    'en': _F % ('<rect width="30" height="20" fill="#012169"/><path d="M0 0l30 20M30 0L0 20" stroke="#fff" stroke-width="4"/>'
               '<path d="M0 0l30 20M30 0L0 20" stroke="#C8102E" stroke-width="1.6"/>'
               '<path d="M15 0v20M0 10h30" stroke="#fff" stroke-width="6"/><path d="M15 0v20M0 10h30" stroke="#C8102E" stroke-width="3.4"/>'),
    'it': _F % '<rect width="10" height="20" fill="#009246"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#CE2B37"/>',
    'es': _F % '<rect width="30" height="20" fill="#AA151B"/><rect y="5" width="30" height="10" fill="#F1BF00"/>',
}
CARET = '<svg class="tbw-caret" viewBox="0 0 10 6" width="9" height="6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
WA_NUM = '393493091570'
WA_TEXT = {'en': "Hi Fabio, I found your website and I'd like to know more about breathwork.",
           'it': 'Ciao Fabio, ho visto il tuo sito e vorrei sapere di più sul breathwork.',
           'es': 'Hola Fabio, he visto tu web y me gustaría saber más sobre el breathwork.'}
WA_LABEL = {'en': 'Chat on WhatsApp', 'it': 'Scrivimi su WhatsApp', 'es': 'Escríbeme por WhatsApp'}
WA_ICON = ('<svg class="tbw-wa-ico" viewBox="0 0 32 32" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.4.7 4.7 1.9 6.7L3 29l6.9-2.2c1.9 1 4 1.6 6.1 1.6 7 0 12.7-5.6 12.7-12.6S23 3 16 3zm0 23.1c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.1 1.3 1.3-4-.3-.4c-1.1-1.7-1.7-3.6-1.7-5.6C5.4 9.9 10.2 5.2 16 5.2s10.6 4.7 10.6 10.5S21.8 26.1 16 26.1zm5.8-7.8c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.6 8.6 0 0 1-4.3-3.7c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4s-1 1-1 2.5 1.1 2.9 1.2 3.1 2.1 3.2 5.1 4.5c1.9.8 2.6.9 3.6.7.6-.1 1.9-.8 2.1-1.5s.3-1.4.2-1.5-.2-.2-.5-.3z"/></svg>')
MENU_JS = ("(function(){var b=document.querySelector('#ast-mobile-header .menu-toggle');if(!b)return;"
           "b.addEventListener('click',function(){var o=!document.body.classList.contains('ast-main-header-nav-open');"
           "document.body.classList.toggle('ast-main-header-nav-open',o);document.body.classList.toggle('ast-header-break-point',o);"
           "b.classList.toggle('toggled',o);b.setAttribute('aria-expanded',o?'true':'false');});})();"
           "(function(){function shut(x){document.querySelectorAll('.tbw-ld.open').forEach(function(d){if(d!==x){d.classList.remove('open');"
           "d.querySelector('.tbw-ld-btn').setAttribute('aria-expanded','false');}});}"
           "document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.tbw-ld-btn');"
           "if(b){e.preventDefault();e.stopPropagation();var d=b.parentNode,o=!d.classList.contains('open');shut(d);"
           "d.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false');return;}"
           "if(!(e.target.closest&&e.target.closest('.tbw-ld-menu')))shut();});"
           "document.addEventListener('keydown',function(e){if(e.key==='Escape')shut();});})();"
           "(function(){var li=document.querySelector('#ast-hf-menu-1 > li.tbw-about');if(!li)return;var a=li.querySelector('a.tbw-about-top');"
           "function set(o){li.classList.toggle('open',o);a.setAttribute('aria-expanded',o?'true':'false');}"
           "a.addEventListener('click',function(e){if(!li.classList.contains('open')&&!matchMedia('(hover:hover)').matches){e.preventDefault();set(true);}});"
           "document.addEventListener('click',function(e){if(!li.contains(e.target))set(false);});"
           "document.addEventListener('keydown',function(e){if(e.key==='Escape')set(false);});})();")


def add_common(soup, slug, lang):
    """pulsanti lingua nei due menu, hreflang, menu mobile funzionante"""
    for old in soup.select('.tbw-lang, .tbw-lang-m, .tbw-ld, .tbw-wafab, .tbw-wa-li, .tbw-wa-desk, .tbw-wa-m, link[hreflang], #tbw-lang-css, #tbw-menu-js'):
        old.decompose()
    up = ('' if slug == 'home' else '../') + ('' if lang == 'en' else '../')
    others = [l for l in ORDER if l != lang]
    def target(l):
        return up + ('' if l == 'en' else l + '/') + lang_path(l, slug)
    def aria(l):
        return ARIA_EN if l == 'en' else LANGS[l]['aria']
    def dropdown(cls):
        box = soup.new_tag('div', attrs={'class': 'tbw-ld ' + cls})
        btn = soup.new_tag('button', attrs={'type': 'button', 'class': 'tbw-ld-btn', 'aria-haspopup': 'true',
                                            'aria-expanded': 'false', 'aria-label': LANG_LABEL[lang]})
        btn.append(BeautifulSoup(FLAG[lang] + '<span>' + lang.upper() + '</span>' + CARET, 'html.parser'))
        box.append(btn)
        ul_ = soup.new_tag('ul', attrs={'class': 'tbw-ld-menu', 'role': 'menu'})
        for l in ORDER:
            li = soup.new_tag('li', attrs={'role': 'none'})
            if l == lang:
                a = soup.new_tag('span', attrs={'class': 'tbw-ld-on', 'aria-current': 'true'})
            else:
                a = soup.new_tag('a', attrs={'href': target(l), 'hreflang': l, 'lang': l, 'role': 'menuitem', 'aria-label': aria(l)})
            a.append(BeautifulSoup(FLAG[l] + '<span>' + LANG_NAME[l] + '</span>', 'html.parser'))
            li.append(a)
            ul_.append(li)
        box.append(ul_)
        return box
    from urllib.parse import quote
    def wa(cls):
        a = soup.new_tag('a', attrs={'class': 'tbw-wafab ' + cls, 'href': 'https://wa.me/%s?text=%s' % (WA_NUM, quote(WA_TEXT[lang])),
                                     'target': '_blank', 'rel': 'noopener', 'aria-label': WA_LABEL[lang], 'title': WA_LABEL[lang]})
        a.append(BeautifulSoup(WA_ICON, 'html.parser'))
        return a
    # computer: la tendina delle lingue dopo Contatti
    ul = soup.select_one('#ast-hf-menu-1')
    if ul:
        li = soup.new_tag('li', attrs={'class': 'menu-item tbw-lang'})
        li.append(dropdown('tbw-ld-desk'))
        ul.append(li)
    # telefono e tablet: la stessa tendina accanto al menu
    tog = soup.select_one('#ast-mobile-header .menu-toggle')
    if tog:
        tog.insert_before(dropdown('tbw-lang-m'))
    head = soup.head
    for l in ORDER:
        head.append(soup.new_tag('link', attrs={'rel': 'alternate', 'hreflang': l, 'href': lang_url(l, slug)}))
    head.append(soup.new_tag('link', attrs={'rel': 'alternate', 'hreflang': 'x-default', 'href': lang_url('en', slug)}))
    st = soup.new_tag('style', attrs={'id': 'tbw-lang-css'})
    st.string = TOGGLE_CSS
    head.append(st)
    sc = soup.new_tag('script', attrs={'id': 'tbw-menu-js'})
    sc.string = MENU_JS
    soup.body.append(sc)


def build():
    trs = {lg: json.load(open(os.path.join(DIR, lg + '.json'))) for lg in LANGS}
    missing = {lg: {} for lg in LANGS}
    import shutil
    for lg in LANGS:  # via le cartelle vecchie, poi si rigenerano coi nomi tradotti
        shutil.rmtree(os.path.join(ROOT, lg), ignore_errors=True)
    for slug, f in page_files():
        if slug in NO_IT:
            continue
        src = os.path.join(ROOT, f)
        raw = open(src, encoding='utf-8').read()
        # pagina inglese: solo pulsanti + hreflang + menu mobile
        soup = BeautifulSoup(raw, 'html.parser')
        add_common(soup, slug, 'en')
        open(src, 'w', encoding='utf-8').write(str(soup))
        for lg, cfg in LANGS.items():
            build_page(slug, f, raw, lg, cfg, trs[lg], missing[lg])
    # pagine fatte a mano (non generate da qui), es. Athletes: standalone/<lingua>/<slug>/
    for lg in LANGS:
        sd = os.path.join(ROOT, 'standalone', lg)
        if os.path.isdir(sd):
            shutil.copytree(sd, os.path.join(ROOT, lg), dirs_exist_ok=True)
    for lg in LANGS:
        print(lg, 'ok;', len(missing[lg]), 'testi senza traduzione')
        for k, s_ in list(missing[lg].items())[:30]:
            print('  manca', s_, k[:80])


def build_page(slug, f, raw, lg, cfg, it, missing):
        soup = BeautifulSoup(raw, 'html.parser')
        for old in soup.select('.tbw-lang, .tbw-lang-m'):
            old.decompose()
        for node, k in units(soup.body):
            v = it.get(k)
            if v is None:
                missing.setdefault(k, slug)
                continue
            if isinstance(node, NavigableString):
                a, b = lead_trail(str(node))
                node.replace_with(NavigableString(a + BeautifulSoup(v, 'html.parser').get_text() + b))
            else:
                fill(node, v)
        for el in soup.find_all(True):
            for a in ATTRS:
                v = el.get(a)
                if isinstance(v, str) and norm(v) in it:
                    el[a] = BeautifulSoup(it[norm(v)], 'html.parser').get_text()
            if el.name == 'input' and el.get('type') in ('submit', 'button') and el.get('value') and norm(el['value']) in it:
                el['value'] = BeautifulSoup(it[norm(el['value'])], 'html.parser').get_text()
        head = soup.head
        if head.title and head.title.string and norm(head.title.string) in it:
            head.title.string = BeautifulSoup(it[norm(head.title.string)], 'html.parser').get_text()
        for m in head.find_all('meta'):
            key = m.get('name') or m.get('property')
            if key in META and m.get('content') and norm(m['content']) in it:
                m['content'] = BeautifulSoup(it[norm(m['content'])], 'html.parser').get_text()
            if key == 'og:locale':
                m['content'] = cfg['locale']
            if key == 'og:url' and m.get('content', '').startswith(LIVE):
                m['content'] = lang_url(lg, slug)
        for s in soup.find_all('script'):
            if s.get('src') or not s.string:
                continue
            js = s.string
            for k, v in it.items():
                if k.startswith('js:') and k[3:] in js:
                    o = k[3:]
                    js = js.replace("'%s'" % o, "'%s'" % v.replace("'", "\\'")).replace('"%s"' % o, '"%s"' % v.replace('"', '\\"'))
            s.string = js
        ld = soup.find('script', id='tbw-ld')
        if ld and ld.string:
            path_ = '' if slug == 'home' else slug + '/'
            enu, itu = LIVE + path_, lang_url(lg, slug)
            j = json.loads(ld.string.replace('<\\/', '</'))
            def walk(o):
                if isinstance(o, dict):
                    for k2, v2 in list(o.items()):
                        if isinstance(v2, str):
                            if k2 in ('@id', 'url') and (v2 == enu or v2.startswith(enu + '#')) and not v2.endswith(('#organization', '#website', '#logo', '#place', '#person')) and not ({o.get('@type')} if isinstance(o.get('@type'), str) else set(o.get('@type') or [])) & {'WebSite', 'Organization', 'ProfessionalService', 'Person', 'ImageObject'}:
                                o[k2] = itu + v2[len(enu):]
                            elif k2 == 'inLanguage':
                                o[k2] = cfg['html']
                            elif k2 in ('name', 'headline', 'description', 'caption', 'alternateName') and norm(v2) in it:
                                o[k2] = BeautifulSoup(it[norm(v2)], 'html.parser').get_text()
                        else:
                            walk(v2)
                elif isinstance(o, list):
                    for x in o:
                        walk(x)
            j['@graph'] = [n for n in j.get('@graph', []) if n.get('@type') != 'Place']
            for n in j.get('@graph', []):
                for k3 in ('address', 'location', 'geo', 'hasMap'):
                    n.pop(k3, None)
                if isinstance(n.get('description'), str) and 'Based in Lisbon' in n['description']:
                    n['description'] = cfg['ld_desc']
            for n in j.get('@graph', []):
                walk(n)
            ld.string = json.dumps(j, ensure_ascii=False).replace('</', '<\\/')
        if soup.html:
            soup.html['lang'] = cfg['html']
        can = soup.find('link', rel='canonical')
        if can:
            can['href'] = lang_url(lg, slug)
        add_common(soup, slug, lg)
        out = str(soup)
        # un livello più in profondità: assets e font
        if slug == 'home':
            out = re.sub(r'(?<![\w./-])assets/', '../assets/', out)
        else:
            out = re.sub(r'(?<![\w./-])\.\./assets/', '../../assets/', out)
        sm = cfg['slug']
        if sm:
            # indirizzi tradotti rinominati; restano quelli che puntano alle altre lingue
            keep = [LIVE + k + '/' for k in sm] + ['../../' + k + '/' for k in sm]
            for l2 in LANGS:
                keep += [LIVE + l2 + '/' + v + '/' for v in LANGS[l2]['slug'].values()]
            keep = sorted(set(k for k in keep if any(x + '/' in k for x in sm)), key=len, reverse=True)
            for i, kk in enumerate(keep):
                out = out.replace(kk, '@@KEEP%d@@' % i)
            for a_, b_ in sm.items():
                out = re.sub(r'(?<![\w-])' + re.escape(a_) + r'/', b_ + '/', out)
            for i, kk in enumerate(keep):
                out = out.replace('@@KEEP%d@@' % i, kk)
        f = f if slug == 'home' else sm.get(slug, slug) + '/index.html'
        dest = os.path.join(ROOT, lg, f)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, 'w', encoding='utf-8').write(out)


if __name__ == '__main__':
    {'extract': extract, 'build': build}[sys.argv[1]]()

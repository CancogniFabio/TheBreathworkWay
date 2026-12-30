"""Prepara la cartella dist/ da caricare su GreenGeeks (public_html).

Uso: python3 tools/golive.py
- copia pagine, assets e 404.html
- toglie il blocco "noindex" dell'anteprima (resta il "follow, index" di Rank Math)
- mette robots.txt e .htaccess definitivi (da golive/) e crea sitemap.xml
Il repo e l'anteprima GitHub restano con noindex: si cambia solo dist/.
"""
import os, re, shutil, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://www.thebreathworkway.com/'
DIST = os.path.join(ROOT, 'dist')
NOT_IN_SITEMAP = {'registration-form-bw-ceremony', 'sandys-retreat', 'iscrizione-cerimonia', 'inscripcion-ceremonia', '2027-journaling'}
# pagine private (link diretti): restano fuori da Google
KEEP_NOINDEX = {'sandys-retreat', '2027-journaling', 'registration-form-bw-ceremony'}

shutil.rmtree(DIST, ignore_errors=True)
os.makedirs(DIST)
slugs = sorted(d for d in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, d, 'index.html')) and d not in ('dist', 'it', 'es'))
LANGS = ('it', 'es')
lang_slugs = {lg: sorted(d for d in os.listdir(os.path.join(ROOT, lg)) if os.path.isfile(os.path.join(ROOT, lg, d, 'index.html'))) for lg in LANGS}
for f in ['index.html', '404.html'] + [s + '/index.html' for s in slugs] + [lg + '/index.html' for lg in LANGS] + [lg + '/' + s + '/index.html' for lg in LANGS for s in lang_slugs[lg]]:
    t = open(os.path.join(ROOT, f), encoding='utf-8').read()
    if f != '404.html' and f.split('/')[-2:-1] != [] and f.split('/')[-2] in KEEP_NOINDEX:
        t = re.sub(r'<meta[^>]*content="(?:follow, )?index[^"]*"[^>]*>', '', t)
    elif f != '404.html':
        t = re.sub(r'<meta[^>]*name="robots"[^>]*content="noindex, nofollow"[^>]*/?>|<meta[^>]*content="noindex, nofollow"[^>]*name="robots"[^>]*/?>', '', t, count=1)
    os.makedirs(os.path.dirname(os.path.join(DIST, f)) or DIST, exist_ok=True)
    open(os.path.join(DIST, f), 'w', encoding='utf-8').write(t)
for s in slugs:  # regole del server valide solo per una pagina (es. microfono in 2027-journaling)
    h = os.path.join(ROOT, s, '.htaccess')
    if os.path.isfile(h):
        shutil.copy(h, os.path.join(DIST, s, '.htaccess'))
if os.path.isdir(os.path.join(ROOT, 'assets')):
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(DIST, 'assets'))
for f in ('robots.txt', '.htaccess'):
    shutil.copy(os.path.join(ROOT, 'golive', f), os.path.join(DIST, f))
shutil.copy(os.path.join(ROOT, 'favicon.ico'), os.path.join(DIST, 'favicon.ico'))
today = datetime.date.today().isoformat()
urls = [LIVE] + [LIVE + s + '/' for s in slugs if s not in NOT_IN_SITEMAP and s != 'assets']
for lg in LANGS:
    urls += [LIVE + lg + '/'] + [LIVE + lg + '/' + s + '/' for s in lang_slugs[lg] if s not in NOT_IN_SITEMAP]
xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
xml += ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, today) for u in urls) + '</urlset>\n'
open(os.path.join(DIST, 'sitemap.xml'), 'w').write(xml)
left = sum(open(os.path.join(DIST, f), encoding='utf-8').read().count('thebreathworkway.com/wp-content') for f in ['index.html'] + [s + '/index.html' for s in slugs if s != 'assets'])
print('dist pronta:', len(urls), 'pagine nella sitemap; link ancora al vecchio WordPress:', left)

"""Spaziature coerenti tra occhiello, titolo, sottotitolo, testo e bottoni su tutto il sito.

Scala (distanza tra i riquadri dei testi):
  occhiello -> titolo/sottotitolo 12 · titolo -> sottotitolo 12 · titolo -> testo 24
  sottotitolo -> testo 16 · titoletto -> testo 10 · paragrafo -> paragrafo 16
  testo/titolo -> bottone 40 · titolo -> inizio dei contenuti (card, passi) 48 (40 su telefono)
Serve il sito su localhost:8811 e playwright. Misura nel browser, prova le regole finché le
distanze tornano, poi scrive le regole in responsive.css tra i marcatori SPACEFIX.
Dopo: ./tools/rebuild.sh
"""
import asyncio, glob, json, os, re
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SKIP = ('dist', 'golive', 'tools', 'assets', 'sandys-retreat', '2027-journaling', 'coherent-breathing', 'box-breathing', 'centering-process', 'it')
pages = [''] + sorted(set(os.path.dirname(f) for f in glob.glob('*/index.html') if not f.startswith(SKIP)))
JS = open(os.path.join(ROOT, 'tools', 'spacefix.js')).read()
SKIP_BP = {('contact', 390)}  # a mano: qui le regole stringevano troppo il blocco contatti
BP = {1440: '(min-width: 1025px)', 820: '(min-width: 768px) and (max-width: 1024px)', 390: '(max-width: 767px)'}


async def main():
    out = {}
    roles = {}
    rep = {}
    async with async_playwright() as p:
        kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b = await p.chromium.launch(**kw)
        for w in BP:
            pg = await b.new_page(viewport={'width': w, 'height': 900})
            for pth in pages:
                await pg.goto('http://localhost:8811/' + pth + ('/' if pth else ''))
                await pg.wait_for_timeout(500)
                # niente regole vecchie mentre si misura
                await pg.evaluate("(()=>{const s=document.getElementById('tbw-space');if(s)s.remove()})()")
                await pg.wait_for_timeout(150)
                r = await pg.evaluate(JS, {'mobile': w < 768, 'roles': roles.get(pth) if w != 1440 else None})
                if w == 1440:
                    roles[pth] = r['roles']
                slug = pth or 'home'
                for s, v in r['rules']:
                    out.setdefault(slug, {}).setdefault(w, {})[s] = v
                for s in r.get('center', []):
                    out.setdefault(slug, {}).setdefault(w, {}).setdefault(s, {})['jc'] = 1
                rep[(pth or 'home') + '@' + str(w)] = r['report']
            await pg.close()
        await b.close()
    # una regola per pagina: tools/spacefix.json {slug: css}, che seo.py mette solo in quella pagina
    res = {}
    n = 0
    for pth, per in out.items():
        css = []
        for w, bp in BP.items():
            rs = per.get(w, {}) if (pth, w) not in SKIP_BP else {}
            if not rs:
                continue
            css.append('@media %s{' % bp)
            for s, v in sorted(rs.items()):
                d = ''.join('%s:%dpx!important;' % (k, v[kk]) for k, kk in (('margin-top', 'mt'), ('margin-bottom', 'mb')) if kk in v)
                if v.get('jc'):
                    d += 'justify-content:center!important;'
                css.append('%s{%s}' % (s, d)); n += 1
            css.append('}')
        res[pth] = '\n'.join(css)
    json.dump(res, open(os.path.join(ROOT, 'tools', 'spacefix.json'), 'w'), indent=0)
    json.dump(rep, open('/tmp/spacerep.json', 'w'))
    print('spacefix:', n, 'regole')


asyncio.run(main())

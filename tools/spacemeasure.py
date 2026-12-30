"""Misura le distanze verticali tra i testi (occhiello, titolo, sottotitolo, testo, bottone) su tutte le pagine.
Serve il sito su localhost:8811 (python3 -m http.server 8811) e playwright. Scrive /tmp/space.json."""
import asyncio, json, glob, os, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SKIP = ('dist', 'golive', 'tools', 'assets', 'sandys-retreat', '2027-journaling', 'coherent-breathing', 'box-breathing', 'centering-process')
pages = [''] + sorted(set(os.path.dirname(f) for f in glob.glob('*/index.html') if not f.startswith(SKIP)))
JS = open(os.path.join(ROOT, 'tools', 'spacemeasure.js')).read()
WIDTHS = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '390,820,1440').split(',')]


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}))
        for w in WIDTHS:
            pg = await b.new_page(viewport={'width': w, 'height': 900})
            for pth in pages:
                await pg.goto('http://localhost:8811/' + pth + ('/' if pth else ''))
                await pg.wait_for_timeout(400)
                out.setdefault(pth or 'home', {})[w] = await pg.evaluate(JS)
            await pg.close()
        await b.close()
    json.dump(out, open('/tmp/space.json', 'w'))


asyncio.run(main())

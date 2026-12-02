"""Immagini di sfondo: niente ripetizioni e niente spazi vuoti in nessun formato.

Legge /tmp/bgres.json (misure fatte con il browser a 390, 820 e 1440 px: vedi README)
e scrive in responsive.css, tra i marcatori BGFIX, una regola per ogni sfondo:
background-size cover, no-repeat, e la posizione in % che tiene al centro lo stesso punto
dell'immagine che si vedeva prima (le posizioni in px lasciavano bande vuote su alcuni telefoni).
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = {'390': '(max-width: 767px)', '820': '(min-width: 768px) and (max-width: 1024px)', '1440': '(min-width: 1025px)'}


def axis(pos, w, iw):
    if pos.endswith('px'):
        return float(pos[:-2])
    if pos.endswith('%'):
        return float(pos[:-1]) / 100 * (w - iw)
    return 0.5 * (w - iw)


def rendered(size, w, h, nw, nh):
    if size == 'cover':
        s = max(w / nw, h / nh); return nw * s, nh * s
    if size == 'contain':
        s = min(w / nw, h / nh); return nw * s, nh * s
    m = re.match(r'([\d.]+)%\s+auto', size)
    if m:
        iw = w * float(m.group(1)) / 100; return iw, iw * nh / nw
    if size == 'auto':
        return nw, nh
    s = max(w / nw, h / nh); return nw * s, nh * s


def pct(o_old, w, iw_old, iw_new):
    f = (w / 2 - o_old) / iw_old            # punto dell'immagine al centro del riquadro
    o_new = w / 2 - f * iw_new
    if abs(w - iw_new) < 0.5:
        return 50.0
    return max(0.0, min(100.0, o_new / (w - iw_new) * 100))


def main():
    r = json.load(open('/tmp/bgres.json'))
    items = {}
    for k, v in r.items():
        for w, x in v.items():
            items.setdefault((x['pid'], x['id']), {})[w] = x
    rules = {bp: [] for bp in BP}
    for (pid, eid), v in sorted(items.items()):
        for w, x in v.items():
            if not pid or not x['nw']:
                continue
            W, H = x['w'], x['h']
            iw, ih = rendered(x['size'], W, H, x['nw'], x['nh'])
            px, py = (x['pos'].split() + ['50%'])[:2]
            s = max(W / x['nw'], H / x['nh']); nw2, nh2 = x['nw'] * s, x['nh'] * s
            X = pct(axis(px, W, iw), W, iw, nw2)
            Y = pct(axis(py, H, ih), H, ih, nh2)
            rules[w].append('html body .elementor-%s .elementor-element.elementor-element-%s{background-size:cover!important;'
                            'background-repeat:no-repeat!important;background-position:%.0f%% %.0f%%!important}' % (pid, eid, X, Y))
    css = ['/* BGFIX start: generato da tools/bgfix.py, non modificare a mano */']
    for w, bp in BP.items():
        css.append('@media %s {' % bp)
        css += ['  ' + l for l in rules[w]]
        css.append('}')
    css.append('/* BGFIX end */')
    p = os.path.join(ROOT, 'tools', 'responsive.css')
    c = open(p, encoding='utf-8').read()
    c = re.sub(r'\n?/\* BGFIX start[\s\S]*?BGFIX end \*/\n?', '\n', c).rstrip() + '\n\n' + '\n'.join(css) + '\n'
    open(p, 'w', encoding='utf-8').write(c)
    print('bgfix:', sum(len(x) for x in rules.values()), 'regole')


if __name__ == '__main__':
    main()

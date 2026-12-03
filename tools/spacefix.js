async (opts) => {
  const MOBILE = opts.mobile;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const EXCL = 'header,footer,.site-header,.site-footer,[data-elementor-type="footer"],[data-elementor-type="header"],#apply,#tbw-form-modal,.tbw-modal,.tbw-call,nav,form,.swiper,[aria-hidden="true"],#tbw-call-cta,.tbw-sub,.elementor-widget-image-carousel';
  function path(el) {
    const parts = [];
    let e = el;
    while (e && e !== document.body) { const p = e.parentElement; parts.unshift([...p.children].indexOf(e)); e = p; }
    return parts.join('.');
  }
  const ROLES = opts.roles || null;
  function role(el) {
    if (ROLES) { const k = path(el); if (k in ROLES) return ROLES[k]; }
    const cs = getComputedStyle(el);
    const fam = cs.fontFamily.toLowerCase(), fs = parseFloat(cs.fontSize);
    if (el.closest('.bwo-tabs > .bwo-tab, .bwo-tab')) return 'text';
    const BTN = '.elementor-button,a[class*="btn"],a.tbw-modal-send,.tbw-cta-btn-dark,.tbw-dw-more';
    if (el.closest(BTN)) return 'button';
    { const q = el.querySelector(BTN); if (q && q.textContent.trim() === el.textContent.trim()) return 'button'; }
    if (fam.includes('antonio')) return fs >= 40 ? 'title' : (fs >= 26 ? 'subtitle' : 'smalltitle');
    if (fam.includes('archivo')) return (cs.textTransform === 'uppercase' && fs <= 18) ? 'eyebrow' : 'text';
    return null;
  }
  function collect() {
    const all = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6,p,li,blockquote,div,.elementor-button,a[class*="btn"],a.tbw-modal-send,a.tbw-dw-more')].filter(el => {
      if (el.closest(EXCL)) return false;
      const r = el.getBoundingClientRect();
      if (r.width < 20 || r.height < 8) return false;
      const cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none' || cs.display.startsWith('inline') && !el.matches('.elementor-button,a[class*="btn"],a.tbw-modal-send,a.tbw-dw-more')) return false;
      const isBtn = el.matches('.elementor-button,a[class*="btn"],a.tbw-modal-send,a.tbw-dw-more');
      const own = [...el.childNodes].some(n => (n.nodeType === 3 && n.textContent.trim().length > 1) || (n.nodeType === 1 && getComputedStyle(n).display.startsWith('inline') && n.textContent.trim().length > 1));
      if (!own && !isBtn) return false;
      return !!role(el);
    });
    return all.filter(el => !all.some(o => o !== el && o.contains(el)));
  }
  // la scatola più esterna che contiene solo questo testo, allineata al suo bordo
  function box(el, items, edge) {
    let b = el;
    const r0 = el.getBoundingClientRect();
    while (b.parentElement && b.parentElement !== document.body) {
      const p = b.parentElement;
      if (items.some(o => o !== el && p.contains(o))) break;
      const r = p.getBoundingClientRect();
      if (Math.abs((edge === 'top' ? r.top : r.bottom) - (edge === 'top' ? r0.top : r0.bottom)) > 2) break;
      const d = getComputedStyle(p).display;
      if (!(d === 'block' || d === 'flex' || d === 'grid')) break;
      b = p;
    }
    return b;
  }
  function sel(el) {
    const parts = [];
    let e = el;
    while (e && !e.dataset.id) {
      const p = e.parentElement;
      if (!p) return null;
      parts.unshift(':nth-child(' + ([...p.children].indexOf(e) + 1) + ')');
      e = p;
    }
    if (!e) return null;
    const pe = e.closest('[data-elementor-id]');
    if (!pe) return null;
    return 'html body .elementor-' + pe.dataset.elementorId + ' .elementor-element.elementor-element-' + e.dataset.id + (parts.length ? ' > ' + parts.join(' > ') : '');
  }
  function target(a, b, gap, btag, atag) {
    const big = MOBILE ? 40 : 48;
    if (a === 'eyebrow' && (b === 'title' || b === 'subtitle' || b === 'smalltitle')) return 12;
    if (a === 'eyebrow' && b === 'text') return gap <= 40 ? 12 : null;
    if (a === 'title' && (b === 'subtitle' || b === 'smalltitle' || b === 'eyebrow')) return gap < 40 && b !== 'eyebrow' ? 12 : big;
    if (a === 'title' && b === 'text') return gap <= 60 ? 24 : big;
    if (a === 'subtitle' && b === 'text') return gap <= 60 ? 16 : null;
    if (a === 'smalltitle' && b === 'text') return gap <= 40 ? 10 : null;
    if (a === 'text' && b === 'text') return (btag === 'li' || atag === 'li' || gap < 8) ? null : (gap <= 40 ? 16 : null);
    if ((a === 'text' || a === 'title' || a === 'subtitle') && b === 'button') return gap <= 60 ? 40 : null;
    return null;
  }
  const rules = new Map();   // selettore -> {mt, mb}
  const style = document.createElement('style'); document.head.appendChild(style);
  function render() {
    style.textContent = [...rules].map(([s, v]) => s + '{' + (v.mt !== undefined ? 'margin-top:' + v.mt + 'px!important;' : '') + (v.mb !== undefined ? 'margin-bottom:' + v.mb + 'px!important;' : '') + '}').join('\n');
  }
  let report = [];
  for (let pass = 0; pass < 5; pass++) {
    const items = collect();
    const info = items.map(el => { const r = el.getBoundingClientRect(); return {el, role: role(el), tag: el.tagName.toLowerCase(), top: r.top + scrollY, bottom: r.bottom + scrollY, left: r.left, right: r.right}; });
    info.sort((x, y) => x.top - y.top);
    const media = [...document.querySelectorAll('img,video,svg,iframe,canvas,hr,.elementor-widget-image,.elementor-widget-divider')].map(m => { const r = m.getBoundingClientRect(); return {top: r.top + scrollY, bottom: r.bottom + scrollY, left: r.left, right: r.right, h: r.height}; }).filter(m => m.h > 24);
    let changed = 0; report = [];
    for (const a of info) {
      let best = null;
      for (const b of info) {
        if (b === a || b.top < a.bottom - 2) continue;
        const ov = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        if (ov < Math.min(a.right - a.left, b.right - b.left) * 0.5) continue;
        if (!best || b.top < best.top) best = b;
      }
      if (!best) continue;
      const gap = best.top - a.bottom;
      if (gap > 160 || gap < -4) continue;
      if (media.some(m => m.top >= a.bottom - 1 && m.bottom <= best.top + 1 && Math.min(a.right, m.right) - Math.max(a.left, m.left) > 10)) continue;
      const key = a.role + '>' + best.role;
      // la prima passata decide il bersaglio, poi lo tiene
      a.el.__t = a.el.__t || {};
      let t = a.el.__t[key];
      if (t === undefined) { t = target(a.role, best.role, gap, best.tag, a.tag); a.el.__t[key] = t; }
      report.push({a: a.role, b: best.role, gap: Math.round(gap), t, at: a.el.textContent.trim().slice(0, 30), bt: best.el.textContent.trim().slice(0, 30)});
      if (t === null || Math.abs(gap - t) <= 1 || opts.check) continue;
      const items2 = items;
      const ab = box(a.el, items2, 'bottom'), bb = box(best.el, items2, 'top');
      const as = sel(ab), bs = sel(bb);
      if (!as || !bs || ab.contains(best.el) || bb.contains(a.el)) continue;
      const ra = rules.get(as) || {}; if (ra.mb === undefined) { ra.mb = 0; rules.set(as, ra); }
      const rb = rules.get(bs) || {};
      const cur = rb.mt !== undefined ? rb.mt : parseFloat(getComputedStyle(bb).marginTop) || 0;
      const nm = Math.round(cur + (t - gap));
      // niente margini molto negativi: rischiano di sovrapporre i blocchi
      if (nm < -12) continue;
      rb.mt = nm; rules.set(bs, rb);
      changed++;
    }
    render(); await sleep(150);
    if (!changed) break;
  }
  function overlaps() {
    const it = collect().map(el => ({el, r: el.getBoundingClientRect()}));
    const out = new Set();
    for (let i = 0; i < it.length; i++) for (let j = i + 1; j < it.length; j++) {
      const a = it[i].r, b = it[j].r;
      const h = Math.min(a.right, b.right) - Math.max(a.left, b.left), v = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (h > 4 && v > 3) { out.add(it[i].el); out.add(it[j].el); }
    }
    return out;
  }
  if (!opts.check && rules.size) {
    const saved = style.textContent; style.textContent = '';
    await sleep(80);
    const before = overlaps();
    style.textContent = saved; await sleep(80);
    const after = overlaps();
    const bad = [...after].filter(e => !before.has(e));
    if (bad.length) {
      for (const [s] of [...rules]) {
        let hit = false;
        try { hit = bad.some(e => { const n = document.querySelector(s); return n && (n.contains(e) || e.contains(n)); }); } catch (x) {}
        if (hit) rules.delete(s);
      }
      render(); await sleep(80);
    }
  }
  // colonne allungate dalla colonna accanto (es. foto alta): contenuto centrato invece di un vuoto sotto
  const center = [];
  if (!opts.check) {
    document.querySelectorAll('.e-con').forEach(c => {
      if (c.closest(EXCL)) return;
      const cs = getComputedStyle(c), par = c.parentElement && c.parentElement.closest('.e-con');
      if (!par || cs.display !== 'flex' || !cs.flexDirection.startsWith('column')) return;
      const pcs = getComputedStyle(c.parentElement.classList.contains('e-con-inner') ? c.parentElement : par);
      if (!pcs.flexDirection.startsWith('row')) return;
      const inner = c.querySelector(':scope > .e-con-inner') || c;
      const kids = [...inner.children].filter(k => k.getBoundingClientRect().height > 0);
      if (!kids.length) return;
      const r = c.getBoundingClientRect(), last = kids[kids.length - 1].getBoundingClientRect(), first = kids[0].getBoundingClientRect();
      const below = r.bottom - parseFloat(cs.paddingBottom) - last.bottom, above = first.top - r.top - parseFloat(cs.paddingTop);
      if (below > 80 && above < 40 && kids.some(k => k.querySelector('.elementor-button, a[class*="btn"]'))) {
        const sl = sel(c); if (sl) center.push(sl);
      }
    });
    if (center.length) { style.textContent += '\n' + center.map(s => s + '{justify-content:center!important}').join('\n'); }
  }
  const roles = {};
  if (!ROLES) { style.textContent = ''; collect().forEach(el => { roles[path(el)] = role(el); }); render(); }
  return {rules: [...rules].map(([s, v]) => [s, v]), report, roles, center};
}

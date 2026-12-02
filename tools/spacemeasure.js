() => {
  // ruolo di un blocco di testo dal suo stile
  function role(el) {
    const cs = getComputedStyle(el);
    const fam = cs.fontFamily.toLowerCase(), fs = parseFloat(cs.fontSize);
    if (el.matches('a.elementor-button, .elementor-button, button, a[class*="btn"], a.tbw-modal-send')) return 'button';
    if (fam.includes('antonio')) return fs >= 40 ? 'title' : (fs >= 26 ? 'subtitle' : 'smalltitle');
    if (fam.includes('archivo')) {
      if (cs.textTransform === 'uppercase' && fs <= 18) return 'eyebrow';
      return 'text';
    }
    return null;
  }
  const BLOCK = 'h1,h2,h3,h4,h5,h6,p,li,blockquote,.elementor-heading-title,.elementor-button,button,a[class*="btn"],div,span';
  const items = [];
  const seen = new Set();
  document.querySelectorAll('main, #content, .site-content, body').forEach(() => {});
  const all = [...document.querySelectorAll(BLOCK)].filter(el => {
    if (el.closest('header,footer,.site-header,.site-footer,[data-elementor-type="footer"],[data-elementor-type="header"],#apply,#tbw-form-modal,.tbw-modal,.tbw-call,nav,form,.swiper,.elementor-widget-image-carousel,[aria-hidden="true"]')) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 20 || r.height < 8) return false;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) return false;
    // deve avere testo suo (non solo figli blocco)
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    const isBtn = el.matches('.elementor-button,button,a[class*="btn"]');
    if (!own && !isBtn) return false;
    if (el.tagName === 'SPAN' || el.tagName === 'A' && !isBtn) {
      // span inline: usa il blocco che lo contiene
      return false;
    }
    return !!role(el);
  });
  // tieni il più esterno tra annidati con stesso ruolo
  const list = all.filter(el => !all.some(o => o !== el && o.contains(el) && role(o) === role(el)));
  const sy = window.scrollY;
  for (const el of list) {
    const r = el.getBoundingClientRect();
    const wid = el.closest('[data-id]');
    items.push({ role: role(el), top: r.top + sy, bottom: r.bottom + sy, left: r.left, right: r.right,
      text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 40), tag: el.tagName.toLowerCase(),
      wid: wid ? wid.dataset.id : '', pid: (el.closest('[data-elementor-id]') || {dataset: {}}).dataset.elementorId || '' });
  }
  // media (immagini, video, separatori grandi) per non saltarli
  const media = [...document.querySelectorAll('img,video,svg,iframe,canvas,hr,.elementor-widget-image,.elementor-widget-divider')].map(m => { const r = m.getBoundingClientRect(); return {top: r.top + sy, bottom: r.bottom + sy, left: r.left, right: r.right, h: r.height}; }).filter(m => m.h > 24);
  items.sort((a, b) => a.top - b.top);
  const pairs = [];
  for (let i = 0; i < items.length; i++) {
    const a = items[i];
    // il prossimo blocco sotto, nella stessa colonna
    let best = null;
    for (let j = 0; j < items.length; j++) {
      const b = items[j];
      if (b === a || b.top < a.bottom - 2) continue;
      const ov = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      if (ov < Math.min(a.right - a.left, b.right - b.left) * 0.5) continue;
      if (!best || b.top < best.top) best = b;
    }
    if (!best) continue;
    const gap = best.top - a.bottom;
    if (gap > 160) continue;
    const blocked = media.some(m => m.top >= a.bottom - 1 && m.bottom <= best.top + 1 && Math.min(a.right, m.right) - Math.max(a.left, m.left) > 10);
    if (blocked) continue;
    pairs.push({ a: a.role, b: best.role, gap: Math.round(gap), at: a.text, bt: best.text, aw: a.wid, bw: best.wid, pid: best.pid, btag: best.tag });
  }
  return pairs;
}

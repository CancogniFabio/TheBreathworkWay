/* The Breathwork Way: comportamenti comuni (iniettato da tools/seo.py in fondo a ogni pagina) */
(function () {
  var LANG = (document.documentElement.lang || '').slice(0, 2);
  var IT = LANG === 'it', ES = LANG === 'es';
  function T(en, it, es) { return IT ? it : ((ES && es) ? es : en); }
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- sezioni a step che si fermano allo scroll ----------
     [data-tbw-pin=".step"]: la sezione resta ferma, ogni scroll accende lo step successivo,
     dopo l'ultimo la pagina riprende a scorrere. */
  function headerH() {
    var h = document.querySelector('#ast-mobile-header');
    if (!h || !h.offsetHeight) h = document.querySelector('#masthead .main-header-bar') || document.querySelector('#masthead');
    var r = h ? h.getBoundingClientRect() : null;
    return r && getComputedStyle(h).position !== 'static' && r.bottom > 0 ? Math.min(r.bottom, 120) : 0;
  }
  function unclip(el) {
    for (var p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      var o = getComputedStyle(p);
      if (/(hidden|auto|scroll)/.test(o.overflowY) || /(hidden|auto|scroll)/.test(o.overflowX)) p.style.overflow = 'clip';
    }
  }
  [].forEach.call(document.querySelectorAll('[data-tbw-pin]'), function (sec) {
    if (still) return;
    var steps = [].slice.call(sec.querySelectorAll(sec.getAttribute('data-tbw-pin')));
    var mode = sec.getAttribute('data-tbw-pin-mode') || '';
    var n = steps.length;
    if (n < 2) return;
    unclip(sec);
    var wrap = document.createElement('div');
    wrap.className = 'tbw-pin-wrap';
    sec.parentNode.insertBefore(wrap, sec);
    wrap.appendChild(sec);
    sec.classList.add('tbw-pin');
    var cur = -2, ticking = false;
    function layout() {
      var vh = window.innerHeight, top = headerH();
      sec.style.minHeight = (vh - top) + 'px';
      var h = sec.offsetHeight;
      var stick = top;
      if (h > vh - top) {
        // sezione più alta dello schermo: si ferma con gli step ben dentro lo schermo (centrati, o il primo
        // appena sotto il bordo alto), così il primo step non resta tagliato fuori in alto
        var sTop = steps[0].getBoundingClientRect().top - sec.getBoundingClientRect().top;
        var last = steps[n - 1], sBot = last.getBoundingClientRect().bottom - sec.getBoundingClientRect().top;
        var room = vh - top, block = sBot - sTop, gap = Math.max(24, (room - block) / 2);
        stick = Math.round(Math.max(vh - h, Math.min(top, top + gap - sTop)));
      }
      sec.style.top = stick + 'px';
      // sul telefono basta una passata di pollice per passare allo step successivo
      var stepLen = Math.round(vh * (window.innerWidth < 768 ? 0.2 : 0.45));
      wrap.style.height = (h + stepLen * n) + 'px';
      wrap._stick = stick; wrap._len = stepLen * n;
    }
    function set(i, p) {
      if (mode === 'line') {
        var list = sec.querySelector('.tbw-steps');
        if (list) {
          var first = steps[0].offsetTop, last = steps[n - 1].offsetTop;
          list.style.setProperty('--lh', Math.max(1, last - first) + 'px');
          list.style.setProperty('--p', Math.min(1, Math.max(0, i / (n - 1))).toFixed(3));
        }
      }
      if (i === cur) return;
      cur = i;
      steps.forEach(function (s, k) {
        s.classList.toggle('on', k <= i);
        s.classList.toggle('now', k === i);
        s.classList.toggle('tbw-a', k <= i);
      });
      if (mode === 'hover') {
        var t = steps[Math.max(0, i)];
        if (i >= 0) t.dispatchEvent(new Event('mouseenter'));
      }
    }
    function update() {
      ticking = false;
      var r = wrap.getBoundingClientRect();
      var scrolled = wrap._stick - r.top;
      var p = Math.max(0, Math.min(1, scrolled / wrap._len));
      var i = r.top > wrap._stick + window.innerHeight * 0.25 ? 0 : Math.min(n - 1, Math.floor(p * n));
      // se il browser non tiene ferma la sezione, quando sta uscendo dallo schermo si accendono tutti gli step
      if (sec.getBoundingClientRect().bottom < window.innerHeight * 0.75) i = n - 1;
      set(i, p);
      sec.classList.toggle('tbw-pin-live', scrolled > 0 && p < 1);
      if (mode === 'hover' && (p >= 1 || r.bottom < 0)) steps[n - 1].dispatchEvent(new Event('mouseleave'));
    }
    function req() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
    layout(); update();
    window.addEventListener('scroll', req, { passive: true });
    window.addEventListener('resize', function () { layout(); req(); });
    window.addEventListener('load', function () { layout(); req(); });
  });

  /* ---------- Offerings: su telefono la descrizione si apre sotto la scheda toccata ---------- */
  var bwo = document.getElementById('bwo-options');
  if (bwo) {
    var mq = window.matchMedia('(max-width: 767px)');
    var tabsBox = bwo.querySelector('.bwo-tabs');
    var tabs = [].slice.call(bwo.querySelectorAll('.bwo-tab'));
    var panels = [].slice.call(bwo.querySelectorAll('.bwo-panel'));
    function place() {
      if (mq.matches) {
        tabs.forEach(function (t, i) { t.after(panels[i]); });
        bwo.classList.add('tbw-acc');
      } else {
        panels.forEach(function (p) { bwo.appendChild(p); });
        bwo.classList.remove('tbw-acc');
        if (!tabs.some(function (t) { return t.classList.contains('is-on'); })) tabs[0].click();
      }
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function (e) {
        if (!mq.matches) return;
        if (t.classList.contains('is-on')) {
          e.stopImmediatePropagation();
          t.classList.remove('is-on'); t.setAttribute('aria-selected', 'false');
          panels[i].classList.remove('is-on');
          return;
        }
        setTimeout(function () {
          var y = t.getBoundingClientRect().top + window.scrollY - headerH() - 12;
          window.scrollTo({ top: y, behavior: 'smooth' });
        }, 30);
      }, true);
    });
    place();
    if (mq.addEventListener) mq.addEventListener('change', place);
  }

  /* ---------- finestra "Book this session" ---------- */
  var modal = document.getElementById('apply');
  if (modal) {
    var form = modal.querySelector('form');
    var last = null;
    function open() {
      last = document.activeElement;
      modal.hidden = false;
      document.documentElement.classList.add('tbw-modal-open');
      setTimeout(function () { var f = modal.querySelector('input[name="name"]'); if (f) f.focus(); }, 50);
    }
    function close() {
      modal.hidden = true;
      document.documentElement.classList.remove('tbw-modal-open');
      if (location.hash === '#apply') history.replaceState(null, '', location.pathname + location.search);
      if (last) last.focus();
    }
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href="#apply"]');
      if (a) {
        e.preventDefault();
        var v = a.getAttribute('data-pick'), sel = modal.querySelector('select[name="option"]');
        if (v && sel) sel.value = v;
        open();
      }
    });
    modal.addEventListener('click', function (e) { if (e.target === modal || e.target.closest('.tbw-modal-x')) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !modal.hidden) close(); });
    if (location.hash === '#apply') open();
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = form.querySelector('button[type="submit"]');
      var sel = form.querySelector('select[name="option"]');
      form.querySelector('input[name="subject"]').value = 'Book this session: ' + sel.options[sel.selectedIndex].text;
      btn.disabled = true;
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw 0;
          form.querySelector('.tbw-apply-ok').hidden = false;
          form.querySelector('.tbw-apply-err').hidden = true;
          [].forEach.call(form.querySelectorAll('label, .tbw-modal-send'), function (x) { x.style.display = 'none'; });
        })
        .catch(function () { form.querySelector('.tbw-apply-err').hidden = false; btn.disabled = false; });
    });
  }

  /* ---------- Contatti: modulo che si apre in base a cosa interessa ---------- */
  var cf = document.querySelector('.tbw-contact-form');
  if (cf) {
    var pick = cf.querySelector('select[name="interest"]');
    var subs = [].slice.call(cf.querySelectorAll('.tbw-sub'));
    function show() {
      subs.forEach(function (d) {
        var on = d.getAttribute('data-for') === pick.value;
        d.classList.toggle('on', on);
        [].forEach.call(d.querySelectorAll('input, select, textarea'), function (x) { x.disabled = !on; });
      });
    }
    pick.addEventListener('change', show);
    show();
    cf.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = [].filter.call(cf.querySelectorAll('[required]'), function (x) { return !x.disabled && !x.checkValidity(); });
      [].forEach.call(cf.querySelectorAll('.tbw-bad'), function (x) { x.classList.remove('tbw-bad'); });
      if (bad.length) { bad.forEach(function (x) { x.classList.add('tbw-bad'); }); bad[0].focus(); return; }
      var btn = cf.querySelector('button[type="submit"]');
      var sub = cf.querySelector('.tbw-sub.on select');
      cf.querySelector('input[name="subject"]').value = 'Contact: ' + pick.options[pick.selectedIndex].text +
        (sub ? ' · ' + sub.options[sub.selectedIndex].value : '');
      btn.disabled = true;
      fetch(cf.action, { method: 'POST', body: new FormData(cf), headers: { Accept: 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw 0;
          cf.querySelector('.tbw-apply-ok').hidden = false;
          cf.querySelector('.tbw-apply-err').hidden = true;
          [].forEach.call(cf.querySelectorAll('label, .tbw-sub, .tbw-modal-send'), function (x) { x.style.display = 'none'; });
        })
        .catch(function () { cf.querySelector('.tbw-apply-err').hidden = false; btn.disabled = false; });
    });
  }

  /* ---------- immagini delle cipolle: anteprima subito, il disegno animato la sostituisce quando è pronto ---------- */
  [].forEach.call(document.querySelectorAll('canvas[data-tbw-preview]'), function (cv) {
    var img = new Image();
    img.src = cv.getAttribute('data-tbw-preview');
    img.alt = '';
    img.className = 'tbw-onion-pre';
    img.setAttribute('aria-hidden', 'true');
    var par = cv.parentNode;
    if (getComputedStyle(par).position === 'static') par.style.position = 'relative';
    par.insertBefore(img, cv.nextSibling);
    function fit() {
      img.style.left = cv.offsetLeft + 'px'; img.style.top = cv.offsetTop + 'px';
      img.style.width = cv.offsetWidth + 'px'; img.style.height = cv.offsetHeight + 'px';
    }
    fit(); window.addEventListener('resize', fit); img.onload = fit;
    var ctx;
    try { ctx = cv.getContext('2d'); } catch (e) { return; }
    var t = setInterval(function () {
      try {
        var d = ctx.getImageData(cv.width >> 1, cv.height >> 1, 1, 1).data;
        if (d[3] > 0) { clearInterval(t); img.classList.add('gone'); setTimeout(function () { img.remove(); }, 700); }
      } catch (e) { clearInterval(t); }
    }, 250);
  });

  /* prefisso WhatsApp: sulle pagine italiane parte da +39 */
  if (IT || ES) [].forEach.call(document.querySelectorAll('select[name="whatsapp_country"]'), function (s) { if (s.value === '+351') s.value = IT ? '+39' : '+34'; });

  /* ---------- chiamata gratuita di 20 minuti ----------
     CALL_URL: link Calendly della chiamata. Vuoto = i bottoni portano al modulo Contatti con "chiamata" già scelta. */
  var CALL_URL = 'https://calendly.com/hello-thebreathworkway/intro-call';
  var menuContact = document.querySelector('#ast-hf-menu-1 a[href$="contact/"], #ast-hf-mobile-menu a[href$="contact/"]');
  var callHref = CALL_URL || (menuContact ? menuContact.getAttribute('href') + '?call' : null);
  if (CALL_URL) {
    [].forEach.call(document.querySelectorAll('a[data-tbw-call]'), function (a) {
      a.href = CALL_URL; a.target = '_blank'; a.rel = 'noopener';
    });
  }

  /* calendario in una finestra che si alza in basso a destra (sul telefono a tutto schermo), senza lasciare il sito */
  var calPop = null, calLast = null;
  function calOpen(from) {
    if (!calPop) {
      var st = document.createElement('style');
      st.textContent = '.tbw-calpop-bg{position:fixed;inset:0;z-index:99998;background:rgba(28,39,36,.28);opacity:0;pointer-events:none;transition:opacity .25s}'
        + '.tbw-calpop{position:fixed;right:24px;bottom:24px;z-index:99999;width:min(440px,calc(100vw - 32px));height:min(720px,calc(100vh - 120px));background:#F8F7F5;'
        + 'box-shadow:0 18px 50px rgba(28,39,36,.28);display:flex;flex-direction:column;transform:translateY(24px);opacity:0;pointer-events:none;transition:transform .3s ease,opacity .25s}'
        + '.tbw-calpop-open .tbw-calpop{transform:none;opacity:1;pointer-events:auto}.tbw-calpop-open .tbw-calpop-bg{opacity:1;pointer-events:auto}'
        + '.tbw-calpop-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 16px 14px 20px;background:#1C2724;color:#F2EEE8}'
        + '.tbw-calpop-hd b{font:400 15px/1.3 Archivo,sans-serif;letter-spacing:1px;text-transform:uppercase}'
        + '.tbw-calpop .tbw-calpop-x{appearance:none;border:0!important;background:none!important;box-shadow:none!important;color:#F2EEE8!important;font:300 30px/1 Archivo,sans-serif;width:40px;height:40px;cursor:pointer;padding:0}'
        + '.tbw-calpop-bd{flex:1;position:relative;background:#fff}.tbw-calpop-bd iframe{position:absolute;inset:0;width:100%;height:100%;border:0}'
        + '.tbw-calpop-ld{position:absolute;inset:0;display:grid;place-items:center;font:400 15px Archivo,sans-serif;color:#6B6B6B}'
        + '@media (max-width:600px){.tbw-calpop{right:0;bottom:0;width:100%;height:calc(100% - 48px);transform:translateY(100%)}}'
        + '@media (prefers-reduced-motion:reduce){.tbw-calpop,.tbw-calpop-bg{transition:none}}';
      document.head.appendChild(st);
      var bg = document.createElement('div'); bg.className = 'tbw-calpop-bg';
      calPop = document.createElement('div'); calPop.className = 'tbw-calpop';
      calPop.setAttribute('role', 'dialog'); calPop.setAttribute('aria-modal', 'true');
      calPop.setAttribute('aria-label', T('Book a free 20-minute call', 'Prenota una chiamata gratuita di 20 minuti', 'Reserva una llamada gratuita de 20 minutos'));
      calPop.innerHTML = '<div class="tbw-calpop-hd"><b>' + (T('Free call · 20 min', 'Chiamata gratuita · 20 min', 'Llamada gratuita · 20 min')) + '</b>'
        + '<button type="button" class="tbw-calpop-x" aria-label="' + (T('Close', 'Chiudi', 'Cerrar')) + '">&times;</button></div>'
        + '<div class="tbw-calpop-bd"><div class="tbw-calpop-ld">' + (T('Loading the calendar…', 'Carico il calendario…', 'Cargando el calendario…')) + '</div></div>';
      document.body.appendChild(bg); document.body.appendChild(calPop);
      bg.addEventListener('click', calClose);
      calPop.querySelector('.tbw-calpop-x').addEventListener('click', calClose);
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && document.documentElement.classList.contains('tbw-calpop-open')) calClose(); });
    }
    var bd = calPop.querySelector('.tbw-calpop-bd');
    if (!bd.querySelector('iframe')) {
      var f = document.createElement('iframe');
      f.src = CALL_URL + (CALL_URL.indexOf('?') < 0 ? '?' : '&') + 'embed_type=Inline&hide_gdpr_banner=1&embed_domain=' + encodeURIComponent(location.hostname);
      f.title = T('Calendar to book the call', 'Calendario per prenotare la chiamata', 'Calendario para reservar la llamada');
      bd.appendChild(f);
    }
    calLast = from || null;
    document.documentElement.classList.add('tbw-calpop-open');
    if (typeof callShow === 'function') callShow();
    setTimeout(function () { calPop.querySelector('.tbw-calpop-x').focus(); }, 50);
  }
  function calClose() {
    document.documentElement.classList.remove('tbw-calpop-open');
    if (typeof callShow === 'function') callShow();
    if (calLast && calLast.focus) calLast.focus();
  }
  if (CALL_URL) {
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[data-tbw-call], a.tbw-call, a[href^="' + CALL_URL + '"]');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
      e.preventDefault();
      calOpen(a);
    });
  }
  var onContact = /\/(contact|contatti|contacto|nervous-system-test|test-sistema-nervoso|test-del-sistema-nervioso)\/?$/.test(location.pathname);
  if (callHref && !onContact && !document.querySelector('.tbw-call')) {
    var cb = document.createElement('a');
    cb.className = 'tbw-call';
    cb.href = callHref;
    if (CALL_URL) { cb.target = '_blank'; cb.rel = 'noopener'; }
    var corpForm = /\/(corporate-breathwork|breathwork-aziendale|breathwork-para-empresas)\/?$/.test(location.pathname) && document.getElementById('tbw-form-modal');
    cb.textContent = corpForm ? T('Request a proposal', 'Richiedi una proposta', 'Solicita una propuesta') : T('Book a free call', 'Prenota una chiamata gratuita', 'Reserva una llamada gratuita');
    cb.setAttribute('aria-label', corpForm ? cb.textContent : T('Book a free 20-minute call', 'Prenota una chiamata gratuita di 20 minuti', 'Reserva una llamada gratuita de 20 minutos'));
    /* Corporate: apre il modulo richieste, non il calendario */
    if (corpForm) cb.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); corpForm.classList.add('tbw-modal-open'); });
    document.body.appendChild(cb);
    var foot = document.querySelector('footer, .site-footer, [data-elementor-type="footer"]');
    function callShow() {
      var past = window.scrollY > window.innerHeight * 0.6;
      var atFoot = foot && foot.getBoundingClientRect().top < window.innerHeight - 40;
      var de = document.documentElement, on = past && !atFoot && !de.classList.contains('tbw-modal-open') && !de.classList.contains('tbw-calpop-open');
      cb.classList.toggle('on', on);
      document.body.classList.toggle('tbw-call-on', on);
    }
    window.addEventListener('scroll', callShow, { passive: true });
    window.addEventListener('resize', callShow);
    callShow();
  }
  if (cf && /[?&]call\b/.test(location.search)) {
    var pk = cf.querySelector('select[name="interest"]');
    if (pk) { pk.value = 'call'; pk.dispatchEvent(new Event('change')); }
    setTimeout(function () { cf.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'center' }); }, 300);
  }

  /* calendario della chiamata dentro i moduli: compare quando si sceglie "Online" (solo se c'è CALL_URL) */
  [].forEach.call(document.querySelectorAll('select[name="where"]'), function (sel) {
    var box = sel.closest('label') && sel.closest('label').nextElementSibling;
    if (!box || !box.classList.contains('tbw-cal')) return;
    function upd() {
      var on = !!CALL_URL && sel.value === 'Online';
      box.hidden = !on;
      if (on && !box.querySelector('iframe')) {
        var f = document.createElement('iframe');
        f.src = CALL_URL + (CALL_URL.indexOf('?') < 0 ? '?' : '&') + 'embed_type=Inline&hide_gdpr_banner=1&embed_domain=' + encodeURIComponent(location.hostname);
        f.title = T('Calendar to book the call', 'Calendario per prenotare la chiamata', 'Calendario para reservar la llamada');
        f.loading = 'lazy';
        box.querySelector('.tbw-cal-frame').appendChild(f);
      }
    }
    sel.addEventListener('change', upd);
    upd();
  });

  /* campo messaggio: domanda e suggerimento cambiano in base a cosa si sceglie */
  var MSG = {
    'Calm my system': ['What makes you want to find calm right now?', 'For example: you sleep badly, your mind won’t switch off, work feels like a lot.',
                       'Perché senti il bisogno di ritrovare la calma?', 'Per esempio: dormi male, la testa non si spegne, il lavoro ti pesa.',
        '¿Qué hace que quieras recuperar la calma ahora mismo?', 'Por ejemplo: duermes mal, tu cabeza no se apaga, el trabajo te pesa.'],
    'Fix how I breathe': ['Why would you like to work on your breathing?', 'For example: you breathe through your mouth, run out of breath, or want to breathe better in sport.',
                          'Perché vorresti lavorare sul tuo respiro?', 'Per esempio: respiri con la bocca, ti manca il fiato o vuoi respirare meglio nello sport.',
        '¿Por qué te gustaría trabajar tu respiración?', 'Por ejemplo: respiras por la boca, te quedas sin aire o quieres respirar mejor haciendo deporte.'],
    'Go deeper': ['What would you like to explore in this session?', 'For example: something that feels stuck, an emotion you keep pushing down, a change you are going through.',
                  'Cosa vorresti esplorare in questa sessione?', 'Per esempio: qualcosa che senti bloccato, un’emozione che continui a reprimere, un cambiamento che stai vivendo.',
        '¿Qué te gustaría explorar en esta sesión?', 'Por ejemplo: algo que sientes atascado, una emoción que sigues guardándote, un cambio que estás viviendo.'],
    '6-week program': ['What would you like to be different after six weeks?', 'For example: sleeping better, feeling less anxious, having a practice that sticks.',
                       'Cosa vorresti che fosse diverso tra sei settimane?', 'Per esempio: dormire meglio, sentirti meno in ansia, avere una pratica che resta.',
        '¿Qué te gustaría que fuera distinto dentro de seis semanas?', 'Por ejemplo: dormir mejor, sentir menos ansiedad, tener una práctica que se quede.'],
    'Make it last': null,
    'Not sure yet': ['What is going on for you at the moment?', 'A few lines are enough. We will choose the right session together.',
                     'Cosa sta succedendo in questo periodo?', 'Bastano poche righe. La sessione giusta la scegliamo insieme.',
        '¿Qué está pasando en tu vida ahora mismo?', 'Con unas líneas basta. La sesión adecuada la elegimos juntos.'],
    call: ['What would you like to talk about on the call?', 'Two lines are enough, so I can prepare.',
           'Di cosa vorresti parlare nella chiamata?', 'Bastano due righe, così mi preparo.',
        '¿De qué te gustaría hablar en la llamada?', 'Con dos líneas basta, así me preparo.'],
    group: ['Anything I should know?', 'For example: if it is your first time, or if you are coming with friends.',
            'C’è qualcosa che dovrei sapere?', 'Per esempio: se è la prima volta o se vieni con amici.',
        '¿Hay algo que deba saber?', 'Por ejemplo: si es tu primera vez o si vienes con amigos.'],
    retreat: ['What draws you to this retreat?', 'A few lines about you and what you are hoping for.',
              'Cosa ti attira di questo ritiro?', 'Qualche riga su di te e su cosa ti aspetti.',
        '¿Qué te atrae de este retiro?', 'Unas líneas sobre ti y sobre lo que esperas.'],
    corporate: ['Tell me about your team', 'How many people, what is going on, and what you would like to achieve.',
                'Raccontami del tuo team', 'Quante persone, cosa sta succedendo e cosa vorreste ottenere.',
        'Cuéntame cómo es tu equipo', 'Cuántas personas, qué está pasando y qué os gustaría conseguir.'],
    collab: ['Tell me about your project', 'Who you are, the event or space, and the dates you have in mind.',
             'Raccontami del tuo progetto', 'Chi sei, l’evento o lo spazio e le date che hai in mente.',
        'Cuéntame tu proyecto', 'Quién eres, el evento o el espacio y las fechas que tienes en mente.'],
    other: ['How can I help?', 'A few lines are enough to give me some context.',
            'Come posso aiutarti?', 'Bastano poche righe per darmi un po’ di contesto.',
        '¿Cómo puedo ayudarte?', 'Con unas líneas basta para darme algo de contexto.']
  };
  MSG['Make it last'] = MSG['6-week program'];
  function setMsg(form, key) {
    var m = MSG[key]; var ta = form.querySelector('textarea[name="message"]');
    if (!m || !ta) return;
    var lab = ta.closest('label'); var sp = lab && lab.querySelector('span');
    if (sp) sp.textContent = T(m[0], m[2], m[4]);
    ta.placeholder = T(m[1], m[3], m[5]);
  }
  [].forEach.call(document.querySelectorAll('.tbw-apply-form'), function (f) {
    var s = f.querySelector('select[name="option"]'); if (!s) return;
    var u = function () { setMsg(f, s.value); }; s.addEventListener('change', u); u();
    // la finestra può aprirsi già con una sessione scelta
    new MutationObserver(u).observe(s, { attributes: true, childList: true });
    document.addEventListener('click', function () { setTimeout(u, 0); });
  });
  [].forEach.call(document.querySelectorAll('.tbw-contact-form'), function (f) {
    var it = f.querySelector('select[name="interest"]'), se = f.querySelector('select[name="session"]'); if (!it) return;
    var u = function () { setMsg(f, it.value === '1-1' && se ? se.value : (it.value || 'other')); };
    it.addEventListener('change', u); if (se) se.addEventListener('change', u); u();
  });
})();

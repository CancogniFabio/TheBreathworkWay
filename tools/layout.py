"""Ritocchi di struttura richiesti da Fabio (nov 2026), sulle pagine inglesi. Si può rilanciare: non duplica nulla.

Uso: python3 tools/layout.py   (lo lancia tools/rebuild.sh prima di i18n)

- sezioni a step che si fermano allo scroll (data-tbw-pin, gestite da tools/ux.js):
  Home (framework), Offerings (tre step), Corporate (how it works)
- Offerings: finestra "Book this session" con modulo di richiesta (#apply)
- Retreats & Events: Desert Way con bottone verso Ritiri Itineranti
"""
import os, re
from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# moduli: invio tramite Formspree, come gli altri moduli del sito
BOOK_ACTION = 'https://formspree.io/f/xkjgawre'
RITIRI_DW = 'https://ritiriitineranti.it/marocco'

APPLY = '''<div id="apply" class="tbw-modal" role="dialog" aria-modal="true" aria-labelledby="tbw-apply-title" hidden>
<div class="tbw-modal-box">
<button type="button" class="tbw-modal-x" aria-label="Close">×</button>
<p class="tbw-modal-eye">Book this session</p>
<h2 id="tbw-apply-title" class="tbw-modal-title">Tell me a bit about you</h2>
<p class="tbw-modal-tx">Send your request and I'll get back to you within 48 hours to find a time that works.</p>
<form class="tbw-apply-form" action="%s" method="POST">
<input type="hidden" name="subject" value="Book this session">
<label><span>Session</span><select name="option">
<option value="Calm my system">Calm my system</option>
<option value="Fix how I breathe">Fix how I breathe</option>
<option value="Go deeper">Go deeper</option>
<option value="6-week program">Make it last</option>
</select></label>
<label><span>Your name</span><input type="text" name="name" autocomplete="name" required></label>
<label><span>Email</span><input type="email" name="email" autocomplete="email" required></label>
<label class="tbw-wa"><span>WhatsApp (optional)</span><span class="tbw-phone"><select name="whatsapp_country" aria-label="Country code"><option value="+54">+54 Argentina</option><option value="+61">+61 Australia</option><option value="+43">+43 Austria</option><option value="+32">+32 Belgium</option><option value="+55">+55 Brazil</option><option value="+359">+359 Bulgaria</option><option value="+1">+1 Canada</option><option value="+56">+56 Chile</option><option value="+86">+86 China</option><option value="+57">+57 Colombia</option><option value="+385">+385 Croatia</option><option value="+357">+357 Cyprus</option><option value="+420">+420 Czech Republic</option><option value="+45">+45 Denmark</option><option value="+20">+20 Egypt</option><option value="+372">+372 Estonia</option><option value="+358">+358 Finland</option><option value="+33">+33 France</option><option value="+995">+995 Georgia</option><option value="+49">+49 Germany</option><option value="+30">+30 Greece</option><option value="+852">+852 Hong Kong</option><option value="+36">+36 Hungary</option><option value="+354">+354 Iceland</option><option value="+91">+91 India</option><option value="+62">+62 Indonesia</option><option value="+353">+353 Ireland</option><option value="+972">+972 Israel</option><option value="+39">+39 Italy</option><option value="+81">+81 Japan</option><option value="+371">+371 Latvia</option><option value="+370">+370 Lithuania</option><option value="+352">+352 Luxembourg</option><option value="+356">+356 Malta</option><option value="+52">+52 Mexico</option><option value="+373">+373 Moldova</option><option value="+377">+377 Monaco</option><option value="+212">+212 Morocco</option><option value="+31">+31 Netherlands</option><option value="+64">+64 New Zealand</option><option value="+47">+47 Norway</option><option value="+51">+51 Peru</option><option value="+63">+63 Philippines</option><option value="+48">+48 Poland</option><option selected="" value="+351">+351 Portugal</option><option value="+974">+974 Qatar</option><option value="+40">+40 Romania</option><option value="+966">+966 Saudi Arabia</option><option value="+381">+381 Serbia</option><option value="+65">+65 Singapore</option><option value="+421">+421 Slovakia</option><option value="+386">+386 Slovenia</option><option value="+27">+27 South Africa</option><option value="+82">+82 South Korea</option><option value="+34">+34 Spain</option><option value="+46">+46 Sweden</option><option value="+41">+41 Switzerland</option><option value="+66">+66 Thailand</option><option value="+90">+90 Turkey</option><option value="+380">+380 Ukraine</option><option value="+971">+971 United Arab Emirates</option><option value="+44">+44 United Kingdom</option><option value="+1">+1 United States</option><option value="+598">+598 Uruguay</option><option value="+58">+58 Venezuela</option><option value="other">Other</option></select><input type="tel" name="whatsapp_number" autocomplete="tel-national" placeholder="Phone number"></span></label>
<label><span>In person or online?</span><select name="where">
<option value="In person">In person</option>
<option value="Online">Online</option>
<option value="Not sure yet">Not sure yet</option>
</select></label>
<div class="tbw-cal" hidden><p class="tbw-cal-tx">Prefer to talk first? Pick a time for a free 20-minute online call.</p><div class="tbw-cal-frame"></div></div>
<label><span>Preferred days or times</span><input type="text" name="preferred_time" placeholder="For example: weekday mornings, from mid January"></label>
<label><span>What’s bringing you here?</span><textarea name="message" rows="4" required placeholder="A few lines are enough: how you feel right now and what you’d like to change."></textarea></label>
<label class="tbw-optin"><input type="checkbox" name="newsletter" value="yes"><span class="tbw-optin-tx">Yes, send me <b>breathe on sunday</b>: one short practice each week to start your week calmer. Free, and you can leave anytime.</span></label>
<button type="submit" class="tbw-modal-send">Send request</button>
<p class="tbw-form-note">Your details are only used to reply to your request. <a href="../privacy-policy/">Privacy Policy</a></p>
<p class="tbw-apply-ok" hidden>Thank you, your request has been sent. I'll get back to you soon.</p>
<p class="tbw-apply-err" hidden>Something went wrong. Please write to hello@thebreathworkway.com</p>
</form>
</div>
</div>''' % BOOK_ACTION


def strip_script(soup, needle):
    for sc in soup.find_all('script'):
        if sc.string and needle in sc.string:
            sc.decompose()


def framework(soup):
    cv = soup.find('canvas')
    if cv:
        cv['data-tbw-preview'] = '../assets/media/onion-framework.webp'


def home(soup):
    # "and see exactly where you are" sempre su una riga
    w = soup.select_one('.elementor-element-6bb799d .elementor-widget-container')
    if w and not w.select_one('.tbw-nw'):
        br = w.find('br')
        if br and br.next_sibling and isinstance(br.next_sibling, str) and br.next_sibling.strip():
            txt = br.next_sibling
            sp = soup.new_tag('span', attrs={'class': 'tbw-nw'})
            sp.string = txt.strip()
            txt.replace_with(sp)
    fw = soup.find(id='tbw-fw')
    if fw:
        fw['data-tbw-pin'] = '.tbw-fw-col'
        strip_script(soup, "getElementById('tbw-fw')")


def offerings(soup):
    # "book a free 20-minute call" diventa un link alla chiamata
    for t in soup.find_all(string=lambda x: x and 'book a free 20-minute call' in x):
        if t.parent.name == 'a':
            continue
        a_, b_ = str(t).split('book a free 20-minute call', 1)
        link = soup.new_tag('a', attrs={'href': '../contact/?call', 'data-tbw-call': ''})
        link.string = 'book a free 20-minute call'
        t.replace_with(NavigableString(a_), link, NavigableString(b_))
    m = soup.find(id='bwm-method')
    if m and m.find('canvas'):
        m.find('canvas')['data-tbw-preview'] = '../assets/media/onion-offerings.webp'
    if m:
        m['data-tbw-pin'] = '.bwm-step'
        m['data-tbw-pin-mode'] = 'hover'
    # schede: via la lista Where / Length / You leave with, la durata va nel sottotitolo
    for panel in soup.select('#bwo-options .bwo-panel'):
        ul = panel.select_one('ul.bwo-facts')
        tech = panel.select_one('.bwo-tech')
        if ul and tech and not tech.get('data-tbw-len'):
            ln = None
            for li in ul.find_all('li'):
                sp = li.find_all('span')
                if len(sp) == 2 and sp[0].get_text(strip=True) == 'Length':
                    ln = sp[1].get_text(strip=True)
            if ln:
                tech.string = tech.get_text(strip=True) + ' · ' + ln
                tech['data-tbw-len'] = '1'
        if ul:
            ul.decompose()
        if tech and tech.get_text().endswith(' · 6 weeks'):  # già detto nel titolo
            tech.string = tech.get_text()[:-len(' · 6 weeks')]
    old = soup.find(id='apply')
    if old:
        old.decompose()
    # la finestra deve stare PRIMA dello script tbw-ux, che la cerca appena parte
    frag = BeautifulSoup(APPLY, 'html.parser')
    ux = soup.find('script', id='tbw-ux')
    if ux:
        ux.insert_before(frag)
    else:
        soup.body.append(frag)


def corporate(soup):
    h = soup.find(id='tbw-how')
    if h:
        # si ferma tutta la sezione, titolo compreso
        for x in [h] + list(h.parents):
            if 'e-parent' in (x.get('class') or []):
                h = x
                break
        h['data-tbw-pin'] = '.tbw-step'
        h['data-tbw-pin-mode'] = 'line'
        strip_script(soup, "getElementById('tbw-how')")
    corporate_photos(soup)


CORP_IMG = {'DSC06651': ('corp-format', 1000, 1500, 'Fabio smiling as he walks through the room during a corporate breathwork session'),
            'DSC06655-e1788954490569': ('corp-session', 1000, 1500, 'Fabio playing a gong during a corporate breathwork session')}

CORP_GAL = """<section class="tbw-corp-gal" id="tbw-corp-gal">
<div class="tbw-cg-in">
<p class="tbw-cg-lab">In practice</p>
<h2 class="tbw-cg-h">Inside a <b>corporate session</b></h2>
<p class="tbw-cg-p">From the room set up before anyone arrives to the last breath together.</p>
<div class="tbw-cg-grid">
<figure class="tbw-cg-a"><img src="../assets/media/2026/12/corp-g1.webp" width="1400" height="1050" loading="lazy" decoding="async" alt="Team members sitting on mats during a breathwork session"></figure>
<figure><img src="../assets/media/2026/12/corp-g2.webp" width="900" height="1124" loading="lazy" decoding="async" alt="Fabio lighting a candle while preparing the space"></figure>
<figure><img src="../assets/media/2026/12/corp-g3.webp" width="900" height="1124" loading="lazy" decoding="async" alt="The room set up with mats and rolled towels before the session"></figure>
<figure class="tbw-cg-w"><img src="../assets/media/2026/12/corp-g4.webp" width="1400" height="1050" loading="lazy" decoding="async" alt="Welcome kit with a striped towel, palo santo and a Deep Breath card"></figure>
</div>
</div>
<style>
.tbw-corp-gal{background:#F8F7F5;padding:96px 0 24px}
.tbw-cg-in{width:min(1152px,90vw);margin:0 auto}
html body .tbw-corp-gal .tbw-cg-lab{font-family:Archivo,sans-serif!important;font-size:16px!important;font-weight:300!important;letter-spacing:1.5px!important;text-transform:uppercase!important;color:#436F67!important;margin:0 0 12px!important}
html body .tbw-corp-gal .tbw-cg-h{font-family:Antonio,sans-serif!important;font-size:50px!important;font-weight:300!important;line-height:1.3!important;letter-spacing:normal!important;text-transform:none!important;color:#2C2823!important;margin:0 0 16px!important}
html body .tbw-corp-gal .tbw-cg-h b{font-weight:700!important;color:inherit!important}
.tbw-cg-p{font-family:Archivo,sans-serif;font-size:17px;line-height:1.6;letter-spacing:-.3px;color:#696969;margin:0;max-width:60ch}
.tbw-cg-grid{display:grid;grid-template-columns:1.35fr 1fr 1fr;gap:16px;margin-top:40px}
.tbw-cg-grid figure{margin:0;overflow:hidden;background:#E9ECE9;aspect-ratio:4/5}
.tbw-cg-grid .tbw-cg-a{grid-row:span 2;aspect-ratio:auto}
.tbw-cg-grid .tbw-cg-w{grid-column:span 2;aspect-ratio:16/9}
.tbw-cg-grid img{display:block;width:100%;height:100%;object-fit:cover}
@media (max-width:1024px){html body .tbw-corp-gal .tbw-cg-h{font-size:40px!important}}
@media (max-width:767px){.tbw-corp-gal{padding:64px 0 8px}html body .tbw-corp-gal .tbw-cg-h{font-size:34px!important}.tbw-cg-grid{grid-template-columns:1fr 1fr;gap:10px;margin-top:28px}.tbw-cg-grid .tbw-cg-a,.tbw-cg-grid .tbw-cg-w{grid-column:span 2;grid-row:auto;aspect-ratio:4/3}}
</style>
</section>"""


def corporate_photos(soup):
    # foto dell'evento a Faro: testata, formati, sessione + piccola galleria
    for st in soup.find_all('style'):
        t = st.string or ''
        if 'DSC06653.jpg.webp' in t:
            t = t.replace('2026/09/DSC06653.jpg.webp', '2026/12/corp-hero.webp')
            st.string = t
    css = soup.find(id='tbw-corp-hero-css')
    if not css:
        css = soup.new_tag('style', id='tbw-corp-hero-css')
        soup.head.append(css)
    if True:
        css.string = ('html body .elementor-element-7f9352e3,html body .elementor-element-7f9352e3 > .elementor-motion-effects-container > .elementor-motion-effects-layer'
                      '{background-image:url("../assets/media/2026/12/corp-hero.webp")!important;background-position:50% 55%!important;background-size:cover!important}'
                      'html body .elementor-3524 .elementor-element.elementor-element-7f9352e3::before{opacity:0.38!important}'
                      'html body .elementor-3524 .elementor-element.elementor-element-7f9352e3.e-flex.e-con{background-position:50% 55%!important}')
    for m in soup.find_all('meta'):
        c = m.get('content') or ''
        if 'DSC06653' in c:
            m['content'] = 'https://www.thebreathworkway.com/assets/media/2026/12/corp-hero.webp'
    for img in soup.find_all('img'):
        src = img.get('src') or ''
        for key, (name, w, h, alt) in CORP_IMG.items():
            if '/' + key in src:
                img['src'] = '../assets/media/2026/12/%s.webp' % name
                img['width'], img['height'], img['alt'] = str(w), str(h), alt
                for a in ('srcset', 'sizes', 'data-src', 'data-srcset'):
                    if img.has_attr(a):
                        del img[a]
    for srcel in soup.find_all('source'):
        for a in ('srcset', 'data-srcset'):
            v = srcel.get(a) or ''
            for key, (name, w, h, alt) in CORP_IMG.items():
                if '/' + key in v:
                    srcel[a] = '../assets/media/2026/12/%s.webp' % name
    old = soup.find(id='tbw-corp-gal')
    if old:
        old.decompose()
    sec = soup.select_one('.elementor-element-eacab30')
    if sec:
        sec.insert_after(BeautifulSoup(CORP_GAL, 'html.parser'))


def retreats(soup):
    for sp in soup.select('.tbw-dw-more span'):  # niente freccia
        sp.decompose()
    col = soup.select_one('.elementor-element-5c95f5f')
    if col and not col.select_one('.tbw-dw-more'):
        a = soup.new_tag('a', attrs={'class': 'tbw-dw-more', 'href': RITIRI_DW, 'target': '_blank', 'rel': 'noopener'})
        a.string = 'Explore more'
        wrap = soup.new_tag('div', attrs={'class': 'tbw-dw-cta'})
        wrap.append(a)
        col.append(wrap)


CONTACT_FORM = """<form class="tbw-contact-form" action="%s" method="POST" novalidate>
<input type="hidden" name="subject" value="Contact form">
<label><span>Full name</span><input type="text" name="name" autocomplete="name" required></label>
<label><span>Email</span><input type="email" name="email" autocomplete="email" required></label>
<label class="tbw-wa"><span>WhatsApp (optional)</span><span class="tbw-phone"><select name="whatsapp_country" aria-label="Country code"><option value="+54">+54 Argentina</option><option value="+61">+61 Australia</option><option value="+43">+43 Austria</option><option value="+32">+32 Belgium</option><option value="+55">+55 Brazil</option><option value="+359">+359 Bulgaria</option><option value="+1">+1 Canada</option><option value="+56">+56 Chile</option><option value="+86">+86 China</option><option value="+57">+57 Colombia</option><option value="+385">+385 Croatia</option><option value="+357">+357 Cyprus</option><option value="+420">+420 Czech Republic</option><option value="+45">+45 Denmark</option><option value="+20">+20 Egypt</option><option value="+372">+372 Estonia</option><option value="+358">+358 Finland</option><option value="+33">+33 France</option><option value="+995">+995 Georgia</option><option value="+49">+49 Germany</option><option value="+30">+30 Greece</option><option value="+852">+852 Hong Kong</option><option value="+36">+36 Hungary</option><option value="+354">+354 Iceland</option><option value="+91">+91 India</option><option value="+62">+62 Indonesia</option><option value="+353">+353 Ireland</option><option value="+972">+972 Israel</option><option value="+39">+39 Italy</option><option value="+81">+81 Japan</option><option value="+371">+371 Latvia</option><option value="+370">+370 Lithuania</option><option value="+352">+352 Luxembourg</option><option value="+356">+356 Malta</option><option value="+52">+52 Mexico</option><option value="+373">+373 Moldova</option><option value="+377">+377 Monaco</option><option value="+212">+212 Morocco</option><option value="+31">+31 Netherlands</option><option value="+64">+64 New Zealand</option><option value="+47">+47 Norway</option><option value="+51">+51 Peru</option><option value="+63">+63 Philippines</option><option value="+48">+48 Poland</option><option selected="" value="+351">+351 Portugal</option><option value="+974">+974 Qatar</option><option value="+40">+40 Romania</option><option value="+966">+966 Saudi Arabia</option><option value="+381">+381 Serbia</option><option value="+65">+65 Singapore</option><option value="+421">+421 Slovakia</option><option value="+386">+386 Slovenia</option><option value="+27">+27 South Africa</option><option value="+82">+82 South Korea</option><option value="+34">+34 Spain</option><option value="+46">+46 Sweden</option><option value="+41">+41 Switzerland</option><option value="+66">+66 Thailand</option><option value="+90">+90 Turkey</option><option value="+380">+380 Ukraine</option><option value="+971">+971 United Arab Emirates</option><option value="+44">+44 United Kingdom</option><option value="+1">+1 United States</option><option value="+598">+598 Uruguay</option><option value="+58">+58 Venezuela</option><option value="other">Other</option></select><input type="tel" name="whatsapp_number" autocomplete="tel-national" placeholder="Phone number"></span></label>
<label><span>I'm interested in</span><select name="interest" required>
<option value="">Choose one</option>
<option value="call">A free 20-minute call</option>
<option value="1-1">A one-to-one session or programme</option>
<option value="group">Group breathwork and events</option>
<option value="retreat">Joining a retreat</option>
<option value="corporate">Corporate breathwork for my team</option>
<option value="collab">A collaboration</option>
<option value="other">Something else</option>
</select></label>
<div class="tbw-sub" data-for="1-1"><label><span>Which session?</span><select name="session">
<option value="Calm my system">Calm my system · Nervous system regulation</option>
<option value="Fix how I breathe">Fix how I breathe · Breathing mechanics</option>
<option value="Go deeper">Go deeper · Conscious Connected Breathwork</option>
<option value="Make it last">Make it last · 6-week programme</option>
<option value="Not sure yet">Not sure yet, help me choose</option>
</select></label>
<label><span>In person or online?</span><select name="where">
<option value="In person">In person</option><option value="Online">Online</option><option value="Not sure yet">Not sure yet</option>
</select></label>
<div class="tbw-cal" hidden><p class="tbw-cal-tx">Prefer to talk first? Pick a time for a free 20-minute online call.</p><div class="tbw-cal-frame"></div></div></div>
<div class="tbw-sub" data-for="group"><label><span>Which one?</span><select name="event">
<option value="Weekly Breathwork">Weekly Breathwork</option>
<option value="Breathwork Ceremony">Breathwork Ceremony</option>
<option value="Breathwork and Ocean Dip">Breathwork and Ocean Dip</option>
</select></label></div>
<div class="tbw-sub" data-for="retreat"><label><span>Which retreat?</span><select name="retreat">
<option value="The Desert Way, Morocco, 21-27 April 2027">The Desert Way · Morocco, 21-27 April 2027</option>
<option value="Private retreat for my group">A private retreat for my group</option>
</select></label></div>
<div class="tbw-sub" data-for="corporate"><label><span>Company</span><input type="text" name="company" autocomplete="organization"></label>
<label><span>Which format?</span><select name="format">
<option value="Single session">Single session · 60-90 min</option>
<option value="Deep immersion">Deep immersion · 2-3 h</option>
<option value="Weekly reset programme">Weekly reset programme</option>
<option value="Corporate retreat">Corporate retreat · one or more days</option>
<option value="Not sure yet">Not sure yet, let's talk</option>
</select></label>
<label><span>How many people?</span><input type="text" name="team_size" inputmode="numeric"></label></div>
<div class="tbw-sub" data-for="collab"><label><span>What kind of collaboration?</span><select name="collaboration">
<option value="Retreat">I organise retreats</option>
<option value="Event or conference">Event, festival or conference</option>
<option value="Wellness venue or studio">Wellness venue or studio</option>
<option value="Content or media">Content, podcast or media</option>
<option value="Other">Something else</option>
</select></label></div>
<label><span>Your message</span><textarea name="message" rows="5" required placeholder="A few lines are enough to give me some context."></textarea></label>
<label class="tbw-optin"><input type="checkbox" name="newsletter" value="yes"><span class="tbw-optin-tx">Yes, send me <b>breathe on sunday</b>: one short practice each week to start your week calmer. Free, and you can leave anytime.</span></label>
<button type="submit" class="tbw-modal-send">Send message</button>
<p class="tbw-form-note">Your details are only used to reply to your message. <a href="../privacy-policy/">Privacy Policy</a></p>
<p class="tbw-apply-ok" hidden>Thank you, your message has been sent. I'll get back to you within 48 hours.</p>
<p class="tbw-apply-err" hidden>Something went wrong. Please write to hello@thebreathworkway.com</p>
</form>""" % BOOK_ACTION


def contact(soup):
    w = soup.select_one('.elementor-element-78e9bec')
    if w:
        box = w.select_one('.elementor-widget-container') or w
        box.clear()
        box.append(BeautifulSoup(CONTACT_FORM, 'html.parser'))
        w['data-widget_type'] = 'html.default'
        w['class'] = [c for c in w.get('class', []) if c != 'elementor-widget-shortcode'] + ['elementor-widget-html']
    # stili e script di Fluent Forms non servono più
    for el in soup.select('link[href*="fluentform"], link[id*="fluent"], style[id*="fluent"], script[src*="fluentform"], script[id*="fluent"]'):
        el.decompose()


CALL_CTA = """<div id="tbw-call-cta" class="tbw-call-cta" hidden>
<div class="tbw-call-cta-eye">Next step</div>
<p class="tbw-call-cta-tx">Want to talk through your results? Book a free 20-minute call and we'll look at where to start.</p>
<a class="tbw-modal-send tbw-call-btn" data-tbw-call href="../contact/?call">Book a free call</a>
</div>"""


def test(soup):
    old = soup.find(id='tbw-call-cta')
    if old:
        old.decompose()
    slot = soup.find(id='brevo-embed-slot')
    if slot:
        slot.insert_after(BeautifulSoup(CALL_CTA, 'html.parser'))
    for sc in soup.find_all('script'):
        t = sc.string or ''
        a = "tbwFi('brevo-embed-slot').style.display='none';"
        if a in t and 'tbw-call-cta' not in t:
            sc.string = t.replace(a, a + "var tcc=document.getElementById('tbw-call-cta');if(tcc)tcc.hidden=false;")


def clean_all():
    """su tutte le pagine inglesi: via sezioni nascoste ovunque e resti del carrello WooCommerce"""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import i18n
    n = 0
    for slug, f in i18n.page_files():
        p = os.path.join(ROOT, f)
        soup = BeautifulSoup(open(p, encoding='utf-8').read(), 'html.parser')
        ch = False
        for el in soup.select('.elementor-hidden-desktop.elementor-hidden-tablet.elementor-hidden-mobile'):
            el.decompose(); ch = True; n += 1
        for el in soup.select('#storeengine-mini-cart-drawer-root, .storeengine-mini-cart, .ast-site-header-cart, .ast-header-woo-cart'):
            el.decompose(); ch = True; n += 1
        # logo in alto come nel footer: "Breathwork" in grassetto
        for a in soup.select('.site-title a'):
            if not a.find('b'):
                a.clear(); a.append('The '); bb = soup.new_tag('b'); bb.string = 'Breathwork'; a.append(bb); a.append(' Way'); ch = True
        if ch:
            open(p, 'w', encoding='utf-8').write(str(soup))
    print('pulizia:', n, 'blocchi nascosti tolti')


clean_all()

PAGES = {'nervous-system-test/index.html': test, 'contact/index.html': contact, 'index.html': home, 'framework/index.html': framework, 'breathwork-lisbon/index.html': offerings,
         'corporate-breathwork/index.html': corporate, 'retreats-events/index.html': retreats}

for f, fn in PAGES.items():
    p = os.path.join(ROOT, f)
    soup = BeautifulSoup(open(p, encoding='utf-8').read(), 'html.parser')
    fn(soup)
    open(p, 'w', encoding='utf-8').write(str(soup))
print('layout ok')

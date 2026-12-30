# Builds the Athletes page in IT and ES from the English page; adds language switch + mobile menu to all three.
import re, os, sys
R = sys.argv[1]
SRC = os.path.join(R, 'breathwork-for-athletes/index.html')
LIVE = 'https://www.thebreathworkway.com'
PAGES = {
 'en': ('breathwork-for-athletes', '../', [('Framework','/framework/'),('Offerings','/breathwork-lisbon/'),('Corporate','/corporate-breathwork/'),('Athletes',None),('Retreats &amp; Events','/retreats-events/'),('About Me','/about-me/')], '/'),
 'it': ('breathwork-per-atleti', '../../', [('Come lavoro','/it/metodo/'),('Percorsi','/it/percorsi/'),('Aziende','/it/breathwork-aziendale/'),('Atleti',None),('Ritiri &amp; Eventi','/it/ritiri-ed-eventi/'),('Chi sono','/it/chi-sono/')], '/it/'),
 'es': ('breathwork-para-deportistas', '../../', [('Cómo trabajo','/es/metodo/'),('Sesiones','/es/programas/'),('Empresas','/es/breathwork-para-empresas/'),('Deportistas',None),('Retiros y eventos','/es/retiros-y-eventos/'),('Sobre mí','/es/sobre-mi/')], '/es/'),
}
URL = {lg: LIVE + ('' if lg == 'en' else '/' + lg) + '/' + p[0] + '/' for lg, p in PAGES.items()}

T = [  # (english, italiano, español) exactly as in the HTML
('<html lang="en">','<html lang="it">','<html lang="es">'),
('<title>Breathwork for Athletes | The Breathwork Way</title>','<title>Breathwork per atleti | The Breathwork Way</title>','<title>Breathwork para deportistas | The Breathwork Way</title>'),
('Breath and nervous system training for runners, HYROX athletes, teams and fight sports. Train better, recover faster and stay clear on race day. Book a free call.',
 'Allenamento del respiro e del sistema nervoso per runner, atleti HYROX, squadre e sport da combattimento. Allenati meglio, recupera prima e resta lucido il giorno della gara. Prenota una chiamata gratuita.',
 'Entrenamiento de la respiración y del sistema nervioso para corredores, atletas de HYROX, equipos y deportes de combate. Entrena mejor, recupérate antes y mantén la cabeza clara el día de la carrera. Reserva una llamada gratuita.'),
('<meta property="og:title" content="Breathwork for Athletes | The Breathwork Way">','<meta property="og:title" content="Breathwork per atleti | The Breathwork Way">','<meta property="og:title" content="Breathwork para deportistas | The Breathwork Way">'),
('Breath and nervous system training for runners, HYROX athletes, teams and fight sports.">','Allenamento del respiro e del sistema nervoso per runner, atleti HYROX, squadre e sport da combattimento.">','Entrenamiento de la respiración y del sistema nervioso para corredores, atletas de HYROX, equipos y deportes de combate.">'),
('aria-label="Breathwork for athletes"','aria-label="Breathwork per atleti"','aria-label="Breathwork para deportistas"'),
('alt="Athletes lying on mats during a breathwork session, seen from above"','alt="Atleti sdraiati sui tappetini durante una sessione di breathwork, visti dall\'alto"','alt="Deportistas tumbados en las esterillas durante una sesión de breathwork, vistos desde arriba"'),
('<h1>Breathwork for <b>athletes</b></h1>','<h1>Breathwork per <b>atleti</b></h1>','<h1>Breathwork para <b>deportistas</b></h1>'),
('I help athletes use their breath to train better, recover faster and stay clear during a race or a competition.',
 'Aiuto gli atleti a usare il respiro per allenarsi meglio, recuperare prima e restare lucidi in gara o in competizione.',
 'Ayudo a los deportistas a usar la respiración para entrenar mejor, recuperarse antes y mantener la cabeza clara en una carrera o una competición.'),
('>Apply here<','>Candidati qui<','>Solicítalo aquí<'),
('aria-label="What we work on"','aria-label="Su cosa lavoriamo"','aria-label="En qué trabajamos"'),
('<b>Performance</b><span>Train smarter, waste less energy</span>','<b>Performance</b><span>Allenati in modo più intelligente, sprechi meno energia</span>','<b>Rendimiento</b><span>Entrena con cabeza, gasta menos energía</span>'),
('<span>A nervous system that bounces back</span>','<span>Un sistema nervoso che si riprende in fretta</span>','<span>Un sistema nervioso que se recupera rápido</span>'),
('<b>CO₂ tolerance</b><span>Calm breathing under load</span>','<b>Tolleranza alla CO₂</b><span>Respiro calmo sotto sforzo</span>','<b>Tolerancia al CO₂</b><span>Respiración tranquila bajo esfuerzo</span>'),
('<b>Focus</b><span>Clear head when it counts</span>','<b>Focus</b><span>Testa lucida quando conta</span>','<b>Foco</b><span>Cabeza clara cuando importa</span>'),
('<small>Trusted by</small>','<small>Hanno scelto di lavorare con me</small>','<small>Han confiado en mí</small>'),
('alt="FISSW, Italian Surfing, Water Ski and Wakeboard Federation"','alt="FISSW, Federazione Italiana Surfing, Sci Nautico e Wakeboard"','alt="FISSW, Federación Italiana de Surf, Esquí Náutico y Wakeboard"'),
('alt="Fabio speaking to a group of athletes lying on mats"','alt="Fabio parla a un gruppo di atleti sdraiati sui tappetini"','alt="Fabio hablando a un grupo de deportistas tumbados en las esterillas"'),
('<p class="lab">Why breath</p>','<p class="lab">Perché il respiro</p>','<p class="lab">Por qué la respiración</p>'),
('Most athletes never <b>train their breath</b>','La maggior parte degli atleti non <b>allena mai il respiro</b>','La mayoría de los deportistas nunca <b>entrena su respiración</b>'),
("You plan your intervals, your long sessions and your strength days in detail, but breathing usually gets left to chance, and you notice it when you're tired, when it gets short and fast, your heart rate climbs and your head follows straight after.",
 "Pianifichi nel dettaglio ripetute, lunghi e giornate di forza, ma il respiro di solito resta affidato al caso, e te ne accorgi quando sei stanco: diventa corto e veloce, il battito sale e la testa va subito dietro.",
 "Planificas al detalle las series, las tiradas largas y los días de fuerza, pero la respiración suele quedar al azar, y lo notas cuando estás cansado: se vuelve corta y rápida, las pulsaciones suben y la cabeza va justo detrás."),
("In my sessions we start with simple things you can use from the first day, like breathing through the nose at easy pace, getting your breath back quickly after a hard effort and staying calm before a race or a fight, and we build from there into a way of training that you can keep for years.",
 "Nelle mie sessioni partiamo da cose semplici che puoi usare dal primo giorno, come respirare dal naso a ritmo facile, recuperare il fiato in fretta dopo uno sforzo intenso e restare calmo prima di una gara o di un incontro, e da lì costruiamo un modo di allenarti che puoi portarti dietro per anni.",
 "En mis sesiones empezamos por cosas sencillas que puedes usar desde el primer día, como respirar por la nariz a ritmo suave, recuperar el aliento rápido después de un esfuerzo intenso y mantener la calma antes de una carrera o un combate, y a partir de ahí construimos una forma de entrenar que puedes mantener durante años."),
("<b>Who it's for</b><span>Runners, HYROX athletes, football players, fight sports like judo and BJJ, water sports, clubs and coaches</span>",
 "<b>Per chi è</b><span>Runner, atleti HYROX, calciatori, sport da combattimento come judo e BJJ, sport acquatici, club e allenatori</span>",
 "<b>Para quién es</b><span>Corredores, atletas de HYROX, futbolistas, deportes de combate como judo y BJJ, deportes acuáticos, clubes y entrenadores</span>"),
("<b>Where</b><span>On the beach, at the track, in your gym or online</span>","<b>Dove</b><span>In spiaggia, in pista, nella tua palestra oppure online</span>","<b>Dónde</b><span>En la playa, en la pista, en tu gimnasio u online</span>"),
("<b>What you take home</b><span>A whole new approach to training, more sustainable and more efficient, that stays with you long after our sessions</span>",
 "<b>Cosa ti porti a casa</b><span>Un approccio nuovo all'allenamento, più sostenibile e più efficiente, che resta con te anche dopo le nostre sessioni</span>",
 "<b>Qué te llevas</b><span>Una forma nueva de entrenar, más sostenible y más eficiente, que se queda contigo mucho después de nuestras sesiones</span>"),
('aria-label="Moments from the sessions"','aria-label="Momenti dalle sessioni"','aria-label="Momentos de las sesiones"'),
('alt="An athlete kneeling on his mat, hands on his waist, eyes down, with the group breathing behind him"','alt="Un atleta in ginocchio sul tappetino, mani sui fianchi, sguardo basso, con il gruppo che respira dietro di lui"','alt="Un deportista de rodillas en la esterilla, manos en la cintura, mirada baja, con el grupo respirando detrás"'),
('alt="Two athletes sitting cross-legged with eyes closed during a breathwork session"','alt="Due atleti seduti a gambe incrociate a occhi chiusi durante una sessione di breathwork"','alt="Dos deportistas sentados con las piernas cruzadas y los ojos cerrados durante una sesión de breathwork"'),
('alt="Two runners in Nordic Tigon kit lying on the floor, hands on their belly, seen from above"','alt="Due runner in divisa Nordic Tigon sdraiate a terra, mani sulla pancia, viste dall\'alto"','alt="Dos corredoras con equipación Nordic Tigon tumbadas en el suelo, manos en el abdomen, vistas desde arriba"'),
('<p class="lab">What changes</p>','<p class="lab">Cosa cambia</p>','<p class="lab">Qué cambia</p>'),
('What athletes <b>notice first</b>','Cosa notano <b>per primo</b> gli atleti','Lo primero que <b>notan</b> los deportistas'),
('Nothing magic here, these are simply the things athletes tell me they notice after a few weeks of regular practice.',
 'Niente di magico: sono semplicemente le cose che gli atleti mi raccontano di notare dopo qualche settimana di pratica regolare.',
 'Nada mágico: son simplemente las cosas que los deportistas me cuentan que notan tras unas semanas de práctica regular.'),
('<h3><b>Easier</b> pacing</h3>','<h3>Ritmo <b>più facile</b></h3>','<h3>Ritmo <b>más fácil</b></h3>'),
('Easy sessions start to feel easier when you can keep your breathing slow and through the nose, and you save energy for the hard ones.',
 'Gli allenamenti lenti diventano più leggeri quando riesci a tenere il respiro lento e dal naso, e risparmi energia per quelli duri.',
 'Los entrenamientos suaves se vuelven más fáciles cuando puedes mantener la respiración lenta y por la nariz, y guardas energía para los duros.'),
('<h3><b>Quicker</b> recovery</h3>','<h3>Recupero <b>più rapido</b></h3>','<h3>Recuperación <b>más rápida</b></h3>'),
('You get your breath and your heart rate back faster between intervals, rounds, sets or HYROX stations, so every effort starts from a calmer place.',
 'Recuperi fiato e battito più in fretta tra ripetute, round, serie o stazioni HYROX, così ogni sforzo parte da una base più calma.',
 'Recuperas el aliento y las pulsaciones más rápido entre series, asaltos, sets o estaciones de HYROX, así cada esfuerzo empieza desde un lugar más tranquilo.'),
('<h3><b>Better sleep</b> before race day</h3>','<h3><b>Dormi meglio</b> prima della gara</h3>','<h3><b>Duermes mejor</b> antes de la carrera</h3>'),
("A few minutes in the evening that help you switch off and actually sleep in the nights before a race, when the head usually won't stop.",
 "Pochi minuti la sera che ti aiutano a staccare e a dormire davvero nelle notti prima di una gara, quando di solito la testa non si ferma.",
 "Unos minutos por la noche que te ayudan a desconectar y dormir de verdad las noches antes de una carrera, cuando la cabeza no suele parar."),
('<h3><b>Calmer</b> at the start</h3>','<h3><b>Più calmo</b> alla partenza</h3>','<h3><b>Más tranquilo</b> en la salida</h3>'),
("A short routine for the start line or the first whistle, so the nerves don't take over your breathing when it counts.",
 "Una breve routine per la linea di partenza o il primo fischio, così l'agitazione non si prende il tuo respiro proprio quando conta.",
 "Una rutina corta para la línea de salida o el primer silbato, para que los nervios no se apoderen de tu respiración cuando importa."),
('aria-label="Breathing sessions with running groups"','aria-label="Sessioni di respiro con gruppi di corsa"','aria-label="Sesiones de respiración con grupos de running"'),
('alt="Fabio leading a running group through belly breathing before a run"','alt="Fabio guida un gruppo di corsa nella respirazione addominale prima di correre"','alt="Fabio guiando a un grupo de running en la respiración abdominal antes de correr"'),
('alt="A runner in a Nordic Tigon race suit breathing into her belly with the group behind her"','alt="Una runner in body da gara Nordic Tigon respira nella pancia con il gruppo dietro di lei"','alt="Una corredora con mono de competición Nordic Tigon respirando hacia el abdomen con el grupo detrás"'),
('<p class="lab">Formats</p>','<p class="lab">Formati</p>','<p class="lab">Formatos</p>'),
('How we can <b>work together</b>','Come possiamo <b>lavorare insieme</b>','Cómo podemos <b>trabajar juntos</b>'),
('<p class="meta">Group session · 60-75 min</p><h3><b>Club</b> &amp; team session</h3>','<p class="meta">Sessione di gruppo · 60-75 min</p><h3>Sessione per <b>club</b> e squadre</h3>','<p class="meta">Sesión de grupo · 60-75 min</p><h3>Sesión para <b>clubes</b> y equipos</h3>'),
('A practical session for your club, team or event, where everyone learns the basics and goes home with a few drills they can start using the same week.',
 'Una sessione pratica per il tuo club, la tua squadra o il tuo evento, in cui tutti imparano le basi e tornano a casa con qualche esercizio da usare già la stessa settimana.',
 'Una sesión práctica para tu club, tu equipo o tu evento, en la que todos aprenden lo básico y se van a casa con algunos ejercicios que pueden empezar a usar esa misma semana.'),
('<i>Best for:</i> run clubs, football teams, fight gyms, HYROX boxes, brand events','<i>Ideale per:</i> run club, squadre di calcio, palestre di sport da combattimento, box HYROX, eventi di brand','<i>Ideal para:</i> clubes de running, equipos de fútbol, gimnasios de combate, boxes de HYROX, eventos de marca'),
('<p class="meta">4 to 8 weeks before the race</p><h3><b>Race</b> preparation</h3>','<p class="meta">Da 4 a 8 settimane prima della gara</p><h3>Preparazione alla <b>gara</b></h3>','<p class="meta">De 4 a 8 semanas antes de la carrera</p><h3>Preparación para la <b>carrera</b></h3>'),
('This is mostly mind training that sits on top of what you already do, working on how you handle pressure, nerves and fatigue in the weeks before the race, so you arrive clear and in control.',
 "È soprattutto allenamento mentale che si aggiunge a quello che fai già: lavoriamo su come gestisci pressione, agitazione e fatica nelle settimane prima della gara, così arrivi lucido e padrone di te.",
 'Es sobre todo entrenamiento mental que se suma a lo que ya haces: trabajamos cómo gestionas la presión, los nervios y la fatiga en las semanas previas a la carrera, para que llegues con la cabeza clara y en control.'),
('<i>Best for:</i> HYROX, marathons, competitions and fights','<i>Ideale per:</i> HYROX, maratone, competizioni e incontri','<i>Ideal para:</i> HYROX, maratones, competiciones y combates'),
('<p class="meta">1:1 programme · 3 to 6 months</p><h3><b>Performance</b> breathing</h3>','<p class="meta">Percorso 1:1 · da 3 a 6 mesi</p><h3>Respiro per la <b>performance</b></h3>','<p class="meta">Programa 1:1 · de 3 a 6 meses</p><h3>Respiración para el <b>rendimiento</b></h3>'),
('One to one, online or in Lisbon, where I look at how you breathe at rest and when you train, and then we build a plan that fits around your season and changes the way you train for good.',
 'Uno a uno, online o a Lisbona: guardo come respiri a riposo e in allenamento, poi costruiamo un piano che si adatta alla tua stagione e cambia per sempre il modo in cui ti alleni.',
 'Uno a uno, online o en Lisboa: observo cómo respiras en reposo y cuando entrenas, y luego construimos un plan que se adapta a tu temporada y cambia para siempre tu forma de entrenar.'),
('<i>Best for:</i> athletes with a race or a season goal','<i>Ideale per:</i> atleti con una gara o un obiettivo di stagione','<i>Ideal para:</i> deportistas con una carrera o un objetivo de temporada'),
('<p class="lab">Questions</p>','<p class="lab">Domande</p>','<p class="lab">Preguntas</p>'),
('What athletes <b>ask me</b>','Cosa mi <b>chiedono</b> gli atleti','Lo que me <b>preguntan</b> los deportistas'),
('alt="Athletes sitting cross-legged with eyes closed during a breathwork session"','alt="Atleti seduti a gambe incrociate a occhi chiusi durante una sessione di breathwork"','alt="Deportistas sentados con las piernas cruzadas y los ojos cerrados durante una sesión de breathwork"'),
('<summary>Do I need any experience?</summary><p>No, we start from how you breathe today and build from there, so if you can train, you can do this.</p>',
 '<summary>Serve esperienza?</summary><p>No, partiamo da come respiri oggi e costruiamo da lì: se riesci ad allenarti, puoi farlo.</p>',
 '<summary>¿Necesito experiencia?</summary><p>No, partimos de cómo respiras hoy y construimos desde ahí: si puedes entrenar, puedes hacerlo.</p>'),
("<summary>Is this the same as Wim Hof breathing?</summary><p>There's some overlap, but most of what we do is slower and quieter, the kind of breathing you can actually use while you train and race. Stronger techniques come later, if they make sense for you.</p>",
 "<summary>È come il metodo Wim Hof?</summary><p>Ci sono dei punti in comune, ma quasi tutto quello che facciamo è più lento e silenzioso, il tipo di respiro che puoi usare davvero mentre ti alleni e gareggi. Le tecniche più intense arrivano dopo, se hanno senso per te.</p>",
 "<summary>¿Es lo mismo que la respiración Wim Hof?</summary><p>Hay puntos en común, pero casi todo lo que hacemos es más lento y tranquilo, el tipo de respiración que puedes usar de verdad mientras entrenas y compites. Las técnicas más intensas llegan después, si tienen sentido para ti.</p>"),
('<summary>Will it replace my training?</summary><p>No, it sits next to your training plan and makes it easier to stick to, and most of the practice takes five to ten minutes and fits into a warm-up, a cool-down or the evening.</p>',
 '<summary>Sostituisce il mio allenamento?</summary><p>No, si affianca alla tua tabella e ti aiuta a rispettarla. Quasi tutta la pratica dura dai cinque ai dieci minuti e sta nel riscaldamento, nel defaticamento o la sera.</p>',
 '<summary>¿Sustituye mi entrenamiento?</summary><p>No, acompaña a tu plan de entrenamiento y te ayuda a cumplirlo. Casi toda la práctica dura de cinco a diez minutos y cabe en el calentamiento, la vuelta a la calma o por la noche.</p>'),
("<summary>Can I use it before a race?</summary><p>Yes, that's one of the main reasons athletes come to me, and we build a short routine that you practise in training first, so nothing is new on race day.</p>",
 "<summary>Posso usarlo prima di una gara?</summary><p>Sì, è uno dei motivi principali per cui gli atleti vengono da me. Costruiamo una breve routine che provi prima in allenamento, così il giorno della gara niente è nuovo.</p>",
 "<summary>¿Puedo usarlo antes de una carrera?</summary><p>Sí, es uno de los principales motivos por los que los deportistas vienen a mí. Creamos una rutina corta que practicas primero en los entrenamientos, para que el día de la carrera nada sea nuevo.</p>"),
("<summary>Can you come to our club or event?</summary><p>Yes, I can travel to where your team is, whether that's a track, a gym, a training camp or an event.</p>",
 "<summary>Puoi venire nel nostro club o al nostro evento?</summary><p>Sì, posso venire dove si allena la tua squadra, che sia una pista, una palestra, un ritiro o un evento.</p>",
 "<summary>¿Puedes venir a nuestro club o evento?</summary><p>Sí, puedo ir a donde esté tu equipo, ya sea una pista, un gimnasio, una concentración o un evento.</p>"),
("Tell me what you're <b>training for</b>","Dimmi <b>per cosa ti stai allenando</b>","Cuéntame <b>para qué entrenas</b>"),
('Answer two quick questions, then pick a time for a free 20-minute call where we see if this is right for you or your team.',
 'Rispondi a due domande veloci, poi scegli un orario per una chiamata gratuita di 20 minuti in cui vediamo se fa per te o per la tua squadra.',
 'Responde dos preguntas rápidas y luego elige un hueco para una llamada gratuita de 20 minutos en la que vemos si esto encaja contigo o con tu equipo.'),
('aria-label="Apply for a free 20-minute call"','aria-label="Richiedi una chiamata gratuita di 20 minuti"','aria-label="Solicita una llamada gratuita de 20 minutos"'),
('<b id="cp-t">Free call · step 1 of 2</b>','<b id="cp-t">Chiamata gratuita · passo 1 di 2</b>','<b id="cp-t">Llamada gratuita · paso 1 de 2</b>'),
('aria-label="Close"','aria-label="Chiudi"','aria-label="Cerrar"'),
('Two quick questions, then you pick a time for the call.','Due domande veloci, poi scegli l\'orario della chiamata.','Dos preguntas rápidas y luego eliges la hora de la llamada.'),
('<legend>What do you train for?</legend>','<legend>Per cosa ti alleni?</legend>','<legend>¿Para qué entrenas?</legend>'),
('value="Running" required><span>Running</span>','value="Corsa" required><span>Corsa</span>','value="Running" required><span>Running</span>'),
('value="Football"><span>Football</span>','value="Calcio"><span>Calcio</span>','value="Fútbol"><span>Fútbol</span>'),
('value="Other"><span>Something else</span>','value="Other"><span>Altro</span>','value="Other"><span>Otro</span>'),
('placeholder="Which sport?" hidden aria-label="Which sport?"','placeholder="Quale sport?" hidden aria-label="Quale sport?"','placeholder="¿Qué deporte?" hidden aria-label="¿Qué deporte?"'),
('<legend>What would you like to work on?</legend>','<legend>Su cosa vorresti lavorare?</legend>','<legend>¿En qué te gustaría trabajar?</legend>'),
('value="I have a race coming up" required><span>I have a race coming up</span>','value="Ho una gara in arrivo" required><span>Ho una gara in arrivo</span>','value="Tengo una carrera pronto" required><span>Tengo una carrera pronto</span>'),
('value="Recover better"><span>Recover better</span>','value="Recuperare meglio"><span>Recuperare meglio</span>','value="Recuperar mejor"><span>Recuperar mejor</span>'),
('value="Breathe better when I train"><span>Breathe better when I train</span>','value="Respirare meglio quando mi alleno"><span>Respirare meglio quando mi alleno</span>','value="Respirar mejor cuando entreno"><span>Respirar mejor cuando entreno</span>'),
('value="Stay calm under pressure"><span>Stay calm under pressure</span>','value="Restare calmo sotto pressione"><span>Restare calmo sotto pressione</span>','value="Mantener la calma bajo presión"><span>Mantener la calma bajo presión</span>'),
('value="A session for my club or team"><span>A session for my club or team</span>','value="Una sessione per il mio club o la mia squadra"><span>Una sessione per il mio club o la mia squadra</span>','value="Una sesión para mi club o equipo"><span>Una sesión para mi club o equipo</span>'),
('<span>Anything else? <i>(optional)</i></span>','<span>Altro da aggiungere? <i>(facoltativo)</i></span>','<span>¿Algo más? <i>(opcional)</i></span>'),
('placeholder="For example: Lisbon Marathon in April, I get breathless on the hills"','placeholder="Per esempio: maratona di Milano ad aprile, in salita vado in affanno"','placeholder="Por ejemplo: maratón de Valencia en diciembre, me ahogo en las cuestas"'),
('<span>Your name</span>','<span>Il tuo nome</span>','<span>Tu nombre</span>'),
('Please answer both questions (and write your sport if you picked something else), then add your name and email.',
 'Rispondi a entrambe le domande (e scrivi il tuo sport se hai scelto Altro), poi aggiungi nome ed email.',
 'Responde a las dos preguntas (y escribe tu deporte si elegiste Otro), luego añade tu nombre y tu email.'),
('>Next: choose a time<','>Avanti: scegli l\'orario<','>Siguiente: elige la hora<'),
('Loading the calendar…','Carico il calendario…','Cargando el calendario…'),
("d.append('subject','Athletes call request');","d.append('subject','Richiesta chiamata atleti (IT)');","d.append('subject','Solicitud de llamada deportistas (ES)');"),
("f.title='Calendar to book the call';","f.title='Calendario per prenotare la chiamata';","f.title='Calendario para reservar la llamada';"),
("title.textContent='Free call · step 2 of 2';","title.textContent='Chiamata gratuita · passo 2 di 2';","title.textContent='Llamada gratuita · paso 2 de 2';"),
]

src = open(SRC, encoding='utf-8').read()
# strip any previous header extras so the script can run again
src = re.sub(r'<!--LANGX-->.*?<!--/LANGX-->', '', src, flags=re.S)
src = re.sub(r'<link rel="alternate" hreflang[^>]*>\n?', '', src)

# Same header as every other page (bar, About dropdown, flags, mobile menu)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import FLAG, CARET, LANG_NAME, LANG_LABEL
NAV = {
 'en': [('Offerings','breathwork-lisbon/'),('Corporate','corporate-breathwork/'),('Athletes',None),('Retreats &amp; Events','retreats-events/'),('About',[('About Me','about-me/'),('How I work','framework/')]),('Blog','insights/')],
 'it': [('Percorsi','it/percorsi/'),('Aziende','it/breathwork-aziendale/'),('Atleti',None),('Ritiri &amp; Eventi','it/ritiri-ed-eventi/'),('Conoscimi',[('Chi sono','it/chi-sono/'),('Come lavoro','it/metodo/')]),('Blog','it/blog/')],
 'es': [('Sesiones','es/programas/'),('Empresas','es/breathwork-para-empresas/'),('Deportistas',None),('Retiros y eventos','es/retiros-y-eventos/'),('Conóceme',[('Sobre mí','es/sobre-mi/'),('Cómo trabajo','es/metodo/')]),('Blog','es/blog/')],
}
HCSS = """<style>
.hd{position:absolute;top:0;left:0;right:0;z-index:20;display:flex;align-items:center;justify-content:space-between;height:95px;padding:0 40px;background:rgba(247,247,245,.92);color:#0F172A;font-size:16px;line-height:1.6;letter-spacing:-.3px}
.hd a{color:inherit;text-decoration:none}
.hd .logo{font-family:Antonio,sans-serif;font-size:34px;font-weight:300;line-height:1.2;white-space:nowrap}.hd .logo b{font-weight:700}
.hd-r{display:flex;align-items:center}
.hd nav{display:flex;align-items:center}
.hd nav a,.hd-top{display:block;padding:2px 14px;white-space:nowrap}
.hd nav a:hover,.hd nav a:focus-visible,.hd nav a.on,.hd-sub:hover .hd-top{color:#D09A40}
.hd-sub{position:relative}.hd-top svg{margin-left:6px;vertical-align:2px;transition:transform .2s}
.hd-dd{position:absolute;top:100%;left:-52px;width:190px;padding:6px 0;background:#fff;border:1px solid #E9DFC8;box-shadow:0 4px 10px -2px rgba(0,0,0,.1);opacity:0;visibility:hidden;transition:opacity .2s}
.hd-dd a{padding:10px 20px!important;color:#0F172A}.hd-dd a+a{border-top:1px solid #EFE7D6}
.hd-sub:hover .hd-dd,.hd-sub:focus-within .hd-dd{opacity:1;visibility:visible}.hd-sub:hover .hd-top svg{transform:rotate(180deg)}
.hd-l{position:relative;margin-left:12px}
.hd-l button{display:flex;align-items:center;gap:4px;height:30px;padding:0 7px;border:0;background:none;color:#86601F;cursor:pointer}
.hd-l ul{position:absolute;right:0;top:calc(100% + 6px);width:150px;margin:0;padding:6px 0;list-style:none;background:#fff;border:1px solid #E9DFC8;box-shadow:0 4px 10px -2px rgba(0,0,0,.1);font-size:14px;letter-spacing:.2px;display:none}
.hd-l.open ul{display:block}.hd-l.open .tbw-caret{transform:rotate(180deg)}
.hd-l li>*{display:flex;align-items:center;gap:10px;padding:6px 16px;color:#2C2823}.hd-l li span[aria-current]{color:#86601F;font-weight:600}.hd-l li a:hover{color:#86601F}
.hd-b{display:none;width:40px;height:40px;padding:10px;margin-left:10px;border:0;background:none;color:#0F172A;cursor:pointer}.hd-b svg{display:block}.hd-b .x{display:none}.hd.open .hd-b .x{display:block}.hd.open .hd-b .m{display:none}
@media (max-width:921px){
.hd{position:relative;height:89px;padding:0 20px;background:#F7F7F5;border-bottom:1px solid rgba(15,23,42,.08)}.hd .logo{font-size:28px}.hd-b{display:block}.hd-l{margin:0}.hd-l button{padding:0 4px}
.hd nav{display:none;position:absolute;top:100%;left:0;right:0;padding:8px 0 20px;background:#F7F7F5;font-size:18px}.hd.open nav{display:block}
.hd nav a{padding:11px 24px;border-bottom:1px solid rgba(15,23,42,.1)}.hd nav a.on{color:#B8815E}
.hd-top{padding:12px 24px;font-size:14px;letter-spacing:1.6px;text-transform:uppercase;color:#6B7280!important;border-bottom:1px solid rgba(15,23,42,.06)}.hd-top svg{display:none}
.hd-dd{position:static;width:auto;padding:0;border:0;box-shadow:none;background:none;opacity:1;visibility:visible}.hd-dd a{padding:13px 24px 13px 32px!important;font-size:17px}.hd-dd a+a{border-top:0}}
@media (max-width:544px){.hd{height:84px}.hd .logo{font-size:24px}.hd-b{width:28px;padding:10px 2px 10px 6px;margin-left:6px}}
</style>"""
HJS = ("<script>(function(){var h=document.querySelector('.hd'),b=h.querySelector('.hd-b'),l=h.querySelector('.hd-l'),lb=l.querySelector('button');"
       "b.addEventListener('click',function(){b.setAttribute('aria-expanded',h.classList.toggle('open'))});"
       "lb.addEventListener('click',function(e){e.stopPropagation();lb.setAttribute('aria-expanded',l.classList.toggle('open'))});"
       "function shut(){l.classList.remove('open');lb.setAttribute('aria-expanded','false')}document.addEventListener('click',shut);"
       "document.addEventListener('keydown',function(e){if(e.key==='Escape'){shut();h.classList.remove('open');b.setAttribute('aria-expanded','false')}});})();</script>")

def header(lg):
    slug, up, _, home = PAGES[lg]
    out = ''
    for n, u in NAV[lg]:
        if u is None: out += f'<a class="on" href="./" aria-current="page">{n}</a>'
        elif isinstance(u, list): out += f'<div class="hd-sub"><span class="hd-top" tabindex="0">{n}{CARET}</span><div class="hd-dd">' + ''.join(f'<a href="{up}{x}">{m}</a>' for m, x in u) + '</div></div>'
        else: out += f'<a href="{up}{u}">{n}</a>'
    li = ''
    for l in ('en', 'it', 'es'):
        path = up + ('' if l == 'en' else l + '/') + PAGES[l][0] + '/'
        li += (f'<li><span aria-current="true">{FLAG[l]}{LANG_NAME[l]}</span></li>' if l == lg else f'<li><a href="{path}" hreflang="{l}" lang="{l}">{FLAG[l]}{LANG_NAME[l]}</a></li>')
    menu = {'en': 'Main Menu', 'it': 'Menu principale', 'es': 'Menú principal'}[lg]
    return (f'<!--HDR-->{HCSS}\n<header class="hd"><a class="logo" href="{up}{home[1:]}">The <b>Breathwork</b> Way</a><div class="hd-r"><nav id="hd-nav" aria-label="{menu}">{out}</nav>'
            f'<div class="hd-l"><button type="button" aria-expanded="false" aria-label="{LANG_LABEL[lg]}">{FLAG[lg]}{CARET}</button><ul>{li}</ul></div>'
            f'<button type="button" class="hd-b" aria-expanded="false" aria-controls="hd-nav" aria-label="{menu}"><svg class="m" viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M1 4h18M1 10h18M1 16h18" stroke="currentColor" stroke-width="1.6"/></svg><svg class="x" viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" stroke="currentColor" stroke-width="1.8"/></svg></button></div></header>\n{HJS}<!--/HDR-->')

for lg in ('en', 'it', 'es'):
    slug, up, nav, home = PAGES[lg]
    t = src
    t = re.sub(r'<!--HDR-->.*?<!--/HDR-->', lambda m: header(lg), t, count=1, flags=re.S)
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{URL[l]}">\n' for l in ('en', 'it', 'es')) + f'<link rel="alternate" hreflang="x-default" href="{URL["en"]}">\n'
    t = t.replace('<link rel="canonical"', alts + '<link rel="canonical"', 1)
    if lg != 'en':
        i = 1 if lg == 'it' else 2
        for row in T:
            if row[0] not in t:
                raise SystemExit(f'manca nel testo inglese: {row[0][:70]}')
            t = t.replace(row[0], row[i])
        t = t.replace('../assets/', up + 'assets/')
        t = t.replace(f'{LIVE}/breathwork-for-athletes/', URL[lg])
        t = t.replace(f'content="{LIVE}/assets/', f'content="{LIVE}/assets/')
        out = [os.path.join(R, 'standalone', lg, slug, 'index.html'), os.path.join(R, lg, slug, 'index.html')]
    else:
        out = [SRC]
    for o in out:
        os.makedirs(os.path.dirname(o), exist_ok=True)
        open(o, 'w', encoding='utf-8').write(t)
    left = [w for w in ('Apply for', 'Trusted by', 'Why breath', 'What changes', 'Best for', 'Your name', 'Next: choose') if w in t] if lg != 'en' else []
    print(lg, 'ok', left)

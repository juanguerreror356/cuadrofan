// Intro CuadroFan: recorrido fijo por capítulos, conducido por el scroll.
const sec = document.querySelector('.cf-intro');
if (sec) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const caps = [...sec.querySelectorAll('.cf-cap')], nav = [...sec.querySelectorAll('[data-cf-cap]')];
  const hist = sec.dataset.hist.split('|').map(r => { const [cat, name, frase, art, col, stk] = r.split('~'); return {cat, name, frase, art, col, stk}; });
  const PASOS = [0, 1, 2, 2, 2, 2, 3, 4];             // paso de scroll → capítulo
  const PRIMER = [0, 1, 2, 6, 7];                       // capítulo → primer paso
  const mobile = () => innerWidth < 760;
  // poses del cuadro por capítulo (el mundo ya suaviza la transición)
  const POSE = m => [
    {view: 'front', p: {ry: .1, rx: 0, scale: m ? 1.02 : 1, satellites: false, deco: false}},
    {view: 'front', p: {ry: .62, rx: -.06, scale: m ? 1.02 : .97, satellites: false, deco: false}},
    {view: 'kit',   p: {ry: .23, scale: m ? .76 : .86, satellites: false, deco: false}},
    {view: 'back',  p: {ry: -.5, rx: .04, scale: m ? .92 : 1, satellites: false, deco: false}},
    {view: 'front', p: {ry: .32, scale: m ? .95 : 1.04, satellites: false, deco: false}}];
  let world = null, cap = -1, hi = -1, paso = 0;
  const fb = document.querySelector('#world-fallback img');
  const header = document.querySelector('.site-header');
  const setHH = () => document.documentElement.style.setProperty('--hh', (header?.offsetHeight || 72) + 'px');
  setHH(); addEventListener('resize', setHH);

  // la pared toma el color de la colección que se está mostrando
  const PARED = {mascotas: '#f29a38', parejas: '#ea7089', futbol: '#17753f', familia: '#37b9ad'};
  function pintar() {
    const cat = cap === 2 ? hist[Math.max(hi, 0)].cat : '', pin = sec.querySelector('.cf-pin');
    pin.style.backgroundColor = PARED[cat] || ''; pin.classList.toggle('es-clara', !!cat && cat !== 'futbol'); pin.classList.toggle('es-pared', !!cat);
  }
  function setHist(i) {
    if (i === hi) return; hi = i; const h = hist[i];
    sec.querySelector('.cf-hist-name').textContent = h.name;
    sec.querySelector('.cf-hist-frase').textContent = h.frase;
    const cta = sec.querySelector('.cf-hist-cta'); cta.dataset.cfFiltro = h.cat; cta.firstChild.textContent = `Quiero uno de ${h.name.toLowerCase()}`;
    sec.querySelectorAll('[data-cf-hist]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.cfHist === i)));
    world?.setKit(h.art, h.col, h.stk);
    if (cap === 2 && fb) fb.src = h.art;
    pintar();
    sec.querySelector('.cf-caps [data-cap="2"]').classList.remove('cf-swap'); void sec.offsetWidth;
    sec.querySelector('.cf-caps [data-cap="2"]').classList.add('cf-swap');
  }
  function setCap(c) {
    if (c === cap) return; cap = c;
    caps.forEach((el, i) => { const on = i === c; el.classList.toggle('is-on', on); el.classList.toggle('is-past', i < c); el.inert = !on; el.setAttribute('aria-hidden', String(!on)); });
    nav.forEach((b, i) => b.toggleAttribute('aria-current', i === c));
    if (nav[c]) nav[c].setAttribute('aria-current', 'step');
    sec.dataset.cap = c;
    pintar();
    const pose = POSE(mobile())[c];
    if (world) { world.setView(pose.view); world.setPose(pose.p); }
    if (fb) fb.src = c === 2 ? hist[Math.max(hi, 0)].art : c === 3 ? '/assets/images-kraft.webp' : '/assets/portada-560.webp';
    if (c !== 2 && world) world.setArt('/assets/images-cuadros-art-globo-golden.webp', false);
    window.cfTrack?.('intro_capitulo', {capitulo: c + 1});
  }
  function onScroll() {
    const r = sec.getBoundingClientRect(), total = sec.offsetHeight - innerHeight;
    const p = Math.min(1, Math.max(0, -r.top / Math.max(total, 1)));
    paso = Math.min(PASOS.length - 1, Math.floor(p * PASOS.length));
    setCap(PASOS[paso]);
    if (PASOS[paso] === 2) setHist(paso - 2);
    sec.style.setProperty('--p', p.toFixed(4));
  }
  function irA(step) {
    const total = sec.offsetHeight - innerHeight, y = sec.getBoundingClientRect().top + scrollY + total * (step + .5) / PASOS.length;
    scrollTo({top: y, behavior: reduce ? 'auto' : 'smooth'});
  }
  nav.forEach((b, i) => b.addEventListener('click', () => irA(PRIMER[i])));
  sec.querySelectorAll('[data-cf-hist]').forEach(b => b.addEventListener('click', () => { setHist(+b.dataset.cfHist); irA(2 + +b.dataset.cfHist); }));
  function conectar(w) {
    world = w; const h = hist[Math.max(hi, 0)]; world.setKit(h.art, h.col, h.stk);
    const c = cap; cap = -1; setCap(Math.max(c, 0));
  }
  if (window.cfWorld) conectar(window.cfWorld); else addEventListener('cf:world', () => conectar(window.cfWorld), {once: true});
  addEventListener('scroll', onScroll, {passive: true}); addEventListener('resize', () => { const c = cap; cap = -1; setCap(c); onScroll(); });
  hi = -1; setHist(0); onScroll();
}

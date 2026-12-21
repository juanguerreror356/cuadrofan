/* CuadroFan · Recorrido 3D al bajar (idea del prototipo del 16-nov sobre el motor del 17-nov).
   5 capítulos: Descubre, El cuadro, Historias, Reverso, La tuya. Sin dependencias externas. */
const $ = (s, c = document) => c.querySelector(s);
const $$ = (s, c = document) => [...c.querySelectorAll(s)];
const root = $('#historia');
if (root) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const steps = $$('.story-text', root), dots = $$('[data-story-go]', root), fallback = $('#story-fallback img');
  const HISTORIAS = JSON.parse(root.dataset.historias || '[]'); // [{art, framed, title}]
  const POSES = [
    {view: 'front', pose: {}},
    {view: 'front', pose: {ry: .2, rx: -.03, scale: 1.12, satellites: false}},
    {view: 'front', pose: {ry: .1, scale: 1.02}},
    {view: 'back', pose: {satellites: false}},
    {view: 'kit', pose: {}},
  ];
  let scene = null, chapter = -1, cycle = 0, timer = 0;
  const first = HISTORIAS[0] || {art: fallback?.getAttribute('src'), framed: false};

  function setChapter(n) {
    if (n === chapter) return;
    chapter = n;
    steps.forEach((el, i) => { el.classList.toggle('on', i === n); el.setAttribute('aria-hidden', String(i !== n)); });
    dots.forEach((el, i) => el.setAttribute('aria-current', i === n ? 'step' : 'false'));
    root.dataset.chapter = String(n);
    clearInterval(timer);
    if (scene) {
      scene.setPose(POSES[n].pose);
      scene.setView(POSES[n].view);
      if (n !== 2) scene.setArt(first.art, first.framed);
    }
    if (n === 2 && HISTORIAS.length > 1) {
      const swap = () => { cycle = (cycle + 1) % HISTORIAS.length; const h = HISTORIAS[cycle]; scene?.setArt(h.art, h.framed); if (fallback) fallback.src = h.art; $('#story-caption').textContent = h.title; };
      swap(); if (!reduce) timer = setInterval(swap, 1700);
    } else if (fallback) {
      fallback.src = first.art;
      $('#story-caption').textContent = '';
    }
    window.cfTrack?.('historia_capitulo', {capitulo: n + 1});
  }

  function onScroll() {
    const r = root.getBoundingClientRect(), len = root.offsetHeight - innerHeight;
    if (len <= 0) return;
    const p = Math.min(.999, Math.max(0, -r.top / len));
    setChapter(Math.floor(p * POSES.length));
  }
  addEventListener('scroll', onScroll, {passive: true});
  addEventListener('resize', onScroll);
  dots.forEach((d, i) => d.addEventListener('click', () => {
    const len = root.offsetHeight - innerHeight, top = root.getBoundingClientRect().top + scrollY;
    scrollTo({top: Math.round(top + (i + .5) / POSES.length * len), behavior: reduce ? 'instant' : 'smooth'});
  }));
  onScroll();

  // El motor 3D solo se crea cuando el recorrido se acerca a la pantalla (ahorra batería y datos).
  const io = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting || scene) return;
    io.disconnect();
    try {
      const probe = document.createElement('canvas');
      if (!(probe.getContext('webgl2') || probe.getContext('webgl'))) throw new Error('sin WebGL');
      const mod = await import('./cuadrofan-world.js');
      scene = await mod.createWorld($('#story-canvas'), $('#story-stage'));
      scene.setArt(first.art, first.framed);
      const n = chapter; chapter = -1; setChapter(Math.max(0, n));
      $('#story-stage').classList.add('ready');
    } catch (err) { root.classList.add('no-webgl'); }
  }, {rootMargin: '600px 0px'});
  io.observe(root);
}

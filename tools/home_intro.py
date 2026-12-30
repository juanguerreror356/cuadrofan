"""Intro de la portada: recorrido fijo de 5 capítulos sobre el cuadro 3D (modelo: sitio del 16-nov).

DESCUBRE → EL CUADRO → HISTORIAS (4 categorías con su kit) → REVERSO → LA TUYA.
Usa el mismo mundo 3D del personalizador (#world), no un segundo canvas. Sin WebGL queda la imagen fija.
"""
import html
from urllib.parse import quote
from escenas import escena

e = html.escape
A = '/assets/'
# categoría → (nombre, frase, diseño con kit real de hoja + stickers)
HIST = [('mascotas', 'Mascotas', 'Tu perro o tu gato en globo o bajo el mar. Con sus manchas y su cara.', 'globo-golden'),
        ('parejas', 'Parejas', 'La primera cita, la boda o un domingo de cobija.', 'picnic-monserrate'),
        ('futbol', 'Fútbol', 'Hay pasiones que se llevan en el corazón… y ahora también en la pared.', 'hincha-millos'),
        ('familia', 'Familia', 'Cumpleaños, grados y los abuelos con todos los nietos.', 'papa-hijo-cumple')]
CAPS = ['Descubre', 'El cuadro', 'Historias', 'Reverso', 'La tuya']
FL = '<span aria-hidden="true">→</span>'


def slug_club(s):
    import re, unicodedata
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')


def intro(wa):
    msg = quote('Hola CuadroFan, quiero mi cuadro personalizado. Te cuento mi idea: ')
    datos = '|'.join(f'{c}~{n}~{f}~{A}images-cuadros-art-{s}.webp~{A}images-kit-art-{s}-colorear.webp~{A}images-kit-art-{s}-stickers.webp'
                     for c, n, f, s in HIST)
    tabs = ''.join(f'<button type="button" data-cf-hist="{i}" aria-pressed="{str(i == 0).lower()}">{n}</button>'
                   for i, (c, n, f, s) in enumerate(HIST))
    cur = ' aria-current="step"'
    nav = ''.join(f'<button type="button" data-cf-cap="{i}"{cur if i == 0 else ""}>{c}</button>' for i, c in enumerate(CAPS))
    return f'''<section class="cf-intro" id="inicio" data-cap="0" aria-labelledby="hero-title" data-hist="{e(datos)}">
      <div class="cf-pin">
        <img class="cf-casa" data-en="0" src="{escena('H-globo-golden', 'portada', 1400)}" alt="Cuadro CuadroFan sobre una mesa de noche (montaje ilustrativo)" width="1400" height="1400" fetchpriority="high">
        <img class="cf-casa" data-en="4" src="{escena('H-pareja-brindis', 'sala')}" alt="" width="1000" height="1000" loading="lazy" decoding="async">
        <div class="hero-world" id="world" aria-label="Vista del cuadro blanco y su kit">
          <div class="world-fallback" id="world-fallback"><div class="fallback-frame"><img src="/assets/portada-560.webp" alt="Ejemplo de ilustración de una persona con su perro en un globo aerostático" width="560" height="717" loading="lazy" decoding="async"></div></div>
          <canvas id="world-canvas" aria-hidden="true"></canvas>
          <div class="world-label" hidden><span id="world-label"></span></div>
          <div class="world-hint" id="world-hint" hidden><span></span></div>
        </div>
        <div class="cf-caps">
          <article class="cf-cap is-on" data-cap="0">
            <h1 id="hero-title">Historias que sí puedes enmarcar.</h1>
            <p class="cf-lead">Tu mascota, tu pareja, tu familia o tu equipo en una sola ilustración, aunque en las fotos salgan por separado.</p>
            <p class="cf-meta"><b>$79.000</b> Cuadro de 20 × 25 cm con marco, dos hojas para colorear y stickers. Envío incluido. Lo ves antes de imprimir.</p>
            <div class="cf-acts"><button type="button" class="cf-b cf-b-y" data-open-studio>Personalizar mi cuadro</button><a class="cf-b cf-b-o" href="#disenos">Ver diseños</a></div>
            <p class="cf-down"><span aria-hidden="true">↓</span> Desliza para conocer el cuadro</p>
          </article>
          <article class="cf-cap" data-cap="1">
            <h2>Pequeño, para tenerlo cerca.</h2>
            <dl class="cf-specs"><div><dt>Formato</dt><dd>20 × 25 cm, vertical</dd></div><div><dt>Marco</dt><dd>Blanco, con vidrio</dd></div><div><dt>Incluye</dt><dd>Dos hojas para colorear y stickers</dd></div></dl>
          </article>
          <article class="cf-cap" data-cap="2">
            <h2 class="cf-hist-name" aria-live="polite">{HIST[0][1]}</h2>
            <p class="cf-lead cf-hist-frase">{HIST[0][2]}</p>
            <div class="cf-hist-tabs" role="group" aria-label="Categorías">{tabs}</div>
            <details class="cf-recibes"><summary><span>Ver qué incluye</span><i aria-hidden="true">+</i></summary>
              <ul><li>Cuadro 20 × 25 cm, marco blanco con vidrio</li><li>Dos hojas para colorear con la misma escena</li><li>Stickers de tu historia</li></ul></details>
            <button type="button" class="cf-b cf-b-y cf-hist-cta" data-cf-filtro="{HIST[0][0]}">Quiero uno de {HIST[0][1].lower()}</button>
          </article>
          <article class="cf-cap" data-cap="3">
            <h2>Así es por detrás</h2>
            <ul class="cf-back"><li><b>Respaldo kraft</b> con 4 seguros metálicos que sostienen la lámina.</li><li><b>Atril plegable</b> para ponerlo de pie en un escritorio o mesa de noche.</li></ul>
          </article>
          <article class="cf-cap" data-cap="4">
            <h2>Ahora, la tuya</h2>
            <p class="cf-lead">El cuadro, las dos hojas para colorear y los stickers por <b>$79.000</b>. El envío está incluido.</p>
            <div class="cf-acts"><button type="button" class="cf-b cf-b-y" data-open-studio>Personalizar mi cuadro</button><a class="cf-b cf-b-o" href="https://wa.me/{wa}?text={msg}" data-evento="whatsapp_click" target="_blank" rel="noopener">WhatsApp</a></div>
          </article>
        </div>
        <nav class="cf-capnav" aria-label="Capítulos">{nav}<a class="cf-skip" href="#disenos">Saltar<span class="cf-skip-t"> historia</span> <span aria-hidden="true">›</span></a></nav>
        <div hidden><p id="world-caption"></p><button type="button" id="play-presentation"><span></span></button></div>
      </div>
    </section>
'''


def wa_flotante(wa):
    msg = quote('Hola CuadroFan, quiero mi cuadro personalizado.')
    return (f'<a class="cf-wa-flot" href="https://wa.me/{wa}?text={msg}" data-evento="whatsapp_click" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3.9 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2 .7 2.8.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z" fill="currentColor"/></svg></a>\n  ')


# Pasos de scroll: 1 descubre, 1 cuadro, 4 historias (una por categoría), 1 reverso, 1 la tuya.
JS = r'''// Intro CuadroFan: recorrido fijo por capítulos, conducido por el scroll.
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

  function setHist(i) {
    if (i === hi) return; hi = i; const h = hist[i];
    sec.querySelector('.cf-hist-name').textContent = h.name;
    sec.querySelector('.cf-hist-frase').textContent = h.frase;
    const cta = sec.querySelector('.cf-hist-cta'); cta.dataset.cfFiltro = h.cat; cta.firstChild.textContent = `Quiero uno de ${h.name.toLowerCase()}`;
    sec.querySelectorAll('[data-cf-hist]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.cfHist === i)));
    world?.setKit(h.art, h.col, h.stk);
    if (cap === 2 && fb) fb.src = h.art;
    sec.querySelector('.cf-caps [data-cap="2"]').classList.remove('cf-swap'); void sec.offsetWidth;
    sec.querySelector('.cf-caps [data-cap="2"]').classList.add('cf-swap');
  }
  function setCap(c) {
    if (c === cap) return; cap = c;
    caps.forEach((el, i) => { const on = i === c; el.classList.toggle('is-on', on); el.classList.toggle('is-past', i < c); el.inert = !on; el.setAttribute('aria-hidden', String(!on)); });
    nav.forEach((b, i) => b.toggleAttribute('aria-current', i === c));
    if (nav[c]) nav[c].setAttribute('aria-current', 'step');
    sec.dataset.cap = c;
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
'''

CSS = r'''
/* ================= Intro por capítulos (modelo 16-nov) ================= */
.cf-intro{--y:#ffc83d;--c:#38d6e8;position:relative;height:calc(100svh + 7 * 44svh);background:#0a1020;color:#f4f1ea}
.cf-pin{position:sticky;top:var(--hh,72px);height:calc(100svh - var(--hh,72px));overflow:hidden;
  background:radial-gradient(60% 50% at 0% 100%,#3a2410 0,transparent 70%),radial-gradient(70% 70% at 75% 40%,#13213d 0,transparent 75%),#0a1020}
.cf-intro .hero-world{position:absolute;inset:0 0 54px 34%;margin:0;max-width:none;width:auto;height:auto;min-height:0;aspect-ratio:auto;transform:none;border:0;background:none}
.cf-intro .hero-world canvas{position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .6s}
.cf-intro .hero-world.ready canvas{opacity:1}.cf-intro .hero-world.ready .world-fallback{opacity:0}
.cf-intro .world-fallback{position:absolute;inset:8% 22%;display:grid;place-items:center;transition:opacity .5s}
.cf-intro .world-fallback .fallback-frame{width:min(100%,360px);background:#fff;padding:14px;box-shadow:0 30px 60px #0008;transform:rotate(-2deg)}
.cf-intro .world-fallback img{display:block;width:100%;height:auto}
.cf-caps{position:absolute;inset:0 auto 54px 0;width:min(46%,600px);padding:0 0 0 var(--page,6vw);display:grid;align-items:center;pointer-events:none}
.cf-cap{grid-area:1/1;opacity:0;transform:translateY(26px);transition:opacity .45s ease,transform .55s cubic-bezier(.2,.7,.2,1);visibility:hidden}
.cf-cap.is-past{transform:translateY(-26px)}
.cf-cap.is-on{opacity:1;transform:none;visibility:visible;pointer-events:auto}
.cf-kicker{margin:0 0 14px;font:800 11px/1 Manrope,system-ui,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:var(--c)}
.cf-intro h1,.cf-intro h2{margin:0;font-family:"Familjen Grotesk",Manrope,system-ui,sans-serif;font-weight:900!important;text-transform:uppercase;letter-spacing:-.02em!important;line-height:.94;color:#fff}
.cf-intro h1{font-size:clamp(40px,5vw,76px)}.cf-intro h2{font-size:clamp(34px,4.3vw,64px)}
.cf-intro h1 em,.cf-intro h2 em{font-style:normal;color:var(--y)}.cf-intro h2 em.cf-c{color:var(--c)}
.cf-lead{margin:18px 0 0;max-width:44ch;font-size:17px;line-height:1.5;color:#c9cdd6}
.cf-meta{margin:16px 0 0;font-size:14px;color:#9aa3b2}.cf-meta b{color:#fff}
.cf-acts{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.cf-b{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 22px;border-radius:999px;font:800 15px/1 Manrope,system-ui,sans-serif;cursor:pointer;text-decoration:none;border:2px solid transparent;transition:transform .15s}
.cf-b:hover{transform:translateY(-2px)}
.cf-b-y{background:var(--y);color:#17120a;box-shadow:0 4px 0 #b8861a}.cf-b-o{border-color:#ffffff40;color:#fff}.cf-b-o:hover{border-color:#fff}
.cf-down{margin:26px 0 0;font-size:13px;color:#8b93a3}.cf-down span{display:inline-block;animation:cfBaja 1.6s infinite}
@keyframes cfBaja{50%{transform:translateY(4px)}}
.cf-specs{margin:30px 0 0;display:grid;gap:0}
.cf-specs div{padding:14px 0;border-top:1px solid #ffffff1f}.cf-specs div:last-child{border-bottom:1px solid #ffffff1f}
.cf-specs dt{font:800 11px/1 Manrope,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:var(--y)}
.cf-specs dd{margin:6px 0 0;font-size:20px;font-weight:800;color:#fff}
.cf-hist-tabs{display:flex;flex-wrap:wrap;gap:6px;margin-top:20px}
.cf-hist-tabs button{min-height:38px;padding:0 16px;border-radius:999px;border:1px solid #ffffff2e;background:transparent;color:#c9cdd6;font:700 14px Manrope,sans-serif;cursor:pointer}
.cf-hist-tabs button[aria-pressed=true]{background:var(--y);border-color:var(--y);color:#17120a}
.cf-cap.cf-swap .cf-hist-name,.cf-cap.cf-swap .cf-hist-frase{animation:cfEntra .5s cubic-bezier(.2,.7,.2,1)}
@keyframes cfEntra{from{opacity:0;transform:translateX(-18px)}}
.cf-recibes{margin-top:18px;max-width:380px;border:1px solid #ffffff2e;border-radius:16px;background:#0f1830}
.cf-recibes summary{list-style:none;display:grid;grid-template-columns:1fr auto;align-items:center;gap:2px 14px;padding:14px 16px;cursor:pointer}
.cf-recibes summary::-webkit-details-marker{display:none}
.cf-recibes small{grid-column:1;font:800 10px Manrope,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:var(--c)}
.cf-recibes summary span{grid-column:1;font:900 13px/1.25 "Familjen Grotesk",sans-serif;text-transform:uppercase;color:#fff}.cf-recibes summary em{font-style:normal;color:var(--y)}
.cf-recibes i{grid-column:2;grid-row:1/3;width:28px;height:28px;border-radius:50%;background:var(--y);color:#17120a;display:grid;place-items:center;font:900 18px/1 Manrope;font-style:normal;transition:transform .2s}
.cf-recibes[open] i{transform:rotate(45deg)}
.cf-recibes ul{margin:0;padding:0 16px 14px 32px;color:#c9cdd6;font-size:14px;line-height:1.6}
.cf-hist-cta{margin-top:18px}
.cf-back{margin:26px 0 0;padding:0;list-style:none;display:grid;gap:14px;max-width:40ch}
.cf-back li{padding-left:18px;border-left:3px solid var(--c);color:#c9cdd6;font-size:17px;line-height:1.45}.cf-back b{color:#fff}
.cf-capnav{position:absolute;left:0;right:0;bottom:0;height:54px;display:flex;justify-content:center;align-items:center;gap:clamp(10px,2.4vw,34px);padding:0 var(--page,6vw);border-top:1px solid #ffffff14}
.cf-capnav button{position:relative;padding:8px 0;border:0;background:none;color:#6d7586;font:800 11px Manrope,sans-serif;letter-spacing:.16em;text-transform:uppercase;cursor:pointer}
.cf-capnav button[aria-current]{color:#fff}
.cf-capnav button[aria-current]::after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:var(--y)}
.cf-skip{position:absolute;right:calc(var(--page,6vw) + 64px);font:700 12px Manrope,sans-serif;color:#9aa3b2;text-decoration:none}.cf-skip:hover{color:#fff}
.cf-wa-flot{position:fixed;right:18px;bottom:18px;z-index:40;width:56px;height:56px;border-radius:50%;background:#25d366;color:#0b2414;display:grid;place-items:center;box-shadow:0 6px 18px #0006}
.cf-wa-flot svg{width:30px;height:30px}
@media (max-width:759px){
  .cf-intro{height:calc(100svh + 7 * 36svh)}
  .cf-intro .hero-world{inset:auto 0 46px 0;height:52%}
  .cf-intro .world-fallback{inset:4% 26%}
  .cf-caps{inset:0 0 auto 0;width:auto;height:50%;padding:16px 20px 0;align-items:start}
  .cf-kicker{margin-bottom:10px;font-size:10px}
  .cf-intro h1{font-size:34px}.cf-intro h2{font-size:30px}
  .cf-lead{font-size:14.5px;margin-top:12px}.cf-meta{font-size:12.5px;margin-top:10px}
  .cf-acts{margin-top:14px;gap:8px}.cf-b{min-height:44px;padding:0 16px;font-size:14px}
  .cf-down{display:none}
  .cf-specs{margin-top:14px}.cf-specs div{padding:9px 0}.cf-specs dd{font-size:16px}
  .cf-hist-tabs{margin-top:12px}.cf-hist-tabs button{min-height:34px;padding:0 12px;font-size:13px}
  .cf-recibes{display:none}.cf-hist-cta{margin-top:12px}
  .cf-back{margin-top:14px;gap:10px}.cf-back li{font-size:14.5px}
  .cf-capnav{height:46px;justify-content:flex-start;gap:10px;padding:0 14px;overflow-x:auto;scrollbar-width:none}
  .cf-capnav button{flex:none;font-size:9.5px;letter-spacing:.12em}
  .cf-skip{position:static;flex:none;margin-left:auto;font-size:11px}.cf-skip-t{display:none}
  .cf-wa-flot{bottom:84px;width:50px;height:50px}
}
@media (prefers-reduced-motion:reduce){.cf-cap,.cf-cap.is-past{transition:none;transform:none}.cf-down span{animation:none}}
'''

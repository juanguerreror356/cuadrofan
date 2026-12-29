"""Recorrido 3D como apertura de la portada (se prende con `portada_3d` en data/publicacion.json).

La fuente es prototipos/recorrido-3d/. Aquí se acorta, se le pone la oferta en la primera pantalla y se aísla su estilo dentro de #recorrido.
Reglas: la primera pantalla es una foto con texto y botones reales; el 3D entra solo si está listo antes de que la persona baje;
con ahorro de datos, movimiento reducido, poca memoria o sin WebGL2 queda la foto y sigue la portada normal. Nunca se mueve lo que ya se está leyendo.
"""
import re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
O = ROOT / 'prototipos/recorrido-3d'
# alto de cada escena en pantallas (svh). El prototipo mide unas 36; aquí, unas 12.
ALTOS = {'0': 130, '1': 280, 'foto': 170, '2': 190, '3': 190, '4': 170, '5': 0, 'cortos': 0, '6': 150}
SOLO_PROTOTIPO = re.compile(r'(^|/)(v-|B-CF-023|B-CF-040|B-CF-106|H-gato-|H-hincha-millos-ella|H-papa-hijo-cumple|zonas|e-estadio-)')


def _sel(s):
    s = s.strip()
    if s in ('html', ':root', 'body'): return '#recorrido'
    s = s.replace('main', '.rm')
    for c in ('claro', 'mundo'):
        if s.startswith(f'.{c} '): return f'body.{c} #recorrido {s[len(c) + 2:]}'
    if s.startswith('.listo:not(.sin3d) '): return 'html.con3d #recorrido ' + s.split(' ', 1)[1]
    if s.startswith('.sin3d '): return 'html:not(.con3d) #recorrido ' + s.split(' ', 1)[1]
    return '#recorrido ' + s


def _parte(s):
    """Separa selectores por coma sin romper :is() o :not()."""
    out, n, a = [], 0, ''
    for ch in s:
        n += (ch == '(') - (ch == ')')
        if ch == ',' and n == 0: out.append(a); a = ''
        else: a += ch
    return out + [a]


def aislar(css):
    out, i = '', 0
    while i < len(css):
        j = css.find('{', i)
        if j < 0: break
        cab = css[i:j].strip(); n, k = 1, j + 1
        while n: n += (css[k] == '{') - (css[k] == '}'); k += 1
        cuerpo = css[j + 1:k - 1]
        if cab.startswith('@media'): out += f'{cab}{{{aislar(cuerpo)}}}\n'
        elif cab.startswith('@'): out += f'{cab}{{{cuerpo}}}\n'
        else: out += ','.join(map(_sel, _parte(cab))) + f'{{{cuerpo}}}\n'
        i = k
    return out


EXTRA = '''
#recorrido{position:relative;clip-path:inset(0);overflow:visible;z-index:2;min-height:100svh}
#recorrido h2{font-weight:600!important;letter-spacing:-.035em!important;color:inherit}
#recorrido header nav{display:flex;align-items:center;gap:6px}
#recorrido header .ld{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;color:inherit;font-weight:700;font-size:15px;text-decoration:none}
html:not(.con3d) #recorrido{height:100svh}html:not(.con3d) #recorrido section:not([data-k="0"]){display:none}
html:not(.con3d) #recorrido section[data-k="0"]{height:100svh}html:not(.con3d) #recorrido :is(.q,header,#cartel){position:absolute}html:not(.con3d) #recorrido #cartel{height:100svh}
#recorrido section[data-k="0"] .acc{display:flex;gap:10px;flex-wrap:wrap;opacity:1;translate:none}
#recorrido section[data-k="0"] .acc .b{opacity:1;translate:none}#recorrido section[data-k="0"] .acc a.b{color:var(--luz);background:#1b252ecc;box-shadow:inset 0 0 0 1.5px #f3efe680}
#recorrido section[data-k="0"] .pie p{opacity:1;translate:none;max-width:none}
#recorrido section:is([data-k="5"],[data-k="cortos"]){height:0;overflow:hidden;visibility:hidden}
.cf-portada3d .site-header{position:fixed;left:0;right:0;transition:transform .25s}
.cf-portada3d.en-recorrido .site-header{transform:translateY(-101%);visibility:hidden}
.cf-portada3d.en-recorrido :is(.cf-wa-flot,.mobile-order-bar){display:none!important}
.cf-portada3d main>section{scroll-margin-top:72px}
@media(max-width:480px){#recorrido .marca span{display:none}}
@media(max-aspect-ratio:17/20){#recorrido section[data-k="0"] .pie{gap:12px}#recorrido section[data-k="0"] .acc{justify-content:center}
#recorrido section[data-k="0"] .pie:before{content:"";position:absolute;inset:-34px -20px -60px;background:linear-gradient(#1b252e00,#1b252ef2 38%);z-index:-1}}
'''

CARGA = r'''// Decide si entra el recorrido 3D. La foto, el precio y los botones ya están en la página.
const H = document.documentElement, R = document.querySelector('#recorrido'), n = navigator, avisa = (e, d) => window.cfTrack?.(e, d);
new IntersectionObserver(([e]) => H.classList.toggle('en-recorrido', e.isIntersecting), {rootMargin: '-72px 0px 0px'}).observe(R);
// Sin tarjeta gráfica de verdad el 3D ahoga el equipo: se queda la foto. ?ver3d lo fuerza para revisar.
const fuerza = /[?&]ver3d/.test(location.search), gl2 = () => { try { const g = document.createElement('canvas').getContext('webgl2', {failIfMajorPerformanceCaveat: !fuerza}); if (!g) return false; const x = g.getExtension('WEBGL_debug_renderer_info'), q = String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER)); g.getExtension('WEBGL_lose_context')?.loseContext(); return fuerza || !/swiftshader|llvmpipe|software|basic render/i.test(q); } catch { return false; } };
const liviano = n.connection?.saveData || /2g|3g/.test(n.connection?.effectiveType || '') || (n.deviceMemory || 8) <= 2 || matchMedia('(prefers-reduced-motion: reduce)').matches;
const quieta = () => scrollY < innerHeight * .3 && !document.querySelector('dialog[open]');
let modo = '';
const fija = m => { if (modo) return; modo = m; H.classList.add(m === '3d' ? 'con3d' : 'sin3d'); avisa('recorrido_modo', {modo: m}); };
addEventListener('cf:recorrido', () => fija(H.classList.contains('sin3d') ? 'sin_webgl' : quieta() ? '3d' : 'ya_bajo'), {once: true});
function carga() {
  if (liviano || location.hash || !quieta() || !gl2()) return fija(liviano ? 'liviano' : 'foto');
  import('/recorrido/viaje.js').catch(() => fija('error'));
  setTimeout(() => fija('lento'), 12000);
}
const luego = () => (window.requestIdleCallback || (f => setTimeout(f, 300)))(carga, {timeout: 1500});
document.readyState === 'complete' ? luego() : addEventListener('load', luego, {once: true});
const vistas = new Set(), secs = [...R.querySelectorAll('section')].filter(s => !['5', 'cortos'].includes(s.dataset.k));
addEventListener('scroll', () => { if (modo !== '3d') return; const y = scrollY + innerHeight / 2; for (const s of secs) if (y > s.offsetTop && y < s.offsetTop + s.offsetHeight && !vistas.has(s.dataset.k)) { vistas.add(s.dataset.k); avisa('recorrido_escena', {escena: s.dataset.k}); } }, {passive: true});
R.querySelectorAll('[data-salto]').forEach(a => a.addEventListener('click', () => avisa('recorrido_salto', {})));
'''


def bloque():
    h = (O / 'index.html').read_text('utf-8')
    b = re.search(r'<canvas.*?</main>', h, re.S)[0]
    def una(a, c):
        nonlocal b
        assert b.count(a) == 1, (b.count(a), a); b = b.replace(a, c)
    una('<main>', '<div class="rm">'); una('</main>', '</div>')
    b = b.replace('"img/', '"/recorrido/img/').replace('"logo-128.webp"', '"/assets/logo-128.webp"').replace('https://cuadrofan.com/', '/')
    una('<a class="marca" href="/"', '<a class="marca" href="/" aria-label="CuadroFan, inicio"')
    b, k = re.subn(r'<a class="b" href="(https://wa[^"]+)">Pedir el mío</a>', r'<nav aria-label="Accesos"><a class="ld" href="#disenos" data-salto>Ver diseños</a><a class="b" href="\1" data-origen="recorrido">Pedir el mío</a></nav>', b); assert k == 1
    una('cartel-ancho.webp" alt=""', 'cartel-ancho.webp" alt="" width="2352" height="1232"')
    una('<h1 class="oc">', '<h1 class="oc" id="hero-title">')
    una('<p class="ind">Baja y entra</p>', '<div class="acc"><button class="b" type="button" data-open-studio>Hacer el mío</button><a class="b" href="#disenos" data-salto>Ver diseños</a></div>')
    una('Cuadros personalizados con tus fotos.<br>20 × 25 cm, $79.000 con envío incluido.', 'Cuadro de 20 × 25 cm, <b>$79.000</b> con envío incluido.<br>Lo apruebas antes de imprimir.')
    # escenas que en la portada ya están explicadas abajo: quedan vacías, solo con lo que el programa busca
    b, k = re.subn(r'<section data-k="5">.*?</section>', '<section data-k="5" aria-hidden="true"><div class="q"><div class="t"></div></div></section>', b, flags=re.S); assert k == 1
    b, k = re.subn(r'<section data-k="cortos">.*?</section>', '<section data-k="cortos" aria-hidden="true" inert><div class="q"><div class="t"><p><b id="cN"></b><span id="cL"></span></p><button id="cV" type="button" tabindex="-1"></button><a id="cP"></a></div></div></section>', b, flags=re.S); assert k == 1
    b = b.replace('<a class="b b3"', '<a data-origen="recorrido" class="b b3"').replace('<a class="b bw"', '<a data-origen="recorrido" class="b bw"')
    cine = '<dialog id="cine" aria-hidden="true"><video preload="none"></video><h2></h2><a id="cineP"></a><button id="cineX" type="button"></button></dialog>'
    return f'<div id="recorrido" role="region" aria-label="Conoce el cuadro en 3D">{b}{cine}</div>\n'


def aplicar(h, web):
    """Cambia la introducción de la portada por el recorrido. Devuelve el HTML y deja los archivos en web/recorrido."""
    D = web / 'recorrido'; shutil.rmtree(D, ignore_errors=True); (D / 'img').mkdir(parents=True)
    for f in (O / 'img').glob('*.webp'):
        if f.name.startswith('cartel-') and not f.name.startswith('cartel-p-'): continue   # la portada usa sus propias tomas
        if not SOLO_PROTOTIPO.search(f.name): shutil.copy(f, D / 'img' / f.name.replace('cartel-p-', 'cartel-'))
    falta = [n for n in ('t-fotos', 't-cuadro', 'cartel-movil', 'H-hincha-azul') if not (D / f'img/{n}.webp').exists()]
    assert not falta, f'Faltan imágenes del recorrido: {falta}. Las t-* están en el prototipo privado.'
    for f in ('viaje.js', 'familjen-latin.woff2', 'manrope-latin.woff2'): shutil.copy(O / f, D / f)
    css = aislar((O / 'estilo.css').read_text('utf-8'))
    for k, v in ALTOS.items():
        css, n = re.subn(rf'(#recorrido section\[data-k="{k}"\]\{{height:)\d+svh', rf'\g<1>{v}svh', css, count=1); assert n == 1, k
    (D / 'estilo.css').write_text(css + EXTRA, 'utf-8'); (D / 'carga.js').write_text(CARGA, 'utf-8')
    h, k = re.subn(r'<section class="cf-intro" id="inicio".*?</section>\s*(?=\S)', '', h, count=1, flags=re.S); assert k == 1
    mundo = '<div hidden><div id="world"><div id="world-fallback"><img alt="" loading="lazy"></div><canvas id="world-canvas"></canvas><span id="world-label"></span><div id="world-hint"><span></span></div></div><p id="world-caption"></p><button type="button" id="play-presentation"><span></span></button></div>'
    h, k = re.subn(r'(<header class="site-header".*?</header>\s*)<main>', lambda m: bloque().replace('<div id="recorrido"', '<div id="recorrido" data-inicio') + m[1] + '<main id="inicio-tienda">' + mundo, h, count=1, flags=re.S); assert k == 1
    h = h.replace('data-inicio role', 'role').replace('<canvas id="gl"', '<span id="inicio" style="position:absolute;inset:0;pointer-events:none"></span><canvas id="gl"', 1)
    h = re.sub(r'<html\b', '<html class="cf-portada3d en-recorrido"', h, count=1)
    pre = ''.join(f'<link rel="preload" as="image" href="/recorrido/img/cartel-{n}.webp" media="{m}" fetchpriority="high">' for n, m in
                  (('movil', '(max-aspect-ratio:3/5)'), ('alto', '(min-aspect-ratio:601/1000) and (max-aspect-ratio:17/20)'), ('medio', '(min-aspect-ratio:851/1000) and (max-aspect-ratio:3/2)'), ('ancho', '(min-aspect-ratio:1501/1000)')))
    h = h.replace('</head>', f'  {pre}\n  <link rel="stylesheet" href="/recorrido/estilo.css">\n</head>', 1)
    h = h.replace('<script type="module" src="js/cuadrofan-intro.js"></script>', '<script type="module" src="/recorrido/carga.js"></script>', 1)
    st = web / 'js/cuadrofan-studio.js'; t = st.read_text('utf-8')
    for a, c in (("if(!navigator.connection?.saveData) await new Promise", "if(false) await new Promise"), ("{threshold:.1}).observe($('#inicio'))", "{threshold:0}).observe($('#inicio'))")):
        assert t.count(a) == 1, a; t = t.replace(a, c)
    st.write_text(t, 'utf-8')
    return h

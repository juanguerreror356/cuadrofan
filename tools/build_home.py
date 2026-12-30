#!/usr/bin/env python3
"""Arma la portada 3D (mezcla 17-nov + recorrido del 16-nov) desde fuente_home/ hacia web_preview/.

- Reescribe rutas de imágenes del prototipo a los activos que ya existen en /assets/.
- Conecta el catálogo maestro (data/catalogo.json) al catálogo y al personalizador del prototipo.
- Agrega SEO (título, descripción, canonical, JSON-LD), noindex en vista previa y enlaces internos.
Uso: python3 tools/build_home.py [--produccion]
"""
import json, re, shutil, sys, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'fuente_home'
WEB = ROOT / 'web_preview'
PROD = '--produccion' in sys.argv
CAT = json.loads((ROOT / 'data/catalogo.json').read_text(encoding='utf-8'))
CFG = json.loads((ROOT / 'data/paginas.json').read_text(encoding='utf-8'))
S = CFG['sitio']
ITEMS = [i for i in CAT['items'] if i['disponible_publicar']]
e = lambda t: html.escape(str(t), quote=True)

ENLACES = {'index.html': '/', 'mascotas.html': '/cuadros-personalizados-mascotas/', 'parejas.html': '/cuadros-personalizados-parejas/',
           'familia.html': '/cuadros-personalizados-familia/', 'futbol.html': '/cuadros-personalizados-futbol/',
           'privacidad.html': '/privacidad/', 'cuadro-personalizado-20x25.html': '/como-funciona/'}
faltantes = set()


def ruta_img(m):
    p = m.group(1)
    if p.startswith('futbol/'):
        dst = '/assets/recuperado-' + p.split('/', 1)[1]
    elif p.startswith('seo/'):
        dst = '/assets/images-kit-full.webp'
    else:
        dst = '/assets/images-' + p.replace('/', '-').replace('.cfasset', '')
    if not (WEB / dst.lstrip('/')).exists():
        faltantes.add(p)
    return dst


def reescribir(t):
    t = re.sub(r'(?<![\w/.-])images/([A-Za-z0-9_./-]+\.(?:webp|png|jpe?g))', ruta_img, t)
    for a, b in ENLACES.items():
        t = t.replace(f'href="{a}"', f'href="{b}"')
    return t


def slug(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def catalogo_prototipo():
    out = []
    for i in ITEMS:
        thumb = WEB / 'assets' / 'banco' / 'thumbs' / f"{i['id']}.webp"
        if i['id'].startswith('B-') and thumb.exists():
            art, framed = f"/assets/banco/arte/{i['id']}.webp", False
        elif i.get('imagen'):
            art, framed = i['imagen'], False
        else:
            art, framed = i['mockup'], True
        out.append({'id': i['id'], 'title': i['titulo'], 'category': i['categoria'],
                    'club': slug(i['equipo']) if i['equipo'] else None, 'clubName': i['equipo'],
                    'art': art, 'framed': framed,
                    **({'card': f"/assets/banco/marcos/{i['id']}.webp"} if (WEB / f"assets/banco/marcos/{i['id']}.webp").exists() else {})})
    # las historias ilustradas con fondo completo primero: lucen mejor en tarjetas 4:5
    out.sort(key=lambda d: (d['framed'], not d['id'].startswith('H-')))
    return out


CONF = json.loads((ROOT / 'data/publicacion.json').read_text(encoding='utf-8'))


def fotos_juntar():
    """Tres fotos sueltas y su ilustración, desde el ejemplo del recorrido 3D (pendiente de aprobación)."""
    from PIL import Image
    D = WEB / 'assets/junta'; D.mkdir(exist_ok=True); O = ROOT / 'prototipos/recorrido-3d/img'
    im = Image.open(O / 't-fotos.webp').convert('RGB')
    for n, c in (('persona', (0, 0, 784, 484)), ('perro', (0, 496, 386, 980)), ('gato', (398, 496, 784, 980))):
        im.crop(c).save(D / f'{n}.webp', quality=84, method=6)
    Image.open(O / 't-cuadro.webp').convert('RGB').save(D / 'cuadro.webp', quality=86, method=6)


def main():
    for sub in ('css', 'js', 'fonts'):
        shutil.rmtree(WEB / sub, ignore_errors=True)
        shutil.copytree(SRC / sub, WEB / sub)
    shutil.rmtree(WEB / 'fonts')  # el TTF solo lo usan los videos; la web usa assets/fuentes/manrope-latin.woff2
    for f in list((WEB / 'css').glob('*.css')) + list((WEB / 'js').glob('*.js')):
        f.write_text(reescribir(f.read_text(encoding='utf-8')), encoding='utf-8')

    # personalizador: ids y búsqueda alineados con el catálogo maestro
    st = WEB / 'js' / 'cuadrofan-studio.js'
    t = st.read_text(encoding='utf-8')
    for a in ('globo-golden', 'pareja-brindis', 'papa-hijo-cumple', 'hincha-millos'):
        t = t.replace(f"'{a}'", f"'H-{a}'")
    t = t.replace("design.id.startsWith('gato')", "design.id.includes('gato')")
    # galería: 12 por tanda y botón "Ver más" (antes carrusel de 4 en 28 páginas)
    cambios = [("const pageSize = 4;", "const pageSize = 8;"),
               ("const visible = filtered.slice(pageNumber * pageSize, (pageNumber + 1) * pageSize);",
                "const visible = filtered.slice(0, (pageNumber + 1) * pageSize);"),
               ("$('#catalog-page').textContent = `${pageNumber + 1} / ${pages}`;",
                "$('#catalog-page').textContent = `Viendo ${visible.length} de ${filtered.length}`; $('#catalog-next').textContent = `Ver ${Math.min(pageSize, filtered.length - visible.length)} diseños más`;"),
               (" renderCatalog(); $('#design-grid').scrollIntoView({behavior:reducedMotion ? 'instant' : 'smooth',block:'start'});});", " renderCatalog();});")]
    cambios.append(("scene = await module.createWorld($('#world-canvas'), $('#world')); updateWorld(); scene.setView(worldView);",
                    "scene = await module.createWorld($('#world-canvas'), $('#world')); updateWorld(); scene.setView(worldView); window.cfWorld = scene; dispatchEvent(new CustomEvent('cf:world'));"))
    cambios.append(("const compareExamples = {", "const compareExamples = {\n  'pareja-perro':{before:'/assets/transformacion-pareja-perro-antes.webp',after:'/assets/transformacion-pareja-perro-despues.webp',label:'pareja con su perro'},"))
    for a, b in cambios:
        assert a in t, a
        t = t.replace(a, b)
    st.write_text(t, encoding='utf-8')

    cat = catalogo_prototipo()
    (WEB / 'data').mkdir(exist_ok=True)
    (WEB / 'data' / 'catalogo.json').write_text(json.dumps(cat, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    shutil.copy(SRC / 'data' / 'publicaciones.json', WEB / 'data' / 'publicaciones.json')

    h = reescribir((SRC / 'index.html').read_text(encoding='utf-8'))
    # conteos reales en las pestañas
    n = {c: sum(1 for d in cat if d['category'] == c) for c in ('mascotas', 'parejas', 'familia', 'futbol')}
    h = re.sub(r'(data-category="todos"[^>]*>Todas <span>)\d+', rf'\g<1>{len(cat)}', h)
    for c, k in n.items():
        h = re.sub(rf'(data-category="{c}"[^>]*>[^<]+<span>)\d+', rf'\g<1>{k}', h)
    # filtro de clubes desde el catálogo
    clubes = {}
    for d in cat:
        if d['club']:
            clubes[d['club']] = (d['clubName'], clubes.get(d['club'], (None, 0))[1] + 1)
    opts = ''.join(f'<option value="{s_}">{e(nm)}</option>' for s_, (nm, k) in sorted(clubes.items(), key=lambda x: -x[1][1]))
    h = re.sub(r'(<select id="club-filter"><option value="todos">Todos los equipos</option>).*?(</select>)', rf'\g<1>{opts}\g<2>', h, flags=re.S)
    # recorrido: historias que rotan en el capítulo 3
    hist_ids = ['H-hincha-millos', 'H-pareja-brindis', 'H-gato-velero', 'H-papa-grado', 'H-hincha-nacional', 'H-boda-playa', 'H-yorkie-bici', 'H-mama-hijo-cumple']
    por_id = {d['id']: d for d in cat}
    hist = [{'art': por_id[i]['art'], 'framed': por_id[i]['framed'], 'title': por_id[i]['title']} for i in hist_ids if i in por_id]
    h = h.replace('data-historias="__HISTORIAS__"', f'data-historias="{e(json.dumps(hist, ensure_ascii=False))}"')

    # SEO
    def una(h, a, b):
        assert h.count(a) == 1, (h.count(a), a)
        return h.replace(a, b)
    h = una(h, 'https://cuadrofan.pages.dev/images/seo/og-cuadrofan.jpg', S['url'] + '/assets/og/' + next((WEB / 'assets/og').glob('portada-*.jpg')).name)
    h = una(h, 'La fecha de producción, disponibilidad y entrega se confirman según tu idea y ciudad de destino al coordinar el pedido. El costo del envío es adicional.',
            'Lo producimos y despachamos en menos de 24 horas cuando tenemos tus fotos, tus datos completos y la propuesta aprobada. La entrega depende de la transportadora y de tu ciudad. El envío está incluido.')
    h = una(h, 'El diseño personalizado y su revisión se coordinan contigo por WhatsApp antes de producirlo.', 'Sí. Te mandamos la propuesta por WhatsApp y puedes pedir hasta 2 ajustes sin costo antes de imprimir.')
    h = una(h, 'Ilustraciones de referencia, no pedidos entregados.<br>', 'Ilustraciones de referencia hechas con IA, no pedidos entregados.<br>Algunos diseños muestran escudos, jugadores o marcas de terceros: son ilustraciones de hinchas, no productos oficiales ni licenciados.<br>')
    h = una(h, '<strong>Elige o arrastra tus fotos</strong>', '<strong>Prueba una foto en el marco (opcional)</strong>')
    h = una(h, 'Opcional. También puedes compartirlas directamente en el chat.', 'Aquí solo la ves tú. Al final la adjuntas en WhatsApp.')
    h = re.sub(r'39 historias para hacer tuyas', f'{len(cat)} historias para hacer tuyas', h)
    h = una(h, '<div class="faq-items">', '<div class="faq-items"><details><summary>¿Dónde comprar un cuadro personalizado en Colombia?</summary><p>En CuadroFan ilustramos tus fotos y enviamos desde Bogotá a todo el país. El cuadro de 20 × 25 cm con marco blanco y vidrio, las dos hojas para colorear y los stickers cuestan $79.000 COP, con envío incluido. Se pide por WhatsApp.</p></details>')
    titulo = 'Cuadros personalizados con tus fotos en Colombia | CuadroFan'
    desc = ('Cuadros personalizados 20 × 25 cm con marco blanco, dos hojas para colorear y stickers: mascotas, parejas, familia y fútbol. '
            'Desde $79.000 COP. Pide por WhatsApp.')
    h = re.sub(r'<title>.*?</title>', f'<title>{e(titulo)}</title>', h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', h)
    h = re.sub(r'<meta name="robots"[^>]*>\s*', '', h)
    h = re.sub(r'<link rel="canonical"[^>]*>\s*', '', h)
    h = h.replace('https://cuadrofan.pages.dev/', S['url'] + '/')
    org = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': S['url'] + '/#org', 'name': 'CuadroFan', 'url': S['url'] + '/', 'logo': S['url'] + S['logo'],
         'slogan': S['eslogan'], 'sameAs': S['redes'], 'areaServed': 'CO',
         'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales', 'telephone': '+' + S['whatsapp'], 'availableLanguage': 'es'}},
        {'@type': 'Product', '@id': S['url'] + '/#producto', 'name': 'Cuadro personalizado con tus fotos, 20 × 25 cm',
         'description': 'Ilustración hecha desde tus fotos en un cuadro de 20 × 25 cm con marco blanco y vidrio, dos hojas para colorear y stickers de la misma escena. Apruebas el diseño antes de imprimir.',
         'image': [S['url'] + '/assets/banco/marcos/H-globo-golden.webp', S['url'] + '/assets/banco/marcos/H-pareja-brindis.webp'],
         'brand': {'@type': 'Brand', 'name': 'CuadroFan'}, 'category': 'Cuadros personalizados', 'size': '20 × 25 cm', 'color': 'Blanco',
         'offers': {'@type': 'Offer', 'url': S['url'] + '/', 'price': CAT['precio_cop'], 'priceCurrency': 'COP', 'availability': 'https://schema.org/InStock', 'shippingDetails': {'@type': 'OfferShippingDetails', 'shippingRate': {'@type': 'MonetaryAmount', 'value': 0, 'currency': 'COP'}, 'shippingDestination': {'@type': 'DefinedRegion', 'addressCountry': 'CO'}},
                    'itemCondition': 'https://schema.org/NewCondition', 'areaServed': 'CO', 'seller': {'@id': S['url'] + '/#org'}}},
        {'@type': 'WebSite', 'name': 'CuadroFan', 'url': S['url'] + '/', 'inLanguage': 'es-CO', 'publisher': {'@id': S['url'] + '/#org'}}]}
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False) + '</script>', h, count=1, flags=re.S)
    cabeza = ('' if PROD else '<meta name="robots" content="noindex,nofollow">\n  ') + f'<link rel="canonical" href="{S["url"]}/">\n  '
    h = h.replace('<meta name="description"', cabeza + '<meta name="description"', 1)

    # navegación: catálogo, regalos y buscador
    h = h.replace('<nav class="desktop-nav" aria-label="Principal"><a href="#disenos">Los universos</a>',
                  '<nav class="desktop-nav" aria-label="Principal"><a href="#disenos">Diseños</a><a href="#transformacion">Antes y después</a><a href="#kit">El kit</a><a href="#crear">Cómo pedir</a><a href="/regalos/">Regalos</a></nav><!--', 1)
    h = h.replace('<a href="#preguntas">Preguntas frecuentes</a>',
                  '<a href="/catalogo/">Catálogo completo</a><a href="/regalos/buscador/">Buscador de regalos</a><a href="/regalos/">Regalos por ocasión</a><a href="#preguntas">Preguntas frecuentes</a>', 1)

    # bloque "Explora" (enlaces internos para Google) antes del pie
    equipos = [t for t in CFG['equipos'] if sum(1 for i in ITEMS if i['equipo'] == t['equipo']) >= 3]
    SEO = json.loads((ROOT / 'data/seo.json').read_text(encoding='utf-8'))
    grupos = [('Colecciones', [('/catalogo/', 'Catálogo'), ('/cuadros-personalizados-futbol/', 'Fútbol'), ('/cuadros-personalizados-mascotas/', 'Mascotas'),
                               ('/cuadros-personalizados-parejas/', 'Parejas'), ('/cuadros-personalizados-familia/', 'Familia')]),
              ('Por equipo', [(f"/cuadros-personalizados-futbol/{t['slug']}/", t['equipo']) for t in equipos] + [('/cuadros-personalizados-futbol/todos-los-equipos/', 'Todos los equipos')]),
              ('Por ocasión', [(f"/regalos/{o['slug']}/", o['nav']) for o in CFG['ocasiones']] + [(f"/{s['slug']}/", s['nav']) for s in SEO['situaciones']]),
              ('Por raza', [(f"/cuadros-personalizados-mascotas/{r['slug']}/", r['nombre'][0].upper() + r['nombre'][1:]) for r in SEO['razas']]),
              ('Ayuda', [('/regalos/buscador/', 'Buscador de regalos'), *([('/quienes-somos/', 'Quiénes somos')] if CONF['quienes_somos'] or not PROD else []), ('/como-funciona/', 'Cómo funciona'),
                         ('/preguntas-frecuentes/', 'Preguntas frecuentes'), ('/guias/como-tomarle-una-buena-foto-a-tu-mascota/', 'Foto de tu mascota'), ('/guias/que-fotos-sirven-para-un-cuadro-de-pareja-o-familia/', 'Qué fotos sirven'), ('/guias/regalos-para-amantes-de-perros-y-gatos/', 'Regalos para amantes de mascotas'), ('/envios-y-condiciones/', 'Envíos y condiciones'), ('/privacidad/', 'Fotos y privacidad')])]
    import home_secciones as HS
    ga4 = json.loads((Path(__file__).resolve().parent.parent / 'data/medicion.json').read_text(encoding='utf-8'))['ga4']
    if ga4:
        h = h.replace('</head>', f'  <meta name="cf-ga4" content="{ga4}">\n</head>', 1)
    PUBS = json.loads((SRC / 'data' / 'publicaciones.json').read_text(encoding='utf-8'))
    explora = ('<nav class="cf-explora" aria-label="Explora CuadroFan"><div class="in">' + ''.join(
        f'<div><h2>{t}</h2>' + ''.join(f'<a href="{a}">{e(b)}</a>' for a, b in ls) + '</div>' for t, ls in grupos)
        + HS.explora_compra(PUBS, S['redes']) + '</div></nav>\n  ')
    h = h.replace('<footer class="site-footer">', explora + '<footer class="site-footer">', 1)
    h = h.replace('<script type="module" src="js/cuadrofan-studio.js"></script>',
                  '<script src="/assets/eventos.js"></script>\n  <script src="/assets/ver3d.js" defer></script>\n  <script type="module" src="js/cuadrofan-studio.js"></script>', 1)
    # portada compacta v2: sin recorrido por capítulos (alargaba el scroll); colecciones + fútbol + galería en un bloque
    h = re.sub(r'<!--<a href="#transformacion">La transformación</a><a href="#kit">El kit</a></nav>', '', h, count=1)
    h, k = re.subn(r'\s*<section class="story".*?</section>', '', h, count=1, flags=re.S); assert k == 1
    h = h.replace('\n<script type="module" src="js/cuadrofan-historia.js"></script>', '')
    h = h.replace('<a href="#disenos">Los universos</a><a href="#transformacion">La transformación</a>', '<a href="#disenos">Diseños</a><a href="#transformacion">Antes y después</a><a href="#crear">Cómo pedir</a>', 1)
    h, k = re.subn(r'<p class="eyebrow"><span></span>TUS FOTOS\. NUESTRA IMAGINACIÓN\.</p><h1 id="hero-title">.*?</h1>',
                   '<p class="eyebrow"><span></span>TU MASCOTA · TU PAREJA · TU FAMILIA · TU EQUIPO</p><h1 id="hero-title">Historias que sí puedes <em>enmarcar.</em></h1>', h, count=1, flags=re.S); assert k == 1
    h = h.replace('<p class="hero-price">', HS.hero_categorias(cat) + '<p class="hero-price">', 1)
    h = h.replace('<div class="design-grid" id="design-grid"', HS.chips_equipos(cat) + '<div class="design-grid" id="design-grid"', 1)
    h, k = re.subn(r'<div class="catalog-pagination">.*?</div>',
                   '<div class="catalog-pagination cf-mas"><span id="catalog-page" aria-live="polite"></span><button type="button" id="catalog-prev" hidden></button><button type="button" class="cf-btn" id="catalog-next">Ver más diseños</button><a class="cf-ver-todo" href="/catalogo/">Ver los ' + str(len(cat)) + ' en el catálogo</a></div>', h, count=1, flags=re.S)
    assert k == 1
    h, k = re.subn(r'<h2 id="collection-title">.*?</h2>', '<h2 id="collection-title">Elige tu historia</h2>', h, count=1, flags=re.S); assert k == 1
    h = h.replace('<button type="button" data-transformation="mascotas" aria-pressed="true">',
                  '<button type="button" data-transformation="pareja-perro" aria-pressed="true">Pareja + perro</button><button type="button" data-transformation="mascotas" aria-pressed="false">', 1)
    h, k = re.subn(r'<img id="compare-after" src="[^"]*" alt="[^"]*"', '<img id="compare-after" src="/assets/transformacion-pareja-perro-despues.webp" alt="Ilustración de referencia de una pareja con su perro"', h, count=1); assert k == 1
    h, k = re.subn(r'<img id="compare-before" src="[^"]*" alt="[^"]*"', '<img id="compare-before" src="/assets/transformacion-pareja-perro-antes.webp" alt="Fotografía de referencia de una pareja con su perro"', h, count=1); assert k == 1
    h, k = re.subn(r'<h2 id="transformation-title">.*?</h2>', '<h2 id="transformation-title">De tus fotos a una ilustración</h2>', h, count=1, flags=re.S); assert k == 1
    h = h.replace('<span class="comparison-label before">Tu foto</span><span class="comparison-label after">Otra historia</span>',
                  '<span class="comparison-label before">Foto de ejemplo</span><span class="comparison-label after">Ilustración</span>', 1)
    h = h.replace('<div class="kit-price">', HS.ambientes_mini() + '<div class="kit-price">', 1)
    h, k = re.subn(r'<section class="finish section-pad" id="crear">.*?</section>\s*', HS.pasos(S['whatsapp']), h, count=1, flags=re.S); assert k == 1
    h = h.replace('<script type="module" src="js/cuadrofan-studio.js"></script>',
                  '<script type="module" src="js/cuadrofan-studio.js"></script>\n  <script type="module" src="js/cuadrofan-portada.js"></script>', 1)
    if CONF['ejemplo_juntar'] or not PROD:
        fotos_juntar(); h, k = re.subn(r'(<section class="collection section-pad")', lambda m: HS.juntar(S['whatsapp']) + '\n\n    ' + m[1], h, count=1); assert k == 1
    h, k = re.subn(r'(<section class="kit section-pad")', lambda m: HS.cuadro_real(S['whatsapp'], WEB) + '\n\n    ' + m[1], h, count=1); assert k == 1
    # intro por capítulos (modelo 16-nov) en lugar del hero estático
    import home_intro as HI
    h, k = re.subn(r'<section class="hero" id="inicio".*?</section>\s*', HI.intro(S['whatsapp']) + '\n    ', h, count=1, flags=re.S); assert k == 1
    h = h.replace('<footer class="site-footer">', HI.wa_flotante(S['whatsapp']) + '<footer class="site-footer">', 1)
    h = h.replace('<script type="module" src="js/cuadrofan-portada.js"></script>',
                  '<script type="module" src="js/cuadrofan-portada.js"></script>\n  <script type="module" src="js/cuadrofan-intro.js"></script>', 1)
    (WEB / 'js' / 'cuadrofan-intro.js').write_text(HI.JS, encoding='utf-8')
    (WEB / 'js' / 'cuadrofan-portada.js').write_text(HS.JS2, encoding='utf-8')
    if CONF.get('portada_3d'):
        import home_recorrido as HR
        h = HR.aplicar(h, WEB)
    (WEB / 'index.html').write_text(h, encoding='utf-8')

    css = WEB / 'css' / 'cuadrofan-studio.css'
    css.write_text(css.read_text(encoding='utf-8') + '''
.cf-explora{background:var(--ink);border-top:1px solid var(--line);padding:46px var(--page) 30px}
.cf-explora .in{display:grid;grid-template-columns:repeat(6,1fr);gap:24px}
.cf-explora h2{font-size:16px;letter-spacing:-.01em;color:#fff;margin:0 0 12px}
.cf-explora a{display:block;padding:4px 0;font-size:13px;color:var(--muted)}.cf-explora a:hover{color:var(--paper)}
@media(max-width:800px){.cf-explora .in{grid-template-columns:1fr 1fr}}
#catalog-next:disabled{display:none}.catalog-pagination.cf-mas{gap:16px;align-items:center}#catalog-page{color:#6b6b70;font-size:13px}
.cf-ver-todo{font-size:13px;font-weight:700;color:#141414;text-decoration:underline}
''' + HS.THEME + HI.CSS, encoding='utf-8')
    if faltantes:
        print('AVISO imágenes sin equivalente:', sorted(faltantes))
    css.write_text(css.read_text(encoding='utf-8') + (ROOT / 'fuente_home/css/pulido.css').read_text(encoding='utf-8'), encoding='utf-8')
    print(f"Portada 3D {'PRODUCCION' if PROD else 'VISTA PREVIA'}: {len(cat)} diseños, {len(clubes)} clubes, {len(hist)} historias en el recorrido")


def versionar():
    """Añade ?v= a los estilos y scripts: Cloudflare deja que el navegador los guarde 4 horas y, sin esto, quien vuelve vería la página nueva con estilos viejos."""
    import hashlib
    v = lambda f: hashlib.sha1(f.read_bytes()).hexdigest()[:8]
    js = WEB / 'js/cuadrofan-studio.js'
    js.write_text(js.read_text('utf-8').replace("'./cuadrofan-world.js'", f"'./cuadrofan-world.js?v={v(WEB / 'js/cuadrofan-world.js')}'"), 'utf-8')
    c = WEB / 'assets/ver3d.js'
    c.write_text(c.read_text('utf-8').replace("'/js/cuadrofan-visor3d.js'", f"'/js/cuadrofan-visor3d.js?v={v(WEB / 'js/cuadrofan-visor3d.js')}'"), 'utf-8')
    c = WEB / 'recorrido/carga.js'
    if c.exists(): c.write_text(c.read_text('utf-8').replace("'/recorrido/viaje.js'", f"'/recorrido/viaje.js?v={v(WEB / 'recorrido/viaje.js')}'"), 'utf-8')
    for f in WEB.rglob('*.html'):
        h = f.read_text('utf-8')
        n = re.sub(r'((?:href|src)="/?)((?:assets|css|js|recorrido)/[\w./-]+\.(?:css|js))"', lambda m: f'{m[1]}{m[2]}?v={v(WEB / m[2])}"', h)
        if n != h: f.write_text(n, 'utf-8')


if __name__ == '__main__':
    main()
    if PROD: versionar()

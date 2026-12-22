#!/usr/bin/env python3
"""Genera las páginas estáticas de CuadroFan desde data/catalogo.json y data/paginas.json.

Uso:  python3 tools/build_paginas.py               # vista previa: noindex en todas las páginas
      python3 tools/build_paginas.py --produccion  # quita noindex y escribe robots.txt de producción
No toca la portada (/index.html), que es el bundle de la app.
"""
import json, re, sys, html
from pathlib import Path
from urllib.parse import quote
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / 'web_preview'
PROD = '--produccion' in sys.argv
CAT = json.loads((ROOT / 'data/catalogo.json').read_text(encoding='utf-8'))
CFG = json.loads((ROOT / 'data/paginas.json').read_text(encoding='utf-8'))
S = CFG['sitio']
ITEMS = [i for i in CAT['items'] if i['disponible_publicar']]
PRECIO = f"${CAT['precio_cop']:,}".replace(',', '.')
AVISO_FUTBOL = ('Ilustración personalizada de hincha. Producto no oficial, sin afiliación, patrocinio ni licencia de los '
                'clubes, federaciones o jugadores mencionados. Los nombres y escudos pertenecen a sus titulares.')
MARCAS = set(json.loads((ROOT / 'data/marcas_visibles.json').read_text(encoding='utf-8'))['ids'])
AVISO_MARCAS = ('Algunos diseños muestran camisetas, escudos, jugadores o marcas de terceros. Son ilustraciones de hinchas, no productos oficiales, '
                'sin afiliación, patrocinio ni licencia de sus titulares.')
CONFIANZA = '<p class="count">Pagas cuando apruebes el diseño, por Nequi, Daviplata o transferencia. Antes te confirmamos el envío a tu ciudad. Si llega dañado, avísanos en 48 horas con fotos y lo reponemos sin costo.</p>'
RETIRO = ('Si eres titular de una marca, un escudo o una imagen y quieres que retiremos un diseño, escríbenos por WhatsApp con la referencia y lo retiramos mientras lo revisamos.')
ETQ = {  # nombres visibles de las etiquetas
    'destinatario': {'pareja': 'Para pareja', 'papa': 'Para papá', 'mama': 'Para mamá', 'hijos': 'Con hijos',
                     'abuelos': 'Abuelos', 'hermanos': 'Hermanos', 'familia': 'En familia', 'hincha': 'Hincha',
                     'yo-mismo': 'Individual', 'amante-mascotas': 'Amante de mascotas'},
    'ocasion': {'aniversario': 'Aniversario', 'cumpleanos': 'Cumpleaños', 'grado': 'Grado', 'boda': 'Boda',
                'homenaje-mascota': 'Homenaje', 'dia-de-la-madre': 'Día de la Madre', 'dia-del-padre': 'Día del Padre',
                'amor-y-amistad': 'Amor y Amistad', 'adopcion': 'Adopción'},
    'mascota': {'perro': 'Perro', 'gato': 'Gato', 'hamster': 'Hámster'},
    'situacion': {'estadio': 'Estadio', 'hogar': 'En casa', 'aventura': 'Aventura', 'celebracion': 'Celebración'},
}
CAT_NOMBRE = {'futbol': 'Fútbol', 'mascotas': 'Mascotas', 'parejas': 'Parejas', 'familia': 'Familia'}
e = html.escape


def wa(texto):
    return f"https://wa.me/{S['whatsapp']}?text={quote(texto)}"


WA_GENERAL = wa('Hola CuadroFan, quiero personalizar mi cuadro.')


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'


ORG = {'@type': 'Organization', '@id': S['url'] + '/#org', 'name': S['nombre'], 'url': S['url'] + '/',
       'logo': S['url'] + S['logo'], 'slogan': S['eslogan'], 'sameAs': S['redes'],
       'address': {'@type': 'PostalAddress', 'addressLocality': S['ciudad'], 'addressCountry': 'CO'},
       'areaServed': {'@type': 'Country', 'name': 'Colombia'},
       'contactPoint': {'@type': 'ContactPoint', 'telephone': '+' + S['whatsapp'], 'contactType': 'customer service',
                        'availableLanguage': 'es', 'areaServed': 'CO'}}

NAV = [('/catalogo/', 'Catálogo'), ('/cuadros-personalizados-futbol/', 'Fútbol'),
       ('/cuadros-personalizados-mascotas/', 'Mascotas'), ('/cuadros-personalizados-parejas/', 'Parejas'),
       ('/cuadros-personalizados-familia/', 'Familia'), ('/regalos/', 'Regalos'), ('/como-funciona/', 'Cómo funciona')]


SIN_INDICE = {'/regalos/buscador/'}  # repite el catálogo completo: útil para la gente, no para Google


def layout(path, title, desc, migas, cuerpo, og_img=None, ld=()):
    url = S['url'] + path
    c_ = next((v for k, v in (('futbol', 'futbol'), ('mascota', 'mascotas'), ('pareja', 'parejas'), ('aniversario', 'parejas'), ('amor', 'parejas'), ('valentin', 'parejas'), ('boda', 'parejas')) if k in path), 'familia')
    cuerpo = cuerpo.replace('href="/?idea=', f'href="/?categoria={c_}&amp;idea=')
    m_ = re.search(r'<a class="btn btn-wa" href="([^"]+)"', cuerpo)
    wa_barra = m_[1] if m_ else WA_GENERAL  # la barra fija conserva lo que la persona está viendo
    nav = ''.join(f'<a href="{h}"{" aria-current=page" if path.startswith(h) else ""}>{t}</a>' for h, t in NAV)
    bc_html = '<nav class="bc w" aria-label="Migas de pan"><ol>' + ''.join(
        f'<li>{f"<a href={chr(34)}{h}{chr(34)}>{e(t)}</a>" if h else e(t)}</li>' for t, h in migas) + '</ol></nav>'
    bc_ld = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': k + 1, 'name': t, 'item': S['url'] + (h or path)} for k, (t, h) in enumerate(migas)]}
    img = S['url'] + (og_img or S['logo'])
    robots = ('<meta name="robots" content="noindex,follow">' if path in SIN_INDICE else '') if PROD else '<meta name="robots" content="noindex,nofollow">'
    return f'''<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0b1020">
<meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="CuadroFan">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{S['logo']}">
<link rel="preload" href="/assets/fuentes/unbounded-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/paginas.css">
{jsonld({'@context': 'https://schema.org', '@graph': [ORG, bc_ld, *ld]})}
</head>
<body>
<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="hd"><div class="w">
<a class="brand" href="/"><img src="{S['logo']}" alt="" width="38" height="38"><span>CUADRO<b>FAN</b></span></a>
<nav class="nav" aria-label="Principal">{nav}</nav>
<a class="btn btn-p" href="/#crear">Crear mi cuadro</a>
</div></header>
{bc_html}
<main id="contenido" class="w">
{cuerpo}
</main>
<footer class="ft"><div class="w">
<div><h3>CuadroFan</h3><p>{e(S['eslogan'])}<br>Cuadros personalizados desde tus fotos. Despachamos desde {S['ciudad']} a todo Colombia.</p>
<p><a href="{WA_GENERAL}">WhatsApp</a> · <a href="{S['redes'][0]}" rel="me">Instagram</a> · <a href="{S['redes'][1]}" rel="me">TikTok</a></p>
<p style="font-size:12px">Los mockups son simulaciones digitales del cuadro terminado. Las ilustraciones son ejemplos de estilo.</p></div>
<div><h3>Colecciones</h3><ul>{''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV[1:6])}</ul></div>
<div><h3>Ayuda</h3><ul><li><a href="/regalos/buscador/">Buscador de regalos</a></li><li><a href="/como-funciona/">Cómo funciona</a></li><li><a href="/preguntas-frecuentes/">Preguntas frecuentes</a></li><li><a href="/envios-y-condiciones/">Envíos y condiciones</a></li><li><a href="/privacidad/">Fotos y privacidad</a></li><li><a href="/catalogo/">Catálogo completo</a></li></ul></div>
</div></footer>
<div class="mbar"><div class="p">Cuadro + kit<b>{PRECIO}</b></div><a class="btn btn-wa" href="{wa_barra}">Pedir por WhatsApp</a></div>
<script src="/assets/filtros.js" defer></script>
<script src="/assets/eventos.js" defer></script>
</body>
</html>
'''


def titulo_enlazado(i):
    t = e(i['titulo'])
    return t if i['categoria'] == 'futbol' else f'<a href="/disenos/{i["slug"]}/">{t}</a>'


def tarjeta(i, eager=False):
    sub = i['equipo'] or CAT_NOMBRE[i['categoria']]
    data = ' '.join(f'data-{g}="{e("|".join(v))}"' for g, v in i['etiquetas'].items())
    data += f' data-equipo="{e(i["equipo"] or "")}" data-categoria="{i["categoria"]}"'
    msg = f"Hola CuadroFan, quiero este diseño: {i['titulo']} (ref. {i['id']}). ¿Me ayudas a personalizarlo?"
    return (f'<li class="card" {data}><div class="ph"><img src="/assets/banco/thumbs/{i["id"]}.webp" '
            f'alt="Cuadro personalizado {e(i["titulo"])} · {e(sub)}" width="480" height="600" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"></div><div class="bd">'
            f'<h3>{titulo_enlazado(i)}</h3><p class="meta">{e(sub)} · {PRECIO} · cuadro + kit</p>'
            f'<p class="ref">Ref. {i["id"]}</p>'
            f'<a class="btn btn-p" href="{wa(msg)}">Pedir este diseño</a></div></li>')


def filtros(items, grupos):
    out = []
    for g in grupos:
        vals = {}
        for i in items:
            vs = [i[g]] if g in ('equipo', 'categoria') else i['etiquetas'][g]
            for v in vs:
                if v:
                    vals[v] = vals.get(v, 0) + 1
        for v, n in sorted(vals.items(), key=lambda x: -x[1]):
            if 2 <= n < len(items):
                label = v if g == 'equipo' else CAT_NOMBRE[v] if g == 'categoria' else ETQ[g].get(v, v)
                out.append(f'<button class="chip" type="button" aria-pressed="false" data-f="{g}" data-v="{e(v)}">{e(label)} · {n}</button>')
    if not out:
        return ''
    return ('<div class="flt" role="group" aria-label="Filtrar diseños"><button class="chip" type="button" aria-pressed="true" data-f="" data-v="">'
            f'Todos · {len(items)}</button>' + ''.join(out) + '</div>')


def galeria(items, grupos=()):
    av = f'<p class="aviso">{AVISO_MARCAS}</p>' if any(i['id'] in MARCAS for i in items) and not all(i['categoria'] == 'futbol' for i in items) else ''
    return (av + filtros(items, grupos) + f'<p class="count" aria-live="polite">{len(items)} diseños</p><ul class="grid">'
            + ''.join(tarjeta(i, k < 4) for k, i in enumerate(items)) + '</ul>')


def hero(kick, h1, intro, cta_msg):
    idea = cta_msg.replace('Hola CuadroFan, ', '')
    return f'''<section class="hero"><p class="kick">{e(kick)}</p><h1>{e(h1)}</h1><p class="lead">{e(intro)}</p>
<p class="price"><strong>{PRECIO}</strong><span>Cuadro 20 × 25 cm con marco blanco y vidrio + hoja para colorear + stickers · Envío según ciudad</span></p>
<div class="acts"><a class="btn btn-wa" href="{wa(cta_msg)}">Pedir por WhatsApp</a><a class="btn btn-g" href="/?idea={quote(idea[0].upper() + idea[1:])}#crear">Personalizar paso a paso</a></div>{CONFIANZA}
<ul class="ben"><li><b>1 cuadro, 3 regalos</b>Cuadro + hoja para colorear + stickers</li><li><b>Lo ves antes de imprimir</b>Hasta 2 ajustes sin costo</li><li><b>Despacho en menos de 24 h</b>Con tus fotos y datos completos</li></ul></section>'''


PASOS = '''<section class="blk"><h2>Así de fácil</h2><ol class="steps"><li><b>Elige</b>un diseño o cuéntanos tu idea.</li><li><b>Envía tus fotos</b>por WhatsApp.</li><li><b>Aprueba</b>la propuesta (hasta 2 ajustes).</li><li><b>Recíbelo</b>producido y despachado en menos de 24 h.</li></ol></section>'''


def enlaces(titulo, pares):
    return f'<section class="blk"><h2>{e(titulo)}</h2><ul class="links">' + ''.join(
        f'<li><a href="{h}">{e(t)}</a></li>' for h, t in pares) + '</ul></section>'


def escribir(path, contenido, paginas):
    destino = WEB / path.strip('/') / 'index.html'
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(contenido, encoding='utf-8')
    paginas.append(path)


def main():
    import seo_paginas
    paginas = []
    seo = []
    l_razas, l_sit = seo_paginas.generar(sys.modules[__name__], seo)
    equipos_con_pagina = {t['equipo']: t for t in CFG['equipos'] if sum(1 for i in ITEMS if i['equipo'] == t['equipo']) >= 3}
    links_equipos = [(f"/cuadros-personalizados-futbol/{t['slug']}/", f"Cuadros de {t['equipo']}") for t in equipos_con_pagina.values()]
    links_ocasiones = [(f"/regalos/{o['slug']}/", o['nav']) for o in CFG['ocasiones']]

    for c in CFG['categorias']:
        items = [i for i in ITEMS if i['categoria'] == c['categoria']]
        path = f"/{c['slug']}/"
        cuerpo = hero('Regalos personalizados · Colombia', c['h1'], c['intro'], f"Hola CuadroFan, quiero un cuadro de {c['nav'].lower()}.")
        if c['categoria'] == 'futbol':
            cuerpo += f'<p class="aviso">{AVISO_FUTBOL}</p>'
        cuerpo += f'<section><h2>Diseños de {c["nav"].lower()}</h2>' + galeria(items, c['filtros']) + '</section>' + PASOS
        if c['categoria'] == 'futbol':
            cuerpo += enlaces('Cuadros por equipo', links_equipos + [('/cuadros-personalizados-futbol/todos-los-equipos/', 'Todos los equipos')])
        if c['categoria'] == 'mascotas':
            cuerpo += enlaces('Por raza', l_razas)
        if c['categoria'] != 'futbol':
            cuerpo += enlaces('Situaciones especiales', l_sit)
        cuerpo += enlaces('Regalos por ocasión', links_ocasiones)
        escribir(path, layout(path, c['title'], c['description'], [('Inicio', '/'), (c['nav'], None)], cuerpo,
                              f"/assets/banco/thumbs/{items[0]['id']}.webp"), paginas)

    for t in equipos_con_pagina.values():
        items = [i for i in ITEMS if i['equipo'] == t['equipo']]
        path = f"/cuadros-personalizados-futbol/{t['slug']}/"
        title = f"Cuadros de {t['equipo']} personalizados | CuadroFan"
        desc = (f"Regalo para hincha {t['apodo']}: ilustración personalizada de {t['equipo']} desde tus fotos. "
                f"Cuadro 20 × 25 + colorear + stickers. {PRECIO}.")
        cuerpo = hero(f"Hincha {t['apodo']} · Fútbol", f"Cuadros personalizados de {t['equipo']}", t['texto'],
                      f"Hola CuadroFan, quiero un cuadro de hincha de {t['equipo']}.")
        cuerpo += f'<p class="aviso">{AVISO_FUTBOL}</p>'
        cuerpo += f'<section><h2>Diseños de {e(t["equipo"])}</h2>' + galeria(items, ['destinatario']) + '</section>' + PASOS
        cuerpo += enlaces('Otros equipos', [p for p in links_equipos if t['slug'] not in p[0]])
        escribir(path, layout(path, title, desc, [('Inicio', '/'), ('Fútbol', '/cuadros-personalizados-futbol/'), (t['equipo'], None)],
                              cuerpo, f"/assets/banco/thumbs/{items[0]['id']}.webp"), paginas)

    for o in CFG['ocasiones']:
        items = [i for i in ITEMS if o['tag'] in i['etiquetas']['ocasion'] or o.get('extra_dest') in i['etiquetas']['destinatario']]
        if o.get('solo_cat'):
            items = [i for i in items if i['categoria'] == o['solo_cat']]
        path = f"/regalos/{o['slug']}/"
        cuerpo = hero('Regalos por ocasión', o['h1'], o['intro'], f"Hola CuadroFan, busco un regalo de {o['nav']}.")
        cuerpo += '<section><h2>Ideas de regalo</h2>' + galeria(items, ['categoria']) + '</section>' + PASOS
        cuerpo += enlaces('Otras ocasiones', [p for p in links_ocasiones if o['slug'] not in p[0]])
        escribir(path, layout(path, o['title'], o['description'], [('Inicio', '/'), ('Regalos', '/regalos/'), (o['nav'], None)],
                              cuerpo, f"/assets/banco/thumbs/{items[0]['id']}.webp"), paginas)

    cuerpo = hero('Ideas de regalo', 'Regalos personalizados por ocasión',
                  'Encuentra el regalo según la fecha: aniversarios, Amor y Amistad, Día de la Madre, Día del Padre, cumpleaños y grados.',
                  'Hola CuadroFan, busco una idea de regalo.')
    cuerpo += ('<section class="blk cta-busc"><h2>¿No sabes qué regalar?</h2><p>Responde 3 preguntas y te mostramos los diseños que mejor encajan.</p>'
               '<a class="btn btn-p" href="/regalos/buscador/">Usar el buscador de regalos</a></section>')
    cuerpo += enlaces('Elige la ocasión', links_ocasiones) + enlaces('O por colección', [(h, t) for h, t in NAV[1:5]])
    escribir('/regalos/', layout('/regalos/', 'Regalos personalizados por ocasión | CuadroFan',
                                 f'Ideas de regalo personalizadas para cada ocasión: aniversario, Amor y Amistad, Día de la Madre, Día del Padre, cumpleaños y grados. {PRECIO}.',
                                 [('Inicio', '/'), ('Regalos', None)], cuerpo), paginas)

    cuerpo = hero('Catálogo completo', 'Catálogo de cuadros personalizados',
                  f'Los {len(ITEMS)} diseños de CuadroFan en un solo lugar. Elige uno como punto de partida y lo personalizamos con tus fotos.',
                  'Hola CuadroFan, quiero ver opciones del catálogo.')
    cuerpo += '<section><h2>Todos los diseños</h2>' + galeria(ITEMS, ['categoria', 'ocasion']) + '</section>' + PASOS
    escribir('/catalogo/', layout('/catalogo/', 'Catálogo de cuadros personalizados | CuadroFan',
                                  f'Más de {len(ITEMS) // 10 * 10} diseños de cuadros personalizados: fútbol, mascotas, parejas y familia. Cuadro 20 × 25 + colorear + stickers. {PRECIO}.',
                                  [('Inicio', '/'), ('Catálogo', None)], cuerpo), paginas)

    # Buscador de regalos v1: reglas sobre etiquetas del catálogo (sin IA, sin datos personales)
    equipos = sorted({i['equipo'] for i in ITEMS if i['equipo']}, key=lambda t: -sum(1 for i in ITEMS if i['equipo'] == t))
    def pregunta(n, nombre, titulo, opciones):
        return (f'<fieldset class="q" data-q="{nombre}"><legend><span>{n}</span>{e(titulo)}</legend><div class="opts">' +
                ''.join(f'<label class="opt"><input type="radio" name="{nombre}" value="{v}"><span>{e(t)}</span></label>' for v, t in opciones) +
                '</div></fieldset>')
    cuerpo = ('<section class="hero"><p class="kick">Buscador de regalos</p><h1>Encuentra el regalo ideal en 3 preguntas</h1>'
              '<p class="lead">Responde y te mostramos los diseños que mejor encajan. Luego lo personalizamos con tus fotos.</p></section>'
              '<form class="quiz" id="quiz" onsubmit="return false">' +
              pregunta(1, 'quien', '¿Para quién es?', [('pareja', 'Mi pareja'), ('papa', 'Papá'), ('mama', 'Mamá'), ('hijos', 'Mis hijos'),
                                                       ('familia', 'La familia / abuelos'), ('hincha', 'Un amigo hincha'), ('yo-mismo', 'Para mí')]) +
              pregunta(2, 'gusto', '¿Qué le apasiona?', [('futbol', 'El fútbol'), ('perro', 'Su perro'), ('gato', 'Su gato'),
                                                         ('aventura', 'Viajar y la aventura'), ('hogar', 'Su hogar'), ('celebracion', 'Celebrar')]) +
              '<div class="q eq" hidden><label for="equipo"><b>¿De qué equipo?</b></label><select id="equipo" name="equipo"><option value="">Cualquiera</option>' +
              ''.join(f'<option>{e(t)}</option>' for t in equipos) + '</select></div>' +
              pregunta(3, 'ocasion', '¿Para qué ocasión?', [('amor-y-amistad', 'Amor y Amistad'), ('aniversario', 'Aniversario'),
                                                             ('cumpleanos', 'Cumpleaños'), ('dia-del-padre', 'Día del Padre'),
                                                             ('dia-de-la-madre', 'Día de la Madre'), ('grado', 'Grado'), ('boda', 'Boda'), ('', 'Sin fecha')]) +
              '</form>'
              '<section class="res" id="res" aria-live="polite"><h2 id="res-t">Tus ideas aparecen aquí</h2><p class="count" id="res-p">Responde al menos una pregunta.</p>'
              f'<p class="aviso">{AVISO_MARCAS}</p>'
              '<ul class="grid" id="res-g">' + ''.join(tarjeta(i) for i in ITEMS) + '</ul>'
              '<div class="vacio" id="res-x" hidden><p>No tenemos un diseño exacto para esa combinación, pero lo creamos a la medida.</p></div>'
              f'<p class="acts"><a class="btn btn-wa" id="res-wa" href="{WA_GENERAL}">Pedir asesoría por WhatsApp</a>'
              '<button class="btn btn-g" type="button" id="res-r">Empezar de nuevo</button></p></section>'
              + PASOS + enlaces('O mira por ocasión', links_ocasiones) +
              f'<script>window.CF_WA="{S["whatsapp"]}"</script><script src="/assets/buscador.js" defer></script>')
    escribir('/regalos/buscador/', layout('/regalos/buscador/', 'Buscador de regalos personalizados | CuadroFan',
                                          f'¿No sabes qué regalar? Responde 3 preguntas y encuentra el cuadro personalizado ideal: pareja, papá, mamá, hinchas y mascotas. {PRECIO}.',
                                          [('Inicio', '/'), ('Regalos', '/regalos/'), ('Buscador', None)], cuerpo), paginas)

    for path, title, desc, nombre, html_ in INFO:
        escribir(path, layout(path, title, desc, [('Inicio', '/'), (nombre, None)], html_), paginas)

    paginas += seo
    # página de error: sin ella Cloudflare Pages responde la portada en cualquier dirección inexistente
    err = ('<section class="hero"><p class="kick">Error 404</p><h1>Esta página se movió justo cuando íbamos a tomar la foto</h1><p class="lead">Pasa mucho con perros y gatos. Vuelve al catálogo o cuéntanos qué buscabas.</p>'
           f'<div class="acts"><a class="btn btn-p" href="/catalogo/">Ver el catálogo</a><a class="btn btn-wa" href="{WA_GENERAL}">Preguntar por WhatsApp</a></div></section>' + enlaces('Colecciones', NAV[1:6]))
    err = layout('/404.html', 'Página no encontrada | CuadroFan', 'La dirección no existe. Vuelve al catálogo de cuadros personalizados de CuadroFan.', [('Inicio', '/'), ('No encontrada', None)], err)
    err = err.replace('<meta name="robots" content="noindex,nofollow">', '').replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1)
    (WEB / '404.html').write_text(err, encoding='utf-8')
    patch_home(links_equipos, links_ocasiones)
    hoy = date.today().isoformat()
    urls = ['/'] + [p for p in paginas if p not in SIN_INDICE]
    (WEB / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'<url><loc>{S["url"]}{u}</loc><lastmod>{hoy}</lastmod></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
    if PROD:
        (WEB / 'robots.txt').write_text('# Buscadores y asistentes de IA bienvenidos (Google, Bing, ChatGPT: OAI-SearchBot, Perplexity, Claude)\n'
                                        f'User-agent: *\nAllow: /\n\nSitemap: {S["url"]}/sitemap.xml\n', encoding='utf-8')
    print(f"{'PRODUCCION' if PROD else 'VISTA PREVIA (noindex)'}: {len(paginas)} páginas + sitemap con {len(urls)} URLs")
    for p in paginas:
        print(' ', p)


def srcset_home(h):
    """Galería de la portada: las imágenes se ven a 130–310 px pero pesan 900 px.
    Genera variantes de 480 px en /assets/sm/ y un script que agrega srcset en el navegador
    (React vuelve a pintar la galería y borra los atributos puestos en el HTML)."""
    import re
    from PIL import Image
    sm = WEB / 'assets' / 'sm'
    sm.mkdir(exist_ok=True)
    h = re.sub(r' srcset="/assets/sm/[^"]+" sizes="[^"]+" data-cf-sm', '', h)
    nombres = {}
    for orig in sorted((WEB / 'assets').glob('*.webp')):
        if 'logo' in orig.name:
            continue
        ancho = Image.open(orig).width
        if ancho <= 560:
            continue
        dst = sm / orig.name
        if not dst.exists() or dst.stat().st_mtime < orig.stat().st_mtime:
            im = Image.open(orig)
            im.thumbnail((480, 10_000), Image.Resampling.LANCZOS)
            im.save(dst, 'WEBP', quality=74, method=6)
        nombres[orig.name] = ancho
    js = ('(()=>{const M=' + json.dumps(nombres, separators=(',', ':')) + ';'
          'const f=i=>{if(i.srcset||!i.src)return;const n=i.src.split("/assets/")[1];if(!n||!M[n])return;'
          'i.sizes="auto, 100vw";i.srcset="/assets/sm/"+n+" 480w, /assets/"+n+" "+M[n]+"w"};'
          'const r=e=>{if(e.tagName==="IMG")f(e);else if(e.querySelectorAll)e.querySelectorAll("img").forEach(f)};'
          'new MutationObserver(l=>l.forEach(m=>{if(m.type==="attributes")f(m.target);else m.addedNodes.forEach(r)}))'
          '.observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:["src"]});r(document)})();\n')
    (WEB / 'assets' / 'img-sm.js').write_text(js, encoding='utf-8')
    h = h.replace('<script src="/assets/img-sm.js"></script>\n', '').replace('<script src="/assets/eventos.js" defer></script>\n', '')
    return h.replace('<script defer src="/assets/catalog-assets.js">',
                     '<script src="/assets/img-sm.js"></script>\n<script src="/assets/eventos.js" defer></script>\n<script defer src="/assets/catalog-assets.js">', 1)


def patch_home(links_equipos, links_ocasiones):
    """Ajustes idempotentes a la portada (bundle): metadatos absolutos, robots y enlaces internos visibles."""
    import re
    f = WEB / 'clasico' / 'index.html'  # portada anterior (bundle); la portada 3D la arma build_home.py
    h = f.read_text(encoding='utf-8')
    h = re.sub(r'<!--cf-meta-->.*?<!--/cf-meta-->\n?', '', h, flags=re.S)
    h = re.sub(r'<!--cf-explora-->.*?<!--/cf-explora-->\n?', '', h, flags=re.S)
    h = h.replace('<meta name="robots" content="noindex,nofollow">\n', '')
    meta = ('<meta name="robots" content="noindex,nofollow">\n' +
            f'<link rel="canonical" href="{S["url"]}/">\n<meta property="og:url" content="{S["url"]}/">\n'
            f'<meta property="og:image" content="{S["url"]}{S["logo"]}">\n')
    h = h.replace('<meta name="theme-color"', '<!--cf-meta-->' + meta + '<!--/cf-meta-->\n<meta name="theme-color"', 1)
    grupos = [('Colecciones', [(a, b) for a, b in NAV[:5]]), ('Por equipo', links_equipos), ('Por ocasión', links_ocasiones),
              ('Ayuda', [('/regalos/buscador/', 'Buscador de regalos'), ('/como-funciona/', 'Cómo funciona'), ('/preguntas-frecuentes/', 'Preguntas frecuentes'), ('/envios-y-condiciones/', 'Envíos y condiciones')])]
    css = ('<style>.cf-explora{background:#0b1020;color:#aeb9d0;padding:28px 0 110px;font:14px/1.6 Inter,system-ui,sans-serif;border-top:1px solid #2a3657}'
           '.cf-explora .in{width:min(1180px,100% - 32px);margin:auto;display:grid;grid-template-columns:repeat(4,1fr);gap:18px}'
           '.cf-explora h2{color:#fff;font-size:14px;margin:0 0 6px}.cf-explora a{color:#dce6f5;text-decoration:none;display:block;padding:3px 0}'
           '.cf-explora a:hover{text-decoration:underline}@media(max-width:760px){.cf-explora .in{grid-template-columns:1fr 1fr}}</style>')
    bloque = ('<!--cf-explora-->' + css + '<nav class="cf-explora" aria-label="Explora CuadroFan"><div class="in">' + ''.join(
        f'<div><h2>{t}</h2>' + ''.join(f'<a href="{a}">{e(b)}</a>' for a, b in ls) + '</div>' for t, ls in grupos) +
        '</div></nav><!--/cf-explora-->\n')
    h = h.replace('<script defer src="/assets/catalog-assets.js">', bloque + '<script defer src="/assets/catalog-assets.js">', 1)
    h = srcset_home(h)
    h = h.replace('Las condiciones de ajustes se confirman al cotizar.', 'Puedes pedir hasta 2 ajustes sin costo antes de imprimir.')
    f.write_text(h, encoding='utf-8')


FAQ = [
    ('¿Dónde comprar un cuadro personalizado en Colombia?', f'En CuadroFan ilustramos tus fotos y enviamos desde {S["ciudad"]} a todo el país. El cuadro de 20 × 25 cm con marco blanco y vidrio, la hoja para colorear y los stickers cuestan {PRECIO} COP, más el envío. Se pide por WhatsApp al +57 302 357 1724.'),
    ('¿Pueden juntar personas de fotos diferentes?', 'Sí. Mándanos una foto clara de cada persona o mascota, aunque sean de días o años distintos, y las reunimos en una sola ilustración.'),
    ('¿Qué incluye mi CuadroFan?', 'Cuadro de 20 × 25 cm con marco blanco y vidrio, hoja para colorear y hoja de stickers del mismo diseño: 1 cuadro, 3 regalos.'),
    ('¿Cuánto cuesta?', f'{PRECIO} COP más el envío, que depende de tu ciudad y te confirmamos por WhatsApp antes de pagar.'),
    ('¿Cuánto se demora?', 'Lo producimos y despachamos en menos de 24 horas cuando tenemos tus fotos, tus datos completos y la propuesta aprobada. La entrega depende de la transportadora y de tu ciudad.'),
    ('¿Cómo pago?', 'Por WhatsApp con Nequi, Daviplata o transferencia bancaria, cuando apruebes tu propuesta.'),
    ('¿Desde dónde envían?', f'Desde {S["ciudad"]} a todo Colombia.'),
    ('¿Puedo ver el diseño antes de imprimir?', 'Sí. Te enviamos la propuesta por WhatsApp y puedes pedir hasta 2 ajustes sin costo.'),
    ('¿Y si llega roto?', 'Avísanos en las primeras 48 horas con fotos del cuadro y del empaque, y te enviamos uno nuevo sin costo.'),
    ('¿Qué fotos necesitan?', 'Fotos claras y bien iluminadas de cada persona o mascota, con la cara visible. Si quieres un equipo, una ocasión o una frase, cuéntanos.'),
    ('¿Qué pasa con mis fotos?', 'Las usamos solo para crear tu cuadro, no las publicamos sin tu permiso y las borramos 30 días después de la entrega.'),
    ('¿Hacen cuadros de cualquier equipo?', 'Sí, ilustramos al hincha con el equipo de su preferencia. Es una ilustración personalizada no oficial, sin afiliación con los clubes.'),
    ('¿Las imágenes de la web son fotos reales?', 'Los mockups son simulaciones digitales del cuadro terminado y las ilustraciones son ejemplos de estilo, no fotos de clientes.'),
]
FAQ_HTML = ('<section class="hero"><p class="kick">Ayuda</p><h1>Preguntas frecuentes</h1><p class="lead">Todo lo que necesitas saber antes de pedir tu CuadroFan.</p></section>'
            '<section class="blk faq">' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ) + '</section>'
            f'<p><a class="btn btn-wa" href="{WA_GENERAL}">¿Otra duda? Escríbenos</a></p>')
COMO_HTML = (hero('Cómo funciona', 'Cómo funciona CuadroFan',
                  'Convertimos tus fotos en una ilustración estilo película animada y te la entregamos enmarcada, con una hoja para colorear y stickers del mismo diseño.',
                  'Hola CuadroFan, quiero empezar mi cuadro.') + PASOS +
             '<section class="blk prose"><h2>Qué necesitamos de ti</h2><ul><li>Fotos claras de cada persona o mascota, con la cara visible.</li>'
             '<li>La historia: equipo, ocasión, lugar, ropa o accesorios especiales.</li><li>Una frase, si quieres que aparezca en el cuadro.</li>'
             '<li>Nombre, celular y dirección de quien recibe.</li></ul>'
             '<h2>Qué recibes</h2><ul><li>Cuadro de 20 × 25 cm con marco blanco y vidrio.</li><li>Hoja para colorear con tu misma ilustración.</li><li>Hoja de stickers del mismo diseño.</li></ul></section>')
ENVIOS_HTML = ('<section class="hero"><p class="kick">Condiciones</p><h1>Envíos y condiciones</h1><p class="lead">Reglas claras antes de pagar.</p></section>'
               '<section class="blk prose"><h2>Envíos</h2><ul><li>Enviamos desde Bogotá a todo Colombia. El costo depende de la ciudad y te lo confirmamos antes del pago.</li>'
               '<li>Producción y despacho: menos de 24 horas desde que tenemos tus fotos, tus datos completos y la propuesta aprobada.</li>'
               '<li>Entrega: según la transportadora y el destino. Te compartimos la guía de seguimiento.</li></ul>'
               '<h2>Tu diseño antes de imprimir</h2><ul><li>Te mostramos la ilustración por WhatsApp antes de producir.</li><li>Puedes pedir hasta 2 ajustes sin costo.</li><li>Solo imprimimos cuando la apruebas.</li></ul>'
               '<h2>Pagos</h2><p>Por WhatsApp con Nequi, Daviplata o transferencia bancaria, una vez apruebes la propuesta.</p>'
               '<h2>Si llega dañado</h2><p>Avísanos en las primeras 48 horas con fotos del cuadro y del empaque y te enviamos uno nuevo sin costo.</p>'
               '<h2>Tus fotos y datos</h2><ul><li>Usamos tus fotos solo para crear tu cuadro.</li><li>No publicamos tu cuadro ni tus fotos sin tu autorización.</li>'
               '<li>Borramos tus fotos 30 días después de la entrega; puedes pedir que las borremos antes por WhatsApp.</li></ul>'
               '<h2>Imágenes de la web</h2><p>Los mockups son simulaciones digitales del cuadro terminado. Las ilustraciones son ejemplos de estilo, no fotos de clientes reales.</p>'
               f'<h2>Fútbol y marcas</h2><p>{AVISO_FUTBOL} {RETIRO}</p></section>')
# Nombre legal, documento y correo los entrega el fundador (data/paginas.json → sitio.responsable y sitio.correo). Mientras falten, no se inventan.
QUIEN = f"{S['responsable']} · " if S.get('responsable') else ''
CORREO = f" o al correo {S['correo']}" if S.get('correo') else ''
PRIVACIDAD_HTML = ('<section class="hero"><p class="kick">Tus fotos son tuyas</p><h1>Fotos y privacidad</h1><p class="lead">Qué hacemos con lo que nos mandas, en palabras normales.</p></section>'
    f'<section class="blk prose"><h2>Quién responde</h2><p>{QUIEN}CuadroFan, {S["ciudad"]}, Colombia. Nos escribes por WhatsApp al +57 302 357 1724{CORREO}.</p>'
    '<h2>Lo que pasa en esta web</h2><p>Si pruebas una foto en el personalizador, solo se ve en tu pantalla: la web no la sube ni la guarda. Tu referencia y tus textos quedan en tu propio dispositivo y los puedes borrar ahí mismo.</p>'
    '<h2>Lo que nos mandas por WhatsApp</h2><ul><li><b>Fotos e historia:</b> para crear la ilustración de tu cuadro.</li><li><b>Nombre, celular y dirección:</b> para confirmar el pedido y entregárselo a la transportadora.</li><li><b>Pago:</b> lo haces desde Nequi, Daviplata o tu banco. No te pedimos claves ni códigos.</li></ul>'
    '<h2>Herramientas que usamos</h2><p>Ilustramos con ayuda de inteligencia artificial y otras herramientas digitales de terceros, que pueden procesar las fotos fuera de Colombia. Si prefieres que no usemos alguna foto así, dínoslo antes de empezar.</p>'
    '<h2>Niños y otras personas</h2><p>Manda fotos de menores solo si eres su mamá, su papá o su acudiente. Si en la foto sale alguien más, cuéntale antes.</p>'
    '<h2>Cuánto tiempo las guardamos</h2><p>Borramos tus fotos 30 días después de la entrega, o antes si nos lo pides.</p>'
    '<h2>Tus derechos</h2><p>Puedes conocer, actualizar, corregir y pedir que borremos tus datos, y retirar tu autorización, escribiéndonos por WhatsApp. No publicamos tus fotos ni tu cuadro sin tu permiso.</p></section>')
INFO = [
    ('/privacidad/', 'Fotos y privacidad | CuadroFan', 'Qué hace CuadroFan con tus fotos y datos: para qué los usa, cuánto los guarda, cuándo los borra y cómo pedir que los elimine.', 'Fotos y privacidad', PRIVACIDAD_HTML),
    ('/como-funciona/', 'Cómo funciona: de tus fotos a tu cuadro | CuadroFan',
     f'Así creamos tu cuadro personalizado: eliges, envías tus fotos, apruebas la propuesta y lo despachamos en menos de 24 h. {PRECIO}.', 'Cómo funciona', COMO_HTML),
    ('/preguntas-frecuentes/', 'Preguntas frecuentes | CuadroFan',
     'Precio, tiempos, envíos, pagos, ajustes y cuidado de tus fotos: respuestas claras antes de pedir tu cuadro personalizado.', 'Preguntas frecuentes', FAQ_HTML),
    ('/envios-y-condiciones/', 'Envíos y condiciones | CuadroFan',
     'Envíos desde Bogotá a todo Colombia, despacho en menos de 24 h, hasta 2 ajustes, reposición si llega dañado y privacidad de tus fotos.', 'Envíos y condiciones', ENVIOS_HTML),
]

if __name__ == '__main__':
    main()

"""Fútbol: portada de la categoría con buscador, colecciones, equipos, guías y fichas de hincha. Textos en data/futbol.json."""
import json, unicodedata
from pathlib import Path

F = json.loads((Path(__file__).resolve().parents[1] / 'data/futbol.json').read_text(encoding='utf-8'))
BASE = '/cuadros-personalizados-futbol/'
QUIEN = [('yo-mismo', 'Una persona'), ('pareja', 'Pareja'), ('papa', 'Papá o mamá con hijos'), ('hijos', 'Niños'), ('familia', 'Familia'), ('abuelos', 'Abuelos')]
AMB = [('colombia', 'Clubes de Colombia'), ('seleccion', 'Selección'), ('internacional', 'Clubes del mundo')]


def plano(t):
    return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()


def buscable(i, apodos):
    """Texto en el que busca el campo de fútbol: título, equipo, apodo, figuras y etiquetas."""
    return plano(' '.join([i['titulo'], i['equipo'] or '', apodos.get(i['equipo'], ''), *F['figuras'].get(i['id'], []),
                           *(v for g in i['etiquetas'].values() for v in g), 'mama' if 'papa' in i['etiquetas']['destinatario'] else '']))


def en_coleccion(i, c):
    if c.get('figuras'):
        return i['id'] in F['figuras']
    return i['id'] not in F['figuras'] and any(set(v) & set(i['etiquetas'][g]) for g, v in c['filtro'].items())


def lista_ld(B, items, nombre):
    """Lista de diseños para buscadores. Sin datos de oferta: no son productos oficiales ni van a Google Shopping."""
    return {'@type': 'ItemList', 'name': nombre, 'numberOfItems': len(items), 'itemListElement': [
        {'@type': 'ListItem', 'position': n + 1, 'name': i['titulo'], **({'url': f"{B.S['url']}/disenos/{i['slug']}/"} if i['id'] in F['disenos'] else {})}
        for n, i in enumerate(items)]}


def bloques(B, bl):
    return '<section class="blk prose">' + ''.join(f'<h2>{B.e(t)}</h2><ul>' + ''.join(f'<li>{B.e(p)}</li>' for p in ps) + '</ul>' for t, ps in bl) + '</section>'


def generar(B, paginas, links_ocasiones):
    x = B.e
    todos = [i for i in B.ITEMS if i['categoria'] == 'futbol']
    conf = {t['equipo']: t for t in B.CFG['equipos'] if any(i['equipo'] == t['equipo'] for i in todos)}
    apodos = {k: t['apodo'] for k, t in conf.items()}
    n = {k: sum(i['equipo'] == k for i in todos) for k in conf}
    l_eq = [(f"{BASE}{t['slug']}/", k) for k, t in sorted(conf.items(), key=lambda z: -n[z[0]])]
    cols = [(c, [i for i in todos if en_coleccion(i, c)]) for c in F['colecciones']]
    l_col = [(f"{BASE}{c['slug']}/", c['nav']) for c, _ in cols]
    l_guia = [(f"/guias/{g['slug']}/", g['nav']) for g in F['guias']]
    aviso = f'<p class="aviso">{B.AVISO_FUTBOL} <a href="/guias/como-trabajamos-el-futbol/">Cómo trabajamos los diseños de equipos</a>.</p>'

    # ---- portada de fútbol
    c = next(k for k in B.CFG['categorias'] if k['categoria'] == 'futbol')
    opt = lambda ps: ''.join(f'<option value="{x(v)}">{x(t)}</option>' for v, t in ps)
    op_eq = ''.join(f'<optgroup label="{x(t)}">' + ''.join(f'<option>{x(k)}</option>' for k in conf if next(i['ambito_futbol'] for i in todos if i['equipo'] == k) == a) + '</optgroup>' for a, t in AMB)
    lista_clubes = sorted({k for k, *_ in B.SEO['clubes']} | set(B.SEO['clubes_mundo']) | set(conf))
    dl = '<datalist id="fut-clubes">' + ''.join(f'<option value="{x(k)}">' for k in lista_clubes) + '</datalist>'
    cards = ''.join(B.tarjeta(i, k < 4).replace('<li class="card" ', f'<li class="card" data-buscar="{x(buscable(i, apodos))}" data-figuras="{"si" if i["id"] in F["figuras"] else ""}" ', 1) for k, i in enumerate(todos))
    cuerpo = B.hero('Fútbol · Colombia y el mundo', c['h1'], c['intro'], 'Hola CuadroFan, quiero un cuadro de hincha. Mi equipo es: ')
    cuerpo += (f'<section class="blk fut" id="buscar"><h2>Encuentra tu equipo</h2><form class="fut-f" id="fut-f" onsubmit="return false" role="search">'
               f'<label class="fut-q"><span>Equipo, apodo o escena</span><input type="search" id="fut-q" list="fut-clubes" autocomplete="off" placeholder="Millonarios, verdolaga, papá, gato…"></label>'
               f'<label><span>Equipo</span><select id="fut-e"><option value="">Todos</option>{op_eq}</select></label>'
               f'<label><span>¿Con quién?</span><select id="fut-w"><option value="">Cualquiera</option>{opt(QUIEN)}</select></label>'
               f'<label><span>¿Con mascota?</span><select id="fut-m"><option value="">Da igual</option><option value="perro">Con perro</option><option value="gato">Con gato</option></select></label>'
               f'<label><span>¿Dónde?</span><select id="fut-s"><option value="">Cualquiera</option><option value="estadio">En el estadio</option><option value="hogar">En casa</option></select></label>'
               f'<button type="button" class="btn btn-g" id="fut-r">Limpiar</button></form>{dl}</section>')
    cuerpo += (f'<section id="fut-res"><h2>Diseños de fútbol</h2>{aviso}<p class="count" id="fut-n" aria-live="polite">{len(todos)} diseños</p>'
               f'<ul class="grid" id="fut-g">{cards}</ul><p class="acts" id="fut-mas" hidden><button type="button" class="btn btn-g">Ver más diseños</button></p>'
               '<div class="vacio" id="fut-x" hidden><h3>Todavía no tenemos ese ejemplo</h3><p>No es un problema: lo ilustramos desde tus fotos y los colores de tu equipo.</p>'
               f'<a class="btn btn-wa" id="fut-xwa" href="{B.WA_GENERAL}">Pedirlo por WhatsApp</a></div></section>')
    portada = {}
    for k, its in cols:  # una foto distinta por colección
        portada[k['slug']] = next((i['id'] for i in its if i['id'] not in portada.values()), its[0]['id'])
    cuerpo += ('<section class="blk"><h2>Escoge por historia</h2><ul class="fut-col">' + ''.join(
        f'<li><a href="{BASE}{k["slug"]}/"><img src="{B.foto(portada[k["slug"]])[0]}" alt="" width="447" height="547" loading="lazy" decoding="async"><b>{x(k["nav"])}</b><span>{len(its)} diseños</span></a></li>'
        for k, its in cols) + '</ul></section>')
    sel = lambda i, t, ops: f'<label><span>{t}</span><select id="{i}">' + ''.join(f'<option>{x(o)}</option>' for o in ops) + '</select></label>'
    cuerpo += ('<section class="blk fut" id="armar"><h2>Arma tu escena</h2><p>Cuatro datos y te escribimos el mensaje. Las fotos las mandas en el chat.</p><form class="fut-f" id="fut-p" onsubmit="return false">'
               '<label><span>Tu equipo</span><input id="arm-e" list="fut-clubes" autocomplete="off" placeholder="El que sea, hasta el del barrio"></label>'
               + sel('arm-q', '¿Quiénes salen?', ['Yo', 'Mi pareja y yo', 'Papá o mamá con hijos', 'La familia', 'Mi mascota', 'Mi mascota y yo', 'Un amigo'])
               + sel('arm-s', '¿Dónde?', F['escenas']) + sel('arm-c', '¿Qué camiseta?', F['camisetas'])
               + f'</form><p class="fut-msg" id="arm-t" aria-live="polite"></p><div class="acts"><a class="btn btn-wa" id="arm-wa" href="{B.WA_GENERAL}">Mandarlo por WhatsApp</a></div></section>')
    for a, t in AMB:
        cuerpo += B.enlaces(t, [(h, f'{k} · {n[k]}') for h, k in l_eq if next(i['ambito_futbol'] for i in todos if i['equipo'] == k) == a]
                            + ([(BASE + 'todos-los-equipos/', '¿No está el tuyo? Mira todos')] if a == 'internacional' else []))
    cuerpo += B.PASOS + B.enlaces('Para leer en el entretiempo', l_guia) + B.enlaces('Regalos por ocasión', links_ocasiones)
    cuerpo += f'<script>window.CF_WA="{B.S["whatsapp"]}"</script><script src="/assets/futbol.js" defer></script>'
    B.escribir(BASE, B.layout(BASE, c['title'], c['description'], [('Inicio', '/'), ('Fútbol', None)], cuerpo, ld=[lista_ld(B, todos, 'Diseños de fútbol para hinchas')]), paginas)

    # ---- equipos
    for k, t in conf.items():
        items = [i for i in todos if i['equipo'] == k]
        color, historia, ideas = F['equipos'][k]
        path = f"{BASE}{t['slug']}/"
        cuerpo = B.hero(f"Hincha {t['apodo']} · {color}", f'Cuadros personalizados de {k}', historia, f'Hola CuadroFan, quiero un cuadro de hincha de {k}.')
        cuerpo = cuerpo.replace('href="/?idea=', f'href="/?equipo={B.quote(k)}&amp;idea=')
        cuerpo += aviso + f'<section><h2>{"Diseños" if len(items) > 1 else "Un diseño para empezar"}{" de " + x(k) if len(items) > 1 else ""}</h2>' + B.galeria(items, ['destinatario'] if len(items) > 3 else []) + '</section>'
        cuerpo += f'<section class="blk prose"><h2>Escenas para un hincha {x(t["apodo"])}</h2><ul>' + ''.join(f'<li>{x(s)}.</li>' for s in ideas) + f'</ul><p>También hacemos la versión solo con los colores ({x(color.lower())}), sin escudo. Pídela así por WhatsApp.</p></section>'
        cuerpo += B.enlaces('Escoge por historia', l_col) + B.enlaces('Otros equipos', [p for p in l_eq if p[1] != k][:10] + [(BASE + 'todos-los-equipos/', 'Todos los equipos')])
        B.escribir(path, B.layout(path, f'Cuadros de {k} personalizados | CuadroFan',
                                  f'Regalo para hincha {t["apodo"]}: ilustración personalizada con tus fotos. Cuadro 20 × 25 + dos hojas para colorear + stickers. {B.PRECIO}. No oficial.',
                                  [('Inicio', '/'), ('Fútbol', BASE), (k, None)], cuerpo, ld=[lista_ld(B, items, f'Diseños para hinchas de {k}')]), paginas)

    # ---- colecciones
    for c, items in cols:
        path = f"{BASE}{c['slug']}/"
        cuerpo = B.hero('Fútbol · ' + c['nav'], c['h1'], c['intro'], f"Hola CuadroFan, quiero un cuadro de fútbol ({c['nav'].lower()}). Mi equipo es: ") + aviso
        cuerpo += '<section><h2>Escenas de esta colección</h2>' + B.galeria(items, ['equipo']) + '</section>' + bloques(B, c['bloques']) + B.PASOS
        cuerpo += B.enlaces('Otras colecciones', [p for p in l_col if p[0] != path]) + B.enlaces('Por equipo', l_eq[:10] + [(BASE + 'todos-los-equipos/', 'Todos los equipos')])
        B.escribir(path, B.layout(path, c['title'], c['desc'], [('Inicio', '/'), ('Fútbol', BASE), (c['nav'], None)], cuerpo, ld=[lista_ld(B, items, c['h1'])]), paginas)

    # ---- guías
    for g in F['guias']:
        path = f"/guias/{g['slug']}/"
        cuerpo = (f'<section class="hero"><h1>{x(g["h1"])}</h1><p class="lead">{x(g["lead"])}</p></section><section class="blk prose">'
                  + ''.join(f'<h2>{x(t)}</h2>' + ''.join(f'<p>{x(p)}</p>' for p in ps) for t, ps in g['secs'])
                  + f'<p class="acts"><a class="btn btn-wa" href="{B.wa(g["cta"])}">Escríbenos por WhatsApp</a><a class="btn btn-g" href="{BASE}">Ver diseños de fútbol</a></p></section>')
        cuerpo += B.enlaces('Escoge por historia', l_col) + B.enlaces('Más guías', [p for p in l_guia if p[0] != path])
        B.escribir(path, B.layout(path, g['title'], g['desc'], [('Inicio', '/'), ('Fútbol', BASE), (g['nav'], None)], cuerpo,
                                  ld=[{'@type': 'Article', 'headline': g['h1'], 'description': g['desc'], 'inLanguage': 'es-CO', 'author': {'@id': B.S['url'] + '/#org'}, 'publisher': {'@id': B.S['url'] + '/#org'}}]), paginas)

    # ---- fichas de hincha (los diseños con figuras se quedan en catálogo, sin página propia)
    FF = json.loads((B.ROOT / 'data/fichas_futbol.json').read_text(encoding='utf-8'))
    for i in todos:
        t = F['disenos'].get(i['id'])
        if not t:
            continue
        path, eq = f"/disenos/{i['slug']}/", i['equipo']
        tags = {v for g in i['etiquetas'].values() for v in g}
        rel = sorted((k for k in todos if k['id'] != i['id'] and k['id'] in F['disenos']), key=lambda k: (k['equipo'] != eq, -len(tags & {v for g in k['etiquetas'].values() for v in g})))[:4]
        msg = f"Hola CuadroFan, quiero este diseño: {i['titulo']} (ref. {i['id']}). ¿Me ayudas a personalizarlo?"
        mis = [p for (p, (c, its)) in zip(l_col, cols) if i in its]
        cuerpo = (f'<section class="ficha"><img src="{B.foto(i["id"])[0]}" alt="Cuadro de hincha {x(i["titulo"])}: simulación digital con marco blanco" width="447" height="547" fetchpriority="high">'
                  f'<div><h1>{x(i["titulo"])}</h1><p class="ref">{x(eq or "Fútbol")}. Referencia {i["id"]}</p><p class="lead">{x(t)}</p>'
                  f'<p class="price"><strong>{B.PRECIO}</strong><span>Envío incluido a todo Colombia.</span></p>'
                  f'<div class="acts"><a class="btn btn-wa" href="{B.wa(msg)}">Pedir este diseño</a><a class="btn btn-g" href="/?diseno={i["id"]}#crear">Personalizar paso a paso</a></div></div></section>{B.CONFIANZA}<section class="blk"><h2>Qué recibes</h2>'
                  '<ul class="inc"><li>Cambiamos a los protagonistas por los tuyos, desde tus fotos.</li><li>Eliges camiseta, época y lugar, o la versión solo con colores.</li><li>Cuadro de 20 × 25 cm con marco blanco y vidrio, dos hojas para colorear y stickers.</li><li>Lo apruebas antes de imprimir, con hasta 2 ajustes.</li></ul>'
                  f'<p class="count">Imagen de ejemplo hecha con IA sobre una simulación del cuadro. No es foto de un pedido.</p>{aviso}</section>')
        cuerpo += B.MARCO
        fm = FF.get(i['id'])
        if fm:
            cuerpo += ('<div class="dos"><section class="blk prose"><h2>Qué se puede cambiar</h2><ul>' + ''.join(f'<li>{x(p)}</li>' for p in fm['cambia']) + f'</ul></section><section class="blk prose"><h2>La foto que necesitamos</h2><p>{x(fm["foto"])}</p>'
                       '<p><a href="/guias/fotos-para-un-cuadro-de-hincha/">Fotos para un cuadro de hincha</a></p></section></div><section class="blk prose">' + ''.join(f'<h2>{x(q)}</h2><p>{x(r)}</p>' for q, r in fm['preguntas']) + '</section>')
        if eq:
            cuerpo += B.enlaces(f'Más para hinchas de {eq}', [(f"{BASE}{conf[eq]['slug']}/", f'Todos los de {eq}')] + mis)
        elif mis:
            cuerpo += B.enlaces('Más escenas de fútbol', mis)
        cuerpo += '<section><h2>Parecidos a este</h2>' + B.galeria(rel) + '</section>' + B.PASOS
        d = f'{t[:105].rsplit(" ", 1)[0]}…'.replace('.…', '.') + f' Hazlo con tus fotos. {B.PRECIO}.'
        B.escribir(path, B.layout(path, fm['seo'] + (' | CuadroFan' if len(fm['seo']) <= 53 else '') if fm else (f"{i['titulo']}: cuadro de {eq}" if eq and eq.split()[-1].lower() not in i['titulo'].lower() and len(i['titulo'] + eq) < 42 else i['titulo'] + (': cuadro de hincha' if len(i['titulo']) < 34 else '')) + ' | CuadroFan', d,
                                  [('Inicio', '/'), ('Fútbol', BASE)] + ([(eq, f"{BASE}{conf[eq]['slug']}/")] if eq else []) + [(i['titulo'], None)], cuerpo), paginas)
    print(f'Fútbol: {len(todos)} diseños, {len(conf)} equipos, {len(cols)} colecciones, {len(F["disenos"])} fichas, {len(F["guias"])} guías')

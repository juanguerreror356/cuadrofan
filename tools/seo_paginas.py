"""Páginas de demanda (razas, situaciones, equipos) y fichas de producto. Las llama build_paginas.main().

Reglas para no caer en "páginas puerta" ni contenido masivo (políticas de spam de Google):
- cada página lleva texto propio en data/seo.json; si no hay texto, no hay página;
- si no existe un ejemplo de esa raza o equipo, la página lo dice;
- los clubes sin diseños van en una sola página, no en una por club.
Las fichas de fútbol no se generan y tampoco entran al feed: escudos y camisetas son marcas de terceros."""
import json
from html import escape as x
from xml.sax.saxutils import escape as xe

INCLUYE = 'Incluye cuadro de 20 × 25 cm con marco blanco y vidrio, dos hojas para colorear y hoja de stickers del mismo diseño.'


ENVIO_LD = {'@type': 'OfferShippingDetails', 'shippingRate': {'@type': 'MonetaryAmount', 'value': 0, 'currency': 'COP'}, 'shippingDestination': {'@type': 'DefinedRegion', 'addressCountry': 'CO'}}


def lista(titulo, puntos):
    return f'<section class="blk prose"><h2>{x(titulo)}</h2><ul>' + ''.join(f'<li>{x(p)}</li>' for p in puntos) + '</ul></section>'


def titulo_corto(t):
    for fin in (': cuadro personalizado con tus fotos | CuadroFan', ': cuadro personalizado | CuadroFan', ' | Cuadro personalizado', ' | CuadroFan'):
        if len(t + fin) <= 65:
            break
    return t + fin


def producto(B, i, texto, url):
    return {'@type': 'Product', '@id': url + '#producto', 'name': f"Cuadro personalizado: {i['titulo']}", 'description': f'{texto} {INCLUYE}',
            'image': [f"{B.S['url']}/assets/banco/thumbs/{i['id']}.webp", f"{B.S['url']}{B.foto(i['id'])[0]}"], 'sku': i['id'], 'brand': {'@type': 'Brand', 'name': 'CuadroFan'},
            'category': 'Cuadros personalizados', 'size': '20 × 25 cm',
            'offers': {'@type': 'Offer', 'url': url, 'price': B.CAT['precio_cop'], 'priceCurrency': 'COP', 'availability': 'https://schema.org/InStock', 'shippingDetails': ENVIO_LD,
                       'itemCondition': 'https://schema.org/NewCondition', 'areaServed': 'CO', 'seller': {'@id': B.S['url'] + '/#org'}}}


def lista_ld(B, items, nombre):
    con_ficha = [i for i in items if (B.SEO if hasattr(B, 'SEO') else {}).get('disenos', {}).get(i['id']) or i['id'] in B.FICHA_FUTBOL]
    return {'@type': 'ItemList', 'name': nombre, 'numberOfItems': len(con_ficha), 'itemListElement': [
        {'@type': 'ListItem', 'position': n + 1, 'name': i['titulo'], 'url': f"{B.S['url']}/disenos/{i['slug']}/"} for n, i in enumerate(con_ficha)]}


def generar(B, paginas):
    D = json.loads((B.ROOT / 'data/seo.json').read_text(encoding='utf-8'))
    por = {i['id']: i for i in B.ITEMS}
    S, feed = B.S, []
    mas = '/cuadros-personalizados-mascotas/'
    l_razas = [(f"{mas}{r['slug']}/", f"Cuadros de {r['plural']}") for r in D['razas']]
    l_sit = [(f"/{s['slug']}/", s['nav']) for s in D['situaciones']]

    for r in D['razas']:
        n, path = r['nombre'], f"{mas}{r['slug']}/"
        its = [por[k] for k in r['dis'] if k in por]
        titulo_g = f"Diseños para {r['plural']}" if r['propio'] else 'Mira el estilo con otros peludos'
        nota = '' if r['propio'] else (f'<p class="aviso">Todavía no tenemos publicado un ejemplo de {x(n)}. Estos diseños muestran el estilo: '
                                       'cambiamos al protagonista por el tuyo a partir de tus fotos.</p>')
        c = B.hero('Mascotas · Hecho con tus fotos', f"Cuadros personalizados de {r['plural']}", r['intro'], f'Hola CuadroFan, quiero un cuadro con mi {n}. Se llama: ')
        c += f'<div class="dos"><section class="blk prose"><h2>Qué lo hace ser él</h2><p>{x(r["clave"])}</p></section>' + lista('Qué fotos mandar', r['fotos']) + '</div><!--cf-par--><!--/cf-par-->'
        c += f'<section><h2>{x(titulo_g)}</h2>{nota}' + B.galeria(its) + '</section>'
        c += lista('Tres escenas para empezar', r['escenas']) + B.PASOS
        c += B.enlaces('Te puede ayudar', [('/guias/como-tomarle-una-buena-foto-a-tu-mascota/', 'Cómo tomarle una buena foto a tu mascota'), ('/guias/regalos-para-amantes-de-perros-y-gatos/', 'Regalos para amantes de perros y gatos')])
        c += B.enlaces('Otras razas', [p for p in l_razas if p[0] != path]) + B.enlaces('También te puede servir', l_sit)
        B.escribir(path, B.layout(path, next(t for t in (f"Cuadro personalizado de {n} con tus fotos | CuadroFan", f"Cuadro personalizado de {n} | CuadroFan") if len(t) <= 65),
                                  f"Tu {n} ilustrado desde tus fotos, solo o contigo. Cuadro 20 × 25 con marco blanco + dos hojas para colorear + stickers. {B.PRECIO}, envío incluido.",
                                  [('Inicio', '/'), ('Mascotas', mas), (n[0].upper() + n[1:], None)], c, ld=[lista_ld(B, its, f"Cuadros personalizados de {r['plural']}")]), paginas)

    for s in D['situaciones']:
        path, its = f"/{s['slug']}/", [por[k] for k in s['dis'] if k in por]
        c = B.hero(s['kick'], s['h1'], s['intro'], s['msg']) + '<!--cf-par--><!--/cf-par-->' + (B.JUNTA if s['slug'].startswith('juntar') else '') + ''.join(lista(t, p) for t, p in s['bloques'])
        c += '<section><h2>Ideas para empezar</h2>' + B.galeria(its) + '</section>' + B.PASOS + B.enlaces('También te puede servir', [p for p in l_sit if p[0] != path])
        B.escribir(path, B.layout(path, s['title'], s['description'], [('Inicio', '/'), (s['nav'], None)], c, ld=[lista_ld(B, its, s['h1'])]), paginas)

    # Un solo lugar para todos los clubes, tengan o no diseño publicado
    con_pag = {t['equipo']: t for t in B.CFG['equipos'] if sum(i['equipo'] == t['equipo'] for i in B.ITEMS) }
    def fila(eq, detalle):
        k = sum(i['equipo'] == eq for i in B.ITEMS)
        est = (f'<a href="/cuadros-personalizados-futbol/{con_pag[eq]["slug"]}/">Ver {k} diseño{"s" if k > 1 else ""}</a>' if eq in con_pag
               else 'Hay un diseño de ejemplo' if k == 1 else f'Hay {k} diseños de ejemplo' if k else 'Sin ejemplo todavía: lo creamos')
        return (f'<li><b>{x(eq)}</b><span>{x(detalle)}</span><span>{est}</span>'
                f'<a class="btn btn-g" href="{B.wa(f"Hola CuadroFan, quiero un cuadro de hincha de {eq}.")}">Pedirlo</a></li>')
    fp = '/cuadros-personalizados-futbol/'
    path = fp + 'todos-los-equipos/'
    c = B.hero('Fútbol · Todos los hinchas', '¿Tu equipo no aparece? Igual te ilustramos',
               'La lista no es un límite. Partimos de la foto del hincha y de los colores de su equipo, sea de la Liga, del ascenso, del barrio o del otro lado del mundo.',
               'Hola CuadroFan, quiero un cuadro de hincha. Mi equipo es: ')
    c += f'<p class="aviso">{B.AVISO_FUTBOL}</p>'
    c += '<section class="blk"><h2>Clubes de Colombia y la Selección</h2><ul class="clubes">' + ''.join(fila(a, f'Para {b}: {d}') for a, b, d in D['clubes']) + '</ul></section>'
    c += '<section class="blk"><h2>Clubes del mundo</h2><ul class="clubes">' + ''.join(fila(a, 'Para el que madruga a verlos desde Colombia') for a in D['clubes_mundo']) + '</ul></section>'
    c += lista('Qué contarnos del hincha', ['El equipo y cuál camiseta: la de este año o la del título que nunca superó.', 'Con quién va: solo, en pareja, con sus hijos o con el perro de pañoleta.',
                                            'Dónde lo ponemos: la tribuna, la sala de la casa o la tienda de la esquina.', 'También sirve para el equipo del colegio, de la empresa o de los domingos.']) + B.PASOS
    B.escribir(path, B.layout(path, 'Cuadros de fútbol de todos los equipos | CuadroFan',
                              f'Cuadro del hincha con sus fotos y los colores de su equipo: clubes de Colombia, del mundo o el de su barrio. No oficial. {B.PRECIO}, envío incluido.',
                              [('Inicio', '/'), ('Fútbol', fp), ('Todos los equipos', None)], c), paginas)

    # Fichas de producto (sin fútbol) + feed para Google Merchant Center
    fuera = set(D['fuera_del_feed'])
    FM = {k: v for c in ('mascotas', 'parejas', 'familia') for k, v in json.loads((B.ROOT / f'data/fichas_{c}.json').read_text(encoding='utf-8')).items()}   # textos largos por diseño; el que no tenga, sale con la ficha corta
    GG = json.loads((B.ROOT / 'data/guias.json').read_text(encoding='utf-8'))
    for i in B.ITEMS:
        t = D['disenos'].get(i['id'])
        if not t or i['categoria'] == 'futbol':
            continue
        path = f"/disenos/{i['slug']}/"
        url = S['url'] + path
        cat = next(k for k in B.CFG['categorias'] if k['categoria'] == i['categoria'])
        tags = {v for g in i['etiquetas'].values() for v in g}
        rel = sorted((k for k in B.ITEMS if k['id'] != i['id'] and k['id'] in D['disenos']),
                     key=lambda k: (-len(tags & {v for g in k['etiquetas'].values() for v in g}), k['categoria'] != i['categoria']))[:4]
        ideal = [B.ETQ[g][v] for g in ('destinatario', 'ocasion') for v in i['etiquetas'][g] if v in B.ETQ[g] and v != 'yo-mismo']
        msg = f"Hola CuadroFan, quiero este diseño: {i['titulo']} (ref. {i['id']}). ¿Me ayudas a personalizarlo?"
        import escenas
        cuarto = (f'<img src="{escenas.escena(i["id"], escenas.cuarto_de(escenas.CAT[i["id"]]))}" alt="{x(i["titulo"])}, a tamaño aproximado en un cuarto (montaje ilustrativo)" width="1000" height="1000" loading="lazy" decoding="async">'
                  if escenas.sirve(i['id']) else '')
        c = (f'<section class="ficha"><img src="{B.foto(i["id"])[0]}" alt="Cuadro personalizado {x(i["titulo"])}: simulación digital con marco blanco" width="447" height="547" fetchpriority="high">'
             f'<div><h1>{x(i["titulo"])}</h1><p class="ref">{x(cat["nav"])}. Referencia {i["id"]}</p><p class="lead">{x(t)}</p>'
             f'<p class="price"><strong>{B.PRECIO}</strong><span>Envío incluido a todo Colombia.</span></p>'
             f'<div class="acts"><a class="btn btn-wa" href="{B.wa(msg)}">Pedir este diseño</a><a class="btn btn-g" href="/?diseno={i["id"]}#crear">Personalizar paso a paso</a></div></div></section>{B.CONFIANZA}<section class="blk{" con-foto" if cuarto else ""}">{cuarto}<div><h2>Qué recibes</h2>'
             f'<ul class="inc"><li>Cambiamos a los protagonistas por los tuyos, desde tus fotos.</li><li>Cuadro de 20 × 25 cm con marco blanco y vidrio.</li><li>Dos hojas para colorear y stickers del mismo diseño.</li><li>Lo apruebas antes de imprimir, con hasta 2 ajustes.</li></ul>'
             + (f'<p class="count">Va bien para: {x(", ".join(ideal).lower())}.</p>' if ideal else '')
             + '<p class="count">Imagen de ejemplo hecha con IA sobre una simulación del cuadro. No es foto de un pedido.</p>' + (f'<p class="aviso">{B.AVISO_MARCAS}</p>' if i['id'] in B.MARCAS else '') + '</div></section>')
        c += f'<section class="blk prose"><h2>Cómo lo volvemos tuyo</h2><p>{x(D["detalle"][i["id"]])}</p><p>Mira también <a href="/como-funciona/">cómo funciona</a> y las <a href="/envios-y-condiciones/">condiciones de envío</a>.</p></section>'
        c += B.MARCO
        fm = FM.get(i['id'])
        if fm:
            c += '<div class="dos">' + lista('Qué se puede cambiar', fm['cambia']) + (f'<section class="blk prose"><h2>La foto que necesitamos</h2><p>{x(fm["foto"])}</p>'
                 + ('<p><a href="/guias/como-tomarle-una-buena-foto-a-tu-mascota/">Cómo tomarle una buena foto a tu mascota</a></p>' if i['categoria'] == 'mascotas' else '<p><a href="/guias/que-fotos-sirven-para-un-cuadro-de-pareja-o-familia/">Qué fotos sirven</a></p>') + '</section></div>')
            c += '<section class="blk prose"><h2>Preguntas sobre este diseño</h2>' + ''.join(f'<h3>{x(q)}</h3><p>{x(a)}</p>' for q, a in fm['preguntas']) + '</section>'
        c += '<section><h2>Parecidos a este</h2>' + B.galeria(rel) + '</section>' + B.PASOS
        B.escribir(path, B.layout(path, next(t2 for t2 in (fm['seo'] + ' | CuadroFan', fm['seo']) if len(t2) <= 65) if fm else titulo_corto(i['titulo']), f'{t[:112].rsplit(" ", 1)[0] if len(t) > 112 else t}… Hazlo con tus fotos. {B.PRECIO}.'.replace('.…', '.'),
                                  [('Inicio', '/'), (cat['nav'], f"/{cat['slug']}/"), (i['titulo'], None)], c,
                                  ld=[producto(B, i, t, url)]), paginas)
        if i['id'] not in fuera:
            feed.append(f"<item><g:id>{i['id']}</g:id><g:title>{xe('Cuadro personalizado con tus fotos: ' + i['titulo'])}</g:title><g:description>{xe(t + ' ' + INCLUYE)}</g:description>"
                        f"<g:link>{url}</g:link><g:image_link>{S['url']}/assets/banco/thumbs/{i['id']}.webp</g:image_link><g:availability>in_stock</g:availability>"
                        f"<g:price>{B.CAT['precio_cop']}.00 COP</g:price><g:shipping><g:country>CO</g:country><g:price>0 COP</g:price></g:shipping><g:condition>new</g:condition><g:brand>CuadroFan</g:brand><g:identifier_exists>no</g:identifier_exists>"
                        f"<g:product_type>{xe('Cuadros personalizados > ' + cat['nav'])}</g:product_type></item>")
    org = {'@id': S['url'] + '/#org'}
    for g in GG:
        path = f"/guias/{g['slug']}/"
        c = (f'<section class="hero"><h1>{x(g["h1"])}</h1><p class="lead">{x(g["lead"])}</p></section><section class="blk prose">'
             + ''.join(f'<h2>{x(t)}</h2>' + ''.join(f'<p>{x(p)}</p>' for p in ps) for t, ps in g['secs'])
             + f'<p class="acts"><a class="btn btn-wa" href="{B.wa(g["cta"])}">Escríbenos por WhatsApp</a><a class="btn btn-g" href="{g["ver"][0]}">{x(g["ver"][1])}</a></p></section>')
        c += '<section><h2>Diseños para mirar</h2>' + B.galeria([por[k] for k in (('H-picnic-monserrate', 'B-CF-070', 'B-CF-054', 'B-CF-052') if g.get('cat') else ('B-CF-013', 'B-CF-060', 'B-CF-112', 'B-CF-068'))]) + '</section>'
        c += B.enlaces('Más guías', [(f"/guias/{o['slug']}/", o['nav']) for o in GG if o is not g]) + ('' if g.get('cat') else B.enlaces('Por raza', l_razas)) + B.enlaces('También te puede servir', l_sit)
        B.escribir(path, B.layout(path, g['title'], g['desc'], [('Inicio', '/'), ('Parejas', '/cuadros-personalizados-parejas/') if g.get('cat') else ('Mascotas', mas), (g['nav'], None)], c,
                                  ld=[{'@type': 'Article', 'headline': g['h1'], 'description': g['desc'], 'inLanguage': 'es-CO', 'datePublished': g['fecha'], 'dateModified': g['fecha'], 'author': org, 'publisher': org}]), paginas)
    (B.WEB / 'productos.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>'
                                         f"<title>CuadroFan</title><link>{S['url']}/</link><description>Cuadros personalizados con tus fotos</description>\n" + '\n'.join(feed) + '\n</channel></rss>\n', encoding='utf-8')
    print(f"SEO: {len(D['razas'])} razas, {len(D['situaciones'])} situaciones, {len(D['disenos'])} fichas, feed con {len(feed)} productos")
    return l_razas, l_sit

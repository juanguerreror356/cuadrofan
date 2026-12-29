"""Secciones de contenido de la portada 3D (recuperadas de la portada clásica).

Todo se genera desde data/catalogo.json para que portada, filtros y páginas no se desincronicen:
colecciones (4 categorías), fútbol por equipo, ambientes, publicaciones y redes.
"""
import html, json
from urllib.parse import quote

e = html.escape

CATS = {
    'mascotas': ('Mascotas', 'Tu perro o tu gato como protagonista: viajes, aventuras y momentos que solo ustedes entienden.',
                 ['H-globo-golden', 'H-gato-velero', 'H-yorkie-bici']),
    'parejas': ('Parejas', 'Aniversarios, bodas, primeras citas y ese lugar que es solo de los dos.',
                ['H-pareja-brindis', 'H-picnic-monserrate', 'H-boda-playa']),
    'familia': ('Familia', 'Para mamá, papá, los abuelos o los hijos: grados, cumpleaños y logros de la casa.',
                ['H-papa-hijo-cumple', 'H-mama-grado', 'H-grado-familia']),
    'futbol': ('Fútbol', 'Tu hincha favorito en su estadio, con los colores de su equipo.',
               ['H-hincha-millos', 'H-hincha-nacional', 'H-papa-hija-santafe']),
}
PAGINA_CAT = {c: f'/cuadros-personalizados-{c}/' for c in CATS}

# colores de camiseta (no escudos: los escudos son marcas de los clubes)
COLORES = {
    'millonarios': ('#1d4fd8', '#ffffff'), 'atletico-nacional': ('#0b8a4a', '#ffffff'),
    'independiente-santa-fe': ('#d71920', '#ffffff'), 'america-de-cali': ('#c8102e', '#111111'),
    'junior-de-barranquilla': ('#d71920', '#1f3f99'), 'deportivo-cali': ('#0b8a4a', '#ffffff'),
    'deportes-tolima': ('#7a1328', '#f2c230'), 'atletico-bucaramanga': ('#f2c230', '#0b8a4a'),
    'seleccion-colombia': ('#f2c230', '#1f3f99'), 'fc-barcelona': ('#a50044', '#004d98'),
    'real-madrid': ('#ffffff', '#c9a14a'), 'bayern-munich': ('#dc052d', '#0066b2'),
    'manchester-united': ('#da291c', '#111111'), 'arsenal': ('#ef0107', '#ffffff'),
    'chelsea': ('#034694', '#ffffff'), 'inter-de-milan': ('#0068a8', '#111111'),
    'liverpool': ('#c8102e', '#00a398'), 'manchester-city': ('#6cabdd', '#ffffff'),
    'psg': ('#004170', '#da291c'),
}

FLECHA = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 19 19 5M5 5h14v14"/></svg>'


def _img(d, cls='', w=300, h=375, eager=False):
    lazy = '' if eager else 'loading="lazy" '
    return (f'<img class="{cls}" src="{e(d["art"])}" alt="{e(d["title"])}" width="{w}" height="{h}" '
            f'{lazy}decoding="async">')


def colecciones(cat):
    por_id = {d['id']: d for d in cat}
    tarjetas = []
    for c, (nombre, texto, ids) in CATS.items():
        n = sum(1 for d in cat if d['category'] == c)
        fotos = [por_id[i] for i in ids if i in por_id]
        fotos += [d for d in cat if d['category'] == c and d not in fotos][:3 - len(fotos)]
        collage = ''.join(_img(d, f'f{k}') for k, d in enumerate(fotos[:3]))
        tarjetas.append(
            f'<article class="cf-col cf-col-{c}"><button type="button" class="cf-col-fotos" data-cf-filtro="{c}" '
            f'aria-label="Ver los {n} diseños de {nombre}">{collage}</button>'
            f'<div class="cf-col-txt"><h3>{nombre} <span>{n} diseños</span></h3><p>{texto}</p>'
            f'<div class="cf-col-acc"><button type="button" class="cf-btn" data-cf-filtro="{c}">Ver diseños {FLECHA}</button>'
            f'<a href="{PAGINA_CAT[c]}">Colección {nombre.lower()} ↗</a></div></div></article>')
    return ('<section class="cf-colecciones section-pad" id="colecciones" aria-labelledby="cf-col-t">'
            '<div class="cf-head"><p class="eyebrow">CUATRO COLECCIONES</p><h2 id="cf-col-t">¿De quién es <em>la historia?</em></h2>'
            f'<p class="cf-lead">{len(cat)} diseños de referencia. Eliges uno, nos mandas tus fotos y lo hacemos con tu gente, tu mascota o tu equipo.</p></div>'
            f'<div class="cf-col-grid">{"".join(tarjetas)}</div></section>\n    ')


def futbol(cat, wa):
    fut = [d for d in cat if d['category'] == 'futbol']
    clubes = {}
    for d in fut:
        if d['club']:
            clubes.setdefault(d['club'], [d['clubName'], 0])[1] += 1
    chips = ''.join(
        f'<button type="button" class="cf-club" data-cf-filtro="futbol" data-cf-club="{s}" '
        f'style="--c1:{COLORES.get(s, ("#888", "#fff"))[0]};--c2:{COLORES.get(s, ("#888", "#fff"))[1]}">'
        f'<i aria-hidden="true"></i>{e(nm)} <span>{k}</span></button>'
        for s, (nm, k) in sorted(clubes.items(), key=lambda x: -x[1][1]))
    # muro: primero los clubes colombianos con más diseños, una pieza por club y luego el resto
    vistos, muro = set(), []
    for d in fut:
        if d['club'] not in vistos:
            vistos.add(d['club']); muro.append(d)
    muro += [d for d in fut if d not in muro]
    celdas = ''.join(
        f'<a class="cf-muro-i" href="/?diseno={e(d["id"])}" data-design-link="{e(d["id"])}">{_img(d, w=240, h=300)}'
        f'<span>{e(d["clubName"] or "Fútbol")}</span></a>' for d in muro[:18])
    msg = quote('Hola CuadroFan, quiero un cuadro de fútbol de mi equipo: ')
    return ('<section class="cf-futbol section-pad" id="futbol" aria-labelledby="cf-fut-t">'
            '<div class="cf-head"><p class="eyebrow">PASIÓN FUTBOLERA</p><h2 id="cf-fut-t">Para el hincha <em>de verdad.</em></h2>'
            f'<p class="cf-lead">{len(fut)} diseños de {len(clubes)} equipos. Toca tu equipo y te mostramos sus cuadros.</p></div>'
            f'<div class="cf-clubes" role="group" aria-label="Filtrar por equipo">{chips}</div>'
            f'<div class="cf-muro">{celdas}</div>'
            '<div class="cf-fut-pie"><div><strong>¿Tu equipo no está?</strong><span>Lo hacemos igual: cuéntanos cuál es y te cotizamos la ilustración.</span></div>'
            f'<a class="cf-btn cf-btn-wa" href="https://wa.me/{wa}?text={msg}" data-evento="whatsapp_click" target="_blank" rel="noopener">Pedir mi equipo por WhatsApp</a></div>'
            '<p class="cf-nota">Ilustraciones de referencia hechas por CuadroFan. No somos tienda oficial ni tenemos licencia de los clubes.</p></section>\n    ')


def ambientes():
    rooms = [('sala', 'En la sala'), ('dormitorio', 'Al lado de la cama'), ('escritorio', 'En el escritorio'), ('familia', 'En el rincón de la familia')]
    figs = ''.join(f'<figure><img src="/assets/ambiente-{r}.webp" alt="Cuadro CuadroFan {t.lower()} (montaje ilustrativo)" width="600" height="600" loading="lazy" decoding="async"><figcaption>{t}</figcaption></figure>' for r, t in rooms)
    return ('<section class="cf-ambientes section-pad" id="ambientes" aria-labelledby="cf-amb-t">'
            '<div class="cf-head"><p class="eyebrow">20 × 25 CM, PARA TENERLO CERCA</p><h2 id="cf-amb-t">Una historia que merece <em>su propio lugar.</em></h2>'
            '<p class="cf-lead">Pequeño para el escritorio o la mesa de noche; con presencia en una pared. Marco blanco con vidrio.</p></div>'
            f'<div class="cf-amb-grid">{figs}</div><p class="cf-nota">Montajes ilustrativos del producto, no fotografías de pedidos entregados.</p></section>\n    ')


def publicaciones(pubs, cat, redes):
    """Publicaciones de Mercado Libre agrupadas por colección (sin notas internas 'por verificar')."""
    por_id = {d['id']: d for d in cat}
    vistos, grupos = set(), {c: [] for c in CATS}
    for p in pubs:
        if p['url'] in vistos or 'verificar' in p['name'].lower() or p['category'] not in grupos:
            continue
        vistos.add(p['url']); grupos[p['category']].append(p)
    total = sum(len(v) for v in grupos.values())
    cols = []
    for c, ls in grupos.items():
        if not ls:
            continue
        nombre, _, ids = CATS[c]
        foto = por_id.get(ids[0])
        enlaces = ''.join(
            f'<li><a href="{e(p["url"])}" target="_blank" rel="noopener" data-evento="mercadolibre_click">'
            f'{e(p["name"])} <small>{e(p["id"])}</small></a></li>' for p in ls)
        cols.append(f'<article class="cf-pub">{_img(foto, w=120, h=150) if foto else ""}<div><h3>{nombre} <span>{len(ls)} en Mercado Libre</span></h3>'
                    f'<ul>{enlaces}</ul></div></article>')
    red = ''.join(f'<a class="cf-red" href="{e(u)}" target="_blank" rel="noopener">{"Instagram" if "instagram" in u else "TikTok" if "tiktok" in u else "Red social"} <span>@cuadrofan_oficial ↗</span></a>' for u in redes)
    return ('<section class="cf-pubs section-pad" id="publicaciones" aria-labelledby="cf-pub-t">'
            '<div class="cf-head"><p class="eyebrow">TAMBIÉN NOS ENCUENTRAS</p><h2 id="cf-pub-t">Mercado Libre <em>y redes.</em></h2>'
            f'<p class="cf-lead">¿Prefieres comprar por Mercado Libre? Tenemos {total} publicaciones; allá se confirman precio, variantes y envío. '
            'En Instagram y TikTok mostramos los cuadros y los procesos.</p></div>'
            f'<div class="cf-pub-grid">{"".join(cols)}</div><div class="cf-redes">{red}</div></section>\n    ')


CSS = '''
/* ---- secciones recuperadas de la portada clásica ---- */
.cf-head{display:grid;grid-template-columns:1.2fr 1fr;gap:12px 48px;align-items:end;margin-bottom:38px}
.cf-head .eyebrow{grid-column:1/-1;margin:0}
.cf-head h2{font-size:clamp(38px,5vw,74px);line-height:.95;letter-spacing:-.045em;margin:0}
.cf-head h2 em{font-style:normal;color:var(--gold)}
.cf-lead{color:var(--muted);font-size:15px;line-height:1.55;margin:0;max-width:440px}
.cf-nota{color:var(--muted);font-size:12px;margin:22px 0 0;opacity:.8}
.cf-btn{display:inline-flex;align-items:center;gap:10px;border:0;border-radius:99px;background:var(--gold);color:#111;font:inherit;font-weight:800;font-size:14px;padding:12px 20px;cursor:pointer}
.cf-btn svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:2}
.cf-btn-wa{background:#25d366;color:#08210f}
.cf-colecciones{background:var(--ink);color:var(--paper)}
.cf-col-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.cf-col{border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;background:#0e1524;display:flex;flex-direction:column}
.cf-col-fotos{position:relative;display:block;height:300px;border:0;padding:0;cursor:pointer;background:radial-gradient(90% 80% at 50% 30%,var(--tone,#24324d),#0e1524)}
.cf-col-mascotas{--tone:#6b4a2a}.cf-col-parejas{--tone:#6b2f3c}.cf-col-familia{--tone:#28506b}.cf-col-futbol{--tone:#1f5a3c}
.cf-col-fotos img{position:absolute;object-fit:cover;border:6px solid #fbf8f1;border-radius:3px;box-shadow:0 18px 40px rgba(0,0,0,.45);transition:transform .35s ease}
.cf-col-fotos .f0{width:52%;aspect-ratio:4/5;height:auto;left:24%;top:30px;z-index:2}
.cf-col-fotos .f1{width:36%;aspect-ratio:4/5;height:auto;left:6%;top:70px;transform:rotate(-8deg)}
.cf-col-fotos .f2{width:36%;aspect-ratio:4/5;height:auto;right:6%;top:70px;transform:rotate(8deg)}
.cf-col:hover .f0{transform:translateY(-6px)}.cf-col:hover .f1{transform:rotate(-11deg) translateX(-6px)}.cf-col:hover .f2{transform:rotate(11deg) translateX(6px)}
.cf-col-txt{padding:20px 20px 22px;display:flex;flex-direction:column;gap:10px;flex:1}
.cf-col-txt h3{margin:0;font-size:24px;letter-spacing:-.03em;display:flex;justify-content:space-between;align-items:baseline}
.cf-col-txt h3 span{font-size:12px;font-weight:600;color:var(--gold);letter-spacing:0}
.cf-col-txt p{margin:0;color:var(--muted);font-size:14px;line-height:1.5;flex:1}
.cf-col-acc{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:6px}
.cf-col-acc a{font-size:13px;color:var(--paper);opacity:.8}
.cf-futbol{background:linear-gradient(180deg,#0b1a14,#08120f);color:var(--paper)}
.cf-clubes{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:26px}
.cf-club{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--paper);border-radius:99px;padding:8px 14px;font:inherit;font-size:13px;font-weight:600;cursor:pointer}
.cf-club:hover{border-color:var(--gold)}
.cf-club i{width:14px;height:14px;border-radius:50%;background:linear-gradient(90deg,var(--c1) 50%,var(--c2) 50%);box-shadow:0 0 0 1px rgba(255,255,255,.35)}
.cf-club span{color:var(--muted);font-weight:500}
.cf-muro{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.cf-muro-i{position:relative;display:block;border-radius:12px;overflow:hidden;background:#13221c}
.cf-muro-i img{width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;display:block;transition:transform .3s}
.cf-muro-i:hover img{transform:scale(1.04)}
.cf-muro-i span{position:absolute;left:8px;bottom:8px;font-size:11px;font-weight:700;background:rgba(0,0,0,.65);padding:4px 8px;border-radius:99px}
.cf-fut-pie{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-top:26px;padding:20px 24px;border:1px solid rgba(37,211,102,.35);border-radius:var(--radius);background:rgba(37,211,102,.06)}
.cf-fut-pie div{display:flex;flex-direction:column;gap:4px}.cf-fut-pie span{color:var(--muted);font-size:14px}
.cf-ambientes{background:var(--paper);color:#111}
.cf-ambientes .cf-lead,.cf-ambientes .cf-nota{color:#5b5d66}
.cf-amb-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.cf-amb-grid figure{margin:0}.cf-amb-grid img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:16px;display:block}
.cf-amb-grid figcaption{font-size:13px;font-weight:600;margin-top:10px}
.cf-pubs{background:var(--ink);color:var(--paper);border-top:1px solid var(--line)}
.cf-pub-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.cf-pub{display:flex;gap:14px;align-items:flex-start;padding:16px;border:1px solid var(--line);border-radius:16px;background:#0e1524}
.cf-pub img{width:64px;height:80px;object-fit:cover;border-radius:6px;flex:none;border:3px solid #fbf8f1}
.cf-pub h3{margin:0 0 8px;font-size:18px;display:flex;flex-direction:column;gap:2px}.cf-pub h3 span{font-size:12px;font-weight:600;color:#ffe600}
.cf-pub ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
.cf-pub li a{font-size:13px;color:var(--paper);opacity:.85;line-height:1.35}.cf-pub li a:hover{opacity:1;text-decoration:underline}
.cf-pub small{display:block;font-size:11px;color:var(--muted)}
.cf-redes{display:flex;gap:12px;margin-top:22px;flex-wrap:wrap}
.cf-red{display:flex;flex-direction:column;gap:2px;padding:14px 20px;border-radius:14px;border:1px solid var(--line);font-weight:800}
.cf-red span{font-weight:500;font-size:13px;color:var(--muted)}
.collection .design-grid{grid-template-columns:repeat(4,1fr)}
.cf-mas{display:flex;justify-content:center;margin-top:28px}
.cf-mas[hidden]{display:none}
@media(max-width:1100px){.cf-col-grid{grid-template-columns:repeat(2,1fr)}.cf-muro{grid-template-columns:repeat(4,1fr)}.cf-pub-grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:760px){
 .cf-head{grid-template-columns:1fr;margin-bottom:26px}
 .cf-col-grid{grid-template-columns:1fr;gap:14px}
 .cf-col{flex-direction:row}.cf-col-fotos{height:auto;width:42%;flex:none;min-height:190px}
 .cf-col-fotos .f1,.cf-col-fotos .f2{display:none}.cf-col-fotos .f0{width:78%;left:11%;top:18px}
 .cf-col-txt{padding:14px}.cf-col-txt h3{font-size:20px;flex-direction:column;gap:2px}.cf-col-txt p{font-size:13px}
 .cf-col-acc a{display:none}.cf-btn{padding:10px 16px;font-size:13px}
 .cf-clubes{flex-wrap:nowrap;overflow-x:auto;margin-right:calc(var(--page)*-1);padding-bottom:6px;scrollbar-width:none}
 .cf-club{flex:none}
 .cf-muro{grid-template-columns:repeat(3,1fr);gap:8px}.cf-muro-i span{font-size:9px;padding:3px 6px}
 .cf-fut-pie{flex-direction:column;align-items:flex-start}
 .cf-amb-grid{grid-template-columns:1fr 1fr;gap:10px}
 .cf-pub-grid{grid-template-columns:1fr}
 .collection .design-grid{grid-template-columns:1fr 1fr}
}
'''

JS = '''// Portada: filtros desde colecciones/fútbol hacia la galería, y enlaces de diseño al estudio.
const $ = s => document.querySelector(s);
function filtrar(cat, club) {
  const tab = document.querySelector(`[data-category="${cat}"]`);
  if (tab) tab.click();
  const sel = $('#club-filter');
  if (sel) { sel.value = club || 'todos'; sel.dispatchEvent(new Event('change')); }
  $('#disenos')?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  window.cfTrack?.('filtro', {origen: 'portada', categoria: cat, equipo: club || ''});
}
document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-cf-filtro]');
  if (b) { ev.preventDefault(); filtrar(b.dataset.cfFiltro, b.dataset.cfClub); return; }
  const a = ev.target.closest('[data-design-link]');
  if (a) {
    const card = document.querySelector(`.design-preview[data-design="${a.dataset.designLink}"]`);
    if (card) { ev.preventDefault(); card.click(); }
  }
});
'''


def juntar(wa):
    """«La foto que nunca existió»: tres fotos sueltas al lado del cuadro que las junta."""
    from urllib.parse import quote
    f = lambda n, a, w, h: f'<img src="/assets/junta/{n}.webp" alt="{a}" width="{w}" height="{h}" loading="lazy" decoding="async">'
    msg = quote('Hola CuadroFan, quiero juntar en un cuadro a personas o mascotas que salen en fotos separadas.')
    return f'''<section class="cf-junta" id="juntar" aria-labelledby="cf-junta-t">
      <div class="cf-junta-txt"><h2 id="cf-junta-t">La foto que nunca existió</h2><p>El perro no se queda quieto. Tu mamá siempre toma la foto. Tu hermano vive lejos. Mándanos una foto de cada uno y los juntamos.</p>
        <div class="cf-junta-cta"><a class="cf-btn cf-btn-dark" href="https://wa.me/{wa}?text={msg}" data-evento="whatsapp_click" target="_blank" rel="noopener">Quiero juntar mis fotos</a><a class="cf-ver-todo" href="/juntar-fotos-en-un-cuadro/">Qué fotos sirven</a></div></div>
      <div class="cf-junta-arte"><div class="cf-junta-fotos">{f('persona', 'Foto de una mujer con gafas', 784, 484)}{f('perro', 'Foto de un perro salchicha', 386, 484)}{f('gato', 'Foto de un gato naranja', 386, 484)}<p>Tres fotos sueltas</p></div>
        <div class="cf-junta-cuadro">{f('cuadro', 'Ilustración de la misma mujer leyendo con su perro y su gato', 784, 980)}<p>Un solo cuadro</p></div></div>
      <small>Así quedan cuando juntamos tres fotos que nunca estuvieron en la misma.</small>
    </section>'''


def cuadro_real(wa, web):
    """«Así es de verdad»: solo fotos reales. Sale lo que exista en assets/real: original.webp, mano.webp y reverso.webp.
    Nada de montajes, IA ni 3D aquí. Cada foto con permiso de quien sale y sin escudos, marcas ni famosos."""
    from urllib.parse import quote
    from PIL import Image
    fotos = [('original', 'Foto que nos mandaron', 'La foto que nos mandaron'), ('mano', 'Cuadro CuadroFan terminado, sostenido en la mano', 'El cuadro terminado'),
             ('reverso', 'Reverso real del cuadro: marco blanco, tapa café, seguros metálicos y pata plegable', 'Por detrás')]
    hay = [(n, a, t, Image.open(web / f'assets/real/{n}.webp').size) for n, a, t in fotos if (web / f'assets/real/{n}.webp').exists()]
    if 'mano' not in {h[0] for h in hay}:   # todavía no hay foto del frente que se pueda mostrar: solo el marco, de cerca y por detrás
        det = [('esquina', 'Esquina real del marco blanco, con la moldura escalonada', 'La moldura, de cerca'), ('enmano', 'Reverso real del cuadro sostenido en la mano: tapa café, seguros metálicos y pata plegable', 'Por detrás')]
        if not all((web / f'assets/real/{n}.webp').exists() for n, *_ in det): return ''
        hay = [(n, a, t, Image.open(web / f'assets/real/{n}.webp').size) for n, a, t in det]; titulo = 'El marco, sin montaje'
        texto = 'Dos fotos reales de cuadros nuestros ya terminados. Marco blanco brillante con vidrio, tapa rígida, seguros metálicos y una pata plegable para ponerlo de pie.'
    else: titulo, texto = 'Así es de verdad', None
    par = {'original', 'mano'} <= {h[0] for h in hay}
    texto = texto or (('Esta es la foto que recibimos y este es el cuadro que entregamos.' if par else 'Este es uno de nuestros cuadros, tal como sale de nuestras manos.') + ' Marco blanco con vidrio, tapa rígida, seguros metálicos y una pata plegable para ponerlo de pie.')
    msg = quote('Hola CuadroFan, quiero un cuadro como el de las fotos reales.')
    figs = ''.join(f'<figure class="cf-real-{n}"><img src="/assets/real/{n}.webp" alt="{a}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption>{t}</figcaption></figure>' for n, a, t, (w, h) in hay)
    return f'''<section class="cf-real" id="de-verdad" aria-labelledby="cf-real-t">
      <div class="cf-real-txt"><h2 id="cf-real-t">{titulo}</h2><p>{texto}</p><a class="cf-btn cf-btn-dark" href="https://wa.me/{wa}?text={msg}" data-evento="whatsapp_click" data-origen="cuadro_real" target="_blank" rel="noopener">Quiero el mío</a></div>
      <div class="cf-real-fotos" data-n="{len(hay)}">{figs}</div>
    </section>'''


# ===================== Portada compacta v2 (21-dic): llamativa y corta =====================
COLOR_CAT = {'mascotas': '#ff8a1f', 'parejas': '#ff4d7d', 'familia': '#2fd3c8', 'futbol': '#2bd46b'}


def hero_categorias(cat):
    """Atajos visuales en el hero: 4 'stickers' con foto, uno por colección."""
    por_id = {d['id']: d for d in cat}
    out = []
    for c, (nombre, _, ids) in CATS.items():
        d = por_id.get(ids[0])
        n = sum(1 for x in cat if x['category'] == c)
        out.append(f'<button type="button" class="cf-sticker" data-cf-filtro="{c}" style="--cc:{COLOR_CAT[c]}">'
                   f'{_img(d, w=96, h=120, eager=True) if d else ""}<span><b>{nombre}</b><small>{n} diseños</small></span></button>')
    return '<div class="cf-stickers" role="group" aria-label="Elige una colección">' + ''.join(out) + '</div>'


def chips_equipos(cat):
    clubes = {}
    for d in cat:
        if d['category'] == 'futbol' and d['club']:
            clubes.setdefault(d['club'], [d['clubName'], 0])[1] += 1
    chips = ''.join(
        f'<button type="button" class="cf-club" data-cf-filtro="futbol" data-cf-club="{s}" data-noscroll '
        f'style="--c1:{COLORES.get(s, ("#888", "#fff"))[0]};--c2:{COLORES.get(s, ("#888", "#fff"))[1]}">'
        f'<i aria-hidden="true"></i>{e(nm)} <span>{k}</span></button>'
        for s, (nm, k) in sorted(clubes.items(), key=lambda x: -x[1][1]))
    return (f'<div class="cf-clubes" id="cf-clubes" hidden role="group" aria-label="Filtrar por equipo">'
            f'<button type="button" class="cf-club cf-club-todos" data-cf-filtro="futbol" data-noscroll>Todos los equipos</button>{chips}</div>'
            '<p class="cf-nota cf-nota-fut" hidden>Ilustraciones de referencia hechas por CuadroFan. No somos tienda oficial ni tenemos licencia de los clubes.</p>')


def pasos(wa):
    msg = quote('Hola CuadroFan, quiero mi cuadro personalizado. Te cuento mi idea: ')
    pasos_ = [('Elige un diseño', 'o cuéntanos tu idea.'), ('Manda tus fotos', 'por WhatsApp.'),
              ('Aprueba la propuesta', 'y paga por Nequi, Daviplata o transferencia. Tienes hasta 2 ajustes sin costo.'),
              ('Recibe tu cuadro', 'Sale en menos de 24 horas desde que está aprobado. El tiempo de viaje depende de tu ciudad.')]
    li = ''.join(f'<li><strong>{t}</strong><span>{s}</span></li>' for t, s in pasos_)
    return ('<section class="cf-pasos" id="crear" aria-labelledby="cf-pasos-t"><div class="cf-pasos-in">'
            '<h2 id="cf-pasos-t">Cómo se pide</h2>'
            f'<ol>{li}</ol><div class="cf-pasos-cta"><a class="cf-btn cf-btn-wa cf-btn-xl" href="https://wa.me/{wa}?text={msg}" '
            'data-evento="whatsapp_click" target="_blank" rel="noopener">Pedir por WhatsApp</a>'
            '<button type="button" class="cf-btn cf-btn-dark cf-btn-xl" data-open-studio>Personalizar mi cuadro</button>'
            '<small>Si llega dañado, avísanos en 48 horas con fotos y lo reponemos.</small></div></div></section>\n    ')


def ambientes_mini():
    from escenas import escena
    rooms = [('sala', 'Sala', 'H-boda-playa'), ('dormitorio', 'Mesa de noche', 'H-gato-velero'), ('escritorio', 'Escritorio', 'H-hincha-millos'), ('repisa', 'Repisa', 'H-mama-grado')]
    return ('<div class="cf-amb-mini" aria-label="Así se ve en casa (montajes ilustrativos)">' + ''.join(
        f'<figure><img src="{escena(d, r)}" alt="Cuadro CuadroFan en {t.lower()} (montaje ilustrativo)" width="1000" height="1000" loading="lazy" decoding="async"><figcaption>{t}</figcaption></figure>'
        for r, t, d in rooms) + '</div>')


def explora_compra(pubs, redes):
    """Columna del pie: una publicación de Mercado Libre por colección + redes."""
    vistas, ls = set(), []
    for p in pubs:
        if p['category'] in vistas or 'verificar' in p['name'].lower() or p['category'] not in CATS:
            continue
        vistas.add(p['category']); ls.append((p['url'], f'Mercado Libre · {CATS[p["category"]][0]}'))
    ls += [(u, 'Instagram' if 'instagram' in u else 'TikTok') for u in redes]
    return ('<div><h2>Compra y síguenos</h2>' + ''.join(
        f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' for u, t in ls) + '</div>')


JS2 = '''// Portada v2: atajos a la galería, chips de equipo visibles solo en Fútbol.
const $ = s => document.querySelector(s);
const clubes = $('#cf-clubes'), notaFut = $('.cf-nota-fut');
function syncClubes() {
  const fut = document.querySelector('[data-category="futbol"]')?.getAttribute('aria-pressed') === 'true';
  if (clubes) clubes.hidden = !fut; if (notaFut) notaFut.hidden = !fut;
  const actual = $('#club-filter')?.value || 'todos';
  document.querySelectorAll('.cf-club').forEach(b => b.setAttribute('aria-pressed', String((b.dataset.cfClub || 'todos') === actual)));
}
function filtrar(cat, club, scroll) {
  document.querySelector(`[data-category="${cat}"]`)?.click();
  const sel = $('#club-filter');
  if (sel) { sel.value = club || 'todos'; sel.dispatchEvent(new Event('change')); }
  syncClubes();
  if (scroll) $('#disenos')?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  window.cfTrack?.('filtro', {origen: 'portada', categoria: cat, equipo: club || ''});
}
document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-cf-filtro]');
  if (b) { ev.preventDefault(); filtrar(b.dataset.cfFiltro, b.dataset.cfClub, !b.hasAttribute('data-noscroll')); return; }
  if (ev.target.closest('[data-category]')) setTimeout(syncClubes, 0);
});
syncClubes();
'''

THEME = '''
/* ================= Tema CuadroFan v2: color, energía y menos scroll ================= */
@font-face{font-family:"Familjen Grotesk";src:url(/assets/fuentes/familjen-latin.woff2) format("woff2");font-weight:200 900;font-display:swap}
:root{--cf-morado:#5b2bd1;--cf-naranja:#ff8a1f;--cf-turquesa:#2fd3c8;--cf-amarillo:#ffd149;--cf-rojo:#f0442f;--cf-crema:#fff7ea}
h1,h2,.cf-sticker b,.cf-pasos li strong,.category-tabs button{font-family:"Familjen Grotesk",Manrope,system-ui,sans-serif}
h1,h2{letter-spacing:-.035em!important;font-weight:800!important}
.hero{background:radial-gradient(60% 70% at 78% 40%,rgba(91,43,209,.55),transparent 70%),radial-gradient(40% 50% at 10% 95%,rgba(255,138,31,.30),transparent 70%),var(--ink)!important;height:auto!important;min-height:0!important;max-height:none!important;padding-top:44px!important;padding-bottom:118px!important}
.hero h1{font-size:clamp(44px,5.2vw,82px)!important;line-height:.98!important;max-width:11ch}
.cf-stickers,.cf-sticker{pointer-events:auto}
.hero-price{margin-top:14px!important}
.transformation-copy p,.transformation-copy small{color:#ece6ff!important;font-size:15px!important;line-height:1.55}
.transformation-copy small{font-size:12px!important;opacity:.8}
.transformation-tabs button{color:#fff!important;border-color:#ffffff66!important;font-size:12px!important;font-weight:700;padding:10px 16px!important}
.transformation .eyebrow{color:var(--cf-amarillo)!important}
.comparison-wrap>p{color:#ece6ff!important}
.hero h1 em{background:linear-gradient(90deg,var(--cf-amarillo),var(--cf-naranja));-webkit-background-clip:text;background-clip:text;color:transparent!important;font-style:normal}
.hero .eyebrow{color:var(--cf-turquesa)!important}
.cf-stickers{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:22px 0 6px;max-width:620px}
.cf-sticker{display:flex;flex-direction:column;align-items:center;gap:6px;border:0;background:var(--cf-crema);color:#141414;border-radius:16px;padding:8px 8px 10px;cursor:pointer;box-shadow:0 4px 0 var(--cc),0 14px 28px rgba(0,0,0,.35);transition:transform .2s}
.cf-sticker:nth-child(odd){transform:rotate(-2.5deg)}.cf-sticker:nth-child(even){transform:rotate(2deg)}
.cf-sticker:hover{transform:rotate(0) translateY(-4px) scale(1.04)}
.cf-sticker img{width:100%;aspect-ratio:4/5;height:auto;object-fit:cover;border-radius:10px}
.cf-sticker span{display:flex;flex-direction:column;align-items:center;line-height:1.1}
.cf-sticker b{font-size:13px;font-weight:800}.cf-sticker small{font-size:11px;color:#6b6460}
.hero-description{margin-bottom:6px!important}
.hero-index{display:none!important}
/* galería */
.collection{background:var(--cf-crema)!important;padding-top:64px!important;padding-bottom:56px!important}
.collection .section-heading{margin-bottom:18px!important}
.collection h2{font-size:clamp(34px,4.4vw,64px)!important}
.collection h2 em{color:var(--cf-morado)!important;font-style:normal}
.category-tabs{gap:8px!important;flex-wrap:wrap}
.category-tabs button{border:2px solid #141414!important;border-radius:99px!important;padding:10px 18px!important;font-size:13px!important;font-weight:800!important;background:#fff!important;color:#141414!important;box-shadow:0 3px 0 #141414;transition:transform .15s}
.category-tabs button:hover{transform:translateY(-2px)}
.category-tabs button[aria-pressed="true"]{background:#141414!important;color:#fff!important}
.category-tabs button[data-category="mascotas"][aria-pressed="true"]{background:var(--cf-naranja)!important;color:#141414!important}
.category-tabs button[data-category="parejas"][aria-pressed="true"]{background:#ff4d7d!important;color:#141414!important}
.category-tabs button[data-category="familia"][aria-pressed="true"]{background:var(--cf-turquesa)!important;color:#141414!important}
.category-tabs button[data-category="futbol"][aria-pressed="true"]{background:#2bd46b!important;color:#141414!important}
.category-tabs button span{opacity:.7}
.cf-clubes{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 4px}
.cf-clubes[hidden],.cf-nota[hidden]{display:none}
.cf-club{display:inline-flex;align-items:center;gap:7px;border:1.5px solid #14141433;background:#fff;color:#141414;border-radius:99px;padding:6px 12px;font:inherit;font-size:12px;font-weight:700;cursor:pointer}
.cf-club[aria-pressed="true"]{border-color:#141414;background:#141414;color:#fff}
.cf-club i{width:13px;height:13px;border-radius:50%;background:linear-gradient(90deg,var(--c1) 50%,var(--c2) 50%);box-shadow:0 0 0 1px #0003}
.cf-club span{opacity:.6;font-weight:600}
.cf-nota{color:#6b6460;font-size:12px;margin:8px 0 0}
.design-grid{grid-template-columns:repeat(4,1fr)!important;gap:18px!important}
.design-card .design-picture{border-radius:14px!important;background:#fff!important;padding:8px!important;box-shadow:0 10px 26px rgba(20,20,20,.12);transition:transform .25s}
.design-card:nth-child(4n+1) .design-picture{transform:rotate(-1.2deg)}.design-card:nth-child(4n+3) .design-picture{transform:rotate(1.2deg)}
.design-card:hover .design-picture{transform:rotate(0) translateY(-6px)}
.design-card img{border-radius:8px}
.design-meta h3{font-size:14px!important}.design-meta p{display:none}
.catalog-footer{margin-top:22px!important}
.cf-btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;border:0;border-radius:99px;background:var(--cf-amarillo);color:#141414;font:inherit;font-weight:800;font-size:14px;padding:12px 22px;cursor:pointer;box-shadow:0 4px 0 #141414;text-decoration:none}
.cf-btn:hover{transform:translateY(-2px)}
.cf-btn-wa{background:#25d366;color:#06240f}.cf-btn-dark{background:#141414;color:#fff;box-shadow:0 4px 0 #00000055}
.cf-btn-xl{font-size:16px;padding:16px 28px}
#catalog-next:disabled{display:none}
/* transformación */
.transformation{background:linear-gradient(135deg,#3a1a8f,var(--cf-morado) 55%,#7b3fe4)!important;padding-top:64px!important;padding-bottom:64px!important;min-height:0!important}
.transformation h2{font-size:clamp(34px,4.2vw,60px)!important}
.transformation h2 em{color:var(--cf-amarillo)!important;font-style:normal}
.transformation-tabs button[aria-pressed="true"]{background:var(--cf-amarillo)!important;color:#141414!important}
.comparison{border:10px solid #fff!important;border-radius:6px!important;box-shadow:0 30px 60px rgba(0,0,0,.4);transform:rotate(1.5deg)}
.comparison-label{font-family:"Familjen Grotesk",sans-serif;font-weight:800;background:var(--cf-crema)!important;color:#3a1a8f!important;border-radius:10px!important;transform:rotate(-3deg)}
/* kit */
.kit{background:var(--cf-amarillo)!important;color:#141414!important;padding-top:64px!important;padding-bottom:64px!important}
.kit h2,.kit h2 em,.kit .eyebrow,.kit-includes strong,.kit-price strong{color:#141414!important}
.kit h2 em{color:var(--cf-morado)!important;font-style:normal}
.kit-includes span,.kit-price span,.kit-detail-link{color:#3d3720!important}
.kit-includes b{color:var(--cf-morado)!important}
.kit .button{background:#141414!important;color:#fff!important}
.kit-stamp{background:var(--cf-morado)!important;color:#fff!important}
.cf-amb-mini{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:18px}
.cf-amb-mini figure{margin:0}.cf-amb-mini img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:10px;border:3px solid #141414;display:block}
.cf-amb-mini figcaption{font-size:11px;font-weight:700;margin-top:4px;color:#3d3720}
/* pasos */
.cf-pasos{background:var(--ink);color:#fff;padding:64px var(--page)}
.cf-pasos-in{display:grid;grid-template-columns:1fr 1.6fr;gap:20px 48px;align-items:center}
.cf-pasos h2{font-size:clamp(32px,3.8vw,56px);margin:0;line-height:1}.cf-pasos h2 em{color:var(--cf-turquesa);font-style:normal}
.cf-pasos ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.cf-pasos li{background:#141b2e;border:1px solid #ffffff1f;border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:6px}
.cf-pasos li b{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:var(--cf-amarillo);color:#141414;font-family:"Familjen Grotesk";font-weight:800}
.cf-pasos li:nth-child(2) b{background:var(--cf-turquesa)}.cf-pasos li:nth-child(3) b{background:var(--cf-naranja)}
.cf-pasos li strong{font-size:15px}.cf-pasos li span{font-size:13px;color:#aeb9d0}
.cf-pasos-cta{grid-column:1/-1;display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin-top:8px}
.cf-pasos-cta small{color:#aeb9d0;font-size:13px}
.faq{padding-top:56px!important;padding-bottom:56px!important}
@media(max-width:760px){
 .hero h1{font-size:40px!important}
 .hero{padding-top:28px!important;padding-bottom:96px!important}
 .cf-stickers{gap:8px;margin-top:16px}.cf-sticker{padding:5px 5px 7px;border-radius:12px}.cf-sticker b{font-size:10px}.cf-sticker small{display:none}
 .collection{padding-top:40px!important;padding-bottom:36px!important}
 .category-tabs{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:calc(var(--page)*-1);padding:2px 2px 6px}
 .category-tabs button{flex:none;padding:8px 14px!important;font-size:12px!important}
 .cf-clubes{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:calc(var(--page)*-1)}.cf-club{flex:none}
 .design-grid{display:flex!important;overflow-x:auto;scroll-snap-type:x mandatory;gap:12px!important;margin-right:calc(var(--page)*-1);padding:6px 18px 10px 2px;scrollbar-width:none}
 .design-grid .design-card{flex:0 0 68%;scroll-snap-align:start}
 .design-card .design-picture{transform:none!important}
 .catalog-footer{flex-direction:column;align-items:stretch!important;gap:10px}
 .transformation,.kit,.cf-pasos{padding-top:44px!important;padding-bottom:44px!important}
 .cf-pasos-in{grid-template-columns:1fr}.cf-pasos ol{grid-template-columns:1fr;gap:8px}
 .cf-pasos li{flex-direction:row;align-items:center;gap:12px;padding:12px}.cf-pasos li span{display:none}
 .cf-pasos-cta .cf-btn{width:100%}
 .cf-amb-mini{grid-template-columns:repeat(4,1fr);gap:6px}.cf-amb-mini figcaption{display:none}
 .cf-mas{flex-wrap:wrap;justify-content:center;gap:8px!important}.cf-mas #catalog-next{flex:1 1 100%}.cf-mas #catalog-page{font-size:12px}
 .kit h2{font-size:38px!important}.transformation h2,.collection h2,.cf-pasos h2{font-size:36px!important}
}
'''

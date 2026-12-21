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

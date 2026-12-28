#!/usr/bin/env python3
"""Mercado Libre: fotos, copia de seguridad y cambios de título y descripción.

  fotos            (archivo) arma 3 fotos de 1200 × 1200 por publicación (portada limpia, en la casa, kit completo)
  leer             guarda una copia completa de la tienda antes de tocar nada
  plan             muestra qué cambiaría; no cambia nada
  medir            solo lee: calidad, qué falta, diagnóstico de fotos y costo de envío
  aplicar ID... [--dias N]  título, ficha, descripción y días de elaboración (o «todas»); no toca fotos, precio ni cantidad
  pausar ID...   y   activar ID...
  volver ID        deja una publicación como estaba en la copia

El permiso va en Network secrets del entorno (host api.mercadolibre.com, header Authorization); aquí nunca se escribe.
Las carpetas de trabajo quedan en revision_privada/mercado_libre, que no va a git."""
import json, os, re, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
R = Path(__file__).resolve().parent.parent; O = R / 'revision_privada/mercado_libre'; API = os.environ.get('ML_API', 'https://api.mercadolibre.com')
# publicación: diseño de portada, segundo diseño, kit. None = falta una foto sin escudos ni marcas
FOTOS = {'MCO4446603566': ('B-CF-060', 'H-globo-golden', 'globo-golden'), 'MCO2247957595': ('B-CF-116', 'B-CF-013', 'globo-golden'), 'MCO2247979253': ('B-CF-110', 'B-CF-038', 'globo-golden'),
 'MCO2247954169': ('H-globo-golden', 'B-CF-077', 'globo-golden'), 'MCO2248004581': ('B-CF-051', 'B-CF-038', 'globo-golden'), 'MCO2185348375': ('B-CF-112', 'B-CF-053', 'globo-golden'),
 'MCO2247980823': ('H-picnic-monserrate', 'B-CF-012', 'picnic-monserrate'), 'MCO2247981513': ('B-CF-053', 'H-noche-gamer-pareja', 'picnic-monserrate'), 'MCO4446225768': ('H-pareja-brindis', 'B-CF-018', 'picnic-monserrate'),
 'MCO4643384998': ('B-CF-052', 'B-CF-122', 'picnic-monserrate'), 'MCO4449575840': ('B-CF-065', 'B-CF-114', 'picnic-monserrate'),
 'MCO4449824586': None, 'MCO2209154071': None, 'MCO2207701073': None, 'MCO2207694679': None, 'MCO4496492868': None}


def fotos():
    import escenas
    arte = lambda d: Image.open(R / 'web_preview' / escenas.CAT[d]['art'].lstrip('/')).convert('RGB')
    def lienzo(L):      # piezas sobre blanco con sombra suave, sin letreros ni logos: lo pide Mercado Libre
        im = Image.new('RGB', (1200, 1200), 'white'); s = Image.new('L', im.size, 0)
        for p, x, y in L: s.paste(90, (x + 6, y + 14, x + p.width + 6, y + p.height + 14))
        im.paste((70, 66, 60), (0, 0), s.filter(ImageFilter.GaussianBlur(16)))
        for p, x, y in L: im.paste(p, (x, y))
        return im
    for i, v in FOTOS.items():
        if not v: continue
        d = O / 'fotos' / i; d.mkdir(parents=True, exist_ok=True); a, b, k = v
        m = escenas.marco(arte(a), 900, (255, 255, 255)); lienzo([(m, (1200 - m.width) // 2, (1200 - m.height) // 2)]).save(d / '1.jpg', quality=92)
        m = escenas.marco(arte(b), 900, (255, 255, 255)); lienzo([(m, (1200 - m.width) // 2, (1200 - m.height) // 2)]).save(d / '3.jpg', quality=92)
        q = next((p for p in (R / 'web_preview/assets/escenas').glob(f'*-{a}.webp') if not p.name.startswith('portada')), None)
        if q: Image.open(q).convert('RGB').resize((1200, 1200), Image.LANCZOS).save(d / '2.jpg', quality=92)
        m = escenas.marco(arte('H-' + k), 640, (255, 255, 255)); h = [Image.open(R / f'web_preview/assets/images-kit-art-{k}-{n}.webp').convert('RGB').resize((400, 400), Image.LANCZOS) for n in ('stickers', 'colorear')]
        lienzo([(m, 40, (1200 - m.height) // 2), (h[0], 740, 170), (h[1], 740, 630)]).save(d / '4.jpg', quality=92)
        print(i, sorted(p.name for p in d.glob('*.jpg')))


def pide(ruta, metodo='GET', datos=None, archivo=None):
    c, h = None, {'Accept': 'application/json'}
    if archivo: b = uuid.uuid4().hex; c = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{archivo.name}"\r\nContent-Type: image/jpeg\r\n\r\n').encode() + archivo.read_bytes() + f'\r\n--{b}--\r\n'.encode(); h['Content-Type'] = f'multipart/form-data; boundary={b}'
    elif datos is not None: c = json.dumps(datos, ensure_ascii=False).encode(); h['Content-Type'] = 'application/json'
    try: return json.load(urllib.request.urlopen(urllib.request.Request(API + ruta, data=c, method=metodo, headers=h), timeout=60))
    except urllib.error.HTTPError as e: raise SystemExit(f'{metodo} {ruta}: {e.code} {e.read().decode()[:400]}')


def leer():
    yo = pide('/users/me')['id']; ids, off = [], 0
    while True:
        r = pide(f'/users/{yo}/items/search?limit=50&offset={off}'); ids += r['results']; off += 50
        if off >= r['paging']['total']: break
    d = O / 'copias' / time.strftime('%Y%m%d_%H%M%S'); d.mkdir(parents=True, exist_ok=True)
    for i in ids:
        x = pide(f'/items/{i}')
        try: x['_descripcion'] = pide(f'/items/{i}/description').get('plain_text', '')
        except SystemExit: x['_descripcion'] = ''
        (d / f'{i}.json').write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding='utf-8')
        print(i, x['status'], x.get('sold_quantity'), 'ventas', x['price'], len(x.get('pictures', [])), 'fotos |', x['title'])
    print(len(ids), 'publicaciones guardadas en', d.name)


def copia(k=-1):      # -1: la última lectura; 0: la primera, que es como estaba la tienda
    c = sorted((O / 'copias').glob('*'))
    if not c: raise SystemExit('Primero corre: leer')
    return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in c[k].glob('*.json')}


# Título (sin «Blanco»: Mercado Libre agrega el color al final), tema, modelo y primera frase, según la foto que ya tiene cada publicación.
# Mercado Libre agrupa como variantes las que comparten título: los grupos de mascota (4), pareja (2) y fútbol (4) conservan un solo título, tema y modelo.
G_MASCOTA, G_PAREJA = ('Cuadro Personalizado De Mascota Con Fotos 20x25 Cm', 'Mascota', 'Retrato Mascota'), ('Cuadro Personalizado Para Parejas Con Fotos 20x25 Cm', 'Pareja', 'Retrato Pareja')
G_FUTBOL = ('Cuadro Personalizado De Fútbol Con Tus Fotos 20x25 Cm', 'Fútbol', 'Retrato Fútbol')
NUEVO = {
 'MCO2247957595': (*G_MASCOTA, 'Uno hace el gol y el otro se lleva el balón. Tu hijo y su perro, por fin en el mismo equipo.'),
 'MCO2248004581': (*G_MASCOTA, 'Mamá no quería perro. Hoy él duerme en toda la cama y ella en la orillita. Aquí los pusimos a bailar.'),
 'MCO2247979253': (*G_MASCOTA, 'En la casa le tiene miedo a la licuadora. En el cuadro cruza la nieve contigo como si nada.'),
 'MCO2247954169': (*G_MASCOTA, 'Dices «vamos» y ya te está esperando en la puerta. Ese paseo con tu mascota, en un cuadro hecho con sus fotos.'),
 'MCO4446603566': ('Retrato Ilustrado Personalizado De Perro 20x25 Cm', 'Mascota', 'Retrato Perro', 'Tú y tu perro corriendo juntos, con sus manchas, sus orejas y su cara de siempre.'),
 'MCO2185348375': ('Retrato Personalizado Tú Y Tu Mascota 20x25 Cm', 'Mascota', 'Tú Y Tu Mascota', '¿Quién saca a pasear a quién? Cuéntanos esa historia de tu mascota y la volvemos un cuadro.'),
 'MCO2247888551': ('Cuadro De Perro Personalizado Para Regalo 20x25 Cm', 'Mascota', 'Paseo Con Tu Perro', 'Para quien tiene más fotos del perro que de la familia. Dibujamos a los dos caminando por la ciudad que escojas.'),
 'MCO2247981513': ('Cuadro Personalizado Pareja Con Mascota 20x25 Cm', 'Pareja', 'Pareja Con Mascota', 'Uno parpadea, el otro sale cortado y el perro mira para otro lado. Aquí por fin salen bien los tres.'),
 'MCO2247980823': ('Cuadro Personalizado Pareja Hinchas Fútbol 20x25 Cm', 'Pareja', 'Pareja De Hinchas', 'Cada uno con su color, pero en el mismo cuadro. Para la pareja que discute el domingo y se contenta el lunes.'),
 'MCO4446225768': (*G_PAREJA, 'Uno escoge la película y el otro se duerme a los diez minutos. Los dibujamos en la escena que más se les parezca.'),
 'MCO4449824586': (*G_PAREJA, 'El viaje en que se perdieron, el del aguacero y el que repetirían mañana: todos en un solo cuadro de aniversario.'),
 'MCO4643384998': ('Cuadro Personalizado Mamá E Hija Regalo 20x25 Cm', 'Familia', 'Mamá E Hija', 'Mamá toma todas las fotos y por eso no sale en ninguna. Aquí va contigo, de la mano.'),
 'MCO2373567269': ('Cuadro Personalizado Abuela Y Nietos Regalo 20x25 Cm', 'Familia', 'Abuela Y Nietos', 'La abuela con sus nietos en un solo abrazo, aunque cada uno esté en una foto distinta.'),
 'MCO4496492868': ('Cuadro Personalizado Niño Futbolista 20x25 Cm', 'Fútbol', 'Niño Futbolista', 'En la sala ya ganó como tres finales. Ahora tu hijo levanta la copa, en un cuadro hecho con sus fotos.'),
 'MCO2207694679': (*G_FUTBOL, 'Ese partido lo has jugado mil veces en la cabeza. Aquí por fin sales en la cancha.'),
 'MCO2209154071': (*G_FUTBOL, 'De la tribuna a la cancha, sin pasar por el entrenamiento. Tú, celebrando en tu propio cuadro.'),
 'MCO4449575840': (*G_FUTBOL, 'El que grita cada gol como si lo hubiera hecho él, ahora sí está en la foto de la celebración.'),
 'MCO2207701073': (*G_FUTBOL, 'Sentado en el césped, después del partido que siempre te imaginaste. Lo hacemos con tus fotos.'),
 'MCO2210372203': ('Cuadro Personalizado De Hincha Con Tus Fotos 20x25 Cm', 'Fútbol', 'Retrato Hincha', 'Para el que no falta a un partido y todavía no tiene una buena foto en el estadio.')}
# Decisión de Sebastián (28 dic 2026): las cinco de fútbol se quedan activas. No se tocan sus fotos ni sus diseños.
FUTBOL = ['MCO2207694679', 'MCO2209154071', 'MCO4449575840', 'MCO2207701073', 'MCO2210372203']
CUERPO = """Te hacemos un cuadro ilustrado con tus fotos: 20 x 25 cm aprox., marco blanco y vidrio.
Ves la ilustración antes de imprimir y puedes pedir hasta 2 ajustes sin costo.
Trae 2 hojas para colorear, stickers y empaque de regalo.

CÓMO FUNCIONA
1. Haces la compra.
2. Nos mandas las fotos y la idea por los mensajes de tu compra. Sirven las del celular, aunque cada uno salga en una distinta.
3. Te mostramos la ilustración por ahí mismo.
4. Cuando la apruebas, la imprimimos, la enmarcamos y la despachamos.

QUÉ FOTOS SIRVEN
Una por persona o mascota, con la cara visible y buena luz. El fondo no importa.

BUENO SABER
Ilustramos con ayuda de inteligencia artificial. Nosotros escogemos y corregimos el resultado, y tú lo apruebas. Es una ilustración, no una foto retocada. Las imágenes de esta publicación son ejemplos: el tuyo se hace con tus fotos."""


def atr(x, k): return next((a.get('value_name') for a in x['attributes'] if a['id'] == k), None)


def cambios(x, i, dias=None):
    t, tema, modelo, d = NUEVO[i]; q = {}; d = d + '\n\n' + CUERPO + ('\nEs una ilustración de hincha: no es un producto oficial de ningún club ni jugador.' if i in FUTBOL else '')
    if t != x.get('family_name') and not x.get('sold_quantity'): q['family_name'] = t
    A = [{'id': k, 'value_name': v} for k, v in (('COLOR', 'Blanco'), ('PAINTING_THEME', tema), ('MODEL', modelo), ('HEIGHT', '25 cm'), ('WIDTH', '20 cm')) if atr(x, k) != v]
    if A: q['attributes'] = A
    if dias: q['sale_terms'] = [{'id': z['id'], 'value_name': z['value_name']} for z in x.get('sale_terms', []) if z['id'] != 'MANUFACTURING_TIME'] + [{'id': 'MANUFACTURING_TIME', 'value_name': f'{dias} días'}]
    if d != x['_descripcion'].strip(): q['descripcion'] = d
    return q


def plan(ids=()):
    C = copia()
    for i in ids or NUEVO:
        q = cambios(C[i], i); print(f"{i}  {C[i]['title']}\n      → {NUEVO[i][0]} Blanco | cambia: {', '.join(q) or 'nada'}")


def guarda(i, q):
    q = dict(q); d = q.pop('descripcion', None)
    if q: pide(f'/items/{i}', 'PUT', q)
    if d is not None: pide(f'/items/{i}/description?api_version=2', 'PUT', {'plain_text': d})


def aplicar(ids, dias=None):
    if not ids: raise SystemExit('Nombra las publicaciones, o escribe: todas')
    C = copia()
    for i in (NUEVO if ids == ['todas'] else ids):
        q = cambios(C[i], i, dias); guarda(i, q); y = pide(f'/items/{i}'); d = pide(f'/items/{i}/description')['plain_text'].strip()
        ok = all(y[k] == C[i][k] for k in ('status', 'price', 'available_quantity')) and [p['id'] for p in y['pictures']] == [p['id'] for p in C[i]['pictures']] and ('descripcion' not in q or d == q['descripcion']) and all(atr(y, a['id']) == a['value_name'] for a in q.get('attributes', []))
        t = next((z['value_name'] for z in y.get('sale_terms', []) if z['id'] == 'MANUFACTURING_TIME'), 'sin definir')
        print(i, y['status'], '|', y['title'], '| elaboración:', t, '|', 'precio, cantidad, fotos y textos: bien' if ok else 'REVISAR')


def estado(ids, v):
    for i in ids: print(i, pide(f'/items/{i}', 'PUT', {'status': v})['status'])


def medir():       # solo lee: calidad, lo que falta, diagnóstico de cada foto y costo de envío que paga el vendedor
    yo = pide('/users/me')['id']; C = copia(); o = {}
    for i in C:
        if C[i]['status'] != 'active': continue
        r = {}
        for n, f in (('calidad', lambda: pide(f'/item/{i}/performance')), ('envio', lambda: pide(f'/users/{yo}/shipping_options/free?item_id={i}&verbose=true&free_shipping=true')), ('visitas', lambda: pide(f'/items/{i}/visits/time_window?last=30&unit=day').get('total_visits'))):
            try: r[n] = f()
            except SystemExit as e: r[n] = str(e)[:160]
        r['fotos'] = []
        for k, p in enumerate(C[i]['pictures']):
            try: g = pide('/moderations/pictures/diagnostic', 'POST', {'picture_id': p['id'], 'context': {'category_id': C[i]['category_id'], 'title': C[i]['title'], 'picture_type': 'other' if k else 'thumbnail'}}); r['fotos'].append([h['name'] for z in g['diagnostics'] for h in z['detections']])
            except SystemExit as e: r['fotos'].append(str(e)[:120])
        o[i] = r; c = r['calidad']; e = r['envio']
        print(i, 'calidad', c['score'] if isinstance(c, dict) else c, '| falta:', [v['key'] for z in c['buckets'] for v in z['variables'] if v['status'] == 'PENDING'] if isinstance(c, dict) else '', '| envío', e['coverage']['all_country']['list_cost'] if isinstance(e, dict) else e, '| visitas', r['visitas'], '| portada:', r['fotos'][0] or 'bien')
    (O / f"medicion_{time.strftime('%Y%m%d_%H%M')}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')


def volver(i):
    x = copia(0)[i]; guarda(i, {'family_name': x.get('family_name'), 'attributes': [{'id': k, 'value_name': atr(x, k)} for k in ('COLOR', 'PAINTING_THEME', 'MODEL', 'HEIGHT', 'WIDTH')], 'status': x['status'], 'descripcion': x['_descripcion'],
                                'sale_terms': [{'id': z['id'], 'value_name': z['value_name']} for z in x.get('sale_terms', [])] + [{'id': 'MANUFACTURING_TIME', 'value_id': None, 'value_name': None}]}); print(i, 'como estaba')


if __name__ == '__main__':
    q, a = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    dias = int(a.pop(a.index('--dias') + 1)) if '--dias' in a else None; a = [z for z in a if z != '--dias']
    {'fotos': fotos, 'leer': leer, 'medir': medir, 'plan': lambda: plan(a), 'aplicar': lambda: aplicar(a, dias), 'pausar': lambda: estado(a, 'paused'),
     'activar': lambda: estado(a, 'active'), 'volver': lambda: volver(a[0])}.get(q, lambda: print(__doc__))()

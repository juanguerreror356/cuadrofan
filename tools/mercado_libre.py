#!/usr/bin/env python3
"""Mercado Libre: fotos, copia de seguridad y cambios de título y descripción.

  fotos            (archivo) arma 3 fotos de 1200 × 1200 por publicación (portada limpia, en la casa, kit completo)
  leer             guarda una copia completa de la tienda antes de tocar nada
  plan             muestra qué cambiaría; no cambia nada
  aplicar ID...    cambia título y descripción de las que se nombren, o de «todas»; no toca fotos, precio ni cantidad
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


# Título (sin «Blanco»: Mercado Libre agrega el color al final) y primera frase, según la foto que ya tiene cada publicación
NUEVO = {
 'MCO2248004581': ('Cuadro Personalizado Mamá Y Su Perro 20x25 Cm', 'Ella y su perro, en una escena elegante que nunca posaron. Un regalo para quien trata a su mascota como de la familia.'),
 'MCO4446603566': ('Retrato Ilustrado De Tu Perro Con Tus Fotos 20x25 Cm', 'Tú y tu perro corriendo juntos, con sus manchas, sus orejas y su cara de siempre.'),
 'MCO2247957595': ('Cuadro Personalizado Niño Con Su Perro 20x25 Cm', 'Tu hijo y su mejor amigo, campeones por un día. Hacemos la escena con sus fotos.'),
 'MCO2247979253': ('Cuadro Personalizado Aventura Con Tu Perro 20x25 Cm', 'La aventura que tu perro y tú todavía no han hecho, convertida en un cuadro.'),
 'MCO2247954169': ('Cuadro Personalizado Tú Y Tu Mascota 20x25 Cm', 'El paseo de siempre con tu mascota, en una ilustración para colgar en la pared.'),
 'MCO2185348375': ('Cuadro Personalizado De Tu Mascota 20x25 Cm', '¿Quién saca a pasear a quién? Cuéntanos esa historia de tu mascota y la volvemos un cuadro.'),
 'MCO2247888551': ('Regalo Para Amantes De Perros Personalizado 20x25 Cm', 'Tu perro y tú caminando por la ciudad que escojas, en un cuadro hecho con sus fotos.'),
 'MCO2247980823': ('Cuadro Personalizado Pareja De Hinchas 20x25 Cm', 'Cada uno con su color, pero en el mismo cuadro. Para la pareja que discute el domingo y se contenta el lunes.'),
 'MCO2247981513': ('Cuadro Personalizado Pareja Con Mascota 20x25 Cm', 'Ustedes dos y su mascota, juntos en el paisaje que escojan, aunque nunca hayan logrado esa foto.'),
 'MCO4449824586': ('Regalo Aniversario Cuadro Viajes En Pareja 20x25 Cm', 'Los lugares que han conocido juntos, en un solo cuadro de aniversario.'),
 'MCO4446225768': ('Cuadro Personalizado De Pareja Con Fotos 20x25 Cm', 'Ustedes dos en una escena que les pertenezca: el viaje, la primera cita o un domingo cualquiera.'),
 'MCO4643384998': ('Cuadro Personalizado Mamá E Hija 20x25 Cm', 'Ese paseo de la mano que mamá no quiere olvidar, en un cuadro hecho con sus fotos.'),
 'MCO2373567269': ('Regalo Para Abuela Cuadro Personalizado 20x25 Cm', 'La abuela con sus nietos en un solo abrazo, aunque cada uno esté en una foto distinta.'),
 'MCO4496492868': ('Cuadro Personalizado Niño Futbolista 20x25 Cm', 'Tu hijo levantando la copa que siempre se imaginó, en un cuadro hecho con sus fotos.')}
CUERPO = """QUÉ RECIBES
- Cuadro vertical de aproximadamente 20 x 25 cm, con marco blanco y vidrio.
- 2 hojas para colorear con tus personajes.
- 1 hoja de stickers personalizados.
- Empaque tipo regalo.

CÓMO FUNCIONA
1. Haces la compra.
2. Nos mandas las fotos y la idea por el chat de la compra. Sirven las del celular, aunque cada uno salga en una distinta.
3. Te mostramos la ilustración antes de imprimir. Puedes pedir hasta 2 ajustes sin costo.
4. Cuando la apruebas, la imprimimos, la enmarcamos y la despachamos.

QUÉ FOTOS SIRVEN
Una por persona o mascota, con la cara visible y buena luz. El fondo no importa.

BUENO SABER
Ilustramos con ayuda de inteligencia artificial. Nosotros escogemos y corregimos el resultado, y tú lo apruebas. Es una ilustración, no una foto retocada. Las imágenes de esta publicación son ejemplos: el tuyo se hace con tus fotos."""


def color(x): return next((a.get('value_name') for a in x['attributes'] if a['id'] == 'COLOR'), None)


def cambios(x, i):
    t, d = NUEVO[i]; q = {}; d = d + '\n\n' + CUERPO
    if t != x.get('family_name') and not x.get('sold_quantity'): q['titulo'] = t
    if color(x) != 'Blanco': q['color'] = 'Blanco'
    if d != x['_descripcion'].strip(): q['descripcion'] = d
    return q


def plan(ids=()):
    C = copia()
    for i in ids or NUEVO:
        q = cambios(C[i], i); print(f"{i}  {C[i]['title']}\n      → {q.get('titulo', 'igual')} {'Blanco' if 'titulo' in q else ''}| cambia: {', '.join(q) or 'nada'} | fotos: quedan las de hoy")


def guarda(i, titulo, col, desc):
    b = {}
    if titulo: b['family_name'] = titulo
    if col: b['attributes'] = [{'id': 'COLOR', 'value_name': col}]
    if b: pide(f'/items/{i}', 'PUT', b)
    if desc: pide(f'/items/{i}/description?api_version=2', 'PUT', {'plain_text': desc})


def aplicar(ids):
    if not ids: raise SystemExit('Nombra las publicaciones, o escribe: todas')
    C = copia()
    for i in (NUEVO if ids == ['todas'] else ids):
        q = cambios(C[i], i); guarda(i, q.get('titulo'), q.get('color'), q.get('descripcion'))
        y = pide(f'/items/{i}'); d = pide(f'/items/{i}/description')['plain_text'].strip()
        ok = y['status'] == C[i]['status'] and y['price'] == C[i]['price'] and y['available_quantity'] == C[i]['available_quantity'] and [p['id'] for p in y['pictures']] == [p['id'] for p in C[i]['pictures']] and ('descripcion' not in q or d == q['descripcion'])
        print(i, y['status'], '|', y['title'], '|', 'precio, cantidad, fotos y texto: bien' if ok else 'REVISAR')


def volver(i):
    x = copia(0)[i]; guarda(i, x.get('family_name'), color(x), x['_descripcion']); print(i, 'como estaba')


if __name__ == '__main__':
    q, a = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    {'fotos': fotos, 'leer': leer, 'plan': lambda: plan(a), 'aplicar': lambda: aplicar(a), 'volver': lambda: volver(a[0])}.get(q, lambda: print(__doc__))()

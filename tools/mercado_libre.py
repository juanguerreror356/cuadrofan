#!/usr/bin/env python3
"""Mercado Libre: fotos, copia de seguridad y cambios de las 16 publicaciones.

  fotos            arma 3 fotos de 1200 × 1200 por publicación (portada limpia, en la casa, kit completo)
  leer             guarda una copia completa de la tienda antes de tocar nada
  plan             muestra qué cambiaría; no cambia nada
  aplicar [ID...]  sube fotos, título y descripción (todas o solo las que se nombren)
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


def textos():
    t = next(R.glob('revision_privada/**/mercado_libre.md')).read_text(encoding='utf-8')
    return {m[1].replace('-', ''): (m[2], m[3].strip()) for m in re.finditer(r'## (MCO-\d+)\n\*\*(.+?)\*\*.*?```\n(.*?)```', t, re.S)}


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


def cambios(x, t, x_id):
    q = {}
    if t[0] != x['title'] and not x.get('sold_quantity') and not x.get('catalog_listing'): q['titulo'] = t[0]
    if t[1] != x['_descripcion'].strip(): q['descripcion'] = t[1]
    f = sorted((O / 'fotos' / x_id).glob('*.jpg'))
    if f: q['fotos'] = f
    return q


def plan(ids=()):
    C, T = copia(), textos()
    for i in ids or T:
        if i not in C: print(i, 'no está en la tienda'); continue
        q = cambios(C[i], T[i], i); print(f"\n{i} ({C[i]['status']})\n  título: {C[i]['title']}\n      → {q.get('titulo', 'igual')}\n  descripción: {'cambia' if 'descripcion' in q else 'igual'}\n  fotos: {len(C[i]['pictures'])} → {len(q['fotos']) if 'fotos' in q else 'faltan las nuevas; quedan las de antes'}")


def aplicar(ids):
    C, T = copia(), textos()
    for i in ids or T:
        if i not in C: continue
        q = cambios(C[i], T[i], i); b = {}
        if 'titulo' in q: b['title'] = q['titulo']
        if 'fotos' in q:
            P = [pide('/pictures/items/upload', 'POST', archivo=p)['id'] for p in q['fotos']]; b['pictures'] = [{'id': p} for p in P]
            if C[i].get('variations'): b['variations'] = [{'id': v['id'], 'picture_ids': P} for v in C[i]['variations']]
        if b: pide(f'/items/{i}', 'PUT', b)
        if 'descripcion' in q: pide(f'/items/{i}/description?api_version=2', 'PUT' if C[i]['_descripcion'] else 'POST', {'plain_text': q['descripcion'] + '\n'})
        print(i, 'listo:', ', '.join(q) or 'sin cambios')


def volver(i):
    x = copia(0)[i]; b = {'pictures': [{'id': p['id']} for p in x['pictures']]}
    if not x.get('sold_quantity'): b['title'] = x['title']
    if x.get('variations'): b['variations'] = [{'id': v['id'], 'picture_ids': v['picture_ids']} for v in x['variations']]
    pide(f'/items/{i}', 'PUT', b); pide(f'/items/{i}/description?api_version=2', 'PUT', {'plain_text': x['_descripcion']}); print(i, 'como estaba')


if __name__ == '__main__':
    q, a = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    {'fotos': fotos, 'leer': leer, 'plan': lambda: plan(a), 'aplicar': lambda: aplicar(a), 'volver': lambda: volver(a[0])}.get(q, lambda: print(__doc__))()

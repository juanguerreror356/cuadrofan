#!/usr/bin/env python3
"""Filtro de admisión de diseños CuadroFan (v1).

Decide qué diseños generados por IA entran al catálogo, con reglas fijas y medibles.
Uso:
  python3 -I tools/filtro_disenos.py ENTRADA [--salida DIR] [--metadatos lote.csv] [--referencia data/catalogo.json]

ENTRADA: carpeta con imágenes (png/jpg/webp), se recorre en subcarpetas.
--metadatos: CSV opcional (archivo,titulo,descripcion,categoria,equipo,destinatario,ocasion) que entrega ChatGPT.
Sin metadatos se genera un título borrador desde el nombre del archivo y el diseño queda en REVISIÓN.

Veredictos:
  APROBADO          entra tal cual (4:5, nítido, sin collage, metadatos válidos)
  APROBADO_AJUSTE   entra con recorte automático a 4:5 que no pierde contenido importante
  REVISION          requiere ojo humano (estilo atípico, metadatos borrador, casi duplicado, baja resolución)
  RECHAZADO         no entra (collage, duplicado, proporción imposible, borroso, resolución insuficiente)
"""
import argparse, csv, json, re, shutil, sys, unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
RATIO = 0.8                      # 20 x 25 cm, igual al hueco del mockup (580 x 725)
TOL_RATIO = 0.02
MAX_RECORTE = 0.18               # 2:3 de ChatGPT (1024x1536) -> 4:5 recorta 16.7%; solo pasa si la franja no tiene detalle
PPP_MIN, PPP_BUENO = 130, 200    # 20x25 cm: 130 ppp ~ 1024x1280 (salida típica de IA, imprimible con escalado x2)
CATEGORIAS = {'futbol', 'mascotas', 'parejas', 'familia'}
PROHIBIDAS = re.compile(r'\b(oficial|licenciad[oa]|original de|marca registrada|garantizad[oa])\b', re.I)
EXT = {'.png', '.jpg', '.jpeg', '.webp'}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def dhash(im, n=16):
    g = np.asarray(im.convert('L').resize((n + 1, n), Image.Resampling.LANCZOS), dtype=np.int16)
    return (g[:, 1:] > g[:, :-1]).flatten()


def recortar_bordes(im):
    """Quita bandas uniformes (passe-partout o barras) alrededor de la ilustración."""
    a = np.asarray(im.convert('L'), dtype=np.float32)
    def uniforme(v): return v.std() < 6
    t, b, l, r = 0, a.shape[0], 0, a.shape[1]
    while t < b - 10 and uniforme(a[t, l:r]): t += 1
    while b - 1 > t + 10 and uniforme(a[b - 1, l:r]): b -= 1
    while l < r - 10 and uniforme(a[t:b, l]): l += 1
    while r - 1 > l + 10 and uniforme(a[t:b, r - 1]): r -= 1
    if (t, b, l, r) == (0, a.shape[0], 0, a.shape[1]): return im, 0.0
    perdida = 1 - ((b - t) * (r - l)) / (a.shape[0] * a.shape[1])
    return im.crop((l, t, r, b)), perdida


def costuras(g):
    """Detecta divisiones de collage: líneas rectas que cruzan casi toda la imagen."""
    h, w = g.shape
    hallazgos = []
    for eje, arr in (('vertical', g), ('horizontal', g.T)):
        d = np.abs(np.diff(arr, axis=1))                 # salto entre columnas vecinas
        base = np.median(d) + 1e-3
        H = arr.shape[0]
        for x in range(int(arr.shape[1] * .08), int(arr.shape[1] * .92)):
            col = d[:, x]
            fuerte = (col > max(25, 6 * base)).mean()      # porción de la línea con salto brusco
            if fuerte > .72:
                hallazgos.append((eje, round(x / arr.shape[1], 3), round(float(fuerte), 2)))
        # bandas internas planas (canal blanco/negro entre viñetas)
        for x in range(int(arr.shape[1] * .1), int(arr.shape[1] * .9)):
            if arr[:, x].std() < 3 and H > 100:
                hallazgos.append((eje + '_banda', round(x / arr.shape[1], 3), 1.0)); break
    return hallazgos


def metricas(im):
    s = im.copy(); s.thumbnail((768, 768))
    rgb = np.asarray(s.convert('RGB'), dtype=np.float32)
    g = rgb @ np.array([.299, .587, .114], dtype=np.float32)
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    hsv = np.asarray(s.convert('HSV'), dtype=np.float32)
    rg = rgb[..., 0] - rgb[..., 1]; yb = .5 * (rgb[..., 0] + rgb[..., 1]) - rgb[..., 2]
    q = s.convert('RGB').quantize(6, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()
    paleta = ['#%02x%02x%02x' % tuple(pal[i * 3:i * 3 + 3]) for n, i in sorted(q.getcolors(), reverse=True)]
    # energía de detalle en bordes (para saber si un recorte corta algo importante)
    e = np.abs(lap)
    return {
        'nitidez': float(lap.var()),
        'luminancia': float(g.mean()),
        'contraste': float(g.std()),
        'saturacion': float(hsv[..., 1].mean()),
        'colorido': float(np.hypot(rg.std(), yb.std()) + .3 * np.hypot(rg.mean(), yb.mean())),
        'quemado': float(((g > 250).mean() + (g < 5).mean())),
        'paleta': paleta,
        '_energia': e,
        '_gris': g,
    }


def evaluar(ruta, meta, refs_hash, titulos_ref, estilo_ref, ya_vistos):
    r = {'archivo': str(ruta), 'motivos': [], 'avisos': [], 'acciones': []}
    try:
        im = ImageOps.exif_transpose(Image.open(ruta)).convert('RGB')
    except Exception as ex:
        return {**r, 'veredicto': 'RECHAZADO', 'motivos': [f'no se puede abrir: {ex}'], 'puntaje': 0}
    r['px_original'] = list(im.size)
    im, borde = recortar_bordes(im)
    if borde > .02:
        r['acciones'].append(f'quitar borde uniforme ({borde:.0%} del área)')
    w, h = im.size
    ratio = w / h
    r['ratio'] = round(ratio, 3)

    # 1. Proporción 4:5 (para que el mockup muestre todo sin recortar ni rellenar)
    recorte = None
    if abs(ratio - RATIO) <= TOL_RATIO:
        pass
    else:
        if ratio > RATIO: nw, nh = int(h * RATIO), h
        else: nw, nh = w, int(w / RATIO)
        perdida = 1 - (nw * nh) / (w * h)
        r['recorte_necesario'] = round(perdida, 3)
        if perdida > MAX_RECORTE:
            r['motivos'].append(f'proporción {w}x{h} ({ratio:.2f}); llevarla a 4:5 recorta {perdida:.0%}: pedir regenerar en vertical 4:5')
        else:
            recorte = ((w - nw) // 2, (h - nh) // 2, (w - nw) // 2 + nw, (h - nh) // 2 + nh)

    m = metricas(im)
    # contenido en la franja que se perdería
    if recorte:
        e = m['_energia']; eh, ew = e.shape
        fx, fy = (recorte[0] / w), (recorte[1] / h)
        franja = np.concatenate([e[:, :max(1, int(ew * fx))].ravel(), e[:, ew - max(1, int(ew * fx)):].ravel()]) if fx > 0 \
            else np.concatenate([e[:max(1, int(eh * fy)), :].ravel(), e[eh - max(1, int(eh * fy)):, :].ravel()])
        rel = float(franja.mean() / (e.mean() + 1e-6))
        r['detalle_en_recorte'] = round(rel, 2)
        if rel > 1.25:
            r['avisos'].append('el recorte a 4:5 se lleva zona con mucho detalle: revisar que no corte caras, escudos o texto')
        r['acciones'].append('recortar centrado a 4:5')

    # 2. Resolución para imprimir 20x25 cm
    cw, ch = (recorte[2] - recorte[0], recorte[3] - recorte[1]) if recorte else (w, h)
    ppp = min(cw / 7.874, ch / 9.843)
    r['ppp_20x25'] = round(ppp)
    if ppp < 90: r['motivos'].append(f'resolución {cw}x{ch} = {ppp:.0f} ppp: insuficiente (mínimo {PPP_MIN})')
    elif ppp < PPP_MIN: r['avisos'].append(f'{ppp:.0f} ppp: solo web; para imprimir pedir la versión grande')
    elif ppp < PPP_BUENO: r['acciones'].append(f'escalar x2 antes de imprimir ({ppp:.0f} ppp)')

    # 3. Collage / recortes de lámina
    cs = costuras(m['_gris'])
    if cs:
        r['motivos'].append(f'parece collage o recorte de lámina ({len(cs)} divisiones rectas, p. ej. {cs[0][0]} en {cs[0][1]:.0%})')

    # 4. Nitidez y exposición
    if m['nitidez'] < 40: r['motivos'].append(f"borroso (nitidez {m['nitidez']:.0f})")
    elif m['nitidez'] < 90: r['avisos'].append(f"poca nitidez ({m['nitidez']:.0f})")
    if m['quemado'] > .12: r['avisos'].append(f"{m['quemado']:.0%} de píxeles quemados (blanco o negro puro)")

    # 5. Estilo de casa: comparar con el catálogo aprobado
    z = {}
    for k in ('luminancia', 'contraste', 'saturacion', 'colorido'):
        mu, sd = estilo_ref[k]; z[k] = round((m[k] - mu) / (sd + 1e-6), 2)
    fuera = [k for k, v in z.items() if abs(v) > 2.5]
    r['estilo_z'] = z
    if fuera: r['avisos'].append('fuera del estilo de la casa en: ' + ', '.join(fuera))

    # 6. Duplicados (contra catálogo y contra el mismo lote)
    hsh = dhash(im)
    mejor = min(((int((hsh != v).sum()), k) for k, v in list(refs_hash.items()) + list(ya_vistos.items())), default=(999, None))
    r['parecido_mas_cercano'] = {'id': mejor[1], 'distancia': mejor[0]}
    if mejor[0] <= 25: r['motivos'].append(f'duplicado de {mejor[1]} (distancia {mejor[0]}/256)')
    elif mejor[0] <= 55: r['avisos'].append(f'muy parecido a {mejor[1]} (distancia {mejor[0]}/256): ¿variante?')
    ya_vistos[Path(ruta).stem] = hsh

    # 7. Metadatos
    md = dict(meta or {})
    if not md.get('titulo'):
        base = re.sub(r'^(CF-\d+_|\d+[_-])', '', Path(ruta).stem).replace('-', ' ').replace('_', ' ').strip()
        md['titulo'] = base[:1].upper() + base[1:]
        md['borrador'] = True
        r['avisos'].append('sin metadatos: título borrador desde el nombre del archivo')
    t, d = md.get('titulo', ''), md.get('descripcion', '')
    if not (12 <= len(t) <= 60): r['avisos'].append(f'título de {len(t)} caracteres (ideal 12–60)')
    if norm(t) in titulos_ref: r['avisos'].append('título repetido con el catálogo')
    if d and not (70 <= len(d) <= 170): r['avisos'].append(f'descripción de {len(d)} caracteres (ideal 70–170)')
    if not d and not md.get('borrador'): r['avisos'].append('falta descripción')
    if PROHIBIDAS.search(t + ' ' + d): r['motivos'].append('usa palabras prohibidas (oficial, licenciado...)')
    carpeta = {'familias': 'familia'}.get(Path(ruta).parent.name, Path(ruta).parent.name)
    cat = md.get('categoria') or (carpeta if carpeta in CATEGORIAS else None)
    md['categoria'] = cat
    if cat not in CATEGORIAS: r['avisos'].append('categoría desconocida')
    if cat == 'futbol' and not md.get('equipo') and not md.get('borrador'): r['avisos'].append('fútbol sin equipo')
    r['metadatos'] = md
    r['paleta'] = m['paleta']
    r['nitidez'] = round(m['nitidez']); r['saturacion'] = round(m['saturacion'])

    puntaje = 100 - 40 * len(r['motivos']) - 8 * len(r['avisos']) - (10 if ppp < PPP_BUENO else 0)
    r['puntaje'] = max(0, puntaje)
    if r['motivos']: r['veredicto'] = 'RECHAZADO'
    elif md.get('borrador') or any(('estilo' in a or 'parecido' in a or 'detalle' in a or 'solo web' in a) for a in r['avisos']):
        r['veredicto'] = 'REVISION'
    elif recorte or borde > .02: r['veredicto'] = 'APROBADO_AJUSTE'
    else: r['veredicto'] = 'APROBADO'
    r['_recorte'] = recorte; r['_borde_img'] = im
    return r


def referencias(catalogo):
    refs, titulos, est = {}, set(), {k: [] for k in ('luminancia', 'contraste', 'saturacion', 'colorido')}
    if not catalogo.exists(): return refs, titulos, {k: (0, 1e9) for k in est}
    data = json.loads(catalogo.read_text(encoding='utf-8'))
    items = data['items'] if isinstance(data, dict) else data
    for it in items:
        titulos.add(norm(it.get('titulo')))
        for ruta, idd in [(it.get('imagen'), it['id'])] + [(v.get('imagen'), v.get('id')) for v in it.get('variantes', [])]:
            if not ruta: continue
            p = RAIZ / 'web_preview' / ruta.lstrip('/')
            if not p.exists(): continue
            im = Image.open(p).convert('RGB')
            refs[idd] = dhash(im)
            if idd == it['id']:
                m = metricas(recortar_bordes(im)[0])
                for k in est: est[k].append(m[k])
    return refs, titulos, {k: (float(np.mean(v)), float(np.std(v))) for k, v in est.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entrada')
    ap.add_argument('--salida', default=None)
    ap.add_argument('--metadatos', default=None)
    ap.add_argument('--referencia', default=str(RAIZ / 'data/catalogo.json'))
    ap.add_argument('--excluir-propios', action='store_true', help='no comparar contra sí mismos (calibración con el banco actual)')
    a = ap.parse_args()
    ent = Path(a.entrada); sal = Path(a.salida or ent.parent / (ent.name + '_filtrado')); sal.mkdir(parents=True, exist_ok=True)
    meta = {}
    if a.metadatos:
        with open(a.metadatos, encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f): meta[Path(row['archivo']).name] = row
    refs, titulos, estilo = referencias(Path(a.referencia))
    archivos = sorted(p for p in ent.rglob('*') if p.suffix.lower() in EXT)
    vistos, res = {}, []
    for p in archivos:
        rf = refs
        if a.excluir_propios:
            cf = re.match(r'(CF-\d+)', p.stem)
            rf = {k: v for k, v in refs.items() if not (cf and k.endswith(cf.group(1)))}
        r = evaluar(p, meta.get(p.name), rf, set() if a.excluir_propios else titulos, estilo, vistos)
        im, rec = r.pop('_borde_img', None), r.pop('_recorte', None)
        if r['veredicto'].startswith('APROBADO') and im is not None:
            dest = sal / 'aprobados'; dest.mkdir(exist_ok=True)
            (im.crop(rec) if rec else im).save(dest / (p.stem + '.png'))
        res.append(r)
    resumen = {}
    for r in res: resumen[r['veredicto']] = resumen.get(r['veredicto'], 0) + 1
    (sal / 'reporte.json').write_text(json.dumps({'resumen': resumen, 'estilo_referencia': estilo, 'disenos': res}, ensure_ascii=False, indent=1), encoding='utf-8')
    with open(sal / 'reporte.csv', 'w', encoding='utf-8-sig', newline='') as f:
        wr = csv.writer(f); wr.writerow(['archivo', 'veredicto', 'puntaje', 'px', 'ratio', 'ppp', 'titulo', 'motivos', 'avisos', 'acciones', 'paleta'])
        for r in res:
            wr.writerow([Path(r['archivo']).name, r['veredicto'], r['puntaje'], 'x'.join(map(str, r.get('px_original', []))), r.get('ratio'), r.get('ppp_20x25'),
                         r.get('metadatos', {}).get('titulo'), ' | '.join(r['motivos']), ' | '.join(r['avisos']), ' | '.join(r['acciones']), ' '.join(r.get('paleta', []))])
    print(json.dumps(resumen, ensure_ascii=False), '->', sal)


if __name__ == '__main__':
    sys.exit(main())

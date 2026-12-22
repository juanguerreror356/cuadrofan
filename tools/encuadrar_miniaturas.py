#!/usr/bin/env python3
"""Vuelve a encuadrar las miniaturas para que la ilustración llene el marco (20 × 25, 4:5).

Escribe tres versiones por diseño: thumbs/ (marco sobre pared, 480 × 600), marcos/ (solo el marco, para colgarlo
en paredes de color) y arte/ (ilustración sola, para el 3D y el personalizador). banco/disenos no se modifica.
El recorte se centra por defecto; FOCO mueve el centro cuando la gracia de la escena está a un lado.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent.parent
WEB = R / 'web_preview'
X0, Y0, X1, Y1 = 41, 39, 440, 537          # hueco del marco en la miniatura de 480 × 600
MARCO = (18, 15, 465, 562)                # borde exterior del marco en esa misma miniatura
FOCO = {'B-CF-042': (.57, .5), 'B-CF-043': (.6, .5), 'B-CF-102': (.44, .5), 'B-CF-103': (.46, .5)}


def encuadrar(i):
    im = Image.open(WEB / i['imagen'].lstrip('/')).convert('RGB')
    w, h = im.size
    fx, fy = FOCO.get(i['id'], (.5, .3 if w / h < .6 else .5))
    r = (X1 - X0) / (Y1 - Y0)
    if w / h > r:
        nw = h * r; x = (w - nw) * fx; caja = (x, 0, x + nw, h)
    else:
        nh = w / r; y = (h - nh) * fy; caja = (0, y, w, y + nh)
    arte = im.resize((X1 - X0, Y1 - Y0), Image.Resampling.LANCZOS, box=caja)
    im.resize((560, 700), Image.Resampling.LANCZOS, box=caja).save(WEB / f"assets/banco/arte/{i['id']}.webp", 'WEBP', quality=80, method=6)
    p = WEB / f"assets/banco/thumbs/{i['id']}.webp"
    t = Image.open(p).convert('RGB')
    t.paste(arte, (X0, Y0))
    s = Image.new('RGBA', t.size, (0, 0, 0, 0)); d = ImageDraw.Draw(s)   # sombra del marco sobre la lámina
    for k, a in enumerate((90, 60, 38, 22, 10)):
        d.line([(X0, Y0 + k), (X1 - 1, Y0 + k)], fill=(20, 18, 14, a)); d.line([(X0 + k, Y0), (X0 + k, Y1 - 1)], fill=(20, 18, 14, a))
    t = Image.alpha_composite(t.convert('RGBA'), s).convert('RGB')
    t.save(p, 'WEBP', quality=84, method=6)


if __name__ == '__main__':
    todos = [i for i in json.loads((R / 'data/catalogo.json').read_text('utf-8'))['items'] if i.get('imagen')]
    for c in ('arte', 'marcos'): (WEB / 'assets/banco' / c).mkdir(exist_ok=True)
    for i in todos:
        if i['id'].startswith('B-'): encuadrar(i)
        Image.open(WEB / f"assets/banco/thumbs/{i['id']}.webp").convert('RGB').crop(MARCO).save(
            WEB / f"assets/banco/marcos/{i['id']}.webp", 'WEBP', quality=82, method=6)
    print('miniaturas encuadradas:', len(todos))

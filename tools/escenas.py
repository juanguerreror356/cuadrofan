#!/usr/bin/env python3
"""Pone un diseño del catálogo, a tamaño creíble (marco de unos 24 cm por fuera), dentro de una foto de cuarto.
Se recorta el cuarto cerca del mueble y el marco se dibuja en alta resolución con la luz de la foto.
Salida: web_preview/assets/escenas/<cuarto>-<id>.webp (se genera al construir, no va al repo)."""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import json
W = Path(__file__).resolve().parent.parent / 'web_preview'
A = W / 'assets'
SAL = A / 'escenas'
CAT = {d['id']: d for d in json.loads((W / 'data/catalogo.json').read_text(encoding='utf-8'))}
# recorte (x0, y0, lado), centro x, ancho del marco y base: fracciones de la foto original. luz: -1 izquierda, 1 derecha
CUARTO = {'sala': ((.29, .19, .46), .50, .150, .5545, -1), 'dormitorio': ((.17, .19, .46), .475, .165, .5515, -1),
          'escritorio': ((.30, .17, .47), .505, .165, .5445, 1), 'repisa': ((.30, .24, .42), .53, .125, .5525, -1)}
CUARTO['portada'] = ((.06, .06, .62), *CUARTO['dormitorio'][1:])
FOTO = {'repisa': 'familia', 'portada': 'dormitorio'}


def cuarto_de(d, path=''):
    """Cada colección vive en su cuarto; los grados, en la repisa del birrete."""
    if 'grado' in d['id'].lower() or 'grado' in path: return 'repisa'
    return {'futbol': 'escritorio', 'mascotas': 'dormitorio'}.get(d['category'], 'sala')


def sirve(did):
    """Solo láminas verticales completas: las que habría que recortar mucho no se usan de escena."""
    if did not in CAT or CAT[did].get('framed'): return False   # las recuperadas ya traen marco y fondo propio
    a, b = Image.open(W / CAT[did]['art'].lstrip('/')).size
    return .68 < a / b < .92


def marco(art, fw, tono):
    """Marco blanco de moldura plana con bisel interior, papel, vidrio y la temperatura de luz del cuarto."""
    k = 2; w = fw * k; b = int(w * .075); aw = w - 2 * b; ah = int(aw * 1.25); h = ah + 2 * b
    im = Image.new('RGB', (w, h), (244, 243, 240)); d = ImageDraw.Draw(im); q = max(2, b // 5)
    # cada lado recibe una luz distinta
    d.polygon([(0, 0), (w, 0), (w - b, b), (b, b)], fill=(251, 250, 248)); d.polygon([(0, h), (w, h), (w - b, h - b), (b, h - b)], fill=(228, 226, 221))
    d.polygon([(0, 0), (b, b), (b, h - b), (0, h)], fill=(245, 244, 241)); d.polygon([(w, 0), (w - b, b), (w - b, h - b), (w, h)], fill=(236, 234, 230))
    d.rectangle([b - q, b - q, w - b + q, h - b + q], fill=(206, 203, 197)); d.rectangle([b - q + q // 2, b - q + q // 2, w - b + q, h - b + q], fill=(232, 230, 226))
    r = art.width / art.height
    if r > .8: c = int(art.height * .8); art = art.crop(((art.width - c) // 2, 0, (art.width + c) // 2, art.height))
    else: c = int(art.width / .8); y = int((art.height - c) * .25); art = art.crop((0, y, art.width, y + c))
    art = art.resize((aw, ah), Image.LANCZOS)
    # sombra que la moldura deja sobre el papel
    s = Image.new('L', (aw, ah), 0); ds = ImageDraw.Draw(s); ds.rectangle([0, 0, aw, q * 2], fill=120); ds.rectangle([0, 0, q * 2, ah], fill=90)
    art = Image.composite(Image.new('RGB', art.size, (20, 16, 14)), art, s.filter(ImageFilter.GaussianBlur(q * 1.3)))
    g = Image.new('L', (aw, ah), 0); ImageDraw.Draw(g).polygon([(int(aw * .62), 0), (int(aw * .9), 0), (int(aw * .38), ah), (int(aw * .1), ah)], fill=15)
    art = Image.composite(Image.new('RGB', art.size, 'white'), art, g.filter(ImageFilter.GaussianBlur(aw * .02)))
    im.paste(art, (b, b))
    return ImageChops.multiply(im, Image.new('RGB', im.size, tono)).resize((fw, h // k), Image.LANCZOS)


def escena(did, cuarto, lado=1000):
    SAL.mkdir(exist_ok=True); out = SAL / f'{cuarto}-{did}.webp'
    if out.exists(): return f'/assets/escenas/{out.name}'
    (x0, y0, l), cx, fw, base, luz = CUARTO[cuarto]
    f = Image.open(A / f'images-rooms-{FOTO.get(cuarto, cuarto)}.webp').convert('RGB'); n = f.width
    bg = f.crop((int(x0 * n), int(y0 * n), int((x0 + l) * n), int((y0 + l) * n))).resize((lado, lado), Image.LANCZOS)
    P = lambda v, o: int((v - o) / l * lado)
    ancho = int(fw / l * lado); x = P(cx, x0) - ancho // 2; y1 = P(base, y0)
    m = bg.crop((x, y1 - ancho, x + ancho, y1 - ancho // 3)).resize((1, 1), Image.BOX).getpixel((0, 0)); mx = max(m)
    tono = tuple(int(255 * (.35 * v / mx + .65) * min(1, .84 + .16 * mx / 215)) for v in m)
    art = Image.open(W / CAT[did]['art'].lstrip('/')).convert('RGB'); fr = marco(art, ancho, tono); alto = fr.height; y = y1 - alto
    # sombra lejana sobre la pared (hacia el lado contrario a la luz) y sombra de contacto sobre el mueble
    for dx, dy, bl, op in ((.10, .03, .085, 88), (.025, .012, .018, 80)):
        s = Image.new('L', bg.size, 0); ImageDraw.Draw(s).rectangle([x - luz * int(ancho * dx), y + int(alto * dy), x + ancho - luz * int(ancho * dx), y1 - 2], fill=op)
        bg = Image.composite(Image.new('RGB', bg.size, (34, 24, 16)), bg, s.filter(ImageFilter.GaussianBlur(ancho * bl)))
    s = Image.new('L', bg.size, 0); ImageDraw.Draw(s).rectangle([x + 2, y1 - 3, x + ancho - 2, y1 + max(4, ancho // 45)], fill=170)
    bg = Image.composite(Image.new('RGB', bg.size, (30, 18, 10)), bg, s.filter(ImageFilter.GaussianBlur(ancho * .012)))
    bg.paste(fr, (x, y)); bg.save(out, quality=80, method=6)
    return f'/assets/escenas/{out.name}'


if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]:
        c, d = a.split(':'); print(escena(d, c))

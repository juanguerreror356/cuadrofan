"""Imágenes para compartir (1200 × 630 JPG): pared del color de la página, cuadros colgados, título y precio.

WhatsApp, Facebook y X muestran esta imagen al pegar un enlace. Se generan al construir el sitio (assets/og/, fuera de git)
y solo se rehacen si cambia el color, el título o los cuadros."""
import hashlib
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def generar(B, path, titulo, color, claro, ids):
    clave = hashlib.sha1(f'v2|{titulo}|{color}|{claro}|{ids}'.encode()).hexdigest()[:8]
    nombre = (path.strip('/').replace('/', '-') or 'portada') + f'-{clave}.jpg'
    carpeta = B.WEB / 'assets/og'; carpeta.mkdir(exist_ok=True)
    f = carpeta / nombre
    USADAS.add(nombre)
    if f.exists():
        return '/assets/og/' + nombre
    im = Image.new('RGB', (1200, 630), color); d = ImageDraw.Draw(im)
    d.rectangle((0, 604, 1200, 630), fill='#ffffff'); d.line((0, 603, 1200, 603), fill=(0, 0, 0), width=1)
    tinta = '#ffffff' if claro else '#11141c'
    cajas = [(690, 70, 380)] if len(ids) == 1 else [(610, 95, 330), (968, 52, 190), (968, 312, 190)]
    for i, (x, y, w) in zip(ids, cajas):
        m = Image.open(B.WEB / f'assets/banco/marcos/{i}.webp').convert('RGB'); m = m.resize((w, round(w * m.height / m.width)), Image.Resampling.LANCZOS)
        s = Image.new('L', im.size, 0); ImageDraw.Draw(s).rectangle((x + 4, y + 14, x + w - 4, y + m.height + 14), fill=120)
        im.paste((0, 0, 0), mask=s.filter(ImageFilter.GaussianBlur(14))); im.paste(m, (x, y))
    d = ImageDraw.Draw(im); ancho = 510 if len(ids) > 1 else 560
    for tam in range(58, 27, -2):
        fu = letra(B, tam, 800); lineas, l = [], ''
        for p in titulo.split():
            if d.textlength(f'{l} {p}'.strip(), font=fu) <= ancho: l = f'{l} {p}'.strip()
            else: lineas.append(l); l = p
        lineas.append(l)
        if len(lineas) * tam * 1.1 <= 300 and all(d.textlength(z, font=fu) <= ancho for z in lineas): break
    alto = len(lineas) * tam * 1.1; y = 265 - alto / 2
    for z in lineas: d.text((60, y), z, font=fu, fill=tinta); y += tam * 1.1
    d.text((60, y + 26), f'{B.PRECIO} con kit', font=letra(B, 32, 700), fill=tinta)
    logo = Image.open(B.WEB / 'assets/logo-128.webp').convert('RGB').resize((64, 64), Image.Resampling.LANCZOS)
    ms = Image.new('L', (256, 256), 0); ImageDraw.Draw(ms).ellipse((0, 0, 255, 255), fill=255)
    im.paste(logo, (60, 516), ms.resize((64, 64), Image.Resampling.LANCZOS)); d.text((138, 532), 'cuadrofan.com', font=letra(B, 25, 600), fill=tinta)
    im.save(f, quality=84, optimize=True, progressive=True)
    return '/assets/og/' + nombre


USADAS = set()


@lru_cache(None)
def _ruta(B_ROOT): return str(B_ROOT / 'tools/fuentes/Unbounded.ttf')


def letra(B, tam, peso):
    f = ImageFont.truetype(_ruta(B.ROOT), tam); f.set_variation_by_axes([peso]); return f


def limpiar(B):
    for f in (B.WEB / 'assets/og').glob('*.jpg'):
        if f.name not in USADAS: f.unlink()

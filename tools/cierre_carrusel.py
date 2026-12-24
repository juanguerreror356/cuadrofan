"""Lámina final de todos los carruseles (1080 × 1350): stickers, hoja, logo, WhatsApp y link. Uso: python3 tools/cierre_carrusel.py salida.png"""
import sys
import skia
from rapidos_mas import *
s = skia.Surface(1080, 1350)
with s as c:
    c.save(); c.translate(0, -285); fb(c, 3, *COL[int(sys.argv[2]) if len(sys.argv) > 2 else 0]); c.restore(); c.translate(540, 675); c.scale(.92, .92); c.translate(-540, -955); kit(c, 3, 'globo-golden', ('gato-velero', 'picnic-monserrate'))
Image.fromarray(s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]).save(sys.argv[1])

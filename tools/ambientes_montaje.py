#!/usr/bin/env python3
"""Monta un cuadro del catálogo sobre cada foto de ambiente (web_preview/assets/images-rooms-*.webp).
Salida: web_preview/assets/ambiente-<cuarto>.webp. Uso: python3 tools/ambientes_montaje.py"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
import json
A = Path(__file__).resolve().parent.parent / 'web_preview' / 'assets'
CAT = {d['id']: d for d in json.loads((A.parent / 'data' / 'catalogo.json').read_text(encoding='utf-8'))}
# cuarto, diseño, centro x, ancho, base (fracciones de la foto cuadrada)
PLAN = [('sala', 'H-pareja-brindis', 0.50, 0.215, 0.556), ('dormitorio', 'H-globo-golden', 0.475, 0.155, 0.552),
        ('escritorio', 'H-hincha-millos', 0.505, 0.15, 0.545), ('familia', 'H-mama-grado', 0.53, 0.125, 0.553)]
for room, did, cx, w, bottom in PLAN:
    bg = Image.open(A / f'images-rooms-{room}.webp').convert('RGB'); S = bg.width
    art = Image.open(A.parent / CAT[did]['art'].lstrip('/')).convert('RGB')
    fw = int(w * S); border = max(6, int(fw * 0.07)); aw = fw - 2 * border; ah = int(aw * 5 / 4); fh = ah + 2 * border
    fr = Image.new('RGB', (fw, fh), (246, 244, 239))
    ImageDraw.Draw(fr).rectangle([0, 0, fw - 1, fh - 1], outline=(214, 210, 202), width=2)
    fr.paste(Image.new('RGB', (aw + 4, ah + 4), (222, 218, 210)), (border - 2, border - 2))
    fr.paste(art.resize((aw, ah), Image.LANCZOS), (border, border))
    gl = Image.new('L', (fw, fh), 0); ImageDraw.Draw(gl).polygon([(int(fw * .55), 0), (fw, 0), (fw, int(fh * .35))], fill=28)
    fr = Image.composite(Image.new('RGB', (fw, fh), 'white'), fr, gl)
    x = int(cx * S - fw / 2); y = int(bottom * S - fh)
    sh = Image.new('L', bg.size, 0); ImageDraw.Draw(sh).rectangle([x + int(fw * .06), y + int(fh * .04), x + fw + int(fw * .06), y + fh], fill=120)
    bg = Image.composite(Image.new('RGB', bg.size, (40, 30, 20)), bg, sh.filter(ImageFilter.GaussianBlur(fw * 0.05)))
    bg.paste(fr, (x, y)); bg.save(A / f'ambiente-{room}.webp', quality=82)
    print('ok', room, did)

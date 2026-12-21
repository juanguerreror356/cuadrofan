#!/usr/bin/env python3
"""Renderizador reproducible. Requiere Python 3, Pillow y numpy.
Uso: python generar_mockups.py --id CF-001 --plantilla 01_estudio
     python generar_mockups.py --todos
     python generar_mockups.py --imagen /ruta/arte.png --salida /ruta/mockup.jpg --plantilla 02_hogar
El modo contain conserva toda la ilustracion y usa passe-partout cuando la relacion no es 4:5.
"""
from pathlib import Path
import argparse,json
from functools import lru_cache
from PIL import Image,ImageOps
import numpy as np
ROOT=Path(__file__).resolve().parent
TPL=ROOT/'plantillas_mockups'
CONFIG=json.loads((TPL/'plantillas.json').read_text(encoding='utf-8'))['plantillas']

def coefficients(src,dst):
    # Pillow maps output destination coordinates to source coordinates.
    m=[]; b=[]
    for (x,y),(u,v) in zip(dst,src):
        m.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);b.extend([u,v])
    return np.linalg.solve(np.array(m,dtype=float),np.array(b,dtype=float)).tolist()

@lru_cache(maxsize=3)
def background(template):
    return Image.open(TPL/CONFIG[template]['fondo']).convert('RGBA')

def render(art,template,out):
    cfg=CONFIG[template];bg=background(template).copy();w,h=cfg['slot_size'];q=[tuple(p) for p in cfg['quad']]
    # scale to fill available slot dimension without clipping or changing aspect ratio
    im=ImageOps.contain(ImageOps.exif_transpose(Image.open(art)).convert('RGB'),(w,h),Image.Resampling.LANCZOS)
    panel=Image.new('RGBA',(w,h),tuple(cfg['matte'])+(255,));panel.paste(im,((w-im.width)//2,(h-im.height)//2));
    if q[1]==(q[0][0]+w,q[0][1]) and q[3]==(q[0][0],q[0][1]+h):
        bg.alpha_composite(panel,q[0])
    else:
        x0=min(x for x,y in q); y0=min(y for x,y in q); x1=max(x for x,y in q); y1=max(y for x,y in q)
        rel=[(x-x0,y-y0) for x,y in q]
        coeff=coefficients([(0,0),(w,0),(w,h),(0,h)],rel)
        warped=panel.transform((x1-x0,y1-y0),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC,fillcolor=(0,0,0,0));bg.alpha_composite(warped,(x0,y0))
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);bg=bg.convert('RGB');
    if out.suffix.lower()=='.webp':
        bg.thumbnail((1000,1000),Image.Resampling.LANCZOS);bg.save(out,format='WEBP',quality=80,method=4)
    else:
        bg.save(out,quality=87,subsampling=0,optimize=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--id');p.add_argument('--todos',action='store_true');p.add_argument('--imagen',type=Path);p.add_argument('--salida',type=Path);p.add_argument('--plantilla',choices=list(CONFIG));a=p.parse_args();ts=[a.plantilla] if a.plantilla else list(CONFIG)
    if a.imagen:
        if not a.salida or not a.plantilla:p.error('--imagen requiere --salida y --plantilla')
        render(a.imagen,a.plantilla,a.salida);return
    rows=json.loads((ROOT/'catalogo_maestro.json').read_text(encoding='utf-8'))['disenos']
    if not a.todos:
        if not a.id:p.error('Usa --todos o --id CF-001')
        rows=[r for r in rows if r['id']==a.id]
        if not rows:p.error('ID no encontrado')
    for i,r in enumerate(rows):
        for t in ts:render(ROOT/r['archivo'],t,ROOT/r['mockups'][t])
        if (i+1)%16==0:print(f'{i+1}/{len(rows)}',flush=True)
if __name__=='__main__':main()

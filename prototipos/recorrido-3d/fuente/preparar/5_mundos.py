# Limpia los PNG de ChatGPT y arma las capas de los cuatro mundos. Uso: python3 5_mundos.py carpeta_png carpeta_img
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
E, S = map(Path, sys.argv[1:3])
def lee(n):
    a = np.asarray(Image.open(E/f'{n}.png').convert('RGBA'))/255.; rgb, al = a[..., :3], np.clip((a[..., 3]-.12)/.76, 0, 1)
    lab, k = nd.label(al > .3); t = nd.sum(al > .3, lab, range(1, k+1)); ok = nd.binary_dilation(np.isin(lab, 1+np.flatnonzero(t > 2500)), iterations=2); al = al*ok
    # el color del borde se toma de adentro, para que no quede halo
    i = nd.distance_transform_edt(al < .97, return_distances=False, return_indices=True); return np.where((al < .97)[..., None], rgb[i[0], i[1]], rgb), al
def papel(rgb, al, r=8):
    q = ((r, r), (r, r)); al = np.pad(al, [(16, 16)]*2); rgb = np.pad(rgb, [(16, 16)]*2+[(0, 0)], mode='edge'); d = nd.distance_transform_edt(al < .5); M = np.clip(r+.5-d, 0, 1); M = np.clip((nd.gaussian_filter(M, 1.6)-.5)*2.4+.5, 0, 1)
    return rgb*al[..., None]+np.array([.98, .965, .93])*(1-al[..., None]), M
def guarda(rgb, al, n, alto=None, recorta=True, q=84):
    im = Image.fromarray((np.dstack([rgb, al]).clip(0, 1)*255).astype('uint8'), 'RGBA')
    if recorta: im = im.crop(im.getchannel('A').point(lambda v: 255*(v > 20)).getbbox())
    e = alto/max(im.size); w, h = im.size; im = im.resize((round(w*e), round(h*e)), Image.LANCZOS); im.save(S/f'{n}.webp', quality=q, method=6); print(n, w, h, im.size, (S/f'{n}.webp').stat().st_size//1024, 'KB')
for n, a in [('parejas', 1000), ('futbol', 1100), ('familia', 1100)]: guarda(*papel(*lee(n)), 'm-'+n, a)
for n, a in [('picnic', 620), ('tribuna', 900), ('torta', 620)]: guarda(*lee(n), 'm-'+n, a)
# globo: canasto partido en atrás y adelante, con los personajes en medio, los tres en el mismo lienzo
c, al = lee('canasto'); p = Image.new('L', (1254, 1254)); ImageDraw.Draw(p).polygon([(0, 0), (312, 0), (303, 480), (300, 575), (345, 600), (345, 682), (905, 682), (905, 600), (950, 578), (952, 480), (960, 0), (1254, 0), (1254, 1254), (0, 1254)], fill=255); fr = np.asarray(p) > 0; yy, xx = np.mgrid[0:1254, 0:1254]
guarda(c, np.where(fr, al, 0), 'm-canasto', 900, False); guarda(c, np.where(fr & (yy < 640), 0, al)*(yy < 760), 'm-canasto-atras', 900, False)
r, a = lee('mascotas'); yy, xx = np.mgrid[0:1536, 0:1024]; a = np.where((yy > 808) & (xx > 706), 0, a); r, a = papel(r, a); a[1330:] = 0
im = Image.fromarray((np.dstack([r, a]).clip(0, 1)*255).astype('uint8'), 'RGBA'); k = .97; im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS); o = Image.new('RGBA', (1254, 1254)); o.paste(im, (round(627-456*k), round(690-836*k)))
o = np.asarray(o)/255.; guarda(o[..., :3], o[..., 3], 'm-mascotas', 1000, False)

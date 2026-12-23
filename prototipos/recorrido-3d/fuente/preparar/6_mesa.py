# Luz de ventana con hojas, madera, y el dibujo separado en 8 colores (uno por lápiz). Uso: python3 6_mesa.py carpeta_img
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
S = Path(sys.argv[1]); r = np.random.default_rng(7)
# ventana: seis vidrios inclinados y ramas desenfocadas
n = 1024; im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); sk = lambda x, y: (x+.28*(y-512)+30, y)
for i in range(3):
    for j in range(3): x, y = 190+i*225, 60+j*310; d.polygon([sk(x, y), sk(x+200, y), sk(x+200, y+282), sk(x, y+282)], fill=255)
v = im.filter(ImageFilter.GaussianBlur(9)); h = Image.new('L', (n, n), 255); d = ImageDraw.Draw(h)
for x0, y0, a0, L in [(1010, 60, 2.75, 620), (980, 420, 2.95, 430), (60, 1000, -.75, 520)]:
    x, y, a = x0, y0, a0
    for k in range(int(L/26)):
        x += 26*np.cos(a); y += 26*np.sin(a); a += r.normal(0, .07)
        for l in (-1, 1):
            t = a+l*(.75+r.random()*.4); w = 62+r.random()*46; q = np.linspace(0, 1, 14); an = 17*np.sin(q*np.pi)**.8; c, s = np.cos(t), np.sin(t)
            d.polygon([(x+w*u*c-g*s, y+w*u*s+g*c) for u, g in zip(q, an)]+[(x+w*u*c+g*s, y+w*u*s-g*c) for u, g in zip(q[::-1], an[::-1])], fill=0)
h = np.asarray(h.filter(ImageFilter.GaussianBlur(11)))/255.; g = np.asarray(v)/255.*(.12+.88*h); yy, xx = np.mgrid[-1:1:n*1j, -1:1:n*1j]; g = .30+.70*g; g *= np.clip((1.02-np.hypot(xx, yy))*6, 0, 1)
c = np.dstack([g, g*.985, .93*g+.05*(1-g)]); Image.fromarray((c.clip(0, 1)*255).astype('uint8')).resize((640, 640), Image.LANCZOS).save(S/'ventana.webp', quality=80)
# madera de la repisa
w, hh = 1024, 256; y, x = np.mgrid[0:hh, 0:w]; q = nd.gaussian_filter(r.normal(size=(hh, w)), (2.2, 60)); q /= q.std(); q2 = nd.gaussian_filter(r.normal(size=(hh, w)), (.7, 26)); q2 /= q2.std(); u = .5+.5*np.sin((y/9.+q*1.5)); m = .74+.16*u+.05*q2
Image.fromarray((np.dstack([m*1.0, m*.985, m*.96]).clip(0, 1)*255).astype('uint8')).save(S/'madera.webp', quality=78)
# dibujo en 8 colores: cada punto va al lápiz más parecido, en el orden en que se pinta
LAPICES = ['#3b82d6', '#9dbbe0', '#b3201c', '#f0861a', '#7d7748', '#4b2513', '#d98d5c', '#e6b566']
def aL(v):
    l = np.where(v > .04045, ((v+.055)/1.055)**2.4, v/12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]])/[.9505, 1, 1.089]; g = np.cbrt(np.maximum(l, .0089)); return np.stack([116*g[..., 1]-16, 500*(g[..., 0]-g[..., 1]), 200*(g[..., 1]-g[..., 2])], -1)
a = np.asarray(Image.open(S/'H-globo-golden.webp').convert('RGB').resize((320, 400), Image.LANCZOS))/255.; a = np.dstack([nd.gaussian_filter(a[..., i], 1.8) for i in range(3)])
p = np.array([[int(c[i:i+2], 16)/255 for i in (1, 3, 5)] for c in LAPICES])[None]; W = np.array([.8, 1.1, 1.1]); f, q = aL(a)*W, aL(p)[0]*W
e = np.argmin(((f[:, :, None]-q[None, None])**2).sum(-1), -1); v = np.stack([nd.gaussian_filter((e == i).astype(float), 3.2) for i in range(8)]); e = v.argmax(0)
print([round((e == i).mean(), 3) for i in range(8)]); Image.fromarray((e*30).astype('uint8')).save(S/'zonas.webp', lossless=True)

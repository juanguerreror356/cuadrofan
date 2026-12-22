"""Corto animado sin voz: "3.000 fotos de Lucas". Animación, música y efectos 100 % propios (Skia + síntesis).
Uso: python3 tools/corto_lucas.py [--cuadros t1,t2,…  hoja.png]   |   sin argumentos: render completo"""
import math, subprocess, sys, wave
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import skia
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from elenco import *

R = Path(__file__).resolve().parent.parent
W, H, FPS, SR = 1080, 1920, 30, 44100
DUR = 36.0
RGBA = skia.kRGBA_8888_ColorType
TF = {}


def fte(tam, peso=900):
    k = ('u', peso)
    if k not in TF:
        base = skia.Typeface.MakeFromFile(str(R / 'tools/fuentes/Unbounded.ttf'))
        Co = skia.FontArguments.VariationPosition.Coordinate
        tag = int.from_bytes(b'wght', 'big')
        fa = skia.FontArguments(); fa.setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([Co(tag, peso)])))
        TF[k] = base.makeClone(fa)
    f = skia.Font(TF[k], tam); f.setEdging(skia.Font.Edging.kAntiAlias); return f


def s01(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pr(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def sm(t, a, b): return s01((t - a) / (b - a))
def back(x, k=1.9): x = min(1, max(0, x)); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def res(t, f=9, d=5): return math.exp(-d * t) * math.sin(f * t) if t > 0 else 0   # muelle amortiguado
def mez(a, b, u): return a + (b - a) * u
def kf(t, K):
    if t <= K[0][0]: return K[0][1]
    for (a, v), (b, w) in zip(K, K[1:]):
        if t <= b:
            u = s01((t - a) / (b - a)) if b > a else 1
            return tuple(mez(x, y, u) for x, y in zip(v, w)) if isinstance(v, tuple) else mez(v, w, u)
    return K[-1][1]
def parpadeo(t, per=2.9, f=0): x = (t + f) % per; return abs(x - .08) / .08 if x < .16 else 1


def rotulo(c, lineas, t, y, tam=76, sale=99):
    """Texto grande que entra palabra por palabra con rebote. lineas: [[(palabra, resaltada)…]…]"""
    if t < 0 or t > sale: return
    k = 0
    for j, li in enumerate(lineas):
        f = fte(tam); esp = tam * .3; an = sum(f.measureText(p) for p, _ in li) + esp * (len(li) - 1)
        q = min(1, 950 / an); x = W / 2 - an * q / 2
        for p, r in li:
            w = f.measureText(p); u = back((t - k * .07 + .1) / .22); k += 1
            if u > 0.02:
                c.save(); c.translate(x + w * q / 2, y + j * tam * 1.16); c.scale(q * u, q * u); c.translate(-w / 2, tam * .36)
                so = trazo(20, (30, 12, 46), 150); so.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); c.drawString(p, 0, 8, f, so)
                c.drawString(p, 0, 0, f, trazo(17, (43, 20, 62))); c.drawString(p, 0, 0, f, rell((255, 206, 64) if r else (255, 250, 240))); c.restore()
            x += (w + esp) * q
def T(s):
    out, on = [], False
    for l in s.split('|'):
        li = []
        for p in l.split():
            on = on or p.startswith('*'); li.append((p.replace('*', ''), on)); on = on and '*' not in p[1:]
        out.append(li)
    return out


# ------------------------------------------------------------ escenarios (en caché)
CACHE = {}
def img(k, fn, w=W, h=H):
    if k not in CACHE:
        s = skia.Surface(w, h)
        with s as c: c.clear(0); fn(c)
        CACHE[k] = s.makeImageSnapshot()
    return CACHE[k]
SAM = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def pinta(c, im, x=0, y=0, w=None, h=None, p=None): c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w or im.width(), h or im.height()), SAM, p)
def desenf(k, base, s):
    def f(c):
        p = skia.Paint(ImageFilter=skia.ImageFilters.Blur(s, s, skia.TileMode.kClamp)); c.drawImage(base, 0, 0, skia.SamplingOptions(), p)
    return img(k, f, base.width(), base.height())
def caja(c, x, y, x2, y2, r, p, w=6, l=LINEA):
    q = skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, y, x2, y2), r, r)); forma(c, q, p, w, l)


FX, FY = 200, 200   # margen extra alrededor del encuadre para mover la cámara
def fondo_sala(noche):
    def f(c):
        c.translate(FX, FY)
        c.drawRect(skia.Rect.MakeLTRB(-200, -200, 1280, 1400), degr((0, -200), (900, 1400), [(255, 226, 172), (246, 190, 128), (226, 150, 104)]))
        for x in range(-200, 1300, 92):
            c.drawRect(skia.Rect.MakeLTRB(x, -200, x + 40, 1330), rell((255, 246, 214), 46))
        # ventana
        ci = [(18, 26, 62), (44, 62, 116)] if noche else [(120, 206, 250), (226, 246, 255)]
        caja(c, 40, 190, 430, 800, 26, rell((255, 250, 238)), 7); c.save(); c.clipRect(skia.Rect.MakeLTRB(66, 216, 404, 774))
        c.drawRect(skia.Rect.MakeLTRB(66, 216, 404, 774), degr((0, 216), (0, 774), ci))
        mon = [(30, 44, 84), (22, 32, 66)] if noche else [(126, 192, 140), (86, 160, 116)]
        c.drawPath(curva([(40, 640), (130, 540), (230, 620), (330, 520), (440, 610), (460, 800), (20, 800)]), rell(mon[0])); c.drawPath(curva([(40, 720), (170, 640), (300, 710), (440, 650), (460, 820), (20, 820)]), rell(mon[1]))
        for i in range(16):  # casitas de la ciudad
            x = 70 + i * 21; h = 20 + (i * 37 % 46); c.drawRect(skia.Rect.MakeLTRB(x, 774 - h, x + 17, 774), rell((54, 50, 90) if noche else (232, 150, 110)))
            c.drawRect(skia.Rect.MakeLTRB(x + 5, 780 - h, x + 11, 788 - h), rell((255, 214, 110) if noche and i % 3 else (255, 238, 210)))
        c.restore(); c.drawLine(235, 216, 235, 774, trazo(16, (255, 250, 238))); c.drawLine(66, 480, 404, 480, trazo(16, (255, 250, 238)))
        caja(c, 14, 790, 456, 828, 12, degr((0, 790), (0, 828), [(255, 252, 244), (226, 204, 180)]), 6)
        for l, x in ((-1, 30), (1, 440)):
            forma(c, curva([(x - 74, 130), (x + 74, 130), (x + 58 - l * 14, 430), (x + 66 - l * 10, 850), (x - 66 - l * 10, 850), (x - 58 - l * 14, 430)]), degr((x - 70, 0), (x + 70, 0), [(236, 104, 84), (250, 140, 108), (200, 72, 70)]), 6, (110, 34, 40))
            for d in (-26, 10, 36): c.drawPath(curva([(x + d, 150), (x + d - l * 8, 480), (x + d - l * 6, 830)], False), trazo(5, (170, 54, 58), 130))
        c.drawLine(-60, 128, 540, 128, trazo(20, (120, 72, 50)))
        # repisa y planta
        caja(c, 640, 520, 1010, 552, 8, degr((0, 520), (0, 552), [(186, 116, 74), (134, 76, 50)]), 6)
        for i, (w, h, co) in enumerate(((34, 120, (240, 96, 76)), (28, 142, (255, 200, 84)), (40, 108, (86, 168, 160)), (30, 130, (118, 84, 190)))):
            x = 668 + i * 44; caja(c, x, 520 - h, x + w, 520, 5, rell(co), 5); c.drawLine(x + 8, 540 - h, x + w - 8, 540 - h, trazo(5, (255, 246, 226)))
        caja(c, 884, 446, 972, 520, 14, degr((884, 0), (972, 0), [(250, 244, 232), (214, 196, 176)]), 5)
        for a, L in ((-64, 96), (-34, 128), (-4, 140), (28, 124), (60, 92)):
            c.save(); c.translate(928, 450); c.rotate(a); forma(c, curva([(0, 0), (-22, -L * .55), (0, -L), (22, -L * .55)]), degr((-20, 0), (20, 0), [(124, 190, 108), (60, 128, 84)]), 5, (34, 82, 58)); c.restore()
        # sofá
        c.drawOval(skia.Rect.MakeLTRB(-120, 1480, 1200, 1800), rell((90, 40, 40), 60))
        for x in (-70, 545): caja(c, x, 860, x + 605, 1560, 84, degr((0, 860), (0, 1480), [(148, 112, 240), (108, 74, 206), (82, 52, 168)]), 7, (52, 30, 110))
        for x in (-70, 545): c.drawPath(curva([(x + 90, 906), (x + 300, 890), (x + 520, 906)], False), trazo(9, (190, 164, 255), 120))
        caja(c, -90, 1440, 1170, 1720, 60, degr((0, 1440), (0, 1660), [(160, 126, 248), (112, 78, 212)]), 7, (52, 30, 110))
        caja(c, 850, 1130, 1130, 1400, 60, degr((850, 1130), (1130, 1400), [(255, 214, 110), (240, 160, 70)]), 6, (130, 74, 34))
    return img(('sala', noche), f, W + 2 * FX, H + 2 * FY)
def fondo(c, noche=False, blur=0):
    b = fondo_sala(noche); b = desenf(('salab', noche, blur), b, blur) if blur else b; c.drawImage(b, -FX, -FY)
def mesa(c, taza=True):
    c.save(); p = skia.Paint(ImageFilter=skia.ImageFilters.Blur(3, 3)); c.saveLayer(None, p)
    caja(c, -60, 1655, 1140, 2160, 46, degr((0, 1655), (0, 1900), [(214, 140, 90), (160, 92, 60), (120, 64, 46)]), 7, (80, 40, 30)); c.drawLine(0, 1682, 1080, 1682, trazo(9, (255, 208, 156), 130))
    if taza: caja(c, 918, 1560, 1020, 1690, 24, degr((918, 0), (1020, 0), [(255, 236, 200), (236, 176, 90)]), 6)
    c.restore(); c.restore()


def luz(c, noche, t):
    if noche:
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=C((112, 124, 200)), BlendMode=skia.BlendMode.kMultiply))
        p = radial((235, 520), 900, [(120, 160, 255), (60, 80, 180), (0, 0, 0)], [90, 40, 0]); p.setBlendMode(skia.BlendMode.kPlus); c.drawRect(skia.Rect.MakeWH(W, H), p)
    else:
        for i, (a, b) in enumerate(((60, 240), (270, 430))):
            q = skia.Path(); q.moveTo(a, 250); q.lineTo(b, 250); q.lineTo(b + 620, 1920); q.lineTo(a + 480, 1920); q.close()
            p = degr((a, 250), (a + 560, 1700), [(255, 244, 200), (255, 220, 150), (255, 200, 120)]); p.setAlpha(34 + int(6 * math.sin(t * 1.3 + i))); p.setBlendMode(skia.BlendMode.kPlus)
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)); c.drawPath(q, p)
        for i in range(16):
            x = (i * 137 + t * 13 * (1 + i % 3)) % 900 + 60; y = 400 + (i * 211 + 40 * math.sin(t * .6 + i)) % 1100; elipse(c, x, y, 3 + i % 3, 3 + i % 3, rell((255, 250, 220), 90 + int(60 * math.sin(t * 2 + i))))
def vineta(c, a=110): c.drawRect(skia.Rect.MakeWH(W, H), radial((W / 2, H / 2), 1180, [(30, 8, 40)] * 3, [0, 0, a]))
def lluvia(c, t):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(66, 216, 404, 774))
    for i in range(46):
        x = 60 + (i * 83) % 370; y = 180 + (i * 131 + t * 900) % 640; c.drawLine(x, y, x - 8, y + 44, trazo(3, (190, 214, 255), 120))
    c.restore()


# ------------------------------------------------------------ objetos
def carga_arte():
    a = np.array(Image.open(R / 'web_preview/assets/images-cuadros-art-globo-golden.webp').convert('RGBA')); return skia.Image.fromarray(a, colorType=RGBA)
def arte(): 
    if 'arte' not in CACHE: CACHE['arte'] = carga_arte()
    return CACHE['arte']
def marco(c, an, brillo=-1):
    """Cuadro 20×25 con marco blanco y vidrio, centrado en el origen."""
    al = an * 1.25; b = an * .07
    so = rell((40, 14, 40), 120); so.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, an * .05)); c.drawRect(skia.Rect.MakeXYWH(-an / 2 + an * .03, -al / 2 + an * .06, an, al), so)
    c.drawRect(skia.Rect.MakeXYWH(-an / 2, -al / 2, an, al), degr((-an / 2, -al / 2), (an / 2, al / 2), [(255, 255, 255), (244, 240, 234), (214, 206, 200)])); c.drawRect(skia.Rect.MakeXYWH(-an / 2, -al / 2, an, al), trazo(max(3, an * .008), (150, 130, 126)))
    r = skia.Rect.MakeLTRB(-an / 2 + b, -al / 2 + b, an / 2 - b, al / 2 - b); A = arte(); e = max(r.width() / A.width(), r.height() / A.height()); sw, sh = r.width() / e, r.height() / e
    c.drawImageRect(A, skia.Rect.MakeXYWH((A.width() - sw) / 2, (A.height() - sh) / 2, sw, sh), r, SAM, skia.Paint(), skia.Canvas.kFast_SrcRectConstraint); c.drawRect(r, trazo(max(2, an * .008), (120, 100, 100), 150))
    c.save(); c.clipRect(r)
    if 0 <= brillo <= 1:
        x = mez(-an, an, brillo); q = skia.Path(); q.moveTo(x, -al); q.lineTo(x + an * .26, -al); q.lineTo(x - an * .3, al); q.lineTo(x - an * .56, al); q.close(); p = rell((255, 255, 255), 120); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, an * .02)); c.drawPath(q, p)
    c.restore()


def foto_vieja():
    """La única foto que quedó: torcida y borrosa, pero están los dos."""
    def esc(c):
        c.drawRect(skia.Rect.MakeWH(800, 1000), degr((0, 0), (0, 1000), [(150, 214, 246), (236, 244, 214), (130, 184, 112)]))
        for x, y, r in ((90, 420, 170), (330, 380, 130), (720, 400, 190)): elipse(c, x, y, r, r, (112, 170, 104))
        c.save(); c.translate(400, 520); c.rotate(-13); c.translate(-400, -520)
        c.save(); c.translate(225, 1120); c.scale(.95, .95); dueno(c, dict(boca='rie', ojo=0, feliz=1, gira=(.5, .1), ladea=9, mano_i=(-420, -260), mano_d=(300, -160))); c.restore()
        c.save(); c.translate(630, 1100); c.scale(1.02, 1.02); perro(c, dict(boca=1, lengua=1, lengua_x=34, gira=(-.6, -.2), ojo_i=0, feliz=1, ladea=9, oreja=4)); c.restore(); c.restore()
    b = img('fv0', esc, 800, 1000)
    def f(c):
        c.clear(C((250, 246, 236))); c.save(); c.clipRect(skia.Rect.MakeLTRB(34, 34, 766, 966)); c.drawImage(b, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(11, 4)))
        c.drawRect(skia.Rect.MakeWH(800, 1000), skia.Paint(Color=C((255, 226, 178)), BlendMode=skia.BlendMode.kMultiply)); c.restore()
        for q in ([(0, 360), (260, 330), (520, 400), (800, 350)], [(470, 0), (440, 300), (500, 640), (450, 1000)], [(800, 700), (560, 740), (300, 690)]):
            c.drawPath(curva(q, False), trazo(7, (255, 255, 250), 170)); c.save(); c.translate(3, 5); c.drawPath(curva(q, False), trazo(4, (120, 90, 70), 110)); c.restore()
        p = skia.Path(); p.moveTo(690, 0); p.lineTo(800, 110); p.lineTo(800, 0); p.close(); c.drawPath(p, skia.Paint(BlendMode=skia.BlendMode.kClear)); q = skia.Path(); q.moveTo(690, 0); q.lineTo(800, 110); q.lineTo(704, 100); q.close(); c.drawPath(q, rell((226, 214, 196)))
    return img('fv', f, 800, 1000)


def telefono(c, an, pantalla, rot=False):
    al = an * 2.05; caja(c, -an / 2, -al / 2, an / 2, al / 2, an * .15, degr((-an / 2, 0), (an / 2, 0), [(70, 72, 96), (26, 26, 40)]), an * .02, (14, 14, 24))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-an * .45, -al / 2 + an * .06, an * .45, al / 2 - an * .06), an * .1, an * .1); c.save(); c.clipRRect(r, True); pantalla(c, an, al)
    if rot:
        for i in range(13):
            a = i * .483 + .2; pts = [(an * .1, -al * .1)]
            for k in range(1, 5): pts.append((an * .1 + math.cos(a + .22 * (-1) ** k * (i % 3 - .6)) * an * .33 * k, -al * .1 + math.sin(a + .16 * (-1) ** (k + i)) * an * .33 * k))
            for p, q in zip(pts, pts[1:]): c.drawLine(*p, *q, trazo(an * .012, (236, 244, 255), 220))
        for k in (.18, .34, .55):
            c.drawPath(curva([(an * .1 + math.cos(j * .7) * an * k * (1 + .2 * (j % 2)), -al * .1 + math.sin(j * .7) * an * k * (1 + .2 * (j % 2))) for j in range(9)]), trazo(an * .008, (236, 244, 255), 170))
    c.restore()


def polaroid(k, dib, et):
    def f(c):
        c.translate(60, 60); so = rell((30, 10, 40), 110); so.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18)); c.drawRect(skia.Rect.MakeXYWH(10, 18, 760, 960), so)
        c.drawRect(skia.Rect.MakeWH(760, 960), degr((0, 0), (760, 960), [(255, 255, 252), (238, 230, 218)])); c.save(); c.clipRect(skia.Rect.MakeLTRB(40, 40, 720, 780)); dib(c); c.restore()
        f_ = fte(60, 700); f_.setSize(min(60, 60 * 660 / f_.measureText(et))); c.drawString(et, 380 - f_.measureText(et) / 2, 892, f_, rell((64, 30, 76)))
    return img(('pol', k), f, 880, 1080)
def bg(c, z=.8, dx=0): c.save(); c.scale(z, z); c.translate(dx, -420); fondo(c, False, 14); c.restore()
def capa_blur(c, sx, sy, fn): c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(sx, sy))); fn(); c.restore()
def P1(c):
    bg(c); 
    def d(): c.save(); c.translate(400, 1010); c.scale(1.45, 1.45); perro(c, dict(ojo=0, boca=1, lengua=.9, lengua_x=-60, ladea=-19, oreja_i=95, oreja_d=70, cab_aplasta=.13, ceja_inc=-18)); c.restore()
    capa_blur(c, 17, 1.5, d)
def P2(c): bg(c, .8, -200); c.save(); c.translate(380, 1050); c.scale(1.5, 1.5); perro(c, dict(ojo_i=.36, ojo_d=.62, mira=(-.2, -.9), boca=.22, lengua=.8, lengua_x=50, ladea=6, cab_aplasta=.04)); c.restore()
def P3(c):
    bg(c, .8, -100)
    def d():
        c.save(); c.translate(705, 800)
        salchicha(c, [(-90, -300), (-240, -360), (-330, -470), (-310, -600)], [44, 56, 60, 18], degr((0, -300), (-300, -600), [ORO_O, ORO, CREMA]), 7, LP)
        forma(c, curva([(-150, -330), (0, -400), (240, -380), (240, 0), (-60, 0), (-170, -140)]), radial((-40, -260), 330, [ORO_L, ORO, ORO_O]), 7, LP); elipse(c, -84, -8, 80, 38, CREMA, 7, LP); c.restore()
    capa_blur(c, 13, 1, d)
def P4(c):
    c.drawRect(skia.Rect.MakeWH(800, 800), rell(ORO)); c.save(); c.translate(380, 2010); c.scale(4.2, 4.2); perro(c, dict(mira=(0, .8), boca=.2, lengua=.3)); c.restore()
def P5(c): bg(c, .9, -260); c.save(); c.translate(380, 470); c.scale(1.35, 1.35); gato(c); c.restore()
POL = [('estornudo', P1, 'estornudó'), ('parpadeo', P2, 'parpadeó'), ('fue', P3, 'se fue'), ('cerca', P4, 'muy cerca'), ('gato', P5, 'este ni es Lucas')]


def visor(c, t, n, dispara):
    for sx in (0, 1):
        for sy in (0, 1):
            x, y = (90, 990)[sx], (610, 1500)[sy]; d = 1 - 2 * sx; e = 1 - 2 * sy; c.drawPath(curva([(x + d * 90, y), (x, y), (x, y + e * 90)], False) if 0 else esquina(x, y, d, e), trazo(9, (255, 255, 255), 235))
    c.drawRect(skia.Rect.MakeLTRB(0, 1660, W, H), rell((16, 10, 24), 150)); k = 1 - .16 * dispara
    elipse(c, W / 2, 1786, 78 * k, 78 * k, trazo(9, (255, 255, 255))); elipse(c, W / 2, 1786, 60 * k, 60 * k, (255, 255, 255))
    f = fte(34, 700); caja(c, 90, 1748, 250, 1824, 22, rell((255, 255, 255), 50), 0); c.drawString(n, 170 - f.measureText(n) / 2, 1798, f, rell((255, 255, 255)))
def esquina(x, y, d, e): p = skia.Path(); p.moveTo(x + d * 90, y); p.lineTo(x, y); p.lineTo(x, y + e * 90); return p
def destello(c, t): 
    if 0 <= t < .3: c.drawRect(skia.Rect.MakeWH(W, H), rell((255, 255, 255), int(245 * (1 - t / .3) ** 1.5)))
def onoma(c, s, x, y, t, rot, tam=120):
    if t < 0 or t > .62: return
    u = back(t / .14, 3); a = 255 if t < .45 else int(255 * (.62 - t) / .17); f = fte(tam); w = f.measureText(s); c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    p = skia.Path()
    for i in range(24):
        r = (1.2 if i % 2 else .86); q = (math.cos(i * math.pi / 12) * w * .72 * r, math.sin(i * math.pi / 12) * tam * 1.15 * r); p.moveTo(*q) if i == 0 else p.lineTo(*q)
    p.close(); c.drawPath(p, rell((255, 206, 64), a)); c.drawPath(p, trazo(9, (43, 20, 62), a)); c.drawString(s, -w / 2, tam * .36, f, trazo(18, (43, 20, 62), a)); c.drawString(s, -w / 2, tam * .36, f, rell((255, 255, 255), a)); c.restore()
def corazon(c, x, y, s, rot=0, a=255):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); p = skia.Path(); p.moveTo(0, .9); p.cubicTo(-1.5, -.1, -.9, -1.1, 0, -.4); p.cubicTo(.9, -1.1, 1.5, -.1, 0, .9); p.close()
    c.drawPath(p, degr((0, -.8), (0, .9), [(255, 110, 110), (230, 44, 66)])) if a == 255 else c.drawPath(p, rell((240, 70, 80), a)); c.drawPath(p, trazo(.13, (110, 14, 34), a)); c.restore()
def camara(c, x, y, z, rot=0): c.translate(W / 2, H / 2); c.rotate(rot); c.scale(z, z); c.translate(-x, -y)


# ------------------------------------------------------------ PELÍCULA
def respira(t): return 3 * math.sin(t * 2.4)
MAN, DOG = (330, 1640), (790, 1612)


def e1(c, t):          # 0–2 posa perfecto… y estornuda justo en el clic
    a = sm(t, .95, 1.55); g = pr(t, 1.72, 1.86); temb = a * 5 * math.sin(t * 70) * (1 - g)
    c.save(); camara(c, 540, 1080, 1.0 + .05 * t + .05 * a); fondo(c, False, 9)
    e = dict(boca=mez(.3, .06, a) + g * .94, lengua=mez(.5, 0, a) + g, ojo=mez(1, .3, a) * (1 - g), ladea=kf(t, [(0, -7), (.5, 6), (.9, 4), (1.6, 9), (1.8, -15)]), cab=(temb, mez(0, -26, a) + g * 92), cab_aplasta=-.06 * a + .16 * g,
             oreja=6 * math.sin(t * 5) + 10 * a + 80 * g, cola=22 * math.sin(t * 15) * (1 - a), gira=(0, mez(0, -.8, a) + 1.5 * g), ceja=14 * a, ceja_inc=12 * a, respira=respira(t) + 12 * a, mira=(0, -.2 - .5 * a), aplasta=-.03 * a + .08 * g)
    c.save(); c.translate(540, 1600); c.scale(1.42, 1.42); perro(c, e); c.restore(); c.restore(); luz(c, False, t); vineta(c)
    if g > 0:
        for i in range(12): u = pr(t, 1.74, 2.0 + i * .01); ang = math.pi * (.12 + .76 * i / 11); elipse(c, 540 + math.cos(ang) * 620 * u, 1190 + math.sin(ang) * 460 * u, 9 + i % 4 * 3, 9 + i % 4 * 3, rell((214, 240, 255), 220))
    visor(c, t, '2.996', pr(t, 1.8, 1.9)); rotulo(c, T('3.000 fotos|de *Lucas*'), t + .4, 350, 92, 1.9)
    onoma(c, '¡ACHÍS!', 540, 1440, t - 1.72, -7, 124)


def e2(c, t):          # 2–8 las fotos malas caen al ritmo
    c.drawRect(skia.Rect.MakeWH(W, H), radial((540, 1000), 1200, [(146, 98, 246), (84, 44, 190), (44, 20, 112)])); 
    for i in range(12):
        c.save(); c.translate(540, 1020); c.rotate(i * 30 + t * 7); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1500); q.lineTo(130, -1500); q.close(); c.drawPath(q, rell((255, 255, 255), 13)); c.restore()
    ang = (-5, 6, -8, 4, -3); off = ((-16, 0), (24, 16), (-22, 22), (18, -4), (0, 10)); n = int(t)
    tem = 13 * math.exp(-9 * (t % 1)) if t < 5 else 0; c.translate(tem * math.sin(t * 90), tem * math.cos(t * 77))
    for i in range(min(5, n + 1)):
        u = t - i; k = 1 + .75 * (1 - s01(u / .13)) if u < .13 else 1 - .05 * res(u - .13, 26, 11); z = 1.03 * k * (1 + .012 * u if i == n or i == 4 else 1)
        c.save(); c.translate(540 + off[i][0], 1050 + off[i][1]); c.rotate(ang[i] + 9 * (1 - s01(u / .16))); c.scale(z, z); pinta(c, polaroid(*POL[i]), -440, -540); c.restore()
    c.resetMatrix(); vineta(c, 90); rotulo(c, T('En ninguna|*sale bien*'), t - .15, 345, 84); destello(c, t % 1 if t < 5 else 9)


def duo(c, t, m, d, noche=False, cam=(540, 1100, 1), objeto=None, foto=None, atras=None, sin_perro=False, frente=None):
    c.save(); camara(c, cam[0] + 14, cam[1] + 12, cam[2] * 1.12); fondo(c, noche)
    if noche: lluvia(c, t)
    for x, y, r in ((MAN[0], MAN[1] - 20, 250), (DOG[0], DOG[1] - 4, 210)): elipse(c, x, y, r, 40, rell((40, 14, 80), 80))
    if atras: atras(c)
    c.save(); c.translate(*MAN); dueno(c, m, objeto); c.restore()
    if not sin_perro:
        c.save(); c.translate(DOG[0] + d.get('x', 0), DOG[1] + d.get('y', 0)); c.scale(1.02, 1.02); perro(c, d, foto); c.restore()
    if frente: frente(c)
    mesa(c); c.restore(); luz(c, noche, t); vineta(c, 150 if noche else 100)


def galeria(c, an, al): 
    c.drawRect(skia.Rect.MakeLTRB(-an, -al, an, al), rell((255, 250, 244)))
    for i in range(12): 
        x, y = -an * .43 + (i % 3) * an * .29, -al * .42 + (i // 3) * an * .4; c.drawRect(skia.Rect.MakeXYWH(x, y, an * .27, an * .37), rell([(255, 200, 110), (150, 210, 240), (240, 140, 120), (170, 140, 240)][i % 4])); elipse(c, x + an * .13, y + an * .2, an * .07, an * .08, ORO)
def e3(c, t):          # 8–12.4 se ríe, se le resbala, cámara lenta, crash
    if t < 1.75:
        re = 5 * abs(math.sin(t * 11)) * (t < 1.0); sl = sm(t, 1.0, 1.15); fx, fy = 100 * sl * math.sin(t * 28) * .4, -150 * sl * abs(math.sin((t - 1) * 8.2)); s = t > 1.0
        px, py = 20 + (sl * 130) + fx, -250 + fy
        def cel(c): c.save(); c.translate(px, py); c.rotate(-8 + (t - 1.0) * 420 if s else -6 + re * .5); telefono(c, 128, galeria); c.restore()
        m = dict(boca='rie' if not s else 'grita', ojo=0 if not s and t % 1.4 > .5 else 1, feliz=1, gira=(.15 + .4 * sl, .5 - .8 * sl), mira=(.4 * sl, .8 - sl), cab=(0, re), hombros=-re * 1.4, ladea=4 * math.sin(t * 6) * (1 - sl), ceja=22 * sl, pupila=1 - .3 * sl, respira=respira(t),
                 mano_i=(mez(-22, px - 120, sl), mez(-170, py + 90, sl)) + ((20 * math.sin(t * 30), 'abierta') if s else ()), mano_d=(mez(66, px + 110, sl), mez(-170, py + 60, sl)) + ((20 + 20 * math.cos(t * 30), 'abierta') if s else ()))
        d = dict(boca=.45 if not s else .05, lengua=.6 if not s else 0, gira=(-.6, -.15 - .3 * sl), mira=(-.8, .1 - .5 * sl), cola=20 * math.sin(t * 13) * (1 - sl), oreja=5 * math.sin(t * 7) + 16 * sl, ladea=-5 - 4 * sl, ceja=12 * sl, respira=respira(t), ojo=parpadeo(t, 2.3))
        duo(c, t, m, d, cam=(540, 1130 - 10 * t, 1.03 + .03 * t), objeto=cel)
        if s: onoma(c, '¡UY!', 540, 560, t - 1.05, -8, 130)
        if t < .9: rotulo(c, T('Hasta que|*un día…*'), t, 350, 84)
    elif t < 2.75:     # cámara lenta
        u = pr(t, 1.75, 2.75); c.save(); camara(c, 540, 960 - 260 * u, 1.3); fondo(c, False, 18); c.restore(); c.drawRect(skia.Rect.MakeWH(W, H), rell((60, 24, 110), 90))
        for i in range(18): x = (i * 191) % 1080; y = (i * 317 - t * 2300) % 2300 - 200; c.drawLine(x, y, x, y + 260 + i % 4 * 80, trazo(6 + i % 3 * 3, (255, 255, 255), 60))
        c.save(); c.translate(540 + 26 * math.sin(u * 6), mez(560, 1240, u ** 1.4)); c.rotate(-30 + 150 * u); c.scale(max(.12, abs(math.cos(u * 4.6))), 1); telefono(c, 400, galeria); c.restore(); vineta(c, 170)
        rotulo(c, T('nooo…'), t - 1.85, 380, 80)
    else:              # crash
        u = t - 2.75; k = 46 * math.exp(-7 * u); c.drawRect(skia.Rect.MakeWH(W, H), degr((0, 0), (0, H), [(134, 82, 60), (84, 46, 42)])); c.save(); c.translate(k * math.sin(t * 95), k * math.cos(t * 83))
        for y in range(-100, 2000, 210): c.drawLine(-60, y, 1140, y + 30, trazo(9, (62, 30, 30), 170)); c.drawLine(200 + y * 7 % 700, y, 200 + y * 7 % 700, y + 210, trazo(7, (62, 30, 30), 150))
        ap = u > .75 and not (.95 < u < 1.02)
        def pan(c, an, al):
            c.drawRect(skia.Rect.MakeLTRB(-an, -al, an, al), rell((16, 12, 26) if ap else (40, 60, 120)))
            if not ap: galeria(c, an, al)
            else: f = fte(an * .5); f2 = fte(an * .13, 700); c.drawString('0', -f.measureText('0') / 2, an * .46, f, rell((255, 96, 96))); c.drawString('fotos', -f2.measureText('fotos') / 2, an * .66, f2, rell((240, 226, 240)))
        so = rell((20, 6, 16), 170); so.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)); c.save(); c.translate(540, 1030); c.rotate(-13 + 4 * res(u, 30, 9)); z = 1 + .05 * u + .3 * math.exp(-16 * u); c.scale(z, z); c.drawRoundRect(skia.Rect.MakeXYWH(-240, -480, 520, 1040), 80, 80, so); telefono(c, 500, pan, True); c.restore()
        for i in range(16):
            an = i * .39 + .2; r = 250 + 900 * (1 - math.exp(-4 * u)) * (.5 + i % 5 * .13); c.save(); c.translate(540 + math.cos(an) * r * .8, 1030 + math.sin(an) * r + 300 * u * u); c.rotate(i * 50 + u * 500); q = skia.Path(); q.moveTo(-15, 11); q.lineTo(17, 6); q.lineTo(0, -21); q.close(); c.drawPath(q, rell((206, 232, 255), int(230 * (1 - pr(u, .6, 1.3))))); c.restore()
        c.restore(); vineta(c, 190); destello(c, u * 1.8); onoma(c, '¡CRASH!', 540, 440, u, -6, 112)


def foto_boca(an=230):
    def f(c): c.save(); c.translate(0, 80); c.rotate(4); pinta(c, foto_vieja(), -an / 2, -40, an, an * 1.25); c.restore()
    return f
def e4(c, t):          # 12.4–20 noche. Lucas la encuentra
    baja = sm(t, 1.7, 1.95); sube = back(pr(t, 3.3, 3.62), 2.2); y = 780 * baja * (1 - sube); tiene = t > 2.5
    ve = sm(t, 4.1, 4.4); so = sm(t, 5.0, 5.5)
    toma = sm(t, 5.0, 5.5)
    m = dict(boca='triste' if ve < .5 else ('o' if so < .5 else 'sonrie'), ojo=kf(t, [(0, .5), (4.05, .5), (4.3, 1)]) * (parpadeo(t, 3.3, 1.1) if t < 4 or t > 5 else 1), parpado_inc=9 * (1 - ve), ceja_inc=kf(t, [(0, 15), (4.1, 15), (4.35, 5), (5.4, 11)]), ceja=20 * ve - 7 * so, gira=(mez(-.05, .7, ve), mez(.8, .15, ve)), mira=(mez(0, .9, ve), mez(.8, .25, ve)), cab=(12 * ve, 26 - 26 * ve), hombros=22 - 22 * ve + 4 * math.sin(t * 1.7), ladea=mez(-3, 5, ve) + 1.5 * math.sin(t * 1.2), pupila=1 - .22 * ve + .2 * so, respira=respira(t * .7),
             mano_i=(-46, -84), mano_d=(mez(52, 270, toma), mez(-84, -250, toma)) + ((35, 'abierta') if t > 4.9 else ()))
    pat = kf(t, [(0, 0), (.7, 0), (.95, 1), (1.4, 1), (1.6, 0)])
    d = dict(y=y, x=-36 * pat, boca=.04 if tiene else 0, lengua=0, gira=(kf(t, [(0, -.4), (.8, -.9), (1.35, -.9), (1.55, .5), (1.7, .5), (3.2, -.3), (4, -.7)]), kf(t, [(0, .4), (1.5, -.1), (3.3, -.35)])), mira=(kf(t, [(0, -.6), (.8, -.9), (1.4, -.9), (1.55, .9), (3.3, -.9)]), kf(t, [(0, .3), (3.3, -.35)])), ceja_inc=16 if not tiene else kf(t, [(3.4, 14), (4.6, 4)]), ceja=6 + 9 * (t > 1.4 and t < 1.7), ladea=kf(t, [(0, -8), (.9, -15), (1.4, -13), (1.6, 4), (3.6, 5), (4.6, -11)]) + 6 * res(t - 3.55, 13, 4),
             oreja=kf(t, [(0, -4), (1.4, -4), (1.55, 24), (1.7, 24), (3.3, 60), (3.7, 0)]) + 16 * res(t - 3.6, 16, 4), cola=22 * math.sin(t * 15) if t > 4 else -8, ojo=parpadeo(t, 2.6, .3), llanto=t < 1.5, pata_i=(-90 * pat, -120 * pat), aplasta=-.07 * (1 - pr(t, 3.3, 3.6)) * (t > 3.3) + .09 * res(t - 3.58, 14, 6), respira=respira(t))
    z = kf(t, [(0, 1.0), (3.2, 1.07), (4.0, 1.07), (7.6, 1.2)]); cx = kf(t, [(0, 540), (4, 560), (7.6, 600)])
    duo(c, t, m, d, True, (cx, 1120, z), foto=foto_boca() if tiene else None)
    if 2.0 < t < 3.25:
        for i in range(3):
            u = (t * 2.6 + i / 3) % 1; c.save(); c.translate(790 + (-1) ** i * 120 * u, 1560 - 330 * math.sin(u * math.pi)); c.rotate(u * 400); [lambda: elipse(c, 0, 0, 34, 34, (240, 90, 80), 6), lambda: caja(c, -40, -14, 40, 14, 14, rell((240, 236, 226)), 6), lambda: caja(c, -26, -40, 26, 30, 10, rell((120, 190, 220)), 6)][i](); c.restore()
        mesa_l = 0
    if t > 4.3:         # luz cálida que sale de la foto
        u = sm(t, 4.3, 6); p = radial((800, 1240), 760, [(255, 206, 120), (255, 150, 70), (0, 0, 0)], [int(120 * u), int(44 * u), 0]); p.setBlendMode(skia.BlendMode.kPlus); c.drawRect(skia.Rect.MakeWH(W, H), p)
    rotulo(c, T('Las perdió|*todas*'), t - .25, 350, 88, 2.7); rotulo(c, T('Todas…|menos *una*'), t - 4.35, 350, 88)
    if t < .35: c.drawRect(skia.Rect.MakeWH(W, H), rell((10, 4, 20), int(255 * (1 - t / .35))))


def chispas(c, t, x, y, n, r, sem=0):
    for i in range(n):
        a = i * 2.399 + sem; u = (t * (.5 + i % 4 * .13) + i * .37) % 1; q = r * (.5 + u * .8); s = 24 * math.sin(u * math.pi) * (.5 + i % 3 * .35); X, Y = x + math.cos(a) * q, y + math.sin(a) * q * 1.15
        p = curva4(X, Y, s); c.drawPath(p, rell((255, 240, 176) if i % 2 else (255, 255, 255), 240))
def curva4(x, y, s): p = skia.Path(); p.moveTo(x, y - s); [p.quadTo(x, y, x + dx * s, y + dy * s) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))]; p.close(); return p
def e5(c, t):          # 20–25 de la foto borrosa al cuadro
    u = pr(t, 1.9, 2.75); rad = 1500 * u ** 1.7; al = sm(t, 3.3, 3.9)
    c.save(); camara(c, 540, 1000, 1.18); fondo(c, True, 16); c.restore(); c.drawRect(skia.Rect.MakeWH(W, H), rell((40, 20, 90), int(120 * (1 - u)))); c.drawRect(skia.Rect.MakeWH(W, H), radial((540, 1050), 1000, [(255, 190, 110), (250, 140, 90), (120, 60, 160)], [int(60 + 120 * u), int(30 + 150 * u), int(200 * u)]))
    z = mez(1.0, 1.1, pr(t, 0, 2)); c.save(); c.translate(540, 1050); c.rotate(-6 * (1 - s01(u * 1.4)) + 3 * res(t, 9, 3) + 1.5 * math.sin(t * 40) * pr(t, 1.3, 1.9) * (u == 0))
    if u < 1: c.save(); c.scale(z, z); pinta(c, foto_vieja(), -390, -487, 780, 975); c.restore()
    if u > 0:
        c.save(); q = skia.Path(); q.addCircle(0, 60, rad); c.clipPath(q, True); k = 1.1 - .06 * al + .02 * res(t - 2.75, 14, 5); c.scale(k, k); marco(c, 800, pr(t, 3.0, 3.9)); c.restore()
        if u < 1:
            for w, a in ((60, 60), (30, 120), (9, 255)): c.drawCircle(0, 60, rad, trazo(w, (255, 236, 160), a))
    c.restore()
    if t > 1.4: chispas(c, t, 540, 1050, 26, mez(260, 640, min(1, u + .2)))
    destello(c, (t - 2.5) * .8); vineta(c, 90)
    rotulo(c, T('Borrosa. Torcida.|*Perfecta.*'), t - .2, 330, 76, 1.75); rotulo(c, T('Ahora es|*su cuadro*'), t - 2.6, 330, 84)


def objeto_marco(br=-1, an=330, dx=20, y=-176):
    def f(c): c.save(); c.translate(dx, y); c.rotate(2); marco(c, an, br); c.restore()
    return f
def e6(c, t):          # 25–29 se ve a sí mismo y le ladra
    B = [1.35, 1.85]; lad = max([math.exp(-9 * (t - b)) if t >= b else 0 for b in B]); cur = sm(t, .3, .6); fel = t > 2.5; an = sm(t, 1.15, 1.3) * (t < 1.35)
    m = dict(boca='sonrie' if t < 1.4 else 'rie', ojo=0 if t > 2.2 else parpadeo(t, 3, 1), feliz=1, gira=(mez(.1, .55, cur), .1), mira=(.7 * cur, .3), ladea=4 + (4 * math.sin(t * 13) if 1.5 < t < 3 else 0), cab=(0, 6 * abs(math.sin(t * 12)) if t > 1.5 else 0), hombros=-6 * abs(math.sin(t * 12)) if t > 1.5 else 0, respira=respira(t), ceja=8 + 10 * lad, mano_i=(-176, -158, 80, 'puno'), mano_d=(214, -158, -80, 'puno'))
    d = dict(boca=.9 * lad if t < 2.5 else .8, lengua=.2 * lad if not fel else 1, lengua_x=10 * math.sin(t * 9), gira=(kf(t, [(0, 0), (.35, -.95), (2.5, -.95), (2.8, -.2)]), -.25 * lad + .05), mira=(-.85 if t < 2.6 else -.3, .25), ladea=kf(t, [(0, 0), (.5, -4), (.8, 16), (1.1, 16), (1.25, -4), (2.5, -4), (2.8, -9)]) - 9 * lad, cab=(-26 * lad + 14 * an, -20 * lad + 14 * an), aplasta=.07 * an - .07 * lad, y=-46 * lad if not fel else -34 * abs(math.sin((t - 2.5) * 9)) * math.exp(-.7 * (t - 2.5)), oreja=8 * math.sin(t * 4) + 44 * lad + (10 * math.sin(t * 18) if fel else 0), cola=26 * math.sin(t * (20 if t > 1.3 else 9)), ojo=0 if fel else 1, feliz=1 if fel else None, ceja=10, pupila=1.0, respira=respira(t))
    duo(c, t, m, d, cam=(550 + 8 * lad * math.sin(t * 80), 1130, kf(t, [(0, .96), (1.3, 1.02), (4, 1.05)])), objeto=objeto_marco(pr(t, .2, 1.0)))
    for b, r in zip(B, (9, -7)): onoma(c, '¡GUAU!', 660 if r > 0 else 600, 430, t - b, r, 92)
    if t > 2.4:
        for i in range(9): u = pr(t, 2.4 + i * .11, 3.9 + i * .11); (0 < u < 1) and corazon(c, 540 + (i * 197 % 760 - 380) + 30 * math.sin(u * 8 + i), 1200 - 760 * u, 28 + i % 3 * 13, 14 * math.sin(u * 7 + i), int(255 * min(1, 4 * (1 - u))) if u > .75 else 255)
    destello(c, t * .7)


def pose_final(t, foto=False):
    m = dict(boca='mueca' if foto else 'sonrie', ojo_i=.32 if foto else 1, ojo_d=.14 if foto else 1, mira=(0, -.9 if foto else 0), gira=(.12, -.1), ladea=6, mano_i=(-176, -158, 80, 'puno'), mano_d=(214, -158, -80, 'puno'), respira=respira(t), ceja=16 if foto else 3)
    d = dict(boca=.72, lengua=.85, gira=(-.12, -.08), ladea=-6, ojo=1, cola=20 * math.sin(t * 14), oreja=3 * math.sin(t * 5), respira=respira(t), ceja=7); return m, d
def Pfin(c): c.save(); c.translate(380, 410); c.scale(.72, .72); c.translate(-560, -1225); m, d = pose_final(0, True); duo_plano(c, m, d); c.restore()
def duo_plano(c, m, d):
    fondo(c, False, 5); c.save(); c.translate(*MAN); dueno(c, m, objeto_marco()); c.restore(); c.save(); c.translate(*DOG); perro(c, d); c.restore()
def e7(c, t):          # 29–32.5 nueva foto: ahora parpadea él
    if t < 1.5:
        m, d = pose_final(t); par = sm(t, 1.36, 1.46)
        m.update(ojo=1 - .8 * par); duo(c, t, m, d, cam=(546, 1130, .98 + .02 * t), objeto=objeto_marco()); visor(c, t, '1', pr(t, 1.35, 1.45))
        n = int(t / .45); u = t - n * .45
        if n < 3: f = fte(210); s = str(3 - n); k = back(u / .15) * (1 - .3 * pr(u, .3, .45)); w = f.measureText(s); c.save(); c.translate(540, 420); c.scale(k, k); c.drawString(s, -w / 2, 70, f, trazo(24, (43, 20, 62))); c.drawString(s, -w / 2, 70, f, rell((255, 206, 64))); c.restore()
    else:
        u = t - 1.5; c.drawRect(skia.Rect.MakeWH(W, H), radial((540, 1000), 1200, [(255, 196, 110), (246, 130, 80), (196, 70, 90)]))
        for i in range(12): c.save(); c.translate(540, 1050); c.rotate(i * 30 + t * 8); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1500); q.lineTo(130, -1500); q.close(); c.drawPath(q, rell((255, 255, 255), 24)); c.restore()
        k = 1 + .7 * (1 - s01(u / .13)); c.save(); c.translate(540, 1080); c.rotate(-4 + 3 * res(u, 16, 6)); c.scale(1.08 * k + .02 * u, 1.08 * k + .02 * u); pinta(c, polaroid('fin', Pfin, 'ahora parpadeó él'), -440, -540); c.restore(); vineta(c, 80)
        rotulo(c, T('Lucas:|*perfecto*'), u - .15, 345, 92); destello(c, u)


def logo():
    if 'logo' not in CACHE:
        a = Image.open(R / 'web_preview/assets/images-cuadrofan-logo-disc.webp').convert('RGBA'); CACHE['logo'] = skia.Image.fromarray(np.array(a), colorType=RGBA)
    return CACHE['logo']
def e8(c, t):          # 32.5–36 cierre
    c.drawRect(skia.Rect.MakeWH(W, H), radial((540, 780), 1300, [(140, 92, 244), (86, 46, 196), (42, 18, 104)]))
    for i in range(12): c.save(); c.translate(540, 700); c.rotate(i * 30 + t * 6); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1700); q.lineTo(130, -1700); q.close(); c.drawPath(q, rell((255, 255, 255), 12)); c.restore()
    for i in range(38): x = (i * 173 + 30 * math.sin(t * 2 + i)) % W; y = (i * 251 + t * (150 + i % 5 * 45)) % (H + 60) - 30; c.save(); c.translate(x, y); c.rotate(i * 40 + t * 160); c.scale(1, abs(math.cos(t * 4 + i)) + .2); c.drawRect(skia.Rect.MakeXYWH(-11, -7, 22, 14), rell([(255, 206, 64), (255, 128, 90), (90, 220, 206), (255, 255, 255)][i % 4])); c.restore()
    rotulo(c, T('¿Cuál es|*tu foto*?'), t + .1, 350, 100)
    u = back(pr(t, .15, .5)); c.save(); c.translate(540, 735); c.scale(u, u); r = 190; so = rell((20, 4, 50), 140); so.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)); c.drawCircle(0, 16, r, so); c.save(); q = skia.Path(); q.addCircle(0, 0, r); c.clipPath(q, True); pinta(c, logo(), -r, -r, 2 * r, 2 * r); c.restore(); c.restore()
    f = fte(43, 700)
    for j, s in enumerate(('Historias que sí', 'puedes enmarcar.')): a = int(255 * sm(t, .45 + j * .1, .75 + j * .1)); c.drawString(s, 540 - f.measureText(s) / 2, 1010 + j * 58, f, rell((255, 250, 240), a))
    u = back(pr(t, .8, 1.1)) * (1 + .025 * math.sin(t * 7)); c.save(); c.translate(540, 1200); c.scale(u, u); caja(c, -390, -66, 390, 66, 66, degr((0, -66), (0, 66), [(64, 224, 124), (28, 178, 88)]), 7, (12, 70, 44)); f = fte(39, 800); s = 'Escríbenos por WhatsApp'; c.drawString(s, -f.measureText(s) / 2, 14, f, rell((255, 255, 255))); c.restore()
    c.save(); c.translate(540, 1990 + 520 * (1 - back(pr(t, .5, .95), 1.3))); c.scale(1.05, 1.05); perro(c, dict(boca=.7, lengua=.9, lengua_x=8 * math.sin(t * 8), gira=(.0, -.5), mira=(0, -.7), ladea=8 * math.sin(t * 2.4), oreja=10 * math.sin(t * 4.8), cola=26 * math.sin(t * 16), ojo=parpadeo(t, 2, .2), ceja=9)); c.restore()


ESC = [(0, 2, e1), (2, 8, e2), (8, 12.4, e3), (12.4, 20, e4), (20, 25, e5), (25, 29, e6), (29, 32.5, e7), (32.5, 99, e8)]
def cuadro(t):
    s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s
    for a, b, f in ESC:
        if a <= t + 1e-6 < b:
            with s as c:
                c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); f(c, t - a); c.restoreToCount(n); c.resetMatrix()
                g = fte(23, 500); yy = 1300 if f is e8 else 1650; x = 'Historia de ficción · cuadro de ejemplo'; c.drawString(x, 540 - g.measureText(x) / 2, yy, g, trazo(5, (30, 12, 46), 150)); c.drawString(x, 540 - g.measureText(x) / 2, yy, g, rell((255, 255, 255), 225))
            break
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _trab(i): return np.ascontiguousarray(cuadro(i / FPS)).tobytes()


if __name__ == '__main__':
    if '--cuadros' in sys.argv:
        i = sys.argv.index('--cuadros'); ts = [float(x) for x in sys.argv[i + 1].split(',')]; an = 360; col = 6
        h = Image.new('RGB', (an * col, 640 * ((len(ts) + col - 1) // col)))
        for k, t in enumerate(ts): h.paste(Image.fromarray(cuadro(t)).resize((an, 640), Image.LANCZOS), (k % col * an, k // col * 640))
        h.save(sys.argv[i + 2]); sys.exit()
    import banda_lucas
    d = R / 'videos/salida/corto_lucas'; d.mkdir(parents=True, exist_ok=True); banda_lucas.hacer(d / 'banda_sonora.wav', DUR)
    import re                                    # máster en dos pasadas: -14 LUFS, pico real ≤ -1,5 dB
    b, m_ = d / 'banda_sonora.wav', d / 'master.wav'
    for _ in range(3):
        x = subprocess.run(['ffmpeg', '-nostats', '-i', str(m_ if _ else b), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        g = (g if _ else 0) - 14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', x)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(b), '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(m_)], check=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m_), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(d / 'corto_lucas.mp4')], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(_trab, range(int(DUR * FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); print('ok', ff.wait())

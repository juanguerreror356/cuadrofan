"""Corto animado sin voz: "¿Nos conocemos?". Historia de ficción independiente; antes y después de una foto.
Uso: python3 tools/corto_cafe.py [--cuadros t1,t2,… hoja.png]   |   sin argumentos: render completo
     python3 tools/corto_cafe.py --voz      prueba privada con voces grabadas (voces_cafe.py), en videos/salida/corto_cafe_voz"""
import math, re, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import skia
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from elenco import *
from corto_lucas import (R, W, H, FPS, RGBA, CACHE, SAM, fte, s01, pr, sm, back, res, mez, kf, parpadeo, rotulo, T, img, pinta, desenf, caja,
                         luz, vineta, lluvia, marco, corazon, camara, destello, chispas, logo, FX, FY)

DUR = 59.0
VOZ = '--voz' in sys.argv
G = dict(t=0.0, real=0.0)      # instante de la historia e instante del video: solo difieren en el gancho con voz
if VOZ: import voces_cafe; LIN = voces_cafe.cargar(sys.argv[sys.argv.index('--gancho') + 1] if '--gancho' in sys.argv else 'A')
def _webp(n): return skia.Image.fromarray(np.array(Image.open(R / f'web_preview/assets/{n}.webp').convert('RGBA')), colorType=RGBA)
CACHE['arte'] = _webp('images-cuadros-art-picnic-monserrate')
def recurso(k, n):
    if k not in CACHE: CACHE[k] = _webp(n)
    return CACHE[k]
def blur(p, s): p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s)); return p
def todo(c, p): c.drawRect(skia.Rect.MakeWH(W, H), p)
def suma(cen, r, col, a): p = radial(cen, r, [col, col, (0, 0, 0)], [int(a), int(a * .4), 0]); p.setBlendMode(skia.BlendMode.kPlus); return p


# ------------------------------------------------------------ escenario: la cocina, con Monserrate en la ventana
def monserrate(c, x0, y0, w, h, modo):
    """Cerro con la iglesia blanca arriba y la ciudad abajo."""
    K = {'tarde': ([(255, 176, 110), (255, 214, 150), (255, 238, 196)], (150, 128, 150), (112, 140, 110), (86, 116, 84)), 'lluvia': ([(126, 142, 166), (160, 174, 192), (190, 200, 210)], (112, 126, 146), (92, 116, 116), (70, 94, 92)),
         'noche': ([(16, 20, 56), (36, 44, 92), (70, 72, 124)], (34, 40, 78), (26, 36, 62), (18, 26, 46)), 'dia': ([(96, 178, 238), (166, 216, 246), (232, 244, 246)], (140, 170, 178), (104, 158, 104), (78, 130, 78))}[modo]
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, y0, w, h)); c.translate(x0, y0); c.scale(w / 340, h / 560)
    c.drawRect(skia.Rect.MakeWH(340, 560), degr((0, 0), (0, 420), K[0]))
    if modo == 'tarde': elipse(c, 96, 250, 150, 150, radial((96, 250), 150, [(255, 250, 220)] * 2, [220, 0])); elipse(c, 96, 250, 38, 38, (255, 250, 226))
    for i, (x, y, r) in enumerate(((60, 110, 34), (104, 98, 42), (150, 114, 30), (250, 180, 26), (286, 170, 34))): elipse(c, x, y, r * 1.5, r * .6, rell((255, 255, 255), 130 if modo != 'noche' else 24))
    c.drawPath(curva([(-60, 420), (20, 330), (90, 350), (170, 290), (260, 340), (400, 300), (400, 600), (-60, 600)]), rell(K[1]))
    c.drawPath(curva([(-40, 520), (60, 430), (150, 330), (214, 246), (250, 238), (290, 300), (380, 400), (400, 620), (-40, 620)]), rell(K[2]))
    c.drawRect(skia.Rect.MakeLTRB(216, 216, 250, 242), rell((255, 255, 250))); c.drawRect(skia.Rect.MakeLTRB(238, 196, 252, 242), rell((250, 246, 238))); q = skia.Path(); q.moveTo(235, 197); q.lineTo(245, 180); q.lineTo(255, 197); q.close(); c.drawPath(q, rell((196, 110, 90))); c.drawLine(245, 182, 245, 170, trazo(2.5, (255, 255, 250)))
    c.drawPath(curva([(-40, 520), (80, 460), (200, 480), (380, 430), (400, 640), (-40, 640)]), rell(K[3]))
    for i in range(20):
        x = i * 18 - 6; hh = 30 + (i * 47 % 52); c.drawRect(skia.Rect.MakeLTRB(x, 560 - hh, x + 15, 560), rell([(214, 130, 96), (236, 196, 156), (190, 108, 84)][i % 3] if modo != 'noche' else (44, 42, 74)))
        c.drawRect(skia.Rect.MakeLTRB(x + 4, 568 - hh, x + 9, 576 - hh), rell((255, 224, 140) if modo in ('noche', 'lluvia') else (120, 84, 80)))
    c.restore()


def cocina(modo):
    def f(c):
        c.translate(FX, FY); c.drawRect(skia.Rect.MakeLTRB(-200, -200, 1280, 2100), degr((0, -200), (900, 1300), [(255, 238, 200), (250, 214, 164), (238, 180, 130)]))
        for x in range(-200, 1300, 120):
            for y in range(-200, 1200, 120): c.drawPath(curva([(x + 60, y + 44), (x + 70, y + 60), (x + 60, y + 76), (x + 50, y + 60)]), rell((255, 250, 226), 90))
        # zócalo de azulejo
        for x in range(-200, 1300, 96):
            for y in range(1130, 1700, 96):
                c.drawRect(skia.Rect.MakeXYWH(x, y, 92, 92), degr((x, y), (x + 92, y + 92), [(120, 186, 184), (84, 150, 156)])); c.drawPath(curva([(x + 46, y + 18), (x + 74, y + 46), (x + 46, y + 74), (x + 18, y + 46)]), rell((236, 248, 240), 120))
        caja(c, -210, 1100, 1290, 1136, 6, degr((0, 1100), (0, 1136), [(214, 146, 98), (164, 98, 66)]), 6)
        caja(c, 40, 190, 430, 800, 20, rell((255, 252, 242)), 7); monserrate(c, 66, 216, 338, 558, modo)
        c.drawLine(235, 216, 235, 774, trazo(14, (255, 252, 242))); c.drawLine(66, 480, 404, 480, trazo(14, (255, 252, 242))); caja(c, 14, 790, 456, 828, 12, degr((0, 790), (0, 828), [(255, 252, 244), (226, 204, 180)]), 6)
        c.save()   # cenefa de la cortina
        for i in range(6): x = 14 + i * 74; forma(c, curva([(x, 150), (x + 74, 150), (x + 72, 226), (x + 37, 252), (x + 2, 226)]), degr((x, 0), (x + 74, 0), [(250, 128, 104), (214, 78, 76)]), 5, (120, 36, 40))
        c.restore(); c.drawLine(-10, 150, 480, 150, trazo(16, (120, 72, 50)))
        # repisa
        caja(c, 600, 790, 1010, 818, 8, degr((0, 790), (0, 818), [(196, 126, 82), (140, 82, 54)]), 6)
        for i, (w, h, co) in enumerate(((66, 92, (240, 120, 84)), (58, 74, (255, 204, 96)), (72, 104, (96, 170, 164)))):
            x = 628 + i * 86; caja(c, x, 790 - h, x + w, 790, 12, degr((x, 0), (x + w, 0), [tuple(min(255, k + 26) for k in co), co]), 5); caja(c, x + 6, 776 - h, x + w - 6, 796 - h, 6, rell((140, 84, 56)), 5)
        caja(c, 900, 716, 978, 790, 14, degr((900, 0), (978, 0), [(250, 244, 232), (214, 196, 176)]), 5)
        for a, L in ((-58, 84), (-28, 116), (4, 126), (34, 108), (62, 78)):
            c.save(); c.translate(938, 720); c.rotate(a); forma(c, curva([(0, 0), (-20, -L * .55), (0, -L), (20, -L * .55)]), degr((-20, 0), (20, 0), [(124, 190, 108), (60, 128, 84)]), 5, (34, 82, 58)); c.restore()
        for x in (330, 760):   # espaldares
            caja(c, x - 172, 1210, x + 172, 1700, 70, degr((x - 170, 0), (x + 170, 0), [(200, 126, 80), (150, 88, 58)]), 7, (84, 42, 30))
            for d in (-90, 0, 90): c.drawLine(x + d, 1250, x + d, 1690, trazo(9, (112, 62, 42)))
    return img(('cocina', modo), f, W + 2 * FX, H + 2 * FY)
def reloj(c, x, y, r, t, ho=5, mi=0):
    elipse(c, x, y, r, r, radial((x - r * .3, y - r * .3), r * 1.6, [(255, 255, 250), (246, 232, 206)]), 9, (128, 70, 48)); c.drawCircle(x, y, r - 10, trazo(3, (214, 170, 120)))
    for i in range(12): a = i * math.pi / 6; c.drawLine(x + math.sin(a) * r * .72, y - math.cos(a) * r * .72, x + math.sin(a) * r * .82, y - math.cos(a) * r * .82, trazo(6, (90, 52, 44)))
    h_, m_ = (ho + mi / 60) * math.pi / 6, mi * math.pi / 30; c.drawLine(x, y, x + math.sin(h_) * r * .42, y - math.cos(h_) * r * .42, trazo(11, (74, 40, 30))); c.drawLine(x, y, x + math.sin(m_) * r * .62, y - math.cos(m_) * r * .62, trazo(8, (74, 40, 30)))
    a = (int(t) + back(pr(t % 1, 0, .16), 3)) * math.pi / 30; c.drawLine(x, y, x + math.sin(a) * r * .66, y - math.cos(a) * r * .66, trazo(4, (226, 66, 60))); elipse(c, x, y, 7, 7, (74, 40, 30))
def mesa(c, x0=-60, x1=1140):
    caja(c, x0, 1556, x1, 1716, 40, degr((0, 1556), (0, 1716), [(236, 172, 116), (206, 132, 84)]), 7, (92, 46, 32))
    for y in (1596, 1640, 1680): c.drawPath(curva([(x0 + 20, y), (300, y + 8), (640, y - 6), (x1 - 20, y + 4)], False), trazo(4, (180, 108, 68), 120))
    q = curva([(300, 1552), (780, 1552), (800, 1640), (690, 1800), (540, 1870), (390, 1800), (280, 1640)])
    caja(c, x0, 1690, x1, 2200, 20, degr((0, 1690), (0, 1960), [(176, 104, 68), (120, 66, 46)]), 7, (92, 46, 32))
    forma(c, q, degr((280, 0), (800, 0), [(255, 252, 244), (240, 226, 208)]), 5, (170, 140, 116))
    for k in range(9): a = k / 8; x = mez(300, 780, a); y = 1640 + 190 * math.sin(math.pi * a); elipse(c, x, y, 9, 9, (226, 78, 76))
def taza(c, x, y, s=1, vapor=None, lado=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(lado, 1); c.drawPath(curva([(40, -78), (82, -72), (84, -30), (42, -20)], False), trazo(22, (92, 84, 96))); c.drawPath(curva([(40, -78), (82, -72), (84, -30), (42, -20)], False), trazo(12, (250, 248, 244))); c.restore()
    forma(c, curva([(-48, -100), (48, -100), (46, -20), (36, 2), (-36, 2), (-46, -20)]), degr((-48, 0), (48, 0), [(255, 255, 255), (244, 240, 236), (206, 198, 202)]), 5, (92, 84, 96)); elipse(c, 0, -100, 48, 13, (84, 46, 34), 7, (60, 62, 84))
    if vapor is not None:
        for k in (-16, 14): p = curva([(k + 11 * math.sin(vapor * 2.6 + j * .9 + k), -118 - j * 26) for j in range(5)], False); c.drawPath(p, blur(trazo(11, (255, 255, 255), 105), 5))
    c.restore()
def girasol(c, x, y, s=1, rot=0, tallo=170):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if tallo: c.drawLine(0, 0, 0, tallo, trazo(16, (44, 92, 54))); c.drawLine(0, 0, 0, tallo, trazo(9, (110, 172, 90))); forma(c, curva([(4, tallo * .62), (54, tallo * .38), (62, tallo * .5), (30, tallo * .7)]), rell((110, 172, 90)), 4, (44, 92, 54))
    for n, r, co in ((14, 66, (250, 170, 40)), (14, 58, (255, 208, 70))):
        for i in range(n): c.save(); c.rotate(i * 360 / n + (13 if r < 60 else 0)); forma(c, curva([(-11, -26), (0, -r), (11, -26)]), rell(co), 3.5, (170, 96, 20)); c.restore()
    elipse(c, 0, 0, 29, 29, radial((-8, -8), 40, [(140, 84, 48), (74, 40, 28)]), 5, (60, 30, 20)); c.restore()
def florero(c, x, y, flor=True, t=0):
    if flor: girasol(c, x, y - 214, 1.0, 5 + 1.5 * math.sin(t * 1.3), 190)
    forma(c, curva([(x - 46, y - 124), (x + 46, y - 124), (x + 56, y - 60), (x + 44, y), (x - 44, y), (x - 56, y - 60)]), degr((x - 50, 0), (x + 50, 0), [(222, 246, 250), (170, 214, 226)]), 5, (84, 130, 146)); c.drawRect(skia.Rect.MakeLTRB(x - 44, y - 74, x + 44, y - 8), rell((140, 200, 220), 120)); c.drawLine(x - 30, y - 104, x - 34, y - 30, trazo(8, (255, 255, 255), 190))


# ------------------------------------------------------------ diálogos
def globo(c, s, x, y, t, dur, cola, tam=50, col=(255, 255, 255)):
    """Globo de diálogo. (x, y): centro; cola: punto al que señala."""
    if t < 0 or t > dur: return
    L = s.split('|'); f = fte(tam, 800); w = max(f.measureText(l) for l in L) + 84; h = len(L) * tam * 1.2 + 56; u = back(t / .2, 2.2) * (1 - sm(t, dur - .13, dur)); u = max(u, .001)
    x = min(max(x, w / 2 + 34), W - 34 - w / 2)
    c.save(); c.translate(*cola); c.scale(u, u); c.translate(-cola[0], -cola[1]); q = skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 50, 50))
    bx = min(max(cola[0], x - w / 2 + 80), x + w / 2 - 80); k = skia.Path(); k.moveTo(bx - 32, y + h / 2 - 12); k.quadTo(bx, y + h / 2 + 24, *cola); k.quadTo(bx + 30, y + h / 2 + 16, bx + 34, y + h / 2 - 12); k.close(); q = skia.Op(q, k, skia.PathOp.kUnion_PathOp)
    c.save(); c.translate(0, 9); c.drawPath(q, blur(rell((40, 14, 40), 90), 12)); c.restore(); c.drawPath(q, trazo(12, (43, 20, 62))); c.drawPath(q, rell(col))
    for j, l in enumerate(L): c.drawString(l, x - f.measureText(l) / 2, y + (j - (len(L) - 1) / 2) * tam * 1.2 + tam * .36, f, rell((43, 20, 62)))
    c.restore()
def hab(t, *R_):
    for a, d in R_:
        if VOZ:      # la boca sigue el volumen de la voz
            l = next((l for l in LIN if abs(l['hist'] - (G['t'] - t + a)) < .2), None)
            if l:
                k = int((G['real'] - l['t']) * 100)
                if 0 <= k < len(l['boca']): return float(l['boca'][k])
                continue
        if a <= t < a + d: return abs(math.sin((t - a) * 15)) * .9 + .1
    return 0
def dia(c, s, t):
    if t < 0: return
    u = back(t / .25); f = fte(36, 800); w = f.measureText(s) + 70; c.save(); c.translate(540, 330); c.scale(u, u); caja(c, -w / 2, -40, w / 2, 40, 40, rell((255, 206, 64)), 8, (43, 20, 62)); c.drawString(s, -w / 2 + 35, 14, f, rell((43, 20, 62))); c.restore()


# ------------------------------------------------------------ puesta en escena
HE, SHE, ES = (318, 1650), (766, 1650), .93
def ancla(cam, quien, sombrero=False):
    x, y = (HE[0] + 26, 1650 - (826 if sombrero else 722) * ES) if quien == 'el' else (SHE[0] - 16, 1650 - 846 * ES)
    return (x - cam[0]) * cam[2] + 540, (y - cam[1]) * cam[2] + 960
def dice(c, s, quien, t, dur, cam, tam=52, somb=False):
    x, y = ancla(cam, quien, somb); n = s.count('|') + 1; globo(c, s, x + (30 if quien == 'el' else 0), y - 44 - (n * tam * 1.2 + 56) / 2, t, dur, (x, y + 6), tam)
def resp(t): return 3 * math.sin(t * 2.2)
def duo(c, t, m, h, modo='tarde', cam=(540, 1130, 1.0), vaso=True, tm=None, th=None, extra=None, sin_el=False, frente=None):
    c.save(); camara(c, *cam); c.drawImage(cocina(modo), -FX, -FY); 
    if modo == 'lluvia': lluvia(c, t)
    reloj(c, 862, 598, 80, t, *((11, 20) if modo == 'noche' else (5, 0)))
    if not sin_el: c.save(); c.translate(*HE); c.scale(ES, ES); persona(c, m, 'abuelo', fase='cuerpo'); c.restore()
    c.save(); c.translate(*SHE); c.scale(ES, ES); persona(c, h, 'abuela', fase='cuerpo'); c.restore()
    mesa(c)
    if th: taza(c, *th, 1, None, 1)
    if extra: extra(c)
    if not sin_el: c.save(); c.translate(*HE); c.scale(ES, ES); persona(c, m, 'abuelo', fase='brazos'); c.restore()
    c.save(); c.translate(*SHE); c.scale(ES, ES); persona(c, h, 'abuela', fase='brazos'); c.restore()
    florero(c, 556, 1712, vaso, t)
    if tm is not False: taza(c, 150, 1716, 1, t, -1)
    if not th: taza(c, 930, 1716, 1, t + 2, 1)
    if frente: frente(c)
    c.restore()
    if modo == 'tarde': luz(c, False, t); vineta(c, 90)
    elif modo == 'lluvia': todo(c, skia.Paint(Color=C((150, 164, 204)), BlendMode=skia.BlendMode.kMultiply)); vineta(c, 150)
    else: todo(c, skia.Paint(Color=C((92, 96, 172)), BlendMode=skia.BlendMode.kMultiply)); vineta(c, 170)


def s1(c, t):          # 0–3,75 gancho
    u = pr(t, 1.0, 1.35)
    m = dict(boca='media', habla=hab(t, (0, .8)), gira=(.62, -.05), mira=(.75, 0), ceja=8 + 8 * abs(math.sin(t * 5)) * (t < 1), ceja_inc=2, ladea=4 + 2 * math.sin(t * 2), respira=resp(t), ojo=parpadeo(t, 2.7, 1), cab=(10, 0))
    be = sm(t, .0, .4) * (1 - sm(t, .85, 1.2)); mx, my = mez(120, -34, be), mez(-44, -372, be)
    h = dict(boca='recta' if t < 2.3 else 'media', habla=hab(t, (1.4, .5)), ojo=kf(t, [(0, .62), (1.2, .62), (1.35, .95), (2.2, .6)]), gira=(kf(t, [(0, .05), (1.1, .05), (1.35, -.6), (2.2, -.6), (2.45, 0)]), .05), mira=(kf(t, [(0, 0), (1.1, -.2), (1.35, -.8), (2.2, -.8), (2.4, 0)]), 0), ceja=-3 + 12 * sm(t, 2.3, 2.5), respira=resp(t + 1), mano_d=(mx + 40, my))
    cam = (540, 1120 - 8 * t, 1.04 + .018 * t); duo(c, G['real'] if VOZ else t, m, h, cam=cam, th=(SHE[0] + (mx - 34) * ES, SHE[1] + (my + 50) * ES) if be > .02 or t < 1.2 else None)
    dice(c, 'Disculpe…|¿nos conocemos?', 'el', t + .3, 1.65, cam); dice(c, 'Un poquito.', 'ella', t - 1.4, 2.35, cam, 56)
    rotulo(c, T('Llevan *52 años*|casados'), t - (1.85 if VOZ else 2.15), 330, 80)


def s1b(c, t):         # otro comienzo: se arregla para una desconocida
    if t < 2.0:
        z = 1.2 + .05 * t; c.save(); camara(c, 540, 1080, z); c.drawImage(cocina('tarde'), -FX, -FY); reloj(c, 862, 598, 80, G['real'], 5, 0); q = sm(t, .55, .95); a = 6 * math.sin(t * 20) * (t < .55)
        m = dict(corbatin=1, sombrero=1 if t > .75 else 0, boca='sonrie', gira=(.1 * math.sin(t * 3), -.05), mira=(.2 * math.sin(t * 2), 0), ceja=8, ladea=3 * math.sin(t * 4), respira=resp(t), ojo=parpadeo(t, 2.7, 1.1), mano_i=(mez(-40, -170, q) + a, mez(-330, -560, q), 20), mano_d=(206, -330, 20))
        c.save(); c.translate(540, 1720); c.scale(1.2, 1.2); persona(c, m, 'abuelo', fase='cuerpo'); c.restore(); c.save(); c.translate(540, 1720); c.scale(1.2, 1.2); persona(c, m, 'abuelo', fase='brazos'); c.restore(); girasol(c, 846, 1010, 1.35, 6 + 3 * math.sin(t * 5), 190); mesa(c); c.restore(); luz(c, False, t); vineta(c, 90); rotulo(c, T('Se arregla para|*una desconocida*'), t + .4, 330, 80)
    else:
        v = t - 2.0; cam = (SHE[0] - 14, 1118, 1.5 + .05 * v); h = dict(boca='recta', ojo=.6 if v > .5 else .95, gira=(-.5 * (v < .5), .05), mira=(-.8 * (v < .5), 0), ceja=-3 + 12 * sm(v, .5, .7), respira=resp(t), mano_d=(96, -44)); duo(c, G['real'], {}, h, cam=cam, sin_el=True, tm=False); rotulo(c, T('Llevan *52 años*|casados'), v - .05, 330, 80)
def s1c(c, t):         # otro comienzo: le va a preguntar si es soltera
    if t < 2.0:
        cam = (HE[0] + 40, 1120, 1.5 + .05 * t); m = dict(corbatin=1, boca='sonrie' if t < 1.2 else 'o', gira=(.6 * sm(t, .3, .6), 0), mira=(.8 * sm(t, .3, .6), 0), ceja=8 + 6 * sm(t, 1.1, 1.3), ceja_inc=2, ladea=6 * math.sin(t * 3), hombros=10 * sm(t, 1.1, 1.3), respira=resp(t * 1.6), ojo=parpadeo(t, 1.3, .6), mano_i=(-20 + 8 * math.sin(t * 16), -330, 20), mano_d=(96, -44))
        duo(c, G['real'], m, {}, cam=cam); rotulo(c, T('Hoy le pregunta|*si es soltera*'), t + .4, 330, 80); [corazon(c, 640 + 70 * math.sin(i * 2 + t), 900 - ((t * 260 + i * 120) % 380), 20 + 6 * i, 10 * math.sin(t * 4 + i), 220) for i in range(3)]
    else:
        v = t - 2.0; cam = (SHE[0] - 14, 1118, 1.5 + .05 * v); h = dict(boca='recta', ojo=.5 if v > .4 else .8, gira=(0, .05), mira=(0, 0), ceja=-3 + 12 * sm(v, .4, .6), respira=resp(t), mano_i=(-214, -392, -8, 'anillo', .66)); duo(c, G['real'], {}, h, cam=cam, sin_el=True, tm=False); rotulo(c, T('Es *su esposa*'), v - .05, 350, 96); chispas(c, t, 540 + (SHE[0] - 214 * ES - cam[0]) * cam[2], 960 + (1650 - 430 * ES - cam[1]) * cam[2], 6, 60)
def s2(c, t):          # 3,75–16,875 cada tarde la conquista de nuevo
    if t < 3.75:
        m = dict(boca='media', habla=hab(t, (.35, .9)), gira=(.6, 0), mira=(.75, 0), ceja=6 + 14 * sm(t, .9, 1.1) * (1 - sm(t, 1.6, 1.8)), ladea=kf(t, [(0, 0), (.5, 7), (3, 5)]), cab=(kf(t, [(0, 0), (.5, 22), (2, 16)]), 0), respira=resp(t), ojo=parpadeo(t, 2.4, .2), mano_d=(kf(t, [(0, 96), (.45, 178)]), -52))
        h = dict(boca='recta', habla=hab(t, (1.75, .6)), gira=(kf(t, [(0, 0), (1.2, 0), (1.45, -.6), (2.55, -.6), (2.75, 0)]), 0), mira=(kf(t, [(1.2, 0), (1.45, -.8), (2.55, -.8), (2.75, 0)]), 0), ojo=kf(t, [(0, .8), (2.7, .8), (2.85, .5)]), ceja=kf(t, [(2.6, 0), (2.9, 9)]), respira=resp(t + 1))
        pp = t > 2.72; cam = (SHE[0] - 14, 1118, 1.72 + .03 * (t - 2.72)) if pp else (540, 1120, 1.04); duo(c, t, m, h, cam=cam); pp or dia(c, 'LUNES · 5:00 P. M.', t - .05); dice(c, '¿Viene mucho|por acá?', 'el', t - .2, 1.55, cam); dice(c, 'Vivo acá.', 'ella', t - 1.75, 1.95, cam, 56)
    elif t < 9.375:
        t -= 3.75; an = sm(t, 1.35, 1.6) * (1 - sm(t, 3.0, 3.3)); ti = sm(t, 4.0, 4.4); baj = sm(t, 2.5, 2.7) * (1 - ti)
        m = dict(corbatin=1, boca='rie' if t < .3 else ('triste' if baj > .5 else 'media'), habla=hab(t, (.35, .7), (3.05, .9)), gira=(kf(t, [(0, .6), (2.5, .6), (2.8, .1), (3.9, .1), (4.2, .5)]), kf(t, [(2.5, 0), (2.8, .5), (3.9, .4), (4.2, 0)])), mira=(kf(t, [(0, .75), (2.5, .75), (2.8, 0), (4.2, .7)]), kf(t, [(2.5, 0), (2.8, .7), (4, .5), (4.2, 0)])), ceja=9 * (1 - baj), ceja_inc=3 + 14 * baj, ladea=5 - 8 * baj, cab=(10, 12 * baj), hombros=14 * baj, respira=resp(t), ojo=parpadeo(t, 2.6, .4), mano_i=(-96, -44) if t > .6 else (-40, -330, 10, 'puno', .8))
        h = dict(boca='recta' if t < 4.1 else 'sonrie', habla=hab(t, (1.6, .5)), gira=(kf(t, [(0, -.1), (.9, -.1), (1.2, -.6), (2.6, -.6), (5.6, -.62)]), .02), mira=(-.8 if 1.1 < t else 0, .05), ojo=kf(t, [(0, .8), (3.9, .8), (4.2, 1), (4.7, 1), (4.8, .05), (5.6, .05)]), feliz=1, ceja=8 * ti, ceja_inc=4 + 8 * ti, ladea=-7 * ti, respira=resp(t + 1), mano_i=(mez(-96, -214, an), mez(-44, -392, an), mez(-40, -8, an), 'anillo' if an > .4 else 'puno', mez(1, .66, an)))
        cam = (540, 1120, 1.04 + .012 * t); duo(c, t, m, h, cam=cam); dia(c, 'MARTES · 5:00 P. M.', t - .05); dice(c, '¿Y es soltera?', 'el', t - .2, 1.4, cam); dice(c, 'Casada.', 'ella', t - 1.6, 1.4, cam, 56); dice(c, 'Qué tipo tan|suertudo.', 'el', t - 3.0, 2.55, cam)
        if .5 < an and 1.6 < t < 2.4: chispas(c, t, 566, 1218, 6, 46)
        if t > 4.3: [corazon(c, 760 + 80 * math.sin(i * 2.4 + t * 2), 770 - 260 * pr(t, 4.3 + i * .2, 5.6 + i * .2), 20 + i * 5, 12 * math.sin(t * 5 + i), 235) for i in range(3) if t > 4.3 + i * .2]
    else:
        t -= 9.375; da = sm(t, .15, .5)
        m = dict(sombrero=1, boca='sonrie', habla=hab(t, (.45, .7)), gira=(.6, 0), mira=(.75, .1), ceja=8, ladea=kf(t, [(0, 0), (.4, 9), (3, 7)]), cab=(16, 0), respira=resp(t), ojo=parpadeo(t, 2.4, 1.2), mano_d=(232, -236 + 18 * (1 - da), 20, 'puno'))
        h = dict(boca='recta', habla=hab(t, (2.35, .6)), gira=(kf(t, [(0, -.5), (.6, -.6), (1.0, -.6), (1.25, -.35), (1.75, -.35), (1.95, 0)]), kf(t, [(1.0, 0), (1.25, .8), (1.75, .8), (1.95, 0)])), mira=(kf(t, [(0, -.7), (1.0, -.7), (1.25, -.9), (1.75, -.9), (1.95, 0)]), kf(t, [(1.0, -.1), (1.25, .95), (1.75, .95), (1.95, 0)])), ojo=kf(t, [(0, 1), (1.8, 1), (2.0, .5)]), ceja=kf(t, [(1.0, 4), (1.3, 0), (1.9, 0), (2.1, 11)]), respira=resp(t + 1), mano_i=(-40, -44, 40, 'puno', .8))
        pp = t > 2.02; cam = (SHE[0] - 14, 1118, 1.72 + .03 * (t - 2.02)) if pp else (540, 1120, 1.04); duo(c, t, m, h, cam=cam, vaso=False, extra=lambda c: girasol(c, HE[0] + 252 * ES + 14, HE[1] + (-236 + 18 * (1 - da)) * ES - 120, 1.12, 8 + 5 * math.sin(t * 4) * (t < 1.4), 190))
        pp or dia(c, 'MIÉRCOLES · 5:00 P. M.', t - .05); dice(c, 'Para usted.', 'el', t - .35, 1.65, cam, 54, True); dice(c, 'Era de mi|florero.', 'ella', t - 2.35, 1.4, cam)


def s3(c, t):          # 16,875–24,375 jueves
    to = sm(t, 5.0, 5.7)
    m = dict(boca='triste', habla=.55 * hab(t, (1.5, .5), (2.7, .8)), gira=(kf(t, [(0, -.35), (1.2, -.35), (1.6, .25), (3.8, .25), (4.6, -.1)]), .45), mira=(kf(t, [(0, -.6), (1.2, -.5), (1.6, .4), (3.8, .4), (4.8, 0)]), kf(t, [(0, .5), (1.6, .1), (4.8, .8)])), ojo=.82 * parpadeo(t, 3.4, .6), ceja_inc=17, ceja=4, llanto=.8, hombros=20, cab=(0, 18), ladea=-4 + 1.5 * math.sin(t), respira=resp(t * .7), mano_i=(-46 + 5 * math.sin(t * 9), -46), mano_d=(46 + 5 * math.sin(t * 9 + 1), -46))
    k = sm(t, 4.2, 4.8)
    h = dict(boca='sonrie' if t < 1.3 else ('recta' if t < 4.4 else 'tiembla' if t < 5.2 else 'media'), habla=.6 * hab(t, (5.0, .9)), gira=(kf(t, [(0, -.55), (6, -.62)]), kf(t, [(0, 0), (4, .15)])), mira=(-.8, kf(t, [(0, 0), (4, .3)])), ojo=1 if t < 3.7 else parpadeo(t, 3.6, 0), ceja_inc=4 + 15 * sm(t, 1.4, 1.9), ceja=5, llanto=k, lagrima=pr(t, 5.7, 7.3), ladea=-5 * to, cab=(-26 * to, 6 * to), respira=resp(t), mano_i=(mez(-96, -372, to), mez(-44, -40, to)))
    cam = (HE[0] + 22, 1140, 1.6 + .04 * (t - 2.5)) if 2.5 < t < 4.25 else (SHE[0] - 34, 1126, 1.6 + .06 * (t - 4.25)) if 4.25 <= t < 5.0 else (kf(t, [(0, 540), (5, 540), (7.5, 505)]), 1120, 1.06 + .022 * t); duo(c, t, m, h, 'lluvia', cam=cam)
    if t < 2.5: dia(c, 'JUEVES · 5:00 P. M.', t - .05)
    dice(c, 'Señora…', 'el', t - 1.4, 1.2, cam, 54); dice(c, '¿Me lleva|a mi casa?', 'el', t - 2.7, 1.55, cam, 54); dice(c, 'Ya estás en|casa, mi amor.', 'ella', t - 5.0, 2.45, cam, 50)


def escena_joven():
    """La foto: los dos, recién casados, un picnic con Monserrate al fondo."""
    def f(c):
        monserrate(c, 0, 0, 800, 1000, 'dia'); c.drawRect(skia.Rect.MakeLTRB(0, 800, 800, 1000), rell((120, 170, 96)))
        c.save(); c.translate(552, 1090); c.scale(1.02, 1.02); persona(c, dict(boca='rie', gira=(-.5, 0), mira=(-.7, 0), ladea=-9, cab=(-30, 0), mano_i=(-40, -190), mano_d=(56, -190)), 'ella', lambda c: taza(c, 8, -150, .9)); c.restore()
        c.save(); c.translate(262, 1090); c.scale(1.05, 1.05); persona(c, dict(boca='sonrie', gira=(.6, .1), mira=(.8, .1), ladea=9, cab=(24, 0), mano_i=(-60, -170), mano_d=(150, -100)), 'el', lambda c: taza(c, -10, -130, .9, None, -1)); c.restore()
        girasol(c, 400, 900, 1.1, -8, 0); girasol(c, 480, 950, .9, 12, 0)
    return img('joven', f, 800, 1000)
SEPIA = [.36, .62, .16, 0, .02, .31, .56, .14, 0, 0, .23, .42, .11, 0, -.03, 0, 0, 0, 1, 0]
def foto_antes():
    b = escena_joven()
    def f(c):
        c.clear(C((236, 222, 194))); c.save(); c.clipRect(skia.Rect.MakeLTRB(36, 36, 764, 964)); p = skia.Paint(ColorFilter=skia.ColorFilters.Matrix([k * .86 + (.12 if i % 5 == 4 and i < 15 else 0) if i < 15 else k for i, k in enumerate(SEPIA)]), ImageFilter=skia.ImageFilters.Blur(2.6, 2.6)); c.drawImage(b, 0, 0, skia.SamplingOptions(), p)
        c.drawRect(skia.Rect.MakeWH(800, 1000), radial((400, 480), 760, [(255, 244, 214)] * 3, [0, 60, 190])); c.restore()
        for r, a in ((150, 100), (138, 60)): c.drawPath(curva([(610 + math.cos(i * .7) * r * (1 + .03 * (i % 3)), 800 + math.sin(i * .7) * r) for i in range(9)]), blur(trazo(17, (120, 70, 30), a), 3))     # marca de taza
        for q in ([(0, 520), (240, 500), (560, 530), (800, 505)], [(390, 0), (410, 320), (384, 640), (404, 1000)], [(0, 180), (150, 150), (260, 0)]): c.drawPath(curva(q, False), trazo(9, (255, 250, 232), 220)); c.save(); c.translate(3, 6); c.drawPath(curva(q, False), trazo(4, (110, 80, 54), 120)); c.restore()
        for i in range(60): x, y = (i * 197) % 800, (i * 331) % 1000; elipse(c, x, y, 2 + i % 4, 2 + i % 3, rell((255, 250, 230) if i % 2 else (110, 80, 50), 120))
        p = skia.Path(); p.moveTo(0, 860); p.lineTo(70, 900); p.lineTo(110, 1000); p.lineTo(0, 1000); p.close(); c.drawPath(p, skia.Paint(BlendMode=skia.BlendMode.kClear))
    return img('antes', f, 800, 1000)
def foto(c, x, y, an, rot, sombra=22):
    c.save(); c.translate(x, y); c.rotate(rot); c.drawRect(skia.Rect.MakeXYWH(-an / 2 + 6, -an * .625 + 12, an, an * 1.22), blur(rell((20, 8, 20), 130), sombra)); pinta(c, foto_antes(), -an / 2, -an * .625, an, an * 1.25); c.restore()


def etiqueta(c, s, y, t, col):
    if t < 0: return
    u = back(t / .25); f = fte(58, 900); w = f.measureText(s) + 90; c.save(); c.translate(540, y); c.scale(u, u); caja(c, -w / 2, -54, w / 2, 54, 54, rell(col), 8, (43, 20, 62)); c.drawString(s, -w / 2 + 45, 21, f, rell((43, 20, 62) if sum(col) > 500 else (255, 255, 255))); c.restore()


def s4(c, t):          # 24,375–31,875 la foto
    if t < 3.0:
        h = dict(boca='tiembla' if t < 1.7 else 'media', gira=(-.15, .75), mira=(-.2, .9), ojo=.86 * parpadeo(t, 3.2, 1), ceja_inc=16, llanto=1, lagrima=pr(t, .9, 2.4), ladea=-5 + math.sin(t), cab=(0, 14), hombros=10, respira=resp(t * .8), mano_i=(-104, -196, 60), mano_d=(84, -196, -60))
        def ex(c): foto(c, SHE[0] - 12, SHE[1] - 208, 210, -4, 10)
        duo(c, t, {}, h, 'noche', cam=(kf(t, [(0, 640), (3, 700)]), 1180, 1.16 + .05 * t), sin_el=True, tm=False, extra=ex); todo(c, suma((560, 1250), 900, (255, 180, 96), 135))
        rotulo(c, T('Mientras él dormía,|buscó *la foto*'), t - .15, 350, 66)
    else:
        u = t - 3.0; cel = back(pr(u, 1.55, 1.95), 1.1); cl = u - 2.35; env = pr(u, 2.75, 3.1); c.save(); camara(c, 540, 1500, 1.5); c.drawImage(cocina('noche'), -FX, -FY); mesa(c); c.restore(); todo(c, rell((30, 14, 50), 90)); todo(c, degr((0, 0), (0, H), [(116, 62, 44), (164, 96, 62), (104, 54, 42)]))
        for y in range(40, 1960, 170): c.drawPath(curva([(-20, y), (340, y + 22), (700, y - 16), (1100, y + 10)], False), trazo(7, (82, 42, 32), 120))
        todo(c, suma((540, 900), 1000, (255, 190, 110), 70)); foto(c, 540, 1010, 700 + 14 * u, -4 + .6 * u, 40)
        dl = pr(u, .45, .9)
        if u > .5: elipse(c, 370, 640, 26 * back(pr(u, .5, .62)) + 3 * u, 20 * back(pr(u, .5, .62)) + 3 * u, radial((364, 632), 36, [(255, 255, 255), (190, 220, 240)], [110, 50]))      # la lágrima cae
        if u < .5: y = mez(-60, 640, (u / .5) ** 2); forma(c, curva([(370, y - 40), (388, y), (370, y + 18), (352, y)]), rell((200, 234, 255), 230), 4, (110, 160, 210))
        etiqueta(c, 'ANTES', 380, u - .15, (244, 226, 190))
        if u > 1.55 and u < 3.05 + 9:
            y = 1010 + 1500 * (1 - cel) - 0; c.save(); c.translate(540, y); q = skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-440, -728, 440, 760), 90, 90)); p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-404, -692, 404, 560), 40, 40)); c.drawPath(skia.Op(q, p, skia.PathOp.kDifference_PathOp), degr((-440, 0), (440, 0), [(70, 72, 96), (26, 26, 40)])); c.drawPath(q, trazo(8, (14, 14, 24)))
            elipse(c, 0, 660, 62 * (1 - .15 * (0 < cl < .15)), 62 * (1 - .15 * (0 < cl < .15)), (255, 255, 255)); elipse(c, 0, 660, 78, 78, trazo(8, (255, 255, 255))); c.restore()
            destello(c, cl)
        if u > 2.7: k = u - 2.7; w = back(k / .25); c.save(); c.translate(560, 1500); c.scale(w, w); caja(c, -400, -92, 400, 92, 44, rell((214, 248, 204)), 8, (43, 20, 62)); f = fte(42, 800); [c.drawString(s, -350, y, f, rell((24, 66, 44))) for s, y in (('¿Me la pueden', -14), ('volver cuadro?', 46))]; f2 = fte(30, 800); c.drawPath(curva([(300, 46), (314, 60), (340, 30)], False), trazo(7, (60, 160, 220))); c.drawPath(curva([(322, 50), (330, 60), (360, 30)], False), trazo(7, (60, 160, 220))); c.restore()


def s5(c, t):          # 31,875–39,375 antes → después
    u = pr(t, .9, 2.3); rad = 1500 * u ** 1.9; cx, cy = 480, 1420
    todo(c, degr((0, 0), (0, H), [(116, 62, 44), (164, 96, 62), (104, 54, 42)])); todo(c, radial((540, 1010), 1300, [(255, 214, 130), (250, 150, 84), (150, 66, 110)], [int(40 + 215 * u), int(20 + 235 * u), int(255 * u)]))
    for i in range(14): c.save(); c.translate(540, 1010); c.rotate(i * 360 / 14 + t * 6); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-110, -1700); q.lineTo(110, -1700); q.close(); c.drawPath(q, rell((255, 246, 210), int(34 * u))); c.restore()
    zo = kf(t, [(0, 1), (2.6, 1), (3.6, 1.3), (4.9, 1.3), (5.8, 1)]); ox, oy = kf(t, [(2.6, (0, 0)), (3.6, (20, -150)), (4.9, (-40, 160)), (5.8, (0, 0))]); tem = 5 * math.sin(t * 60) * pr(t, .3, .9) * (u == 0)
    c.save(); c.translate(540, 1010); c.scale(zo, zo); c.translate(ox + tem, oy)
    if u < 1: foto(c, 0, 0, 742 - 20 * u, -2.2 * (1 - u), 40)
    if u > 0:
        c.save(); q = skia.Path(); q.addPath(curva([(cx - 540 + math.cos(i * .524) * rad * (1 + .10 * math.sin(i * 2.2 + t * 5)), cy - 1010 + math.sin(i * .524) * rad * (1 + .10 * math.cos(i * 1.7 + t * 4))) for i in range(12)])); c.clipPath(q, True); marco(c, 790 + 8 * res(t - 2.3, 12, 4), pr(t, 6.0, 7.0)); c.restore()
        if u < 1: c.drawPath(q, blur(trazo(46, (255, 226, 130), 200), 14)); c.drawPath(q, trazo(10, (255, 252, 226)))
    c.restore()
    if t > .8: chispas(c, t, 540, 1010, 30, mez(200, 660, u))
    destello(c, (t - 2.05) * .7); vineta(c, 80); etiqueta(c, 'ANTES', 380, 9 if t < 1.2 else -1, (244, 226, 190)); etiqueta(c, 'DESPUÉS', 380, t - 2.3, (255, 206, 64))


def s6(c, t):          # 39,375–50,625 frente al cuadro
    gi = sm(t, 7.0, 7.9); cal = 60 + 26 * sm(t, 0, 3)
    m = dict(boca='o' if t < 1.5 else ('sonrie' if t < 7 else 'media'), habla=.7 * hab(t, (1.7, .9), (4.0, .9), (8.2, .7)), gira=(kf(t, [(0, -.1), (7.0, 0), (7.9, .66)]), kf(t, [(0, -.6), (6.9, -.6), (7.9, 0)])), mira=(kf(t, [(0, 0), (7.0, .1), (7.6, .85)]), kf(t, [(0, -.6), (6.9, -.6), (7.6, 0)])), ojo=1 if t < 1.6 or 7.2 < t < 8.2 else parpadeo(t, 3.1, .4), pupila=1 + .14 * sm(t, .3, 1.2), ceja=6 + 9 * sm(t, .2, .7), ceja_inc=9, llanto=sm(t, 1.5, 3), ladea=kf(t, [(0, 0), (1.6, -5), (4, 4), (7, 3), (7.9, 7)]), cab=(12 * gi, 0), respira=resp(t), mano_i=(-96, -44), mano_d=(mez(96, 128, sm(t, 8.3, 8.9)), -40))
    h = dict(boca='tiembla' if 2.6 < t < 5.6 else 'sonrie', habla=.7 * hab(t, (5.9, .8), (9.55, .8)), gira=(kf(t, [(0, -.6), (11, -.64)]), kf(t, [(0, 0), (6, .05)])), mira=(-.8, .05), ojo=kf(t, [(0, 1), (10.35, 1), (10.5, .05)]) * (parpadeo(t, 3.3, .9) if t < 9 else 1), feliz=1, ceja=6, ceja_inc=13, llanto=sm(t, 2.4, 3.4), lagrima=pr(t, 4.2, 5.8) if t < 6 else pr(t, 9.9, 11.4), ladea=-4 - 5 * sm(t, 9.4, 10), cab=(-14 * sm(t, 9.2, 10), 0), respira=resp(t + 1), mano_i=(mez(-96, -330, sm(t, 8.5, 9.2)), -44))
    cam = kf(t, [(0, (396, 1120, 1.4)), (3.4, (396, 1110, 1.48))]) if t < 3.6 else kf(t, [(3.6, (540, 1130, 1.05)), (7.4, (540, 1130, 1.09)), (11.25, (540, 1110, 1.24))])
    duo(c, t, m, h, cam=cam); todo(c, suma((540, 1100), 900, (255, 200, 120), cal * .22))
    if t < 3.6: dia(c, 'VIERNES · 5:00 P. M.', t - .05); dice(c, 'Qué muchacha|tan linda.', 'el', t - 1.7, 1.9, cam, 54)
    else: dice(c, 'Yo me casaría|con ella.', 'el', t - 3.9, 2.0, cam); dice(c, 'Se casó|con ella.', 'ella', t - 5.9, 1.9, cam, 54); dice(c, '¿Y dijo|que sí?', 'el', t - 8.1, 1.45, cam, 54); dice(c, 'Todos|los días.', 'ella', t - 9.55, 1.7, cam, 58)


def s7(c, t):          # 50,625–54,375 de espaldas, mirándose jóvenes
    ap = sm(t, .5, 1.4); c.save(); camara(c, 540, 1000 - 10 * t, 1.12 - .03 * t); b = img('pared', lambda c: (c.drawRect(skia.Rect.MakeWH(1480, 2320), degr((0, 0), (900, 1900), [(255, 236, 196), (250, 208, 156), (232, 164, 118)])), [c.drawPath(curva([(x + 60, y + 44), (x + 70, y + 60), (x + 60, y + 76), (x + 50, y + 60)]), rell((255, 250, 226), 100)) for x in range(0, 1480, 120) for y in range(0, 2320, 120)]), 1480, 2320); c.drawImage(b, -200, -200)
    todo(c, suma((540, 640), 800, (255, 206, 130), 80)); c.save(); c.translate(540, 660); marco(c, 600, pr(t, 1.6, 2.7)); c.restore()
    c.save(); c.translate(762, 1900); c.scale(1.12, 1.12); espalda(c, dict(ladea=-15 * ap, cab=(-52 * ap, 8 * ap), inclina=-3 * ap, respira=resp(t)), 'abuela'); c.restore()
    c.save(); c.translate(330, 1900); c.scale(1.12, 1.12); espalda(c, dict(ladea=13 * ap, cab=(46 * ap, 4 * ap), inclina=3 * ap, respira=resp(t + 1), sin_d=1), 'abuelo')
    P = [(146, -362), (mez(196, 330, ap), mez(-210, -300, ap)), (mez(186, 500, ap), mez(40, -312, ap))]; salchicha(c, P, [48, 46, 38], degr((140, -400), (140, -230), CREMA_S[:3]), 6, CREMA_S[3])
    if ap > .1: mano(c, P[2][0] + 30, P[2][1] + 4, 90, 'puno', 1)
    c.restore(); c.restore(); luz(c, False, t); vineta(c, 110)
    for i in range(7):
        u = pr(t, 1.3 + i * .2, 3.3 + i * .2)
        if 0 < u < 1: corazon(c, 540 + (i * 197 % 500 - 250) + 24 * math.sin(u * 8 + i), 1180 - 560 * u, 18 + i % 3 * 9, 14 * math.sin(u * 7 + i), int(235 * min(1, 4 * (1 - u))))


def s8(c, t):          # 54,375–59 cierre
    t += .3
    todo(c, radial((540, 780), 1300, [(140, 92, 244), (86, 46, 196), (42, 18, 104)]))
    for i in range(12): c.save(); c.translate(540, 760); c.rotate(i * 30 + t * 6); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1700); q.lineTo(130, -1700); q.close(); c.drawPath(q, rell((255, 255, 255), 12)); c.restore()
    rotulo(c, T('¿Qué foto|*guardas tú*?'), t + .1, 330, 88)
    for k, (n, x, r, w) in enumerate((('images-kit-art-picnic-monserrate-colorear', 226, -9, 340), ('images-kit-art-picnic-monserrate-stickers', 856, 9, 340))):
        u = back(pr(t, .35 + k * .14, .7 + k * .14)); A = recurso(n, n); c.save(); c.translate(mez(540, x, u), 850); c.rotate(r * u); c.scale(max(u, .01), max(u, .01)); c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 6, -w / 2 + 14, w, w), blur(rell((16, 4, 40), 150), 18)); pinta(c, A, -w / 2, -w / 2, w, w); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -w / 2, w, w), trazo(8, (255, 255, 255))); c.restore()
    u = back(pr(t, .1, .45)); c.save(); c.translate(540, 780); c.scale(u, u); c.rotate(1.2 * math.sin(t * 2)); marco(c, 372, pr(t, 1.2, 2.0)); c.restore()
    f = fte(34, 700); s = 'Cuadro + hoja para colorear + stickers'; c.drawString(s, 540 - f.measureText(s) * .5, 1122, f, rell((255, 226, 140), int(255 * sm(t, .8, 1.1))))
    u = back(pr(t, .7, 1.0)); r = 122; c.save(); c.translate(238, 1300); c.scale(u, u); c.save(); q = skia.Path(); q.addCircle(0, 0, r); c.clipPath(q, True); pinta(c, logo(), -r, -r, 2 * r, 2 * r); c.restore(); c.restore()
    f = fte(44, 800); [c.drawString(s, 392, 1288 + j * 58, f, rell((255, 250, 240), int(255 * sm(t, .9 + j * .1, 1.2 + j * .1)))) for j, s in enumerate(('Historias que sí', 'puedes enmarcar.'))]
    u = back(pr(t, 1.2, 1.5)) * (1 + .025 * math.sin(t * 7)); c.save(); c.translate(540, 1520); c.scale(u, u); caja(c, -400, -68, 400, 68, 68, degr((0, -68), (0, 68), [(64, 224, 124), (28, 178, 88)]), 7, (12, 70, 44)); f = fte(40, 800); s = 'Escríbenos por WhatsApp'; c.drawString(s, -f.measureText(s) / 2, 14, f, rell((255, 255, 255))); c.restore()


ESC = [(0, 3.75, s1), (3.75, 16.875, s2), (16.875, 24.375, s3), (24.375, 31.875, s4), (31.875, 39.375, s5), (39.375, 50.625, s6), (50.625, 54.375, s7), (54.375, 99, s8)]
GAN = sys.argv[sys.argv.index('--gancho') + 1] if '--gancho' in sys.argv else 'A'
if GAN != 'A': ESC[0] = (0, 3.75, dict(B=s1b, C=s1c)[GAN])
def cuadro(t):
    G['real'] = G['t'] = t
    if VOZ: t = G['t'] = voces_cafe.historia(t)
    s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s
    for a, b, f in ESC:
        if a <= t + 1e-6 < b:
            with s as c:
                c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); f(c, max(0, t - a)); c.restoreToCount(n); c.resetMatrix()
                for x, d in ((16.875, .3), (24.375, .4), (39.375, .35), (50.625, .3)):      # fundidos suaves entre bloques
                    k = abs(t - x) / d
                    if k < 1: todo(c, rell((24, 10, 30) if x < 30 else (255, 232, 190), int(255 * (1 - k) ** 1.4)))
                if f is s8: g = fte(24, 600); x = 'Ilustraciones de ejemplo'; [c.drawString(x, 540 - g.measureText(x) / 2, 1696, g, p) for p in (trazo(6, (30, 12, 46), 170), rell((255, 255, 255), 235))]; g = fte(46, 900); x = 'Link en la descripción'; [c.drawString(x, 540 - g.measureText(x) / 2, 1645, g, p) for p in (trazo(16, (30, 12, 46)), rell((255, 206, 64)))]
            break
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _trab(i): return np.ascontiguousarray(cuadro(i / FPS)).tobytes()
def _mini(t): return Image.fromarray(cuadro(t)).resize((300, 533), Image.LANCZOS)


if __name__ == '__main__':
    if '--cuadros' in sys.argv:
        i = sys.argv.index('--cuadros'); ts = [float(x) for x in sys.argv[i + 1].split(',')]; col = 6; h = Image.new('RGB', (300 * col, 533 * ((len(ts) + col - 1) // col)))
        with Pool(4) as p:
            for k, a in enumerate(p.imap(_mini, ts)): h.paste(a, (k % col * 300, k // col * 533))
        h.save(sys.argv[i + 2]); sys.exit()
    import banda_cafe
    d = R / ('videos/salida/corto_cafe' + '_voz' * VOZ + ('_' + GAN) * (GAN != 'A')); d.mkdir(parents=True, exist_ok=True); b, m_ = d / 'banda_sonora.wav', d / 'master.wav'; banda_cafe.hacer(b, DUR, *((LIN, voces_cafe.real) if VOZ else ()), **(dict(gancho=False) if GAN != 'A' else {}))
    for k in range(3):   # máster: -14 LUFS, pico real ≤ -1,5 dB
        x = subprocess.run(['ffmpeg', '-nostats', '-i', str(m_ if k else b), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g = (g if k else 0) - 14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', x)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(b), '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(m_)], check=True)
    if '--audio' in sys.argv: sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m_), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(d / ('corto_cafe' + '_voz' * VOZ + '.mp4'))], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(_trab, range(int(DUR * FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); print('ok', ff.wait())

"""Corto animado "Él es Juan": el hincha que renuncia cada semestre y vuelve al primer gol. Historia de ficción, sin equipo fijo: la camiseta cambia de color.
Los cuadros del cierre son los del catálogo. Final y comienzo empalman para que el video se repita solo.
Uso: python3 tools/corto_juan.py [--cuadros t1,t2,… hoja.png | --audio]   |   sin argumentos: render completo"""
import math, re, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import skia
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from elenco import *
from corto_lucas import (R, W, H, FPS, RGBA, CACHE, SAM, fte, pr, sm, back, res, mez, kf, parpadeo, rotulo, T as txt, img, pinta, caja, luz, vineta, marco,
                         corazon, camara, logo, fondo, lluvia, onoma)
from corto_cafe import blur, todo, suma, resp
import voz_juan
from voz_juan import T, FIN, PAL, DUR

TINTA = (43, 20, 62); AMA = (255, 206, 64); BLA = (255, 255, 255)
VOZ = {k: (a, b) for k, a, _, b in voz_juan.cargar()} if (voz_juan.DIR / voz_juan.TOMA).exists() else {}
def boca(t, *K):
    for k in K:
        if k in VOZ:
            i = int((t - VOZ[k][0]) * 100)
            if 0 <= i < len(VOZ[k][1]): return float(VOZ[k][1][i])
    return 0
# colores de camiseta: inventados, sin escudo ni marca
def eq(L, M, O, K, cu, fr=None, pin=None): return dict(ropa=(L, M, O, K), cuello=cu, franja=fr, pintura=pin or (M, cu))
AZUL = eq((96, 150, 255), (40, 88, 220), (22, 50, 150), (12, 24, 86), BLA)
VERDE = eq((255, 255, 255), (240, 246, 240), (196, 214, 200), (10, 60, 36), (30, 140, 76), (34, 150, 82), ((34, 150, 82), BLA))
ROJO = eq((255, 104, 96), (222, 42, 48), (150, 20, 38), (84, 8, 24), BLA)
RAYAS = eq((255, 255, 255), (246, 240, 240), (212, 200, 204), (96, 14, 30), (214, 36, 46), (222, 44, 52), ((222, 44, 52), BLA))
AMAR = eq((255, 232, 120), (250, 200, 40), (206, 146, 20), (96, 62, 8), (24, 130, 70))
VINO = eq((190, 70, 100), (138, 26, 58), (88, 12, 36), (48, 4, 20), (255, 206, 64))
NARA = eq((255, 184, 100), (250, 128, 36), (196, 84, 14), (96, 36, 6), BLA)
CELE = eq((190, 232, 255), (110, 190, 244), (62, 136, 200), (18, 60, 104), BLA)
EQS = [AZUL, VERDE, ROJO, RAYAS, AMAR, VINO, NARA, CELE]
ESQ = dict(ropa=((255, 255, 255), (238, 238, 244), (204, 204, 218), (84, 84, 110)), cuello=(246, 246, 250), franja=None, pintura=None)      # camisilla de la casa

def en(c, x, y, z, f, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(z, z if z else 1); f(); c.restore()
def grande(c, p): c.drawRect(skia.Rect.MakeLTRB(-400, -300, 1480, 2220), p)
def letra(c, s, x, y, tam, col, peso=800, borde=None, cen=True, maxw=None):
    f = fte(tam, peso); w = f.measureText(s)
    if maxw and w > maxw: f.setSize(tam * maxw / w); w = maxw
    x -= w / 2 * cen
    if borde: c.drawString(s, x, y, f, trazo(borde[1], borde[0]))
    c.drawString(s, x, y, f, rell(col)); return w
def mes(c, s, t, dy=0):
    if t < 0: return
    u = back(t / .22, 2.4); f = fte(58, 900); w = f.measureText(s) + 92; c.save(); c.translate(540, 322 + dy); c.scale(u, u); c.rotate(-2); caja(c, -w / 2, -58, w / 2, 58, 58, rell(AMA), 9, TINTA); c.drawString(s, -w / 2 + 46, 21, f, rell(TINTA)); c.restore()
def confeti(c, t, n=60, v=1, x0=-240, ancho=1560):
    col = [(255, 206, 64), (255, 110, 90), (90, 220, 206), BLA, (150, 120, 255), (120, 220, 120)]
    for i in range(n):
        x = x0 + (i * 173.3 + 40 * math.sin(t * 2 + i)) % ancho; y = (i * 251.7 + t * v * (260 + i % 5 * 70)) % 2020 - 60
        c.save(); c.translate(x, y); c.rotate(i * 40 + t * 220); c.scale(1, abs(math.cos(t * 5 + i)) + .2); c.drawRect(skia.Rect.MakeXYWH(-13, -8, 26, 16), rell(col[i % 6])); c.restore()
def estallido(c, t, x, y, n=70):
    for i in range(n):
        a = -math.pi / 2 + (i * 2.399 % 2.6 - 1.3); v = 900 + i * 37 % 900; X, Y = x + math.cos(a) * v * t, y + math.sin(a) * v * t + 1100 * t * t
        c.save(); c.translate(X, Y); c.rotate(i * 40 + t * 500); c.drawRect(skia.Rect.MakeXYWH(-14, -8, 28, 16), rell([(255, 206, 64), (255, 110, 90), (90, 220, 206), BLA][i % 4])); c.restore()
def marcador(c, a, b, sub, t, y=470, col=(24, 18, 40)):
    if t < 0: return
    u = back(t / .22, 2.2); c.save(); c.translate(540, y); c.scale(u, u); caja(c, -250, -84, 250, 84, 26, rell(col), 9, (255, 255, 255)); letra(c, f'{a} - {b}', 0, 22, 92, AMA if a != '0' else (255, 110, 100), 900); letra(c, sub, 0, 64, 30, BLA, 700); c.restore()


# ------------------------------------------------------------ la calle del barrio
COL = [(236, 120, 96), (250, 196, 110), (110, 176, 180), (214, 130, 190), (140, 160, 226)]
def calle(apagada):
    def f(c):
        c.translate(400, 300); grande(c, degr((0, -300), (0, 1500), [(30, 24, 84), (84, 48, 134), (214, 104, 128)]))
        for i in range(60): elipse(c, -380 + i * 197 % 1840, -280 + i * 131 % 760, 2 + i % 3, 2 + i % 3, rell((255, 244, 210), 190))
        elipse(c, 900, 160, 74, 74, radial((880, 140), 90, [(255, 252, 226), (250, 226, 170)]))
        c.drawPath(curva([(-400, 900), (-150, 620), (150, 760), (480, 560), (800, 740), (1100, 580), (1500, 800), (1500, 1400), (-400, 1400)]), rell((58, 38, 104)))
        for i in range(46): elipse(c, -380 + i * 83 % 1840, 720 + i * 61 % 260, 4, 4, rell((255, 214, 120), 190))
        for i in range(6):       # casas
            x, w, h = -400 + i * 316, 304, 640 + (i * 97 % 3) * 90; y = 1500 - h; k = COL[i % 5]; o = tuple(int(q * .62) for q in k)
            c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, 1540), degr((x, y), (x + w, 1540), [k, o])); c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, 1540), trazo(7, (44, 22, 60)))
            c.drawRect(skia.Rect.MakeLTRB(x - 14, y - 26, x + w + 14, y + 16), rell(o)); c.drawRect(skia.Rect.MakeLTRB(x - 14, y - 26, x + w + 14, y + 16), trazo(7, (44, 22, 60)))
            for j in range(2):
                for q in range(2):
                    X, Y = x + 40 + q * 132, y + 70 + j * 230; luzv = not apagada and (i + j + q) % 4
                    caja(c, X, Y, X + 94, Y + 140, 10, degr((0, Y), (0, Y + 140), [(255, 232, 150), (255, 178, 90)] if luzv else [(48, 40, 92), (34, 26, 70)]), 7, (44, 22, 60)); c.drawLine(X + 47, Y, X + 47, Y + 140, trazo(6, (44, 22, 60))); c.drawLine(X, Y + 70, X + 94, Y + 70, trazo(6, (44, 22, 60)))
        for k, y0 in ((0, 610), (1, 470)):    # banderines de colores revueltos
            P = [(-400 + j * 60, y0 + 90 * math.sin(math.pi * ((j * 60 + k * 300) % 900) / 900)) for j in range(32)]; c.drawPath(curva(P, False), trazo(5, (44, 22, 60)))
            for j, (x, y) in enumerate(P[:-1]): q = skia.Path(); q.moveTo(x + 6, y); q.lineTo(x + 52, y + 2); q.lineTo(x + 29, y + 58); q.close(); c.drawPath(q, rell([(255, 206, 64), (90, 150, 250), (80, 190, 120), (240, 80, 80), BLA][(j + k) % 5])); c.drawPath(q, trazo(4, (44, 22, 60)))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1530, 1480, 1590), rell((150, 130, 160))); c.drawLine(-400, 1532, 1480, 1532, trazo(7, (44, 22, 60)))
        c.drawRect(skia.Rect.MakeLTRB(-400, 1590, 1480, 2220), degr((0, 1590), (0, 2000), [(88, 70, 116), (54, 40, 84)])); [c.drawRect(skia.Rect.MakeLTRB(x, 1760, x + 150, 1782), rell((250, 220, 130), 190)) for x in range(-380, 1480, 300)]
        if apagada: grande(c, skia.Paint(Color=C((104, 104, 176)), BlendMode=skia.BlendMode.kMultiply))
    return img(('calle', apagada), f, 1880, 2520)
def bandera(c, x, y, alto, t, k, lado=1, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.drawLine(0, 160, 0, -alto, trazo(20, (70, 40, 34))); c.drawLine(0, 160, 0, -alto, trazo(11, (214, 160, 96)))
    A, B = [], []
    for i in range(9): u = i / 8; q = 24 * u * math.sin(t * 13 - i * .9); A.append((lado * u * 380, -alto + q)); B.append((lado * u * 380, -alto + 250 + q * 1.2))
    p = skia.Path(); p.moveTo(*A[0]); [p.lineTo(*q) for q in A[1:]]; [p.lineTo(*q) for q in B[::-1]]; p.close(); L, M, O, K = k['ropa']; c.drawPath(p, degr((0, 0), (lado * 380, 0), [k['franja'] or L, k['franja'] or M, k['franja'] or O]))
    m = skia.Path(); [m.moveTo(A[0][0], A[0][1] + 84) if i == 0 else m.lineTo(a[0], a[1] + 84) for i, a in enumerate(A)]; [m.lineTo(b[0], b[1] - 84) for b in B[::-1]]; m.close(); c.drawPath(m, rell(k['cuello'] if not k['franja'] else BLA)); c.drawPath(p, trazo(8, K)); c.restore()
def feliz(t, k=1): b = abs(math.sin(t * 8.4)); return dict(boca='grita', ojo=0, feliz=1, ceja=18, ceja_inc=-6, cab=(8 * math.sin(t * 8.4), -10 * b), ladea=9 * math.sin(t * 8.4), hombros=-10 * b, inclina=3 * math.sin(t * 4.2)), 60 * b * k
def e_calle(c, t):
    """0: Juan celebra como si fuera la final. En t=0 es exactamente lo que muestra el cuadro del cierre."""
    z = 1 + .035 * t; c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100); c.drawImage(calle(False), -400, -300)
    for i in range(7): c.save(); c.translate(540, 1150); c.rotate(-60 + i * 20 + 5 * math.sin(t * 3)); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-90, -1500); q.lineTo(90, -1500); q.close(); p = rell((255, 236, 170), 26); p.setBlendMode(skia.BlendMode.kPlus); c.drawPath(q, p); c.restore()
    p, s = feliz(t); m = dict(p, habla=.8 + .2 * math.sin(t * 16), respira=resp(t), mano_i=(-250, -640 + 26 * math.sin(t * 16.8), -14), mano_d=(262, -650 - 26 * math.sin(t * 16.8), 18), **AZUL)
    def dib():
        bandera(c, -272, -650, 330, t, AZUL, 1, -16 + 10 * math.sin(t * 8.4)); persona(c, m, 'juan')
    en(c, 540, 1860 - s, 1.42, dib); confeti(c, t + .4); c.restore()
    if t > .14: aviso_liga(c, t - .14)
def aviso_liga(c, t):
    """El gancho de la fecha. No entra en t=0 para que el empalme con el cuadro del cierre siga limpio."""
    u = back(t / .22, 2.2); c.save(); c.translate(540, 372); c.scale(u, u); c.rotate(-2.5 + .8 * math.sin(t * 9))
    v = max(0, 1 - abs(t + .14 - T['arranca'] - .25) / .25); c.scale(1 + .05 * v, 1 + .05 * v); caja(c, -452, -70, 452, 92, 30, rell(TINTA), 10, BLA); letra(c, '¡ARRANCA LA LIGA!', 0, 50, 84, AMA if t + .14 > T['arranca'] else BLA, 900, maxw=820)
    f = fte(44, 900); w = f.measureText(LIGA) + 64; caja(c, -w / 2, -116, w / 2, -42, 37, rell(AMA), 8, TINTA); letra(c, LIGA, 0, -63, 44, TINTA, 900); c.restore()


# ------------------------------------------------------------ enero
def e_cuentas(c, t):
    g = t + ESC[1][0]; grande(c, degr((0, 0), (1080, 1920), [(255, 214, 150), (240, 168, 116)])); [c.drawRect(skia.Rect.MakeLTRB(x, 0, x + 44, H), rell((255, 246, 214), 60)) for x in range(-20, 1100, 100)]
    gr = g > T['campeones']; k = 10 * math.exp(-5 * (g - T['campeones'])) if gr else 0; c.translate(k * math.sin(t * 80), k * math.cos(t * 71)); c.save(); camara(c, 540, 960 - 14 * sm(g, T['campeones'], T['campeones'] + .3), 1 + .02 * t + .06 * sm(g, T['campeones'], T['campeones'] + .25))
    caja(c, 70, 400, 1010, 930, 26, degr((0, 400), (0, 930), [(196, 130, 84), (140, 84, 56)]), 8, (70, 36, 28)); caja(c, 100, 428, 980, 902, 12, degr((100, 428), (980, 902), [(42, 104, 82), (26, 74, 62)]), 6, (12, 44, 38))
    letra(c, 'LAS CUENTAS DE JUAN', 540, 500, 46, (255, 250, 226), 900)
    for i, (s, a) in enumerate((('1. Ganar todos los partidos', .15), ('2. Que los demás pierdan', .62), ('3. Listo', 1.02))):
        if t > a: c.save(); c.clipRect(skia.Rect.MakeLTRB(130, 540, 130 + 860 * sm(t, a, a + .32), 1060)); letra(c, s, 146, 572 + i * 66, 41, [(214, 240, 226), (214, 240, 226), AMA][i], 700, cen=False); c.restore()
    if gr:
        u = back(pr(g, T['campeones'] + .75, T['campeones'] + 1.0), 2.6); c.save(); c.translate(540, 806); c.rotate(-3); c.scale(max(u, .001), max(u, .001)); caja(c, -372, -62, 372, 62, 20, rell(AMA), 8, TINTA); letra(c, '¡CAMPEONES!', 0, 26, 76, TINTA, 900); c.restore()
    h = boca(g, 'campeones'); m = dict(respira=resp(t), ladea=4 * math.sin(t * 5) + (6 * math.sin(t * 13) if gr else 0), boca='grita' if gr else 'media', habla=h, ojo=1, pupila=.86 if gr else 1, ojo_i=1 if gr else .55, mira=(-.5, -.7) if not gr else (0, 0), ceja=16 if gr else 6, ceja_inc=-6 if gr else 10, gira=(-.3, -.3) if not gr else (0, -.1), cab=(0, -8 * h),
             mano_i=(-226, mez(-420, -640, sm(g, T['campeones'], T['campeones'] + .2)) + 12 * math.sin(t * 14), -20) if gr else (-300, -470 + 16 * math.sin(t * 17), -24), mano_d=(232, -640 + 14 * math.cos(t * 14), 20) if gr else (120, -190, 40), **AZUL)
    en(c, 560, 1850, 1.1, lambda: persona(c, m, 'juan')); c.restore()
    if gr: confeti(c, g - T['campeones'], 34, 1.3)
    vineta(c, 70); mes(c, 'ENERO', t + .2)


def juanito(c, m, t, salta):
    """Juan de cuerpo entero, para planos lejanos."""
    J = degr((-100, 0), (100, 0), [(92, 120, 180), (52, 74, 130), (34, 48, 94)])
    for l in (-1, 1):
        salchicha(c, [(l * 78, 0), (l * (96 + 26 * salta), 150), (l * (84 + 60 * salta), 300 - 60 * salta)], [74, 58, 48], J, 6, (20, 26, 60)); en(c, l * (100 + 60 * salta), 334 - 60 * salta, 1, lambda: caja(c, -62, -34, 62, 30, 28, rell(BLA), 7, TINTA))
    persona(c, m, 'juan')
def vecina(c, t):
    x, y, w, h = 86, 700, 250, 330; caja(c, x - 14, y - 14, x + w + 14, y + h + 14, 12, rell((255, 246, 226)), 8, (44, 22, 60)); c.save(); c.clipRect(skia.Rect.MakeLTRB(x, y, x + w, y + h)); c.drawRect(skia.Rect.MakeLTRB(x, y, x + w, y + h), degr((0, y), (0, y + h), [(255, 226, 140), (250, 170, 90)]))
    en(c, x + w / 2 - 6, y + h + 120, .5, lambda: persona(c, dict(respira=resp(t), ojo=.5 * parpadeo(t, 1.9, .9), mira=(.8, .55), gira=(.4, .15), boca='recta', ceja_inc=-6, ladea=3), 'abuela')); c.restore(); caja(c, x - 30, y + h + 8, x + w + 30, y + h + 42, 8, rell((236, 210, 180)), 7, (44, 22, 60))
def e_primera(c, t):
    """La misma celebración desde lejos: está solo."""
    g = t + ESC[2][0]; c.save(); camara(c, 540, 1140, 1.0 + .3 * (1 - sm(t, 0, .35))); c.drawImage(calle(True), -400, -300); vecina(c, t)
    q = skia.Path(); q.moveTo(840, 380); q.lineTo(300, 1790); q.lineTo(1010, 1790); q.close(); p = degr((840, 380), (640, 1790), [(255, 236, 160), (255, 220, 140), (255, 210, 130)]); p.setAlpha(70); p.setBlendMode(skia.BlendMode.kPlus); c.drawPath(q, p); c.drawLine(910, 1560, 910, 420, trazo(24, (44, 22, 60))); c.drawLine(910, 1560, 910, 420, trazo(12, (110, 96, 130))); caja(c, 780, 372, 930, 412, 18, rell((255, 240, 180)), 7, (44, 22, 60))
    para = sm(g, T['fecha'] + .1, T['fecha'] + .5); f, s = feliz(t); s *= (1 - para); elipse(c, 640, 1700, 170 - s * .6, 30, rell((20, 10, 40), 120))
    m = dict(f, habla=.8 * (1 - para), boca='grita' if para < .5 else 'sonrie', ojo=0 if para < .5 else parpadeo(t, 1.3), mira=(-.7, -.1), respira=resp(t), mano_i=(-240, -630 + 20 * math.sin(t * 17) * (1 - para), -14), mano_d=(250, -640 - 20 * math.sin(t * 17) * (1 - para), 18), **AZUL)
    if para > .5: m.update(cab=(0, 0), ladea=-5, gira=(-.35, 0), inclina=0, hombros=0)
    def d(): bandera(c, -262, -640, 300, t, AZUL, 1, -12 + 8 * math.sin(t * 8.4) * (1 - para)); juanito(c, m, t, s / 60)
    en(c, 640, 1540 - s * 1.2, .5, d)
    en(c, 330, 1700, .52, lambda: perro(c, dict(gira=(.5, -.1), mira=(.8, -.4), boca=0, lengua=0, ojo=parpadeo(t, 1.6, .5), ladea=12 * sm(g, T['fecha'], T['fecha'] + .3), oreja=6, ceja=6)))
    c.restore(); vineta(c, 130); marcador(c, '1', '0', 'MINUTO 9', g - T['van'], 440)
    if g > T['fecha']: u = back((g - T['fecha']) / .2, 2.4); en(c, 540, 586, u, lambda: (caja(c, -230, -36, 230, 36, 36, rell(AMA), 7, TINTA), letra(c, 'FECHA 1 DE 20', 0, 13, 38, TINTA, 900)))


# ------------------------------------------------------------ febrero, abril y junio
def luna(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=C((196, 196, 238)), BlendMode=skia.BlendMode.kMultiply)); p = radial((540, 900), 760, [(255, 210, 150), (130, 90, 90), (0, 0, 0)], [50, 24, 0]); p.setBlendMode(skia.BlendMode.kPlus); c.drawRect(skia.Rect.MakeWH(W, H), p)
def sofa(c, t, m, z=1.3, y=1690, cam=(540, 1000, 1.0), noche=False, atras=None, frente=None, objeto=None, x=540):
    c.save(); camara(c, cam[0], cam[1], cam[2] * 1.1); fondo(c, noche)
    if noche: lluvia(c, t)
    if atras: atras(c)
    en(c, x, y, z, lambda: persona(c, dict(respira=resp(t), **m), 'juan', objeto))
    if frente: frente(c)
    c.restore(); luna(c, t) if noche else luz(c, False, t); vineta(c, 120 if noche else 90)
def e_febrero(c, t):
    g = t + ESC[3][0]; P = T['proceso']; ch = back(pr(g, P - .05, P + .25), 1.6); tic = .16 * (math.sin(t * 37) > .55)
    m = dict(boca='o' if g < P - .05 else 'sonrie', ojo=1, ojo_d=1 - (tic * 3.4 if g > P else 0), pupila=.72 if g < P else .9, mira=(0, .1) if g < P else (.1, 0), ceja=20 if g < P else 12, ceja_inc=-12, ladea=0 if g < P else 6, gira=(0, .1), chorrea=mez(.1, 1.5, sm(g, T['perdieron'], P + 1.2)), cab=(3 * math.sin(t * 40) * (g > P), 0),
             mano_i=(-196, mez(-60, -234, ch), 0), mano_d=(196, mez(-60, -234, ch), 0), **VERDE)
    def tabla(c):      # el proceso, según Juan
        if ch <= .01: return
        c.save(); c.translate(0, -262 + 320 * (1 - ch)); c.rotate(1.5 * math.sin(t * 9)); caja(c, -200, -128, 200, 176, 12, rell((255, 253, 244)), 7, TINTA); letra(c, 'EL PROCESO', 0, -76, 40, TINTA, 900); P_ = [(-160, -36), (-96, -4), (-54, -24), (6, 50), (56, 34), (124, 120)]
        u = sm(g, P + .15, P + .9); n = max(2, int(1 + u * 5)); q = skia.Path(); q.moveTo(*P_[0]); [q.lineTo(*k) for k in P_[1:n + 1]]; c.drawPath(q, trazo(17, (226, 48, 52)))
        if u > .98: z = skia.Path(); z.moveTo(164, 158); z.lineTo(94, 138); z.lineTo(150, 88); z.close(); c.drawPath(z, rell((226, 48, 52)))
        c.restore()
    k = 14 * math.exp(-7 * max(0, g - T['perdieron'])) * (g > T['perdieron']); c.translate(k * math.sin(t * 90), k * math.cos(t * 77))
    sofa(c, t, m, cam=kf(g, [(ESC[3][0], (540, 960, 1.0)), (T['perdieron'], (540, 960, 1.03)), (T['perdieron'] + .1, (540, 900, 1.14)), (P - .05, (540, 900, 1.16)), (P + .15, (540, 960, 1.0)), (P + 2, (540, 970, 1.05))]), frente=lambda c: en(c, 540, 1740, 1.22, lambda: (tabla(c), [mano(c, l * 204, -240, l * 6, 'puno', -l) for l in (-1, 1)] if ch > .6 else None)), z=1.22, y=1740); mes(c, 'FEBRERO', t + .1)
    if g > T['perdieron'] - .05: marcador(c, '0', '3', 'FECHA 2', g - T['perdieron'] + .05, 478)
def radio(c, t, v):
    c.save(); c.rotate(-10 + 4 * v * math.sin(t * 50)); c.drawLine(40, -60, 84, -200, trazo(10, (60, 60, 80))); c.drawLine(40, -60, 84, -200, trazo(5, (210, 214, 230))); caja(c, -92, -64, 92, 74, 20, degr((-90, 0), (90, 0), [(255, 206, 110), (236, 140, 60)]), 7, (90, 44, 16)); elipse(c, -36, 6, 40 + 3 * v * math.sin(t * 60), 40, (70, 44, 50), 6, (90, 44, 16)); [c.drawLine(-60, -10 + k * 14, -12, -10 + k * 14, trazo(5, (200, 150, 110))) for k in range(3)]
    caja(c, 20, -34, 76, 0, 6, rell((255, 246, 214)), 5, (90, 44, 16)); elipse(c, 34, 32, 13, 13, (120, 60, 40)); elipse(c, 66, 32, 13, 13, (120, 60, 40)); c.restore()
def e_abril(c, t):
    g = t + ESC[4][0]; ra = g > T['radio'] - .15; uy = g > FIN['radio'] - .02; v = sm(g, T['radio'], FIN['radio']); d = sm(g, T['radio'] - .2, T['radio'] + .1)
    def tele(c):       # el televisor, castigado
        caja(c, 640, 640, 1090, 960, 22, degr((640, 640), (1090, 960), [(50, 46, 66), (22, 20, 34)]), 8, (12, 10, 20)); s = skia.Path(); s.addPath(curva([(610, 610), (1110, 600), (1130, 900), (1080, 1000), (980, 930), (880, 1010), (760, 930), (650, 1000), (600, 880)])); c.drawPath(s, degr((610, 600), (1110, 1000), [(250, 246, 255), (206, 204, 230)])); c.drawPath(s, trazo(8, (80, 72, 120)))
        for x in (720, 840, 980): c.drawPath(curva([(x, 640), (x - 12, 780), (x + 8, 910)], False), trazo(6, (170, 166, 204)))
        c.save(); c.translate(850, 740); c.rotate(-5); caja(c, -122, -40, 122, 40, 10, rell(AMA), 6, TINTA); letra(c, 'CASTIGADO', 0, 12, 32, TINTA, 900); c.restore()
    m = dict(boca=('grita' if uy else 'tiembla' if ra else 'triste'), habla=1 if uy else 0, ojo=(0 if uy else mez(.5, 1, d)) * (parpadeo(t, 2.1) if not ra else 1), pupila=mez(1, .7, d), mira=(.8, -.5) if not ra else (.6 * math.sin(t * 9), -.2), gira=(.4 * (1 - d) + .1, 0), ceja=mez(-4, 18, d), ceja_inc=mez(-14, -10, d), ladea=mez(-4, 11, d), hombros=mez(16, -8, d), cab=(4 * d * math.sin(t * 46), 0), chorrea=1.7,
             mano_d=(mez(110, 196, d), mez(-60, -600, d), 10), mano_i=(mez(-110, -150, d), mez(-60, -560 if uy else -500, d), 24, 'abierta' if uy else 'puno'), **ROJO)
    def ob(c):
        if d > .02: en(c, mez(130, 214, d), mez(-80, -640, d), 1.05, lambda: radio(c, t, v if not uy else 1.6))
    k = 16 * math.exp(-4 * (g - FIN['radio'])) if uy else 0; c.translate(k * math.sin(t * 90), k * math.cos(t * 77))
    sofa(c, t, m, 1.22, cam=(540, 950, 1.0 + .03 * d + .05 * v), noche=True, atras=tele, objeto=None, x=470, frente=lambda c: (en(c, 470, 1690, 1.22, lambda: (ob(c), persona(c, dict(respira=resp(t), **{**m}), 'juan', None, 'brazos'))) if d > .02 else None, en(c, 900, 1640, .92, lambda: teckel(c, dict(respira=2 * math.sin(t * 9), cola=4 * math.sin(t * 6), mira=(-.9, -.3), gira=(-.4, 0), ojo=parpadeo(t, 1.7, .4), ladea=-10 * d, boca=0)))))
    if ra and not uy:
        for i in range(3): u = (t * 1.8 + i / 3) % 1; c.drawCircle(790, 900, 90 + 170 * u, trazo(9, AMA, int(210 * (1 - u) * v)))
    mes(c, 'ABRIL', t + .1)
    if T['otra'] < g < T['radio'] - .1: marcador(c, '0', '2', 'FECHA 14', g - T['otra'], 480)
    if uy: onoma(c, '¡UUUY!', 540, 440, g - FIN['radio'], -6, 140)
def e_junio(c, t):
    g = t + ESC[5][0]; grande(c, radial((540, 860), 1300, [(74, 50, 126), (40, 24, 84), (18, 10, 44)])); q = T['eliminados']; k = 22 * math.exp(-7 * (g - q - .08)) if g > q + .08 else 0; c.translate(k * math.sin(t * 95), k * math.cos(t * 83)); c.save(); camara(c, 540, 960, 1 + .03 * t)
    caja(c, 110, 440, 970, 1146, 34, rell((250, 246, 255)), 9, TINTA); caja(c, 110, 440, 970, 540, 34, rell((104, 70, 214)), 9, TINTA); letra(c, 'CLASIFICAN 8', 540, 508, 48, BLA, 900)
    for i, (n, e, p) in enumerate((('1', 'El del vecino', '41'), ('2', 'El de la suegra', '38'), ('8', 'El de la ex', '30'), ('9', 'El de Juan', '29'))):
        y = (572, 690, 868, 1010)[i]; ult = i == 3
        if ult: c.drawLine(130, y - 14, 950, y - 14, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, Color=C((226, 48, 52)), PathEffect=skia.DashPathEffect.Make([26, 14], 0)))
        caja(c, 140, y + 4, 940, y + 106, 20, rell((255, 226, 120) if ult else [(236, 230, 250), (226, 218, 246)][i % 2]), 7 if ult else 0, TINTA); letra(c, n, 190, y + 74, 54, TINTA, 900)
        elipse(c, 272, y + 55, 30, 30, (lambda q: q['franja'] or q['ropa'][1])(EQS[int(t * 6) % 8 if ult else (4, 5, 7)[i]]), 6, TINTA); letra(c, e, 326, y + 73, 52, TINTA, 900 if ult else 700, cen=False, maxw=470); letra(c, p, 872, y + 74, 54, TINTA, 900)
    for i in range(3): elipse(c, 540 + (i - 1) * 46, 832, 9, 9, (150, 130, 190))
    c.restore(); mes(c, 'JUNIO', t + .1)
    if g > q: u = 1 + 1.6 * (1 - s01_((g - q) / .11)); c.save(); c.translate(540, 1262); c.rotate(-7); c.scale(u, u); caja(c, -450, -104, 450, 104, 24, rell((226, 40, 48), 238), 14, BLA); letra(c, 'ELIMINADOS', 0, 40, 112, BLA, 900, maxw=820); c.restore()
def s01_(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def e_jamas(c, t):
    g = t + ESC[6][0]; h = boca(g, 'jamas'); fin = g > FIN['jamas']; k = 13 * h; grande(c, radial((540, 900), 1200, [(255, 120, 70), (206, 36, 54), (84, 8, 40)] if not fin else [(112, 88, 150), (66, 48, 104), (30, 18, 58)]))
    if not fin:
        for i in range(18): c.save(); c.translate(540, 900); c.rotate(i * 20 + t * 26); q = skia.Path(); q.moveTo(0, -330); q.lineTo(-46, -1500); q.lineTo(46, -1500); q.close(); c.drawPath(q, rell((255, 214, 120), 46)); c.restore()
    c.translate(k * math.sin(t * 91), k * math.cos(t * 79)); z = 2.0 + .22 * sm(t, 0, 1.6) if not fin else 1.7
    m = dict(respira=resp(t), boca='grita' if not fin else 'recta', habla=h, ojo=mez(1, .72, h) if not fin else .55, pupila=.7 if not fin else .95, ceja=-8 if not fin else -3, ceja_inc=22 if not fin else 10, ladea=7 * math.sin(t * 9) * h, cab=(0, -14 * h), hombros=-20 * h, gira=(.12 * math.sin(t * 6), 0) if not fin else (0, 0), mira=(0, 0), chorrea=1.9, mano_i=(-196, -470 - 60 * h, -10) if not fin else (-150, -40), mano_d=(200, -500 + 50 * math.sin(t * 17) * h, 12) if not fin else (150, -40), **RAYAS)
    en(c, 540, 2120 if not fin else 1900, z, lambda: persona(c, m, 'juan'))
    if not fin:
        for l in (-1, 1):
            for i in range(4): u = (t * 2.2 + i / 4) % 1; elipse(c, 540 + l * (330 + 200 * u), 760 - 150 * u - 30 * i, 34 + 46 * u, 30 + 40 * u, rell(BLA, int(200 * (1 - u) * h)))
    vineta(c, 120)


# ------------------------------------------------------------ renuncias
def camiseta(c, k, z=1, t=0):
    L, M, O, K = k['ropa']; c.save(); c.scale(z, z); p = skia.Path(); [p.moveTo(*q) if i == 0 else p.lineTo(*q) for i, q in enumerate([(-54, -120), (-104, -98), (-180, -14), (-124, 36), (-96, 8), (-100, 134), (100, 134), (96, 8), (124, 36), (180, -14), (104, -98), (54, -120), (0, -72)])]; p.close()
    c.drawPath(p, trazo(18, K)); c.drawPath(p, degr((-150, -100), (150, 120), [L, M, O])); recorte(c, p)
    if k['franja']: [c.drawLine(x, -140, x, 150, trazo(26, k['franja'])) for x in range(-160, 180, 52)]
    c.restore(); c.drawPath(curva([(-54, -120), (0, -72), (54, -120)], False), trazo(17, k['cuello'])); c.restore()
def bolsa(c, z=1, lleno=1, t=0):
    c.save(); c.scale(z, z); elipse(c, 0, 176, 250, 34, rell((30, 10, 40), 110)); p = curva([(-86, -190), (86, -190), (150, -90), (222, 40), (212, 160), (0, 186), (-212, 160), (-222, 40), (-150, -90)]); forma(c, p, radial((-70, -60), 330, [(98, 92, 124), (50, 46, 70), (24, 22, 38)]), 8, (12, 10, 22))
    for q in ([(-60, -170), (-120, -30), (-150, 110)], [(20, -170), (40, 0), (10, 140)], [(80, -160), (140, 0), (160, 120)]): c.drawPath(curva(q, False), trazo(8, (132, 126, 160), 150))
    c.restore()
def e_catorce(c, t):
    g = t + ESC[7][0]; a, b = T['catorce'] + .05, FIN['catorce'] - .1; u = pr(g, a, b); n = min(14, 1 + int(u * 14)); grande(c, radial((540, 900), 1300, [(150, 196, 214), (92, 140, 176), (44, 74, 116)]))
    tira = math.sin(u * 14 * math.pi) if 0 < u < 1 else 0; l = 1 if n % 2 else -1; m = dict(respira=resp(t), boca='recta', ojo=.6, mira=(0, .5), ceja_inc=12, ceja=-3, gira=(0, .15), mano_i=(-240, -380 - 180 * abs(tira)) if l < 0 else (-190, -240), mano_d=(240, -380 - 180 * abs(tira)) if l > 0 else (190, -240), **ESQ)
    en(c, 540, 1500, 1.12, lambda: persona(c, m, 'juan'))
    for i in range(14):        # las catorce caen a la bolsa
        ini = a + (b - a) * i / 14; v = (g - ini) / .3
        if 0 <= v < 1: s = 1 if (i + 1) % 2 else -1; x = 540 + s * 420 * math.cos(v * math.pi / 2); y = mez(840, 1330, v ** 1.5) - 150 * math.sin(math.pi * v); c.save(); c.translate(x, y); c.rotate(s * (30 + 260 * v)); camiseta(c, EQS[i % 8], mez(1.0, .62, v)); c.restore()
    en(c, 540, 1420, 1 + .05 * abs(tira), lambda: bolsa(c, 1.0)); vineta(c, 90)
    c.save(); c.translate(540, 440); q = 1 + .1 * abs(tira); c.scale(q, q); caja(c, -360, -110, 360, 110, 34, rell((255, 253, 244)), 10, TINTA); letra(c, 'RENUNCIA N.º', -96, 18, 50, TINTA, 900, maxw=420); letra(c, str(n), 232, 38, 116, (226, 48, 52), 900); c.restore()
def e_casa(c, t):
    g = t + ESC[8][0]; u = sm(g, T['casa'] + .75, T['casa'] + 1.15); m = dict(boca='recta', ojo=.72 * parpadeo(t, 1.5, .8), mira=(mez(-.4, .95, u), mez(-.3, .6, u)), gira=(mez(-.35, .2, u), .05), ceja=mez(0, 8, u), ceja_inc=4, mano_i=(-60, -190, 60), mano_d=(70, -160, -60), **ESQ)
    def fr(c):
        en(c, 850, 1310, .86, lambda: bolsa(c)); c.save(); c.translate(894, 1132); c.rotate(24 + 5 * math.sin(t * 3)); camiseta(c, RAYAS, .56); c.restore(); en(c, 850, 1310, .86, lambda: (c.save(), c.clipRect(skia.Rect.MakeLTRB(-260, -118, 260, 220)), bolsa(c), c.restore()))
        c.save(); c.translate(848, 1326); c.rotate(-4); caja(c, -172, -72, 172, 74, 10, rell((255, 253, 244)), 6, TINTA); letra(c, 'BASURA', 0, -10, 52, (226, 48, 52), 900); letra(c, '(mañana la saco)', 0, 42, 30, TINTA, 700); c.restore()
        en(c, 160, 1680, .86, lambda: michi(c, dict(respira=resp(t) * .6, cola=9 * math.sin(t * 2.3), ojo=.6, mira=(.9, -.1), gira=(.5, 0))))
    sofa(c, t, m, 1.2, cam=kf(t, [(0, (560, 1040, 1.0)), (2.4, (620, 1040, 1.1))]), frente=fr, x=450)


# ------------------------------------------------------------ julio
def tele_luz(c, t): p = radial((540, 1900), 1300, [(150, 210, 255), (90, 140, 230), (0, 0, 0)], [int(74 + 20 * math.sin(t * 11) + 12 * math.sin(t * 23)), 40, 0]); p.setBlendMode(skia.BlendMode.kPlus); todo(c, p)
def e_julio(c, t):
    g = t + ESC[9][0]; o = kf(g, [(T['primer'], (0,)), (T['primer'] + .2, (1,)), (T['primer'] + .5, (1,)), (T['primer'] + .65, (0,)), (T['gol'] - .2, (0,)), (T['gol'], (1,))])[0]
    m = dict(boca='recta', ojo=.66, mira=(mez(-.9, .1, o), mez(-.5, .7, o)), gira=(mez(-.5, -.3, o), 0), ceja=2 + 6 * o, ceja_inc=10, mano_i=(66, -196, 80), mano_d=(-66, -170, -80), **ESQ)
    sofa(c, t, m, 1.3, cam=(540, 950, 1.0 + .03 * t), noche=True); tele_luz(c, t); mes(c, 'JULIO', t + .1)
    if g > T['julio'] + .3: u = back((g - T['julio'] - .3) / .2, 2.2); en(c, 540, 470, u, lambda: (caja(c, -330, -46, 330, 46, 46, rell(TINTA), 7, BLA), letra(c, '“Ya ni me importa”', 0, 14, 42, BLA, 800)))
def monito(c, k, t, z=1, rot=0):
    """Jugador inventado, de espaldas y sin número."""
    c.save(); c.rotate(rot); c.scale(z, z)
    for l in (-1, 1): salchicha(c, [(l * 26, 40), (l * 34, 120), (l * 30, 190)], [26, 20, 17], degr((0, 40), (0, 190), PM), 5, LH, 10); caja(c, l * 32 - 26, 180, l * 32 + 26, 208, 13, rell((30, 24, 44)), 0); salchicha(c, [(l * 58, -70), (l * 96, -20), (l * 104, 40)], [20, 17, 14], degr((0, -70), (0, 40), PM), 5, LH, 10)
    forma(c, curva([(-58, -100), (58, -100), (66, 20), (-66, 20)]), degr((-60, 0), (60, 0), k['ropa'][:3]), 6, k['ropa'][3]); caja(c, -64, 10, 64, 84, 24, rell(BLA), 6, TINTA); elipse(c, 0, -142, 40, 44, (60, 38, 32), 6, (26, 12, 12)); c.restore()
def e_gol(c, t):
    g = real = t + ESC[10][0]; tb, tn = T['rebote'] + .12, T['rebote'] + .36; tr = tn + .42; rep = g > tr
    if rep: g = tb - .16 + (g - tr) * .55
    grande(c, radial((540, 880), 1150, [(96, 120, 214), (48, 44, 110), (18, 12, 40)])); c.save(); camara(c, 540, 900, 1 + .05 * t); caja(c, 20, 470, 1060, 1290, 40, rell((36, 32, 52)), 10, (8, 6, 16)); c.save(); c.clipRect(skia.Rect.MakeLTRB(52, 502, 1028, 1258)); c.drawRect(skia.Rect.MakeLTRB(0, 480, 1080, 1300), degr((0, 480), (0, 760), [(70, 60, 120), (110, 96, 160)]))
    for i in range(150): elipse(c, 40 + i * 71 % 1010, 510 + i * 37 % 170, 12, 13, [(255, 206, 64), (240, 110, 100), (120, 190, 240), (230, 226, 244)][i % 4])
    for i in range(6): c.drawRect(skia.Rect.MakeLTRB(0, 720 + i * 92, 1080, 812 + i * 92), rell([(84, 178, 92), (70, 160, 80)][i % 2]))
    for x in range(560, 960, 34): c.drawLine(x, 560, x, 850, trazo(3, BLA, 130))
    for y in range(560, 860, 34): c.drawLine(550, y, 960, y, trazo(3, BLA, 130))
    q = skia.Path(); q.moveTo(546, 864); q.lineTo(546, 552); q.lineTo(964, 552); q.lineTo(964, 864); c.drawPath(q, trazo(24, TINTA)); c.drawPath(q, trazo(14, BLA))
    x, y = kf(g, [(ESC[10][0], (130, 1180)), (tb, (430, 1000)), (tn, (850, 660)), (tn + .3, (836, 840))]); go = g > tb
    en(c, 740, 750, .95, lambda: monito(c, AMAR, t, 1, 0 if not go else -58 * sm(g, tb, tn)))
    en(c, 452, 940, 1.22, lambda: monito(c, VINO, t, 1, 10 * res(g - tb, 20, 5) if go else 2 * math.sin(t * 6)))
    en(c, x, y, 1, lambda: (c.rotate(t * 700), elipse(c, 0, 0, 34, 34, BLA, 7, TINTA), [elipse(c, 20 * math.cos(k * 2.09), 20 * math.sin(k * 2.09), 9, 9, TINTA) for k in range(3)]))
    if 0 < g - tb < .5: onoma(c, '¡POC!', 300, 900, g - tb, -10, 74)
    c.restore(); c.drawRect(skia.Rect.MakeLTRB(52, 502, 1028, 1258), trazo(5, (120, 110, 160))); c.restore(); vineta(c, 90)
    if real <= tn: letra(c, 'EN VIVO', 540, 400, 54, BLA, 900, (TINTA, 16)); return
    u = back((real - tn) / .2, 2.2); marcador(c, '1', '0', 'REPETICIÓN' if rep else 'MINUTO 3', real - tn, 326); en(c, 540, 1450, max(u, .01), lambda: letra(c, 'DE NALGA, PERO GOL', 0, 0, 72, AMA, 900, (TINTA, 20), maxw=960))
def e_vuelve(c, t):
    g = t + ESC[11][0]; S_, G_ = T['susurro'], T['gritan']; puesta = g > S_ - .12
    if g < G_ - .03:
        if not puesta: m = dict(boca='recta', ojo=mez(.62, 1, sm(g, S_ - .5, S_ - .25)), mira=(kf(g, [(ESC[11][0] + .22, (0,)), (ESC[11][0] + .42, (.95,))])[0], .3), gira=(.1, 0), ceja=2, ceja_inc=8, mano_i=(66, -196, 80), mano_d=(-66, -170, -80), **ESQ)
        else: h = boca(g, 'susurro'); m = dict(boca='media', habla=h * .6, ojo=1, pupila=1.12, mira=(0, 0), ceja=10, ceja_inc=-10, ladea=5, cab=(0, 6), mano_i=(-120, -120), mano_d=(120, -120), **ROJO)
        z = 1.0 if not puesta else 1.24 + .1 * (g - S_); sofa(c, t, m, 1.3, cam=(540, 950 if not puesta else 930, z), noche=True, frente=None)
        if not puesta: tele_luz(c, t); return
        for i in range(10): u = pr(g, S_ - .12, S_ + .2); a = i * .628; 0 < u < 1 and c.drawLine(540 + math.cos(a) * mez(380, 620, u), 1300 + math.sin(a) * mez(300, 480, u), 540 + math.cos(a) * mez(430, 700, u), 1300 + math.sin(a) * mez(340, 550, u), trazo(14, AMA, int(255 * (1 - u))))
        return
    v = g - G_; k = EQS[int(v / .24) % 8]; h = boca(g, 'gritan'); f, s = feliz(v); grande(c, radial((540, 1000), 1300, [(255, 236, 150), (255, 176, 80), (226, 84, 90)]))
    for i in range(16): c.save(); c.translate(540, 1050); c.rotate(i * 22.5 + v * 40); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-90, -1600); q.lineTo(90, -1600); q.close(); c.drawPath(q, rell(BLA, 60)); c.restore()
    m = dict(f, habla=max(h, .5), respira=resp(t), mano_i=(-250, -640 + 26 * math.sin(v * 17), -14), mano_d=(262, -650 - 26 * math.sin(v * 17), 18), **k); z = mez(1.7, 1.42, back(pr(v, 0, .25)))
    def d(): bandera(c, -272, -650, 330, v, k, 1, -16 + 10 * math.sin(v * 8.4)); persona(c, m, 'juan')
    en(c, 540, 1880 - s, z, d); confeti(c, v + .5, 44, 1.4); estallido(c, v, 80, 1700, 40); estallido(c, v, 1000, 1700, 40)
    u = back(pr(v, .3, .55), 2.4); u > .01 and en(c, 540, 400, u, lambda: (c.rotate(-3), caja(c, -440, -78, 440, 78, 26, rell(TINTA), 10, BLA), letra(c, '¡SOMOS CAMPEONES!', 0, 26, 74, AMA, 900, maxw=800)))


# ------------------------------------------------------------ los cuadros y el empalme
def foto_juan():
    def f(c): c.translate(228, 150); sofa(c, .4, dict(boca='recta', ojo=.8, mira=(0, 0), ceja=2, ceja_inc=6, ladea=-4, mano_i=(66, -196, 80), mano_d=(-66, -170, -80), **AZUL), 1.3, cam=(540, 950, 1.06))
    return img('foto_juan', f, 1536, 1920)
CUA = ['hincha-millos', 'hincha-nacional', 'pareja-america', 'papa-hija-santafe', 'hincha-junior']
def arte_juan():
    def f(c): c.translate(228, 0); e_calle(c, 0)
    return img('arte_juan', f, 1536, 1920)
def cuadro_de(c, k, an, brillo=-1):
    if k not in CACHE: CACHE[k] = arte_juan() if k == 'juan' else skia.Image.fromarray(np.array(Image.open(R / f'web_preview/assets/images-cuadros-art-{k}.webp').convert('RGBA')), colorType=RGBA)
    CACHE['arte'] = CACHE[k]; marco(c, an, brillo)
def e_cuadros(c, t):
    g = t + ESC[12][0]; zi = DUR - .62; Z = s01_((g - zi) / .62) ** 1.25; an = 292; P = [(540, 640), (206, 640), (874, 640), (206, 1050), (540, 1050), (874, 1050)]
    b = an * .07; al = an * 1.25 - 2 * b; zf = 1920 / al; c.save(); z = zf ** Z; cx, cy = mez(540, P[0][0], min(1, Z * 1.6)), mez(960, P[0][1], 1 - (1 - Z) ** 2.2) if Z else 960
    c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy); c.drawRect(skia.Rect.MakeLTRB(-600, -600, 1700, 2600), radial((540, 780), 1500, [(150, 104, 248), (88, 48, 198), (44, 18, 108)]))
    for i in range(12): c.save(); c.translate(540, 840); c.rotate(i * 30 + t * 6); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1900); q.lineTo(130, -1900); q.close(); c.drawPath(q, rell(BLA, 13)); c.restore()
    ini, paso = ESC[12][0], (T['cuadro'] - .05 - ESC[12][0]) / 5
    if g < T['cuadro'] - .05:
        v = g - ini; a, b_ = 2.1 * paso, 3.7 * paso       # la foto de siempre, su cuadro y dos del catálogo
        if v < a + .1:
            e = back(v / .2, 1.8); c.save(); c.translate(540, 850); c.rotate(-4 - 9 * (1 - e)); c.scale(.8 + .2 * e, .8 + .2 * e); A = foto_juan(); caja(c, -350, -400, 350, 470, 10, rell((252, 248, 240)), 6, (150, 130, 126))
            c.drawImageRect(A, skia.Rect.MakeXYWH(308, 560, 920, 920 * 700 / 640), skia.Rect.MakeLTRB(-320, -370, 320, 330), SAM, skia.Paint(), skia.Canvas.kFast_SrcRectConstraint); letra(c, 'una foto cualquiera', 0, 420, 50, TINTA, 800); c.restore()
        if v >= a: 
            i = 0 if v < b_ else 1 + int((v - b_) / ((5 * paso - b_) / 2)); i = min(i, 2); w = v - (a, b_, b_ + (5 * paso - b_) / 2)[i]; e = back(w / .18, 1.8); c.save(); c.translate(540 + (1 - e) * 500 * (i > 0) * (-1) ** i, 860); c.rotate((-1) ** i * (3 + 9 * (1 - e))); cuadro_de(c, ('juan', CUA[1], CUA[3])[i], 740 * (.8 + .2 * e), pr(w, .08, .6)); c.restore()
            if i == 0 and w < .2: grande(c, rell(BLA, int(230 * (1 - w / .2))))
            if i == 0 and w > .1: letra(c, 'su cuadro', 540, 1440, 60, AMA, 900, (TINTA, 18))
    else:
        v = g - T['cuadro'] + .05
        for i, k in enumerate(['juan'] + CUA):
            e = back(pr(v, .04 * i, .3 + .04 * i), 1.5); x, y = P[i]; c.save(); c.translate(mez(540, x, e), mez(860, y, e)); c.rotate((0, -2, 2, 2, -1.5, -2)[i] * (1 - Z) * e); c.scale(max(e, .02), max(e, .02)); cuadro_de(c, k, an, pr(v, .5 + .1 * i, 1.1 + .1 * i)); c.restore()
        if Z < .5:
            o = 1 - min(1, Z * 6); u = back(pr(v, .35, .6), 2)
            if u > .01 and o > .02:
                c.saveLayerAlpha(None, int(255 * o)); letra(c, 'Cuadro + hoja para colorear + stickers', 540, 1300, 33, (255, 226, 140), 700); letra(c, 'Ilustraciones de ejemplo', 540, 1616, 25, (240, 230, 255), 600); letra(c, 'Producto no oficial, sin afiliación con los clubes', 540, 1650, 25, (240, 230, 255), 600); en(c, 540, 1390, u, lambda: (caja(c, -330, -58, 330, 58, 58, rell(AMA), 8, TINTA), letra(c, '$79.000 + envío', 0, 19, 54, TINTA, 900)))
                en(c, 540, 1520, u * (1 + .02 * math.sin(t * 7)), lambda: (caja(c, -400, -56, 400, 56, 56, degr((0, -56), (0, 56), [(64, 224, 124), (28, 178, 88)]), 7, (12, 70, 44)), letra(c, 'Pídelo en cuadrofan.com', 0, 14, 42, BLA, 800))); r = 58; q = skia.Path(); c.save(); c.translate(920, 1390); q.addCircle(0, 0, r); c.clipPath(q, True); pinta(c, logo(), -r, -r, 2 * r, 2 * r); c.restore(); c.restore()
    c.restore()


LIGA = '22 DE ENERO'      # fecha del arranque; cambiarla cada semestre
D = .1
ESC = [(0, e_calle), (T['cuentas'] - D, e_cuentas), (T['van'] - D, e_primera), (T['febrero'] - D, e_febrero), (T['abril'] - D, e_abril), (T['junio'] - D, e_junio), (T['jamas'] - .07, e_jamas), (T['catorce'] - D, e_catorce),
       (T['casa'] - .06, e_casa), (T['julio'] - D, e_julio), (T['gol'] - .07, e_gol), (T['rebote'] + 1.72, e_vuelve), (T['eres'] - D, e_cuadros)]
# subtítulos: grupos cortos, la palabra que suena va en amarillo
def subs(c, t):
    for i, (k, L) in enumerate(PAL):
        if T[k] - .03 <= t < min(FIN[k] + (.16 if k != 'mandaselo' else 9), T[PAL[i + 1][0]] - .03 if i + 1 < len(PAL) and k != 'mandaselo' else 99):
            G, a = [], []
            for w in L:
                a.append(w)
                if len(' '.join(x[0] for x in a)) >= 15 or len(a) == 4: G.append(a); a = []
            if a: G.append(a) if len(G) == 0 or len(a) > 1 or len(a[0][0]) > 7 else G[-1].extend(a)
            g = next(q for q in reversed(G) if t >= q[0][1] - .06 or q is G[0]); act = max((j for j, w in enumerate(g) if t >= w[1] - .04), default=0)
            if k == 'arranca': return      # ya está en el letrero
            if k == 'rebote' and t > T['rebote'] + .36: return      # deja leer el chiste
            y = 330 if k in ('eres', 'conoces', 'cuadro', 'mandaselo') else 1500; tam = 84 if y == 330 else 78; f = fte(tam, 900); esp = tam * .28; an = sum(f.measureText(w[0]) for w in g) + esp * (len(g) - 1); q = min(1, 900 / an); u = back((t - g[0][1] + .1) / .16, 2)
            if k == 'mandaselo' and t > DUR - .62: return
            if k == 'mandaselo':
                y = 282; v = back((t - T['renuncie'] + .04) / .2, 2.4)
                if v > .02: en(c, 540, 400, v, lambda: letra(c, 'antes de que renuncie', 0, 0, 60, AMA, 900, (TINTA, 18)), -2)
            c.save(); c.translate(540, y); c.scale(q * u, q * u); x = -an / 2
            for paso in (0, 1):
                x = -an / 2
                for j, (w, _) in enumerate(g):
                    if paso == 0: c.drawString(w, x, tam * .36 + 7, f, blur(trazo(26, (20, 8, 34), 170), 8)); c.drawString(w, x, tam * .36, f, trazo(20, TINTA))
                    else: c.drawString(w, x, tam * .36, f, rell(AMA if j == act else BLA))
                    x += f.measureText(w) + esp
            c.restore(); return
def cuadro(t):
    s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s; a, f = next(q for q in reversed(ESC) if t + 1e-6 >= q[0])
    if f is e_cuadros: arte_juan(); foto_juan()
    with s as c:
        c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); f(c, max(0, t - a)); c.restoreToCount(n); c.resetMatrix(); subs(c, t)
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _trab(i): return np.ascontiguousarray(cuadro(i / FPS)).tobytes()
def _mini(t): return Image.fromarray(cuadro(t)).resize((300, 533), Image.LANCZOS)


if __name__ == '__main__':
    if '--cuadros' in sys.argv:
        i = sys.argv.index('--cuadros'); ts = [float(x) for x in sys.argv[i + 1].split(',')]; col = 6; h = Image.new('RGB', (300 * col, 533 * ((len(ts) + col - 1) // col)))
        with Pool(4) as p:
            for k, a in enumerate(p.imap(_mini, ts)): h.paste(a, (k % col * 300, k // col * 533))
        h.save(sys.argv[i + 2]); sys.exit()
    import banda_juan
    d = R / 'videos/salida/juan'; d.mkdir(parents=True, exist_ok=True); b, m_ = d / 'banda_sonora.wav', d / 'master.wav'; banda_juan.hacer(b, [a for a, _ in ESC])
    for k in range(3):   # máster: -14 LUFS, pico real ≤ -1,5 dB
        x = subprocess.run(['ffmpeg', '-nostats', '-i', str(m_ if k else b), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g = (g if k else 0) - 14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', x)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(b), '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(m_)], check=True)
    if '--audio' in sys.argv: sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m_), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(d / 'el_es_juan.mp4')], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(_trab, range(round(DUR * FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); print('ok', ff.wait())

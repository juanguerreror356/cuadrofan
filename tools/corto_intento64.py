"""Corto animado sin voz: "Intento 64". Historia de ficción independiente: una dueña, un salchicha y un gato que jamás posan juntos.
Usa el par L05_CF-WEB-05-01 (3 fotos sueltas → 1 ilustración), que vive en revision_privada/ y NO se sube al repositorio.
Uso: python3 tools/corto_intento64.py [--cuadros t1,t2,… hoja.png | --audio]   |   sin argumentos: render completo"""
import math, re, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import skia
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from elenco import *
from corto_lucas import (R, W, H, FPS, RGBA, CACHE, fte, pr, sm, back, res, mez, kf, parpadeo, rotulo, T, img, pinta, caja, luz, vineta, marco,
                         corazon, camara, destello, chispas, logo, fondo, esquina)
from corto_cafe import blur, todo, suma, globo, resp

DUR = 25.5
PAR = R / 'revision_privada/antes-despues/pruebas-web'
def _sk(im): return skia.Image.fromarray(np.array(im.convert('RGBA')), colorType=RGBA)
_a = Image.open(PAR / 'L05_CF-WEB-05-01_antes.webp')
FOTOS = [_sk(_a.crop(b)) for b in ((0, 0, 784, 486), (0, 494, 389, 980), (398, 494, 784, 980))]      # ella · perro · gato
CACHE['arte'] = _sk(Image.open(PAR / 'L05_CF-WEB-05-01_despues.webp'))

YO, PE, GA = (540, 1660), (232, 1640), (858, 1640)
def en(c, x, y, z, f, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(z, z); f(); c.restore()
def sala(c, t, m=None, p=None, g=None, cam=(540, 1090, 1.12), frente=None, objeto=None, atras=None):
    c.save(); camara(c, *cam); fondo(c); c.drawRect(skia.Rect.MakeLTRB(-300, 1716, 1400, 2500), degr((0, 1716), (0, 2050), [(150, 84, 62), (206, 134, 92), (176, 104, 74)])); [c.drawLine(-300, y, 1400, y, trazo(5, (120, 64, 48), 110)) for y in (1790, 1880, 1990)]
    elipse(c, 540, 1960, 720, 190, radial((540, 1900), 720, [(255, 236, 206), (246, 206, 160), (232, 176, 130)]), 7, (130, 74, 50)); elipse(c, 540, 1960, 600, 150, trazo(10, (240, 112, 92))); c.drawRect(skia.Rect.MakeLTRB(-300, 1700, 1400, 1744), blur(rell((60, 20, 50), 130), 14))
    if atras: atras(c)
    if m is not None: en(c, *YO, .95, lambda: persona(c, dict(respira=resp(t), **m), 'lectora', objeto))
    if p is not None: en(c, PE[0] + p.pop('dx', 0), PE[1] + p.pop('dy', 0), 1.0, lambda: teckel(c, dict(respira=2 * math.sin(t * 9), cola=16 * math.sin(t * 17), **p)))
    if g is not None: en(c, GA[0] + g.pop('dx', 0), GA[1] + g.pop('dy', 0), .98, lambda: michi(c, dict(respira=resp(t) * .6, cola=9 * math.sin(t * 2.3), **g)))
    if frente: frente(c)
    c.restore(); luz(c, False, t); vineta(c, 80)


# ------------------------------------------------------------ 1 · intentos fallidos
def visor(c, n, cuenta, tc):
    for sx in (0, 1):
        for sy in (0, 1): c.drawPath(esquina((84, 996)[sx], (480, 1560)[sy], 1 - 2 * sx, 1 - 2 * sy), trazo(9, (255, 255, 255), 235))
    if n == 1: rotulo(c, T('Solo quería|*una foto de los tres*'), 9, 316, 70)
    else: pildora(c, n, 330)
    if cuenta:
        u = back((tc + (.12 if n == 1 and cuenta == '3' else 0)) / .16, 2.6); f = fte(190); w = f.measureText(cuenta); c.save(); c.translate(540, 590 if n == 1 else 560); c.scale(u, u); c.drawString(cuenta, -w / 2, 68, f, trazo(26, (43, 20, 62), 230)); c.drawString(cuenta, -w / 2, 68, f, rell((255, 255, 255))); c.restore()
def pildora(c, n, y, ):
    f = fte(40, 800); s = f'INTENTO {n}'; w = f.measureText(s) + 76; c.save(); c.translate(540, y); caja(c, -w / 2, -44, w / 2, 44, 44, rell((255, 206, 64)), 8, (43, 20, 62)); c.drawString(s, -w / 2 + 38, 15, f, rell((43, 20, 62))); c.restore()



def m_base(t, **k): return {**dict(boca='sonrie', mira=(0, .05), ojo=parpadeo(t, 3.3, .8), ceja=4, mano_i=(-150, -150, -30), mano_d=(150, -150, 30)), **k}
def a1(c, t):          # el gato, de espaldas
    llega = back(pr(t, .95, 1.4), 1.2); m = m_base(t, boca='rie' if t < 1.1 else 'o', ojo=1, ceja=4 + 14 * sm(t, 1.1, 1.3)); p = dict(boca=.7 + .2 * math.sin(t * 18), lengua_x=6, ladea=4 * math.sin(t * 3))
    g = dict(ojo=.55, parpado_inc=5, aplasta=.16 * sm(t, .55, .85)) if t < .95 else None
    sala(c, t, m, p, g, frente=(lambda c: en(c, mez(980, 556, llega), 1700 - 260 * math.sin(math.pi * pr(t, .95, 1.35)), 1.95, lambda: michi_espalda(c, dict(cola=10 * math.sin(t * 7))), 5 * res(t - 1.35))) if t >= .95 else None)
def a2(c, t):          # el perro no cupo
    x = mez(-160, 2500, pr(t, .3, 2.45)); m = m_base(t, boca='sonrie' if t < .8 else 'recta', mira=(kf(t, [(0, -.3), (.5, -.9), (1.5, .8), (2.4, .9)]), .5), ojo=1 if t < .9 else .62)
    g = dict(ojo=kf(t, [(0, .6), (.7, .6), (.9, 1)]), mira=(kf(t, [(.6, -.9), (1.6, .9)]), .2), gira=(kf(t, [(.6, -.5), (1.6, .5)]), .1), rendija=.24)
    sala(c, t, m, None, g, frente=lambda c: en(c, x, 1700, 1.4, lambda: teckel_lado(c, 1500, t)))
def a3(c, t):          # ellos perfectos; estornuda ella
    t *= 1.5 / 1.15
    k = sm(t, .75, 1.3); e = t > 1.42; m = m_base(t, boca='o' if k > .2 and not e else ('rie' if e else 'sonrie'), habla=.95 if e else 0, ojo_i=0 if e else 1 - .75 * k, ojo_d=.3 if e else 1 - .6 * k, ceja=4 + 18 * k * (not e), ceja_inc=4 + 10 * k, cab=((0, -16 * k) if not e else (26, 40)), ladea=-7 * k if not e else 15, gira=(0, -.5 * k) if not e else (.3, .7), mano_i=(-150, -150, -30), mano_d=(150, -150, 30))
    s = 14 * (e and t < 1.6) * math.sin(t * 90); sala(c, t, m, dict(boca=.75, dx=s), dict(boca=1, ojo=1, rendija=.42, ladea=-5, dx=s), cam=(540 + s, 1090, 1.12))
def a4(c, t):          # renunciaron
    sala(c, t, m_base(t, boca='recta', ojo=.52, ladea=-3, hombros=16, mira=(0, 0), ceja=-2), None, None, frente=lambda c: en(c, mez(1150, 700, sm(t, .1, 1.7)), 2010, 1.0, lambda: michi_espalda(c, dict(cola=14 * math.sin(t * 5)))))
INT = [(0, 3.0, a1, 1, 'El gato, de espaldas.', 1.62, -5), (3.0, 5.75, a2, 23, 'El perro no cupo.', 1.5, 4), (5.75, 8.0, a3, 48, 'Esta vez fue ella.', 1.15, -4), (8.0, 10.25, a4, 63, 'Renunciaron.', 1.25, 3)]
def intento(c, t):
    for a, b, f, n, pie, cl, rot in INT:
        if a <= t < b: break
    u = t - a
    if u < cl:
        f(c, u); q = cl / 3.02; i = min(2, int(u / q)); visor(c, n, '321'[i], u - i * q); return
    v = u - cl; im = _foto(n, f, cl + .02)
    c.drawImageRect(im, skia.Rect.MakeXYWH(-140, -240, W + 280, H + 480), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(ImageFilter=skia.ImageFilters.Blur(30, 30))); todo(c, rell((50, 20, 70), 120))
    z = mez(1.24, 1, back(pr(v, 0, .28), 1.5)); c.save(); c.translate(540, 940 + 4 * v); c.rotate(rot * back(pr(v, 0, .3))); c.scale(z, z)
    c.drawRect(skia.Rect.MakeLTRB(-440, -560, 460, 600), blur(rell((20, 6, 30), 150), 26)); c.drawRect(skia.Rect.MakeLTRB(-450, -580, 450, 590), degr((-400, -500), (400, 500), [(255, 255, 252), (238, 230, 218)]))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-405, -535, 405, 400)); c.drawImageRect(im, skia.Rect.MakeXYWH(0, 420, 1080, 1247), skia.Rect.MakeLTRB(-405, -535, 405, 400), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()
    ft = fte(60, 800); w = ft.measureText(pie); k = min(1, 800 / w); ft.setSize(60 * k); c.drawString(pie, -w * k / 2, 515, ft, rell((64, 30, 76))); c.restore(); destello(c, v)
    pildora(c, n, 268)
def _foto(n, f, t):
    if ('fi', n) not in CACHE:
        s = skia.Surface(W, H)
        with s as k: f(k, t)
        CACHE[('fi', n)] = s.makeImageSnapshot()
    return CACHE[('fi', n)]


# ------------------------------------------------------------ 2 · tres fotos sueltas → un cuadro
def madera(c):
    todo(c, degr((0, 0), (0, H), [(116, 62, 44), (164, 96, 62), (104, 54, 42)]))
    for y in range(40, 1960, 170): c.drawPath(curva([(-20, y), (340, y + 22), (700, y - 16), (1100, y + 10)], False), trazo(7, (82, 42, 32), 120))
POS = [(540, 760, 640, -3), (300, 1290, 430, -6), (782, 1300, 430, 5)]
def suelta(c, i, x, y, an, rot, z=1):
    F = FOTOS[i]; al = an * F.height() / F.width(); b = 16; c.save(); c.translate(x, y); c.rotate(rot); c.scale(z, z)
    c.drawRect(skia.Rect.MakeLTRB(-an / 2 - b + 8, -al / 2 - b + 16, an / 2 + b + 8, al / 2 + b + 16), blur(rell((20, 8, 20), 140), 20)); c.drawRect(skia.Rect.MakeLTRB(-an / 2 - b, -al / 2 - b, an / 2 + b, al / 2 + b), rell((255, 253, 248))); pinta(c, F, -an / 2, -al / 2, an, al); c.restore()
def sueltas(c, t):     # 10,25–13,75
    madera(c); todo(c, suma((540, 960), 1000, (255, 190, 110), 70))
    for i, (x, y, an, rot) in enumerate(POS):
        u = pr(t, .45 + i * .5, .72 + i * .5)
        if u > 0: suelta(c, i, x, y, an, rot + 12 * (1 - u), mez(1.7, 1, u * u) + .018 * res(t - .72 - i * .5, 20, 8))
    vineta(c, 90); rotulo(c, T('Pero por separado…|*sí posan.*'), t - .05, 340, 70)
def magia(c, t):       # 13,75–17
    u = sm(t, .1, 1.1); d = t - 1.15; k = sm(t, .3, 1.15); madera(c); todo(c, radial((540, 1000), 1300, [(255, 214, 130), (250, 150, 84), (150, 66, 110)], [int(40 + 215 * k), int(20 + 235 * k), int(255 * k)]))
    for i in range(14): c.save(); c.translate(540, 1000); c.rotate(i * 360 / 14 + t * 8); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-110, -1700); q.lineTo(110, -1700); q.close(); c.drawPath(q, rell((255, 246, 210), int(36 * k))); c.restore()
    if d < 0:
        for i, (x, y, an, rot) in enumerate(POS):
            a = math.atan2(y - 1000, x - 540) + 4.4 * u ** 2; r = math.hypot(x - 540, y - 1000) * (1 - u) ** .8; suelta(c, i, 540 + r * math.cos(a), 1000 + r * math.sin(a), an, rot + 300 * u ** 2 * (-1) ** i, 1 - .72 * u)
        todo(c, suma((540, 1000), 200 + 900 * u, (255, 236, 180), 230 * u ** 2))
    else:
        z = back(pr(d, 0, .4), 2.2); c.save(); c.translate(540, 1010); c.rotate(-1.5 + 1.2 * math.sin(d * 2)); c.scale(z, z); marco(c, 800 + 16 * d, pr(d, .7, 1.5)); c.restore()
    if t > .3: chispas(c, t, 540, 1000, 30, mez(200, 680, pr(t, .3, 1.6)))
    destello(c, d * .8); vineta(c, 70)
    if d > .1: rotulo(c, T('Tres fotos sueltas.|*Un solo cuadro.*'), d - .1, 330, 66)


# ------------------------------------------------------------ 3 · y sin querer… el intento 64
def final(c, t):       # 17–21,5
    q = sm(t, .5, 1.5); ve = t > 1.75; m = dict(boca='sonrie' if t < 1.75 else ('o' if t < 2.35 else 'recta' if t < 2.9 else 'rie'), habla=.6 * abs(math.sin(t * 15)) if 2.05 < t < 2.6 else 0, gira=(kf(t, [(0, 0), (1.7, 0), (1.9, -.3), (2.2, .3), (2.5, 0)]), kf(t, [(0, .6), (1.7, .6), (1.95, .15)])), mira=(kf(t, [(1.7, 0), (1.85, -.9), (2.15, -.9), (2.3, .9), (2.6, 0)]), .7 if not ve else .1), ojo=parpadeo(t, 3.1, .2) if t < 1.7 else 1, pupila=1 if not ve else .85, ceja=4 + 14 * ve, ceja_inc=8, llanto=sm(t, 2.7, 3.1), mano_i=(-196, -196, 60), mano_d=(196, -196, -60))
    p = dict(dx=30 * q, gira=(.7 * q, -.1), mira=(.8, -.2) if t < 2.9 else (0, 0), ladea=9 * q, boca=0 if 1.2 < t < 2.9 else .7); g = dict(dx=-26 * q, gira=(-.7 * q, -.1), mira=(-.8, -.2) if t < 2.9 else (0, 0), rendija=.5, ladea=-9 * q, ojo=1 if t < 2.9 else .62, parpado_inc=4 * (t > 2.9))
    if t > 2.9: p['gira'] = (.15, 0); g['gira'] = (-.15, 0)
    cam = kf(t, [(0, (540, 1240, 1.2)), (1.7, (540, 1230, 1.28)), (2.0, (540, 1130, 1.24)), (4, (540, 1130, 1.26))])
    ob = lambda c: en(c, 0, -176, 1, lambda: marco(c, 330, pr(t, .3, 1.1)))
    if t < 3.1:
        sala(c, t, m, p, g, cam=cam, objeto=ob)
        if 2.0 < t: globo(c, 'No se muevan.', 560, 480, t - 2.0, 1.05, (548, 630), 54)
        for i in range(4):
            u = pr(t, .7 + i * .2, 2.0 + i * .2)
            if 0 < u < 1 and t < 1.75: corazon(c, (150, 930, 250, 830)[i], 900 - 380 * u, 24 + i % 2 * 8, 12 * math.sin(u * 7 + i), int(235 * min(1, 4 * (1 - u))))
        return
    v = t - 3.1; im = _foto(64, lambda k, _: sala(k, 3.0, {**m, 'boca': 'rie', 'habla': 0, 'ojo': 0, 'feliz': 1, 'gira': (0, 0), 'ladea': 5}, dict(p, dx=30), dict(g, dx=-26), cam=(540, 1190, 1.2), objeto=ob), 0)
    madera(c); todo(c, suma((540, 960), 1000, (255, 196, 120), 120)); z = mez(1.25, 1, back(pr(v, 0, .3), 1.6)); c.save(); c.translate(540, 960); c.rotate(-3 + .8 * v); c.scale(z, z)
    c.drawRect(skia.Rect.MakeLTRB(-450, -580, 470, 650), blur(rell((20, 6, 30), 150), 26)); c.drawRect(skia.Rect.MakeLTRB(-460, -600, 460, 630), degr((-400, -500), (400, 500), [(255, 255, 252), (238, 230, 218)])); c.drawImageRect(im, skia.Rect.MakeXYWH(0, 400, 1080, 1290), skia.Rect.MakeLTRB(-415, -555, 415, 436), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    f = fte(66, 800); s = 'Intento 64.'; c.drawString(s, -f.measureText(s) / 2, 556, f, rell((64, 30, 76))); u = back(pr(v, .35, .6), 2.6)
    if u > 0: corazon(c, 330, 536, 34 * u, 10)
    c.restore(); destello(c, v); vineta(c, 80)


def cierre(c, t):      # 21,5–25,5
    t += .15; todo(c, radial((540, 780), 1300, [(140, 92, 244), (86, 46, 196), (42, 18, 104)]))
    for i in range(12): c.save(); c.translate(540, 760); c.rotate(i * 30 + t * 6); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1700); q.lineTo(130, -1700); q.close(); c.drawPath(q, rell((255, 255, 255), 12)); c.restore()
    rotulo(c, T('¿Los tuyos tampoco|*posan juntos*?'), t + .1, 330, 76)
    for i, (x, y, an, rot) in enumerate(((236, 700, 300, -8), (190, 960, 210, 6), (890, 790, 220, 8))): u = back(pr(t, .3 + i * .12, .6 + i * .12)); u > .01 and suelta(c, i, mez(540, x, u), y, an, rot * u, u)
    u = back(pr(t, .1, .42)); c.save(); c.translate(560, 820); c.scale(u, u); c.rotate(1.2 * math.sin(t * 2)); marco(c, 400, pr(t, 1.2, 2.0)); c.restore()
    f = fte(34, 700); s = 'Manda sus fotos sueltas. Nosotros los juntamos.'; k = min(1, 920 / f.measureText(s)); f.setSize(34 * k); c.drawString(s, 540 - f.measureText(s) / 2, 1172, f, rell((255, 226, 140), int(255 * sm(t, .7, 1.0))))
    u = back(pr(t, .6, .9)); r = 112; c.save(); c.translate(238, 1330); c.scale(u, u); q = skia.Path(); q.addCircle(0, 0, r); c.clipPath(q, True); pinta(c, logo(), -r, -r, 2 * r, 2 * r); c.restore()
    f = fte(44, 800); [c.drawString(s, 392, 1318 + j * 58, f, rell((255, 250, 240), int(255 * sm(t, .8 + j * .1, 1.1 + j * .1)))) for j, s in enumerate(('Historias que sí', 'puedes enmarcar.'))]
    u = back(pr(t, 1.1, 1.4)) * (1 + .025 * math.sin(t * 7)); c.save(); c.translate(540, 1532); c.scale(u, u); caja(c, -400, -64, 400, 64, 64, degr((0, -64), (0, 64), [(64, 224, 124), (28, 178, 88)]), 7, (12, 70, 44)); f = fte(40, 800); s = 'Escríbenos por WhatsApp'; c.drawString(s, -f.measureText(s) / 2, 14, f, rell((255, 255, 255))); c.restore()


ESC = [(0, 10.25, intento), (10.25, 13.75, sueltas), (13.75, 17.0, magia), (17.0, 21.5, final), (21.5, 99, cierre)]
def cuadro(t):
    s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s
    for a, b, f in ESC:
        if a <= t + 1e-6 < b:
            with s as c:
                c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); f(c, max(0, t - a)); c.restoreToCount(n); c.resetMatrix()
                g = fte(24, 600); x = 'Historia de ficción · imágenes de ejemplo hechas con IA'; [c.drawString(x, 540 - g.measureText(x) / 2, 1640, g, p) for p in (trazo(6, (30, 12, 46), 170), rell((255, 255, 255), 235))]
            break
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _trab(i): return np.ascontiguousarray(cuadro(i / FPS)).tobytes()
def _mini(t): return Image.fromarray(cuadro(t)).resize((300, 533), Image.LANCZOS)


if __name__ == '__main__':
    if '--cuadros' in sys.argv:
        i = sys.argv.index('--cuadros'); ts = [float(x) for x in sys.argv[i + 1].split(',')]; col = 8; h = Image.new('RGB', (300 * col, 533 * ((len(ts) + col - 1) // col)))
        with Pool(4) as p:
            for k, a in enumerate(p.imap(_mini, ts)): h.paste(a, (k % col * 300, k // col * 533))
        h.save(sys.argv[i + 2]); sys.exit()
    import banda_intento64
    d = R / 'videos/salida/intento64'; d.mkdir(parents=True, exist_ok=True); b, m_ = d / 'banda_sonora.wav', d / 'master.wav'; banda_intento64.hacer(b, DUR)
    for k in range(3):   # máster: -14 LUFS, pico real ≤ -1,5 dB
        x = subprocess.run(['ffmpeg', '-nostats', '-i', str(m_ if k else b), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g = (g if k else 0) - 14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', x)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(b), '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(m_)], check=True)
    if '--audio' in sys.argv: sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m_), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(d / 'intento64.mp4')], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(_trab, range(int(DUR * FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); print('ok', ff.wait())

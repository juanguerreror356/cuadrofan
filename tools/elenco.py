"""Elenco CuadroFan: personajes 2D originales por piezas (Skia), con volumen, giro de cabeza y expresiones.
perro(), dueno(), gato(): cada uno recibe un dict de pose; todo valor tiene un reposo por defecto."""
import math
import numpy as np
import skia

LINEA = (74, 40, 30)


def C(col, a=255):
    return skia.Color(int(col[0]), int(col[1]), int(col[2]), int(a))


def rell(col, a=255):
    return skia.Paint(AntiAlias=True, Color=C(col, a))


def trazo(w, col=LINEA, a=255):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=C(col, a),
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def degr(p0, p1, cols, pos=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [C(k) for k in cols], pos))


def radial(cen, r, cols, alfas=None):
    alfas = alfas or [255] * len(cols)
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(*cen), r, [C(k, a) for k, a in zip(cols, alfas)]))


def curva(pts, cerrada=True):
    """Spline Catmull-Rom → Bézier: formas orgánicas con pocos puntos."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0])
    g = (lambda i: pts[i % n]) if cerrada else (lambda i: pts[min(max(i, 0), n - 1)])
    for i in range(n if cerrada else n - 1):
        a, b, c_, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (c_[0] - a[0]) / 6, b[1] + (c_[1] - a[1]) / 6, c_[0] - (d[0] - b[0]) / 6, c_[1] - (d[1] - b[1]) / 6, *c_)
    if cerrada: p.close()
    return p


def forma(c, path, paint, w=6, linea=LINEA):
    c.drawPath(path, paint)
    if w: c.drawPath(path, trazo(w, linea))


def elipse(c, x, y, rx, ry, paint, w=0, linea=LINEA):
    r = skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)
    c.drawOval(r, paint if isinstance(paint, skia.Paint) else rell(paint))
    if w: c.drawOval(r, trazo(w, linea))


def salchicha(c, pts, radios, paint, w=6, linea=LINEA, n=26):
    """Extremidad de grosor variable a lo largo de una curva."""
    P = np.array(pts, float); t = np.linspace(0, len(P) - 1, n)
    m = skia.PathMeasure(curva(pts, False), False); L = m.getLength()
    cen = [m.getPosTan(L * k / (n - 1))[0] for k in range(n)]
    rad = np.interp(np.linspace(0, len(radios) - 1, n), range(len(radios)), radios)
    if w:
        for q, r in zip(cen, rad): c.drawCircle(q, r + w * .5, rell(linea))
        for (q, r), (q2, r2) in zip(zip(cen, rad), zip(cen[1:], rad[1:])): c.drawLine(q, q2, trazo(r + r2 + w, linea))
    for (q, r), (q2, r2) in zip(zip(cen, rad), zip(cen[1:], rad[1:])):
        s = skia.Paint(paint); s.setStyle(skia.Paint.kStroke_Style); s.setStrokeCap(skia.Paint.kRound_Cap); s.setStrokeWidth(r + r2 - w * .5); c.drawLine(q, q2, s)


def recorte(c, path):
    c.save(); c.clipPath(path, doAntiAlias=True)


def codo(h, m, l1, l2, signo):
    """Cinemática inversa de dos huesos."""
    dx, dy = m[0] - h[0], m[1] - h[1]; d = min(max(math.hypot(dx, dy), 1), l1 + l2 - 1)
    q = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); b = math.atan2(dy, dx)
    ops = [(h[0] + l1 * math.cos(b + k * q), h[1] + l1 * math.sin(b + k * q)) for k in (1, -1)]
    return max(ops, key=lambda o: signo * o[0] + o[1])  # el codo siempre hacia afuera y abajo


# ---------------------------------------------------------------- LUCAS (golden)
ORO, ORO_L, ORO_O, CREMA = (240, 176, 84), (255, 208, 128), (206, 128, 50), (255, 236, 204)
LP = (112, 58, 28)


def ojo_perro(c, x, y, e, lado):
    ab = e.get('ojo_i' if lado < 0 else 'ojo_d', e.get('ojo', 1))
    mx, my = e.get('mira', (0, 0)); k = e.get('pupila', 1)
    if ab < .14:
        c.drawPath(curva([(x - 30, y + 2), (x, y + (14 if e.get('feliz') is None else -16)), (x + 30, y + 2)], False), trazo(9, (52, 26, 18))); return
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - 35, y - 41, x + 35, y + 41))
    c.drawPath(p, rell((255, 252, 246)))
    recorte(c, p)
    ix, iy = x + mx * 12, y + my * 13
    elipse(c, ix, iy, 29 * k, 34 * k, degr((ix, iy - 34), (ix, iy + 34), [(34, 16, 14), (60, 30, 20), (150, 84, 40)]))
    elipse(c, ix, iy, 16 * k, 20 * k, (20, 10, 12))
    elipse(c, ix - 9, iy - 13, 10, 12, (255, 255, 255)); elipse(c, ix + 11, iy + 12, 5, 5, rell((255, 255, 255), 210))
    if e.get('llanto'): elipse(c, ix, y + 36, 30, 10, rell((190, 230, 255), 210))
    inc = e.get('parpado_inc', 0) * lado
    if ab < 1 or inc:
        yy = y - 44 + 88 * (1 - ab)
        q = skia.Path(); q.moveTo(x - 44, y - 60); q.lineTo(x + 44, y - 60); q.lineTo(x + 44, yy + inc); q.lineTo(x - 44, yy - inc); q.close()
        c.drawPath(q, rell((232, 164, 76))); c.drawLine(x - 40, yy - inc, x + 40, yy + inc, trazo(7, (52, 26, 18)))
    c.restore(); c.drawPath(p, trazo(5, (52, 26, 18)))


def perro(c, e, foto=None):
    """Origen: centro de la base, sentado de frente. Alto ≈ 610."""
    c.save(); sq = e.get('aplasta', 0); c.scale(1 + sq * .5, 1 - sq)
    # cola
    c.save(); c.translate(120, -70); c.rotate(e.get('cola', 0))
    salchicha(c, [(0, 0), (70, -20), (118, -84), (120, -160)], [26, 34, 38, 12], degr((0, 0), (110, -160), [ORO_O, ORO, CREMA]), 6, LP); c.restore()
    # ancas y cuerpo
    for l in (-1, 1): elipse(c, l * 118, -62, 66, 70, radial((l * 104, -90), 100, [ORO_L, ORO, ORO_O]), 6, LP)
    r = e.get('respira', 0)
    cu = curva([(-78, -350), (78, -350), (122 + r, -230), (134 + r, -90), (100, -4), (-100, -4), (-134 - r, -90), (-122 - r, -230)])
    forma(c, cu, degr((-130, -300), (130, 0), [ORO_L, ORO, ORO_O]), 6, LP)
    pe = curva([(-62, -330), (62, -330), (78, -220), (52, -170), (30, -138), (12, -160), (0, -118), (-14, -160), (-32, -138), (-54, -170), (-78, -220)])
    c.drawPath(pe, degr((0, -330), (0, -110), [(244, 206, 150), CREMA]))
    for l in (-1, 1):
        px, py = e.get('pata_i' if l < 0 else 'pata_d', (0, 0))
        elipse(c, l * 134, -12, 50, 25, degr((0, -36), (0, 14), [CREMA, (236, 190, 130)]), 6, LP)
        salchicha(c, [(l * 58, -196), (l * 60 + px * .6, -110 + py * .6), (l * 54 + px, -26 + py)], [38, 34, 30], degr((l * 58 - 34, 0), (l * 58 + 34, 0), [ORO_L, ORO, ORO_O]), 6, LP)
        X, Y = l * 54 + px, -16 + py
        elipse(c, X, Y, 46, 27, degr((0, Y - 26), (0, Y + 26), [CREMA, (240, 196, 138)]), 6, LP)
        for d in (-15, 15): c.drawLine(X + d, Y + 4, X + d, Y + 20, trazo(5, LP))
    # sombra de la cabeza sobre el pecho
    elipse(c, 0, -318, 116, 44, rell((130, 60, 20), 70))
    # pañoleta
    pa = curva([(-104, -352), (0, -326), (104, -352), (98, -306), (52, -250), (6, -196), (-6, -196), (-52, -250), (-98, -306)])
    forma(c, pa, degr((-90, -350), (60, -200), [(244, 72, 66), (212, 36, 44), (160, 20, 36)]), 6, (104, 14, 26))
    elipse(c, 0, -256, 14, 12, CREMA)
    for dx, dy in ((-18, -16), (-6, -25), (7, -25), (19, -16)): elipse(c, dx, -256 + dy, 6, 7.5, CREMA)
    # ---- cabeza
    tx, ty = e.get('gira', (0, 0)); hx, hy = e.get('cab', (0, 0))
    c.translate(hx, -360 + hy); c.rotate(e.get('ladea', 0)); hs = e.get('cab_aplasta', 0); c.scale(1 + hs * .6, 1 - hs); c.translate(0, -84)
    fx, fy = tx * 34, ty * 24
    ca = curva([(0, -152), (84, -138), (142, -76), (156, 8), (128, 92), (62, 132), (0, 140), (-62, 132), (-128, 92), (-156, 8), (-142, -76), (-84, -138)])
    forma(c, ca, radial((-50 + fx, -80 + fy), 290, [ORO_L, ORO, ORO_O]), 6, LP)
    recorte(c, ca)
    c.drawPath(curva([(fx * 1.1 - 15, -160), (fx * 1.1 + 15, -160), (fx + 24, -60), (fx + 54, 20), (fx - 54, 20), (fx - 24, -60)]), rell(CREMA, 235))
    for l in (-1, 1): elipse(c, l * 108 + fx, 40 + fy, 40, 28, rell((255, 120, 80), 60))
    c.restore()
    c.drawPath(curva([(-22, -146), (-30, -176), (-4, -164), (8, -186), (18, -160), (38, -168), (30, -142)]), rell(ORO_L)); c.drawPath(curva([(-22, -146), (-30, -176), (-4, -164), (8, -186), (18, -160), (38, -168), (30, -142)], False), trazo(6, LP))
    # hocico y boca
    b, le = e.get('boca', .35), e.get('lengua', .5)
    mx, my = fx * 1.35, fy * 1.3
    if b > .05:
        an, al = 54 + 8 * b, 24 + 64 * b
        bo = curva([(mx - an, my + 74), (mx, my + 66), (mx + an, my + 74), (mx + an * .74, my + 74 + al * .7), (mx, my + 74 + al), (mx - an * .74, my + 74 + al * .7)])
        forma(c, bo, degr((0, my + 70), (0, my + 74 + al), [(78, 20, 30), (140, 40, 50)]), 6, LP)
        recorte(c, bo); elipse(c, mx, my + 86 + al * .8, an * .62, al * .5, (246, 116, 128)); c.restore()
        if le > 0:
            sw = e.get('lengua_x', 0); y0 = my + 74 + al * .52; Lg = 30 + 66 * le
            lg = curva([(mx - 27, y0), (mx + 27, y0), (mx + 29 + sw * .6, y0 + Lg * .62), (mx + sw, y0 + Lg), (mx - 29 + sw * .6, y0 + Lg * .62)])
            forma(c, lg, degr((0, y0), (0, y0 + Lg), [(232, 90, 108), (255, 142, 150)]), 5, (150, 40, 60))
            c.drawLine(mx, y0 + 6, mx + sw * .7, y0 + Lg * .66, trazo(4, (206, 74, 94)))
    if foto is not None:
        c.save(); c.translate(mx, my + 96); c.rotate(-7); foto(c); c.restore()
    for l in (-1, 1): elipse(c, mx + l * 44, my + 52, 62, 46, radial((mx + l * 36, my + 34), 80, [(255, 248, 230), CREMA, (240, 206, 158)]))
    c.drawPath(curva([(mx - 100, my + 62), (mx - 58, my + 97), (mx - 14, my + 86), (mx, my + 62), (mx + 14, my + 86), (mx + 58, my + 97), (mx + 100, my + 62)], False), trazo(6, LP))
    c.drawLine(mx, my + 34, mx, my + 64, trazo(6, LP))
    for l in (-1, 1):
        for i, (a, q) in enumerate(((46, 50), (64, 62), (44, 70))): elipse(c, mx + l * a, my + q, 3.4, 3.4, (190, 130, 80))
    na = curva([(mx - 38, my + 2), (mx, my - 12), (mx + 38, my + 2), (mx + 24, my + 28), (mx, my + 40), (mx - 24, my + 28)])
    forma(c, na, degr((0, my - 12), (0, my + 40), [(84, 58, 62), (28, 16, 20)]), 4, (24, 12, 16)); elipse(c, mx - 10, my + 4, 13, 6, rell((255, 255, 255), 190))
    # ojos y cejas
    for l in (-1, 1):
        x, y = l * 68 + fx * (.75 - .1 * l * tx), -26 + fy
        ojo_perro(c, x, y, e, l)
        c.save(); c.translate(x, y - 60 - e.get('ceja', 0)); c.rotate(l * e.get('ceja_inc', 0)); elipse(c, 0, 0, 25, 9, (190, 112, 44)); c.restore()
    # orejas (colgantes, con inercia propia)
    for l in (-1, 1):
        c.save(); c.translate(l * 138 + fx * .12, -96 + fy * .3); c.scale(l, 1); c.rotate(-12 - e.get('oreja_i' if l < 0 else 'oreja_d', e.get('oreja', 0)))
        o = curva([(-34, -14), (14, -26), (56, 26), (72, 104), (52, 176), (18, 184), (-4, 124), (-22, 58)])
        forma(c, o, degr((-10, -20), (60, 180), [(226, 150, 66), (196, 114, 44), (158, 82, 32)]), 6, LP)
        c.drawPath(curva([(18, 36), (36, 90), (32, 146)], False), trazo(5, (150, 76, 30), 130)); c.restore()
    if e.get('lagrima'):
        for l in (-1, 1): elipse(c, l * 80 + fx, 24 + 30 * e['lagrima'], 8, 12, rell((170, 220, 255), 230))
    c.restore()


# ---------------------------------------------------------------- EL DUEÑO
PIEL, PIEL_L, PIEL_O = (232, 168, 122), (250, 194, 150), (196, 122, 82)
OLIVA, OLIVA_L, OLIVA_O = (112, 126, 78), (146, 160, 104), (74, 86, 54)
LH = (92, 46, 34); PELO = (58, 34, 28)


def mano(c, x, y, ang, tipo='puno', lado=1):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(lado, 1)
    piel = degr((-30, -30), (30, 40), [PIEL_L, PIEL, PIEL_O])
    if tipo == 'abierta':
        for a, L in ((-34, 54), (-12, 62), (10, 60), (30, 50)):
            r = math.radians(a); salchicha(c, [(math.sin(r) * 18, -math.cos(r) * 18), (math.sin(r) * L, -math.cos(r) * L)], [13, 11], piel, 5, LH, 8)
        salchicha(c, [(-20, 6), (-46, -14)], [14, 11], piel, 5, LH, 8)
        elipse(c, 0, 0, 33, 34, piel, 5, LH); elipse(c, 0, 0, 29, 30, piel)
    else:  # agarra: dedos doblados al frente
        elipse(c, 0, 0, 36, 36, piel, 5, LH)
        for k in range(4): salchicha(c, [(-6, -25 + k * 17), (26, -25 + k * 17)], [10, 9.5], piel, 4, LH, 6)
    c.restore()


def ojo_dueno(c, x, y, e, l):
    ab = e.get('ojo_i' if l < 0 else 'ojo_d', e.get('ojo', 1)); mx, my = e.get('mira', (0, 0))
    if ab < .12:
        s = -1 if e.get('feliz') else 1
        c.drawPath(curva([(x - 30, y + 4 * -s), (x, y + 13 * s), (x + 30, y + 4 * -s)], False), trazo(9, (50, 26, 22))); return
    p = curva([(x - 34, y + 4), (x - 20, y - 28), (x + 8, y - 34), (x + 33, y - 10), (x + 28, y + 22), (x, y + 33), (x - 26, y + 24)] if l > 0 else
              [(x + 34, y + 4), (x + 20, y - 28), (x - 8, y - 34), (x - 33, y - 10), (x - 28, y + 22), (x, y + 33), (x + 26, y + 24)])
    c.drawPath(p, degr((0, y - 34), (0, y + 20), [(226, 222, 230), (255, 255, 255)])); recorte(c, p)
    k = e.get('pupila', 1); ix, iy = x + mx * 13, y + my * 13
    elipse(c, ix, iy, 21 * k, 23 * k, degr((ix, iy - 23), (ix, iy + 23), [(58, 28, 18), (150, 90, 48)])); elipse(c, ix, iy, 11 * k, 12 * k, (24, 12, 12))
    elipse(c, ix - 7, iy - 9, 7, 8, (255, 255, 255)); elipse(c, ix + 8, iy + 8, 3.5, 3.5, rell((255, 255, 255), 200))
    if ab < 1:
        yy = y - 38 + 74 * (1 - ab); inc = e.get('parpado_inc', 0) * l
        q = skia.Path(); q.moveTo(x - 44, y - 60); q.lineTo(x + 44, y - 60); q.lineTo(x + 44, yy + inc); q.lineTo(x - 44, yy - inc); q.close()
        c.drawPath(q, rell((222, 156, 112))); c.drawLine(x - 40, yy - inc, x + 40, yy + inc, trazo(7, (50, 26, 22)))
    c.restore()
    if ab >= 1: c.drawPath(curva([(x - 34 * 1, y - 2), (x - 14, y - 32), (x + 14, y - 32), (x + 34, y - 2)], False), trazo(8, (50, 26, 22)))


def dueno(c, e, objeto=None):
    """Origen: asiento. Alto ≈ 830. manos: destinos (x, y) de cada mano; objeto(c) se dibuja entre el pecho y las manos."""
    c.save(); c.rotate(e.get('inclina', 0)); r = e.get('respira', 0); hu = e.get('hombros', 0)
    # capucha
    forma(c, curva([(-112, -440 + hu), (0, -500 + hu), (112, -440 + hu), (90, -380 + hu), (0, -350 + hu), (-90, -380 + hu)]), degr((0, -500), (0, -360), [(214, 200, 176), (250, 240, 218)]), 6, (120, 92, 70))
    to = curva([(-70, -440 + hu), (70, -440 + hu), (168, -400 + hu), (196 + r, -250), (190, -40), (170, 40), (-170, 40), (-190, -40), (-196 - r, -250), (-168, -400 + hu)])
    forma(c, to, degr((-190, -400), (190, 0), [OLIVA_L, OLIVA, OLIVA_O]), 6, (48, 54, 34))
    recorte(c, to)
    bu = curva([(-50, -470 + hu), (50, -470 + hu), (66, -300), (74, 60), (-74, 60), (-66, -300)])
    forma(c, bu, degr((-70, 0), (70, 0), [(255, 246, 226), (244, 230, 204), (216, 196, 166)]), 6, (80, 74, 50))
    for l in (-1, 1):
        c.drawPath(curva([(l * 26, -404 + hu), (l * 30, -340), (l * 24 + r, -280)], False), trazo(7, (196, 172, 140))); elipse(c, l * 24 + r, -276, 6, 9, (150, 120, 90))
        c.drawPath(curva([(l * 92, -160), (l * 140, -140), (l * 176, -150)], False), trazo(5, OLIVA_O))
    c.restore()
    # cuello
    hx, hy = e.get('cab', (0, 0))
    salchicha(c, [(0, -410 + hu), (hx * .6, -476 + hu + hy * .5)], [40, 38], degr((0, -480), (0, -400), [PIEL_O, PIEL]), 6, LH, 8)
    # ---- cabeza
    tx, ty = e.get('gira', (0, 0)); fx, fy = tx * 34, ty * 24
    c.save(); c.translate(hx, -454 + hu + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -128)
    masa = skia.Path()
    for x, y, q in ((-112, -40, 46), (-128, -92, 50), (-92, -146, 56), (-30, -176, 58), (38, -178, 58), (96, -146, 54), (128, -90, 50), (112, -38, 44), (0, -110, 118)):
        o = skia.Path(); o.addCircle(x + fx * .2, y, q); masa = skia.Op(masa, o, skia.PathOp.kUnion_PathOp)
    pelo = degr((-100, -220), (110, 0), [(112, 70, 52), PELO, (34, 18, 18)]); forma(c, masa, pelo, 6, (26, 12, 12))
    for l in (-1, 1): elipse(c, l * 124 - fx * .4, 14 + fy * .5, 23, 32, degr((0, -20), (0, 44), [PIEL, PIEL_O]), 6, LH)
    ca = curva([(0, -138), (84, -120), (122, -50), (118, 40), (82, 112), (34, 148), (-34, 148), (-82, 112), (-118, 40), (-122, -50), (-84, -120)])
    forma(c, ca, radial((-40 + fx, -40 + fy), 240, [PIEL_L, PIEL, PIEL_O]), 6, LH)
    recorte(c, ca)
    for l in (-1, 1): elipse(c, l * 78 + fx, 56 + fy, 32, 22, rell((240, 96, 76), 70))
    elipse(c, fx * .4, -128, 150, 56, rell((130, 66, 48), 90)); c.restore()
    # ojos, cejas, nariz
    for l in (-1, 1):
        x, y = l * 51 + fx * (1 - .1 * l * tx), 2 + fy; ojo_dueno(c, x, y, e, l)
        c.save(); c.translate(x + l * 3, y - 55 - e.get('ceja', 0)); c.rotate(l * e.get('ceja_inc', 0))
        c.drawPath(curva([(-l * 36, 7), (0, -9), (l * 38, 3), (0, 7)]), rell(PELO)); c.drawPath(curva([(-l * 34, 6), (0, -5), (l * 36, 3)], False), trazo(11, PELO)); c.restore()
    nx, ny = fx * 1.45, 50 + fy * 1.25
    elipse(c, nx, ny, 21, 16, radial((nx - 5, ny - 6), 26, [(255, 184, 146), (222, 142, 102)])); c.drawPath(curva([(nx - 17, ny + 9), (nx, ny + 17), (nx + 17, ny + 9)], False), trazo(5, PIEL_O))
    # boca
    m, bx, by = e.get('boca', 'sonrie'), fx * 1.25, 94 + fy * 1.15
    if m == 'rie':
        p = curva([(bx - 52, by - 12), (bx, by - 4), (bx + 52, by - 12), (bx + 36, by + 26), (bx, by + 42), (bx - 36, by + 26)])
        forma(c, p, rell((112, 26, 38)), 6, LH); recorte(c, p); elipse(c, bx, by - 14, 56, 19, (255, 255, 255)); elipse(c, bx, by + 42, 30, 20, (240, 106, 116)); c.restore()
    elif m == 'o':
        elipse(c, bx, by + 8, 19, 26, rell((112, 26, 38)), 6, LH)
    elif m == 'grita':
        p = curva([(bx - 36, by - 14), (bx + 36, by - 14), (bx + 42, by + 30), (bx, by + 50), (bx - 42, by + 30)]); forma(c, p, rell((112, 26, 38)), 6, LH)
        recorte(c, p); elipse(c, bx, by - 16, 40, 12, (255, 255, 255)); elipse(c, bx, by + 48, 28, 18, (240, 106, 116)); c.restore()
    elif m == 'triste': c.drawPath(curva([(bx - 32, by + 16), (bx, by - 1), (bx + 32, by + 16)], False), trazo(8, (120, 50, 44)))
    elif m == 'mueca': c.drawPath(curva([(bx - 38, by + 8), (bx - 18, by - 5), (bx, by + 8), (bx + 18, by - 5), (bx + 38, by + 8)], False), trazo(8, (120, 50, 44)))
    else: c.drawPath(curva([(bx - 42, by - 6), (bx, by + 18), (bx + 42, by - 6)], False), trazo(8, (120, 50, 44)))
    # rizos al frente
    fl = skia.Path()
    for x, y, q in ((-98, -96, 34), (-58, -122, 40), (-8, -128, 42), (44, -124, 40), (90, -100, 34), (16, -96, 25), (-38, -94, 24)):
        o = skia.Path(); o.addCircle(x + fx * .55, y + fy * .4, q); fl = skia.Op(fl, o, skia.PathOp.kUnion_PathOp)
    c.drawPath(fl, degr((-80, -160), (90, -70), [(118, 74, 54), PELO, (40, 22, 20)])); 
    for x, y, q in ((-60, -128, 24), (-4, -136, 26), (50, -128, 22), (-108, -100, 20), (-36, -186, 26), (40, -188, 26), (100, -150, 22)):
        c.drawArc(skia.Rect.MakeXYWH(x + fx * .4 - q, y - q, 2 * q, 2 * q), 190, 110, False, trazo(6, (160, 106, 76), 150))
    c.restore()
    if objeto is not None: objeto(c)
    # brazos
    for l, k in ((-1, 'mano_i'), (1, 'mano_d')):
        h = (l * 152, -372 + hu); q = e.get(k, (l * 150, -20)); q3 = q[:2]
        cod = codo(h, q3, 205, 190, l)
        salchicha(c, [h, cod, q3], [48, 42, 32], degr((h[0] - 60, 0), (h[0] + 60, 0), [OLIVA_L, OLIVA, OLIVA_O]), 6, (48, 54, 34))
        dx, dy = q3[0] - cod[0], q3[1] - cod[1]; d = math.hypot(dx, dy) or 1
        salchicha(c, [(q3[0] - dx / d * 14, q3[1] - dy / d * 14), (q3[0] + dx / d * 4, q3[1] + dy / d * 4)], [34, 33], rell((240, 226, 200)), 5, (110, 88, 66), 5)
        mano(c, q3[0] + dx / d * 34, q3[1] + dy / d * 34, q[2] if len(q) > 2 else math.degrees(math.atan2(dy, dx)) + 90, q[3] if len(q) > 3 else 'puno', l)
    c.restore()


def gato(c, t=0):
    """Primer plano de gato indignado. Origen: centro de la cara."""
    G, GL, GO, L = (142, 148, 168), (182, 188, 206), (96, 102, 124), (50, 50, 70)
    forma(c, curva([(-150, 120), (150, 120), (230, 420), (-230, 420)]), degr((0, 100), (0, 400), [G, GO]), 7, L)
    for l in (-1, 1):
        forma(c, curva([(l * 178, 0), (l * 186, -220), (l * 150, -230), (l * 40, -130)]), degr((0, -230), (0, 0), [GO, G]), 7, L)
        c.drawPath(curva([(l * 156, -70), (l * 160, -180), (l * 86, -120)]), rell((240, 160, 166)))
    ca = curva([(0, -150), (120, -130), (196, -30), (176, 92), (84, 156), (-84, 156), (-176, 92), (-196, -30), (-120, -130)])
    forma(c, ca, radial((-50, -70), 330, [GL, G, GO]), 7, L)
    for x in (-34, 0, 34): c.drawLine(x, -140, x * .7, -92, trazo(13, GO))
    for l in (-1, 1):
        p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(l * 84 - 48, -52, l * 84 + 48, 44)); c.drawPath(p, degr((0, -50), (0, 44), [(196, 214, 70), (250, 236, 120)]))
        recorte(c, p); elipse(c, l * 84, 4, 13, 38, (24, 20, 30)); elipse(c, l * 84 - 12, -4, 8, 9, (255, 255, 255))
        q = skia.Path(); q.moveTo(l * 84 - 60, -70); q.lineTo(l * 84 + 60, -70); q.lineTo(l * 84 + 60, -16 - l * 8); q.lineTo(l * 84 - 60, -16 + l * 8); q.close(); c.drawPath(q, rell(G)); c.drawLine(l * 84 - 56, -16 + l * 8, l * 84 + 56, -16 - l * 8, trazo(9, L)); c.restore(); c.drawPath(p, trazo(6, L))
        for k in (-14, 6, 26): c.drawLine(l * 70, 78 + k * .4, l * 216, 66 + k * 1.6, trazo(4, (240, 240, 250)))
        elipse(c, l * 30, 84, 40, 30, GL)
    forma(c, curva([(-20, 50), (20, 50), (0, 72)]), rell((240, 140, 150)), 5, L)
    c.drawPath(curva([(-54, 116), (-22, 98), (0, 82), (22, 98), (54, 116)], False), trazo(7, L))

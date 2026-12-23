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
    if tipo in ('abierta', 'anillo'):
        for a, L in ((-34, 54), (-12, 62), (10, 60), (30, 50)):
            r = math.radians(a); salchicha(c, [(math.sin(r) * 18, -math.cos(r) * 18), (math.sin(r) * L, -math.cos(r) * L)], [13, 11], piel, 5, LH, 8)
        salchicha(c, [(-20, 6), (-46, -14)], [14, 11], piel, 5, LH, 8)
        elipse(c, 0, 0, 33, 34, piel, 5, LH); elipse(c, 0, 0, 29, 30, piel)
        if tipo == 'anillo': c.save(); c.rotate(10); c.drawLine(-13, -40, 13, -40, trazo(12, (150, 96, 20))); c.drawLine(-12, -40, 12, -40, trazo(7, (255, 214, 90))); c.restore()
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
        c.drawPath(q, rell(e.get('parp', (222, 156, 112)))); c.drawLine(x - 40, yy - inc, x + 40, yy + inc, trazo(7, (50, 26, 22)))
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


# ---------------------------------------------------------------- PERSONAS POR ESTILO (abuela, abuelo y ellos de jóvenes)
GRIS = ((250, 250, 252), (222, 220, 226), (170, 168, 180), (140, 136, 150)); CAFE = ((112, 70, 52), (62, 38, 32), (34, 20, 20), (26, 12, 12))
LILA = ((206, 170, 226), (168, 126, 198), (120, 82, 152), (76, 46, 104)); CREMA_S = ((255, 248, 230), (238, 222, 192), (200, 176, 140), (120, 94, 66))
ESTILO = {
    'abuela': dict(pelo='mono', cab=GRIS, ropa=LILA, gafas=1, arrugas=1, mujer=1, cejas=(150, 146, 158)),
    'abuelo': dict(pelo='calva', cab=GRIS, ropa=CREMA_S, bigote=1, arrugas=1, camisa=1, cejas=(196, 194, 202)),
    'ella': dict(pelo='largo', cab=CAFE, ropa=LILA, mujer=1, cejas=(50, 30, 26)),
    'el': dict(pelo='corto', cab=CAFE, ropa=CREMA_S, camisa=0, cejas=(44, 26, 22)),
    'lectora': dict(pelo='largo', cab=((206, 104, 66), (150, 62, 44), (96, 36, 32), (60, 20, 22)), ropa=((84, 150, 150), (52, 112, 116), (30, 76, 84), (16, 46, 54)), gafas=1, mujer=1, cejas=(110, 48, 36))}
ESTILO['juan'] = dict(pelo='corto', cab=CAFE, ropa=CREMA_S, barba=1, corta=1, cejas=(40, 24, 22))   # la camiseta llega en la pose: ropa, franja, cuello
PM = ((255, 214, 184), (240, 184, 146), (206, 140, 104))


def _union(L, dx=0):
    m = skia.Path()
    for x, y, q in L: o = skia.Path(); o.addCircle(x + dx, y, q); m = skia.Op(m, o, skia.PathOp.kUnion_PathOp)
    return m


MASA = {'mono': ((-108, -36, 46), (-124, -88, 50), (-98, -142, 56), (-34, -174, 58), (34, -176, 58), (98, -142, 56), (124, -88, 50), (108, -36, 46), (0, -118, 112)),
        'corto': ((-108, -36, 32), (-116, -84, 40), (-92, -138, 48), (-38, -172, 52), (30, -180, 54), (90, -148, 50), (116, -88, 42), (108, -36, 32), (0, -110, 100)),
        'calva': ((-114, -8, 26), (-118, -48, 32), (-106, -88, 34), (106, -88, 34), (118, -48, 32), (114, -8, 26)),
        'largo': ((-116, -30, 50), (-126, -88, 52), (-98, -144, 58), (-34, -176, 60), (34, -178, 60), (98, -144, 58), (126, -88, 52), (116, -30, 50), (0, -118, 112))}


def mez_(a, b, u): return a + (b - a) * u


def persona(c, e, quien, objeto=None, fase='todo'):
    """Origen: asiento. Alto ≈ 820. fase: 'cuerpo' | 'brazos' | 'todo' (permite poner la mesa entre los dos)."""
    S = ESTILO[quien]; HL, HM, HO, HK = S['cab']; RL, RM, RO, RK = e.get('ropa', S['ropa']); e = dict(parp=(226, 164, 126), **e)
    c.save(); c.rotate(e.get('inclina', 0)); r = e.get('respira', 0); hu = e.get('hombros', 0)
    if fase != 'brazos':
        hx, hy = e.get('cab', (0, 0)); tx, ty = e.get('gira', (0, 0)); fx, fy = tx * 34, ty * 24
        if S['pelo'] == 'largo': forma(c, curva([(-120 + hx, -640), (120 + hx, -640), (176 + hx, -480), (168, -330), (110, -250), (-110, -250), (-168, -330), (-176 + hx, -480)]), degr((-150, -600), (150, -260), [HM, HO, HO]), 6, HK)
        to = curva([(-70, -436 + hu), (70, -436 + hu), (160, -400 + hu), (190 + r, -250), (186, -40), (168, 48), (-168, 48), (-186, -40), (-190 - r, -250), (-160, -400 + hu)])
        forma(c, to, degr((-190, -400), (190, 0), [RL, RM, RO]), 6, RK); recorte(c, to)
        if S.get('corta'):          # camiseta deportiva lisa o de franjas, sin escudos ni marcas
            if e.get('franja'):
                for xx in range(-168, 200, 84): c.drawPath(curva([(xx, -470), (xx * 1.06, -220), (xx, 70)], False), trazo(40, e['franja']))
            for l in (-1, 1): c.drawPath(curva([(l * 128, -330), (l * 150, -180), (l * 138, 40)], False), trazo(14, RO, 70))
        else: [c.drawPath(curva([(xx, -410), (xx * 1.06 + 4, -220), (xx, 60)], False), trazo(3, RO, 66)) for xx in range(-184, 200, 26)]
        if S['pelo'] == 'mono':   # saco abierto con blusa
            forma(c, curva([(-44, -468 + hu), (44, -468 + hu), (52, -300), (60, 66), (-60, 66), (-52, -300)]), degr((-60, 0), (60, 0), [(255, 250, 242), (246, 234, 220), (222, 204, 190)]), 5, RK)
            for by in (-340, -270, -200, -130): elipse(c, 0, by, 7, 7, (214, 184, 160))
        c.restore()
        if S.get('camisa'):
            for l in (-1, 1): forma(c, curva([(0, -372 + hu), (l * 22, -432 + hu), (l * 74, -440 + hu), (l * 70, -392 + hu), (l * 40, -350 + hu)]), degr((0, -440), (0, -350), [(214, 232, 250), (160, 190, 224)]), 5, (66, 84, 120))
        elif S.get('corta'):
            q = skia.Path(); q.moveTo(-66, -446 + hu); q.lineTo(0, -356 + hu); q.lineTo(66, -446 + hu); q.close(); c.drawPath(q, degr((0, -446), (0, -356), [PM[2], PM[1]])); k = skia.Path(); k.moveTo(-74, -440 + hu); k.lineTo(0, -350 + hu); k.lineTo(74, -440 + hu); c.drawPath(k, trazo(30, RK)); c.drawPath(k, trazo(19, e.get('cuello', RL)))
        else: forma(c, curva([(-66, -446 + hu), (0, -420 + hu), (66, -446 + hu), (72, -410 + hu), (0, -380 + hu), (-72, -410 + hu)]), degr((-70, 0), (70, 0), [RL, RM, RO]), 5, RK)
        salchicha(c, [(0, -414 + hu), (hx * .6, -474 + hu + hy * .5)], [38, 37], degr((0, -478), (0, -400), [PM[2], PM[1]]), 6, LH, 8)
        if e.get('corbatin'):
            for l in (-1, 1): forma(c, curva([(0, -388 + hu), (l * 46, -416 + hu), (l * 52, -388 + hu), (l * 46, -360 + hu)]), degr((0, -416), (0, -360), [(240, 80, 74), (180, 30, 44)]), 5, (100, 14, 26))
            elipse(c, 0, -388 + hu, 12, 14, (214, 50, 56), 4, (100, 14, 26))
        # ---- cabeza
        c.save(); c.translate(hx, -452 + hu + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -128)
        if S['pelo'] == 'mono': elipse(c, 6 - fx * .3, -226, 58, 50, radial((-10, -244), 80, [HL, HM, HO]), 6, HK); [c.drawPath(curva([(-34 - fx * .3, -226 + k), (6, -242 + k), (44 - fx * .3, -224 + k)], False), trazo(5, HO, 170)) for k in (0, 18)]
        forma(c, _union(MASA[S['pelo']], fx * .15), degr((-100, -210), (110, 0), [HL, HM, HO]), 6, HK)
        for l in (-1, 1):
            elipse(c, l * 122 - fx * .4, 16 + fy * .5, 22 + 4 * (not S.get('mujer')), 31, degr((0, -20), (0, 44), [PM[1], PM[2]]), 6, LH)
            if S.get('mujer'): c.drawCircle(l * 126 - fx * .4, 62 + fy * .5, 15, trazo(10, (140, 90, 24))); c.drawCircle(l * 126 - fx * .4, 62 + fy * .5, 15, trazo(5, (255, 210, 96)))
        q = 0 if S.get('mujer') else 8
        ca = curva([(0, -136), (82, -120), (121, -50), (119, 36), (88 + q, 102), (38 + q, 141), (-38 - q, 141), (-88 - q, 102), (-119, 36), (-121, -50), (-82, -120)])
        forma(c, ca, radial((-40 + fx, -40 + fy), 240, PM), 6, LH); recorte(c, ca)
        for l in (-1, 1): elipse(c, l * 78 + fx, 58 + fy, 34, 23, rell((244, 104, 98), 84))
        if S.get('barba'): elipse(c, fx * 1.1, 116 + fy, 104, 74, rell((92, 56, 50), 78)); elipse(c, fx * 1.2, 92 + fy, 52, 24, rell((240, 184, 146), 120))
        if e.get('pintura'):        # rayas de hincha en los cachetes; 'chorrea' las hace llorar
            for l in (-1, 1):
                for j, k in enumerate(e['pintura']):
                    y = 46 + j * 22 + fy; x = l * 80 + fx; c.drawLine(x - 25, y + l * 3, x + 25, y - l * 3, trazo(17, k, 235))
                    for q in (-15, 3, 17):
                        if e.get('chorrea'): c.drawLine(x + q, y, x + q, y + e['chorrea'] * (30 + (q * 7 + j * 11) % 34), trazo(7, k, 215))
        if S['pelo'] != 'calva': elipse(c, fx * .4, -122, 150, 58, rell((150, 90, 80), 74))
        else: elipse(c, -34 + fx * .5, -104, 34, 12, rell((255, 246, 232), 120))
        if S.get('arrugas'):
            for k in ((-84, 34), (-68, 26)) if S['pelo'] == 'calva' else (): c.drawPath(curva([(-k[1] + fx, k[0] + fy), (fx, k[0] - 5 + fy), (k[1] + fx, k[0] + fy)], False), trazo(3.5, PM[2], 120))
            for l in (-1, 1):
                for a in (-6, 8): c.drawLine(l * 96 + fx, 2 + a * .5 + fy, l * 112 + fx, a * 1.5 + fy, trazo(3.5, PM[2], 170))
                c.drawPath(curva([(l * 40 + fx * 1.3, 62 + fy), (l * 58 + fx * 1.2, 84 + fy), (l * 56 + fx * 1.2, 106 + fy)], False), trazo(4, PM[2], 170))
        c.restore()
        for l in (-1, 1):
            x, y = l * 51 + fx * (1 - .1 * l * tx), 4 + fy; ojo_dueno(c, x, y, e, l); ab = e.get('ojo_i' if l < 0 else 'ojo_d', e.get('ojo', 1))
            if S.get('mujer') and ab > .3: [c.drawLine(x + l * (30 + k * 2), y - 12 - k * 9 + (1 - ab) * 34, x + l * (43 + k * 1), y - 20 - k * 13 + (1 - ab) * 34, trazo(5, (50, 26, 22))) for k in (0, 1)]
            if e.get('llanto') and ab > .2: elipse(c, x + e.get('mira', (0, 0))[0] * 8, y + 24, 22, 6, rell((206, 236, 255), int(220 * e['llanto'])))
            c.save(); c.translate(x, y - 56 - e.get('ceja', 0)); c.rotate(l * e.get('ceja_inc', 4)); c.drawPath(curva([(-l * 30, 1), (l * 2, -7), (l * 34, 6)], False), trazo(9 if S.get('mujer') else 17, S['cejas'])); c.restore()
        # nariz y boca
        nx, ny = fx * 1.45, 50 + fy * 1.25; g = 1 if S.get('mujer') else 1.3
        elipse(c, nx, ny, 20 * g, 15 * g, radial((nx - 5, ny - 6), 28 * g, [(255, 200, 170), (226, 152, 116)])); c.drawPath(curva([(nx - 16 * g, ny + 8 * g), (nx, ny + 15 * g), (nx + 16 * g, ny + 8 * g)], False), trazo(5, (190, 112, 82)))
        m, bx, by, h = e.get('boca', 'sonrie'), fx * 1.25, 98 + fy * 1.15, e.get('habla', 0); lab = (190, 62, 76) if S.get('mujer') else (124, 54, 46)
        if m == 'grita':
            q = .35 + .65 * h; p = curva([(bx - 46, by - 16), (bx, by - 24), (bx + 46, by - 16), (bx + 40, by + 34 * q), (bx, by + 54 * q), (bx - 40, by + 34 * q)]); forma(c, p, rell((112, 26, 38)), 7, lab)
            recorte(c, p); elipse(c, bx, by - 24, 50, 16, (255, 255, 255)); elipse(c, bx, by + 56 * q, 32, 22, (240, 106, 116)); c.restore()
        elif h > .15: elipse(c, bx, by + 4, 20 + 5 * h, 5 + 17 * h, rell((112, 26, 38)), 7, lab)
        elif m == 'rie':
            p = curva([(bx - 48, by - 14), (bx, by - 6), (bx + 48, by - 14), (bx + 33, by + 20), (bx, by + 34), (bx - 33, by + 20)]); forma(c, p, rell((112, 26, 38)), 7, lab)
            recorte(c, p); elipse(c, bx, by - 16, 52, 18, (255, 255, 255)); elipse(c, bx, by + 36, 28, 18, (240, 106, 116)); c.restore()
        elif m == 'o': elipse(c, bx, by + 5, 14, 18, rell((112, 26, 38)), 7, lab)
        else:
            P = {'triste': [(-30, 13), (0, -1), (30, 13)], 'tiembla': [(-32, 11), (-12, 1), (0, 8), (12, 1), (32, 11)], 'recta': [(-28, 3), (0, 3), (28, 3)], 'media': [(-28, 6), (0, 9), (34, -5)]}.get(m, [(-38, -5), (0, 14), (38, -5)])
            c.drawPath(curva([(bx + a, by + b) for a, b in P], False), trazo(8, lab))
        if S.get('bigote'):
            ab_ = -7 * (h > .15 or m == 'rie'); forma(c, curva([(bx, by - 25 + ab_), (bx + 34, by - 30 + ab_), (bx + 66, by - 4 + ab_), (bx + 40, by - 2 + ab_), (bx, by - 9 + ab_), (bx - 40, by - 2 + ab_), (bx - 66, by - 4 + ab_), (bx - 34, by - 30 + ab_)]), degr((0, by - 30), (0, by), [HL, HM, HO]), 5, HK)
        # pelo al frente
        k = fx * .5
        F = {'mono': [(-116, -34), (-120, -100), (-72, -158), (0 + k, -170), (72, -158), (120, -100), (116, -34), (96, -78), (52, -106), (10 + k, -124), (-46, -108), (-94, -80)],
             'corto': [(-116, -36), (-122, -110), (-84, -176), (0, -206), (76, -190), (122, -120), (117, -36), (104, -78), (62, -98), (12 + k, -86), (-30 + k, -108), (-70, -84), (-100, -80)],
             'largo': [(-120, -20), (-126, -100), (-76, -164), (14 + k, -176), (80, -164), (126, -100), (120, -20), (104, -70), (66, -110), (30 + k, -138), (-20 + k, -108), (-84, -76)]}.get(S['pelo'])
        if F:
            forma(c, curva(F), degr((-90, -170), (100, -50), [HL, HM, HO]), 5, HK)
            for a, b, d in ((-86, -124, -50), (-40, -146, -30), (46, -146, 36), (88, -122, 52)): c.drawPath(curva([(a, b), (a * 1.12, b + 26), (a * 1.18 + d * .1, b + 48)], False), trazo(5, HO if S['pelo'] == 'mono' else (150, 98, 72), 150))
        if S['pelo'] == 'largo':
            for l in (-1, 1): salchicha(c, [(l * 116, -50), (l * 134, 40), (l * 118, 120), (l * 138, 210)], [24, 30, 30, 10], degr((l * 100, 0), (l * 150, 200), [HL, HM, HO]), 6, HK)
        if S['pelo'] == 'calva': c.drawPath(curva([(-70, -124), (-20, -152), (40, -146)], False), trazo(7, HM)); c.drawPath(curva([(-60, -118), (0, -140), (66, -128)], False), trazo(6, HL))
        if S.get('gafas'):
            gl = trazo(6, (176, 120, 60))
            for l in (-1, 1): x, y = l * 51 + fx, 7 + fy; c.drawCircle(x, y, 46, rell((214, 234, 246), 30)); c.drawCircle(x, y, 46, gl); c.drawPath(curva([(x - 30, y - 16), (x - 20, y - 28), (x - 6, y - 34)], False), trazo(5, (255, 255, 255), 170)); c.drawLine(l * 97 + fx, 2 + fy, l * 118 - fx * .3, 8 + fy, gl)
            c.drawPath(curva([(-6 + fx, 4 + fy), (fx, -2 + fy), (6 + fx, 4 + fy)], False), gl)
        L = e.get('lagrima', 0)
        if 0 < L < 1: x, y = -64 + fx, 42 + fy + 84 * L; c.drawLine(x, 40 + fy, x, y, trazo(7, (206, 238, 255), 120)); forma(c, curva([(x, y - 16), (x + 9, y + 2), (x, y + 12), (x - 9, y + 2)]), rell((190, 230, 255)), 3, (110, 160, 210))
        if e.get('sombrero'):
            forma(c, curva([(-86, -122), (-78, -212), (-40, -236), (0, -222), (40, -236), (78, -212), (86, -122)]), degr((-80, 0), (80, 0), [(190, 140, 96), (150, 100, 66), (104, 66, 44)]), 6, (60, 34, 24)); c.drawPath(curva([(-88, -136), (0, -120), (88, -136)], False), trazo(24, (74, 40, 34)))
            forma(c, curva([(-176, -116), (0, -138), (176, -116), (120, -92), (0, -100), (-120, -92)]), degr((-170, 0), (170, 0), [(200, 150, 104), (156, 106, 70), (110, 70, 48)]), 6, (60, 34, 24))
        c.restore()
    if objeto is not None: objeto(c)
    if fase != 'cuerpo':
        for l, k in ((-1, 'mano_i'), (1, 'mano_d')):
            h = (l * 144, -366 + hu); q = e.get(k, (l * 96, -44)); q3 = q[:2]; z = q[4] if len(q) > 4 else 1; cod = codo(h, q3, 196 * z, 184 * z, l * .5)
            if S.get('corta'):
                salchicha(c, [h, cod, q3], [40, 35, 28], degr((h[0] - 60, 0), (h[0] + 60, 0), PM), 6, LH)
                f = .74; s_ = (mez_(h[0], cod[0], f), mez_(h[1], cod[1], f)); salchicha(c, [h, s_], [48, 52], degr((h[0] - 60, 0), (h[0] + 60, 0), [RL, RM, RO]), 6, RK, 10)
                nx_, ny_ = -(cod[1] - h[1]), cod[0] - h[0]; d_ = math.hypot(nx_, ny_) or 1; g_ = (mez_(h[0], cod[0], f + .1), mez_(h[1], cod[1], f + .1)); c.drawLine(g_[0] - nx_ / d_ * 44, g_[1] - ny_ / d_ * 44, g_[0] + nx_ / d_ * 44, g_[1] + ny_ / d_ * 44, trazo(15, e.get('cuello', RL)))
                dx, dy = q3[0] - cod[0], q3[1] - cod[1]; d = math.hypot(dx, dy) or 1; mano(c, q3[0] + dx / d * 26, q3[1] + dy / d * 26, q[2] if len(q) > 2 else math.degrees(math.atan2(dy, dx)) + 90, q[3] if len(q) > 3 else 'puno', l); continue
            salchicha(c, [h, cod, q3], [46, 40, 32], degr((h[0] - 60, 0), (h[0] + 60, 0), [RL, RM, RO]), 6, RK)
            dx, dy = q3[0] - cod[0], q3[1] - cod[1]; d = math.hypot(dx, dy) or 1
            salchicha(c, [(q3[0] - dx / d * 14, q3[1] - dy / d * 14), (q3[0] + dx / d * 4, q3[1] + dy / d * 4)], [35, 34], rell(RL), 5, RK, 5)
            mano(c, q3[0] + dx / d * 33, q3[1] + dy / d * 33, q[2] if len(q) > 2 else math.degrees(math.atan2(dy, dx)) + 90, q[3] if len(q) > 3 else 'puno', l)
    c.restore()


def espalda(c, e, quien):
    """La misma persona vista de espaldas."""
    S = ESTILO[quien]; HL, HM, HO, HK = S['cab']; RL, RM, RO, RK = S['ropa']; r = e.get('respira', 0); hx, hy = e.get('cab', (0, 0)); c.save(); c.rotate(e.get('inclina', 0))
    for l in ((-1,) if e.get('sin_d') else (-1, 1)): salchicha(c, [(l * 146, -366), (l * 196, -210), (l * 186, 40)], [48, 48, 46], degr((l * 146 - 60, 0), (l * 146 + 60, 0), [RL, RM, RO]), 6, RK)
    to = curva([(-70, -440), (70, -440), (164, -402), (186 + r, -250), (182, 60), (-182, 60), (-186 - r, -250), (-164, -402)]); forma(c, to, degr((-190, -400), (190, 0), [RL, RM, RO]), 6, RK); recorte(c, to)
    for xx in range(-184, 200, 26): c.drawPath(curva([(xx, -430), (xx * 1.06, -220), (xx, 60)], False), trazo(3, RO, 66))
    c.restore(); salchicha(c, [(0, -416), (hx * .6, -480 + hy * .5)], [40, 40], degr((0, -480), (0, -410), [PM[2], PM[1]]), 6, LH, 8)
    c.save(); c.translate(hx, -452 + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -128)
    for l in (-1, 1): elipse(c, l * 124, 16, 24, 31, degr((0, -20), (0, 44), [PM[1], PM[2]]), 6, LH)
    if S['pelo'] == 'calva':
        forma(c, curva([(0, -138), (84, -120), (122, -50), (112, 50), (60, 116), (-60, 116), (-112, 50), (-122, -50), (-84, -120)]), radial((-30, -70), 240, PM), 6, LH)
        forma(c, curva([(-124, -46), (-80, -30), (0, -44), (80, -30), (124, -46), (122, 40), (70, 116), (0, 124), (-70, 116), (-122, 40)]), degr((-100, -40), (100, 110), [HL, HM, HO]), 6, HK)
        for a in (-84, -50, -17, 17, 50, 84): c.drawPath(curva([(a, -14), (a * .96, 40), (a * .7, 92)], False), trazo(5, HO, 170))
    else:
        forma(c, skia.Op(_union(MASA['mono']), curva([(-128, -60), (128, -60), (112, 60), (50, 118), (-50, 118), (-112, 60)]), skia.PathOp.kUnion_PathOp), degr((-100, -200), (110, 100), [HL, HM, HO]), 6, HK)
        elipse(c, 0, -190, 66, 58, radial((-16, -212), 90, [HL, HM, HO]), 6, HK)
        for a in (-80, -40, 0, 40, 80): c.drawPath(curva([(a, 96), (a * 1.1, 0), (a * .5, -124)], False), trazo(5, HO, 170))
        for l in (-1, 1): c.drawCircle(l * 126, 60, 15, trazo(10, (140, 90, 24))); c.drawCircle(l * 126, 60, 15, trazo(5, (255, 210, 96)))
    c.restore(); c.restore()


# ---------------------------------------------------------------- SALCHICHA (teckel) Y MICHI NARANJA
NE = ((104, 90, 98), (62, 52, 60), (34, 27, 35), (20, 13, 19)); FU = ((250, 194, 126), (220, 148, 84), (170, 100, 54))
NJ = ((255, 196, 120), (240, 148, 66), (200, 104, 40), (110, 50, 22)); BL = ((255, 252, 244), (238, 226, 210))


def ojo_bicho(c, x, y, rx, ry, e, l, iris, piel, L, rend=None):
    ab = e.get('ojo_i' if l < 0 else 'ojo_d', e.get('ojo', 1)); mx, my = e.get('mira', (0, 0))
    if ab < .12: s = -1 if e.get('feliz') else 1; c.drawPath(curva([(x - rx, y - 3 * s), (x, y + 10 * s), (x + rx, y - 3 * s)], False), trazo(8, L)); return
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); c.drawPath(p, rell((255, 253, 246))); recorte(c, p); ix, iy = x + mx * rx * .32, y + my * ry * .32
    elipse(c, ix, iy, rx * .86, ry * .88, degr((ix, iy - ry), (ix, iy + ry), iris)); elipse(c, ix, iy, rx * (rend or .5), ry * (.74 if rend else .55), (18, 10, 14)); elipse(c, ix - rx * .28, iy - ry * .34, rx * .26, ry * .28, (255, 255, 255)); elipse(c, ix + rx * .3, iy + ry * .34, rx * .13, ry * .13, rell((255, 255, 255), 210))
    if ab < 1:
        yy = y - ry - 4 + (2 * ry + 8) * (1 - ab); q = e.get('parpado_inc', 0) * l; k = skia.Path(); k.moveTo(x - rx - 9, y - ry - 20); k.lineTo(x + rx + 9, y - ry - 20); k.lineTo(x + rx + 9, yy - q); k.lineTo(x - rx - 9, yy + q); k.close(); c.drawPath(k, rell(piel)); c.drawLine(x - rx - 6, yy + q, x + rx + 6, yy - q, trazo(7, L))
    c.restore(); c.drawPath(p, trazo(5, L))


def cabeza_teckel(c, e):
    """Origen: centro del cráneo, de frente."""
    A, B, D, L = NE; tx, ty = e.get('gira', (0, 0)); fx, fy = tx * 26, ty * 20
    ca = curva([(0, -98), (62, -88), (96, -36), (92, 28), (60, 78), (0, 92), (-60, 78), (-92, 28), (-96, -36), (-62, -88)]); forma(c, ca, radial((-34 + fx, -56 + fy), 190, [A, B, D]), 6, L)
    for l in (-1, 1): elipse(c, l * 38 + fx, -52 + fy, 14, 10, FU[1])
    forma(c, curva([(fx - 40, 2 + fy), (fx, -20 + fy), (fx + 40, 2 + fy), (fx * 1.3 + 54, 56 + fy), (fx * 1.3 + 30, 100 + fy), (fx * 1.3 - 30, 100 + fy), (fx * 1.3 - 54, 56 + fy)]), radial((fx - 10, 20 + fy), 110, FU), 0)
    c.drawPath(curva([(fx - 15, -30 + fy), (fx + 15, -30 + fy), (fx * 1.4 + 20, 34 + fy), (fx * 1.4 - 20, 34 + fy)]), rell(B))
    for l in (-1, 1): ojo_bicho(c, l * 42 + fx, -16 + fy, 21, 25, e, l, [(40, 20, 14), (96, 54, 28), (150, 92, 48)], B, L)
    nx, ny = fx * 1.6, 42 + fy * 1.2; b = e.get('boca', 0)
    if b > .05:
        p = curva([(nx - 36, ny + 26), (nx, ny + 32), (nx + 36, ny + 26), (nx + 22, ny + 34 + 34 * b), (nx, ny + 40 + 44 * b), (nx - 22, ny + 34 + 34 * b)]); forma(c, p, rell((104, 26, 38)), 5, L); lx = e.get('lengua_x', 4); forma(c, curva([(nx + lx - 15, ny + 38), (nx + lx + 15, ny + 38), (nx + lx + 17, ny + 44 + 50 * b), (nx + lx, ny + 54 + 60 * b), (nx + lx - 17, ny + 44 + 50 * b)]), degr((0, ny + 38), (0, ny + 110), [(226, 84, 100), (255, 140, 150)]), 4, (130, 34, 50))
    c.drawPath(curva([(nx - 40, ny + 20), (nx - 20, ny + 33), (nx, ny + 20), (nx + 20, ny + 33), (nx + 40, ny + 20)], False), trazo(6, L)); forma(c, curva([(nx - 25, ny - 8), (nx, ny - 15), (nx + 25, ny - 8), (nx + 15, ny + 11), (nx, ny + 17), (nx - 15, ny + 11)]), degr((0, ny - 15), (0, ny + 15), [(70, 58, 66), (18, 12, 18)]), 4, L); elipse(c, nx - 8, ny - 7, 7, 4, rell((255, 255, 255), 190))
    for l in (-1, 1): c.save(); c.translate(l * 78 - fx * .3, -58); c.rotate(-l * e.get('oreja', 0)); forma(c, curva([(-l * 12, -12), (l * 26, 0), (l * 54, 66), (l * 50, 146), (l * 16, 164), (-l * 8, 120), (-l * 6, 50)]), degr((0, -10), (0, 160), [A, B, D]), 6, L); c.restore()


def teckel(c, e):
    """Origen: base, sentado de frente. Alto ≈ 470."""
    A, B, D, L = NE; r = e.get('respira', 0); c.save(); sq = e.get('aplasta', 0); c.scale(1 + sq * .5, 1 - sq)
    c.save(); c.translate(70, -34); c.rotate(e.get('cola', 0)); salchicha(c, [(0, 0), (56, -16), (96, -72)], [17, 13, 6], degr((0, 0), (90, -70), [B, A]), 6, L); c.restore()
    for l in (-1, 1): elipse(c, l * 76, -42, 46, 46, radial((l * 66, -60), 70, [A, B, D]), 6, L)
    cu = curva([(-52, -286), (52, -286), (76 + r, -160), (84 + r, -60), (62, -4), (-62, -4), (-84 - r, -60), (-76 - r, -160)]); forma(c, cu, degr((-80, -200), (80, 0), [A, B, D]), 6, L)
    for l in (-1, 1): elipse(c, l * 40, -186, 15, 24, radial((l * 38, -194), 32, FU))
    for l in (-1, 1): salchicha(c, [(l * 34, -120), (l * 38, -26)], [23, 20], degr((l * 34 - 20, 0), (l * 34 + 20, 0), [A, B, D]), 5, L); elipse(c, l * 40, -14, 30, 18, radial((l * 34, -20), 34, FU), 5, L); [c.drawLine(l * 40 + k, -10, l * 40 + k, 0, trazo(4, L)) for k in (-8, 8)]
    c.drawPath(curva([(-54, -276), (0, -254), (54, -276)], False), trazo(26, L)); c.drawPath(curva([(-54, -276), (0, -254), (54, -276)], False), trazo(17, (54, 120, 214)))
    for x in (-13, 13):
        for y in (-7, 7): c.drawCircle(x, -230 + y, 8, trazo(8, (110, 90, 60)))
    c.drawLine(-12, -230, 12, -230, trazo(20, (110, 90, 60))); [c.drawCircle(x, -230 + y, 7, rell((244, 224, 176))) for x in (-13, 13) for y in (-7, 7)]; c.drawLine(-12, -230, 12, -230, trazo(12, (244, 224, 176)))
    hx, hy = e.get('cab', (0, 0)); c.translate(hx, -330 + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -44); cabeza_teckel(c, e); c.restore()


def teckel_lado(c, largo, t):
    """De perfil, caminando a la derecha. Origen: punta de la pata delantera. El cuerpo mide lo que haga falta."""
    A, B, D, L = NE; bo = 7 * math.sin(t * 24)
    c.save(); c.translate(-largo, -150 + bo * .5); c.rotate(-20 + 22 * math.sin(t * 30)); salchicha(c, [(0, 0), (-90, -30), (-160, -110)], [26, 18, 7], rell(B), 7, L); c.restore()
    for k, x in enumerate((-largo + 40, -largo + 110, -110, -40)):
        a = 26 * math.sin(t * 24 + k * 1.7); salchicha(c, [(x, -96), (x + a * .5, -50), (x + a, -14)], [36, 30, 24], degr((0, -100), (0, 0), [B, D]), 7, L); elipse(c, x + a + 12, -10, 36, 18, FU[1], 6, L)
    n = max(3, int(largo / 220)); P = [(-largo + 20 + (largo - 40) * i / n, -150 + bo * math.sin(i * 1.1 + t * 9)) for i in range(n + 1)]; salchicha(c, P, [84] + [88] * (n - 1) + [92], degr((0, -240), (0, -60), [A, B, D]), 7, L, 40)
    c.drawPath(curva([(x, y - 58) for x, y in P], False), trazo(12, (150, 134, 142), 120)); salchicha(c, [(-10, -170), (60, -270)], [70, 58], degr((0, -300), (0, -120), [A, B, D]), 7, L)
    c.drawLine(2, -262, 92, -204, trazo(34, L)); c.drawLine(4, -260, 90, -205, trazo(22, (54, 120, 214)))
    c.save(); c.translate(86, -330 + bo); forma(c, curva([(-66, -40), (0, -84), (70, -52), (170, -8), (222, 18), (214, 50), (120, 66), (20, 70), (-60, 40)]), degr((0, -80), (0, 70), [A, B, D]), 7, L); c.drawPath(curva([(60, 24), (150, 14), (212, 32), (204, 46), (120, 60), (56, 58)]), rell(FU[1])); elipse(c, 216, 10, 22, 17, (24, 16, 22), 5, L); elipse(c, 210, 4, 7, 4, (255, 255, 255))
    elipse(c, 54, -18, 19, 22, (255, 252, 246), 5, L); elipse(c, 60, -16, 14, 17, (60, 34, 22)); elipse(c, 56, -23, 5, 6, (255, 255, 255)); elipse(c, 58, -50, 13, 8, FU[1]); c.drawPath(curva([(206, 48), (150, 56), (104, 44)], False), trazo(6, L))
    c.translate(-22, -40); c.rotate(14 * math.sin(t * 24)); forma(c, curva([(-18, -10), (30, 0), (46, 80), (30, 160), (-20, 164), (-40, 80)]), degr((0, 0), (0, 160), [A, B, D]), 7, L); c.restore()


def michi(c, e):
    """Gato naranja sentado de frente. Origen: base. Alto ≈ 500."""
    A, B, D, L = NJ; r = e.get('respira', 0); k = e.get('cola', 0); c.save(); sq = e.get('aplasta', 0); c.scale(1 + sq * .5, 1 - sq)
    salchicha(c, [(60, -30), (140, -26), (176, -90), (150 + k, -160), (178 + k * 1.6, -214)], [22, 24, 23, 21, 14], degr((60, 0), (180, -200), [D, B, A]), 6, L)
    cu = curva([(-50, -270), (50, -270), (92 + r, -150), (112 + r, -52), (80, -4), (-80, -4), (-112 - r, -52), (-92 - r, -150)]); forma(c, cu, degr((-100, -200), (100, 0), [A, B, D]), 6, L); recorte(c, cu)
    for l in (-1, 1): [c.drawPath(curva([(l * 116, y), (l * 84, y + 6), (l * 58, y - 4)], False), trazo(13, D, 190)) for y in (-170, -128, -86)]
    elipse(c, 0, -206, 44, 62, BL[0]); c.restore()
    for l in (-1, 1): salchicha(c, [(l * 27, -130), (l * 30, -26)], [23, 21], degr((l * 27 - 22, 0), (l * 27 + 22, 0), [A, B, D]), 5, L); elipse(c, l * 32, -14, 30, 18, degr((0, -30), (0, 4), BL), 5, L); [c.drawLine(l * 32 + q, -10, l * 32 + q, 0, trazo(4, L)) for q in (-8, 8)]
    hx, hy = e.get('cab', (0, 0)); tx, ty = e.get('gira', (0, 0)); fx, fy = tx * 24, ty * 18; c.translate(hx, -290 + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -74)
    for l in (-1, 1):
        c.save(); c.translate(l * 74 - fx * .3, -56); c.rotate(l * e.get('oreja', 0)); forma(c, curva([(-l * 34, 6), (l * 8, -86), (l * 22, -88), (l * 42, 20)]), degr((0, -90), (0, 10), [B, D]), 6, L); c.drawPath(curva([(-l * 16, -6), (l * 11, -60), (l * 26, 6)]), rell((255, 176, 166))); c.restore()
    ca = curva([(0, -92), (66, -84), (112, -28), (108, 34), (62, 82), (0, 92), (-62, 82), (-108, 34), (-112, -28), (-66, -84)]); forma(c, ca, radial((-34 + fx, -46 + fy), 200, [A, B, D]), 6, L); recorte(c, ca)
    for x in (-24, 0, 24): c.drawPath(curva([(x + fx * .6, -98), (x * .8 + fx * .8, -76), (x * .6 + fx, -56)], False), trazo(11, D))
    for l in (-1, 1): [c.drawLine(l * 116 + fx * .2, y, l * 84 + fx * .4, y + 5, trazo(9, D)) for y in (4, 28)]
    c.restore()
    for l in (-1, 1): elipse(c, l * 22 + fx * 1.2, 46 + fy, 31, 25, BL[0])
    elipse(c, fx * 1.2, 66 + fy, 24, 17, BL[0])
    for l in (-1, 1): ojo_bicho(c, l * 47 + fx, -4 + fy, 27, 28, e, l, [(120, 150, 50), (196, 204, 74), (250, 226, 110)], B, L, e.get('rendija', .2)); [c.drawLine(l * 44 + fx, 44 + q * .5 + fy, l * 132 + fx, 34 + q * 1.5 + fy, trazo(3.5, (255, 250, 240))) for q in (-8, 6, 20)]
    nx, ny = fx * 1.4, 30 + fy; forma(c, curva([(nx - 14, ny - 5), (nx + 14, ny - 5), (nx, ny + 10)]), rell((244, 130, 140)), 4, L); m = e.get('boca', 0); c.drawPath(curva([(nx - 27, ny + 18 - 6 * m), (nx - 13, ny + 26), (nx, ny + 13), (nx + 13, ny + 26), (nx + 27, ny + 18 - 6 * m)], False), trazo(5.5, L)); c.restore()


def michi_espalda(c, e):
    """El mismo gato, dándole la espalda a la cámara. Origen: base."""
    A, B, D, L = NJ; k = e.get('cola', 0); c.save()
    for l in (-1, 1): forma(c, curva([(l * 34, -330), (l * 62, -424), (l * 78, -424), (l * 98, -330)]), degr((0, -420), (0, -330), [B, D]), 6, L)
    elipse(c, 0, -316, 102, 80, degr((0, -390), (0, -240), [A, B]), 6, L); [c.drawPath(curva([(x, -386), (x * .9, -350), (x * .8, -322)], False), trazo(12, D)) for x in (-28, 0, 28)]
    cu = curva([(-60, -272), (60, -272), (112, -170), (138, -66), (96, -2), (-96, -2), (-138, -66), (-112, -170)]); forma(c, cu, degr((-120, -240), (120, 0), [A, B, D]), 6, L); recorte(c, cu)
    for y in (-226, -176, -126): c.drawPath(curva([(-120, y + 22), (0, y - 4), (120, y + 22)], False), trazo(15, D, 200))
    c.restore()
    for l in (-1, 1): elipse(c, l * 74, -12, 44, 20, degr((0, -30), (0, 6), BL), 5, L)
    salchicha(c, [(0, -50), (10 + k * .3, -170), (-14 + k * .8, -300), (24 + k * 1.4, -420), (70 + k * 2, -470)], [27, 28, 27, 25, 15], degr((-40, 0), (60, -400), [A, B, D]), 6, L); [c.drawLine(x + k * f - 22, y, x + k * f + 22, y - 8, trazo(12, D)) for x, y, f in ((2, -130, .25), (-6, -210, .5), (-10, -290, .8), (10, -370, 1.1))]; c.restore()

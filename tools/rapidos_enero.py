"""Cuatro videos rápidos de enero, sin voz: propósitos (persona, perro, hincha) y "Dáselo a…". Ficción con música y efectos sintetizados.
Uso: python3 tools/rapidos_enero.py persona|perro|hincha|daselo [--cuadros t1,t2,… hoja.png]"""
import math, re, subprocess, sys, wave
from multiprocessing import Pool
import cortos_enero as K
from cortos_enero import *
from corto_lucas import telefono
VER = (30, 150, 84); LIS = 2.0; PASO = 2.25; REM = 1.25; RES = 1.5; CIE = 4.25
ESTILO['hin'] = dict(pelo='corto', cab=((96, 64, 50), (60, 38, 34), (36, 22, 24), (18, 10, 14)), ropa=((255, 170, 90), (240, 116, 60), (190, 76, 50), (96, 32, 24)), corta=1, cejas=(40, 26, 26))
NOF = 'Ilustraciones de ejemplo'; NOFUT = 'Ilustraciones de ejemplo · Producto no oficial'      # NOFUT solo cuando salen diseños de fútbol
def fb(c, t, a, b, d): grande(c, radial((540, 860), 1500, [a, b, d])); rayos(c, 540, 860, t)
def papelitos(c, t, n=26):
    for i in range(n): c.save(); c.translate((i * 197) % 1080 + 20 * math.sin(t * 3 + i), ((i * 271) % 1920 + t * 420) % 1960 - 20); c.rotate(i * 40 + t * 200); c.drawRect(skia.Rect.MakeWH(28, 15), rell([AMA, (255, 130, 150), BLA, (120, 230, 180)][i % 4])); c.restore()
def tarjeta(c, t, n, s):
    u = back(pr(t, 0, .22), 1.5)
    def f():
        caja(c, -480, -92, 480, 92, 26, rell((255, 252, 244)), 9, TINTA); elipse(c, -400, 0, 54, 54, AMA, 7, TINTA); letra(c, str(n), -400, 24, 66, TINTA, 900); q = fte(62, 900); w = q.measureText(s); q.setSize(62 * min(1, 770 / w)); c.drawString(s, -318, 22, q, rell(TINTA))
    en(c, 540, 350, max(.01, u), f, -1.2)
def cama(c, t, quien):
    r = resp(t * .55); c.save(); camara(c, 540, 1060, 1.12 + .05 * sm(t, 0, 2.4)); fondo(c, True); en(c, 500, 1640, 1.3, lambda: persona(c, dict(respira=r, ojo=0, boca='o' if math.sin(t * 2.6) > 0 else 'sonrie', ladea=10, cab=(14, 10 + r), mano_i=(-60, -120, 60), mano_d=(120, -150, 60)), quien))
    forma(c, curva([(-160, 1500), (150, 1400 + r), (560, 1452), (900, 1392 + r), (1260, 1500), (1280, 2300), (-200, 2300)]), degr((0, 1380), (0, 1900), [(250, 190, 110), (210, 120, 70)]), 8, (90, 40, 20)); c.restore(); luz(c, True, t); vineta(c, 130)
    for i in range(3): w = (t * .5 + i / 3) % 1; letra(c, 'z', 800 + 60 * w + 14 * math.sin(t * 3 + i), 900 - 240 * w, 60 + 50 * w, (255, 250, 230), 900, (TINTA, 10))
def caja_envio(c, x, y, s): en(c, x, y, s, lambda: (caja(c, -150, -210, 150, 0, 8, degr((0, -210), (0, 0), [(226, 172, 112), (180, 124, 74)]), 8, (90, 52, 28)), caja(c, -28, -210, 28, 0, 0, rell((246, 214, 160)), 0), caja(c, 50, -80, 128, -28, 6, rell(BLA), 4, (90, 52, 28))))
def zapato(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); p = curva([(-150, -20), (-150, -130), (-90, -150), (-50, -100), (40, -76), (140, -52), (166, -10), (150, 20), (-146, 20)])
    for a, b, r in ((150, -66, 40), (110, -92, 34), (174, -24, 28)): o = skia.Path(); o.addCircle(a, b, r); p = skia.Op(p, o, skia.PathOp.kDifference_PathOp)
    c.drawPath(p, degr((0, -150), (0, 20), [(240, 96, 90), (190, 44, 60)])); c.drawPath(p, trazo(8, (90, 16, 34))); caja(c, -152, 4, 120, 34, 12, rell((250, 246, 238)), 7, (90, 16, 34)); [c.drawLine(-56 + i * 34, -98 + i * 9, -30 + i * 34, -66 + i * 9, trazo(9, BLA)) for i in range(3)]; c.restore()
def tele(c, t): caja(c, 610, 960, 1130, 1290, 22, degr((0, 960), (0, 1290), [(60, 62, 84), (24, 24, 40)]), 9, (12, 12, 22)); caja(c, 640, 988, 1110, 1262, 8, degr((640, 988), (640, 1262), [(110, 214, 130), (40, 150, 84)]), 0); c.drawLine(875, 988, 875, 1262, trazo(6, BLA, 160)); c.drawCircle(875, 1125, 56, trazo(6, BLA, 160)); x = 760 + 200 * math.sin(t * 2.4); elipse(c, x, 1120 + 50 * math.sin(t * 7), 15, 15, BLA, 4, TINTA); caja(c, 500, 1300, 1300, 1500, 8, degr((0, 1300), (0, 1500), [(176, 104, 62), (112, 60, 42)]), 8, (50, 22, 24))
# ------------------------------------------------ escenas (t desde que empieza cada una; k = remate)
def p0(c, t): fb(c, t, (255, 214, 120), (244, 120, 90), (130, 40, 110)); papelitos(c, t); en(c, 540, 1770, 1.5, lambda: persona(c, dict(respira=resp(t), boca='rie', ladea=4 * math.sin(t * 5), mano_i=(-190, -560 + 20 * math.sin(t * 9), -20, 'abierta'), mano_d=(190, -560 - 20 * math.sin(t * 9), 20, 'abierta')), 'el'))
def p1(c, t): cama(c, t, 'el')
def p2(c, t):
    fondo(c); caja(c, -200, 1420, 1300, 2300, 0, degr((0, 1420), (0, 1800), [(222, 148, 92), (150, 86, 54)]), 9, (70, 32, 26)); g = t > REM; en(c, 420, 1540, 1.35, lambda: persona(c, dict(respira=resp(t), boca='rie' if g else 'sonrie', mira=(.8, .1), gira=(.45, 0), ojo=parpadeo(t, 2.6, .8), mano_i=(-96, -44), mano_d=(220, -260, 60)), 'el'))
    for i in range(5 if g else 1): v = t - .3 if i == 0 else t - REM - .07 * i; caja_envio(c, (820, 860, 780, 850, 800)[i], mez(-200, 1440 - i * 196, back(pr(v, 0, .25), 1.1)), .96) if v > 0 else None
    luz(c, False, t); vineta(c, 90)
def p3(c, t): fb(c, t, (150, 226, 206), (50, 150, 160), (30, 60, 110)); celular(c, 540, 960, .96, lambda: (rejilla(c, 1500 * sm(t, 0, 1.2) + 60 * t), c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, -400), rell((250, 248, 252))), letra(c, '2.027 fotos', 0, -470, 66, TINTA, 900)), 2 * math.sin(t * 3))
def r_p(c, t): fb(c, t, (255, 214, 120), (244, 120, 90), (130, 40, 110)); papelitos(c, t); e = back(t / .24, 1.6); en(c, 540, 900, .7 + .3 * e, lambda: cuadro_de(c, 'papa-hijo-cumple', 720, pr(t, .2, .9)), 1.5 * math.sin(t * 2)); flash(c, t, .2)
def d0(c, t): fb(c, t, (150, 206, 250), (70, 110, 200), (50, 34, 110)); papelitos(c, t); m = dict(respira=resp(t), ojo=parpadeo(t, 2.4, 1.1), oreja=6 * math.sin(t * 4), ladea=5 * math.sin(t * 2), cola=20 * math.sin(t * 14)); en(c, 520, 1800, 2.3, lambda: (teckel(c, m), gorro(c, m)))
def d1(c, t): g = t > REM; fondo(c); caja(c, -200, 1400, 1300, 2300, 0, degr((0, 1400), (0, 1800), [(190, 220, 214), (120, 160, 170)]), 9, (40, 70, 84)); m = dict(respira=resp(t), mira=(-.9 if g else .7, .5 if not g else -.2), gira=(-.4 if g else .3, .1), ojo=parpadeo(t, 3, .4), oreja=5 * math.sin(t * 3)); en(c, 400, 1560, 1.95, lambda: teckel(c, m)); zapato(c, 800, 1560, 1.25, -6 + 3 * res(t - REM, 20, 5)); [zapato(c, 860, 1700, .9, 12), zapato(c, 640, 1730, .8, -14)] if g else None; luz(c, False, t); vineta(c, 90)
def d2(c, t): fondo(c); m = dict(respira=resp(t), mira=(.9 * math.sin(t * 4), -.2), oreja=5 * math.sin(t * 3), ojo=parpadeo(t, 2.7, .2)); en(c, 660, 1560, 1.85, lambda: (teckel(c, m), crema(c, m) if t > REM else None)); caja(c, -200, 1400, 1300, 2300, 0, degr((0, 1400), (0, 1800), [(222, 148, 92), (150, 86, 54)]), 9, (70, 32, 26)); en(c, 320, 1424, 1.0, lambda: torta(c, t, t > REM)); flash(c, t - REM, .14); luz(c, False, t); vineta(c, 90)
def d3(c, t): a6(c, t, {'solo': .1, 'once': 0})
def r_d(c, t): fb(c, t, (255, 190, 200), (230, 90, 130), (90, 30, 100)); o = sm(t, .1, .5); m = dict(respira=resp(t), ladea=-10 * o, gira=(0, -.1)); en(c, 540, 1560, 2.4, lambda: (teckel(c, m), ojitos(c, m, o, t))); [corazon(c, 540 + 390 * math.sin(i * 2.1), 1000 - (t * 300 + i * 130) % 560, 28 + i % 3 * 8, 14 * math.sin(t * 3 + i), 230) for i in range(7)]
def hin(c, t, e, x=540, y=1640, s=1.45, col=0): en(c, x, y, s, lambda: persona(c, dict(respira=resp(t), mano_i=(-96, -44), mano_d=(96, -44), **e), 'hin'))
def h0(c, t): fb(c, t, (150, 236, 170), (40, 150, 100), (16, 60, 70)); papelitos(c, t); hin(c, t, dict(boca='sonrie', ladea=3 * math.sin(t * 4), ojo=parpadeo(t, 2.4, .9), ceja=8), y=1800, s=1.55)
def cuarto(c, t): fondo(c); caja(c, -200, 1480, 1300, 2300, 0, degr((0, 1480), (0, 1900), [(186, 130, 96), (120, 74, 66)]), 8, (70, 36, 32)); tele(c, t)
def h1(c, t):
    g = t > REM; cuarto(c, t); q = 9 * math.sin(t * 40) if g else 0; e = dict(respira=resp(t), gira=(.4, 0), mira=(.8, 0), ojo=1 if g else parpadeo(t, 2.4, .5), mano_i=(-190, -520 + q, -20, 'abierta') if g else (-96, -44), mano_d=(210, -520 - q, 20, 'abierta') if g else (96, -44)); e.update(dict(habla=1, ceja=-12, ceja_inc=22, cab=(q, 0)) if g else dict(boca='media')); en(c, 380, 1660, 1.35, lambda: persona(c, e, 'hin')); globo(c, '¡ESO ES FALTA!', 420, 560, t - REM - .1, 9, (400, 760), 66) if g else None; luz(c, False, t); vineta(c, 90)
def h2(c, t):
    g = sm(t, REM - .2, REM + .1); cuarto(c, t); e = dict(respira=resp(t), gira=(.4 - .3 * g, .25 * g), mira=(.8 - .6 * g, .3 * g), boca='tiembla' if g > .5 else 'sonrie', llanto=g, lagrima=pr(t, REM, REM + .8), ceja=8 * g, ceja_inc=-20 * g, ojo=parpadeo(t, 2.6, .3), mano_i=(-60 * g - 96 * (1 - g), -44 - 420 * g, 20), mano_d=(60 * g + 96 * (1 - g), -44 - 420 * g, -20)); en(c, 380, 1660, 1.35, lambda: persona(c, e, 'hin')); luz(c, False, t); vineta(c, int(90 + 70 * g))
def h3(c, t):
    g = t > REM; fb(c, t, *(((255, 214, 120), (244, 110, 70), (120, 30, 60)) if g else ((120, 130, 160), (60, 66, 100), (24, 24, 50)))); q = abs(math.sin(t * 8)) if g else 0; e = dict(respira=resp(t), mano_i=(-200, -590, -20, 'puno') if g else (-96, -44), mano_d=(200, -590, 20, 'puno') if g else (60, -470, -20)); e.update(dict(habla=1, ceja=12) if g else dict(boca='recta', mira=(.5, -.8), ceja=4)); papelitos(c, t) if g else None; en(c, 540, 1700 - 60 * q, 1.5, lambda: persona(c, e, 'hin')); flash(c, t - REM, .16)
EQ = ['hincha-millos', 'hincha-nacional', 'hincha-junior', 'pareja-america', 'papa-hija-santafe']
def r_h(c, t): fb(c, t, (150, 236, 170), (40, 150, 100), (16, 60, 70)); papelitos(c, t); i = min(4, int(t / .3)); v = t - i * .3; en(c, 540, 900, .9 + .1 * back(v / .16, 2), lambda: cuadro_de(c, EQ[i], 720), (-3, 3)[i % 2])
G = {'persona': dict(tit=('MIS PROPÓSITOS', '2027'), it=[('Ir al gym', 'EL LUNES', p1), ('Ahorrar', 'EN FEBRERO', p2), ('Sacar las fotos del celular', '¡ESE SÍ!', p3)], hook=p0, res=r_p, frase='El único que vas a cumplir', kit=('papa-hijo-cumple', ('mama-hijo-cumple', 'picnic-monserrate')), ok=(2,), nota=NOF),
     'perro': dict(tit=('PROPÓSITOS', 'DE MI PERRO'), it=[('No comerme otro zapato', 'FALLÓ', d1), ('Respetar la comida ajena', 'FALLÓ', d2), ('Dormir en mi propia cama', 'NI DE RIESGOS', d3)], hook=d0, res=r_d, frase='Cumplió 0 de 3. Igual merece su cuadro.', kit=('globo-golden', ('gato-velero', 'yorkie-bici')), ok=()),
     'hincha': dict(tit=('ARRANCA LA LIGA:', 'PROPÓSITOS DE UN HINCHA'), it=[('No gritarle al televisor', 'MINUTO 2', h1), ('No sufrir por un partido', 'MINUTO 3', h2), ('Cambiar de equipo', '¡JAMÁS!', h3)], hook=h0, res=r_h, frase='Hay cosas que no se cambian', kit=('hincha-millos', ('hincha-nacional', 'papa-hija-santafe')), ok=(2,), nota=NOFUT)}
DA = [('B-CF-052', 'tu mamá'), ('B-CF-121', 'tu novio o tu novia'), ('B-CF-070', 'tus abuelos'), ('B-CF-116', 'tu perro'), ('B-CF-060', 'tu gato, aunque te ignore'), ('B-CF-073', 'tu mejor amiga'), ('B-CF-055', 'tu papá'), ('B-CF-054', 'tu casa nueva'), ('B-CF-122', 'tu familia completa')]
D0, DP, DF = 1.0, 1.0, 1.5
def carga(k):
    if k not in CACHE: CACHE[k] = skia.Image.fromarray(np.array(Image.open(R / f'web_preview/assets/banco/arte/{k}.webp').convert('RGBA')), colorType=RGBA)
COL = [((255, 190, 120), (236, 100, 84), (110, 30, 84)), ((150, 226, 206), (50, 150, 160), (30, 60, 110)), ((255, 214, 120), (240, 150, 60), (140, 60, 40)), ((200, 180, 255), (120, 90, 200), (50, 30, 110))]
def daselo(c, t):
    fin = D0 + DP * len(DA)
    if t < fin:
        i = max(0, int((t - D0) / DP)) if t > D0 else 0; v = t - D0 - i * DP if t > D0 else t; fb(c, t, *COL[i % 4]); k, s = DA[i]; carga(k); letra(c, 'Este 2027, dáselo a…', 540, 320, 72, BLA, 900, (TINTA, 22), 960)
        e = back(pr(v, 0, .18), 1.8); en(c, 540, 850, (.86 + .14 * e) * (1 + .03 * v), lambda: cuadro_de(c, k, 700, pr(v, .15, .7)), (-2.5, 2.5)[i % 2]); en(c, 540, 1440, back(pr(v, .04, .22), 2) or .01, lambda: letra(c, s, 0, 0, 92, AMA, 900, (TINTA, 28), 960)); flash(c, v, .1) if t > D0 else None; letra(c, NOF, 540, 1608, 26, (250, 240, 255), 600)
    elif t < fin + DF: v = t - fin; fb(c, t, *COL[1]); papelitos(c, t); en(c, 540, 800, back(v / .2, 1.8), lambda: (letra(c, 'O a ti.', 0, 0, 190, BLA, 900, (TINTA, 40)), letra(c, 'También cuenta.', 0, 150, 96, AMA, 900, (TINTA, 28))))
    else: fb(c, t, *COL[0]); kit(c, t - fin - DF, 'picnic-monserrate', ('golden-aurora', 'papa-hijo-cumple'), nota=NOF)
def dur(h): return D0 + DP * len(DA) + DF + CIE if h == 'daselo' else LIS + 3 * PASO + RES + CIE
def cuadro_r(h, t):
    s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s; g = G.get(h) or {}; [f() for f in ((arte_perro,) if h == 'perro' else ()) + tuple(g.get('pre', ()))]; [carga(k) for k in g.get('arte', ())]
    with s as c:
        c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); g = G.get(h); a = t - LIS; i = int(a // PASO)
        if not g: daselo(c, t)
        elif t < LIS:
            g['hook'](c, t); c.restoreToCount(n); n = c.save(); u = 1 + .05 * res(t, 14, 5); en(c, 540, 400, u, lambda: (letra(c, g['tit'][0], 0, 0, 104, BLA, 900, (TINTA, 32), 940), letra(c, g['tit'][1], 0, 130, 118, AMA, 900, (TINTA, 34), 940)))
        elif i < 3:
            v = a - i * PASO; s_, r_, f = g['it'][i]; f(c, v); c.restoreToCount(n); n = c.save(); tarjeta(c, v, i + 1, s_); sello(c, r_, 520, 1500, v - REM, 118 if len(r_) < 12 else 96, -7, VER if i in g['ok'] else ROJ); flash(c, v, .1)
        elif t < LIS + 3 * PASO + RES:
            v = a - 3 * PASO; g['res'](c, v); c.restoreToCount(n); n = c.save(); en(c, 540, 330, back(pr(v, .05, .25), 1.6) or .01, lambda: letra(c, g['frase'], 0, 0, 74, BLA, 900, (TINTA, 24), 920))
        else: v = a - 3 * PASO - RES; fb(c, t, *COL[g.get('col', {'persona': 0, 'perro': 3, 'hincha': 1}.get(h, 0))]); kit(c, v, *g['kit'], nota=g.get('nota', 'Ilustraciones de ejemplo'), hojas=g.get('hojas'))
        c.restoreToCount(n); c.resetMatrix()
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _t(a): return np.ascontiguousarray(cuadro_r(a[0], a[1] / FPS)).tobytes()
def _m(a): return Image.fromarray(cuadro_r(*a)).resize((270, 480), Image.LANCZOS)
def banda(h, ruta):
    from banda_enero import SR, cuerda, marimba, bajo, palma, golpe, resorte, soplo, brillo, metal, murga, redo, plato, obtur, fil, chasq
    from banda_lucas import hat, ladrido
    from banda_juan import silbato
    D = dur(h); n = int((D + 2) * SR); x = np.zeros((n, 2)); b = .25
    def pon(t, y, g=1, pan=0): a = int(max(0, t) * SR); y = y[:max(0, n - a)] * g; x[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4) * 1.41; x[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4) * 1.41
    AC = {'persona': [(48, (60, 64, 67)), (57, (60, 64, 69)), (53, (60, 65, 69)), (55, (59, 62, 67))], 'perro': [(50, (62, 66, 69)), (47, (59, 62, 66)), (55, (59, 62, 67)), (57, (61, 64, 69))], 'hincha': [(45, (57, 60, 64)), (53, (57, 60, 65)), (48, (55, 60, 64)), (55, (59, 62, 67))], 'daselo': [(53, (60, 65, 69)), (55, (59, 62, 67)), (52, (59, 64, 67)), (57, (60, 64, 69))]}[h if h in ('persona', 'perro', 'hincha', 'daselo') else G[h].get('ac', 'persona')]
    ME = [4, None, 7, 4, None, 2, 0, None, 4, 5, None, 4, 2, None, 0, None]; fin = D - .5; rem = [] if h == 'daselo' else [LIS + i * PASO + REM for i in range(3)]
    for i in range(int(fin / b)):
        t = i * b; r, ac = AC[(i // 8) % 4]
        if any(0 <= t - q + .25 < .5 for q in rem[:2]): continue          # silencio cómico antes del remate
        if i % 8 in (0, 2, 3, 5, 6): [pon(t + j * .012, cuerda(m, .4, .5), .26, .3) for j, m in enumerate(ac)]
        if i % 8 in (0, 3, 6): pon(t, bajo(r - 12, .35), .5)
        if i % 4 == 0: pon(t, murga(.6), .6)
        if i % 4 == 2: pon(t, palma(), .4, -.3)
        pon(t, hat(), .10, .2); pon(t + b / 2, redo(.2), .22, -.2)
        if ME[i % 16] is not None: pon(t, marimba(72 + (AC[0][0] - 48) % 12 + ME[i % 16], .35), .34, -.15)
    if h == 'daselo': [(pon(D0 + i * DP - .06, soplo(.12), .4), pon(D0 + i * DP, obtur(), .35)) for i in range(len(DA) + 1)]; c0 = D0 + DP * len(DA) + DF; pon(D0 + DP * len(DA), golpe(), .9)
    else:
        c0 = LIS + 3 * PASO + RES
        for i, q in enumerate(rem):
            pon(q - REM - .05, soplo(.18), .5); pon(q, golpe(), 1.2)
            if i in G[h]['ok']: pon(q, brillo(), .6); pon(q, plato(), .5)
            else: [pon(q + .08 + j * .16, metal(m, .15 if j < 2 else .4, .4), .30) for j, m in enumerate((64, 63, 60))]
        pon(LIS + 3 * PASO, brillo(), .6); pon(LIS + 3 * PASO, plato(), .5)
        if h == 'hincha': pon(0, silbato(.6), .7); pon(rem[2], silbato(.3), .5)
        if h == 'perro': pon(.3, ladrido(), .5); pon(.75, ladrido(), .5)
    pon(c0, plato(), .5); [pon(c0 + .45 + i * .3, marimba(84 + 3 * i, .4), .5) for i in (0, 1)]; [pon(fin, metal(m, .4, .7), .24) for m in AC[0][1]]; pon(fin, murga(.8), .6)
    x = np.stack([fil(x[:, k], 'high', 36) for k in (0, 1)], 1)[:round(D * SR)]; x = np.tanh(x * .9); x[-int(.08 * SR):] *= np.linspace(1, 0, int(.08 * SR))[:, None]; br = ruta.with_suffix('.bruto.wav')
    with wave.open(str(br), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / abs(x).max() * 31000).astype('<i2').tobytes())
    g = 0
    for k in range(3):
        s = subprocess.run(['ffmpeg', '-nostats', '-i', str(ruta if k else br), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(br), '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(ruta)], check=True)
def principal():
    h = sys.argv[1]
    if '--cuadros' in sys.argv:
        ts = [float(x) for x in sys.argv[3].split(',')]; im = Image.new('RGB', (270 * 8, 480 * ((len(ts) + 7) // 8)))
        with Pool(4) as q: [im.paste(a, (k % 8 * 270, k // 8 * 480)) for k, a in enumerate(q.imap(_m, [(h, t) for t in ts]))]
        im.save(sys.argv[4]); return
    tmp = DIR / 'tramos'; tmp.mkdir(parents=True, exist_ok=True); m = tmp / f'r_{h}.wav'; banda(h, m); out = DIR / f'rapido_{h}.mp4'
    with Pool(4) as q:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m), *X264, '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
        for b in q.imap(_t, [(h, i) for i in range(round(dur(h) * FPS))], chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); assert ff.wait() == 0
    print('ok', h)
if __name__ == '__main__': principal()

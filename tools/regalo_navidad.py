"""El regalo de Navidad para Juan y Sofi: un corto (con_voz.py regalo) y su cuadro para imprimir a 20 × 25 cm.
Uso: python3 tools/regalo_navidad.py cuadro SALIDA.png | colorear SALIDA.png"""
import sys
import ganchos_fuertes as GF
from ganchos_fuertes import *
ESTILO['juan_n'] = dict(ESTILO['hin'], barba=1, ropa=((255, 120, 110), (214, 44, 56), (150, 18, 44), (70, 6, 24))); ESTILO['sofi_n'] = dict(ESTILO['ella'], ropa=((120, 214, 160), (40, 150, 104), (16, 96, 76), (4, 44, 38)))
def gorro_n(c, x, y, s, rot=0):      # gorro de Navidad con el borde en (x, y)
    def f(): forma(c, curva([(-96, 0), (-70, -84), (-10, -142), (66, -140), (122, -84), (128, -46), (104, -50), (92, 0)]), degr((-90, -140), (100, 0), [(255, 110, 100), (222, 34, 50), (150, 14, 36)]), 7, (70, 6, 24)); caja(c, -112, -26, 112, 26, 26, degr((0, -26), (0, 26), [(255, 255, 255), (228, 224, 236)]), 7, (110, 100, 130)); elipse(c, 126, -40, 30, 30, (255, 255, 255), 7, (110, 100, 130))
    en(c, x, y, s, f, rot)
def en_persona(c, e, s=1.0):      # el gorro sigue la cabeza de una persona
    hx, hy = e.get('cab', (0, 0)); tx, ty = e.get('gira', (0, 0)); c.save(); c.translate(hx, -452 + e.get('hombros', 0) + hy + ty * 24); c.rotate(e.get('ladea', 0)); gorro_n(c, 0, -262, 1.12 * s, -4); c.restore()
def gente_n(c, q, x, y, s, m, t=0): e = dict(dict(respira=resp(t), mano_i=(-96, -44), mano_d=(96, -44)), **m); en(c, x, y, s, lambda: (persona(c, e, q), en_persona(c, e)))
def perro_n(c, x, y, s, m, lazo_=False): en(c, x, y, s, lambda: (teckel(c, m), K.en_cabeza(c, m, lambda d: gorro_n(c, 0 + d[0] * .3, -74, .62, -6)) if not lazo_ else lazo(c, m)))
def gato_n(c, x, y, s, m, cor=1): en(c, x, y, s, lambda: (michi(c, m), corbata(c, m) if cor else None, K.en_cabeza(c, m, lambda d: gorro_n(c, 0 + d[0] * .3, -66, .6, 5), True)))
# ---- Juan y Sofi según sus fotos: crespos negros y sonrisa grande; crespa larga con raíz oscura y puntas claras
NEGRO = ((92, 80, 88), (48, 38, 46), (26, 20, 28), (12, 8, 14)); RAIZ = ((120, 82, 62), (84, 54, 42), (58, 36, 30), (34, 20, 18)); MIEL = ((236, 206, 172), (196, 158, 124), (150, 112, 86), (80, 54, 42))
ESTILO['juan_n'] = dict(ESTILO['hin'], barba=0, corta=0, camisa=0, cab=NEGRO, cejas=(26, 18, 22), ropa=((74, 158, 116), (28, 104, 76), (12, 70, 54), (4, 36, 30)))
ESTILO['sofi_n'] = dict(ESTILO['ella'], cab=RAIZ, cejas=(62, 38, 30), ropa=((244, 96, 104), (204, 32, 62), (146, 14, 46), (74, 4, 26)))
PIEL = dict(juan_n=((255, 220, 194), (242, 190, 156), (208, 146, 114)), sofi_n=((250, 206, 168), (226, 168, 126), (184, 122, 86)))
def _mix(a, b, u): return tuple(tuple(int(x + (y - x) * u) for x, y in zip(p, q)) for p, q in zip(a, b))
def crespos(c, L, C, g=None):      # crespos cortos: una sola silueta despeinada con vueltas adentro
    import elenco
    forma(c, elenco._union(L), g or degr((-110, -190), (110, -60), C[:3]), 6, C[3])
    for j, (x, y, r) in enumerate(L):
        l = -1 if j % 2 else 1; C = _mix(RAIZ, MIEL, max(0, min(1, (y + 30) / 220))) if g else C; c.drawPath(curva([(x - l * r * .62, y + r * .3), (x - l * r * .5, y - r * .42), (x + l * r * .2, y - r * .62), (x + l * r * .58, y - r * .05), (x + l * r * .12, y + r * .3)], False), trazo(6, C[3], 190)); c.drawPath(curva([(x - l * r * .4, y + r * .05), (x - l * r * .26, y - r * .34), (x + l * r * .18, y - r * .4)], False), trazo(5, C[0], 230))
def _cabeza(c, e, f): hx, hy = e.get('cab', (0, 0)); c.save(); c.translate(hx, -452 + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -128); f(); c.restore()
def pareja_n(c, q, x, y, s, m, gorro_=True):
    import elenco
    e = dict(dict(respira=0, mano_i=(-96, -44), mano_d=(96, -44)), **m); pm, elenco.PM = elenco.PM, PIEL[q]
    def f():
        gs = degr((0, -110), (0, 250), [RAIZ[1], RAIZ[1], _mix(RAIZ, MIEL, .55)[1], MIEL[1], MIEL[1]])
        if q == 'sofi_n': _cabeza(c, e, lambda: [crespos(c, [(l * a, b, r) for a, b, r in ((120, -86, 40), (150, -44, 42), (166, 8, 44), (176, 62, 46), (180, 118, 46), (174, 172, 44), (158, 222, 42), (132, 262, 38), (100, 284, 32), (110, 20, 60), (120, 110, 64), (112, 200, 60))], RAIZ, gs) for l in (-1, 1)])
        persona(c, e, q); fx = e.get('gira', (0, 0))[0] * 34
        if q == 'sofi_n':      # collar, aretes y crespos delante
            c.drawPath(curva([(-58, -402), (0, -352), (58, -402)], False), trazo(6, (232, 180, 70))); [elipse(c, a, -350 + b, 9, 9, (255, 214, 110), 3, (150, 96, 20)) for a, b in ((-8, 2), (8, 2), (0, -7), (0, 11))]
            _cabeza(c, e, lambda: [crespos(c, [(l * a, b, r) for a, b, r in ((104, -92, 28), (124, -62, 32), (134, -14, 33), (140, 38, 34), (144, 90, 35), (140, 142, 35), (128, 190, 33), (112, 230, 29), (96, 262, 22), (168, 60, 26), (170, 124, 27), (156, 178, 25))], RAIZ, gs) for l in (-1, 1)])
        else:                  # cuello blanco de la camisa y crespos cortos
            [forma(c, curva([(0, -386), (l * 26, -434), (l * 78, -446), (l * 78, -402), (l * 44, -366)]), degr((0, -446), (0, -366), [(255, 255, 255), (222, 226, 232)]), 5, (90, 100, 110)) for l in (-1, 1)]
            _cabeza(c, e, lambda: [crespos(c, [(l * 126, -86, 30), (l * 130, -52, 24), (l * 122, -22, 16)], NEGRO) for l in (-1, 1)])
        if gorro_: en_persona(c, e)
        if q == 'juan_n': _cabeza(c, e, lambda: crespos(c, [(-104, -112, 34), (-66, -120, 36), (-78, -92, 26), (-26, -116, 38), (-32, -84, 24), (18, -122, 38), (12, -88, 28), (60, -118, 36), (58, -90, 24), (102, -108, 32)], NEGRO))
        else: _cabeza(c, e, lambda: [crespos(c, [(l * 106, -106, 28), (l * 74, -116, 22), (l * 122, -76, 22)], RAIZ, gs) for l in (-1, 1)])
    en(c, x, y, s, f); elenco.PM = pm
def arbol(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s); caja(c, -26, -10, 26, 80, 6, rell((130, 78, 48)), 6, (60, 30, 20))
    for yy, w in ((0, 230), (-160, 184), (-310, 134)): q = skia.Path(); q.moveTo(0, yy - 280); q.lineTo(w, yy); q.lineTo(-w, yy); q.close(); c.drawPath(q, degr((-w, 0), (w, 0), [(70, 176, 112), (20, 96, 72)])); c.drawPath(q, trazo(7, (8, 50, 40)))
    for i in range(20): yy = -14 - (i * 97 % 440); w = (230 if yy > -150 else 160 if yy > -300 else 100) * .62; elipse(c, ((i * 73 % 200) / 100 - 1) * w, yy, 14, 14, [AMA, (255, 110, 120), (130, 220, 250), BLA][(i + int(t * 4)) % 4], 3, (40, 40, 40))
    q = skia.Path(); [(q.lineTo if i else q.moveTo)((58 if i % 2 == 0 else 24) * math.sin(i * math.pi / 5), -610 - (58 if i % 2 == 0 else 24) * math.cos(i * math.pi / 5)) for i in range(10)]; q.close(); c.drawPath(q, rell(AMA)); c.drawPath(q, trazo(7, (110, 70, 10))); c.restore()
def luces(c, y, t, x0=-40, x1=1120, n=13, r=17):
    P = [(x0 + (x1 - x0) * i / (n - 1), y + 34 * (i % 2)) for i in range(n)]; c.drawPath(curva(P, False), trazo(6, (40, 26, 50)))
    for i, (x, yy) in enumerate(P): k = (i + int(t * 3)) % 4; col = [AMA, (255, 100, 110), (120, 220, 250), (150, 240, 150)][k]; elipse(c, x, yy + 22, r * 2.1, r * 2.1, blur(rell(col, 90), 12)); elipse(c, x, yy + 22, r, r * 1.35, col, 5, (40, 26, 50))
def sala_n(c, t, m=1450): fondo(c); arbol(c, 900, 1420, 1.35, t); luces(c, 210, t); tabla(c, m + 250, (150, 90, 90), (80, 40, 60))
# ------------------------------------------------------------------ el cuadro
def pinta_cuadro(c):
    """1536 × 1920 (20 × 25 cm). Todo lo importante va a más de 1,5 cm del borde."""
    c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1500), [(22, 22, 74), (70, 50, 140), (214, 110, 140), (255, 190, 140)]))
    for i in range(70): elipse(c, (i * 211) % 1536, (i * 137) % 760, 3 + i % 4, 3 + i % 4, rell(BLA, 120 + (i * 37) % 130))
    elipse(c, 1330, 560, 96, 96, blur(rell((255, 250, 214), 150), 30)); elipse(c, 1330, 560, 74, 74, (255, 250, 222))
    c.drawPath(curva([(-80, 1050), (180, 800), (420, 640), (640, 780), (900, 700), (1180, 860), (1620, 760), (1620, 2000), (-80, 2000)]), degr((0, 640), (0, 1200), [(60, 44, 120), (110, 60, 130)]))
    forma(c, curva([(398, 648), (398, 590), (420, 560), (442, 590), (442, 648)]), rell((255, 246, 226)), 5, (60, 40, 90)); [elipse(c, 420 + 34 * math.cos(a), 600 + 34 * math.sin(a), 5, 5, AMA) for a in [k * .785 for k in range(8)]]      # iglesia en el cerro
    for i in range(16):
        x = -40 + i * 104; h = 190 + (i * 83) % 200; caja(c, x, 1130 - h, x + 96, 1400, 6, rell([(74, 52, 130), (92, 60, 140), (60, 44, 112)][i % 3]), 0)
        for a in range(3):
            for b in range(int(h / 52)): c.drawRect(skia.Rect.MakeXYWH(x + 14 + a * 26, 1150 - h + b * 50, 15, 22), rell((255, 224, 130) if (i * 7 + a * 5 + b * 3) % 4 else (120, 90, 160)))
    P = [(-20, 330), (260, 430), (560, 470), (860, 460), (1180, 420), (1560, 320)]; c.drawPath(curva(P, False), trazo(8, (30, 20, 50)))
    for i, (x, y) in enumerate(((100, 378), (240, 424), (380, 450), (520, 466), (660, 471), (800, 464), (940, 455), (1080, 438), (1220, 410), (1360, 376), (1470, 346))): col = [AMA, (255, 100, 110), (120, 220, 250), (150, 240, 150)][i % 4]; elipse(c, x, y + 32, 44, 44, blur(rell(col, 110), 16)); elipse(c, x, y + 30, 20, 28, col, 6, (30, 20, 50))
    c.drawRect(skia.Rect.MakeLTRB(-20, 1330, 1560, 1960), degr((0, 1330), (0, 1920), [(150, 74, 84), (84, 36, 62)])); [c.drawLine(-20, y, 1560, y, trazo(5, (60, 24, 48), 110)) for y in range(1420, 1920, 90)]
    # los que salieron de la cabeza, atrás
    for q, x, y, s, m in (('abuelo', 210, 1330, .86, dict(boca='sonrie', gira=(.4, 0), ladea=8)), ('abuela', 480, 1270, .82, dict(boca='rie', gira=(-.3, 0), ladea=-7)), ('suegra', 1056, 1270, .84, dict(boca='rie', gira=(-.2, 0), ladea=5, ceja=6)), ('lectora', 1326, 1330, .86, dict(boca='sonrie', gira=(-.4, 0), ladea=-6, ojo=.8))): gente_n(c, q, x, y, s, m)
    m = dict(boca='rie', ceja=10, gira=(.3, 0), ladea=6, cab=(-6, 0), mano_i=(-96, -44), mano_d=(190, -210, 60)); pareja_n(c, 'juan_n', 560, 1770, 1.14, m)
    m = dict(boca='rie', gira=(-.3, 0), ladea=-6, cab=(-6, 0), ceja=8, mano_i=(-190, -210, -60), mano_d=(96, -44)); pareja_n(c, 'sofi_n', 950, 1770, 1.14, m)
    perro_n(c, 268, 1800, 1.3, dict(boca=.5, gira=(.3, -.1), ladea=-6, oreja=-4)); gato_n(c, 1262, 1800, 1.3, dict(ojo=.5, rendija=.15, cola=-8, gira=(-.1, 0))); perro_n(c, 768, 1840, .88, dict(boca=.5, ladea=5, oreja=5), True)
    letra(c, 'JUAN Y SOFI', 768, 250, 150, BLA, 900, (TINTA, 40), 1100); letra(c, 'El primer cuadro de CuadroFan', 768, 330, 62, AMA, 900, (TINTA, 24), 1100)
def arte_regalo(): return img('arte_regalo', pinta_cuadro, 1536, 1920)
K.ARTE['arte_regalo'] = arte_regalo
# ------------------------------------------------------------------ el corto
RG = [0, 2.6, 4.2, 6.9, 9.0, 11.2, 13.2, 15.2, 17.2, 19.0, 22.0, 27.0, 29.6, 31.8]
def regalo(c, t):
    i, v = i_de(RG, t); h = abs(math.sin(t * 12)); pm = lambda **k: dict(dict(respira=resp(t), oreja=5 * math.sin(t * 3), cola=20 * math.sin(t * 12), ojo=parpadeo(t, 2.6, 1.2)), **k); gm = lambda **k: dict(dict(respira=resp(t), ojo=.5 * parpadeo(t, 7, 3.1), rendija=.15, cola=12 * math.sin(t * 2)), **k)
    if i <= 1:
        oficina(c, t); c.save(); camara(c, 540, 1040, 1.06 + .05 * min(t, 4)); silla(c, 540, 1440, 1.0); gato_n(c, 540, 1430, 1.5, gm()); escritorio(c, 'GERENTE GENERAL'); c.restore(); luces(c, 60, t); vineta(c, 140)
        globo(c, 'Juan. Sofi.|Siéntense.', 540, 380, v, 9, (560, 690), 84) if i == 0 else globo(c, 'Tenemos que hablar.', 540, 380, v, 9, (560, 690), 70)
    elif i == 2: sala_n(c, t); perro_n(c, 480, 1720, 2.0, pm(ladea=-6 + 3 * math.sin(t * 4))); vineta(c, 90); globo(c, 'Hace unos días,|nosotros ni existíamos.', 540, 380, v, 9, (500, 760), 66)
    elif i == 3: sala_n(c, t); vivo(c, 460, 980, 600, 2 * math.sin(t * 2), h if v < 1.9 else 0, (0, 0), t, boca='rie', ceja=8); gorro_n(c, 560, 600, 1.3, 14); vineta(c, 90); globo(c, '¡Y a mí ya me|colgaron en una sala!', 560, 330, v, 9, (480, 640), 64)
    elif i == 4: sala_n(c, t); gente_n(c, 'lectora', 330, 1760, 1.35, dict(boca='recta', ojo=.5, gira=(.4, 0), mira=(.7, .2), ceja=-4, ceja_inc=8, mano_i=(-60, -190, 30), mano_d=(60, -190, -30)), t); perro_n(c, 790, 1700, 1.55, pm(gira=(-.3, 0), mira=(-.6, 0)), True); vineta(c, 90); globo(c, 'A mí me cambiaron|por una salchicha.', 540, 360, v, 9, (360, 720), 64)
    elif i == 5: sala_n(c, t); gente_n(c, 'abuelo', 330, 1740, 1.32, dict(boca='rie', gira=(.4, 0), mira=(.7, 0), ladea=6, mano_d=(230, -230, 60)), t); gente_n(c, 'abuela', 730, 1740, 1.28, dict(boca='sonrie', ojo=0, feliz=1, gira=(-.3, 0), ladea=-10), t + 1); [corazon(c, 530 + 40 * math.sin(t * 3 + j), 760 - 170 * ((t * .7 + j / 3) % 1), 26) for j in range(3)]; vineta(c, 90); globo(c, 'Y a mí me|volvieron a casar.', 540, 350, v, 9, (350, 720), 70)
    elif i in (6, 7):
        sala_n(c, t); k = i == 7; gato_n(c, 540, 1500, 1.7, gm()); tabla(c, 1450, (176, 110, 80), (100, 56, 54)); b = 1.0 if not k else 1.1; en(c, 540, 1640, b, lambda: (caja(c, -150, -200, 150, 0, 26, degr((-150, 0), (150, 0), [(240, 250, 255), (190, 214, 230)]), 9, (90, 110, 130)), caja(c, -160, -232, 160, -186, 16, rell((214, 60, 70)), 8, (90, 10, 30)), letra(c, 'LA VACA', 0, -84, 58, TINTA, 900, maxw=230))); vineta(c, 90); titulo(c, 'Hicimos una vaca.', v, 330, 100) if not k else titulo(c, 'Recogimos $0.', v, 330, 120, AMA)
        if k and v > .4: en(c, 700 + 60 * math.sin(t * 5), 1300 - 60 * (v - .4), .8, lambda: ([forma(c, curva([(0, 0), (l * 46, -36 - 22 * math.sin(t * 30)), (l * 40, 16)]), rell((214, 200, 180)), 4, (90, 70, 60)) for l in (-1, 1)], elipse(c, 0, 0, 9, 22, (150, 120, 100), 4, (70, 50, 40))))
    elif i == 8: sala_n(c, t); perro_n(c, 540, 1760, 1.9, pm(boca=.6, ladea=6 * math.sin(t * 8))); e = back(pr(v, .1, .5), 1.6); en(c, 540, 1560, e or .01, lambda: GF.regalo(c, 1.9, t) if hasattr(GF, 'regalo') else caja(c, -200, -200, 200, 0, 12, rell(ROJ), 8, TINTA)); vineta(c, 90); titulo(c, '¡Pero les hicimos esto!', v, 330, 84, AMA)
    elif i in (9, 10):
        grande(c, radial((540, 860), 1500, [(110, 60, 130), (54, 26, 90), (18, 8, 44)])); rayos(c, 540, 860, t, AMA, 14); luces(c, 60, t); papelitos(c, t) if i == 9 else None; w = t - RG[9]; e = back(pr(w, 0, .5), 1.3); en(c, 540, 960, (.6 + .4 * e) * (1 + .012 * w), lambda: cuadro_de(c, 'arte_regalo', 800, pr(w, .5, 1.5)), .8 * math.sin(t * 1.4)); flash(c, w, .5)
        [elipse(c, (i_ * 97 + 30 * math.sin(t + i_)) % 1080, (i_ * 211 + t * (90 + i_ % 5 * 20)) % 1920, 5 + i_ % 5, 5 + i_ % 5, rell(BLA, 170)) for i_ in range(40)]; vineta(c, 130)
        L = (((0, 'El primer cuadro|no es para un cliente.'),) if i == 9 else ((0, 'Es para ustedes dos.'), (1.6, 'Por sacarnos|de la cabeza,'), (3.2, 'y ponernos|en la pared.'))); s = [x for x in L if v >= x[0]][-1]; titulo(c, s[1], v - s[0], 1640, 76, BLA)
    elif i == 11:
        grande(c, degr((0, 0), (0, 1920), [(20, 20, 70), (90, 40, 110), (200, 80, 100)])); [elipse(c, (j * 97 + 30 * math.sin(t + j)) % 1080, (j * 211 + t * (90 + j % 5 * 20)) % 1920, 5 + j % 5, 5 + j % 5, rell(BLA, 200)) for j in range(60)]; luces(c, 60, t); sello_marca(c, 540, 1010, 270, back(pr(v, .1, .5), 1.6) or .01); alto(c, 'FELIZ NAVIDAD', 'Juan y Sofi', y=430, t=v, ta=112, tb=140); perro_n(c, 230, 1850, 1.25, pm()); gato_n(c, 850, 1850, 1.2, gm(), 0)
    else: oficina(c, t); c.save(); camara(c, 540, 1040, 1.12); silla(c, 540, 1440, 1.0); gato_n(c, 540, 1430, 1.5, gm()); escritorio(c); c.restore(); luces(c, 60, t); vineta(c, 140); globo(c, 'Listo.|Ahora sí, a vender.', 560, 380, v, 9, (560, 690), 72); sello_marca(c, 540, 1660, 110)
base('regalo', regalo, RG, 9, [(0, 4.0, 'sigilo'), (4.2, 13.1, 'alegre'), (13.2, 17.1, 'sigilo'), (17.3, 18.9, 'alegre'), (19.2, 29.5, 'tierno'), (29.8, 31.7, 'alegre')], [(0, 'golpe'), (2.6, 'golpe'), (4.2, 'ladra'), (6.9, 'pop'), (9.0, 'pop'), (11.2, 'bien'), (13.2, 'miau'), (15.3, 'triste'), (17.4, 'sube'), (19.0, 'bien'), (27.0, 'bien'), (29.6, 'miau')], pre=(arte_regalo,))
SEG = [(RG[0], 'rg0'), (RG[1], 'rg1'), (RG[2], 'navd:rd0'), (RG[3], 'navs:rs0'), (RG[4], 'navl:rl0'), (RG[5], 'nava:ra0'), (RG[6], 'rg2'), (RG[7], 'rg3'), (RG[8], 'navd:rd1'), (RG[9], 'navm:rm0'), (RG[10], 'navm:rm1'), (RG[11], 'navm:rm2'), (RG[12], 'rg4')]
def lamina(z=1.5625):      # 2400 × 3000 = 20 × 25,4 cm a 300 ppp
    s = skia.Surface(int(1536 * z), int(1920 * z))
    with s as c: c.scale(z, z); pinta_cuadro(c)
    return Image.fromarray(s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3])
if __name__ == '__main__':
    im = lamina()
    if sys.argv[1] == 'colorear':      # solo las líneas oscuras de los personajes
        from PIL import ImageFilter, ImageOps
        g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(float); b = np.asarray(Image.fromarray(g.astype('u1')).filter(ImageFilter.GaussianBlur(14))).astype(float); im = Image.fromarray(np.where(g < b - 16, 20, 255).astype('u1')).filter(ImageFilter.MedianFilter(5))
    im.save(sys.argv[2], dpi=(300, 300))

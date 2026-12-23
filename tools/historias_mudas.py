"""Dos historias de enero sin voz, con globos y música: «El jefe» (el gato evalúa tu desempeño) y «No entra un perro» (papá pone tres reglas). Ficción.
Cada una tiene dos comienzos (A y B) y el mismo cuerpo.
Uso: python3 tools/historias_mudas.py jefe_A|jefe_B|perro_A|perro_B [--cuadros t1,t2,… hoja.png]"""
import rapidos_mas as M
from rapidos_mas import *
ESTILO['papa'] = dict(pelo='corto', cab=((132, 120, 122), (92, 82, 88), (60, 52, 60), (32, 26, 34)), ropa=((120, 190, 150), (60, 140, 104), (34, 96, 76), (12, 48, 40)), corta=1, bigote=1, arrugas=1, cejas=(70, 60, 66))
def nota(c, t, s='Historia de ficción'): letra(c, s, 540, 1690, 24, (255, 250, 244), 600, ((30, 12, 46), 6))
def titulo(c, s, t, y=360, tam=84, col=BLA, fin=99): lema(c, s, t, y, tam, col) if 0 <= t < fin else None
def dia(c, s, t): u = back(pr(t, 0, .22), 1.7); f = fte(46, 900); w = f.measureText(s) / 2 + 44; en(c, 540, 300, u or .01, lambda: (caja(c, -w, -46, w, 46, 46, rell(AMA), 8, TINTA), letra(c, s, 0, 16, 46, TINTA, 900)))
def noche(c): grande(c, skia.Paint(Color=C((158, 156, 220)), BlendMode=skia.BlendMode.kMultiply))
def oficina(c, t):
    grande(c, degr((0, 0), (0, 1500), [(92, 112, 150), (60, 70, 112), (40, 40, 78)])); caja(c, 120, 420, 960, 1080, 12, degr((0, 420), (0, 1080), [(250, 190, 130), (240, 130, 120), (110, 80, 150)]), 14, (30, 28, 56))
    for i, (x, a) in enumerate(((150, 260), (270, 400), (400, 200), (520, 460), (660, 320), (780, 420), (880, 240))): c.drawRect(skia.Rect.MakeLTRB(x, 1070 - a, x + 96, 1070), rell((60, 50, 100))); [c.drawRect(skia.Rect.MakeXYWH(x + 14 + (k % 3) * 26, 1090 - a + (k // 3) * 40, 14, 20), rell((255, 224, 140), 210 if (k * 7 + i) % 3 else 60)) for k in range(12) if 1090 - a + (k // 3) * 40 < 1040]
    c.drawLine(540, 420, 540, 1080, trazo(14, (30, 28, 56)))
def silla(c, x, y, s, giro=0):
    """silla de gerente; giro −1..1 la angosta"""
    k = max(.12, abs(math.cos(giro))); c.save(); c.translate(x, y); c.scale(s * k, s); caja(c, -230, -700, 230, 60, 90, degr((-230, 0), (230, 0), [(150, 70, 60), (104, 40, 48), (70, 24, 40)]), 10, (40, 12, 24)); [c.drawLine(-190, -580 + i * 130, 190, -580 + i * 130, trazo(5, (60, 20, 34), 120)) for i in range(4)]; [elipse(c, a, -520 + i * 130, 11, 11, AMA, 4, (90, 50, 10)) for i in range(3) for a in (-80, 80)]; c.restore()
def corbata(c, e): c.save(); c.translate(0, -262); forma(c, curva([(-24, -6), (24, -6), (14, 26), (-14, 26)]), rell((220, 50, 60)), 5, (90, 10, 30)); forma(c, curva([(-14, 26), (14, 26), (32, 120), (0, 156), (-32, 120)]), degr((0, 26), (0, 156), [(240, 80, 80), (180, 26, 50)]), 5, (90, 10, 30)); c.restore()
def jefe(c, t, m, x=540, y=1420, s=1.75): e = {**dict(respira=resp(t), ojo=.55, rendija=.15, cola=12 * math.sin(t * 2)), **m}; en(c, x, y, s, lambda: (michi(c, e), corbata(c, e)))
def escritorio(c, s='GERENTE GENERAL', y=1330): estrado(c, s, y)
# ================================================================ EL JEFE
def j_A(c, t):
    g = pr(t, 1.15, 1.75); oficina(c, t); a = math.pi * g; z = 1 + .12 * sm(t, 1.6, 2.8); c.save(); camara(c, 540, 1000, z)
    silla(c, 540, 1440, 1.0, a); jefe(c, t, dict(ojo=.55 if t < 2.2 else .55 * parpadeo(t, 9, 6.7)), y=1430, s=1.5) if g > .5 else None; escritorio(c); c.restore(); vineta(c, 140); titulo(c, 'REUNIÓN|URGENTE', t + .2, 390, 110, AMA, 1.7); titulo(c, 'Llegó el jefe.', t - 1.75, 360, 100); flash(c, t - 1.7, .15)
def j_B(c, t):
    k = 1.5
    if t < k: fondo(c); en(c, 540, 1720, 1.45, lambda: persona(c, dict(respira=resp(t), boca='rie', ceja=8, ladea=4 * math.sin(t * 5), ojo=parpadeo(t, 2.4, .8), mano_i=(-150, -180, 40), mano_d=(200, -520, 10, 'abierta')), 'lectora')); tabla(c, 1600, (206, 150, 120), (140, 90, 84)); luz(c, False, t); vineta(c, 80); titulo(c, 'Yo pago|el arriendo.', t + .2, 370, 100)
    else: v = t - k; oficina(c, t); c.save(); camara(c, 540, 1040, 1.1 + .1 * sm(v, 0, 1.4)); silla(c, 540, 1440, 1.0); jefe(c, t, dict(ojo=.5 * parpadeo(v, 9, 8.2), oreja=5 * res(v - .2, 14, 5)), y=1430, s=1.5); escritorio(c); c.restore(); vineta(c, 150); titulo(c, 'Pero el que manda|es otro.', v, 360, 84, AMA); flash(c, v, .18)
JB = [(0, 2.3), (2.3, 5.0), (5.0, 7.7), (7.7, 10.3), (10.3, 12.9), (12.9, 18.6), (18.6, 21.1), (21.1, 25.4), (25.4, 27.9)]
def nota_hoja(c, t, i, tema, nota_, x=800, y=560):
    def f(): caja(c, -190, -120, 190, 130, 14, rell((255, 252, 244)), 8, TINTA); letra(c, tema, 0, -56, 36, TINTA, 900, maxw=340); [letra(c, '★', -120 + k * 60, 20, 60, AMA if k < nota_ else (214, 206, 216), 900) for k in range(5)]; letra(c, 'Evaluación', 0, 84, 28, (130, 110, 140), 700)
    en(c, x, y, back(pr(t, .5, .75), 1.6) or .01, f, 5)
def estrella(c, x, y, r, col): q = skia.Path(); [(q.lineTo if i else q.moveTo)(x + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5), y - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]; q.close(); c.drawPath(q, rell(col)); c.drawPath(q, trazo(4, TINTA))
def boleta(c, t, tema, n):
    def f(): caja(c, -400, -84, 400, 84, 22, rell((255, 252, 244)), 9, TINTA); q = fte(50, 900); w = q.measureText(tema); q.setSize(50 * min(1, 420 / w)); c.drawString(tema, -366, 18, q, rell(TINTA)); [estrella(c, 120 + k * 58, 0, 26, AMA if k < n and t > .6 else (222, 214, 224)) for k in range(5)]
    en(c, 540, 330, back(pr(t, 0, .22), 1.5) or .01, f, -1)
def comedero(c, x, y, s): en(c, x, y, s, lambda: (caja(c, -120, -60, 120, 0, 26, degr((-120, 0), (120, 0), [(255, 130, 130), (200, 50, 76)]), 8, (90, 10, 34)), elipse(c, 0, -60, 108, 24, (110, 30, 50), 7, (90, 10, 34)), letra(c, 'JEFE', 0, -14, 38, BLA, 900)))
def reloj_p(c, x, y, r, h, m): elipse(c, x, y, r, r, (255, 252, 244), 12, TINTA); [c.drawLine(x + r * .8 * math.sin(a), y - r * .8 * math.cos(a), x + r * .9 * math.sin(a), y - r * .9 * math.cos(a), trazo(7, TINTA)) for a in [i * math.pi / 6 for i in range(12)]]; a = (h + m / 60) * math.pi / 6; b = m * math.pi / 30; c.drawLine(x, y, x + r * .5 * math.sin(a), y - r * .5 * math.cos(a), trazo(12, TINTA)); c.drawLine(x, y, x + r * .72 * math.sin(b), y - r * .72 * math.cos(b), trazo(8, ROJ))
def j_cuerpo(c, t):
    i = next(k for k, (a, b) in enumerate(JB) if t < b or k == len(JB) - 1); a = JB[i][0]; v = t - a
    if i == 0:
        oficina(c, t); jefe(c, t, dict(mira=(0, .6), gira=(0, .1)), y=1430, s=1.35, x=760); en(c, 270, 1560, 1.12, lambda: persona(c, dict(respira=resp(t), boca='tiembla', gira=(.6, 0), mira=(.85, 0), ceja=8, ceja_inc=-10, ojo=parpadeo(t, 2.6, .5), hombros=16, mano_i=(-60, -90), mano_d=(60, -90)), 'lectora')); escritorio(c, '', 1390); vineta(c, 120); titulo(c, 'Hoy evalúa|mi desempeño.', v, 370, 88)
    elif i == 1:
        fondo(c); reloj_p(c, 850, 640, 120, 7, 1); en(c, 430, 1560, 1.85, lambda: michi(c, dict(respira=resp(t), ojo=.55 * parpadeo(v, 9, 7.2), rendija=.14, cola=22 * math.sin(t * 7), mira=(.5 * (v < .7), -.4 * (v < .7))))); tabla(c, 1500); comedero(c, 840, 1580, 1.25); luz(c, False, t); vineta(c, 90); boleta(c, v, 'Puntualidad', 1); globo(c, 'El desayuno era|a las siete en punto.', 390, 590, v - .5, 9, (430, 860), 50)
    elif i == 2:
        grande(c, degr((0, 0), (0, 1900), [(190, 226, 226), (130, 180, 190)])); caja(c, 230, 560, 850, 1640, 12, degr((230, 0), (850, 0), [(236, 200, 150), (200, 150, 104)]), 12, (100, 60, 40)); [caja(c, 300, y, 780, y + 400, 10, rell((224, 180, 128)), 7, (130, 84, 54)) for y in (640, 1110)]; elipse(c, 780, 1120, 30, 30, AMA, 7, (110, 70, 10)); caja(c, 440, 720, 640, 800, 12, rell(BLA), 6, TINTA); letra(c, 'BAÑO', 540, 780, 52, TINTA, 900); grande(c, rell((0, 0, 0), 0)); c.drawRect(skia.Rect.MakeLTRB(-10, 1640, 1100, 1950), degr((0, 1640), (0, 1920), [(120, 150, 170), (80, 104, 130)]))
        A, B, D, L_ = elenco.NJ
        for k, x in enumerate((420, 620)): y = 1640 - 60 * abs(math.sin(t * 6 + k * 1.6)); salchicha(c, [(x, 1700), (x, y + 70), (x + 6 * math.sin(t * 6), y)], [40, 36, 36], degr((x - 40, 0), (x + 40, 0), [A, B, D]), 7, L_); elipse(c, x, y - 6, 42, 32, degr((0, y - 40), (0, y + 20), elenco.BL), 6, L_)
        en(c, 540, 1960, 1.4, lambda: michi_espalda(c, dict(cola=20 * math.sin(t * 5)))); vineta(c, 90); boleta(c, v, 'Trabajo en equipo', 0); globo(c, 'Cerraste el baño.|Sin mí.', 540, 1010, v - .5, 9, (540, 1300), 62)
    elif i == 3: c.save(); g1(c, min(v, 1.8) if v < 1.8 else v); c.restore(); boleta(c, v, 'Iniciativa', 1); globo(c, 'Lo tuve que|tumbar yo.', 760, 640, v - 1.35, 9, (560, 860), 60)
    elif i == 4:
        oficina(c, t); c.save(); camara(c, 540, 1000, 1.02 + .1 * sm(v, .8, 2.4)); jefe(c, t, dict(ojo=.5, mira=(-.5, 0)), y=1430, s=1.35, x=760); en(c, 270, 1560, 1.12, lambda: persona(c, dict(respira=resp(t), boca='o' if v > .5 else 'tiembla', gira=(.6, 0), mira=(.85, 0), ceja=14, ceja_inc=-16, llanto=sm(v, .8, 1.2), ojo=1, hombros=20, mano_i=(-60, -90), mano_d=(60, -90)), 'lectora')); escritorio(c, '', 1390); c.restore(); vineta(c, 140); sello(c, 'DESPEDIDA', 540, 400, v - .5, 130, -7); globo(c, 'No es personal.', 700, 640, v - 1.3, 9, (760, 760), 56)
    elif i == 5:
        g = sm(v, 1.7, 2.7); r = resp(v * .6); c.save(); camara(c, 540, 1080, 1.06 + .1 * sm(v, 0, 5.4)); fondo(c, True); e = dict(respira=r, boca='triste' if v < 3.4 else 'sonrie', llanto=1 - .5 * sm(v, 3.4, 4), lagrima=pr(v, .8, 2.0), ceja=4, ceja_inc=-18 + 14 * sm(v, 3.3, 3.8), ojo=(.62 if v < 3.3 else parpadeo(v, 9, 5)) if v < 4.4 else 0, feliz=1, gira=(.1 + .4 * sm(v, 2.8, 3.3), .4 - .1 * g), mira=(.7 * sm(v, 2.8, 3.3), .6), ladea=6 + 6 * sm(v, 3.8, 4.4), cab=(20 * sm(v, 3.8, 4.4), 14), hombros=16, mano_i=(-70, -60), mano_d=(mez(70, 210, sm(v, 3.4, 3.9)), mez(-60, -250, sm(v, 3.4, 3.9)), 60))
        en(c, 400, 1640, 1.24, lambda: persona(c, e, 'lectora', None, 'cuerpo')); en(c, mez(1250, 760, g), 1640 - 40 * abs(math.sin(v * 9)) * (g < 1) * (v > 1.7), 1.5, lambda: michi(c, dict(respira=r, ojo=(.7 if v < 4.2 else 0), feliz=1, gira=(-.5, -.1), mira=(-.8, -.2), ladea=-14 * sm(v, 3.6, 4.3), cab=(-26 * sm(v, 3.6, 4.3), 10), rendija=mez(.2, .6, g), cola=10 * math.sin(v * 2)))); en(c, 400, 1640, 1.24, lambda: persona(c, e, 'lectora', None, 'brazos'))
        tabla(c, 1640, (90, 80, 150), (50, 44, 100), (24, 20, 60)); c.restore(); noche(c); p = radial((580, 1150), 800, [(255, 190, 110), (180, 90, 50), (0, 0, 0)], [int(20 + 70 * sm(v, 2.5, 3.6)), int(10 + 30 * sm(v, 2.5, 3.6)), 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p); vineta(c, 140); titulo(c, 'Esa noche|llegué triste.', v - .1, 370, 84, BLA, 2.5); titulo(c, 'El jefe canceló|sus reuniones.', v - 2.8, 370, 84, AMA)
        [corazon(c, 640 + 60 * math.sin(k * 2 + v), 900 - ((v - 4.2) * 160 + k * 90) % 330, 24 + 5 * k, 10 * math.sin(v * 3 + k), 220) for k in range(3)] if v > 4.3 else None
    elif i == 6: fb(c, t, *COL[0]); papelitos(c, t); e = back(v / .24, 1.6); en(c, 540, 930, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-060', 720, pr(v, .3, 1.1)), 1.5 * math.sin(t * 2)); flash(c, v, .2); titulo(c, 'Hazle su cuadro|al jefe.', v, 340, 84); titulo(c, 'Sirve la foto donde te mira feo.', v - .8, 1560, 50, AMA)
    elif i == 7: fb(c, t, *COL[0]); kit(c, v, 'B-CF-060', ('gato-velero', 'B-CF-110'), nota=HOT, hojas='globo-golden')
    else: oficina(c, t); jefe(c, t, dict(ojo=.55 * parpadeo(v, 9, 7.6), mira=(-.6 * (v < 1), 0)), y=1430, s=1.35, x=760); en(c, 270, 1560, 1.12, lambda: persona(c, dict(respira=resp(t), boca='sonrie', gira=(.6, 0), mira=(.85, 0), ceja=8, ojo=parpadeo(t, 2.6, .5), mano_i=(-60, -90), mano_d=(200, -300, 50, 'abierta')), 'lectora')); escritorio(c, '', 1390); vineta(c, 130); globo(c, '¿Y mi aumento?', 330, 560, v - .1, 9, (290, 690), 60); globo(c, 'En estudio.', 760, 700, v - 1.2, 9, (760, 850), 60)
    if i not in (6, 7): nota(c, t)
# ================================================================ EN ESTA CASA NO ENTRA UN PERRO
def papa(c, t, e, x=320, y=1660, s=1.3): en(c, x, y, s, lambda: persona(c, {**dict(respira=resp(t), ojo=parpadeo(t, 2.7, .6), mano_i=(-96, -44), mano_d=(96, -44)), **e}, 'papa'))
def cachorro(c, t, m, x=780, y=1660, s=1.5, tierno=0): e = {**dict(respira=resp(t), oreja=5 * math.sin(t * 3), cola=22 * math.sin(t * 13)), **m}; en(c, x, y, s, lambda: (teckel(c, e), ojitos(c, e, tierno, t) if tierno else None))
def p_A(c, t):
    fondo(c); g = sm(t, 1.7, 2.0); q = 8 * math.sin(t * 26) * (t < 1.7); papa(c, t, dict(habla=abs(math.sin(t * 11)) if t < 1.6 else 0, boca='recta', ceja=-12 + 12 * g, ceja_inc=20 - 14 * g, gira=(.4 * g, .3 * g), mira=(.8 * g, .5 * g), ojo=1, mano_d=(230, -560 + q, 8) if t < 1.7 else (96, -44)), x=370, y=1660, s=1.35); tabla(c, 1640, (206, 150, 120), (140, 90, 84))
    u = back(pr(t, 1.6, 1.9), 1.3); caja(c, 660, 1500, 980, 1760, 12, degr((0, 1500), (0, 1760), [(226, 172, 112), (180, 124, 74)]), 9, (90, 52, 28)) if u > .02 else None
    if u > .02: c.save(); c.clipRect(skia.Rect.MakeLTRB(500, 600, 1200, 1540)); cachorro(c, t, dict(ladea=-10 * sm(t, 2, 2.3)), x=820, y=2060 - 260 * u, s=1.4, tierno=sm(t, 1.9, 2.3)); c.restore(); caja(c, 660, 1530, 980, 1760, 12, degr((0, 1530), (0, 1760), [(226, 172, 112), (180, 124, 74)]), 9, (90, 52, 28)); letra(c, 'FRÁGIL', 820, 1660, 60, ROJ, 900)
    luz(c, False, t); vineta(c, 90); dia(c, 'LUNES', t + .2); globo(c, 'En esta casa|no entra un perro.', 540, 510, t + .25, 2.9, (400, 690), 70)
def p_B(c, t):
    grande(c, degr((0, 0), (0, 1900), [(255, 226, 172), (240, 170, 120)])); titulo(c, 'Las tres reglas|de papá', t + .2, 350, 92, AMA, 2.25)
    def f():
        caja(c, -420, -430, 420, 430, 18, rell((255, 252, 244)), 10, TINTA); [c.drawLine(-390, -300 + i * 90, 390, -300 + i * 90, trazo(3, (190, 210, 236))) for i in range(8)]
        for i, s in enumerate(('1. No entra.', '2. No se sube.', '3. No duerme aquí.')):
            v = t - .1 - i * .18; y = -210 + i * 180
            if v > 0: g = fte(62, 900); c.drawString(s, -360, y, g, rell(TINTA)); w = g.measureText(s); k = pr(t, 1.25 + i * .22, 1.42 + i * .22); c.drawLine(-376, y - 20, -376 + (w + 32) * k, y - 34, trazo(16, ROJ)) if k > 0 else None
        [huella(c, 230 - 120 * i, 340 - 26 * (i % 2), 1.0, -70, (150, 110, 90)) for i in range(4) if t > 1.3 + i * .15]
    en(c, 540, 960, 1, f, -2); u = back(pr(t, 2.0, 2.3), 1.4); cachorro(c, t, dict(boca=.5), x=540, y=2360 - 480 * u, s=1.9, tierno=sm(t, 2.2, 2.5)) if u > .02 else None; titulo(c, 'No duró|ni una.', t - 2.05, 350, 110); vineta(c, 80)
PB = [(0, 2.2), (2.2, 4.4), (4.4, 6.6), (6.6, 9.2), (9.2, 11.8), (11.8, 17.2), (17.2, 19.7), (19.7, 24.0), (24.0, 26.8)]
def arte_pp():
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1500), [(255, 160, 110), (255, 206, 140), (255, 240, 200)])); elipse(c, 1050, 520, 190, 190, blur(rell((255, 252, 220)), 18)); c.save(); c.translate(230, -200); rayos(c, 540, 900, 1, BLA, 30); c.restore(); c.drawPath(curva([(-80, 1100), (300, 860), (700, 1040), (1100, 820), (1620, 1060), (1620, 2000), (-80, 2000)]), rell((140, 180, 120))); c.drawRect(skia.Rect.MakeLTRB(0, 1520, 1536, 1920), degr((0, 1520), (0, 1920), [(150, 206, 110), (80, 150, 84)]))
        m = dict(ladea=-14, boca=.5, gira=(-.4, -.1), oreja=-6, cab=(-30, 6)); en(c, 560, 1990, 2.0, lambda: persona(c, dict(boca='rie', ojo=0, feliz=1, gira=(.35, 0), ladea=9, cab=(26, 0), mano_i=(-96, -44), mano_d=(250, -230, 70)), 'papa')); en(c, 1090, 1960, 2.35, lambda: (teckel(c, m), ojitos(c, m, .4, 0)))
        for i in range(30): x, y = (i * 389) % 1536, 1760 + (i * 97) % 160; [elipse(c, x + 11 * math.cos(a), y + 11 * math.sin(a), 9, 9, [(255, 130, 150), BLA, AMA][i % 3]) for a in (0, 1.26, 2.5, 3.77, 5.0)]; elipse(c, x, y, 7, 7, (240, 160, 50))
    return img('arte_pp', f, 1536, 1920)
def p_cuerpo(c, t):
    i = next(k for k, (a, b) in enumerate(PB) if t < b or k == len(PB) - 1); a = PB[i][0]; v = t - a; hab = abs(math.sin(t * 11)) if .1 < v < 1.1 else 0
    if i == 0:
        grande(c, degr((0, 0), (0, 1300), [(110, 190, 240), (226, 244, 252)])); c.save(); c.translate(0, 420); c.scale(1.08, 1.05); arboles(c); c.restore(); [caja(c, x, 980, x + 120, 1560, 10, degr((0, 980), (0, 1560), [(224, 170, 116), (170, 112, 74)]), 8, (90, 50, 30)) for x in range(-60, 1200, 132)]; c.drawRect(skia.Rect.MakeLTRB(-20, 1520, 1100, 1960), degr((0, 1520), (0, 1920), [(130, 200, 110), (76, 150, 84)]))
        papa(c, t, dict(habla=hab, boca='recta', ceja=-6, ceja_inc=12, gira=(.4, .1), mira=(.8, .3), mano_d=(250, -300, 80)), y=1720); cachorro(c, t, dict(gira=(-.3, -.2), mira=(-.5, -.5)), y=1760, tierno=.6); dia(c, 'MARTES', v); globo(c, 'Bueno. Pero|duerme en el patio.', 540, 500, v, 9, (400, 700), 64)
    elif i == 1: fondo(c); papa(c, t, dict(habla=hab, boca='recta', ceja=0, ceja_inc=6, gira=(.4, .1), mira=(.8, .3), mano_d=(230, -160, 100)), y=1660); tabla(c, 1640, (206, 150, 120), (140, 90, 84)); elipse(c, 780, 1770, 260, 60, degr((0, 1710), (0, 1830), [(255, 150, 140), (200, 70, 90)]), 8, (100, 20, 40)); cachorro(c, t, dict(gira=(-.3, -.2), mira=(-.5, -.5)), y=1780, tierno=.7); luz(c, False, t); vineta(c, 80); dia(c, 'MIÉRCOLES', v); globo(c, 'En la sala,|pero en el piso.', 540, 500, v, 9, (400, 700), 64)
    elif i == 2: fondo(c); cachorro(c, t, dict(gira=(-.3, -.1), mira=(-.6, -.2), boca=.4), y=1560, tierno=.7); papa(c, t, dict(habla=hab, boca='media', ceja=4, gira=(.4, .1), mira=(.8, .2), mano_d=(170, -260, 40, 'abierta')), y=1640); tabla(c, 1640, (120, 160, 190), (60, 90, 130), (24, 40, 70)); luz(c, False, t); vineta(c, 80); dia(c, 'JUEVES', v); globo(c, 'En el sofá.|Pero una sola vez.', 540, 500, v, 9, (400, 700), 64)
    elif i == 3:
        r = resp(t * .55); c.save(); camara(c, 540, 1040, 1.02 + .05 * sm(v, 0, 2.6)); fondo(c, True); caja(c, 120, 900, 1000, 1240, 60, degr((0, 900), (0, 1240), [(150, 90, 60), (104, 58, 48)]), 10, (50, 24, 24)); [caja(c, x, 1010, x + 340, 1170, 60, rell((250, 246, 240)), 8, (120, 100, 120)) for x in (190, 590)]
        en(c, 560, 1400, 1.5, lambda: teckel(c, dict(ojo=0, respira=r, ladea=-10, cab=(-10, 20 + r), oreja=3, boca=.3))); forma(c, curva([(100, 1240), (400, 1190 + r), (700, 1210), (1020, 1240), (1040, 1520), (80, 1520)]), degr((0, 1190), (0, 1520), [(120, 196, 206), (60, 130, 156)]), 9, (20, 60, 80)); tabla(c, 1510, (120, 84, 90), (70, 50, 70), (36, 22, 40))
        c.save(); c.translate(330, 1650); c.rotate(-86); c.scale(.92, .92); c.translate(0, 330); persona(c, dict(respira=r, ojo=.55 * parpadeo(v, 2.2, .4), boca='recta', mira=(.4, 0), mano_i=(-60, -200, 40), mano_d=(60, -200, -40)), 'papa'); c.restore(); forma(c, curva([(400, 1540), (700, 1490 + r), (1100, 1530), (1140, 1780), (400, 1780)]), degr((0, 1490), (0, 1780), [(240, 200, 120), (200, 140, 80)]), 8, (90, 50, 20)); c.restore(); noche(c); p = radial((420, 1450), 900, [(255, 190, 110), (180, 90, 50), (0, 0, 0)], [70, 30, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p); vineta(c, 90); dia(c, 'VIERNES', v); globo(c, 'Shhh. No me|lo despierten.', 520, 1290, v - .4, 9, (230, 1500), 60)
        for k in range(3): w = (v * .5 + k / 3) % 1; letra(c, 'z', 780 + 50 * w, 860 - 220 * w, 60 + 40 * w, (255, 250, 230), 900, (TINTA, 10))
    elif i == 4:
        fondo(c); g = v > 1.45; papa(c, t, dict(habla=hab if v < 1.2 else (abs(math.sin(t * 11)) if 1.6 < v < 2.2 else 0), boca='rie' if not g else 'recta', ojo=0 if v < 1.2 else 1, feliz=1, ceja=8 if not g else -8, ceja_inc=4 if not g else 12, gira=(.45, .15) if not g else (-.5, 0), mira=(.8, .3) if not g else (-.85, 0), mano_d=(240, -200, 80)), x=480, y=1660, s=1.2); cachorro(c, t, dict(gira=(-.4, -.2), boca=.5), x=850, y=1660, s=1.4, tierno=.5)
        en(c, 120, 1690, .95, lambda: persona(c, dict(respira=resp(t), boca='recta', gira=(.4, 0), mira=(.7, 0), ceja=8, ojo=parpadeo(t, 2.2, .3)), 'hin')); tabla(c, 1640, (120, 160, 190), (60, 90, 130), (24, 40, 70)); luz(c, False, t); vineta(c, 80); globo(c, '¿Quién es|el rey de papi?', 640, 520, v, 1.35, (560, 760), 64); globo(c, 'Usted, saque|la basura.', 400, 520, v - 1.45, 9, (440, 760), 64)
    elif i == 5:
        r = resp(v * .6); k2 = sm(v, 3.2, 3.8); c.save(); camara(c, 540, 1100, 1.04 + .1 * sm(v, 0, 5)); fondo(c, True); e = dict(respira=r, boca='triste' if v < 3.6 else 'sonrie', habla=.5 * abs(math.sin(v * 8)) if 1.5 < v < 2.8 else 0, ceja=3, ceja_inc=-14 + 12 * k2, llanto=.8, ojo=.7 if v < 3.6 else .85, gira=(.45, .3), mira=(.75, .5), ladea=5, hombros=16, mano_i=(-60, -60), mano_d=(mez(110, 236, k2), mez(-70, -250, k2), 60))
        en(c, 380, 1650, 1.24, lambda: persona(c, e, 'papa', None, 'cuerpo')); cachorro(c, v, dict(gira=(-.5, -.2), mira=(-.7, -.4), ladea=-12 * k2, cab=(-30 * k2, 8), oreja=-4, cola=6 * math.sin(v * 5)), x=750, y=1650, s=1.6, tierno=.45); en(c, 380, 1650, 1.24, lambda: persona(c, e, 'papa', None, 'brazos')); tabla(c, 1640, (90, 80, 150), (50, 44, 100), (24, 20, 60)); c.restore(); noche(c); p = radial((560, 1150), 800, [(255, 190, 110), (180, 90, 50), (0, 0, 0)], [80, 36, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p); vineta(c, 140)
        titulo(c, 'Y cuando cree|que nadie lo ve…', v - .05, 370, 80, BLA, 1.35); globo(c, 'Hoy me fue mal|en el trabajo, mijo.', 520, 480, v - 1.5, 1.9, (410, 730), 60); titulo(c, 'Él sí se queda|oyéndolo.', v - 3.6, 370, 84, AMA)
    elif i == 6: fb(c, t, *COL[2]); papelitos(c, t); e = back(v / .24, 1.6); en(c, 540, 930, .7 + .3 * e, lambda: cuadro_de(c, 'arte_pp', 720, pr(v, .3, 1.1)), 1.5 * math.sin(t * 2)); flash(c, v, .2); titulo(c, 'Dale ese cuadro|a tu papá.', v, 340, 84); titulo(c, 'Mándanos una foto de cada uno.', v - .8, 1560, 50, AMA)
    elif i == 7: fb(c, t, *COL[0]); kit(c, v, 'globo-golden', ('B-CF-013', 'yorkie-bici'))
    else:
        fondo(c); papa(c, t, dict(habla=abs(math.sin(t * 11)) if v < 1.2 else 0, boca='recta', ceja=-12, ceja_inc=18, mano_d=(230, -560 + 8 * math.sin(t * 26) * (v < 1.2), 8), mira=(.9 * (v > 1.6), .4 * (v > 1.6))), x=360, s=1.3); en(c, mez(1300, 810, sm(v, 1.2, 1.5)), 1650, 1.6, lambda: michi(c, dict(respira=resp(t), ojo=.5 * parpadeo(v, 9, 6.9), rendija=.14, cola=14 * math.sin(t * 2)))) if v > 1.2 else None; tabla(c, 1640, (206, 150, 120), (140, 90, 84)); luz(c, False, t); vineta(c, 90); dia(c, 'SÁBADO', v); globo(c, 'En esta casa|no entra un gato.', 540, 510, v, 9, (390, 700), 70)
    if i not in (6, 7): nota(c, t)
def une(op, D, cu):
    def f(c, t): (op(c, t), nota(c, t)) if t < D else cu(c, t - D)
    return f
def pista(op, D, B, mus, fx, c0): return dict(c0=D + c0, dur=D + B[-1][1], mus=[(D + a, D + z, e) for a, z, e in mus], fx=[(D + a, k) for a, k in fx])
def junta(op, D, B, cu, mo, fo, mus, fx, c0, **k): d = pista(op, D, B, mus, fx, c0); d['mus'] = mo + d['mus']; d['fx'] = fo + d['fx']; return dict(fn=une(op, D, cu), **d, **k)
JM = [(0, 12.4, 'sigilo'), (12.9, 18.5, 'tierno'), (18.6, 25.3, 'alegre'), (25.4, 27.4, 'sigilo')]; JF = [(2.8, 'miau'), (5.5, 'miau'), (7.7 + REM, 'golpe'), (9.1, 'miau'), (10.8, 'golpe'), (11.0, 'triste'), (18.6, 'bien'), (26.6, 'miau')]
PM_ = [(0, 9.1, 'alegre'), (9.2, 11.7, 'sigilo'), (11.8, 17.1, 'tierno'), (17.2, 23.9, 'alegre'), (24.0, 26.3, 'sigilo')]; PF = [(0, 'habla'), (2.2, 'pop'), (2.3, 'habla'), (4.4, 'pop'), (4.5, 'habla'), (6.6, 'pop'), (9.3, 'habla'), (10.6, 'triste'), (17.2, 'bien'), (24.0, 'habla'), (25.3, 'miau')]
AJ = dict(arte=('B-CF-060', 'B-CF-110')); AP = dict(arte=('B-CF-013',), pre=(arte_pp,))
M.L.update(jefe_A=junta(j_A, 3.0, JB, j_cuerpo, [(0, 1.1, 'sigilo')], [(0, 'golpe'), (1.15, 'aire'), (1.75, 'golpe'), (2.1, 'miau')], JM, JF, 21.1, **AJ), jefe_B=junta(j_B, 3.3, JB, j_cuerpo, [(0, 1.4, 'alegre'), (1.8, 3.2, 'sigilo')], [(1.5, 'golpe'), (1.9, 'miau')], JM, JF, 21.1, **AJ),
 perro_A=junta(p_A, 3.1, PB, p_cuerpo, [(0, 1.6, 'sigilo')], [(0, 'habla'), (.5, 'habla'), (1.65, 'resorte'), (2.0, 'bien')], PM_, PF, 19.7, **AP), perro_B=junta(p_B, 3.3, PB, p_cuerpo, [(0, 1.2, 'sigilo')], [(1.25, 'raya'), (2.05, 'bien'), (2.4, 'ladra')], PM_, PF, 19.7, **AP))
if __name__ == '__main__': M.principal_l('historia_')

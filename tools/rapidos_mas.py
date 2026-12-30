"""Once rápidos más de enero, sin voz. Los de lista usan el motor de rapidos_enero.py; los demás tienen su propio formato.
Uso: python3 tools/rapidos_mas.py NOMBRE [--cuadros t1,t2,… hoja.png]
Nombres: gato, mama, persona2, escucha, regalos (listas) · trae, tres, escena, pared, borrosa, quincena"""
import rapidos_enero as Q
from rapidos_enero import *
MES = ((222, 148, 92), (150, 86, 54))
def tabla(c, y=1400, a=MES[0], b=MES[1], l=(70, 32, 26)): caja(c, -200, y, 1300, 2300, 0, degr((0, y), (0, y + 400), [a, b]), 9, l)
def alto(c, a, b=None, y=400, t=9, ta=104, tb=118):
    u = 1 + .05 * res(t, 14, 5); en(c, 540, y, u, lambda: (letra(c, a, 0, 0, ta, BLA, 900, (TINTA, 32), 940), letra(c, b, 0, ta * 1.22, tb, AMA, 900, (TINTA, 34), 940) if b else None))
def lema(c, s, t, y=1560, tam=64, col=BLA):
    L = s.split('|'); [en(c, 540, y + (i - (len(L) - 1) / 2) * tam * 1.22, back(pr(t, .05 + .1 * i, .28 + .1 * i), 1.7) or .01, lambda s_=s_: letra(c, s_, 0, 0, tam, col, 900, (TINTA, 22), 940)) for i, s_ in enumerate(L)]
def vaso(c, x, y, s=1, rot=0, agua=1):
    def f():
        p = curva([(-54, -170), (54, -170), (44, 0), (-44, 0)]); c.drawPath(p, rell((226, 244, 252), 150)); recorte(c, p); c.drawRect(skia.Rect.MakeLTRB(-80, -110, 80, 10), rell((96, 190, 236), 210)) if agua else None; c.restore(); c.drawPath(p, trazo(7, (60, 110, 150))); c.drawLine(-32, -140, -26, -30, trazo(8, BLA, 200))
    en(c, x, y, s, f, rot)
def gota(c, x, y, s): forma(c, curva([(x, y - 22 * s), (x + 13 * s, y), (x, y + 14 * s), (x - 13 * s, y)]), rell((120, 204, 240)), 4, (50, 120, 170))
# ------------------------------------------------------------------ propósitos de mi gato
def g0(c, t): fb(c, t, (255, 206, 150), (214, 100, 90), (80, 30, 90)); m = dict(respira=resp(t), ojo=.5 if t < 1.2 else .5 - .45 * math.sin(pr(t, 1.2, 1.7) * math.pi), rendija=.16, cola=14 * math.sin(t * 2.2), oreja=5 * res(t - .5, 14, 5)); en(c, 520, 1790, 2.35, lambda: michi(c, m))
def g1(c, t):
    fondo(c); g = pr(t, REM, REM + .45); e = sm(t, .25, REM - .1); vx = mez(660, 800, e); m = dict(respira=resp(t), ojo=.62, rendija=.16, mira=(.9 * (t < .8), .1), gira=(.4 * (t < .8), .1), oreja=4 * math.sin(t * 3), cola=16 * math.sin(t * 3)); en(c, 360, 1560, 1.9, lambda: michi(c, m)); tabla(c)
    if g < 1: vaso(c, vx + 330 * g, 1398 + 900 * g ** 2, 1.25, 120 * g)
    A, B, D, L = elenco.NJ; px = min(vx - 70, 730); salchicha(c, [(440, 1440), ((440 + px) / 2, 1350 - 20 * math.sin(t * 9) * (g == 0)), (px, 1330)], [50, 44, 38], degr((0, 1280), (0, 1440), [A, B, D]), 7, L); elipse(c, px + 16, 1332, 44, 36, degr((0, 1296), (0, 1366), elenco.BL), 6, L)
    if g >= 1: [gota(c, 900 + math.cos(i * .9 - 2.6) * 260 * pr(t, REM + .4, REM + .8), 1500 - math.sin(i * .5) * 200 * math.sin(pr(t, REM + .4, REM + .95) * math.pi), 1.8) for i in range(6)] if t < REM + .95 else None
    luz(c, False, t); vineta(c, 90)
def g2(c, t):
    fondo(c); g = t > REM; en(c, 740, 1500, 1.15, lambda: persona(c, dict(respira=resp(t), boca='rie' if not g else 'recta', habla=0, gira=(-.4, .2), mira=(-.7, .3), ojo=parpadeo(t, 2.6, .8), ceja=8 * (not g), mano_i=(-96, -44), mano_d=(200, -520 + 16 * math.sin(t * 12) * (not g), 14, 'abierta')), 'lectora')); tabla(c, 1500, (206, 150, 120), (140, 90, 84))
    en(c, 340, 1700, 1.75, lambda: michi_espalda(c, dict(cola=14 * math.sin(t * 2.4)))); globo(c, '¡Hola, michi!', 600, 580, t - .2, 9, (730, 700), 62); luz(c, False, t); vineta(c, 90)
def g3(c, t):
    fondo(c); g = sm(t, REM - .1, REM + .1); en(c, 430, 1640, 1.3, lambda: persona(c, dict(respira=resp(t), boca='rie' if g < .5 else 'tiembla', ojo=0 if g < .5 else 1, feliz=1, gira=(.5, .1), mira=(.8, .1), ladea=10 - 14 * g, cab=(30 - 50 * g, 0), mano_i=(-40, -160, 40), mano_d=(230, -230, 70)), 'ella'))
    m = dict(respira=resp(t), ojo=.45 if g < .5 else .8, rendija=.14, gira=(-.1 + .3 * g, 0), mira=(-.9 * (g < .5), 0), ladea=-6 * (1 - g), oreja=-18 * (1 - g), cola=26 * math.sin(t * 9)); en(c, 740 + 40 * g, 1640, 1.75, lambda: michi(c, m))
    if g > .5: A, B, D, L = elenco.NJ; salchicha(c, [(690, 1400), (610, 1250), (520, 1130)], [44, 38, 34], degr((0, 1130), (0, 1400), [A, B, D]), 7, L); elipse(c, 506, 1112, 40, 34, degr((0, 1080), (0, 1146), elenco.BL), 6, L)
    tabla(c, 1640, (120, 160, 190), (60, 90, 130), (24, 40, 70)); luz(c, False, t); vineta(c, 90)
def rg(c, t): fb(c, t, (255, 206, 150), (214, 100, 90), (80, 30, 90)); papelitos(c, t); e = back(t / .24, 1.6); en(c, 540, 900, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-060', 720, pr(t, .2, .9)), 1.5 * math.sin(t * 2)); flash(c, t, .2)
# ------------------------------------------------------------------ propósitos de mamá
def mama_cel(c, t, m, x=540, y=1780, s=1.5):
    cy = m.pop('cy', -560); e = dict(respira=resp(t), mano_i=(-104, cy + 60, 14), mano_d=(104, cy + 60, -14), **m); en(c, x, y, s, lambda: (persona(c, e, 'ella', None, 'cuerpo'), persona(c, e, 'ella', lambda c_: en(c_, 6, cy + 40, 1, lambda: camf(c_)), 'brazos')))
def ma0(c, t): fb(c, t, (255, 200, 210), (236, 110, 130), (100, 34, 100)); papelitos(c, t); mama_cel(c, t, dict(boca='rie', habla=abs(math.sin(t * 9)), ladea=4 * math.sin(t * 6), ceja=8, cy=-250, ojo=parpadeo(t, 2.4, .7)), y=1830); globo(c, '¡Júntense!', 850, 700, t - .5, 9, (800, 850), 58)
def ma1(c, t):
    mesa_(c); e = back(t / .22, 1.4)
    def f(): papel(c, foto('cumple'), 860, 'Cumpleaños'); c.save(); c.clipRect(skia.Rect.MakeLTRB(-430, -430, 430, 430)); dedo(c, 350, 290, 1.3); c.restore(); circulo(c, 306, 262, 190, 190, t - .7, 'mamá', 20, 396)
    en(c, 540, 900, 1.5 - .5 * e, f, -3); vineta(c, 90)
def ma2(c, t):
    fb(c, t, (255, 214, 150), (240, 130, 90), (120, 40, 80)); n = int(84 * sm(t, .2, REM)); celular(c, 540, 960, .96, lambda: ([c.drawImageRect(foto('cumple'), skia.Rect.MakeLTRB(-298 + j * 200, y + 4, -102 + j * 200, y + 196), SAM) for i in range(-1, 6) for j in range(3) for y in (-400 + i * 200 - (900 * sm(t, 0, REM)) % 200,)], c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, -400), rell((250, 248, 252))), letra(c, f'{n} fotos iguales', 0, -470, 58, TINTA, 900)), 2 * math.sin(t * 3)); flash(c, (t % .3) - .02, .06) if .2 < t < REM else None
def ma3(c, t):
    g = sm(t, REM - .35, REM); fondo(c); e = dict(respira=resp(t), boca='rie' if g > .5 else 'media', ceja=8 * g, ojo=parpadeo(t, 3, .2), ladea=6 * (1 - g) + 3 * math.sin(t * 3), gira=(-.3 * (1 - g), 0), mano_i=(-96, -44), mano_d=(mez(60, 210, g), mez(-560, -250, g), mez(0, 60, g), 'abierta')); en(c, 540, 1700, 1.5, lambda: persona(c, e, 'ella')); tabla(c, 1560); luz(c, False, t); vineta(c, 80); flash(c, t - REM, .25)
def rma(c, t): fb(c, t, (255, 200, 210), (236, 110, 130), (100, 34, 100)); papelitos(c, t); e = back(t / .24, 1.6); en(c, 540, 900, .7 + .3 * e, lambda: cuadro_de(c, 'arte_fam', 720, pr(t, .2, .9)), 1.5 * math.sin(t * 2)); flash(c, t, .2)
# ------------------------------------------------------------------ mis propósitos, en serio
def q0(c, t): fb(c, t, (170, 220, 255), (80, 110, 210), (50, 30, 110)); papelitos(c, t); en(c, 540, 1790, 1.5, lambda: persona(c, dict(respira=resp(t), boca='rie', habla=0, ceja=8, ojo=parpadeo(t, 2.3, .8), ladea=3 * math.sin(t * 5), mano_i=(-60, -250, 40), mano_d=(230, -560 + 14 * math.sin(t * 9), 10, 'abierta')), 'lectora'))
def q1(c, t):
    g = t > REM; c.save(); camara(c, 540, 1060, 1.1); fondo(c, True); c.drawRect(skia.Rect.MakeLTRB(-300, -300, 1500, 2300), rell((14, 12, 50), 150)); e = dict(respira=resp(t), boca='recta', ojo=.9 if not g else .5, ojo_i=.9 if not g else .35, mira=(0, .5), gira=(0, .3), ladea=5, mano_i=(-90, -260, 20), mano_d=(90, -260, -20)); en(c, 540, 1700, 1.4, lambda: (persona(c, e, 'lectora', None, 'cuerpo'), persona(c, e, 'lectora', lambda c_: en(c_, 0, -290, 1, lambda: camf(c_)), 'brazos')))
    p = radial((540, 1250), 620, [(150, 210, 255), (70, 120, 230), (0, 0, 0)], [150, 70, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p); c.restore(); forma(c, curva([(-160, 1560), (150, 1480), (560, 1512), (900, 1470), (1260, 1560), (1280, 2300), (-200, 2300)]), degr((0, 1470), (0, 1900), [(90, 90, 170), (50, 46, 110)]), 8, (24, 20, 60)); h = ['11:00 p. m.', '12:30 a. m.', '2:10 a. m.', '3:40 a. m.'][min(3, int(t / .34))]
    en(c, 180, 600, .74 + .06 * res(t % .34, 20, 9), lambda: (caja(c, -210, -66, 210, 66, 20, rell((20, 24, 40)), 8, TINTA), letra(c, h, 0, 20, 58, (120, 255, 170), 900, maxw=380)), 4); vineta(c, 150)
def q2(c, t):
    fondo(c); u = back(pr(t, REM - .25, REM), 1.3); caja(c, 90, 620, 640, 1500, 10, degr((90, 0), (640, 0), [(96, 60, 60), (60, 36, 50)]), 10, (40, 20, 30)); c.save(); c.clipRect(skia.Rect.MakeLTRB(100, 630, 630, 1500)); c.drawRect(skia.Rect.MakeLTRB(100, 630, 630, 1500), degr((0, 630), (0, 1500), [(110, 190, 236), (220, 240, 250)]))
    def rider():
        e = dict(respira=resp(t), boca='rie', gira=(.3, 0), mira=(.6, 0), ojo=parpadeo(t, 2.4, .4), mano_i=(-96, -44), mano_d=(150, -260, 60)); persona(c, e, 'hin'); y = -640; forma(c, curva([(-142, y + 40), (-138, y - 90), (0, y - 178), (138, y - 90), (142, y + 40), (100, y - 6), (-100, y - 6)]), degr((-120, 0), (120, 0), [(255, 226, 110), (240, 170, 40)]), 8, (110, 60, 10)); en(c, 190, -210, .9, lambda: (caja(c, -110, -120, 110, 110, 14, degr((0, -120), (0, 110), [(255, 236, 206), (226, 180, 130)]), 7, (110, 70, 40)), letra(c, 'Ñam', 0, 24, 66, ROJ, 900)))
    en(c, mez(-300, 340, u), 1570, 1.12, rider); c.restore(); en(c, 830, 1660, 1.2, lambda: persona(c, dict(respira=resp(t), boca='tiembla' if t > REM else 'sonrie', ojo=1, gira=(-.6, 0), mira=(-.9, 0), ceja=10, ceja_inc=-10 * (t > REM), mano_i=(-60, -200, 30), mano_d=(96, -44)), 'lectora')); tabla(c, 1560, (206, 150, 120), (140, 90, 84)); luz(c, False, t); vineta(c, 90)
def regalo(c, s=1, t=0, col=((255, 120, 130), (206, 40, 76))): en(c, 0, 0, s, lambda: (caja(c, -130, -190, 130, 0, 10, degr((0, -190), (0, 0), col), 8, TINTA), caja(c, -146, -222, 146, -170, 10, degr((0, -222), (0, -170), col), 8, TINTA), c.drawRect(skia.Rect.MakeLTRB(-22, -222, 22, 0), rell(AMA)), [forma(c, curva([(0, -222), (l * 70, -290), (l * 96, -250), (l * 40, -218)]), rell(AMA), 6, TINTA) for l in (-1, 1)]))
def q3(c, t):
    g = sm(t, REM - .15, REM + .1); fondo(c); en(c, 290, 1650, 1.14, lambda: persona(c, dict(respira=resp(t), boca='rie', gira=(.5, 0), mira=(.8, 0), ojo=parpadeo(t, 2.6, .8), mano_i=(-60, -200, 40), mano_d=(236, -200, 70)), 'lectora')); en(c, 800, 1650, 1.14, lambda: persona(c, dict(respira=resp(t + 1), boca='o' if g < .5 else 'rie', gira=(-.4, .2 * (1 - g)), mira=(-.7, .3 * (1 - g)), ceja=12 * g, llanto=g, lagrima=pr(t, REM + .1, REM + .9), ojo=1, mano_i=(mez(-110, -70, g), mez(-160, -430, g), 30), mano_d=(mez(110, 70, g), mez(-160, -430, g), -30)), 'abuela'))
    en(c, 545, 1470, 1.05, lambda: regalo(c, 1, t), 3 * math.sin(t * 9) * (1 - g)); tabla(c, 1560); luz(c, False, t); vineta(c, 80); [corazon(c, 800 + 190 * math.sin(i * 2.1), 900 - ((t - REM) * 300 + i * 110) % 420, 26, 10 * math.sin(t * 3 + i), 230) for i in range(4)] if g > .5 else None
def rq(c, t): fb(c, t, (170, 220, 255), (80, 110, 210), (50, 30, 110)); papelitos(c, t); e = back(t / .24, 1.6); en(c, 540, 900, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-070', 720, pr(t, .2, .9)), 1.5 * math.sin(t * 2)); flash(c, t, .2)
# ------------------------------------------------------------------ dáselo a tu perro, que sí te escucha
def s0(c, t): fondo(c); en(c, 330, 1700, 1.25, lambda: persona(c, dict(respira=resp(t), boca='sonrie', habla=abs(math.sin(t * 10)), gira=(.5, .1), mira=(.8, .2), ojo=parpadeo(t, 2.5, .7), mano_i=(-96, -44), mano_d=(220, -330 + 24 * math.sin(t * 7), 50, 'abierta')), 'el')); en(c, 790, 1700, 1.75, lambda: teckel(c, dict(respira=resp(t), gira=(-.6, -.2), mira=(-.8, -.4), ladea=8 * math.sin(t * 2), oreja=-6, cola=20 * math.sin(t * 12)))); tabla(c, 1660, (120, 160, 190), (60, 90, 130), (24, 40, 70)); luz(c, False, t); vineta(c, 80)
def s1(c, t):
    g = t > REM; grande(c, degr((0, 0), (0, 1600), [(206, 222, 236), (150, 170, 196)])); [caja(c, 80 + i * 340, 520, 360 + i * 340, 900, 10, degr((0, 520), (0, 900), [(140, 200, 240), (220, 240, 252)]), 10, (90, 110, 140)) for i in range(3)]; q = abs(math.sin(t * 16)) * 14
    en(c, 540, 1560, 1.35, lambda: persona(c, dict(respira=resp(t), boca='recta', habla=.5 * (.2 < t % 1 < .45), ojo=.6, mira=(.3, .8), gira=(.2, .5), ceja=-6, mano_i=(-130, -90 - q, 10), mano_d=(130, -90 - 14 + q, -10)), 'abuelo')); caja(c, 330, 1210, 750, 1470, 16, degr((0, 1210), (0, 1470), [(120, 126, 150), (70, 74, 100)]), 9, (34, 36, 54)); elipse(c, 540, 1340, 26, 26, (200, 206, 222)); tabla(c, 1460); globo(c, 'Jefe, le cuento que…', 330, 610, t - .15, 1.0, (120, 900), 56); globo(c, 'Ajá.', 760, 640, t - .8, 9, (640, 850), 74); vineta(c, 90)
def s2(c, t):
    fb(c, t, (160, 226, 200), (60, 150, 140), (24, 60, 90)); M = [('Hoy me pasó algo', 1), ('algo grave', 1), ('¿Hay alguien?', 1)]
    def p():
        c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, 612), rell((236, 230, 220))); c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, -470), rell((30, 120, 110))); elipse(c, -232, -540, 40, 40, AMA, 5, TINTA); f = fte(38, 800); c.drawString('Familia (27)', -176, -526, f, rell(BLA))
        for i, (s_, _) in enumerate(M):
            v = t - .1 - i * .32
            if v > 0: en(c, 270, -380 + i * 170, back(v / .18, 1.6), lambda s_=s_: (caja(c, -470, -60, 0, 64, 26, rell((214, 248, 204)), 5, (100, 150, 110)), c.drawString(s_, -440, 0, fte(40, 800), rell(TINTA)), [c.drawPath(curva([(-90 + k, 34), (-78 + k, 46), (-54 + k, 18)], False), trazo(6, (50, 150, 230) if t > REM else (150, 150, 150))) for k in (0, 18)]))
        if t > REM + .1: letra(c, 'Visto por 26', 0, 190, 46, (110, 100, 110), 800)
    celular(c, 540, 990, .92, p, 2 * math.sin(t * 2))
def s3(c, t):
    g = sm(t, REM - .2, REM + .05); fondo(c); m = dict(respira=resp(t), ladea=mez(0, 14, g), oreja=mez(0, -14, g), gira=(-.2, -.2), mira=(-.2, -.3), cola=24 * math.sin(t * 14)); en(c, 690, 1760, 2.15, lambda: (teckel(c, m), ojitos(c, m, g, t) if g > .05 else None)); tabla(c, 1640, (120, 160, 190), (60, 90, 130), (24, 40, 70)); globo(c, '…y entonces|le dije que no.', 290, 600, t - .1, 9, (60, 960), 54); luz(c, False, t); vineta(c, 80)
def rs(c, t): fb(c, t, (255, 214, 120), (244, 120, 90), (130, 40, 110)); papelitos(c, t); e = back(t / .24, 1.6); en(c, 540, 900, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-013', 720, pr(t, .2, .9)), 1.5 * math.sin(t * 2)); flash(c, t, .2)
# ------------------------------------------------------------------ regalos que nadie recuerda
def k0(c, t): fondo(c); en(c, 540, 1740, 1.45, lambda: persona(c, dict(respira=resp(t), boca='rie' if t < .9 else 'sonrie', ojo=1 if t < .9 else .8, ojo_i=1 if t < .9 else .5, ceja=8, mira=(0, .4) if t < .9 else (.2, 0), gira=(0, .2 * (t < .9)), ladea=4, mano_i=(-150, -190, 40), mano_d=(150, -190, -40)), 'ella')); en(c, 540, 1560, 1.15, lambda: regalo(c, 1, t), 2 * math.sin(t * 8)); tabla(c, 1600, (206, 150, 120), (140, 90, 84)); globo(c, 'Ay… tan lindo.', 830, 700, t - .8, 9, (790, 860), 54); luz(c, False, t); vineta(c, 80)
def media(c, x, y, s, rot, a, b): en(c, x, y, s, lambda: (forma(c, curva([(-46, -230), (46, -230), (48, -70), (130, -20), (140, 40), (90, 60), (-20, 50), (-52, 0)]), degr((-50, 0), (140, 0), a), 8, b), [c.drawLine(-46, y_, 46, y_, trazo(16, BLA, 210)) for y_ in (-190, -140)]), rot)
def k1(c, t):
    g = t > REM; grande(c, degr((0, 0), (0, 1900), [(150, 96, 70), (90, 54, 52)])); caja(c, 90, 560, 990, 1500, 26, degr((0, 560), (0, 1500), [(120, 74, 56), (84, 48, 44)]), 14, (50, 26, 26)); caja(c, 130, 600, 950, 1460, 16, degr((0, 600), (0, 1460), [(60, 36, 40), (96, 60, 56)]), 6, (40, 20, 24)); [media(c, *m) for m in ((300, 900, 1.0, -70, [(120, 126, 150), (70, 74, 100)], (30, 32, 50)), (760, 860, 1.0, 60, [(90, 160, 110), (40, 100, 70)], (14, 50, 34)), (720, 1360, 1.0, 100, [(120, 126, 150), (70, 74, 100)], (30, 32, 50)))]
    media(c, 420, 1200, 1.5, 8 + 4 * math.sin(t * 4), [(255, 150, 130), (220, 70, 80)], (100, 20, 40)); media(c, 660 + 900 * sm(t, REM - .3, REM), 1200, 1.5, -8, [(255, 150, 130), (220, 70, 80)], (100, 20, 40)); letra(c, '¿?', 720, 1180, 200, AMA, 900, (TINTA, 30)) if g else None; vineta(c, 110)
def pocillo(c, x, y, s, a, b, txt='', rot=0): en(c, x, y, s, lambda: (c.drawPath(curva([(60, -110), (124, -100), (120, -40), (60, -26)], False), trazo(26, b)), c.drawPath(curva([(60, -110), (124, -100), (120, -40), (60, -26)], False), trazo(14, a)), caja(c, -74, -140, 74, 0, 22, degr((-74, 0), (74, 0), [a, b]), 7, TINTA), letra(c, txt, -2, -52, 38, BLA, 900, maxw=120)), rot)
def k2(c, t):
    grande(c, degr((0, 0), (0, 1900), [(250, 226, 190), (226, 180, 140)])); P = [(255, 130, 120), (90, 180, 190), (250, 190, 70), (150, 120, 210), (110, 180, 110)]; n = 0
    for f in range(3):
        y = 820 + f * 290; caja(c, 60, y, 1020, y + 34, 8, degr((0, y), (0, y + 34), MES), 7, (70, 32, 26))
        for j in range(5 if f < 2 else 3): v = t - .04 * n; p = P[(n * 3 + f) % 5]; pocillo(c, 160 + j * 190, y - 2, back(pr(v, 0, .2), 1.6) * 1.05, p, tuple(int(k * .7) for k in p), ('Feliz día', 'Jefe', 'Te amo', 'Crack', '1.°')[n % 5]) if v > 0 else None; n += 1
    v = pr(t, REM - .35, REM); pocillo(c, 160 + 3 * 190 + 60, mez(300, 1398, v ** 2), 1.35, (255, 90, 110), (180, 30, 60), 'N.º 14', 6 * res(t - REM, 22, 6)) if v > 0 else None; vineta(c, 80)
def k3(c, t):
    e = back(pr(t, .5, .75), 1.5); grande(c, degr((0, 0), (900, 1900), [(255, 236, 196), (250, 208, 156), (232, 164, 118)])); luz_ = radial((540, 860), 700, [(255, 240, 190), (255, 210, 140), (0, 0, 0)], [120, 50, 0]); luz_.setBlendMode(skia.BlendMode.kPlus); grande(c, luz_)
    en(c, 540, 830, (1.5 - .5 * e) if t > .45 else 0, lambda: cuadro_de(c, 'B-CF-122', 480, pr(t, .9, 1.6)), 2 * res(t - .7, 14, 4)) if t > .45 else c.drawCircle(540, 640, 12, rell((120, 110, 120)))
    en(c, 270, 2060, 1.1, lambda: elenco.espalda(c, dict(respira=resp(t), ladea=8 * sm(t, .9, 1.3)), 'el')); en(c, 810, 2060, 1.1, lambda: elenco.espalda(c, dict(respira=resp(t + 1), ladea=-8 * sm(t, .9, 1.3)), 'ella')); vineta(c, 90)
def rk(c, t): fb(c, t, *COL[1]); papelitos(c, t); e = back(t / .24, 1.6); en(c, 540, 900, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-122', 720, pr(t, .2, .9)), 1.5 * math.sin(t * 2)); flash(c, t, .2)
Q.G.update(
 gato=dict(tit=('PROPÓSITOS', 'DE MI GATO'), it=[('No tumbar el vaso', 'LO TUMBÓ', g1), ('Saludar a la visita', 'NI MIRÓ', g2), ('Dejarse abrazar', 'DURÓ POCO', g3)], hook=g0, res=rg, frase='Cumplió cero. Reinó igual.', kit=('B-CF-060', ('gato-velero', 'globo-golden')), hojas='globo-golden', arte=('B-CF-060', 'B-CF-110'), ok=(), col=0, ac='perro'),
 mama=dict(tit=('PROPÓSITOS', 'DE MAMÁ'), it=[('Salir en la foto', 'SALIÓ EL DEDO', ma1), ('Tomar una sola foto', 'TOMÓ 84', ma2), ('Dejarse tomar una', '¡POR FIN!', ma3)], hook=ma0, res=rma, frase='Este año, mamá sí sale', kit=('papa-hijo-cumple', ('mama-hijo-cumple', 'grado-familia')), pre=(arte_fam,), ok=(2,), col=0, ac='daselo'),
 persona2=dict(tit=('MIS PROPÓSITOS,', 'AHORA SÍ EN SERIO'), it=[('Dormir ocho horas', 'DORMÍ DOS', q1), ('No pedir más domicilios', 'YA LLEGÓ', q2), ('Dar un regalo inolvidable', '¡ESTE SÍ!', q3)], hook=q0, res=rq, frase='Empieza por el tercero', kit=('picnic-monserrate', ('B-CF-070', 'golden-aurora')), arte=('B-CF-070',), ok=(2,), col=3, ac='daselo'),
 escucha=dict(tit=('¿A QUIÉN LE CUENTAS', 'TUS COSAS?'), it=[('A tu jefe', 'NI OYÓ', s1), ('Al grupo de la familia', 'EN VISTO', s2), ('A tu perro', 'TODO OÍDOS', s3)], hook=s0, res=rs, frase='Dáselo a él, que sí te escucha', kit=('globo-golden', ('B-CF-013', 'yorkie-bici')), arte=('B-CF-013',), ok=(2,), col=0, ac='persona'),
 regalos=dict(tit=('REGALOS QUE', 'NADIE RECUERDA'), it=[('Las medias', 'PERDIÓ UNA', k1), ('Otra taza', 'YA VAN 14', k2), ('Su historia, en un cuadro', '¡EN LA SALA!', k3)], hook=k0, res=rk, frase='Regala el que sí se queda', kit=('papa-hijo-cumple', ('B-CF-122', 'golden-aurora')), arte=('B-CF-122',), ok=(2,), col=1, ac='hincha'))
# ================================================================== formatos propios
def chip(c, s, y, t, x=540, col=BLA, tam=44):
    u = back(pr(t, 0, .22), 1.7); f = fte(tam, 800); w = f.measureText(s) / 2 + 40
    if u > .01: en(c, x, y, u, lambda: (caja(c, -w, -44, w, 44, 44, rell(col), 7, TINTA), letra(c, s, 0, tam * .35, tam, TINTA, 800)))
def trae(c, t):
    fb(c, t, *COL[(0 if t < 1.7 else 1 if t < 4.5 else 3 if t < 7.1 else 2 if t < 9.9 else 0)])
    if t < 1.7:
        u = pr(t, 1.2, 1.7); alto(c, '¿QUÉ TRAE', 'LA CAJA?', t=t); s = 7 * math.sin(t * 34) * (.3 < t % .8 < .6)
        en(c, 540, 1480, 2.3, lambda: (caja(c, -190, -250, 190, 0, 12, degr((0, -250), (0, 0), [(240, 190, 130), (190, 130, 78)]), 7, (90, 52, 28)), caja(c, -30, -250, 30, 0, 0, rell((255, 226, 170)), 0), en(c, 0, -250 - 170 * u, 1, lambda: caja(c, -210, -46, 210, 10, 12, degr((0, -46), (0, 10), [(255, 210, 150), (206, 146, 90)]), 7, (90, 52, 28)), 26 * u), letra(c, 'Ábreme', 0, -100, 62, (110, 60, 30), 900)), s); flash(c, t - 1.55, .3)
    elif t < 4.5:
        v = t - 1.7; e = back(v / .3, 1.5); en(c, 540, mez(1500, 930, e), .4 + .6 * e, lambda: cuadro_de(c, 'picnic-monserrate', 700, pr(v, .5, 1.3)), 2 * math.sin(v * 2)); tarjeta(c, v, 1, 'El cuadro'); chip(c, '20 × 25 cm, más o menos', 1500, v - .7); chip(c, 'Marco blanco con vidrio', 1606, v - 1.3, col=AMA)
    elif t < 7.1:
        v = t - 4.5; e = back(v / .3, 1.5); en(c, 540, mez(1500, 930, e), (.4 + .6 * e) * (1 + .02 * v), lambda: (caja(c, -400, -400, 400, 400, 16, rell(BLA), 7, (120, 96, 90)), c.drawImageRect(hoja('picnic-monserrate-stickers'), skia.Rect.MakeLTRB(-380, -380, 380, 380), SAM)), -4 + 3 * math.sin(v * 2)); tarjeta(c, v, 2, 'Hoja de stickers'); chip(c, 'Para el termo, la nevera…', 1500, v - .6); chip(c, '…y el computador del trabajo', 1606, v - 1.2, col=AMA)
    elif t < 9.9:
        v = t - 7.1; e = back(v / .3, 1.5); y = mez(1500, 930, e); u = pr(v, .5, 2.6)
        def f():
            caja(c, -400, -400, 400, 400, 16, rell(BLA), 7, (120, 96, 90)); c.drawImageRect(hoja('picnic-monserrate-colorear'), skia.Rect.MakeLTRB(-380, -380, 380, 380), SAM); c.save(); c.clipRect(skia.Rect.MakeLTRB(-380, -380, 380, 380)); fin = (0, 0)
            for i, (col, x0, y0, w, n) in enumerate((((255, 190, 90), -300, -250, 330, 9), ((120, 200, 240), 60, -300, 260, 8), ((140, 210, 120), -260, 170, 420, 8))):
                k = pr(u, i / 3, (i + 1) / 3)
                if k <= 0: continue
                P = [(x0 + (w if j % 2 else 0), y0 + j * 26) for j in range(n)]; m = k * (n - 1); q = skia.Path(); q.moveTo(*P[0]); [q.lineTo(*P[j]) for j in range(1, int(m) + 1)]; j = min(n - 2, int(m)); fin = (mez(P[j][0], P[j + 1][0], m - j), mez(P[j][1], P[j + 1][1], m - j)); q.lineTo(*fin); p = trazo(34, col, 215); p.setBlendMode(skia.BlendMode.kMultiply); c.drawPath(q, p)
                cl = col
            c.restore()
            if 0 < u < 1: en(c, *fin, 1, lambda: (forma(c, curva([(0, 0), (30, -60), (-30, -60)]), rell(cl), 6, TINTA), caja(c, -32, -330, 32, -56, 10, degr((-32, 0), (32, 0), [cl, tuple(int(k * .75) for k in cl)]), 7, TINTA)), 28)
        en(c, mez(540, 640, sm(v, .35, .8)), y - 30, .4 + .6 * e, lambda: (caja(c, -400, -400, 400, 400, 16, rell(BLA), 7, (120, 96, 90)), c.drawImageRect(hoja('picnic-monserrate-colorear'), skia.Rect.MakeXYWH(hoja('picnic-monserrate-colorear').width() * .22, hoja('picnic-monserrate-colorear').height() * .16, hoja('picnic-monserrate-colorear').width() * .5, hoja('picnic-monserrate-colorear').height() * .5), skia.Rect.MakeLTRB(-380, -380, 380, 380), SAM, skia.Paint())), 1.5 + 11 * sm(v, .35, .8)); en(c, mez(540, 480, sm(v, .35, .8)), y, .4 + .6 * e, f, 1.5 - 5 * sm(v, .35, .8)); tarjeta(c, v, 3, 'Dos hojas para colorear'); chip(c, 'Para los niños', 1500, v - .6); chip(c, '…o para ti, sin pena', 1606, v - 1.3, col=AMA)
    else: kit(c, t - 9.9, 'picnic-monserrate', ('B-CF-060', 'papa-hijo-cumple'), titulo='Todo cuenta la misma historia', precio=True)
def fotos3(): return [(sola('el', dict(boca='sonrie', ladea=-3), [(150, 200, 236), (90, 140, 200)]), 'papá, en la oficina'), (sola('ella', dict(boca='media', ladea=5, ojo=.8), [(236, 206, 160), (206, 160, 120)]), 'mamá, una selfie'), (foto('kids'), 'los niños, en la playa')]
def tres(c, t):
    F = fotos3()
    if t < 3.5:
        mesa_(c); P = [(290, 850, -6), (790, 960, 5), (500, 1360, -2)]
        for i, (im, pie) in enumerate(F):
            v = t + .12 - i * .34; e = back(pr(v, 0, .24), 1.3)
            if v > 0: x, y, r = P[i]; en(c, x, y, 1.8 - .8 * e, lambda: papel(c, im, 430, pie), r + 2 * res(v - .2, 16, 5))
        vineta(c, 90); alto(c, 'TRES FOTOS', 'SUELTAS', y=340, t=t) if t < 1.8 else lema(c, 'Nunca salen|en la misma foto', t - 1.8, 400, 84, AMA)
    elif t < 6.9:
        v = t - 3.5; fb(c, t, *COL[1]); lema(c, 'Las mandas así, por WhatsApp', v, 330, 56)
        def p():
            c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, 612), rell((236, 230, 220))); c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, -490), rell((30, 120, 110))); c.drawString('CuadroFan', -240, -536, fte(40, 800), rell(BLA))
            for i, (im, _) in enumerate(F):
                w = v - .3 - i * .35
                if w > 0: en(c, 150, -370 + i * 215, back(w / .18, 1.5), lambda: (caja(c, -110, -100, 110, 100, 18, rell((214, 248, 204)), 5, (100, 150, 110)), c.drawImageRect(im, skia.Rect.MakeLTRB(-96, -88, 96, 88), SAM)))
            w = v - 1.75
            if w > 0: en(c, -270, 330, back(w / .2, 1.5), lambda: (caja(c, 0, -60, 520, 66, 26, rell(BLA), 5, (150, 150, 160)), c.drawString('Listo. Los juntamos.', 28, 16, fte(38, 800), rell(TINTA))))
        celular(c, 540, 960, .92, p, 1.5 * math.sin(t * 2))
    elif t < 7.7:
        v = (t - 6.9) / .8; fb(c, t, *COL[1]); [en(c, 540 + 330 * (1 - v ** 2) * math.cos(i * 2.09 + v * 9), 900 + 330 * (1 - v ** 2) * math.sin(i * 2.09 + v * 9), .9 - .5 * v, lambda im=im: papel(c, im, 430), v * 500) for i, (im, _) in enumerate(F)]
    elif t < 10.3:
        v = t - 7.7; fb(c, t, *COL[0]); papelitos(c, t); e = back(v / .24, 1.6); en(c, 540, 920, .7 + .3 * e, lambda: cuadro_de(c, 'arte_fam', 760, pr(v, .3, 1.1)), 1.5 * math.sin(t * 2)); flash(c, v, .24); alto(c, 'UN SOLO', 'CUADRO', y=310, t=v, ta=84, tb=100)
    else: fb(c, t, *COL[0]); kit(c, t - 10.3, 'papa-hijo-cumple', ('B-CF-122', 'B-CF-114'))
ES3 = [('globo-golden', 'A', 'En globo', 'Para el que no se baja|de la nube'), ('gato-submarino', 'B', 'En submarino', 'Para el que odia|mojarse'), ('B-CF-110', 'C', 'En el espacio', 'Para el que ya vivía|en la luna')]
def obra(k): return CACHE[k] if k in CACHE else CACHE.setdefault(k, skia.Image.fromarray(np.array(Image.open(R / f'web_preview/assets/images-cuadros-art-{k}.webp').convert('RGBA')), colorType=RGBA))
def telon(c, k, t): c.save(); p = skia.Paint(ImageFilter=skia.ImageFilters.Blur(26, 26)); im = obra(k); s = 2300 / im.height(); w = im.width() * s; c.drawImageRect(im, skia.Rect.MakeXYWH(540 - w / 2 + 30 * math.sin(t), -190, w, 2300), SAM, p); c.drawRect(skia.Rect.MakeWH(W, H), rell((20, 10, 40), 90)); c.restore()
def letrero(c, s, x, y, r=62, col=AMA): elipse(c, x, y, r, r, col, 8, TINTA); letra(c, s, x, y + r * .38, r * 1.1, TINTA, 900)
def escena(c, t):
    if t < 1.9:
        fb(c, t, *COL[3]); alto(c, 'ESCOGE', 'TU ESCENA', t=t)
        for i, (k, l, _, _) in enumerate(ES3): u = back(pr(t + .1, .1 * i, .25 + .1 * i), 1.6); x, y = ((290, 940), (790, 940), (540, 1370))[i]; en(c, x, y, u or .01, lambda: (cuadro_de(c, k, 340), letrero(c, l, -150, -210)), (-5, 5, 0)[i] + 2 * math.sin(t * 3 + i))
    elif t < 8.2:
        i = int((t - 1.9) / 2.1); v = t - 1.9 - i * 2.1; k, l, n, s = ES3[i]; telon(c, k, t); e = back(pr(v, 0, .22), 1.6); en(c, 540, 900, (.7 + .3 * e) * (1 + .02 * v), lambda: cuadro_de(c, k, 680, pr(v, .3, 1.0)), (-2, 2, -1)[i] + 1.5 * math.sin(v * 2)); en(c, 540, 330, back(pr(v, .05, .25), 1.7) or .01, lambda: (caja(c, -430, -84, 430, 84, 84, rell((255, 252, 244)), 9, TINTA), letrero(c, l, -346, 0, 58), letra(c, n, 50, 24, 68, TINTA, 900, maxw=620))); lema(c, s, v - .35, 1530, 66); flash(c, v, .12)
    elif t < 10.4:
        v = t - 8.2; fb(c, t, *COL[2]); alto(c, '¿CUÁL ES', 'LA TUYA?', y=330, t=v, ta=90, tb=112); s = int(v / .55) % 3
        for i, (k, l, _, _) in enumerate(ES3): x, y = ((290, 890), (790, 890), (540, 1290))[i]; en(c, x, y, 1.12 if i == s else .92, lambda: (cuadro_de(c, k, 330), letrero(c, l, -150, -210, col=(64, 224, 124) if i == s else AMA)), (-4, 4, 0)[i])
        chip(c, 'Comenta A, B o C', 1590, v - .3, col=AMA, tam=54)
    else: fb(c, t, *COL[3]); kit(c, t - 10.4, 'globo-golden', ('gato-submarino', 'B-CF-110'))
PAR = [(2.0, 4.1, 'Tres años|con este clavo.'), (4.1, 6.4, 'Me pusieron|un calendario. De 2022.'), (6.4, 8.6, '«Mañana imprimo|la foto».'), (9.7, 12.2, 'Ahora sí|soy alguien.')]
def pared(c, t):
    if t >= 12.2: fb(c, t, *COL[1]); kit(c, t - 12.2, 'papa-hijo-cumple', ('B-CF-070', 'golden-aurora')); return
    grande(c, degr((0, 0), (700, 1900), [(236, 214, 190), (222, 186, 160), (196, 146, 130)])); [c.drawLine(x, -100, x, 1560, trazo(5, (255, 244, 226), 90)) for x in range(0, 1100, 90)]
    fel = t > 9.5; cal = 4.1 < t < 6.4; sus = 8.6 < t < 9.5; ab = 1.15 if sus else (.45 if cal else (.62 if not fel else 1)) * (parpadeo(t, 2.3, .5) if not sus else 1); fel and (ab := .8 * parpadeo(t, 2.3, .5)); mx = mez(0, 0, 1) if t < 2 else (.5 * math.sin(t * 1.4) if not (cal or sus or fel) else (0 if fel else .0)); my = .75 if cal else (-.9 if sus else 0)
    for l in (-1, 1):
        x, y = 540 + l * 230, 830; elipse(c, x, y, 118, 128 * max(.05, ab), rell((255, 252, 244)), 10, (110, 70, 66))
        c.save(); o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(x - 113, y - 123 * max(.05, ab), x + 113, y + 123 * max(.05, ab))); c.clipPath(o, True)
        if ab > .15: elipse(c, x - l * (40 * cal + 12 * fel) + mx * 50, y + my * 44, 56, min(60, 100 * ab), radial((x - 16, y - 16), 80, [(120, 84, 70), (50, 30, 34)])); elipse(c, x - 20 - l * (40 * cal + 12 * fel) + mx * 50, y - 22 + my * 44, 17, 17, BLA)
        c.restore()
        c.save(); c.translate(x, y - 180 - 30 * sus - 16 * fel); c.rotate(l * (-14 if not (fel or cal) else 12 if cal else -4)); c.drawPath(curva([(-90, 10), (0, -16), (90, 10)], False), trazo(30, (120, 78, 70))); c.restore()
    hb = any(a + .1 < t < min(b, a + 1.2) for a, b, _ in PAR); h = abs(math.sin(t * 11)) if hb else 0; by = 1200
    if fel: forma(c, curva([(400, by - 20), (540, by + 10), (680, by - 20), (620, by + 90), (540, by + 110), (460, by + 90)]), rell((130, 50, 56)), 10, (110, 60, 56))
    elif h > .2 or sus: elipse(c, 540, by, 70, 14 + 50 * (h if not sus else 1), rell((130, 50, 56)), 10, (110, 60, 56))
    else: c.drawPath(curva([(440, by + 24), (540, by - 6), (640, by + 24)], False), trazo(18, (110, 60, 56)))
    c.drawPath(curva([(560, 960), (580, 950), (590, 965)], False), trazo(8, (120, 110, 120), 90)); elipse(c, 540, 960, 22, 22, radial((534, 952), 28, [(230, 230, 240), (120, 120, 140)]), 6, (60, 50, 60))
    if cal: v = t - 4.1; en(c, 540, 962, back(v / .25, 1.6), lambda: (c.drawLine(0, 0, 0, 40, trazo(5, TINTA)), caja(c, -110, 36, 110, 290, 10, rell((255, 252, 244)), 7, (110, 80, 70)), c.drawRect(skia.Rect.MakeLTRB(-106, 40, 106, 110), rell(ROJ)), letra(c, '2022', 0, 94, 56, BLA, 900), [c.drawRect(skia.Rect.MakeXYWH(-86 + (i % 5) * 36, 130 + (i // 5) * 36, 26, 24), rell((206, 200, 196))) for i in range(20)]), 8 * res(v, 8, 1.5))
    if t > 9.0: e = back(pr(t, 9.0, 9.5), 1.2); en(c, 540, mez(-600, 930, e), 1, lambda: cuadro_de(c, 'B-CF-114', 330, pr(t, 9.8, 10.8)), 5 * res(t - 9.4, 12, 3)); flash(c, t - 9.4, .15)
    caja(c, 120, 1610, 960, 2100, 60, degr((0, 1610), (0, 2000), [(110, 170, 180), (60, 110, 130)]), 10, (20, 50, 66)); [caja(c, x, 1700, x + 390, 1900, 40, degr((0, 1700), (0, 1900), [(140, 200, 206), (80, 140, 156)]), 8, (20, 50, 66)) for x in (145, 545)]; [caja(c, x, 1660, x + 110, 2100, 50, degr((0, 1660), (0, 2000), [(120, 180, 190), (60, 110, 130)]), 10, (20, 50, 66)) for x in (60, 910)]; vineta(c, 70)
    if t < 2.0: alto(c, 'LO QUE DICE', 'TU PARED VACÍA', y=350, t=t, ta=96, tb=104)
    for a, b, s in PAR: globo(c, s, 540, 430, t - a - .05, b - a - .1, (540, 700), 58)
    if sus: lema(c, '¿Qué es eso?', t - 8.6, 430, 90, AMA)
    if fel: [corazon(c, 540 + (-1) ** i * (390 + 50 * math.sin(i * 2.1)), 760 - ((t - 9.5) * 200 + i * 90) % 420, 26, 10 * math.sin(t * 3 + i), 220) for i in range(6)] if t > 10.2 else None
def foto_mala():
    def f(c):
        c.save(); c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(17, 5))); c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), [(150, 110, 96), (90, 60, 66)])); m = dict(ladea=-12, boca=.3, gira=(.3, -.1), oreja=8); en(c, 520, 1080, 2.1, lambda: (teckel(c, m), crema(c, m), gorro(c, m))); en(c, 160, 1000, .8, lambda: torta(c, 0)); c.restore(); c.restore(); c.drawRect(skia.Rect.MakeWH(1000, 1000), rell((20, 10, 34), 96)); dedo(c, 900, 850, 1.35)
    return img('foto_mala', f, 1000, 1000)
def borrosa(c, t):
    im = foto_mala()
    if t < 5.2:
        mesa_(c); e = back(t / .24, 1.3); en(c, 540, 930, (1.7 - .7 * e) * (1 + .012 * t), lambda: papel(c, im, 830, 'la única que hay'), -3 + 2 * res(t - .2, 16, 5)); vineta(c, 110)
        if t < 1.7: alto(c, 'ESTA ERA', 'LA FOTO', y=330, t=t)
        for i, (s, a, x, y, r) in enumerate((('MOVIDA', 1.8, 380, 700, -10), ('OSCURA', 2.5, 720, 960, 8), ('CON DEDO', 3.2, 560, 1230, -6))): sello(c, s, x, y, t - a, 100, r)
        if t > 4.1: lema(c, '¿Y así sirve?', t - 4.1, 360, 100, AMA)
    elif t < 10.4:
        v = t - 5.2; fb(c, t, *COL[0]); x = mez(-460, 460, sm(v, .15, 1.0)) if v < 1.3 else 460 - 700 * math.sin(pr(v, 1.6, 3.0) * math.pi) * .75
        def f():
            cuadro_de(c, 'arte_perro', 800, pr(v, 3.0, 3.9)); c.save(); c.clipRect(skia.Rect.MakeLTRB(x, -700, 700, 700)); papel(c, im, 830); c.restore() if True else None
            if x < 455: c.drawLine(x, -560, x, 560, trazo(12, BLA)); elipse(c, x, 0, 46, 46, BLA, 8, TINTA); letra(c, '‹ ›', x, 16, 50, TINTA, 900)
        en(c, 540, 920, 1, f)
        alto(c, 'ASÍ', 'QUEDARÍA', y=290, t=v, ta=80, tb=100); lema(c, 'Si se le reconoce la cara, sirve.|Y si mandas varias, mejor.', v - 3.0, 1560, 56) if v > 3.0 else None
    else: fb(c, t, *COL[1]); kit(c, t - 10.4, 'globo-golden', ('B-CF-116', 'B-CF-060'))
def billete(c, x, y, s, t, quien, maleta=1, anda=1):
    def f():
        a = math.sin(t * 16) * anda
        for l in (-1, 1): P = [(l * 70, 70), (l * 70 + 26 * a * l, 130), (l * 70 + 50 * a * l, 190)]; c.drawPath(curva(P, False), trazo(18, (30, 80, 50))); elipse(c, P[2][0] + 14, 194, 34, 18, (40, 34, 50), 5, TINTA)
        c.save(); c.rotate(3 * a); caja(c, -230, -120, 230, 90, 16, degr((-230, 0), (230, 0), [(170, 230, 160), (90, 180, 120)]), 8, (20, 80, 50)); caja(c, -206, -96, 206, 66, 10, skia.Paint(Color=C((90, 180, 120), 0)), 5, (40, 120, 76)); letra(c, '$', -160, 6, 74, (24, 100, 60), 900)
        for l in (-1, 1): elipse(c, 40 + l * 44, -34, 30, 36, BLA, 6, TINTA); elipse(c, 40 + l * 44 + 12, -30, 13, 16, TINTA)
        c.drawPath(curva([(14, 26), (44, 42), (76, 22)], False), trazo(8, TINTA)); c.drawPath(curva([(2, -88), (24, -96)], False), trazo(9, TINTA)); c.drawPath(curva([(66, -96), (92, -88)], False), trazo(9, TINTA)); c.restore()
        if maleta: c.drawPath(curva([(-226, 0), (-280, 40), (-290, 80)], False), trazo(16, (30, 80, 50))); caja(c, -350, 84, -230, 178, 14, degr((0, 84), (0, 178), [(210, 130, 80), (150, 80, 50)]), 7, TINTA); c.drawPath(curva([(-314, 84), (-306, 62), (-276, 62), (-268, 84)], False), trazo(8, TINTA))
    en(c, x, y, s, f)
BI = [('Yo me voy|pal arriendo.', 0), ('Yo, pal mercado.|Dos bolsas.', 1), ('Yo, pa’ una suscripción|que no usas.', 2)]
def quincena(c, t):
    if t < 2.0:
        fb(c, t, *COL[2]); papelitos(c, t, 40); en(c, 540, 1800, 1.5, lambda: persona(c, dict(respira=resp(t), boca='rie', ojo=0 if t > .4 else 1, feliz=1, ladea=6 * math.sin(t * 9), cab=(0, -10 * abs(math.sin(t * 9))), mano_i=(-200, -580, -20, 'puno'), mano_d=(200, -580, 20, 'puno')), 'el')); [en(c, 170 + i * 370, 850 + 30 * math.sin(t * 6 + i), .5, lambda: billete(c, 0, 0, 1, t, '', 0, 0), -12 + 12 * i) for i in (0, 2)]; alto(c, '¡LLEGÓ LA', 'QUINCENA!', y=350, t=t)
    elif t < 8.0:
        i = int((t - 2) / 2); v = t - 2 - i * 2; s = BI[i][0]; x = mez(-420, 610, sm(v, 0, .4)) + (900 * sm(v, 1.5, 2.0)); fb(c, t, *COL[(1, 3, 0)[i]]); caja(c, -100, 1470, 1300, 2300, 0, degr((0, 1470), (0, 1900), [(110, 110, 140), (60, 60, 90)]), 9, (30, 30, 50)); [c.drawRect(skia.Rect.MakeXYWH((k * 260 - t * 500) % 1560 - 240, 1640, 140, 20), rell(AMA)) for k in range(6)]
        billete(c, x, 1250, 1.5, t, '', 1, v < .45 or v > 1.45); globo(c, s, 560, 700, v - .4, 1.15, (640, 1030), 66); r = 3 - i - (v > 1.6); chip(c, f'Te quedan {r}' if r > 1 else 'Te queda 1' if r == 1 else 'Te quedan 0', 340, 9, tam=62, col=AMA)
    elif t < 9.7:
        v = t - 8.0; grande(c, degr((0, 0), (0, 1900), [(70, 60, 100), (30, 24, 54)])); p = radial((540, 1000), 620, [(255, 236, 180), (200, 150, 110), (0, 0, 0)], [90, 40, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p)
        en(c, 540, 1180, 1.7, lambda: (forma(c, curva([(-200, -60), (-150, -190), (150, -190), (200, -60)]), degr((0, -190), (0, -60), [(110, 60, 44), (70, 36, 34)]), 9, (40, 18, 20)), caja(c, -210, -70, 210, 110, 24, degr((0, -70), (0, 110), [(190, 116, 74), (130, 72, 52)]), 9, (50, 22, 24)), caja(c, 120, -20, 226, 50, 20, rell((160, 92, 60)), 7, (50, 22, 24)), elipse(c, 160, 15, 12, 12, AMA)))
        u = v * 1.1; x, y = 540 + 190 * math.sin(u * 4), 880 - 200 * u; en(c, x, y, 1.6, lambda: ([forma(c, curva([(0, 0), (l * 70 * abs(math.sin(t * 22)), -50), (l * 84 * abs(math.sin(t * 22)), 10), (l * 20, 26)]), rell((206, 190, 170)), 5, TINTA) for l in (-1, 1)], elipse(c, 0, 0, 10, 26, (120, 100, 90), 4, TINTA)), 14 * math.sin(u * 5)); lema(c, 'Quedó|una polilla.', v - .1, 440, 96)
    elif t < 12.1:
        v = t - 9.7; fb(c, t, *COL[0]); papelitos(c, t); e = back(v / .24, 1.6); en(c, 540, 930, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-122', 740, pr(v, .3, 1.1)), 1.5 * math.sin(t * 2)); flash(c, v, .2); alto(c, 'QUE ESTA QUINCENA', 'ALGO SE QUEDE', y=310, t=v, ta=74, tb=96)
    else: fb(c, t, *COL[0]); kit(c, t - 12.1, 'papa-hijo-cumple', ('B-CF-122', 'gato-velero'), precio=True)
# fn, duración, cierre, fotos y arte que carga, tramos de música (inicio, fin, estilo) y efectos (instante, cuál)
L = dict(
 trae=dict(fn=trae, c0=9.9, arte=('B-CF-060',), mus=[(0, 1.5, 'sigilo'), (1.7, 99, 'alegre')], fx=[(.35, 'resorte'), (1.15, 'resorte'), (1.55, 'bien'), (4.5, 'pop'), (7.1, 'pop'), (7.7, 'raya'), (8.5, 'raya')]),
 tres=dict(fn=tres, c0=10.3, pre=(arte_fam, fotos3), arte=('B-CF-122', 'B-CF-114'), mus=[(0, 3.4, 'sigilo'), (3.5, 6.8, 'alegre'), (7.7, 99, 'alegre')], fx=[(.05, 'foto'), (.34, 'foto'), (.68, 'foto'), (1.7, 'triste'), (3.8, 'pop'), (4.15, 'pop'), (4.5, 'pop'), (5.25, 'pop'), (6.9, 'sube'), (7.7, 'bien')]),
 escena=dict(fn=escena, c0=10.4, arte=('B-CF-110',), mus=[(0, 99, 'alegre')], fx=[(1.9, 'foto'), (4.0, 'foto'), (6.1, 'foto'), (8.2, 'bien')] + [(8.2 + i * .55, 'pop') for i in range(1, 4)]),
 pared=dict(fn=pared, c0=12.2, arte=('B-CF-114', 'B-CF-070'), mus=[(0, 8.5, 'sigilo'), (9.5, 99, 'alegre')], fx=[(2.05, 'pop'), (4.1, 'resorte'), (5.4, 'triste'), (6.45, 'pop'), (8.6, 'sube'), (9.4, 'golpe'), (9.6, 'bien')]),
 borrosa=dict(fn=borrosa, c0=10.4, pre=(arte_perro, foto_mala), arte=('B-CF-116', 'B-CF-060'), mus=[(0, 5.0, 'sigilo'), (5.3, 99, 'alegre')], fx=[(.05, 'foto'), (1.8, 'golpe'), (2.5, 'golpe'), (3.2, 'golpe'), (4.1, 'triste'), (5.3, 'sube'), (6.1, 'bien'), (8.2, 'pop')]),
 quincena=dict(fn=quincena, c0=12.1, arte=('B-CF-122',), mus=[(0, 7.9, 'alegre'), (9.7, 99, 'alegre')], fx=[(0, 'bien'), (2.4, 'pop'), (3.5, 'aire'), (4.4, 'pop'), (5.5, 'aire'), (6.4, 'pop'), (7.5, 'aire'), (8.05, 'triste'), (9.7, 'bien')]))
for g in L.values(): g.setdefault('dur', g['c0'] + CIE)
def cuadro_l(h, t):
    g = L[h]; s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s; [f() for f in g.get('pre', ())]; [carga(k) for k in g.get('arte', ())]
    with s as c: c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); g['fn'](c, t); c.restoreToCount(n); c.resetMatrix()
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _tl(a): return np.ascontiguousarray(cuadro_l(a[0], a[1] / FPS)).tobytes()
def _ml(a): return Image.fromarray(cuadro_l(*a)).resize((270, 480), Image.LANCZOS)
def banda_l(h, ruta):
    """Música por tramos (sigilo, alegre, tierno) y efectos con nombre; máster a −14 LUFS."""
    from banda_enero import SR, cuerda, marimba, piano, cuerdas, bajo, palma, golpe, resorte, soplo, brillo, metal, murga, redo, plato, obtur, fil, chasq
    from banda_lucas import hat, ladrido
    g = L[h]; D = g['dur']; n = int((D + 3) * SR); x = np.zeros((n, 2)); b = .25
    def pon(t, y, k=1, pan=0):
        a = int(max(0, t) * SR); y = y[:max(0, n - a)] * k
        if len(y): x[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4) * 1.41; x[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4) * 1.41
    AC = [(48, (60, 64, 67)), (57, (60, 64, 69)), (53, (60, 65, 69)), (55, (59, 62, 67))]; ME = [76, None, 79, 76, None, 74, 72, None, 76, 77, None, 76, 74, None, 72, None, 77, None, 81, 79, None, 77, 76, None, 74, 76, None, 74, 71, None, 72, None]; fin = D - .5; tr = g.get('tr', 0)
    for a, z, e in g['mus']:
        z = min(z, fin)
        if e == 'alegre':
            for i in range(int((z - a) / b)):
                t = a + i * b; r, ac = AC[(i // 8) % 4]
                if i % 8 in (0, 2, 3, 5, 6): [pon(t + j * .012, cuerda(m + tr, .4, .5), .26, .3) for j, m in enumerate(ac)]
                if i % 8 in (0, 3, 6): pon(t, bajo(r - 12 + tr, .35), .5)
                if i % 4 == 0: pon(t, murga(.6), .55)
                if i % 4 == 2: pon(t, palma(), .38, -.3)
                pon(t, hat(), .1, .2); pon(t + b / 2, redo(.2), .2, -.2)
                if ME[i % 32]: pon(t, marimba(ME[i % 32] + tr, .38), .34, -.15)
        if e == 'sigilo':
            for i in range(int((z - a) / .28)):
                m = (48, None, 55, None, 51, None, 54, 55)[i % 8]; t = a + i * .28
                if m: pon(t, cuerda(m + tr, .35, .35), .6, -.2); pon(t, bajo(m - 12 + tr, .2), .35)
                pon(t, chasq(), .16, .35) if i % 2 else None
                if i % 16 in (10, 11, 13): pon(t, marimba({10: 75, 11: 74, 13: 72}[i % 16] + tr, .3), .26, .3)
        if e == 'tierno':
            q = (z - a) / 8
            for i, (m, tri) in enumerate(((76, (48, 55, 64)), (74, None), (72, (45, 52, 60)), (71, None), (69, (41, 53, 57)), (72, None), (74, (43, 50, 59)), (79, None))):
                pon(a + i * q, piano(m + tr, 2.6, .6), .6, -.1)
                if tri: [pon(a + i * q + j * .05, piano(k + tr, 2.8, .4), .38) for j, k in enumerate(tri)]; [pon(a + i * q, cuerdas(k + 12 + tr, 2 * q + .4, .5), .12) for k in tri]
    def efe(t, k):
        if k == 'pop': pon(t, marimba(84, .3), .45); pon(t, soplo(.12), .3)
        elif k == 'foto': pon(t, obtur(), .7)
        elif k == 'golpe': pon(t, golpe(), 1.1)
        elif k == 'bien': pon(t, brillo(), .6); pon(t, plato(), .45)
        elif k == 'triste': [pon(t + j * .16, metal(m, .15 if j < 2 else .4, .4), .3) for j, m in enumerate((64, 63, 60))]
        elif k == 'resorte': pon(t, resorte(), .5)
        elif k == 'aire': pon(t, soplo(.3), .6)
        elif k == 'sube': [pon(t + i * .08, redo(.1 + .05 * i), .45) for i in range(9)]; pon(t, soplo(.7, 300, 6000), .5)
        elif k == 'raya': [pon(t + i * .14, fil(np.random.default_rng(i).standard_normal(int(.11 * SR)), 'band', [1800, 5200]) * np.hanning(int(.11 * SR)), .2) for i in range(5)]
        elif k == 'ladra': pon(t, ladrido(), .55)
        elif k == 'habla': [pon(t + i * .12, marimba(m, .16), .3) for i, m in enumerate((55, 58, 55, 60))]
        elif k == 'miau': f = np.concatenate([np.linspace(520, 820, int(.18 * SR)), np.linspace(820, 480, int(.34 * SR))]); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(j * ph) / j for j in (1, 2, 3, 4)) * np.hanning(len(f)); pon(t, fil(y, 'band', [500, 3200]), .35)
    [efe(*e) for e in g['fx']]; c0 = g['c0']; pon(c0, plato(), .5); [pon(c0 + .45 + i * .3, marimba(84 + 3 * i, .4), .5) for i in (0, 1)]; [pon(fin, metal(m + tr, .4, .7), .24) for m in AC[0][1]]; pon(fin, murga(.8), .6)
    x = np.stack([fil(x[:, k], 'high', 36) for k in (0, 1)], 1)[:round(D * SR)]; x = np.tanh(x * .9); x[-int(.08 * SR):] *= np.linspace(1, 0, int(.08 * SR))[:, None]; br = ruta.with_suffix('.bruto.wav')
    with wave.open(str(br), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / abs(x).max() * 31000).astype('<i2').tobytes())
    v = 0
    for k in range(3):
        s = subprocess.run(['ffmpeg', '-nostats', '-i', str(ruta if k else br), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; v += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(br), '-af', f'volume={v:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(ruta)], check=True)
def principal_l(prefijo='rapido_'):
    h = sys.argv[1]
    if h not in L: return Q.principal()
    if '--cuadros' in sys.argv:
        ts = [float(x) for x in sys.argv[3].split(',')]; im = Image.new('RGB', (270 * 8, 480 * ((len(ts) + 7) // 8)))
        with Pool(4) as q: [im.paste(a, (k % 8 * 270, k // 8 * 480)) for k, a in enumerate(q.imap(_ml, [(h, t) for t in ts]))]
        im.save(sys.argv[4]); return
    tmp = DIR / 'tramos'; tmp.mkdir(parents=True, exist_ok=True); m = tmp / f'r_{h}.wav'; banda_l(h, m); out = DIR / f'{prefijo}{h}.mp4'
    with Pool(4) as q:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m), *X264, '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
        for b in q.imap(_tl, [(h, i) for i in range(round(L[h]['dur'] * FPS))], chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); assert ff.wait() == 0
    print('ok', h)
if __name__ == '__main__': principal_l()

"""Las tres historias de San Valentín 2027: «celular», «fecha» y «distancia». Se animan con el elenco de siempre y suenan con con_voz.py.
Cada escena dura lo que dura su frase en la toma; pal() da el instante de una palabra para que el dibujo caiga justo encima."""
import elenco
import guiones_voz
from ganchos_fuertes import *
from corto_lucas import camara
from corto_cafe import blur
NOC = ((74, 92, 150), (44, 58, 108), (26, 34, 72), (12, 16, 40)); VIN = ((206, 84, 100), (152, 44, 66), (98, 22, 44), (52, 8, 24))
elenco.ESTILO['marido'] = dict(elenco.ESTILO['el'], ropa=NOC, barba=1); elenco.ESTILO['senora'] = dict(elenco.ESTILO['ella'], ropa=elenco.CREMA_S)
elenco.ESTILO['lejos'] = dict(elenco.ESTILO['el'], ropa=NOC); elenco.ESTILO['novia'] = dict(elenco.ESTILO['ella'], ropa=VIN)
QUIETO = dict(mano_i=(-96, -44), mano_d=(96, -44))
def toma(k): n = guiones_voz.licencia(k.split(':')[0]); return n[1][k.split(':')[1]] if n else dict(a=0, b=2, w=[['', 0]] * 30)
def pal(k, i): d = toma(k); return d['w'][i][1] - d['a'] + .06
def tiempos(E):
    """[(frase o segundos, …)] → instantes de cada escena"""
    S = [0]; [S.append(S[-1] + (x if not isinstance(x, str) else toma(x)['b'] - toma(x)['a'] + .28)) for x in E]; return S
def segs(E, S): return [(s, None if not isinstance(e, str) else e) for e, s in zip(E, S)]
def gota_sudor(c, x, y, t, n=3): [M.gota(c, x + (-190, 200, -150)[j], y + 120 * ((t * .9 + j * .37) % 1), 2.0) for j in range(n)]
def llueve(c, t, x0, x1, y0, y1, n=60, a=150):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    for i in range(n): x = x0 - 40 + (i * 97) % int(x1 - x0 + 90); y = y0 - 90 + (i * 151 + t * 1300) % (y1 - y0 + 120); c.drawLine(x, y, x - 14, y + 62, trazo(5, (206, 226, 255), a))
    c.restore()
def sombrilla(c, x, y, s, rot, rota=1):
    """rota=1: el viento la volteó"""
    def f():
        c.drawLine(0, 0, 0, -330, trazo(20, (60, 40, 50))); c.drawLine(0, 0, 0, -330, trazo(10, (214, 190, 170))); c.drawPath(curva([(0, 0), (2, 34), (34, 40), (44, 12)], False), trazo(20, (90, 40, 40)))
        if rota:
            forma(c, curva([(-250, -590), (-190, -420), (0, -318), (190, -420), (262, -560), (150, -486), (70, -560), (0, -470), (-90, -570), (-150, -486)]), degr((-250, -590), (250, -318), [(255, 120, 130), (222, 60, 92), (160, 30, 70)]), 8, (90, 10, 34))
            for a, b in ((-250, -590), (-90, -570), (70, -560), (262, -560)): c.drawPath(curva([(0, -326), (a * .6, b * .5 - 190), (a, b)], False), trazo(5, (250, 230, 226))); elipse(c, a, b, 9, 9, AMA, 4, (90, 10, 34))
            c.drawPath(curva([(262, -560), (330, -500), (300, -410)], False), trazo(6, (90, 10, 34)))
        else: forma(c, curva([(-260, -300), (-190, -440), (0, -510), (190, -440), (260, -300), (170, -330), (86, -300), (0, -330), (-86, -300), (-170, -330)]), degr((-250, 0), (250, 0), [(255, 120, 130), (222, 60, 92), (160, 30, 70)]), 8, (90, 10, 34))
    en(c, x, y, s, f, rot)
def arepa(c, x, y, s, rot=0):
    def f():
        o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(-96, -84, 96, 84))
        for a, b, q in ((-92, -66, 34), (-108, -20, 34), (-52, -98, 30)): m = skia.Path(); m.addCircle(a, b, q); o = skia.Op(o, m, skia.PathOp.kDifference_PathOp)
        forma(c, o, radial((-20, -20), 120, [(255, 236, 190), (236, 190, 116), (196, 138, 70)]), 7, (120, 70, 26)); [elipse(c, a, b, 13, 9, rell((170, 104, 50), 170)) for a, b in ((30, -30), (20, 24), (-20, 44), (60, 10))]
    en(c, x, y, s, f, rot)
# ------------------------------------------------------------------ 1. encontré a otra en su celular
def f_dormida(c, t=0):
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), [(120, 120, 190), (70, 66, 130)])); caja(c, 60, 250, 940, 980, 150, degr((0, 250), (0, 980), [(255, 252, 246), (206, 206, 232)]), 9, (110, 110, 160))
    en(c, 560, 1290, 1.5, lambda: persona(c, dict(QUIETO, ojo=0, boca='o', ladea=24, cab=(-26, 24)), 'ella')); M.gota(c, 385, 690, 3.0)
    forma(c, curva([(-80, 900), (200, 800), (560, 850), (900, 780), (1080, 860), (1080, 1200), (-80, 1200)]), degr((0, 780), (0, 1000), [(250, 190, 110), (210, 120, 70)]), 8, (90, 40, 20))
def f_mastica(c, t=0):
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), [(255, 222, 150), (240, 150, 100)])); [caja(c, x, 60, x + 150, 250, 10, rell((255, 246, 224)), 6, (190, 120, 80)) for x in (60, 230, 660, 830)]
    en(c, 500, 1330, 1.62, lambda: (persona(c, dict(boca='tiembla', ojo=1.12, ceja=14, mira=(.1, -.3), ladea=-5, mano_i=(-96, -44), mano_d=(150, -400, -20)), 'ella'), forma(c, curva([(-96, -560), (-142, -536), (-146, -496), (-112, -470), (-76, -484), (-66, -530)]), radial((-100, -520), 70, elenco.PM), 0), c.drawPath(curva([(-112, -562), (-146, -534), (-148, -498), (-118, -468), (-92, -462)], False), trazo(6, elenco.LH)), elipse(c, -104, -512, 24, 17, rell((244, 104, 98), 84))))
    arepa(c, 790, 640, 1.25, 12); [elipse(c, x, y, 9, 8, (255, 236, 190), 3, (120, 70, 26)) for x, y in ((430, 560), (560, 574), (398, 640), (600, 660), (486, 700))]
def f_sombrilla(c, t=0, gente=0):
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), [(96, 116, 160), (160, 176, 204)])); [caja(c, x, y, x + w, 1010, 6, rell(k), 6, (60, 70, 110)) for x, y, w, k in ((-20, 420, 240, (120, 136, 180)), (200, 520, 190, (136, 150, 190)), (640, 470, 200, (124, 140, 184)), (820, 380, 220, (112, 126, 172)))]
    en(c, 440, 1330, 1.36, lambda: persona(c, dict(boca='grita', habla=.8, ojo=1.1, ceja=4, ceja_inc=-22, ladea=-10, gira=(.5, -.2), mira=(.8, -.5), mano_i=(-210, -470, -20, 'abierta'), mano_d=(250, -400, 10)), 'ella')); sombrilla(c, 800, 800, .98, -6); llueve(c, t, 0, 1000, 0, 1000, 60, 190)
FO = dict(d=f_dormida, m=f_mastica, s=f_sombrilla)
def fo(k): return img('sv_' + k, FO[k], 1000, 1000)
def arte_sombrilla():
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1500), [(44, 50, 120), (104, 84, 170), (240, 150, 140)])); [caja(c, x, y, x + w, 1700, 8, rell(k), 7, (40, 34, 90)) for x, y, w, k in ((-20, 640, 330, (72, 66, 140)), (290, 800, 250, (90, 78, 156)), (1010, 740, 260, (84, 74, 150)), (1240, 580, 320, (70, 62, 136)))]
        for i in range(34): caja(c, 30 + (i * 173) % 1480, 860 + (i * 67) % 440, 62 + (i * 173) % 1480, 904 + (i * 67) % 440, 4, rell((255, 220, 130), 200), 0)
        for x in (150, 1390): c.drawLine(x, 1700, x, 640, trazo(26, (34, 28, 70))); elipse(c, x, 610, 60, 60, blur(rell((255, 236, 160)), 10)); elipse(c, x, 610, 190, 190, blur(rell((255, 226, 140), 70), 50))
        c.drawRect(skia.Rect.MakeLTRB(0, 1640, 1536, 1920), degr((0, 1640), (0, 1920), [(110, 90, 170), (60, 48, 120)])); [elipse(c, x, y, w, 20, rell((255, 220, 170), 90)) for x, y, w in ((300, 1760, 180), (900, 1830, 260), (1330, 1740, 130))]
        en(c, 520, 1990, 1.72, lambda: persona(c, dict(boca='rie', ojo=0, feliz=1, ceja=8, gira=(.4, 0), ladea=9, mano_i=(-96, -44), mano_d=(200, -470, 10)), 'el')); en(c, 1060, 1990, 1.66, lambda: persona(c, dict(boca='rie', ojo=0, feliz=1, ceja=10, gira=(-.4, 0), ladea=-10, mano_i=(-150, -500, 10), mano_d=(110, -260, -50)), 'ella'))
        sombrilla(c, 838, 1150, 1.75, 5); llueve(c, .37, 0, 1536, 0, 1920, 130, 120)
    return img('arte_sombrilla', f, 1536, 1920)
K.ARTE['arte_sombrilla'] = arte_sombrilla
CE = ['vj0', 'vj1', 'vj2', 'vj3', 'vj4', 'vj5', 'vsa:va0', 'vj6', 'vj7', 'vj8', 4.95]; _q = lambda k, q: k if ':' in k else f'{q}:{k}'
SC = tiempos([x if not isinstance(x, str) else _q(x, 'vsj') for x in CE])
def brillo_cel(c, y, a=120): p = radial((540, y), 900, [(150, 200, 255), (70, 100, 200), (0, 0, 0)], [a, a // 3, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p)
def revela(c, t, k, s, giro):
    """una foto que cae grande en pantalla"""
    drama(c, t, ((90, 70, 150), (50, 34, 100), (20, 12, 50))); u = back(pr(t, 0, .2), 1.5); en(c, 540, 980, (1.32 - .3 * u) * (1 + .05 * t), lambda: K.papel(c, fo(k), 800), giro); vineta(c, 110); titulo(c, s, t + .1, 350, 118, AMA); flash(c, t, .16)
def celular(c, t):
    i, v = i_de(SC, t)
    if i == 0:
        fondo(c, True); vineta(c, 170); en(c, 540, 1960, 1.95, lambda: persona(c, dict(respira=resp(t), boca='tiembla', ojo=1.08, pupila=.8, ceja=-4, ceja_inc=20, gira=(0, .35), mira=(.3 * math.sin(t * 5), .7), ladea=2 * math.sin(t * 2), mano_i=(-104, -210, 30), mano_d=(104, -210, -30)), 'ella')); brillo_cel(c, 1500, 130)
        en(c, 540, 1600, 1, lambda: (caja(c, -190, -110, 190, 400, 40, degr((-190, 0), (190, 0), [(70, 72, 96), (26, 26, 40)]), 9, (14, 14, 24)), elipse(c, -120, -50, 34, 34, (30, 34, 54), 7, (120, 126, 150)), elipse(c, -40, -50, 34, 34, (30, 34, 54), 7, (120, 126, 150))))
        gancho(c, 'ENCONTRÉ A OTRA', 'EN SU CELULAR', v, 400, 104, 122, .6 if v < .5 else 0)
    elif i == 1:
        drama(c, t, ((70, 60, 130), (40, 28, 84), (14, 8, 36))); z = 1.12 + .05 * v; n = pal('vsj:vj1', 5)
        def p():
            c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, 612), rell((24, 20, 44))); letra(c, 'No abrir', 0, -520, 54, BLA, 900)
            for j in range(15):
                u = back(pr(v, .1 + .05 * j, .3 + .05 * j), 1.4)
                if u <= .01: continue
                x, y = -200 + 200 * (j % 3), -370 + 200 * (j // 3); en(c, x, y, u, lambda: (recorta(c, -92, -92, 92, 92, 18), c.drawImageRect(img('som' + 'dms'[j % 3], lambda q, k='dms'[j % 3]: (q.drawImage(fo(k), 0, 0, SAM, skia.Paint(ImageFilter=skia.ImageFilters.Blur(34, 34))), q.drawRect(skia.Rect.MakeWH(1000, 1000), rell((30, 16, 60), 120))), 1000, 1000), skia.Rect.MakeLTRB(-92, -92, 92, 92), SAM), letra(c, '?', 0, 36, 100, BLA, 900), c.restore()))
        K.celular(c, 540, 1090, z, p, -3 + 2 * math.sin(t * 2)); vineta(c, 130); titulo(c, 'Tenía fotos de ella.|Escondidas.', v + .1, 280, 84) if v < n else titulo(c, '¡Un montón!', v - n, 300, 128, AMA)
    elif i == 2: revela(c, v, 'd', 'Dormida.', -5)
    elif i == 3: revela(c, v, 'm', 'Masticando.', 4)
    elif i == 4: revela(c, v, 's', '¿Peleando con|una sombrilla?', -3)
    elif i == 5:
        n = pal('vsj:vj5', 1); g = v > n; fb(c, t, *COL[0]) if g else drama(c, t, ((90, 70, 150), (50, 34, 100), (20, 12, 50)))
        en(c, 540, 1930, 1.9 + .2 * sm(v, n - .05, n + .1), lambda: persona(c, dict(respira=resp(t), boca='grita' if g else 'o', habla=.8, ojo=1.15, pupila=.7, ceja=18, ladea=3 * math.sin(t * 34) * g, mira=(0, 0), mano_i=(-190, -470, 20, 'abierta') if g else (-60, -300, 30), mano_d=(190, -470, -20, 'abierta') if g else (60, -300, -30)), 'ella')); flash(c, v - n, .16)
        titulo(c, 'Esperen…', v + .1, 360, 110) if not g else titulo(c, '¡Esa soy yo!', v - n + .08, 360, 134, AMA)
    elif i == 6:
        sala(c); en(c, 330, 1790, 1.5, lambda: persona(c, dict(respira=resp(t), boca='sonrie', habla=.6 * abs(math.sin(t * 10)) * (v < 2.4), ojo=.85, ceja=12, ceja_inc=-12, gira=(.4, .15), mira=(.7 if v % 1.4 > .5 else -.2, .3), ladea=-7, mano_i=(-96, -44), mano_d=(110, -480, 30)), 'el')); en(c, 810, 1840, 1.42, lambda: persona(c, dict(respira=resp(t + 1), boca='recta' if v < 1.7 else 'media', ojo=.6 if v < 1.7 else .85, ceja=-2 if v < 1.7 else 10, gira=(-.5, 0), mira=(-.85, 0), mano_i=(-50, -210, 40), mano_d=(50, -190, -40)), 'ella'))
        luz(c, False, t); vineta(c, 80); globo(c, 'Es que cuando posas,|no te pareces.', 480, 420, v, 9, (360, 800), 70)
    elif i in (7, 8):
        w = t - SC[7]; k = SC[8] - SC[7]; pedido(c, w, (.02, .45, k - .5, k), (fo('s'), retrato('el', dict(boca='sonrie', ladea=-4), [(236, 206, 160), (206, 160, 120)])), 'Con estas fotos, ¿me hacen uno?', '¡Claro! Así quedó', lambda q: cuadro_de(c, 'arte_sombrilla', 760, pr(q, .3, 1.1)), 1)
        titulo(c, 'Le mandó esas fotos|a CuadroFan', w + .1, 270, 76) if i == 7 else titulo(c, 'y nos hicieron|un cuadro ilustrado', v, 300, 86, AMA)
    elif i == 9:
        sala(c); n = pal('vsj:vj8', 1); en(c, 540, 790, 1, lambda: cuadro_de(c, 'arte_sombrilla', 440, pr(v, .3, 1.1))); en(c, 260, 2060, 1.3, lambda: persona(c, dict(respira=resp(t), boca='recta' if v < n else 'media', ojo=.55 if v < n else .8, ceja=-3 if v < n else 8, gira=(.45, -.2), mira=(.8, -.4), mano_i=(-60, -190, 30), mano_d=(60, -190, -30)), 'ella')); en(c, 830, 2050, 1.34, lambda: persona(c, dict(respira=resp(t + 1), boca='sonrie' if v < n else 'rie', ojo=1, ceja=12, ceja_inc=-10, gira=(-.5, 0), mira=(-.8, 0), mano_i=(-70, -230, 40), mano_d=(70, -230, -40)), 'el'))
        luz(c, False, t); vineta(c, 80); titulo(c, 'Bueno.', v + .1, 320, 110) if v < n else titulo(c, 'Con esa sí|se puede quedar.', v - n + .05, 300, 88, AMA)
    else: fb(c, t, *COL[0]); kit(c, v, 'picnic-monserrate', ('B-CF-121', 'B-CF-113'))
base('celular', celular, SC, 10, [(0, SC[5], 'sigilo'), (SC[5] + .3, SC[6], 'alegre'), (SC[6], SC[8] - .1, 'tierno'), (SC[8], SC[9] - .1, 'alegre'), (SC[10], 99, 'alegre')], [(0, 'golpe'), (.5, 'golpe'), (SC[1] + .1, 'pop'), (SC[2], 'foto'), (SC[3], 'foto'), (SC[4], 'foto'), (SC[5] + pal('vsj:vj5', 1), 'golpe'), (SC[6], 'resorte'), (SC[7] + .45, 'pop'), (SC[8] - .5, 'pop'), (SC[8], 'bien')], ('B-CF-121', 'B-CF-113'), (arte_sombrilla,))
# ------------------------------------------------------------------ 2. la fecha
CF = ['fl0', 'fl1', 'fl2', 'fsh:fh0', .55, 'fl4', 'fl3', 'fl5', 'fl6', 'fsh:fh1', 4.95]; SF = tiempos([x if not isinstance(x, str) else _q(x, 'fsl') for x in CF])
def esposa(c, t, m, x=540, y=1900, s=1.8): en(c, x, y, s, lambda: persona(c, dict(dict(respira=resp(t), ojo=parpadeo(t, 2.9, .7)), **m), 'senora'))
def esposo(c, t, m, x=540, y=1900, s=1.8): en(c, x, y, s, lambda: persona(c, dict(dict(respira=resp(t + 1)), **m), 'marido'))
def almanaque(c, x, y, s, n, rot=0): en(c, x, y, s, lambda: (caja(c, -300, -330, 300, 330, 34, rell((255, 252, 244)), 12, TINTA), caja(c, -300, -330, 300, -170, 34, degr((0, -330), (0, -170), [(255, 110, 110), (206, 40, 60)]), 12, TINTA), [c.drawLine(q, -370, q, -290, trazo(26, TINTA)) for q in (-170, 170)], letra(c, 'AÑO', 0, -222, 84, BLA, 900), letra(c, str(n), 0, 220, 330, TINTA, 900, maxw=520)), rot)
def dentro(c, cx, cy, z):
    """la cámara se mete en el cuadro: cx, cy en 0–1 del arte"""
    im = Q.CACHE['B-CF-012'] if 'B-CF-012' in Q.CACHE else CACHE['B-CF-012']; h = 1920 * z; w = im.width() * h / im.height(); x = min(0, max(1080 - w, 540 - cx * w)); y = min(0, max(1920 - h, 960 - cy * h)); c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w, h), SAM)
def fecha(c, t):
    i, v = i_de(SF, t)
    if i == 0:
        sala(c); luz(c, False, t); vineta(c, 110); esposo(c, t, dict(boca='tiembla', ojo=1.1, pupila=.75, ceja=10, ceja_inc=16, gira=(-.3, .1), mira=(.9 * math.sin(t * 5), 0), mano_i=(-60, -330, 40), mano_d=(60, -330, -40)), 800, 1700, 1.22); gota_sudor(c, 800, 960, t); esposa(c, t, dict(boca='recta', ojo=.62, ceja=-5, ceja_inc=10, mira=(0, 0), gira=(-.05, 0), mano_i=(-50, -210, 40), mano_d=(50, -190, -40)), 350, 1990, 1.72); gancho(c, 'MI ESPOSO NO SABE', 'QUÉ DÍA NOS CASAMOS', v, 390, 92, 86, .5 if v < .5 else 0)
    elif i == 1:
        a = pal('fsl:fl1', 2); n = min(12, 1 + int(12 * pr(v, 0, a - .1))); drama(c, t, ((255, 190, 120), (236, 100, 84), (110, 30, 84))); almanaque(c, 540, 1050, 1.18 + .16 * (back(pr(v, a, a + .2), 2) if v > a else 0), n, 2 * math.sin(n * 2.1)); titulo(c, 'Doce años.', v + .1, 380, 118) if v < a else titulo(c, 'Doce.', v - a + .05, 380, 160, AMA); vineta(c, 90)
    elif i in (2, 3):
        w = t - SF[2]; h = i == 3; sala(c); u = sm(w, .5, 1.25); esposo(c, t, dict(boca='rie', habla=(.3 + .6 * abs(math.sin(t * 11))) * h, ojo=1.05, ceja=12, ceja_inc=12, gira=(-.4, 0), mira=(-.7, 0), mano_i=(-120, -170, 40), mano_d=(120, -170, -40)), 780 + 700 * (1 - u), 1760 - 24 * abs(math.sin(w * 12)) * (1 - pr(w, 1.1, 1.3)), 1.42); en(c, 780 + 700 * (1 - u), 1660, 1.05, lambda: M.regalo(c)); gota_sudor(c, 780, 860, t) if h else None
        esposa(c, t, dict(boca='recta' if not h else 'o', ojo=.5 if not h else .9, ojo_i=.3 if not h else .9, ceja=-4 if not h else 8, ceja_inc=14 if not h else 0, gira=(.5, 0), mira=(.9, 0), mano_i=(-50, -210, 40), mano_d=(50, -190, -40)), 290, 1840, 1.42); luz(c, False, t); vineta(c, 80)
        titulo(c, 'Pero hoy llegó|con un regalo.', v + .1, 340, 92) if not h else (papelitos(c, t), globo(c, '¡Feliz aniversario,|mi amor!', 620, 420, v, 9, (760, 800), 74))
    elif i == 4: drama(c, t, ((255, 236, 190), (240, 160, 110), (110, 50, 110))); en(c, 540, 1350, 2.3 + .5 * v, lambda: M.regalo(c), 5 * math.sin(t * 34)); vineta(c, 130)
    elif i == 5:
        F = (retrato('marido', dict(boca='rie', ladea=-5), [(236, 206, 160), (206, 160, 120)]), retrato('senora', dict(boca='sonrie', ladea=5), [(190, 220, 240), (130, 160, 200)])); a = pal('fsl:fl4', 7); pedido(c, v, (.05, a + .1, 90, 99), F, 'Nos conocimos en un café. Llovía.', '', lambda q: None, 2); titulo(c, 'Le contó todo|a CuadroFan', v + .1, 270, 78) if v < a else titulo(c, 'y mandó una foto|de cada uno', v - a, 270, 78)
    elif i == 6:
        a, b = pal('fsl:fl3', 6), pal('fsl:fl3', 10); q = sm(v, a - .15, a + .55); r = sm(v, b - .2, b + .5)
        if v < a - .15: fb(c, t, *COL[2]); papelitos(c, t); e = back(v / .24, 1.6); en(c, 540, 1000, .7 + .3 * e, lambda: cuadro_de(c, 'B-CF-012', 780, pr(v, .3, 1.1)), 1.4 * math.sin(t * 2)); titulo(c, 'El café donde|nos conocimos.', v, 300, 90, AMA); flash(c, v, .2)
        else: dentro(c, .5 + .17 * r, .70 - .5 * r, 1.0 + .16 * q + .75 * r + .02 * v); llueve(c, t, 0, 1080, 0, 1920, 50, int(110 * r)); vineta(c, 120); titulo(c, 'Con las dos tazas…', v - a + .15, 340, 88) if v < b else titulo(c, 'y la lluvia.', v - b + .05, 340, 120, AMA)
    elif i == 7:
        sala(c); luz(c, False, t); vineta(c, 90); esposa(c, t, dict(boca='tiembla' if v < 1.2 else 'sonrie', llanto=1.0, lagrima=pr(v, .5, 1.4), ojo=.95, ceja=10, ceja_inc=18, gira=(0, .3), mira=(0, .7), ladea=4, mano_i=(-150, -170, 30), mano_d=(150, -170, -30)), 540, 1860, 1.75); en(c, 540, 1640, 1, lambda: cuadro_de(c, 'B-CF-012', 400, pr(v, .2, 1.0)), 1.5 * math.sin(t * 2)); titulo(c, 'Se acordó hasta|de que llovía.', v + .05, 330, 88)
    elif i in (8, 9):
        h = i == 9; sala(c); a = pal('fsh:fh1', 1); esposa(c, t, dict(boca='recta' if not h else 'media', ojo=.55, ceja=-3 if not h else 6, gira=(.4, 0), mira=(.85, 0) if v > .25 or h else (0, 0), habla=.6 * abs(math.sin(t * 10)) * (not h), mano_i=(-150, -170, 30), mano_d=(150, -170, -30)), 300, 1880, 1.42); en(c, 300, 1700, 1, lambda: cuadro_de(c, 'B-CF-012', 320, -1))
        esposo(c, t, dict(boca='o' if not h else ('tiembla' if v < a else 'rie'), habla=.8 * abs(math.sin(t * 11)) * (h and v > a), ojo=1.15 if not h else 1, pupila=.7 if not h else 1, ceja=18 if not h else 12, gira=(-.4, 0), mira=(-.8, 0) if not h or v > a else (.6, -.6), mano_i=QUIETO['mano_i'], mano_d=QUIETO['mano_d'] if not h or v < a else (190, -480, 10, 'abierta')), 805, 1790, 1.3); gota_sudor(c, 820, 860, t) if h and v < a else None
        luz(c, False, t); vineta(c, 80); titulo(c, 'El aniversario|es en marzo.', v + .1, 330, 96) if not h else (titulo(c, 'Entonces…', v, 330, 104) if v < a else titulo(c, '¡Voy adelantado!', v - a + .05, 340, 110, AMA))
    else: fb(c, t, *COL[0]); kit(c, v, 'picnic-monserrate', ('B-CF-012', 'boda-playa'))
base('fecha', fecha, SF, 10, [(0, SF[3], 'sigilo'), (SF[3], SF[4], 'alegre'), (SF[5], SF[6], 'alegre'), (SF[6], SF[8] - .1, 'tierno'), (SF[9] + pal('fsh:fh1', 1), 99, 'alegre')], [(0, 'golpe'), (.5, 'golpe')] + [(SF[1] + .12 * j, 'pop') for j in range(9)] + [(SF[1] + pal('fsl:fl1', 2), 'golpe'), (SF[2] + 1.2, 'resorte'), (SF[3], 'pop'), (SF[4], 'sube'), (SF[5] + .05, 'pop'), (SF[5] + pal('fsl:fl4', 7) + .1, 'pop'), (SF[6], 'bien'), (SF[8] + .9, 'triste'), (SF[9] + pal('fsh:fh1', 1), 'resorte')], ('B-CF-012',))
# ------------------------------------------------------------------ 3. a 460 kilómetros
CD = ['dk0', 'dk1', 'dk2', 'dsm:dm0', 'dk3', 'dk4', 'dk5', 'dsm:dm1', 4.95]; SD = tiempos([x if not isinstance(x, str) else _q(x, 'dsp') for x in CD])
def cuarto_n(c, t, lado, m, cob, brillo=1.0):
    """medio encuadre: un cuarto de noche, alguien bajo su cobija y la luz del televisor en la cara"""
    x0, x1 = (0, 540) if lado == 0 else (540, 1080); x = (x0 + x1) / 2; c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, 0, x1, 1920)); K_ = [(58, 66, 140), (30, 34, 86)] if lado == 0 else [(120, 56, 104), (62, 26, 70)]; c.drawRect(skia.Rect.MakeLTRB(x0, 0, x1, 1920), degr((0, 200), (0, 1700), K_))
    caja(c, x - 150, 560, x + 150, 800, 14, degr((0, 560), (0, 800), [(22, 26, 66), (60, 70, 140)]), 10, (24, 18, 50)); elipse(c, x + (60 if lado else -60), 640, 30, 30, (255, 250, 214)); caja(c, x - 330, 1250, x + 330, 2100, 60, degr((0, 1250), (0, 1700), [(120, 96, 190), (70, 52, 130)] if lado == 0 else [(214, 120, 120), (140, 60, 84)]), 9, (24, 18, 50))
    en(c, x, 1690, 1.12, lambda: persona(c, dict(dict(respira=resp(t + lado), **QUIETO), **m), 'novia' if lado else 'lejos'))
    forma(c, curva([(x - 340, 1500), (x - 150, 1430), (x + 40, 1470), (x + 180, 1420), (x + 340, 1500), (x + 340, 2200), (x - 340, 2200)]), degr((0, 1420), (0, 1900), cob), 8, (40, 20, 50)); f = .75 + .25 * math.sin(t * 9 + lado * 2) * math.sin(t * 5.3); p = radial((x, 1500), 620, [(170, 200, 255), (90, 120, 230), (0, 0, 0)], [int(90 * f * brillo), int(40 * f * brillo), 0]); p.setBlendMode(skia.BlendMode.kPlus); c.drawRect(skia.Rect.MakeLTRB(x0, 0, x1, 1920), p); c.restore()
AZ_ = [(90, 130, 220), (44, 66, 150)]; RO_ = [(250, 170, 130), (206, 90, 100)]
def par(c, t, a, b): cuarto_n(c, t, 0, a, AZ_); cuarto_n(c, t, 1, b, RO_); c.drawLine(540, -20, 540, 1940, trazo(26, TINTA)); c.drawLine(540, -20, 540, 1940, trazo(10, AMA))
def reloj_(c, x, s, col): caja(c, x - 160, 1560, x + 160, 1660, 50, rell((20, 14, 40)), 8, col); letra(c, s, x, 1632, 62, col, 900)
def asesino(c, t): drama(c, t, ((150, 20, 50), (60, 6, 34), (12, 0, 14))); en(c, 540, 1900, 1.95, lambda: persona(c, dict(respira=resp(t), boca='media', ojo=.55, ceja=-12, ceja_inc=22, gira=(.2, .1), mira=(.8 * math.sin(t * 5), 0), mano_i=(-70, -300, 30), mano_d=(70, -300, -30)), 'abuelo')); vineta(c, 190); [c.drawRect(skia.Rect.MakeXYWH(-20, y, 1120, 4), rell((0, 0, 0), 60)) for y in range(0, 1920, 14)]
def distancia(c, t):
    i, v = i_de(SD, t); ve = dict(ojo=parpadeo(t, 2.6, .4), gira=(0, .1), mira=(0, .2), boca='sonrie')
    if i == 0:
        par(c, t, dict(ve, gira=(.25, .1), mira=(.4, .1)), dict(ve, gira=(-.25, .1), mira=(-.4, .1), ojo=parpadeo(t, 3.1, 1.2))); vineta(c, 90); gancho(c, 'VEMOS PELIS JUNTOS', 'A 460 KILÓMETROS', v, 380, 86, 104, .5 if v < .5 else 0)
        u = sm(v, 2.1, 3.0); c.drawPath(curva([(270, 860), (540, 770), (810, 860)], False), trazo(12, AMA, int(255 * min(1, u * 2)))) if u > 0 else None; en(c, 540, 790, back(pr(v, 2.2, 2.45), 1.7) or .01, lambda: (caja(c, -150, -52, 150, 52, 52, rell(AMA), 8, TINTA), letra(c, '460 km', 0, 20, 58, TINTA, 900)))
    elif i == 1:
        ts = [pal('dsp:dk1', j) for j in range(4)]; n = max([j for j in range(4) if v >= ts[j] - .04] or [0]); w = v - ts[n]; l = n == 3; a = dict(ve, boca='rie' if l else 'o', ceja=10, mano_d=(150, -380, -20) if not l else (150, -480, 0, 'puno')); b = dict(a, mano_i=(-150, -380, 20) if not l else (-150, -480, 0, 'puno'), mano_d=(96, -44)); par(c, t, a, b); vineta(c, 90)
        if l: en(c, 540, 480, back(pr(w, -.04, .18), 1.9) or .01, lambda: (elipse(c, 0, 0, 190, 190, AMA, 14, TINTA), forma(c, _tri(), rell(TINTA), 0))); flash(c, w, .14)
        else: en(c, 540, 480, 1 + .5 * max(0, 1 - w / .2), lambda: letra(c, '321'[n], 0, 130, 400, AMA, 900, (TINTA, 50)))
    elif i == 2:
        r = v > .9; par(c, t, dict(ve, boca='recta', ojo=.7, ceja=-3, mira=(0, .2)), dict(ve, boca='rie', ojo=0 if r else 1, feliz=1, ceja=12, ladea=5 * math.sin(t * 9) * r)); reloj_(c, 270, f'00:{10 + int(v):02d}', (150, 200, 255)); reloj_(c, 810, f'00:{14 + int(v):02d}', AMA); vineta(c, 90); titulo(c, 'Siempre voy|4 segundos atrás.', v + .1, 330, 88); globo(c, '¡Ja, ja!', 810, 700, v - .9, 9, (810, 830), 64)
    elif i == 3:
        a = pal('dsm:dm0', 1); b = pal('dsm:dm0', 5) + .1
        if a <= v < b: asesino(c, t); titulo(c, '¡El asesino era|el abuelo!', v - a + .06, 340, 100, AMA); flash(c, v - a, .14)
        else: g = v < a; par(c, t, dict(ve, boca='recta', ojo=.95 if g else .5, gira=(.4, 0) if not g else (0, .1), mira=(.8, 0) if not g else (0, .2), ceja=0 if g else -6), dict(boca='grita', habla=.9, ojo=1.15, pupila=.7, ceja=18, ladea=3 * math.sin(t * 34), mira=(0, .1), mano_i=(-168, -400, -16, 'abierta'), mano_d=(168, -400, 16, 'abierta'))); vineta(c, 90); titulo(c, '¡NO!', v + .06, 400, 210, AMA) if g else titulo(c, '¡El asesino era|el abuelo!', 1, 340, 100, AMA)
    elif i == 4: cuarto_n(c, t, 0, {}, AZ_); c.save(); camara(c, 270, 1090, 2.0); cuarto_n(c, t, 0, dict(boca='recta', ojo=.5, ceja=-4, ceja_inc=6, mira=(0, 0)), AZ_, .8); c.restore(); vineta(c, 130); titulo(c, 'Y ella me cuenta|el final.', v + .1, 340, 96)
    elif i in (5, 6):
        k = SD[6] - SD[5]; a = pal('dsp:dk4', 8); w = t - SD[5]; F = (retrato('novia', dict(boca='rie', ladea=5), [(255, 214, 170), (240, 150, 130)]), retrato('lejos', dict(boca='sonrie', ladea=-4), [(190, 220, 240), (130, 160, 200)]))
        pedido(c, w, (.05, .75, k - .5, k), F, 'Ella vive lejos. ¿Nos juntan?', '¡Claro! Así quedaron', lambda q: cuadro_de(c, 'B-CF-024', 780, pr(q, .3, 1.1)), 3); titulo(c, 'Le mandé a CuadroFan|una foto de ella', w + .1, 270, 74) if w < pal('dsp:dk4', 11) else titulo(c, 'y una mía', w - pal('dsp:dk4', 11), 270, 96) if i == 5 else titulo(c, 'y nos hicieron un cuadro|en el mismo sofá', v, 290, 74, AMA)
    elif i == 7:
        a = pal('dsm:dm1', 5); r = v > a; m = dict(boca='rie' if r else 'sonrie', ojo=0 if r else 1, feliz=1, ceja=10, ladea=5 * math.sin(t * 8) * r)
        par(c, t, dict(ve, **{**m, 'gira': (.25, .1), 'mira': (.4, .1)}), dict(ve, **{**m, 'habla': .7 * abs(math.sin(t * 10)) * (v < 2.2), 'gira': (-.25, .1), 'mira': (-.4, .1)})); [en(c, x, 1580, 1, lambda: cuadro_de(c, 'B-CF-024', 300, pr(v, .2, 1.0)), g) for x, g in ((270, -3), (810, 3))]; vineta(c, 80); titulo(c, 'Ahí sí vamos en|el mismo segundo.', v + .1, 330, 90, AMA); [T.corazon(c, 540 + 330 * math.sin(j * 2.1 + t * .6), 1000 - 420 * ((t * .5 + j / 6) % 1), 74) for j in range(6)] if r else None
    else: fb(c, t, *COL[3]); kit(c, v, 'picnic-monserrate', ('B-CF-024', 'B-CF-054'))
def _tri(): q = skia.Path(); q.moveTo(-62, -100); q.lineTo(112, 0); q.lineTo(-62, 100); q.close(); return q
import titere as T
base('distancia', distancia, SD, 8, [(0, SD[1], 'alegre'), (SD[1] + pal('dsp:dk1', 3), SD[2], 'alegre'), (SD[2], SD[3], 'sigilo'), (SD[4], SD[5], 'sigilo'), (SD[5], SD[6] - .1, 'tierno'), (SD[6], SD[7], 'alegre'), (SD[7], SD[8] - .1, 'tierno'), (SD[8], 99, 'alegre')], [(0, 'golpe'), (.5, 'golpe'), (2.3, 'pop')] + [(SD[1] + pal('dsp:dk1', j), 'pop') for j in range(3)] + [(SD[1] + pal('dsp:dk1', 3), 'bien'), (SD[3], 'golpe'), (SD[3] + pal('dsm:dm0', 1), 'golpe'), (SD[4], 'triste'), (SD[5] + .05, 'pop'), (SD[5] + .75, 'pop'), (SD[6] - .5, 'pop'), (SD[6], 'bien'), (SD[7] + pal('dsm:dm1', 5), 'pop')], ('B-CF-024', 'B-CF-054'))
_k = lambda E, k: E[:-1] + [k]
SEGS = dict(celular=('vsj', segs(_k(CE, 'julieta:kit'), SC)), fecha=('fsl', segs(_k(CF, 'lina:kit'), SF)), distancia=('dsp', segs(_k(CD, 'parce:kit'), SD)))

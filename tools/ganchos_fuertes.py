"""Cuatro historias que arrancan con un gancho de tres segundos: la suegra, la otra, el clásico y el aniversario.
Uso: python3 tools/con_voz.py suegra|otra|clasico|aniversario   ->   videos/salida/enero/voz_NOMBRE.mp4"""
import historias_mudas as HM
from historias_mudas import *
ESTILO = elenco.ESTILO
ESTILO['suegra'] = dict(pelo='mono', cab=((150, 84, 74), (104, 48, 50), (64, 26, 36), (34, 12, 20)), ropa=((240, 120, 170), (204, 64, 126), (140, 34, 92), (70, 12, 48)), gafas=1, arrugas=1, mujer=1, cejas=(80, 36, 38))
ESTILO['ella_c'] = dict(ESTILO['ella'], corta=1); ESTILO['el_c'] = dict(ESTILO['el'], corta=1)
AZU = dict(ropa=((96, 150, 255), (40, 88, 220), (22, 50, 150), (12, 24, 86)), cuello=BLA); VER = dict(ropa=((255, 255, 255), (240, 246, 240), (196, 214, 200), (10, 60, 36)), cuello=(30, 140, 76), franja=(34, 150, 82)); ROJ_C = dict(ropa=((255, 104, 96), (222, 42, 48), (150, 20, 38), (84, 8, 24)), cuello=BLA)
def gancho(c, a, b, t, y=400, ta=120, tb=150, tiembla=0):      # letra enorme desde el primer fotograma
    d = 5 * math.sin(t * 40) * tiembla; en(c, 540 + d, y, 1 + .05 * res(t, 14, 5), lambda: (letra(c, a, 0, 0, ta, BLA, 900, (TINTA, 38), 1000), letra(c, b, 0, tb * 1.08, tb, AMA, 900, (TINTA, 42), 1000)), -2)
def sala(c): fondo(c); tabla(c, 1700, (206, 150, 120), (140, 90, 84))
def drama(c, t, col=((190, 30, 50), (90, 10, 40), (20, 4, 24))): grande(c, radial((540, 900), 1400, list(col))); rayos(c, 540, 900, t)
def i_de(S, t): i = max(k for k, a in enumerate(S[:-1]) if t >= a); return i, t - S[i]
def base(nombre, fn, S, c0, mus, fx, arte=(), pre=()): M.L[nombre] = dict(fn=fn, dur=S[-1], c0=S[c0], arte=arte, pre=pre, tr=0, mus=mus, fx=fx)
def martillo(c, x, y, s, rot): en(c, x, y, s, lambda: (caja(c, -16, -20, 16, 210, 12, degr((-16, 0), (16, 0), [(226, 160, 96), (160, 98, 54)]), 7, (80, 40, 20)), caja(c, -84, -74, 70, -10, 14, degr((0, -74), (0, -10), [(190, 196, 214), (110, 116, 140)]), 8, (40, 42, 60))), rot)
def recorta(c, x0, y0, x1, y1, r): c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r), True)
def pedido(c, t, T, fotos, pide, listo, arte, col=1):
    """así se pide: chat con CuadroFan. T = (mensaje, fotos, respuesta, cuadro)"""
    fb(c, t, *COL[col]); z = 1.04 + .03 * sm(t, 0, 3); a, b, d, k = T
    def bur(y, h, w, mio, f, v):
        e = back(pr(v, 0, .2), 1.6)
        if e <= .01: return
        x0, x1 = (278 - w, 278) if mio else (-278, w - 278); en(c, (x1 if mio else x0), y + h, e, lambda: (caja(c, -w if mio else 0, -h, 0 if mio else w, 0, 26, rell((214, 250, 200) if mio else BLA), 4, (150, 190, 160)), f((-w if mio else 0), -h)))
    def p():
        c.drawRect(skia.Rect.MakeLTRB(-310, -620, 310, 620), rell((238, 230, 218))); c.drawRect(skia.Rect.MakeLTRB(-310, -620, 310, -470), rell((14, 128, 104))); sello_marca(c, -232, -540, 46); f = fte(42, 800); c.drawString('CuadroFan', -168, -540, f, rell(BLA)); f2 = fte(26, 600); c.drawString('en línea', -168, -502, f2, rell((206, 240, 226)))
        n = len(fotos); lado = 250 if n > 1 else 360; w = n * lado + (n + 1) * 14
        bur(-444, 104, 548, 1, lambda x, y: letra(c, pide, x + 274, y + 66, 42, TINTA, 800, maxw=512), t - a)
        bur(-320, lado + 28, w, 1, lambda x, y: [(recorta(c, x + 14 + i * (lado + 14), y + 14, x + 14 + i * (lado + 14) + lado, y + 14 + lado, 16), c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.width()), skia.Rect.MakeXYWH(x + 14 + i * (lado + 14), y + 14, lado, lado), SAM, skia.Paint(), skia.Canvas.kFast_SrcRectConstraint), c.restore()) for i, im in enumerate(fotos)], t - b)
        y2 = -320 + lado + 46; q = .56 if n > 1 else .44; bur(y2, 96 + int(960 * q), 470, 0, lambda x, y: (letra(c, listo, x + 235, y + 62, 40, TINTA, 800, maxw=436), en(c, x + 235, y + 84 + 470 * q, q, lambda: arte(9))), t - d)
    if t < k: celular(c, 540, 1010, z * .98, p, 1.2 * math.sin(t * 2))
    else: v = t - k; papelitos(c, t); e = back(v / .24, 1.6); en(c, 540, 960, .7 + .3 * e, lambda: arte(v), 1.5 * math.sin(t * 2)); flash(c, v, .2)
def retrato(q, m, cols, extra=None):
    def f(c): c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), cols)); extra(c) if extra else en(c, 500, 1240, 1.45, lambda: persona(c, dict(dict(mano_i=(-96, -44), mano_d=(96, -44)), **m), q))
    return img('rt_' + q + str(cols[0][0]), f, 1000, 1000)
# ------------------------------------------------------------------ la suegra
def vivo(c, x, y, an, rot=0, hab=0, mira=(0, 0), t=0, **k):
    """la suegra dentro de su cuadro, y todavía opina"""
    al = an * 1.25; b = an * .07
    def f():
        caja(c, -an / 2 + 10, -al / 2 + 18, an / 2 + 14, al / 2 + 22, 8, rell((0, 0, 0), 70), 0); caja(c, -an / 2, -al / 2, an / 2, al / 2, 6, rell((252, 250, 246)), 7, (150, 130, 126)); q = skia.Path(); q.addRect(skia.Rect.MakeLTRB(-an / 2 + b, -al / 2 + b, an / 2 - b, al / 2 - b)); c.save(); c.clipPath(q, True); c.drawPath(q, degr((0, -al / 2), (0, al / 2), [(255, 214, 140), (250, 150, 130), (200, 90, 140)])); [c.drawCircle(((i * 97) % 100 - 50) / 50 * an * .5, -al * .4 + (i * 61) % 70 / 70 * al * .5, an * .03, rell(BLA, 70)) for i in range(12)]
        s = an / 520; en(c, 0, al * .60, s, lambda: persona(c, {**dict(respira=resp(t), mira=mira, boca='recta' if not hab else 'media', habla=hab, ojo=parpadeo(t, 2.6, .9), mano_i=(-96, -44), mano_d=(96, -44)), **k}, 'suegra')); c.restore(); c.drawPath(q, trazo(5, (170, 150, 150)))
        c.save(); c.clipPath(q, True); c.drawPath(curva([(-an * .5, -al * .1), (-an * .1, -al * .5), (an * .02, -al * .5), (-an * .5, al * .06)]), rell(BLA, 46)); c.restore()
    en(c, x, y, 1, f, rot)
SU = [0, 2.0, 3.9, 8.1, 11.0, 12.5, 14.3, 15.7, 17.7, 22.1]
def suegra(c, t):
    i, v = i_de(SU, t); h = abs(math.sin(t * 12))
    if i == 0:
        drama(c, t); g = 1 if v % .55 < .12 else 0; en(c, 540, 1800, 1.75, lambda: persona(c, dict(respira=resp(t), boca='sonrie', ojo=.78, ceja=-6, ceja_inc=14, mira=(0, 0), ladea=-3 + 2 * math.sin(t * 3), mano_i=(-96, -44), mano_d=(236, -560, 10, 'puno')), 'el')); martillo(c, 950, 830 + 20 * abs(math.sin(t * 6)), 1.35, 24 - 30 * abs(math.sin(t * 6)))
        gancho(c, 'COLGUÉ', 'A MI SUEGRA', v, 400, 150, 138, g); vineta(c, 150)
    elif i == 1:
        sala(c); en(c, 560, 1760, 1.6, lambda: persona(c, dict(respira=resp(t), boca='grita' if v > .3 else 'o', ladea=8 * math.sin(t * 9), gira=(-.5, 0), mira=(-.7, 0), ceja=10, ceja_inc=16, mano_i=(-150, -560 + 20 * math.sin(t * 15), -10, 'abierta'), mano_d=(170, -540 - 20 * math.sin(t * 15), 10, 'abierta')), 'suegra')); vineta(c, 90)
        [c.drawRect(skia.Rect.MakeLTRB(*q), rell(BLA)) for l in (-1, 1) for m in (-1, 1) for q in ((min(540 + l * 440, 540 + l * 340), 960 + m * 560 - 7, max(540 + l * 440, 540 + l * 340), 960 + m * 560 + 7), (540 + l * 440 - 7, min(960 + m * 560, 960 + m * 460), 540 + l * 440 + 7, max(960 + m * 560, 960 + m * 460)))]; flash(c, v - .9, .2); titulo(c, 'Al principio|no se dejaba.', v, 330, 92)
    elif i == 2: pedido(c, v, (.05, .7, 1.7, 2.3), (retrato('suegra', dict(boca='recta', ojo=.9, ceja=6, ceja_inc=12, ladea=4), [(170, 210, 236), (110, 150, 190)]),), 'Hola, este es el encargo', '¡Qué señora! Así quedó', lambda w: vivo(c, 0, 0, 700, 0, 0, (0, 0), t, boca='rie', ceja=8, ladea=-5), 1); titulo(c, 'Mandé su foto|a CuadroFan', v, 270, 74) if v < 2.3 else titulo(c, 'y me hicieron|su cuadro ilustrado', v - 2.3, 300, 84, AMA)
    elif i == 3:
        sala(c); e = sm(v, 1.5, 2.3); vivo(c, 540, 960 - 90 * e, 620, -13 * (1 - e) + 2 * res(v - 2.3, 12, 4), h if v < 2.4 else 0, (0, -.5), t, ceja=6, ceja_inc=14 * (1 - e)); en(c, 960, 2050, 1.3, lambda: persona(c, dict(respira=resp(t), boca='tiembla', gira=(-.5, -.5), mira=(-.6, -.8), mano_i=(-230, -640 - 60 * e, -20, 'abierta'), mano_d=(96, -44)), 'el')); luz(c, False, t); globo(c, '¡Más arriba, mijo!|¡Eso está torcido!', 540, 370, v, 9, (540, 560), 62)
    elif i == 4: fb(c, t, (255, 226, 130), (244, 140, 100), (130, 40, 110)); papelitos(c, t); vivo(c, 540, 960, 680, 1.5 * math.sin(t * 2), 0, (0, 0), t, boca='rie', ceja=8, ladea=-5); titulo(c, 'Quedó divina.', v, 350, 110, AMA); flash(c, v, .2)
    elif i in (5, 6, 7):
        w = t - SU[5]; sala(c); ha = h if i > 5 and v < (1.0 if i == 6 else 1.7) else 0; vivo(c, 700, 800, 520, 1.2 * math.sin(t), ha, (.1, .9), t, ceja=6, ceja_inc=12 * (i == 7)); m = dict(boca='recta', gira=(0, .3), mira=(0, .5)) if i == 5 else dict(boca='tiembla', gira=(0, -.2), mira=(.1, -.95), ojo=1.05, ceja=10) if i == 6 else dict(boca='recta', gira=(0, 0), mira=(0, 0), ojo=.5, ceja=-4)
        en(c, 300, 1850, 1.25, lambda: persona(c, dict(respira=resp(t), mano_i=(-140, -190, 30), mano_d=(150, -200 - 30 * abs(math.sin(t * 5)) * (i == 5), -30), **m), 'el')); tabla(c, 1620, (206, 150, 120), (140, 90, 84)); elipse(c, 300, 1660, 200, 44, (250, 248, 244), 8, (120, 100, 110)); elipse(c, 300, 1646, 124, 29, (240, 190, 90), 6, (150, 90, 30)); luz(c, False, t); vineta(c, 90)
        if i == 5: titulo(c, 'Lo malo es que|todavía opina.', v, 310, 84)
        elif i == 6: globo(c, '¿Ya almorzó?', 540, 330, v, 9, (690, 560), 76)
        else: globo(c, 'Esa mesa no va ahí.', 540, 330, v, 9, (690, 560), 70)
    else: fb(c, t, *COL[0]); kit(c, v, 'B-CF-122', ('papa-hijo-cumple', 'picnic-monserrate'), hojas='papa-hijo-cumple')
base('suegra', suegra, SU, 8, [(0, 3.7, 'sigilo'), (3.9, 7.9, 'alegre'), (8.1, 10.8, 'sigilo'), (11.0, 12.4, 'alegre'), (12.5, 17.5, 'sigilo'), (17.7, 99, 'alegre')], [(0, 'golpe'), (.55, 'golpe'), (1.1, 'golpe'), (2.9, 'foto'), (3.95, 'pop'), (4.6, 'pop'), (5.6, 'pop'), (6.2, 'bien'), (8.1, 'resorte'), (11.0, 'bien'), (12.5, 'triste'), (14.3, 'resorte'), (15.7, 'golpe')], ('B-CF-122',))
# ------------------------------------------------------------------ la otra
def lazo(c, e): K.en_cabeza(c, e, lambda d: en(c, 40, -92, .8, lambda: ([forma(c, curva([(0, 0), (l * 70, -44), (l * 80, 30)]), rell((255, 120, 170)), 6, (130, 20, 70)) for l in (-1, 1)], elipse(c, 0, 0, 18, 18, (230, 70, 130), 6, (130, 20, 70)))))
def noche_cama(c, t, z, luna_=0, cx=540, cy=1150):
    c.save(); camara(c, cx, cy, z); fondo(c, True); r = resp(t * .55); en(c, 330, 1640, 1.3, lambda: persona(c, dict(respira=r, ojo=0, boca='sonrie', ladea=12, cab=(20, 10 + r), mano_i=(-60, -120, 60), mano_d=(150, -200, 60)), 'el'))
    m = dict(respira=resp(t), ojo=0, ladea=-14, gira=(-.4, 0), oreja=-6); en(c, 740, 1600 - 60 * luna_, 1.55, lambda: (teckel(c, m), lazo(c, m))) if luna_ else forma(c, curva([(500, 1500), (560, 1180 + r), (740, 1100 + 2 * r), (930, 1190 + r), (990, 1500)]), degr((0, 1080), (0, 1500), [(250, 190, 110), (220, 130, 74)]), 8, (90, 40, 20))
    forma(c, curva([(-160, 1500), (150, 1400 + r), (560, 1452), (900, 1392 + r), (1260, 1500), (1280, 2300), (-200, 2300)]), degr((0, 1380), (0, 1900), [(250, 190, 110), (210, 120, 70)]), 8, (90, 40, 20)); c.restore()
def linterna(c, x, y, r): grande(c, radial((x, y), r * 1.5, [(10, 6, 30), (10, 6, 30), (6, 2, 20)], [0, 90, 238]))
def arte_luna():
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1700), [(70, 60, 170), (150, 90, 190), (255, 170, 150)])); elipse(c, 1180, 380, 170, 170, blur(rell((255, 250, 214)), 14)); [c.drawCircle((i * 211) % 1536, (i * 137) % 900, 5 + i % 4, rell(BLA, 200)) for i in range(50)]; c.drawPath(curva([(-80, 1300), (400, 1120), (900, 1260), (1620, 1090), (1620, 2000), (-80, 2000)]), rell((90, 60, 150)))
        m = dict(ladea=-14, gira=(-.4, -.1), oreja=-6, cab=(-30, 6)); en(c, 560, 1990, 2.0, lambda: persona(c, dict(boca='rie', ojo=0, feliz=1, gira=(.35, 0), ladea=9, cab=(26, 0), mano_i=(-96, -44), mano_d=(250, -230, 70)), 'el')); en(c, 1090, 1960, 2.35, lambda: (teckel(c, m), ojitos(c, m, .4, 0), lazo(c, m)))
    return img('arte_luna', f, 1536, 1920)
K.ARTE['arte_luna'] = arte_luna
OT = [0, 2.0, 4.0, 5.4, 7.3, 9.3, 15.9, 18.1, 22.5]
def otra(c, t):
    i, v = i_de(OT, t)
    if i == 0: noche_cama(c, t, 1.05 + .08 * v); linterna(c, 560 + 60 * math.sin(t * 3), 1180, 620); gancho(c, 'MI ESPOSO DUERME', 'CON OTRA', v, 400, 98, 170, .5 if v < .5 else 0)
    elif i == 1: noche_cama(c, t, 1.3 + .1 * v, 0, 600, 1300); linterna(c, 620, 1000, 640); titulo(c, 'Anoche los encontré|abrazados.', v, 370, 84); [letra(c, 'z', 330 + 50 * w, 760 - 200 * w, 50 + 50 * w, BLA, 900, (TINTA, 10)) for w in (((t * .5 + j / 3) % 1) for j in range(3))]
    elif i == 2: drama(c, t); en(c, 540, 1900, 2.05, lambda: persona(c, dict(respira=resp(t), boca='grita', habla=.7, ojo=1.08, ceja=-10, ceja_inc=26, ladea=2 * math.sin(t * 38), mira=(0, 0), mano_i=(-210, -330, -10, 'puno'), mano_d=(210, -330, 10, 'puno')), 'lectora')); titulo(c, '¡Y con mi cobija!', v + .1, 360, 108, AMA); vineta(c, 140)
    elif i == 3:
        noche_cama(c, t, 1.12 + .04 * v, 1, 600, 1150); titulo(c, 'Se llama Luna.', v + .1, 350, 108, AMA); flash(c, v, .3)
        if v > 1.0: titulo(c, 'Ronca.', v - 1.0, 1620, 96); [letra(c, 'Z', 760 + 60 * w, 900 - 260 * w, 60 + 70 * w, BLA, 900, (TINTA, 12)) for w in (((t * .8 + j / 3) % 1) for j in range(3))]
    elif i == 4:
        sala(c); m = dict(respira=resp(t), gira=(-.4, 0), mira=(-.7, -.2), cola=20 * math.sin(t * 13)); en(c, 300, 1640, 1.28, lambda: persona(c, dict(respira=resp(t), boca='sonrie', ojo=.9, gira=(.6, .1), mira=(.85, .1), ladea=8, ceja=12, mano_i=(-96, -44), mano_d=(170, -300, 40)), 'el')); en(c, 690, 1640, 1.5, lambda: (teckel(c, m), ojitos(c, m, .5, t), lazo(c, m)))
        en(c, 960, 2020, 1.25, lambda: persona(c, dict(respira=resp(t), boca='recta', ojo=.45, gira=(-.5, 0), mira=(-.8, -.1), ceja=-4, ceja_inc=8, mano_i=(-60, -190, 30), mano_d=(60, -190, -30)), 'lectora')); luz(c, False, t); vineta(c, 90); titulo(c, 'A mí nunca me|ha mirado así.', v, 340, 88)
    elif i == 5:
        def luna_f(c): m = dict(ladea=8, boca=.5, oreja=6); en(c, 500, 1180, 1.75, lambda: (teckel(c, m), lazo(c, m)))
        pedido(c, v, (.1, 2.0, 3.3, 3.9), (retrato('el', dict(boca='sonrie', ladea=-4), [(236, 206, 160), (206, 160, 120)]), retrato('luna', {}, [(190, 226, 170), (120, 176, 130)], luna_f)), 'Hola, quiero un cuadro de los dos', '¡Qué par! Así quedó', lambda w: cuadro_de(c, 'arte_luna', 730, pr(w, .25, 1.0)), 2)
        titulo(c, 'Le escribí|a CuadroFan', v, 270, 78) if v < 1.95 else titulo(c, 'Mandé una foto|de cada uno', v - 1.95, 270, 78) if v < 3.9 else titulo(c, 'y me hicieron|un cuadro ilustrado', v - 3.9, 300, 84, AMA)
    elif i == 6:
        sala(c); en(c, 500, 700, 1, lambda: cuadro_de(c, 'arte_luna', 430, pr(v, .2, .9))); en(c, 300, 1870, 1.2, lambda: persona(c, dict(respira=resp(t), boca='recta', ojo=.5, gira=(.4, -.1), mira=(.8, 0), ceja=-3, ceja_inc=8, mano_i=(-60, -190, 30), mano_d=(60, -190, -30)), 'lectora')); m = dict(respira=resp(t), gira=(-.3, 0), mira=(-.7, 0), ojo=parpadeo(t, 2.2, .8), cola=22 * math.sin(t * 13), oreja=5 * math.sin(t * 3)); en(c, 780, 1690, 1.6, lambda: (teckel(c, m), lazo(c, m))); luz(c, False, t); vineta(c, 80); titulo(c, 'Ahora la otra|vive en mi sala.', v, 310, 84, AMA)
    else: fb(c, t, *COL[2]); kit(c, v, 'globo-golden', ('yorkie-bici', 'gato-velero'))
base('otra', otra, OT, 7, [(0, 5.2, 'sigilo'), (5.5, 9.1, 'tierno'), (9.3, 15.7, 'alegre'), (15.9, 17.9, 'sigilo'), (18.1, 99, 'alegre')], [(0, 'golpe'), (2.0, 'aire'), (4.0, 'golpe'), (5.4, 'bien'), (6.6, 'resorte'), (7.6, 'pop'), (9.4, 'pop'), (11.3, 'pop'), (12.6, 'pop'), (13.2, 'bien'), (15.9, 'resorte')], pre=(arte_luna,))
# ------------------------------------------------------------------ el clásico
CL = [0, 1.9, 4.6, 6.2, 7.6, 9.7, 11.4, 15.8, 20.2]
def dos(c, t, a, b, y=1700, s=1.35, x=(290, 790)): en(c, x[0], y, s, lambda: persona(c, dict(respira=resp(t), **AZU, **a), 'el_c')); en(c, x[1], y, s, lambda: persona(c, dict(respira=resp(t + 1), **VER, **b), 'ella_c'))
def mitades(c, t): c.drawRect(skia.Rect.MakeLTRB(-400, -300, 540, 2300), radial((200, 900), 1300, [(90, 140, 255), (36, 70, 200), (14, 26, 100)])); c.drawRect(skia.Rect.MakeLTRB(540, -300, 1480, 2300), radial((880, 900), 1300, [(110, 220, 140), (30, 140, 76), (6, 64, 40)])); q = skia.Path(); P = [(540 + (46 if j % 2 else -46), -40 + j * 200) for j in range(11)]; q.moveTo(*P[0]); [q.lineTo(*p) for p in P[1:]]; c.drawPath(q, trazo(34, TINTA)); c.drawPath(q, trazo(16, AMA if int(t * 9) % 2 else BLA))
def arte_clasico():
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1500), [(40, 50, 130), (110, 80, 190), (255, 180, 140)])); [c.drawCircle(120 + i * 144, 160 + 40 * (i % 2), 34, blur(rell((255, 252, 220)), 12)) for i in range(10)]; c.drawRect(skia.Rect.MakeLTRB(0, 1380, 1536, 1920), degr((0, 1380), (0, 1920), [(120, 200, 110), (50, 130, 76)])); [elipse(c, (i * 173) % 1536, 760 + (i * 89) % 560, 16, 16, [(90, 140, 255), (110, 220, 140), (255, 110, 110), AMA][i % 4]) for i in range(60)]
        en(c, 430, 1980, 1.75, lambda: persona(c, dict(boca='rie', ojo=0, feliz=1, gira=(.3, 0), ladea=6, mano_i=(-200, -590, -20, 'puno'), mano_d=(230, -240, 70), **AZU), 'el_c')); en(c, 1110, 1980, 1.75, lambda: persona(c, dict(boca='rie', gira=(-.3, 0), ladea=-6, mano_i=(-230, -240, -70), mano_d=(200, -590, 20, 'puno'), **VER), 'ella_c')); en(c, 770, 2060, 1.35, lambda: persona(c, dict(boca='rie', mano_i=(-190, -560, -20, 'puno'), mano_d=(190, -560, 20, 'puno'), **ROJ_C), 'nino'))
    return img('arte_clasico', f, 1536, 1920)
K.ARTE['arte_clasico'] = arte_clasico
def clasico(c, t):
    i, v = i_de(CL, t); br = dict(boca='recta', ojo=.6, ceja=-8, ceja_inc=22)
    if i == 0: mitades(c, t); s = 3 * math.sin(t * 42); dos(c, t, dict(br, gira=(.8, 0), mira=(.95, 0), mano_i=(-96, -44), mano_d=(-40, -190, -30)), dict(br, gira=(-.8, 0), mira=(-.95, 0), mano_i=(40, -190, 30), mano_d=(96, -44)), 1840, 1.62, (270 + s, 810 - s)); gancho(c, 'ME CASÉ CON', 'EL ENEMIGO', v, 400, 120, 156, .6 if v < .5 else 0); vineta(c, 130)
    elif i == 1:
        k = v < 1.25; col = (((90, 140, 255), (36, 70, 200), (14, 26, 100)) if k else ((110, 220, 140), (30, 140, 76), (6, 64, 40))); fb(c, t, *col); e = 1.75; m = dict(respira=resp(t), boca='rie', ceja=8, ladea=4 * math.sin(t * 7), mano_i=(-200, -590 - 20 * math.sin(t * 9), -20, 'puno'), mano_d=(200, -590 + 20 * math.sin(t * 9), 20, 'puno'))
        papelitos(c, t); en(c, 540, 1800, e, lambda: persona(c, {**m, **(AZU if k else VER)}, 'el_c' if k else 'ella_c')); titulo(c, 'Él es de|Millonarios.' if k else 'Yo soy de|Nacional.', v if k else v - 1.25, 340, 104, BLA); flash(c, v - 1.25, .15)
    elif i in (2, 3):
        sala(c); gol = i == 3; a = dict(boca='tiembla' if gol else 'recta', llanto=1.0 * gol, lagrima=pr(v, .2, .9) if gol else 0, ojo=.7, gira=(-.5, .1), mira=(-.6, .2), ceja=8 * gol, ceja_inc=-20 * gol, mano_i=(-40, -190, 30), mano_d=(50, -190, -30)); b = dict(boca='rie', ceja=14, ladea=6 * math.sin(t * 9), gira=(-.5, 0), mira=(-.7, 0), mano_i=(-180, -580, -20, 'puno'), mano_d=(190, -590, 20, 'puno')) if gol else dict(boca='recta', ojo=.7, gira=(.5, .1), mira=(.6, .2), mano_i=(-40, -190, 30), mano_d=(50, -190, -30))
        dos(c, t, a, b, 1620 - 30 * abs(math.sin(t * 8)) * 0, 1.2, (280, 800)); u = sm(v, .05, .5) if not gol else 1; q = [c.drawRect(skia.Rect.MakeLTRB(520, 700 + j * 90, 560, 760 + j * 90), rell(AMA if j % 2 else TINTA)) for j in range(int(14 * u))]; luz(c, False, t); vineta(c, 90)
        if gol: globo(c, 'Llora, mi amor.', 700, 420, v, 9, (790, 640), 74); papelitos(c, t)
        else: titulo(c, 'El sofá|tiene frontera.', v, 330, 96)
    elif i in (4, 5):
        w = t - CL[4]; k = i == 5; drama(c, t, ((255, 236, 190), (240, 160, 110), (110, 50, 110)) if not k else ((255, 150, 120), (222, 42, 48), (90, 6, 30))); a = dict(boca='rie' if not k else 'grita', habla=.9 * k, gira=(.5, .3), mira=(.5, .6), ojo=1 + .12 * k, ceja=8 + 10 * k, mano_i=(-96, -44) if not k else (-120, -560, 20), mano_d=(120, -230, 40) if not k else (120, -560, -20)); b = dict(a, gira=(-.5, .3), mira=(-.5, .6)); dos(c, t, a, b, 1700, 1.3, (230, 850))
        e = sm(v, .1, 1.4) if not k else 1; m = dict(respira=resp(t), boca='rie', ojo=0 if k else 1, feliz=1, mano_i=(-190, -560 - 18 * math.sin(t * 13), -20, 'puno') if k else (-90, -44), mano_d=(190, -560 + 18 * math.sin(t * 13), 20, 'puno') if k else (90, -44)); s = lambda: persona(c, {**m, **ROJ_C}, 'nino')
        y = 1790 - 34 * abs(math.sin(t * 8)) * k
        if not k: p = skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(50, 24, 70), skia.BlendMode.kSrcIn)); c.saveLayer(None, p); en(c, 540, y + 500 * (1 - e), 1.12, s); c.restore(); en(c, 540, 1330 + 500 * (1 - e), 1, lambda: letra(c, '?', 0, 60, 170, AMA, 900, (TINTA, 26)), 8 * math.sin(t * 5))
        else: en(c, 540, y, 1.12, s); papelitos(c, t)
        titulo(c, 'Y entonces|nació el niño.', v, 340, 100) if not k else titulo(c, 'Nos salió|del América.', v, 340, 118, AMA); flash(c, v, .25) if k else None; vineta(c, 100)
    elif i == 6:
        F = (retrato('el_c', dict(AZU, boca='sonrie', ladea=-4), [(190, 206, 250), (120, 140, 210)]), retrato('ella_c', dict(VER, boca='sonrie', ladea=4), [(200, 236, 200), (130, 180, 140)]))
        pedido(c, v, (.05, .6, 1.5, 2.1), F, 'Somos tres. Y no nos hablamos', 'Tranquilos. Así quedó', lambda w: cuadro_de(c, 'arte_clasico', 740, pr(w, .3, 1.1)), 0); titulo(c, 'Mandamos las fotos|a CuadroFan', v, 270, 74) if v < 2.1 else titulo(c, 'y en el cuadro|cabemos los tres', v - 2.1, 300, 88, AMA)
    else: fb(c, t, *COL[1]); kit(c, v, 'hincha-millos', ('hincha-nacional', 'pareja-america'))
base('clasico', clasico, CL, 7, [(0, 1.7, 'sigilo'), (1.9, 7.4, 'alegre'), (7.6, 9.5, 'sigilo'), (9.8, 99, 'alegre')], [(0, 'golpe'), (.4, 'golpe'), (1.9, 'pop'), (3.15, 'pop'), (4.6, 'raya'), (6.2, 'bien'), (6.5, 'triste'), (7.7, 'sube'), (9.7, 'bien'), (9.75, 'golpe'), (11.45, 'pop'), (12.0, 'pop'), (12.9, 'pop'), (13.5, 'bien')], pre=(arte_clasico,))
# ------------------------------------------------------------------ el aniversario
AV = [0, 1.7, 3.2, 5.4, 7.4, 9.4, 15.3, 16.5, 18.3, 22.7]
def carta(c, n, s, v): en(c, 540, 330, back(pr(v, 0, .22), 1.6) or .01, lambda: (caja(c, -470, -90, 470, 90, 30, rell((255, 252, 244)), 10, TINTA), elipse(c, -380, 0, 62, 62, AMA, 9, TINTA), letra(c, str(n), -380, 27, 78, TINTA, 900), letra(c, s, 60, 20, 60, TINTA, 900, maxw=700)), -1.5)
def sudor(c, x, y, t): [gota(c, x + dx, y + 120 * ((t * .9 + j * .37) % 1), 2.0) for j, dx in enumerate((-190, 200, -150))]
def puerta(c, a, luz_=1):
    caja(c, 250, 560, 830, 1720, 10, degr((0, 560), (0, 1720), [(255, 246, 210), (255, 220, 150)]), 14, (90, 50, 40)); w = 560 * (1 - a)
    if w > 20: caja(c, 262, 572, 262 + w, 1716, 8, degr((262, 0), (262 + w, 0), [(196, 134, 90), (150, 92, 62)]), 10, (90, 50, 40)); elipse(c, 262 + w - 46, 1170, 24, 24, AMA, 7, (110, 70, 20))
def aniversario(c, t):
    i, v = i_de(AV, t); el = lambda m, x=540, y=1840, s=1.8, r=0: en(c, x, y, s, lambda: persona(c, dict(dict(respira=resp(t)), **m), 'el'), r)
    if i == 0: drama(c, t); el(dict(boca='grita', habla=.8, ojo=1.15, pupila=.7, ceja=16, ceja_inc=-18, ladea=2 * math.sin(t * 36), mira=(.2 * math.sin(t * 9), 0), mano_i=(-130, -590, 24, 'abierta'), mano_d=(130, -590, -24, 'abierta')), 540, 1960, 2.05); sudor(c, 540, 800, t); gancho(c, 'SE ME OLVIDÓ', 'EL ANIVERSARIO', v, 390, 122, 122, .7 if v < .6 else 0); vineta(c, 140)
    elif i == 1:
        grande(c, degr((0, 0), (0, 1920), [(70, 60, 110), (36, 26, 66)])); n = min(4, 1 + int(v / .36)); caja(c, 300, 330, 780, 610, 30, rell((20, 14, 34)), 12, (120, 110, 160)); en(c, 480, 470, 1, lambda: letra(c, f'PISO {n}', 0, 36, 104, (255, 90, 80), 900, maxw=300)); en(c, 680, 470 + 14 * math.sin(t * 12), 1, lambda: forma(c, curva([(-44, 40), (0, -50), (44, 40)]), rell(AMA), 7, TINTA))
        caja(c, 240, 700, 840, 1760, 8, degr((240, 0), (840, 0), [(170, 176, 200), (110, 116, 146)]), 12, (30, 30, 50)); c.drawLine(540, 700, 540, 1760, trazo(9, (30, 30, 50))); titulo(c, 'Y ella ya viene…', v, 1660, 92, AMA); vineta(c, 150)
    elif i == 2: sala(c); el(dict(boca='rie', ojo=.9, ceja=14, ladea=-6, mira=(0, 0), mano_i=(-230, -470, -10, 'abierta'), mano_d=(230, -470, 10, 'abierta'))); sudor(c, 540, 780, t); luz(c, False, t); vineta(c, 80); carta(c, 1, 'Decir que es sorpresa', v); K.sello(c, 'NO CREO', 540, 1450, v - 1.35, 120, -8)
    elif i == 3: sala(c); el(dict(boca='tiembla', llanto=1.2, lagrima=pr(v, .1, .8), ceja=12, ceja_inc=-24, ojo=.8, ladea=5 * math.sin(t * 8), mano_i=(-60, -330, 40), mano_d=(60, -330, -40))); luz(c, False, t); vineta(c, 80); carta(c, 2, 'Llorar primero', v); K.sello(c, 'YA EMPEZÓ', 540, 1450, v - 1.25, 110, 7) if v > 1.25 else None
    elif i == 4: sala(c); q = pr(v, .95, 1.4) ** 2; el(dict(boca='o', ojo=.2 if q > 0 else 1, ladea=-6, mano_i=(-60, -560, 20), mano_d=(200, -480, 20, 'abierta')), 540 - 460 * q, 1700 + 30 * q, 1.45, 88 * q); tabla(c, 1790, (170, 120, 96), (110, 70, 66)) if q > .2 else None; luz(c, False, t); vineta(c, 80); carta(c, 3, '¡Desmayarme!', v)
    elif i == 5 and v > 1.9:
        w = v - 1.9; pedido(c, w, (.05, .5, 1.5, 2.25), (retrato('el', dict(boca='rie', ladea=-5), [(236, 206, 160), (206, 160, 120)]), retrato('ella', dict(boca='rie', ladea=5), [(190, 220, 240), (130, 160, 200)])), 'Quiero sorprender a mi esposo', '¡Hecho! Así quedó', lambda q: cuadro_de(c, 'picnic-monserrate', 740, pr(q, .25, 1.0)), 2); titulo(c, 'Dos fotos nuestras|a CuadroFan', w, 270, 76) if w < 2.25 else titulo(c, '¡y mira el cuadro|que nos hicieron!', w - 2.25, 300, 84, AMA)
    elif i == 5:
        grande(c, degr((0, 0), (0, 1900), [(250, 214, 170), (232, 170, 130)])); puerta(c, sm(v, 0, .3)); c.save(); c.translate(540, 960); [c.drawPath(curva([(0, 0), (1400 * math.cos(a), 1400 * math.sin(a)), (1400 * math.cos(a + .16), 1400 * math.sin(a + .16))]), rell((255, 246, 200), 60)) for a in [j * .52 + t * .3 for j in range(12)]]; c.restore()
        en(c, 540, 1760, 1.32, lambda: persona(c, dict(respira=resp(t), boca='rie', habla=.35 + .5 * abs(math.sin(t * 11)), ojo=0, feliz=1, ceja=12, ladea=4 * math.sin(t * 6), mano_i=(-170, -250, 40), mano_d=(170, -250, -40)), 'ella')); en(c, 540, 1500, 1, lambda: cuadro_de(c, 'picnic-monserrate', 400, pr(v, .3, 1.0)), 2 * math.sin(t * 5)); globo(c, '¡Feliz aniversario,|mi amor!', 540, 380, v - .1, 9, (540, 700), 68); papelitos(c, t); flash(c, v, .2)
    elif i == 6: fb(c, t, (120, 130, 170), (60, 60, 110), (20, 16, 50)); tabla(c, 1500, (120, 110, 150), (60, 54, 90)); el(dict(boca='recta', ojo=(.1 if v < .35 else .95), mira=(0, 0), mano_i=(-96, -44), mano_d=(96, -44)), 90, 1420, 1.5, 88); titulo(c, 'Estoy muerto.', v, 420, 120, BLA); vineta(c, 150)
    elif i == 7: fb(c, t, *COL[2]); gancho(c, 'ETIQUETA AL QUE', 'SE LE OLVIDA', v, 460, 96, 136); en(c, 540, 2010, 1.55, lambda: persona(c, dict(respira=resp(t), boca='sonrie', ojo=.7, ceja=8, mira=(.7 * math.sin(t * 3), 0), mano_i=(-96, -44), mano_d=(210, -520 + 20 * math.sin(t * 10), 10, 'abierta')), 'ella'))
    else: fb(c, t, *COL[0]); kit(c, v, 'picnic-monserrate', ('B-CF-122', 'golden-aurora'))
base('aniversario', aniversario, AV, 8, [(0, 9.2, 'sigilo'), (9.4, 15.1, 'alegre'), (16.5, 99, 'alegre')], [(0, 'golpe'), (1.75, 'pop'), (2.1, 'pop'), (2.45, 'pop'), (2.8, 'golpe'), (3.2, 'pop'), (4.55, 'golpe'), (5.4, 'pop'), (6.65, 'triste'), (7.4, 'pop'), (8.6, 'golpe'), (9.4, 'bien'), (11.35, 'pop'), (11.8, 'pop'), (12.6, 'pop'), (13.2, 'bien'), (15.4, 'triste'), (16.5, 'resorte')], ('B-CF-122',))
SEGS = dict(suegra=('gparce', [(0, 'su0'), (SU[1], 'su1'), (SU[2], 'gparce2:sp0'), (6.2, 'gparce2:sp1')] + list(zip(SU[3:], ('gsuegra:sg0', 'su2', 'su3', 'gsuegra:sg1', 'gsuegra:sg2', 'kit')))), otra=('glina', list(zip(OT[:5], ('ot0', 'ot1', 'ot2', 'ot3', 'ot4'))) + [(9.3, 'glina2:op0'), (11.25, 'glina2:op1'), (13.2, 'glina2:op2'), (OT[6], 'glina2:op3'), (OT[7], 'kit')]), clasico=('glina', list(zip(CL[:6], ('cl0', 'cl1', 'cl2', 'cl3', 'cl4', 'cl5'))) + [(CL[6], 'glina2:cp0'), (13.5, 'glina2:cp1'), (CL[7], 'kit')]),
 aniversario=('gparce', [(0, 'av0'), (AV[2], 'av1'), (AV[3], 'av2'), (AV[4], 'av3'), (AV[5], 'anoh:fa'), (11.3, 'gmari2:ap0'), (AV[6], 'av4'), (AV[7], 'av5'), (AV[8], 'kit')]))

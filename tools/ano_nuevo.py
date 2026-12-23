"""«Feliz año»: la presentación de CuadroFan del 1 de enero. Se arma con python3 tools/con_voz.py ano  ->  videos/salida/enero/voz_ano.mp4"""
import historias_mudas as HM
import ganchos_fuertes as GF
from historias_mudas import *
S = [0, 3.0, 5.0, 11.2, 13.0, 14.5, 16.5, 17.5, 19.7, 22.3, 27.5, 30.5, 34.0, 36.8]      # inicio de cada escena
def cielo(c, t):
    grande(c, radial((540, 1500), 1900, [(120, 70, 190), (50, 30, 120), (16, 12, 50)])); [c.drawCircle((i * 197) % 1080, (i * 131) % 1100, 3 + i % 3, rell(BLA, 90 + int(80 * math.sin(t * 3 + i)))) for i in range(40)]
    for i, (x, y, col, d) in enumerate(((240, 560, AMA, 0), (850, 700, (90, 220, 230), .45), (560, 800, (255, 120, 150), .9), (180, 900, (150, 240, 150), 1.3), (880, 480, (255, 180, 90), 1.7))):
        v = (t - d + .25) % 2.1
        if 0 < v < 1.1:
            e = 1 - (1 - v / 1.1) ** 3
            for k in range(18): a = k * math.pi / 9; r = 230 * e; c.drawLine(x + math.cos(a) * r * .72, y + math.sin(a) * r * .72 + 40 * v * v, x + math.cos(a) * r, y + math.sin(a) * r + 40 * v * v, trazo(9 - 5 * v, col, int(255 * (1 - v / 1.1))))
def e_feliz(c, t):      # gancho: el contador en cero y, de golpe, la fiesta
    k = 2.0
    if t < k:
        grande(c, radial((540, 900), 1400, [(70, 60, 90), (30, 24, 46), (8, 6, 16)])); en(c, 540, 700, 1 + .04 * res(t, 14, 5), lambda: (caja(c, -430, -330, 430, 330, 50, rell((18, 14, 28)), 16, (120, 110, 150)), letra(c, 'VENTAS', 0, -170, 110, (220, 214, 240), 900), letra(c, '0', 0, 260, 460, (255, 80, 70), 900))); m = dict(respira=resp(t), ojo=1, mira=(0, -.9), gira=(0, -.4), oreja=0); g = dict(respira=resp(t), ojo=.45, rendija=.14, mira=(0, -.8), gira=(0, -.3)); en(c, 350, 1800, 1.6, lambda: teckel(c, m)); en(c, 760, 1800, 1.5, lambda: michi(c, g)); vineta(c, 150); return
    t -= k; cielo(c, t); b = abs(math.sin(t * 7)); m = dict(respira=resp(t), oreja=9 * math.sin(t * 7), cola=22 * math.sin(t * 13), ladea=5 * math.sin(t * 3.5), ojo=1); g = dict(respira=resp(t), ojo=.45, rendija=.15, cola=14 * math.sin(t * 2.2))
    en(c, 350, 1800 - 26 * b, 1.6, lambda: (teckel(c, m), gorro(c, m))); en(c, 760, 1800, 1.5, lambda: michi(c, g)); alto(c, '¡FELIZ', '2027!', y=480, t=t, ta=150, tb=230); papelitos(c, t); flash(c, t, .3)
def e_logo(c, t): fb(c, t, *COL[0]); papelitos(c, t); sello_marca(c, 540, 860, 330, back(pr(t, 0, .35), 1.7) * (1 + .015 * math.sin(t * 5)) or .01); lema(c, 'Nacimos con|un propósito', t - .45, 1440, 96, AMA)
def e_celu(c, t):
    k = 1.35
    if t < k: fb(c, t, *COL[1]); en(c, 540, 1130, 1, lambda: celular(c, 0, 0, .84, lambda: rejilla(c, 1500 * sm(t, 0, 1.3)), 2 * math.sin(t * 9)))
    else:
        v = t - k; grande(c, degr((0, 0), (0, 1500), [(255, 238, 214), (246, 210, 178)])); caja(c, -200, 1500, 1300, 2300, 0, degr((0, 1500), (0, 1900), [(200, 146, 108), (140, 92, 76)]), 8, (90, 50, 40))
        for i, (q, x, y, a, r) in enumerate((('arte_fam', 540, 860, 560, 0), ('globo-golden', 190, 1160, 290, -4), ('B-CF-122', 890, 1160, 290, 4))): e = back(pr(v, .1 * i, .28 + .1 * i), 1.5); en(c, x, y, (1.5 - .5 * e) if e > 0 else .01, lambda q=q, a=a: cuadro_de(c, q, a, pr(v, .3, 1.0)), r) if e > 0 else None
        flash(c, v, .2)
    lema(c, 'Sacar a tu gente|del celular' if t < k else 'y ponerla|en la pared', t if t < k else t - k, 400 if t < k else 360, 92, BLA if t < k else AMA)
def e_perro(c, t, habla):
    c.save(); m = dict(respira=resp(t), mira=(.9 * math.sin(t * 2.4) if not habla else 0, -.1), ojo=parpadeo(t, 2.6, 1.0), oreja=4 * math.sin(t * 3), ladea=-7 * habla); z = 1.04 + .05 * sm(t, 0, 3); c.translate(540, 960); c.scale(z, z); K.ficha(c, t, m, ('SALCHICHA', 'Cargo: una torta', 'Entera')); c.restore(); vineta(c, 100)
def e_gato(c, t): oficina(c, t); c.save(); camara(c, 540, 1040, 1.08 + .08 * sm(t, 0, 3)); silla(c, 540, 1440, 1.0); jefe(c, t, dict(ojo=.5 * parpadeo(t, 9, 7.6), oreja=5 * res(t - .2, 14, 5)), y=1430, s=1.5); escritorio(c); c.restore(); vineta(c, 140)
def e_ia(c, t):
    fb(c, t, (170, 160, 255), (92, 70, 210), (34, 20, 100)); p = [(teckel, 300, -1), (michi, 780, 1)]
    for i, (f, x, l) in enumerate(p): u = back(pr(t, .15 + .18 * i, .55 + .18 * i), 1.5); m = dict(respira=resp(t), ojo=parpadeo(t, 2.4, .9 + i * .3) * (.6 if i else 1), cola=16 * math.sin(t * 6), oreja=5 * math.sin(t * 4 + i)); en(c, x, 1420 + 420 * (1 - u), 1.55, lambda: f(c, m), 3 * l * math.sin(t * 3)) if u > .02 else None
    caja(c, -40, 1330, 1120, 1390, 20, degr((0, 1330), (0, 1390), [(210, 214, 232), (150, 156, 186)]), 8, TINTA); forma(c, curva([(-120, 1390), (1200, 1390), (1320, 1720), (-240, 1720)]), degr((0, 1390), (0, 1720), [(226, 230, 244), (164, 170, 200)]), 9, TINTA)
    for f in range(4): [caja(c, 60 + k * 98 - f * 6, 1420 + f * 66, 140 + k * 98 - f * 6, 1470 + f * 66, 12, rell(AMA if (k * 3 + f * 5 + int(t * 7)) % 11 == 0 else (90, 96, 130)), 4, TINTA) for k in range(10)]
    for i in range(9): a = i * .7 + t * 1.3; r = 330 + 40 * math.sin(t * 3 + i); s = 16 + 10 * math.sin(t * 6 + i * 2); x, y = 540 + math.cos(a) * r * 1.2, 980 + math.sin(a) * r * .8; q = skia.Path(); [(q.lineTo if j else q.moveTo)(x + (s if j % 2 == 0 else s * .3) * math.sin(j * math.pi / 4) * 1.6, y - (s if j % 2 == 0 else s * .3) * math.cos(j * math.pi / 4) * 1.6) for j in range(8)]; q.close(); c.drawPath(q, rell(AMA)); c.drawPath(q, trazo(4, TINTA))
    lema(c, 'Hecho con|inteligencia artificial', t, 440, 84)
def e_dos(c, t):
    fb(c, t, *COL[2]); k = 3.1
    for i, (q, x) in enumerate((('hin', 320), ('ella', 770))):
        u = back(pr(t, .1 + .16 * i, .5 + .16 * i), 1.4); y = 1720 + 700 * (1 - u) - 16 * abs(math.sin(t * 5 + i)); p = skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(38, 18, 70), skia.BlendMode.kSrcIn)); c.saveLayer(None, p); en(c, x, y, 1.35, lambda: persona(c, dict(respira=resp(t), boca='rie', ladea=(-4, 4)[i] + 3 * math.sin(t * 4 + i), mano_i=(-200, -470, -16, 'abierta') if i == 0 else (-96, -44), mano_d=(200, -470 + 20 * math.sin(t * 12), 16, 'abierta') if i else (96, -44)), q)); c.restore()
        en(c, x, y - 780, u or .01, lambda: letra(c, '?', 0, 60, 190, AMA, 900, (TINTA, 28)), 8 * math.sin(t * 3 + i))
    lema(c, 'Y pronto salimos|nosotros dos', t, 360, 92)
    if t > k: K.sello(c, 'VENTAS: 0', 540, 1430, t - k, 130, -6)
def e_like(c, t):
    fb(c, t, *COL[3]); b = 1 + .12 * abs(math.sin(t * 6)); hit = pr(t, .7, .9)
    def cor(): q = skia.Path(); q.moveTo(0, 150); q.cubicTo(-260, -20, -180, -230, 0, -90); q.cubicTo(180, -230, 260, -20, 0, 150); c.drawPath(q, degr((0, -180), (0, 150), [(255, 110, 130), (226, 30, 70)] if hit else [(250, 244, 250), (220, 212, 226)])); c.drawPath(q, trazo(16, TINTA))
    en(c, 540, 860, 1.7 * b, cor); [en(c, 540 + math.cos(i * .785) * 420 * pr(t, .8, 1.4), 860 + math.sin(i * .785) * 420 * pr(t, .8, 1.4), .3 * (1 - pr(t, 1.1, 1.5)) or .01, cor) for i in range(8)] if .85 < t < 1.5 else None
    v = t - 1.5; ok = v > .75; en(c, 540, 1330, (back(pr(v, 0, .25), 1.8) or .01) * (1 - .08 * math.sin(pr(v, .65, .85) * math.pi)), lambda: (caja(c, -270, -76, 270, 76, 76, rell((60, 190, 110) if ok else ROJ), 10, TINTA), letra(c, 'Siguiendo' if ok else 'Seguir', 0, 26, 76, BLA, 900)))
    lema(c, 'Dale like|y síguenos', t, 400, 110, AMA)
def e_fin(c, t): e_gato(c, t + 2); globo(c, 'Vendan algo, pues.|El concentrado está|carísimo.', 640, 480, t, 9, (590, 800), 58); pildora(c, 1625)
def ano(c, t):
    i = max(k for k, a in enumerate(S[:-1]) if t >= a); v = t - S[i]
    if i == 0: e_feliz(c, v)
    elif i == 1: e_logo(c, v)
    elif i == 2 and v < 3.0: e_celu(c, v)
    elif i == 2: w = v - 3.0; GF.pedido(c, w, (.05, .5, 1.1, 1.6), (foto('playa'), sola('ella', dict(boca='media', ladea=5, ojo=.8), [(236, 206, 160), (206, 160, 120)])), 'Hola, aquí van mis fotos', '¡Listo! Así quedó', lambda q: cuadro_de(c, 'arte_fam', 730, pr(q, .25, 1.0)), 3); titulo(c, 'Nos mandas|tus fotos', w, 270, 84) if w < 1.6 else titulo(c, 'y te hacemos|un cuadro ilustrado', w - 1.6, 300, 86, AMA)
    elif i in (3, 4): e_perro(c, t - S[3], i == 4); titulo(c, 'Perros en juicio', t - S[3], 330, 96, AMA) if i == 3 else globo(c, 'Yo no fui, mi llave.', 610, 330, v, 9, (590, 560), 64)
    elif i in (5, 6): e_gato(c, t - S[5]); titulo(c, 'Gatos gerentes', t - S[5], 380, 100, AMA) if i == 5 else globo(c, 'Correcto.', 700, 520, v, 9, (610, 790), 74)
    elif i == 7: K.m_A(c, v + .6, {'serio': 1.1}); titulo(c, 'Mamás en cero fotos', v, 180, 84, AMA)
    elif i == 8: e_ia(c, v)
    elif i == 9: e_dos(c, v)
    elif i == 10: e_like(c, v)
    elif i == 11: fb(c, t, *COL[0]); kit(c, v, 'globo-golden', ('gato-velero', 'papa-hijo-cumple'))
    else: e_fin(c, v)
M.L['ano'] = dict(fn=ano, dur=S[-1], c0=S[11], arte=('B-CF-122', 'B-CF-060'), tr=0, mus=[(2.0, 11.1, 'alegre'), (11.2, 17.4, 'sigilo'), (17.5, 33.8, 'alegre'), (34.2, 36.6, 'sigilo')],
 fx=[(0, 'golpe'), (.9, 'triste'), (2.0, 'bien'), (3.0, 'pop'), (6.35, 'golpe'), (8.05, 'pop'), (8.5, 'pop'), (9.1, 'pop'), (9.6, 'bien'), (11.2, 'foto'), (14.5, 'golpe'), (17.5, 'pop'), (18.6, 'golpe'), (19.7, 'sube'), (22.3, 'aire'), (25.4, 'golpe'), (28.2, 'pop'), (29.7, 'bien'), (34.0, 'golpe')])
SEG = [(S[0], 'anoh:ah0'), (S[1], 'an1'), (S[2], 'an2'), (8.0, 'gmari2:np0'), (S[3], 'an3'), (S[4], 'anod:dp0'), (S[5], 'an4'), (S[6], 'anog:dg0'), (S[7], 'an5'), (S[8], 'an6'), (S[9], 'an7'), (S[10], 'an8'), (S[11], 'kit'), (S[12], 'anog:dg1')]

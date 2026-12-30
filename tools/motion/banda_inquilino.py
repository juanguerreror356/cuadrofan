"""Banda sonora de «El inquilino de 3 kilos». Uso: python3 tools/motion/banda_inquilino.py salida.wav"""
import sys
from sintes import *
D = 42.5; X = Mezcla(D); m, f = X.m, X.f
def ronquido(d=1.0, k=1): t = T(d); u = t / d; g = (1 + np.sign(np.sin(2 * np.pi * 27 * t))) / 2; y = fil(ruido(d)[:len(t)] * (.35 + .65 * g) + .5 * sierra(58 + 12 * u, t) * g, 'band', [120, 1500]); return y * np.sin(np.pi * np.minimum(1, u * 1.15)) ** 1.5 * k
def ladra(k=1): t = T(.16); f0 = np.interp(t / .16, [0, .25, 1], [620, 980, 430]); y = sierra(f0, t) + .4 * ruido(.16)[:len(t)]; return (fil(y, 'band', [600, 1500]) + .6 * fil(y, 'band', [2000, 3400])) * np.sin(np.pi * np.minimum(1, t / .16)) ** .7 * k
def grune(d=1.2): t = T(d); y = sierra(92 + 9 * np.sin(2 * np.pi * 7 * t), t) * (1 + .7 * np.sin(2 * np.pi * 31 * t)); return fil(y + .5 * ruido(d)[:len(t)], 'band', [140, 1100]) * np.minimum(1, t * 12) * np.minimum(1, (d - t) * 6)
P = [(45, (57, 60, 64)), (45, (57, 60, 65)), (40, (56, 59, 64)), (45, (57, 60, 64))]
def puntillas(a, b, paso=.27, k=1):      # caminar de noche sin despertar a nadie
    t, i = a, 0
    while t < b - .05:
        r, c = P[(i // 8) % 4]; q = i % 8
        if q in (0, 3, 4): m(t, pluma(r - (0 if q else 0), .5), .5 * k)
        if q in (2, 6): [m(t, pluma(n + 12, .22), .16 * k, .3) for n in c]
        if q in (1, 5): m(t, clic(), .22 * k, -.4)
        if q == 7: m(t, pluma(c[2] + 12, .3), .24 * k, -.2)
        t += paso; i += 1
AC = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (41, (57, 60, 65, 69)), (43, (59, 62, 67, 69))]
def ritmo(a, b, B=.5, k=1):
    t, i = a, 0
    while t < b - .05:
        r, c = AC[(i // 4) % 4]; m(t, bombo(), .75 * k); m(t + B / 2, hat(), .3 * k, .25); m(t + B / 2, bajo(r - 12, .24), .55 * k)
        if i % 2: m(t, caja(), .22 * k)
        if i % 2 == 0: [m(t + o, pluma(c[j] + 12), .18 * k, p) for o, j, p in ((0, 0, -.4), (.375, 2, .4), (.625, 1, -.2), (.75, 3, .3))]
        t += B; i += 1
# báscula
m(.02, campana(83), .1); f(.4, barre(.5, 500, 4200, 'nada'), .4); f(1.0, golpe(), .6); f(1.0, pop(60), .4); f(1.36, pop(79), .3); [f(1.05 + i * .07, clic(), .2) for i in range(6)]; puntillas(.08, 2.4, .26, .9)
# la noche
f(2.4, barre(.5, 2500, 200, 'baja'), .4); puntillas(2.65, 3.5, .27); [f(3.55 + .87 * (i / 22) ** .75, pop(58 + i * 1.3), .15 + .006 * i) for i in range(22)]; f(3.6, barre(.82, 200, 3500, 'sube'), .35); f(4.42, golpe(), .85); f(4.42, raya(.35), .25); f(4.44, barre(.4, 900, 200, 'baja'), .3)
[f(t, ronquido(d), .5, .4) for t, d in ((4.75, .8), (6.75, .9), (8.35, .7))]; puntillas(5.2, 8.9, .27); f(6.85, barre(1.1, 900, 2400, 'nada'), .22, -.5); f(7.12, pop(74), .28, -.4)
f(8.95, raya(.4), .3, -.3); f(9.02, barre(.45, 400, 1500, 'nada'), .3, -.3); f(9.55, grune(1.25), .62, .2); f(9.62, golpe(), .45); f(9.55, pop(70), .3)
# el contrato
f(11.2, barre(.45, 600, 3800, 'nada'), .38); ritmo(11.4, 14.9, .5, .85)
for t in (12.05, 13.35): f(t, golpe(), .4); f(t, raya(.16), .4, .3)
f(12.35, barre(.35, 3000, 700, 'baja'), .3); f(12.72, pop(62), .35); f(14.2, pop(83), .4, .3); f(14.28, pop(90), .3, .3); f(14.2, ronquido(.75), .55); f(14.52, golpe(), .7)
# la llegada
f(15.05, barre(.35, 700, 3000, 'nada'), .3); f(15.55, clic(), .7, .4); f(15.68, clic(), .6, .4); f(15.8, barre(.5, 300, 1400, 'nada'), .3, .4); [m(15.3 + i * .32, piano(n, 2.4), .3, p) for i, (n, p) in enumerate(((60, -.2), (64, .1), (67, .2), (72, 0)))]; m(15.3, pad((48, 55, 64), 1.6), .1)
[f(t, ladra(), .5, -.3) for t in (15.95, 16.12, 16.75, 17.4, 18.05, 18.7)]; [f(16.55 + i / 1.55, pop(64 + 2 * (i % 3)), .28, -.3) for i in range(5)]
[m(16.55 + i * .1613, pluma(n + 12), .24, (-.3, .3)[i % 2]) for i, n in enumerate((60, 64, 67, 72, 65, 69, 72, 77, 67, 71, 74, 79, 72, 76, 79, 84, 76, 79))]; m(16.55, pad((48, 60, 64, 67), 3.0), .14); [m(16.55 + i / 1.55, bombo(), .6) for i in range(5)]; [m(16.55 + (i + .5) / 1.55, caja(), .2) for i in range(4)]
# dos fotos y el dibujo
for t, p in ((19.75, -.5), (20.2, .5)): f(t, barre(.35, 900, 3500, 'baja'), .32, p); f(t + .12, pop(79), .28, p)
[m(19.7 + i * .4, pluma(n), .3, (-.3, .3)[i % 2]) for i, n in enumerate((60, 64, 67, 71, 72, 76))]; f(22.15, barre(.82, 250, 9000, 'sube'), .55); f(22.98, golpe(), .85); f(23.0, campana(76), .16); f(23.06, campana(83), .11); ritmo(22.98, 25.6)
f(23.45, raya(.45), .28, .2); f(23.9, pop(80), .3); f(24.65, raya(.45), .28, -.2); f(25.1, pop(76), .3)
# algún día
f(25.7, barre(.5, 1800, 200, 'baja'), .3); m(26.0, pad((57, 60, 64), 2.9), .13); [m(t, piano(n, 3), .36, p) for t, n, p in ((26.05, 69, -.2), (26.75, 64, .2), (27.4, 60, 0), (28.0, 57, 0))]
f(28.98, barre(.3, 500, 1800, 'nada'), .3, .3); f(29.3, golpe(), .4); f(29.3, pop(66), .4, .3); m(29.3, pad((48, 55, 60, 64), 1.8), .15); [m(29.3 + i * .16, piano(n, 2.6), .34, p) for i, (n, p) in enumerate(((60, -.2), (64, .1), (67, .2), (72, 0)))]; f(30.05, ronquido(.95), .62, .3)
# cierre de marca
f(30.75, barre(.3, 400, 7000, 'sube'), .4); f(31.02, golpe(), .6); f(31.04, campana(79), .14); ritmo(31.0, 41.1); f(33.65, campana(84), .13); f(33.7, campana(91), .08); f(34.0, barre(.4, 700, 4000, 'nada'), .35); f(34.25, golpe(), .3); f(35.7, pop(76), .3); f(37.1, barre(.4, 700, 3500, 'baja'), .3); f(37.85, barre(.3, 1500, 5000, 'nada'), .25, .4); f(37.9, pop(79), .32, .4); f(38.12, pop(82), .32, .5); f(39.1, pop(86), .35, .4); f(40.0, golpe(), .4); f(40.02, pop(76), .4); f(40.14, pop(83), .4); f(40.9, pop(88), .25); m(41.2, pad((60, 64, 67, 72), 1.2), .14); m(41.2, campana(84, .9), .12)
X.voz('inquilino', [(.35, 'iq0'), (2.6, 'iq1'), (5.15, 'iq2'), (8.2, 'iq3'), (11.35, 'iq4'), (15.3, 'iq5'), (19.75, 'iq6'), (23.05, 'iq7'), (26.05, 'iq8')]); X.voz('cierre', [(31.0, 'ci0'), (34.1, 'ci1'), (40.0, 'ci2')]); X.guarda(sys.argv[1], vm=.19, celular=True)

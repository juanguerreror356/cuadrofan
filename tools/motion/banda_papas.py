"""Banda sonora de «Tú dijiste que no tenías hambre». Uso: python3 tools/motion/banda_papas.py salida.wav"""
import sys
from sintes import *
D = 42.5; X = Mezcla(D); m, f = X.m, X.f
def crunch(k=1): t = T(.13); y = ruido(.13)[:len(t)] * (np.random.default_rng(int(k * 977)).random(len(t) // 180 + 1).repeat(180)[:len(t)] > .45); return fil(y, 'band', [900, 6500]) * np.exp(-t * 20)
def mordisco(): t = T(.3); return np.pad(fil(ruido(.3)[:len(t)], 'band', [350, 3800]) * np.exp(-t * 14), (0, 0)) + .5 * np.sin(2 * np.pi * (150 * t - 160 * t ** 2)) * np.exp(-t * 16)
def camara(): t = T(.5); return fil(ruido(.5)[:len(t)], 'high', 2500) * (np.exp(-t * 70) + .7 * np.exp(-np.maximum(0, t - .07) * 60) * (t > .07)) + .25 * np.sin(2 * np.pi * (2600 + 2600 * t) * t) * np.exp(-t * 6)
def silba(ns, p=.2):      # él, haciéndose el bobo
    y = []
    for n in ns: t = T(p); y.append((np.sin(2 * np.pi * hz(n) * t + .5 * np.sin(2 * np.pi * 6 * t)) + .06 * fil(ruido(p)[:len(t)], 'band', [1500, 5000])) * np.minimum(1, t * 40) * np.minimum(1, (p - t) * 25))
    return np.concatenate(y)
AC = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (41, (57, 60, 65, 69)), (43, (59, 62, 67, 69))]
def ritmo(a, b, B=.5, k=1):
    t, i = a, 0
    while t < b - .05:
        r, c = AC[(i // 4) % 4]; m(t, bombo(), .75 * k); m(t + B / 2, hat(), .3 * k, .25); m(t + B / 2, bajo(r - 12, .24), .55 * k)
        if i % 2: m(t, caja(), .22 * k)
        if i % 2 == 0: [m(t + o, pluma(c[j] + 12), .18 * k, p) for o, j, p in ((0, 0, -.4), (.375, 2, .4), (.625, 1, -.2), (.75, 3, .3))]
        t += B; i += 1
def detective(a, b, B=.44, k=1):      # contrabajo caminando y chasquidos
    L, t, i = (45, 48, 50, 51, 52, 51, 50, 48, 41, 45, 47, 48, 40, 44, 47, 52), a, 0
    while t < b - .05:
        m(t, bajo(L[i % 16] - 5, .4), .62 * k)
        if i % 2: m(t, clic(), .5 * k, .3); m(t + B * .66, hat(), .2 * k, -.3)
        if i % 8 == 3: [m(t, pluma(n, .4), .2 * k, -.3) for n in (60, 63, 67)]
        t += B; i += 1
# la charla y el robo
m(.02, campana(83), .1); f(.25, barre(.45, 600, 3800, 'nada'), .35); ritmo(.05, 4.05, .5, .8); f(.32, pop(76), .3, .3); f(1.9, pop(80), .3, -.3)
f(4.15, barre(.45, 500, 3000, 'nada'), .35); f(4.62, golpe(), .55); f(4.5, pop(64), .35, -.3); detective(4.6, 8.3)
for i in range(16): v = 5.25 + 2.85 * (i / 16) ** .78; f(v, pop(74 + i), .22, -.3); f(v + .3, crunch(1 + i * .07), .75, .3)
f(6.18, campana(88), .12, .3); f(6.24, campana(95), .08, .3)
# informe
f(8.3, barre(.4, 600, 3800, 'nada'), .35); detective(8.5, 12.2, .44, 1.05); f(9.72, camara(), .7); f(9.72, golpe(), .4); f(10.32, barre(.4, 600, 3800, 'nada'), .35, .3); f(10.95, camara(), .8); f(10.95, golpe(), .8); [m(10.98, arco(n, .5), .2) for n in (45, 51, 54, 60)]
# hamburguesa
f(12.25, barre(.4, 3000, 500, 'baja'), .35); f(12.6, golpe(), .3); detective(12.6, 15.5, .44, .8); f(13.8, pop(70), .3, .3); f(14.05, campana(88), .12, .3)
for t in (14.3, 14.72, 15.05, 15.32): f(t, mordisco(), .95, .1); f(t + .1, crunch(t), .5, .2)
# doble y silbido
f(15.55, barre(.35, 600, 3800, 'nada'), .35); f(15.75, pop(67), .4, -.4); f(16.3, pop(72), .45, -.1); f(16.3, golpe(), .3); ritmo(15.75, 17.85, .5, .7); f(16.72, silba((79, 83, 86, 83, 79, 76)), .16, .4)
for i in range(12): f(16.98 + i * .075, pop(76 + i % 6), .16, -.4); f(17.24 + i * .075, crunch(2 + i * .1), .38, -.4)
# corazón de papas
f(17.9, barre(.5, 400, 2200, 'nada'), .3); [f(18.2 + i * .036, pop(62 + (i * 5) % 24), .12, np.sin(i)) for i in range(28)]; m(18.0, pad((48, 60, 64, 67), 2.5), .15); [m(18.05 + i * .31, piano(n, 2.4), .34, (-.2, .2)[i % 2]) for i, n in enumerate((60, 64, 67, 72, 71, 67, 64, 62))]; f(19.2, bombo(), .5); f(19.82, bombo(), .5)
# tablero
f(20.35, barre(.4, 600, 3800, 'nada'), .35); detective(20.6, 24.0, .44, 1.05)
for t, p in ((20.95, -.4), (21.5, .4), (22.15, 0)): f(t, golpe(), .3, p); f(t, clic(), .8, p)
f(22.2, raya(.7), .22); [f(t, barre(.35, 1200, 5000, 'nada'), .42, p) for t, p in ((23.05, -.5), (23.3, .5), (23.5, -.5))]; f(23.4, barre(.76, 250, 9000, 'sube'), .5)
f(24.16, golpe(), .85); f(24.16, camara(), .5); f(24.18, campana(76), .16); f(24.24, campana(83), .11); ritmo(24.16, 27.55); f(24.7, barre(.5, 400, 2200, 'nada'), .3); f(25.0, raya(.4), .3); f(25.42, golpe(), .4); f(25.42, pop(60), .4, -.3); f(25.95, pop(81), .4, .2)
# la cena
f(27.55, barre(.4, 1800, 200, 'baja'), .3); m(27.8, pad((53, 57, 60, 64), 1.9), .14); m(29.5, pad((48, 55, 60, 64), 1.6), .15); [m(t, piano(n, 3), .36, p) for t, n, p in ((27.85, 69, -.2), (28.3, 72, .2), (28.75, 65, 0), (29.2, 69, .2), (29.65, 67, -.2), (30.05, 72, .1), (30.4, 76, .2))]; f(29.35, pop(76), .25); f(29.75, crunch(9), .7, -.3)
# cierre de marca, completo
f(30.75, barre(.3, 400, 7000, 'sube'), .4); f(31.02, golpe(), .6); f(31.04, campana(79), .14); ritmo(31.0, 41.1); f(33.65, campana(84), .13); f(33.7, campana(91), .08); f(34.0, barre(.4, 700, 4000, 'nada'), .35); f(34.25, golpe(), .3); f(35.7, pop(76), .3); f(37.1, barre(.4, 700, 3500, 'baja'), .3); f(37.85, barre(.3, 1500, 5000, 'nada'), .25, .4); f(37.9, pop(79), .32, .4); f(38.12, pop(82), .32, .5); f(39.1, pop(86), .35, .4); f(40.0, golpe(), .4); f(40.02, pop(76), .4); f(40.14, pop(83), .4); f(40.9, pop(88), .25); m(41.2, pad((60, 64, 67, 72), 1.2), .14); m(41.2, campana(84, .9), .12)
X.voz('papasel', [(.25, 'pa0'), (4.3, 'pa1'), (8.5, 'pa2'), (12.5, 'pa3'), (15.75, 'pa4'), (18.1, 'pa5'), (20.55, 'pa6'), (24.4, 'pa7'), (27.95, 'pa8')]); X.voz('papasella', [(1.85, 'pm0'), (6.2, 'pm1'), (14.05, 'pm2'), (25.95, 'pm3')]); X.voz('cierre', [(31.0, 'ci0'), (34.1, 'ci1'), (40.0, 'ci2')]); X.guarda(sys.argv[1], vm=.19, celular=True)

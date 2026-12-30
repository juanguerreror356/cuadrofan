"""Banda del cierre de marca solo (11,6 s). Uso: python3 tools/motion/banda_cierre.py salida.wav"""
import sys
from sintes import *
D = 11.6; Z = -30.92; X = Mezcla(D); m = lambda t, *a, **k: X.m(t + Z, *a, **k); f = lambda t, *a, **k: X.f(t + Z, *a, **k)
AC = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (41, (57, 60, 65, 69)), (43, (59, 62, 67, 69))]; t, i, B = 31.0, 0, .5
while t < 41.05:
    r, c = AC[(i // 4) % 4]; m(t, bombo(), .75); m(t + B / 2, hat(), .3, .25); m(t + B / 2, bajo(r - 12, .24), .55)
    if i % 2: m(t, caja(), .22)
    if i % 2 == 0: [m(t + o, pluma(c[j] + 12), .18, p) for o, j, p in ((0, 0, -.4), (.375, 2, .4), (.625, 1, -.2), (.75, 3, .3))]
    t += B; i += 1
f(31.02, golpe(), .6); f(31.04, campana(79), .14); f(33.65, campana(84), .13); f(33.7, campana(91), .08); f(34.0, barre(.4, 700, 4000, 'nada'), .35); f(34.25, golpe(), .3); f(35.7, pop(76), .3); f(37.1, barre(.4, 700, 3500, 'baja'), .3); f(37.85, barre(.3, 1500, 5000, 'nada'), .25, .4); f(37.9, pop(79), .32, .4); f(38.12, pop(82), .32, .5); f(39.1, pop(86), .35, .4); f(40.0, golpe(), .4); f(40.02, pop(76), .4); f(40.14, pop(83), .4); f(40.9, pop(88), .25); m(41.2, pad((60, 64, 67, 72), 1.2), .14); m(41.2, campana(84, .9), .12)
X.voz('cierre', [(.08, 'ci0'), (3.18, 'ci1'), (9.08, 'ci2')]); X.guarda(sys.argv[1], vm=.19, celular=True)

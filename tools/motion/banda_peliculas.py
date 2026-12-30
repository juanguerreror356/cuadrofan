"""Banda sonora de «La película que tiene en la cabeza». Uso: python3 tools/motion/banda_peliculas.py salida.wav"""
import sys
from sintes import *
X = Mezcla(33.0); m, f = X.m, X.f
# la cara: reloj y nada más
for i in range(6): f(.12 + i * .5, clic(), .5 if i % 2 else .32, .3)
# hacia el ojo: corazón cada vez más rápido y todo sube
t, d = 2.45, .62
while t < 5.35: f(t, bombo(), .75); f(t + .16, bombo(), .5); t += d; d *= .86
f(2.7, barre(2.8, 90, 7000, 'sube'), .95); m(2.6, pad((38, 45, 50), 3.0), .16); f(4.1, coro((62, 65, 69), 1.4), .10)
# tráiler: golpes, cuerdas de tensión y metales
for tt, n in ((5.52, 26), (6.22, 26), (10.02, 24), (10.5, 24), (13.62, 22), (16.3, 26)): f(tt, braam(n), .62); f(tt, golpe(), .8)
RE = (62, 62, 65, 62, 69, 62, 67, 65)
for i in range(int((9.45 - 5.8) / .17)): m(5.8 + i * .17, arco(RE[i % 8] - 12), .32 if i % 4 else .5, (-.3, .3)[i % 2])
for i in range(5): m(5.8 + i * .68, bajo(26 if i < 3 else 24, .6), .55)
f(7.42, campana(86), .32); f(7.44, coro((74, 78, 81), .95), .13); f(8.45, arco(50, .3), .9); f(8.62, arco(49, .4), 1.0); [f(8.82 + i * .07, clic(), .25) for i in range(3)]
f(9.45, barre(.6, 500, 3000, 'sube'), .35); [f(9.5 + i * .075, pop(70 + i * 4), .22, (-.5, .5)[i % 2]) for i in range(7)]; f(10.03, pop(96), .5)
# husky: ópera trágica
for i, n in enumerate((60, 63, 67, 72, 70, 67, 63)): m(10.15 + i * .3, piano(n, 1.8), .30, -.2)
m(10.1, pad((48, 55, 60, 63), 2.5), .15); f(12.1, aullido(), .62); f(12.62, barre(.5, 2500, 90, 'nada'), .7); f(13.0, golpe(), .55)
[f(10.4 + i * .41, pop(88 + (i * 5) % 9), .09, (-.7, .7)[i % 2]) for i in range(6)]
# gato: capo
for i in range(4): m(13.2 + i * .62, bajo(34 if i % 2 else 29, .5), .85); m(13.51 + i * .62, pluma((65, 68, 72, 70)[i], .5), .34, .3)
for i in range(16): m(13.65 + i * .115, pluma(77 if i < 8 else 75, .2), .07 + .008 * (i % 8), -.4)
f(14.12, campana(95, .8), .10); f(15.6, barre(.42, 700, 5200, 'nada'), 1.1)
# persecución y frenazo
for i in range(11):
    t = 15.95 + i * .125; m(t, hat(), .5, .3); m(t, arco(RE[i % 8], .1), .36)
    if i % 2 == 0: m(t, bombo(), .75)
    if i % 4 == 2: m(t, caja(), .5)
f(17.3, raya(), .8); [m(x, piano(n, 2.4), .42) for x, n in ((17.95, 69), (18.35, 68), (18.75, 65), (19.15, 64))]; m(17.95, piano(45, 2.6), .35)
# todo se deshace en puntos y vuelve la calma
f(19.5, barre(1.5, 1500, 9000, 'nada'), .5); [f(19.6 + i * .055, campana(84 + (i * 7) % 24, .7), .035 + .02 * (i % 3), np.sin(i)) for i in range(26)]
AC = [(48, (60, 64, 67)), (43, (59, 62, 67)), (45, (60, 64, 69)), (41, (60, 65, 69))]
for i in range(5): r, a = AC[i % 4]; t = 20.0 + i * .82; m(t, piano(r, 2.4), .34); [m(t + .02 + j * .1, piano(n, 2.0), .26, (-.3, 0, .3)[j]) for j, n in enumerate(a)]
m(20.0, pad((60, 64, 67, 72), 4.2), .10); f(22.3, barre(1.85, 300, 9000, 'sube'), .75); [f(22.4 + i * .06, campana(79 + (i * 5) % 26, .6), .03, np.cos(i)) for i in range(28)]
f(24.1, golpe(), .85); f(24.12, campana(84), .2); f(24.14, campana(91), .12); f(24.35, barre(.9, 400, 2600, 'nada'), .35); [f(24.95 + i * .13, pop(72 + 3 * i), .28, (-.5, .5, -.5, .5)[i]) for i in range(4)]
B = .5
for i in range(int((32.0 - 24.12) / B)):
    t = 24.12 + i * B; r, a = AC[(i // 4) % 4]; m(t, bombo(), .75); m(t + B / 2, hat(), .34, .25); m(t + B / 4, hat(), .1, -.3); m(t + B / 2, bajo(r - 12, .24), .6)
    if i % 2: m(t, caja(), .26)
    if i % 4 == 0: m(t, pad(tuple(n for n in a), 2.1), .06)
    for j, (o, k) in enumerate(((0, 0), (.75 * B, 2), (1.25 * B, 1), (1.5 * B, 2)) if i % 2 == 0 else ()): m(t + o, pluma(a[k] + 12), .17, (-.4, .4)[j % 2])
f(26.55, pop(76), .55); f(26.63, pop(83), .5); [f(26.75 + i * .05, pop(84 + (i * 3) % 14), .10, np.sin(i * 2)) for i in range(14)]; f(28.4, pop(74), .35); f(29.2, clic(), .9); f(29.24, campana(88, 1.2), .22); f(29.32, campana(93, 1.2), .18)
f(29.95, barre(.45, 700, 3600, 'baja'), .45); f(30.1, golpe(), .4); f(30.5, pop(79), .3); f(30.7, pop(84), .3); m(32.1, pad((60, 64, 67, 72), .85), .16); f(32.1, golpe(), .3); f(32.1, campana(84), .14)
X.voz('pelis', [(.30, 'pz0'), (2.55, 'pz1'), (5.98, 'pz2'), (10.2, 'pz3'), (13.35, 'pz4'), (16.0, 'pz5'), (19.95, 'pz6'), (22.5, 'pz7'), (26.3, 'pz8')])
X.guarda(sys.argv[1], eco=(2.4, 19.4))

"""Banda sonora de «Más fotos de él que tuyas». Uso: python3 tools/motion/banda_masfotos.py salida.wav"""
import sys
from sintes import *
D = 31.4; X = Mezcla(D); m, f = X.m, X.f; B = .5
AC = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (41, (57, 60, 65, 69)), (43, (59, 62, 67, 69))]
def ritmo(a, b, i0=0, lleno=True):
    i = i0; t = a
    while t < b - .05:
        r, c = AC[(i // 4) % 4]; m(t, bombo(), .75); m(t + B / 2, hat(), .32, .25); m(t + B / 4, hat(), .1, -.3); m(t + B / 2, bajo(r - 12, .24), .6)
        if i % 2: m(t, caja(), .24)
        if i % 4 == 0: m(t, pad(c[:3], min(2.2, b - t + .2)), .06)
        if lleno and i % 2 == 0: [m(t + o, pluma(c[k] + 12), .18, p) for o, k, p in ((0, 0, -.4), (.375, 2, .4), (.625, 1, -.2), (.75, 3, .3))]
        i += 1; t += B
ritmo(.12, 7.0); ritmo(17.98, 28.4, 0); ritmo(28.48, 30.9, 0)
# la ventana y el celular: solo piano
[m(7.1 + i * .55, piano(n, 2.6), .34, (-.2, .2)[i % 2]) for i, n in enumerate((69, 64, 60, 65, 64, 57, 62, 60, 59, 57))]; m(7.1, pad((57, 60, 64), 2.6), .1); m(9.6, pad((53, 57, 60), 2.2), .1); m(11.6, pad((45, 52, 57), 3.2), .12); [m(t, piano(n, 3), .3) for t, n in ((12.0, 57), (12.9, 64), (13.6, 62))]
[m(14.8 + i * .4, pluma(n), .32, (-.3, .3)[i % 2]) for i, n in enumerate((60, 64, 67, 71, 72, 71, 72, 76))]
# efectos, pegados a la imagen
[f(.05 + i * .07, clic(), .16 + .05 * (i % 3), (-.5, 0, .5)[i % 3]) for i in range(22)]
for t, p in ((2.55, 0), (3.78, -.3), (5.05, .3), (6.95, .4)): f(t, barre(.4, 700, 4200, 'nada'), .42, p)
[f(2.95 + i * .2, pop(70 - 4 * i), .22, .3) for i in range(3)]; f(4.12, barre(.95, 250, 5200, 'sube'), .55); [f(4.2 + i * .2, bombo(), .5) for i in range(4)]; f(5.0, golpe(), .5)
[f(5.38 + i * .15, raya(.12), .3, (-.2, .2)[i % 2]) for i in range(8)]
f(9.9, barre(1.0, 300, 3000, 'nada'), .4); [f(10.0 + i * .055, pop(76 + (i * 5) % 17), .09, np.sin(i)) for i in range(18)]; f(11.75, barre(.6, 3000, 90, 'baja'), .5); f(11.8, golpe(), .55); f(12.85, pop(72), .3)
f(14.45, barre(.45, 500, 3500, 'nada'), .4)
for t, p in ((15.33, -.5), (15.93, .5)): f(t, barre(.35, 900, 3500, 'baja'), .32, p); f(t + .12, pop(79), .25, p)
f(17.0, barre(.72, 250, 9000, 'sube'), .6); f(17.98, golpe(), .85); f(18.0, campana(76), .17); f(18.06, campana(83), .11)
f(20.02, pop(76), .4); f(20.14, pop(83), .45); f(20.72, barre(.95, 700, 4200, 'baja'), .4); f(21.5, golpe(), .45); f(22.45, barre(.5, 600, 2600, 'nada'), .3); f(23.72, golpe(), .3); f(23.6, pop(67), .3, .3); f(24.05, barre(.3, 800, 3000, 'nada'), .3, .5); [f(24.1 + i * .11, clic(), .4, .4) for i in range(4)]
f(26.5, pop(76), .5); f(26.58, pop(83), .45); [f(26.7 + i * .05, pop(84 + (i * 3) % 14), .09, np.sin(i * 2)) for i in range(14)]; f(28.45, barre(.45, 700, 3600, 'baja'), .4); f(28.65, golpe(), .35); f(28.85, pop(79), .28); f(29.5, pop(84), .28); m(30.98, pad((60, 64, 67, 72), .42), .12); m(30.98, campana(84, .42), .1)
# abre con el cuadro listo, que se deshace en fotos
f(.02, campana(83), .1); f(.3, barre(.5, 6000, 500, 'baja'), .35); f(.76, golpe(), .4); f(.78, pop(79), .3)
# un respiro de silencio antes de que aparezca el dibujo
a, b, r = int(17.72 * SR), int(17.96 * SR), int(.02 * SR); g = np.ones(X.n); g[a:b] = 0; g[a - r:a] = np.linspace(1, 0, r); g[b:b + r] = np.linspace(0, 1, r); X.M *= g[:, None]
X.voz('masfotos', [(.15, 'mf0'), (2.75, 'mf1'), (3.95, 'mf2'), (5.25, 'mf3'), (7.25, 'mf4'), (9.5, 'mf5'), (14.8, 'mf6'), (17.2, 'mf7'), (19.4, 'mf8'), (22.7, 'mf9'), (26.2, 'mf10')]); X.guarda(sys.argv[1], vm=.19, celular=True)

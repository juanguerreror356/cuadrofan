"""«Él es Lupito»: voz con aire entre frases y un piano despacio. Uso: python3 tools/motion/banda_lupito.py salida.wav"""
import sys
from sintes import *
D = 48.5; X = Mezcla(D); m = X.m
def fieltro(n, d=3.6): t = T(d); f = hz(n); y = sum(np.sin(2 * np.pi * f * k * (1 + .0003 * k * k) * t) * np.exp(-t * (.9 + .75 * k)) / k ** 1.9 for k in range(1, 6)); return fil(y, 'low', 1500) * (1 - np.exp(-t * 90)) * np.minimum(1, (d - t) / .4)
# re mayor, cuatro acordes de cuatro segundos; la melodía entra cuando la historia cambia
AC = [(38, (57, 62, 66)), (35, (54, 62, 66)), (43, (55, 59, 62)), (45, (57, 61, 64))]; ME = {5: 78, 6: 76, 7: 73, 8: 74, 9: 71, 10: 74}
for i in range(11):
    t = .1 + i * 4; r, a = AC[i % 4] if i < 10 else AC[0]; m(t, fieltro(r, 4.6), .55); m(t + .02, fieltro(r + 12, 4.2), .25)
    for j, n in enumerate(a if i < 10 else (57, 62, 66)): m(t + .5 + j * .75, fieltro(n + rng.integers(0, 1)), .34 + .03 * j, (-.25, .05, .25)[j])
    if i in ME: m(t + 1.0, fieltro(ME[i], 4), .26, .15)
    if i >= 5: m(t, pad((r + 12, a[0], a[1]), 4.6), .05)
m(44.1, fieltro(50, 4), .4); m(44.2, fieltro(74, 4), .2)
X.voz('lupito', [(1.2, 'lu0'), (4.5, 'lu1'), (13.1, 'lu2'), (20.3, 'lu3'), (28.4, 'lu4'), (35.3, 'lu5'), (40.6, 'lu6')]); X.guarda(sys.argv[1], vm=.15, sala=.22)

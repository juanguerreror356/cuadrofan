"""Banda sonora de «En este pueblo». Todo original: ni el audio ni la música del meme. Uso: python3 tools/motion/banda_pueblo.py salida.wav"""
import sys
from sintes import *
D = 28.2; X = Mezcla(D); m, f = X.m, X.f; B = 60 / 122
def marim(n, d=.5): t = T(d); h = hz(n); return (np.sin(2 * np.pi * h * t) + .35 * np.sin(2 * np.pi * h * 3.93 * t) * np.exp(-t * 22)) * np.exp(-t * 8) * np.minimum(1, t * 700)
def guacha(): t = T(.09); return fil(ruido(.09)[:len(t)], 'high', 5200) * np.exp(-t * 38)
def tambora(k=1): t = T(.3); return np.sin(2 * np.pi * (78 * t + 60 / 22 * (1 - np.exp(-22 * t)))) * np.exp(-11 * t) * k
def pisada(): t = T(.05); return fil(ruido(.05)[:len(t)], 'band', [900, 4200]) * np.exp(-t * 95)
def grillo(): t = T(.5); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > .1) * np.sin(np.pi * t / .5)
AC = [(38, (62, 65, 69)), (38, (62, 65, 69)), (43, (62, 67, 70)), (45, (61, 64, 69))]
def cumbia(a, b, i0=0, mel=True, k=1):
    i, t = i0, a
    while t < b - .04:
        r, c = AC[(i // 4) % 4]; m(t, tambora(.9 if i % 2 == 0 else .6), .8 * k); m(t + B / 2, tambora(.4), .5 * k, .2)
        for o, g in ((0, .35), (B / 2, .5), (.75 * B, .3)): m(t + o, guacha(), g * .45 * k, .3)
        m(t, bajo(r - 0 if i % 2 == 0 else r + 7, .3), .55 * k); 
        if mel: [m(t + o, marim(c[j] + 12), .3 * k, p) for o, j, p in ((B / 2, 0, -.35), (.75 * B, 1, .1), (B, 2, .35))]
        i += 1; t += B
cumbia(.1, 14.7); cumbia(19.25, 27.4, 0)
m(.0, pad((50, 57, 62), 14.6), .05); [f(x, grillo(), .05, p) for x, p in ((.2, -.7), (1.6, .7), (4.4, -.6), (8.0, .7), (14.9, -.6), (15.9, .6), (16.8, -.7), (18.2, .6))]
i = 0
while i / 3.05 < 15: f(i / 3.05, pisada(), .5, (-.2, .2)[i % 2]); i += 1
f(14.75, raya(.45), .7); f(15.0, golpe(), .35); [m(x, piano(n, 2.6), .4) for x, n in ((15.35, 69), (15.95, 68), (16.55, 65), (17.4, 62))]; m(15.3, pad((50, 53, 57), 3.6), .10)
f(17.0, pop(62), .4); f(17.05, barre(.5, 900, 3000, 'baja'), .25); f(18.35, pop(58), .3)
f(18.75, barre(.5, 500, 7000, 'sube'), .5); f(19.22, golpe(), .85); [f(19.24 + j * .05, campana(74 + (0, 4, 7, 12, 16)[j]), .16, (-.4, .4)[j % 2]) for j in range(5)]; f(20.0, barre(1.4, 300, 4500, 'nada'), .5); f(21.4, golpe(), .4)
[(f(22.4 + j * .28, barre(.3, 900, 3600, 'nada'), .3, (-.5, .5)[j]), f(22.7 + j * .28, pop(79 + 4 * j), .3)) for j in range(2)]; f(25.0, barre(.45, 700, 3600, 'baja'), .4); f(25.1, golpe(), .35); f(25.4, pop(79), .28); f(25.85, pop(84), .28); m(27.45, pad((62, 66, 69, 74), .7), .14); f(27.45, campana(86, .7), .12); f(27.45, golpe(.7), .3)
X.voz('pueblo', [(.3, 'pu0'), (2.95, 'pu1'), (5.35, 'pu2'), (7.55, 'pu3'), (9.55, 'pu4'), (12.45, 'pu5'), (14.95, 'pu6'), (17.0, 'pu7')]); X.voz('pueblofin', [(19.0, 'pf0'), (22.4, 'pf1')]); X.guarda(sys.argv[1], vm=.2)

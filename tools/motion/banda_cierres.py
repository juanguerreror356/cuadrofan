"""Bandas de los cinco cierres con personalidad. Uso: python3 tools/motion/banda_cierres.py ESTILO t.json voz.json salida.wav"""
import json, sys
from sintes import *
ES, tj, vj, out = sys.argv[1:5]; TT = json.load(open(tj)); J = json.load(open(vj)); D = TT.pop('fin'); X = Mezcla(D); m, f = X.m, X.f; W = lambda k, i: TT[k] + J[k]['w'][i][1] - J[k]['a']
AC = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (41, (57, 60, 65, 69)), (43, (59, 62, 67, 69))]
def ritmo(a, b, B=.5, k=1, tono=0):
    t, i = a, 0
    while t < b - .05:
        r, c = AC[(i // 4) % 4]; m(t, bombo(), .75 * k); m(t + B / 2, hat(), .3 * k, .25); m(t + B / 2, bajo(r - 12 + tono, .24), .55 * k)
        if i % 2: m(t, caja(), .22 * k)
        if i % 2 == 0: [m(t + o * B / .5, pluma(c[j] + 12 + tono), .18 * k, p) for o, j, p in ((0, 0, -.4), (.375, 2, .4), (.625, 1, -.2), (.75, 3, .3))]
        t += B; i += 1
def cola(t): f(t, golpe(), .4); f(t + .04, pop(79), .3); f(t + .16, pop(86), .3); m(D - 1.25, pad((60, 64, 67, 72), 1.2), .14); m(D - 1.25, campana(84, .9), .12)
def kit(h, s): f(h - .08, barre(.3, 1500, 5000, 'nada'), .28, .3); f(h, pop(79), .32, .4); f(h + .2, pop(82), .32, .5); f(s, pop(86), .36, .4)
def aplauso(d, k=1): t = T(d); y = fil(ruido(d)[:len(t)], 'band', [500, 3200]) * (.7 + .3 * np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * .9 * t)); return y * np.minimum(1, t * 3) * np.minimum(1, (d - t) * 3) * k
def tabla(): t = T(.3); return (np.sin(2 * np.pi * (190 * t - 120 * t * t)) + .5 * fil(ruido(.3)[:len(t)], 'band', [600, 2600])) * np.exp(-t * 22)
def cicaja():
    ab, ho, st = W('cj1', 2) + .42, W('cj2', 5), W('cj2', 12); ritmo(.05, TT['cj1'] - .1); f(.05, golpe(), .5); f(W('cj0', 8), campana(84), .12); f(TT['cj1'] - .2, barre(.35, 3000, 200, 'baja'), .35); f(TT['cj1'] + .15, golpe(), .5)
    [f(TT['cj1'] + .35 + i * .055, caja(), .1 + .012 * i) for i in range(int((ab - TT['cj1'] - .35) / .055))]; f(ab, golpe(), .95); f(ab, barre(.8, 6000, 400, 'baja'), .5); [f(ab + .04 + i * .05, pop(72 + (i * 5) % 19), .13, np.sin(i * 2)) for i in range(16)]; [m(ab, campana(n), .12) for n in (72, 76, 79, 84)]; ritmo(ab, D - 1.3, .5, 1.05); kit(ho, st); [f(st + .1 + i * .085, tabla(), .5, np.sin(i * 1.7)) for i in range(7)]; cola(TT['cj3'])
def cicine():
    ar = W('cp2', 2) + .25; cs = W('cp3', 5); m(.05, braam(26, 2.6), .8); m(.3, pad((38, 45, 50), 5.4), .16); f(TT['cp1'], barre(.55, 1500, 6500, 'nada'), .4); f(TT['cp1'] + .5, campana(96, .8), .12); m(TT['cp1'], braam(28, 2.0), .55)
    [m(TT['cp2'] + i * .125, arco(45 + (i % 4) * 3, .14), .16 + .012 * i) for i in range(int((ar - TT['cp2']) / .125))]; [f(TT['cp2'] + .2 + i * .17, tabla(), .8, (-.6, .6, -.3, .3)[i]) for i in range(4)]; f(ar - .75, barre(.75, 200, 8000, 'sube'), .5); f(ar, golpe(2), 1.0); m(ar, braam(31, 3.0), .9)
    m(ar, coro((55, 62, 67, 71), 3.6), .14); [m(ar + i * .5, bombo(), .7) for i in range(7)]; f(cs, golpe(2), .8); [m(cs, campana(n, 2.4), .13) for n in (67, 71, 74, 79)]; h = TT['cp4']; f(h - .1, barre(.3, 2000, 200, 'baja'), .3); [m(h + .1 + i * .27, pluma((60, 67, 64, 67)[i % 4], .4), .34, (-.3, .3)[i % 2]) for i in range(12)]; kit(W('cp4', 4), W('cp4', 10)); ritmo(TT['cp5'], D - 1.2, .5, .8); cola(TT['cp5'])
def cigato():
    ya = W('cg3', 3); L = (43, 47, 50, 52, 53, 52, 50, 47, 48, 52, 55, 57, 50, 54, 57, 60); t, i = .1, 0      # jazz de oficina
    while t < ya - .1:
        m(t, bajo(L[i % 16] - 12, .4), .6); m(t + .3, hat(), .22, .3); m(t, hat(), .12, -.3)
        if i % 4 == 1: [m(t + .02 * j, piano(n, 1.2), .15, -.2) for j, n in enumerate((59, 62, 66, 69))]
        if i % 4 == 2: m(t, caja(), .1)
        t += .46; i += 1
    f(.35, barre(.35, 600, 3000, 'nada'), .3); f(.45, golpe(), .35)
    for k in ('cg1', 'cg2'): f(TT[k] - .02, clic(), .8); f(TT[k], barre(.3, 900, 3500, 'baja'), .3); f(TT[k] + .05, pop(72), .3)
    kit(W('cg2', 8), W('cg2', 16)); f(ya - .7, raya(.6), .16, .4); f(ya - .02, barre(.4, 1800, 300, 'baja'), .3, .5); g = T(.7); vidrio = fil(ruido(.7)[:len(g)], 'high', 3500) * np.exp(-g * 9) + sum(np.sin(2 * np.pi * q * g) * np.exp(-g * d) for q, d in ((3100, 14), (4270, 18), (5230, 11), (6900, 20))) * .3; f(ya + .38, vidrio, .85, .5); f(ya + .38, golpe(), .4); cola(TT['cg3'])
def cigol():
    go = W('cf2', 12) + .06; f(0, aplauso(D), .16); g = T(.55); pito = np.sin(2 * np.pi * (2350 * g + 14 * np.sin(2 * np.pi * 32 * g))) * np.minimum(1, g * 60) * np.minimum(1, (.55 - g) * 30); f(.0, pito, .16); t, i = .1, 0
    while t < D - 1.2:
        m(t, bombo(), .8); [m(t + .125 * q, tabla(), k, p) for q, k, p in ((1, .3, -.4), (2, .5, .4), (3, .34, -.2))]; m(t + .25, bajo(45 if i % 4 < 2 else 41, .2), .5); m(t + .375, hat(), .3, .3)
        if i % 4 == 0: [m(t + o, arco(n, .22), .2) for o, n in ((0, 69), (.25, 72), (.5, 76), (.75, 72))]
        t += .5; i += 1
    f(W('cf0', 3), golpe(), .6); f(TT['cf1'], barre(.35, 600, 4000, 'nada'), .35); [f(W('cf1', q) + .1, pop(p), .35) for q, p in ((0, 72), (4, 76), (7, 79))]; kit(W('cf2', 3), W('cf2', 11)); f(go - .42, barre(.42, 300, 7000, 'sube'), .6); f(go, golpe(), 1.0); f(go - .1, aplauso(2.6), .75); [f(go + .1 + i * .06, pop(74 + (i * 7) % 20), .12, np.sin(i)) for i in range(18)]; cola(TT['cf3'])
def cisueno():
    m(.1, pad((49, 56, 61, 65), D - .4), .1); N = (77, 73, 68, 73, 75, 72, 68, 72, 73, 70, 65, 70, 72, 68, 63, 68); [m(1.3 + i * .36, campana(N[i % 16] , 1.6), .1 + .02 * (i % 4 == 0), (-.35, .35)[i % 2]) for i in range(int((D - 2.6) / .36))]; [m(1.3 + i * 1.44, piano(n - 12, 3), .3) for i, n in enumerate((61, 60, 58, 56, 61, 60, 58, 56)) if 1.3 + i * 1.44 < D - 1.4]
    f(.1, barre(1.0, 300, 900, 'nada'), .2); f(TT['cs1'] - .1, barre(.8, 600, 3000, 'nada'), .22); [f(W('cs1', 8) + i * .06, campana(84 + (i * 5) % 14, .8), .05, np.sin(i)) for i in range(8)]; f(TT['cs2'] - .1, barre(.9, 300, 1600, 'nada'), .28); kit(W('cs2', 12), W('cs2', 20)); f(TT['cs3'], pop(79), .28); m(D - 1.25, campana(85, 1.1), .12); m(D - 1.25, campana(77, 1.1), .1)
dict(cicaja=cicaja, cicine=cicine, cigato=cigato, cigol=cigol, cisueno=cisueno)[ES](); X.voz(ES, [(t, k) for k, t in TT.items()]); X.guarda(out, vm=.17 if ES != 'cicine' else .22, celular=True)

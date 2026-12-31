"""Bandas de las historias del FPC. Uso: python3 tools/motion/banda_fpc.py lista|herencia|abuelo|estrellas tiempos.json salida.wav"""
import json, sys
from sintes import *
N, tj, out = sys.argv[1:4]; J = json.load(open(tj)); D = J['fin']; X = Mezcla(D); m, f = X.m, X.f; V = {q['k']: q for q in J['f']}; t0 = lambda k: V[k]['t']; t1 = lambda k: V[k]['t'] + V[k]['d']; wd = lambda k, i: V[k]['w'][i][1]
def tabla(): t = T(.3); return (np.sin(2 * np.pi * (190 * t - 120 * t * t)) + .5 * fil(ruido(.3)[:len(t)], 'band', [600, 2600])) * np.exp(-t * 22)
def grito(d, k=1): t = T(d); return fil(ruido(d)[:len(t)], 'band', [450, 3200]) * (.7 + .3 * np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * .9 * t)) * np.minimum(1, t * 6) * np.minimum(1, (d - t) * 3) * k
def murga(a, b, r=45, k=1, B=.46):      # bombo de barra y redoblante
    t, i = a, 0
    while t < b - .05:
        m(t, bombo(), .85 * k); [m(t + B / 4 * q, tabla(), g * k, p) for q, g, p in ((1, .28, -.4), (2, .5, .4), (3, .34, -.2))]; m(t + B / 2, bajo(r if i % 4 < 2 else r - 4, .2), .5 * k); m(t + B * .75, hat(), .3 * k, .3)
        if i % 2 == 0: [m(t + o * B, arco(r + 24 + n, .16), .17 * k) for o, n in ((0, 0), (.5, 3), (1, 7), (1.5, 3))]
        t += B; i += 1
def acord(ns, d=.22): return sum(arco(n, d) for n in ns) / len(ns) ** .5
def guach(): t = T(.09); return fil(ruido(.09)[:len(t)], 'high', 4200) * np.exp(-t * 34)
def vallenato(a, b, k=1, B=.42):      # acordeón, caja y guacharaca
    t, i = a, 0; AC = ((60, 64, 67), (60, 64, 67), (65, 69, 72), (62, 67, 71)); ME = (76, 79, 84, 83, 79, 76, 77, 81, 84, 81, 79, 77, 74, 79, 83, 79)
    while t < b - .05:
        c = AC[(i // 4) % 4]; m(t, bajo(c[0] - 24, .26), .6 * k); m(t + B / 2, bajo(c[2] - 24, .2), .4 * k); [m(t + B * q, guach(), g * k, .35) for q, g in ((0, .5), (.33, .28), (.66, .4))]; m(t + B / 2, acord(c, .15), .22 * k, -.2); m(t + B * .66, tabla(), .32 * k, -.3); m(t, tabla(), .2 * k, .2); m(t, arco(ME[i % 16], .2), .2 * k, .15); m(t + B / 2, arco(ME[(i * 3 + 2) % 16], .13), .13 * k, .15); t += B; i += 1
def tiza(): t = T(.28); return fil(ruido(.28)[:len(t)], 'band', [2200, 5200]) * (np.random.default_rng(3).random(12).repeat(len(t) // 12 + 1)[:len(t)]) * np.minimum(1, (.28 - t) * 12)
if N == 'lista':
    P = [('li1', 'lm'), ('li2', 'ln'), ('li3', 'la'), ('li4', 'lj'), ('li5', 'ls'), ('li6', 'lc'), ('li7', 'li8'), ('li9', 'lb')]; [f(.02 + i * .07, campana(88 + 7 * (i % 2), .5), .1) for i in range(7)]; f(.05, golpe(), .3)
    for n, (a, b) in enumerate(P):
        z = t0(P[n + 1][0]) if n < 7 else t0('liz'); f(t0(a) - .02, tiza(), .3, -.3)
        if a == 'li7': [f(t1('li7') + .3 + i * .16 + (i // 3) * .2, campana(103, .12), .06, .5) for i in range(6)]; m(t0(b), bajo(38, .8), .5)
        else: f(t0(b) - .12, barre(.2, 500, 5000, 'sube'), .3); f(t0(b) - .04, golpe(), .75)
        f(t0(b) + .05, grito(min(1.6, z - t0(b))), .3 if a != 'li7' else .06); murga(t0(b), z - .12, (45, 43, 41, 48, 45, 43, 38, 46)[n], .62 if a in ('li3', 'li7') else .95); f(t1(b), pop(88), .3, .4)
    murga(t0('liz'), wd('liz', 6) - .1, 45, .4); q = wd('liz', 6); f(q - .1, golpe(), .7); f(q, grito(D - q), .5); murga(q, D, 48, 1.05); [f(q + i * .07, pop(74 + i * 2), .2, np.sin(i)) for i in range(8)]
if N == 'herencia':
    b = t0('he3') + .86; f(0, fil(ruido(b), 'band', [900, 7000]), .045); [m(t, piano(n, 2.6), .3) for t, n in ((.05, 57), (.95, 64), (1.9, 60), (2.15, 55), (3.0, 62), (3.4, 53), (4.4, 60))]; m(.05, pad((45, 52, 57), b), .08); f(-.0 + .02, pop(70), .3)
    for t in (wd('he0', 5) + .12, wd('he1', 3) + .1): f(t, golpe(), .55); f(t, raya(.2), .2)
    f(t0('he2') + .1, golpe(2), .6); f(t0('he2') + .1, fil(ruido(1.6), 'low', 240) * np.exp(-T(1.6) * 2.4), 1.2); f(b - .7, barre(.7, 200, 8000, 'sube'), .45); f(b, golpe(2), 1); f(b + .13, golpe(), .7); d = t0('he4') - .08; f(b, grito(d - b), .6); murga(b, d, 45, 1.1)
    f(d, raya(.35), .4); g = t0('he5') - .08; [m(d + .4 + i * .44, bajo((43, 47, 50, 47)[i % 4] - 5, .3), .45) for i in range(int((g - d - .4) / .44))]; f(wd('he4', 4), golpe(), .4); f(wd('he4', 4), pop(66), .4)
    h = t0('he6') - .08; [m(g + i * .36, campana((76, 79, 84, 79, 77, 81, 84, 81)[i % 8], .8), .09, (-.3, .3)[i % 2]) for i in range(int((h - g) / .36))]; f(wd('he5', 3), grito(.9), .3); f(wd('he5', 3), pop(84), .35)
    i_ = t0('he7') - .08; f(h, fil(ruido(i_ - h), 'band', [900, 7000]), .05); m(h, pad((41, 48, 53), i_ - h), .09); murga(wd('he6', 7) - .05, i_, 41, .7); f(wd('he6', 7), grito(i_ - wd('he6', 7)), .3)
    j = t0('he8') - .08; [m(t, piano(n, 2.6), .34) for t, n in ((i_, 57), (i_ + .7, 60), (i_ + 1.4, 64), (i_ + 2.1, 62), (i_ + 2.8, 55))]; [f(i_ + .25 + k * .72, tabla(), .22) for k in range(4)]
    re = wd('he8', 3) - .05; f(j, barre(.3, 600, 3800, 'nada'), .3); f(j + .16, pop(76), .3, .4); f(re - .5, barre(.5, 300, 8000, 'sube'), .45); f(re, golpe(2), .8); [m(re, campana(n, 2.4), .12) for n in (69, 73, 76, 81)]; fi = t0('hez') - .08; m(re, coro((57, 61, 64, 69), fi - re), .09); [m(re + i * .92, bombo(), .55) for i in range(int((fi - re) / .92) + 1)]; [m(re + i * .46, piano((69, 73, 76, 73, 71, 74, 78, 74)[i % 8], 1.6), .24) for i in range(int((fi - re) / .46))]; f(re, grito(2.4), .22)
    f(fi, pop(64), .3); [m(fi + .1 + i * .5, pluma((60, 64, 57, 60)[i % 4], .4), .3) for i in range(4)]; f(fi + .7, fil(ruido(1.2), 'low', 900) * np.exp(-T(1.2) * 1.5), .3)
if N == 'abuelo':
    b, c, d, e, h = (t0(k) - .07 for k in ('ab5', 'ab6', 'ab7', 'ab8', 'ab9')); vallenato(.05, b, .42); f(.03, pop(72), .3)
    for i in range(3): f(.5 + i * 2.1, fil(ruido(1.0), 'low', 420) * np.sin(np.pi * T(1.0)) ** 2, .32)      # ronquido
    for k in ('ab1', 'ab3'): f(t0(k) - .1, barre(.22, 700, 4000, 'nada'), .3); f(t0(k), pop(76), .3, -.4)
    for k in ('ab2', 'ab4'): f(t0(k) - .03, golpe(), .7); f(t0(k), bajo(33, .6), .5)
    f(t0('ab3') + .1, fil(ruido(1.6), 'band', [1800, 6500]) * .5, .1); f(b, barre(1.6, 300, 1500, 'nada'), .26); m(b, pad((45, 52), c - b), .07); [m(b + .2 + i * .5, clic(), .4, .3) for i in range(int((c - b - .3) / .5))]
    z = wd('ab5', 6); f(z, fil(ruido(c - z), 'band', [1200, 3400]) * (.6 + .4 * np.sin(2 * np.pi * 7 * T(c - z)))[:len(fil(ruido(c - z), 'band', [1200, 3400]))], .05); f(c - .45, barre(.45, 200, 9000, 'sube'), .5)
    f(c, golpe(2), 1); f(c + .25, golpe(), .7); f(c, grito(d - c), .7); vallenato(c, d, 1.25, .34); [f(c + i * .06, pop(74 + (i * 7) % 20), .16, np.sin(i)) for i in range(18)]
    f(d, raya(.3), .45); f(wd('ab7', 1) - .1, golpe(), .3); f(d + .9, fil(ruido(1.0), 'low', 420) * np.sin(np.pi * T(1.0)) ** 2, .35)
    re = wd('ab8', 6) - .05; [m(e + i * .42, pluma((64, 67, 72, 67)[i % 4], .5), .24) for i in range(int((re - e) / .42))]; f(re - .5, barre(.5, 300, 8000, 'sube'), .45); f(re, golpe(2), .8); [m(re, campana(n, 2.4), .12) for n in (72, 76, 79, 84)]; f(re, grito(2), .2); vallenato(re, h, .6); f(h + .45, golpe(), .4); f(h + .05, barre(.35, 600, 3000, 'nada'), .3); vallenato(h, D, .5); f(wd('abz', 8) + .15, campana(96, 1.0), .14, .3)
if N == 'estrellas':
    H = [t0(f'es{i}') for i in range(10)]; R = (38, 38, 41, 43, 45, 43, 41, 38, 36); AC = ((50, 57, 62, 65), (50, 57, 62, 65), (53, 60, 65, 69), (55, 58, 62, 67), (57, 60, 64, 69), (55, 58, 62, 67), (53, 60, 65, 69), (50, 57, 62, 65), (48, 55, 60, 64)); fin = H[9] - .15
    def tom(k=62): t = T(.5); return np.sin(2 * np.pi * (k * t + 40 / 18 * (1 - np.exp(-18 * t)))) * np.exp(-7 * t) + .25 * fil(ruido(.5)[:len(t)], 'band', [300, 1800]) * np.exp(-t * 30)
    for i in range(9):
        a, b = H[i], H[i + 1] if i < 8 else fin; f(max(0, a - .42), barre(.42, 200, 7000, 'sube'), .42 if i else .2); f(a - .02, golpe(1.8), .8); m(a, braam(R[i] - 12, min(2.4, b - a + .5)), .42); m(a, coro(AC[i], b - a + .3), .1); m(a, pad(AC[i], b - a + .3), .1)
        t, k = a + .5, 0
        while t < b - .1: m(t, tom((62, 74, 62, 88)[k % 4]), (.5, .3, .42, .36)[k % 4], (-.3, .3)[k % 2]); m(t, arco(AC[i][k % 4] + 12, .14), .16, .2); t += .25; k += 1
        n = (18, 16, 15, 12, 11, 10, 6, 3, 1)[i]; [f(a + .12 + j * .045, campana(79 + (j * 5) % 17, .5), .055, np.sin(j * 2)) for j in range(n)]; f(a + .1, grito(min(1.3, b - a)), .16)
    q = wd('es2', 2); [f(q + j * .13, campana(84 + j * 3, .9), .1, -.4 + j * .2) for j in range(5)]; f(wd('es4', 6), golpe(), .6); f(wd('es4', 6), grito(.9), .3); q = wd('es8', 2); [f(q + j * .07, clic(), .3) for j in range(int((t1('es8') - q - .4) / .07))]; f(t1('es8') - .35, golpe(2), .6); [m(t1('es8') - .35, campana(n, 2.2), .1) for n in (72, 76, 79)]
    f(fin - .4, barre(.9, 3000, 200, 'baja'), .3); re = t0('es10'); m(fin, pad((45, 52, 57, 60), D - fin), .11); P_ = (69, 72, 76, 72, 67, 72, 76, 72, 65, 69, 72, 69, 67, 71, 74, 71); [m(fin + .1 + j * .42, piano(n, 2.4), .3) for j, n in enumerate(P_ * 3) if fin + .1 + j * .42 < D - .6]; [m(fin + .1 + j * 1.68, piano(n, 3.4), .34) for j, n in enumerate((45, 43, 41, 43, 45, 41, 48)) if fin + .1 + j * 1.68 < D - 1]
    f(re - .5, barre(.5, 300, 8000, 'sube'), .3); f(re, golpe(2), .5); [m(re, campana(n, 2.6), .1) for n in (69, 76, 81, 84)]; m(re, coro((57, 60, 64, 69), D - re), .08); [m(re + j * 1.68, bombo(), .4) for j in range(4) if re + j * 1.68 < D - .5]; f(re + .75, campana(93, 1.6), .12)
for q in J['f']: X.voz(q['toma'], [(q['t'], q['k'])])
X.guarda(out, vm=.17, celular=True)

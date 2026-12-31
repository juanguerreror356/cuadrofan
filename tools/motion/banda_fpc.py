"""Bandas de las historias del FPC. Uso: python3 tools/motion/banda_fpc.py lista|herencia|abuelo|estrellas|tolima|america|cali|buca|millos|nacional|colombia|rcsanta|rcamerica|rcjunior|rcmedellin|almuerzos tiempos.json salida.wav"""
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
def salto(t, k=.5): f(max(0, t - .5), barre(.5, 300, 8000, 'sube'), .42 * k * 2); f(t, golpe(2), .8 * k * 2)
def reve(t, fin, ac=(69, 73, 76, 81), base=(57, 61, 64, 69)):      # aparece el cuadro
    salto(t, .45); [m(t, campana(n, 2.4), .12) for n in ac]; m(t, coro(base, fin - t), .08); f(t, grito(min(2.2, fin - t)), .22)
def caja_tol(a, b, k=1, B=.4):      # rajaleña: tambora, tiple y bajo en tres
    t, i = a, 0; AC = ((57, 60, 64), (57, 60, 64), (62, 65, 69), (56, 59, 64))
    while t < b - .05: c = AC[(i // 3) % 4]; m(t, (bombo if i % 3 == 0 else tabla)(), (.6 if i % 3 == 0 else .3) * k); i % 3 == 0 and m(t, bajo(c[0] - 24, .3), .5 * k); m(t, pluma(c[i % 3] + 12, .35), .3 * k, .2); m(t + B / 2, pluma(c[(i + 1) % 3] + 12, .25), .22 * k, -.2); m(t + B / 2, guach(), .3 * k, .3); t += B; i += 1
if N == 'tolima':
    b, c, d, e = t0('at1') - .08, t0('at4') - .08, t0('at5') - .08, wd('at5', 3) - .05; caja_tol(.05, b, .4); f(.03, pop(70), .3)
    for k, i in (('at1', 8), ('at2', 7), ('at3', 12)): f(max(0, t0(k) - .35), barre(.4, 300, 6000, 'nada'), .4); f(t0(k), golpe(), .6); f(t0(k) + .25, grito(1.3), .32); caja_tol(t0(k), wd(k, i) - .1, .95, .36); f(wd(k, i) - .04, pop(84), .4); f(wd(k, i), golpe(), .55); [f(wd(k, i) + .12 + j * .1, campana(76 + j * 4, .5), .08) for j in range(3)]
    for i in (0, 2, 4): f(wd('at4', i), golpe(), .75); f(wd('at4', i), bajo(33 - i, .6), .5); 
    f(wd('at4', 4) + .5, raya(.3), .25); [m(d + i * .42, pluma((64, 69, 72, 69)[i % 4], .5), .24) for i in range(int((e - d) / .42))]; reve(e, D); caja_tol(e, t0('atz') - .1, .6); f(t0('atz') - .05, pop(62), .3); caja_tol(t0('atz') + .9, D, .4); f(wd('atz', 6) - .05, pop(90), .4); [f(wd('atz', 6) + j * .09, campana(84 + j * 5, .7), .08) for j in range(4)]
if N == 'america':
    b, c, d, h, v, j, k = (t0(q) - .08 for q in ('am1', 'am2', 'am3', 'am4', 'am6', 'amz', 'amz')); llu = lambda a, z, g: f(a, fil(ruido(z - a), 'band', [900, 7000]), g); llu(0, b, .06); [m(t, piano(n, 2.6), .32) for t, n in ((.05, 57), (.8, 60), (1.5, 64), (2.3, 62), (3.0, 55))]; m(.05, pad((45, 52, 57), b), .08); f(1.9, barre(.3, 500, 3000, 'nada'), .25)
    w = wd('am1', 9); [f(b + i * .24, clic(), .4) for i in range(int((w - b) / .24))]; m(b, pad((33, 40), c - b), .16); f(w + .22, golpe(2.4), 1); f(w + .22, braam(26, 1.6), .45)
    [f(q, pop(80 + i * 3), .35, (-.3, .3)[i % 2]) for i, q in enumerate((wd('am2', 4), wd('am2', 5), wd('am2', 7), d - .8))]; [m(c + i * .3, pluma((60, 64, 67, 64)[i % 4], .25), .26) for i in range(int((d - c) / .3))]
    q = wd('am3', 5); murga(d, h, 45, .55); n = int((t1('am3') - 1.2 - q) / .06); [f(q + i * .06, clic(), .34, np.sin(i)) for i in range(n)]; f(t1('am3') - 1.2, golpe(2), .7); [m(t1('am3') - 1.2, campana(n, 2), .1) for n in (69, 76, 81)]; [f(d + i * .13, barre(.12, 1500, 4000, 'nada'), .1, np.sin(i * 3)) for i in range(20)]
    m(h, pad((45, 52, 57, 60), v - h), .1); [m(h + .1 + i * .52, piano((69, 72, 76, 72, 67, 71, 74, 71)[i % 8], 2.2), .3) for i in range(int((v - h) / .52))]; llu(h, h + 2.2, .025)
    w = wd('am6', 3); f(v, barre(.6, 200, 7000, 'sube'), .45); f(w + .22, golpe(2.4), 1); f(w + .22, grito(j - w), .75); murga(w + .22, j, 45, 1.15); k = wd('amz', 9) - .08; [m(j + i * .36, pluma((57, 60, 64, 60)[i % 4], .3), .3) for i in range(int((k - j) / .36))]; f(wd('amz', 6) + .3, pop(58), .5); reve(k, D); murga(k, D, 45, .6)
if N == 'cali':
    def salsa(a, b, k=1, B=.36):      # clave, bajo tumbao y piano montuno
        t, i = a, 0; AC = ((57, 60, 64), (62, 65, 69), (64, 68, 71), (57, 60, 64))
        while t < b - .05: c = AC[(i // 4) % 4]; i % 8 in (0, 3, 6) and m(t, clic(), .5 * k, -.3); (i * 2) % 16 in (4, 8) and m(t, clic(), .4 * k, -.3); i % 4 in (1, 3) and m(t + (B / 2 if i % 4 == 1 else 0), bajo(c[0] - 24 + (7 if i % 4 == 1 else 12), .3), .6 * k); m(t, piano(c[i % 3] + 12, .35), .24 * k, .2); m(t + B / 2, piano(c[(i + 2) % 3] + 24, .3), .2 * k, .2); m(t, guach(), .3 * k, .35); m(t + B * .5, tabla(), .24 * k, -.2); t += B; i += 1
    a, b, c, d, j = (t0(q) - .08 for q in ('ca1', 'ca2', 'ca3', 'ca4', 'caz')); [f(.05 + i * .12, barre(.12, 1200, 4200, 'nada'), .22, np.sin(i)) for i in range(6)]; salsa(.05, wd('ca0', 10) - .1, .6); f(wd('ca0', 10), raya(.4), .5); f(wd('ca0', 10) + .05, golpe(), .6)
    m(a, pad((45, 52), b - a), .07); f(wd('ca1', 2), fil(ruido(.7), 'band', [700, 3000]) * np.sin(np.pi * T(.7) / .7), .25); f(wd('ca1', 3) + .3, fil(ruido(.7), 'band', [500, 2200]) * np.exp(-T(.7) * 4), .4)
    f(b, golpe(), .5); w = wd('ca2', 5); f(w - .3, barre(.35, 500, 5000, 'nada'), .4); f(w + .2, golpe(2), .8); salsa(b, c, .7); f(wd('ca2', 18), grito(1.2), .35); [f(wd('ca2', 13) + i * .08, campana(79 + i * 4, .7), .08) for i in range(4)]
    f(c, fil(ruido(d - c), 'low', 170), .7); salsa(c, d, .75); f(wd('ca3', 5), golpe(2), .8); f(wd('ca3', 5), grito(1.5), .4); w = wd('ca4', 3); f(w - .05, raya(.35), .45); f(w, golpe(), .6); f(w + .5, pop(76), .4, .3); m(d, pluma(57, .5), .3)
    e = t0('ca5') - .08; w = wd('ca5', 9) - .05; [f(e + .25 + i * (w - e - .5) / 10, campana(72 + (0, 2, 4, 5, 7, 9, 11, 12, 14, 16)[i], .7), .14, np.sin(i)) for i in range(10)]; salsa(e, w, .35); salto(w, .4); f(w, grito(j - w), .5); salsa(w, j, 1.1); [m(w, campana(n, 1.8), .1) for n in (69, 76, 81)]; reve(j, D); salsa(j, D, .6); f(wd('caz', 1), golpe(), .5)
if N == 'buca':
    b, u3, ga, c, d, j = (t0(q) - .08 for q in ('bu2', 'bu3', 'bu4', 'bu5', 'bu6', 'buz')); [m(.1 + i * .5, piano((57, 60, 64)[i % 3], 1.6), .32) for i in range(4)]; f(.45, pop(66), .35); f(t0('bu1') - .05, raya(.3), .4); [m(t0('bu1') + i * .3, pluma((60, 64, 67, 72)[i % 4], .25), .3) for i in range(8)]
    n = 0; t = b
    while t < ga: f(t, clic(), .5 if n % 2 else .75, (-.2, .2)[n % 2]); t += .5 if t < u3 else max(.07, .4 - .16 * (t - u3)); n += 1
    m(b, pad((38, 45, 53), ga - b), .12); [m(q, piano(p, 3), .36) for q, p in ((wd('bu2', 1), 50), (wd('bu2', 4), 53), (wd('bu2', 6), 57))]; f(u3, barre(ga - u3 + .3, 150, 6000, 'sube'), .4); m(u3, braam(26, 2.4), .4); m(ga, coro((50, 57, 62, 65), c - ga), .1); f(wd('bu4', 6), golpe(2), .7)
    q = wd('bu4', 7); [f(q + .1 + i * .3, bombo(), .7) for i in range(max(1, int((wd('bu4', 8) - q) / .3)))]; f(wd('bu4', 8), golpe(), .8); f(wd('bu4', 10), golpe(), .8); w = wd('bu4', 11) - .05; salto(w, .55); f(w, grito(c - w), .95); murga(w, c, 45, 1.2, .4); [f(w + i * .06, pop(74 + (i * 7) % 20), .16, np.sin(i)) for i in range(16)]
    m(c, pad((41, 48, 53, 57), d - c), .11); [m(c + i * .5, piano((65, 69, 72, 69, 64, 67, 72, 67)[i % 8], 2.4), .32) for i in range(int((d - c) / .5))]; f(c + .05, campana(84, .5), .1); f(c + .35, campana(84, .5), .1)
    [f(d + i * .25, clic(), .5, (-.3, .3)[i % 2]) for i in range(int((j - d) / .25))]; f(d, golpe(), .6); [m(d + i * .5, bajo((33, 33, 36, 31)[i % 4], .4), .6) for i in range(int((j - d) / .5))]; [m(d + .25 + i * .5, pluma((69, 72, 76, 72)[i % 4], .3), .26) for i in range(int((j - d) / .5))]; reve(j, D); murga(j, D, 45, .6)
if N == 'millos':
    K = ['mi1', 'mi2', 'mi3', 'mi4', 'mi5', 'miz']; f(.04, golpe(2), .8); m(.04, braam(33, 2), .35); [m(.1 + i * .6, bombo(), .6) for i in range(4)]
    for i, k in enumerate(K[:5]): f(max(0, t0(k) - .3), barre(.4, 600, 5000, 'nada'), .45); f(t0(k) + .16, golpe(), .7)
    a, b, c, d, e, z = (t0(k) - .1 for k in K); murga(a, b, 45, .6); f(wd('mi1', 6), pop(86), .4); g = wd('mi2', 3); murga(b, g, 45, .4); f(g, grito(1.6), .7); f(wd('mi2', 9), golpe(), .7); f(wd('mi2', 9), fil(ruido(c - wd('mi2', 9)), 'low', 420), .4)
    g = wd('mi3', 6) - .05; [f(c + .3 + i * .55, bombo(), .45) or f(c + .46 + i * .55, bombo(), .3) for i in range(int((g - c - .4) / .55))]; m(c, pad((38, 39), g - c), .1); salto(g, .5); f(g, grito(d - g), .85); murga(g, d, 45, 1.15); murga(d, e, 43, .75); g = wd('mi4', 8); [f(wd('mi4', i), golpe(), .6) for i in (8, 10)]; f(wd('mi4', 14), grito(1.4), .45)
    [m(e + i * .4, pluma((57, 60, 63, 60)[i % 4], .3), .3) for i in range(int((wd('mi5', 9) - e) / .4))]; f(wd('mi5', 6), raya(.25), .4); f(wd('mi5', 9), golpe(2), .9); f(wd('mi5', 9), braam(28, 1.3), .4)
    f(z, fil(ruido(D - z), 'band', [1500, 6500]), .06); [f(z + i * .055, campana(98 + (i * 5) % 9, .12), .05, .4) for i in range(26)]; [m(z + i * .42, pluma((60, 64, 57, 62)[i % 4], .35), .3) for i in range(int((D - z) / .42))]; f(wd('miz', 5), pop(70), .4)
if N == 'nacional':
    s, b, q, c, k, d, j = t0('na1') - .08, t0('na2') - .08, wd('na2', 5) - .08, t0('na3') - .08, t0('na4') - .08, t0('na5') - .08, wd('naz', 3) - .08; [f(.3 + i * (s - .8) / 24, tiza()[:3600], .16, np.sin(i)) for i in range(24)]; [m(.05 + i * .36, pluma((60, 64, 67, 72, 67, 64)[i % 6], .35), .28) for i in range(int((b - .1) / .36))]; f(wd('na1', 3), pop(78), .4); f(wd('na1', 8), pop(86), .4)
    t = T(.7); f(b + .05, np.sin(2 * np.pi * (2700 + 140 * np.sign(np.sin(2 * np.pi * 32 * t))) * t) * np.minimum(1, (.7 - t) * 12), .16); f(b, grito(q - b), .45); murga(b + .5, q, 45, .6); [f(q + .3 + i * .7, fil(ruido(.6), 'low', 420) * np.sin(np.pi * T(.6) / .6) ** 2, .5) for i in range(2)]; m(q, campana(84, 1.6), .1)
    f(c - .3, barre(.7, 200, 7000, 'sube'), .4); m(c, coro((57, 62, 66, 69), d - c), .13); m(c, pad((38, 45, 54), d - c), .13); [m(c + .1 + i * .28, campana((74, 78, 81, 86, 81, 78, 73, 76)[i % 8], 1.4), .09, np.sin(i)) for i in range(int((d - c) / .28))]; [m(c + i * 1.12, bombo(), .5) for i in range(int((d - c) / 1.12))]; f(wd('na3', 7), golpe(), .5); f(wd('na3', 9), grito(2.4), .3); salto(k + .05, .35); f(wd('na4', 7), golpe(2), .6); f(wd('na4', 7), grito(2), .35)
    f(d - .15, barre(.3, 5000, 300, 'baja'), .4); m(d, pad((41, 48), j - d), .06); [m(d + .1 + i * .6, piano((65, 69, 72, 69)[i % 4], 2), .22) for i in range(int((j - d) / .6))]; f(t0('na6') + .05, pop(52), .5); reve(j, D, (74, 78, 81, 86), (57, 62, 66, 69)); murga(j, D, 45, .6)
if N == 'colombia':
    def cumbia(a, b, k=1, B=.44):
        t, i = a, 0; ME = (69, 72, 76, 74, 72, 69, 71, 74, 77, 76, 74, 71, 72, 76, 81, 76)
        while t < b - .05: r = (45, 45, 40, 45)[(i // 4) % 4]; m(t, bombo(), .5 * k); m(t, bajo(r - 12, .3), .55 * k); m(t + B / 2, bajo(r - 5, .2), .35 * k); [m(t + B * p, guach(), g * k, .35) for p, g in ((0, .3), (.5, .55), (.75, .35))]; m(t + B / 2, tabla(), .4 * k, -.3); m(t, arco(ME[i % 16], .24), .2 * k, .1); m(t + B / 2, arco(ME[(i + 1) % 16], .14), .12 * k, .1); t += B; i += 1
    a, b, c, d, e, h, j = (t0(q) - .08 for q in ('co1', 'co2', 'co3', 'co4', 'co5', 'co6', 'coz')); [m(.05 + i * .44, pluma((57, 60, 64, 63)[i % 4], .35), .3) for i in range(int(a / .44))]; f(wd('co0', 10), campana(62, 1.2), .3); f(wd('co0', 10), golpe(), .4); f(a, barre(b - a, 200, 2600, 'nada'), .22); m(a, coro((57, 60, 64), b - a), .1)
    for t in (b, c, d): f(max(0, t - .4), barre(.5, 300, 5000, 'nada'), .4)
    w = wd('co2', 3) - .05; salto(w, .5); f(w, grito(c - w), .85); cumbia(w, c, 1); w = wd('co3', 5) - .05; salto(w, .55); f(w, grito(2.2), .9); cumbia(w, wd('co3', 11) - .1, 1.1); [f(w + i * .12, golpe(), .3) for i in range(5)]; w = wd('co3', 14); f(w + .2, campana(60, 1.4), .32); f(w + .2, golpe(), .6); [f(w + .45 + i * .16, campana(67 + i, .3), .12) for i in range(4)]
    m(d, pad((45, 52, 57, 60), e - d), .12); [m(d + i * .55, piano((69, 72, 76, 74)[i % 4], 2.4), .34) for i in range(int((e - d) / .55))]; f(d + .3, grito(e - d - .3), .12); cumbia(e, h, 1); f(e, grito(1.6), .5); f(wd('co5', 7), pop(80), .4); reve(h + .05, j); cumbia(h, j, .5); f(j, raya(.35), .45); f(j, golpe(), .7); cumbia(j + .1, D, .9, .3); [f(j + .2 + i * .3, pop(66 + i % 3 * 4), .3, (-.5, .5)[i % 2]) for i in range(5)]
if N == 'rcsanta':
    a, b, c, w, z = (t0(q) - .08 for q in ('sf1', 'sf2', 'sf3', 'sf4', 'sfz')); on = wd('sf3', 15) - .05; m(.02, braam(26, 2.6), .45); f(.02, golpe(2), .8); m(0, pad((38, 45, 50), a + .3), .13); f(a - .5, barre(.5, 200, 7000, 'sube'), .4)
    for q, r, ac in ((a, 38, (50, 57, 62, 65)), (b, 41, (53, 60, 65, 69))):
        z1 = b if q == a else c; f(q, golpe(2), .85); m(q, braam(r - 12, 2), .4); m(q, coro(ac, z1 - q), .11); f(q + .1, grito(1.6), .3); [m(q + .4 + i * .46, tabla() if i % 2 else bombo(), .5) for i in range(int((z1 - q - .4) / .46))]; [m(q + .4 + i * .23, arco(ac[i % 4] + 12, .14), .15) for i in range(int((z1 - q - .4) / .23))]
    f(wd('sf2', 9) + .4, golpe(), .6); [f(wd('sf2', 9) + .4 + j * .09, campana(79 + j * 4, .8), .08) for j in range(4)]; m(c, pad((36, 43, 48), on - c), .14); f(wd('sf3', 4), golpe(), .7); f(wd('sf3', 4), pop(48), .5); [f(wd('sf3', 9) + i * .32, bombo(), .55 + .05 * i) for i in range(int((on - wd('sf3', 9)) / .32))]; salto(on, .55); f(on, grito(w - on), .9); murga(on, w, 45, 1.1)
    m(w, pad((45, 52, 57, 60), z - w), .11); [m(w + .1 + i * .56, piano((69, 72, 76, 72, 67, 71, 74, 71, 65, 69, 72, 69)[i % 12], 2.4), .32) for i in range(int((z - w) / .56))]; f(w, grito(z - w), .07); f(wd('sf5', 12) + .15, golpe(), .4); f(wd('sf5', 13), pop(80), .35); reve(z, D); murga(z + .4, D, 45, .5)
if N == 'rcamerica':
    a, l, b, c, d = (t0(q) - .08 for q in ('am2', 'am3', 'am4', 'am5', 'amz')); e = t0('am1') - .08
    for k, i in enumerate((2, 5, 8, 11, 14)): q = wd('am0', i) - .08; f(max(0, q - .3), barre(.3, 400, 5000, 'sube'), .3); f(q, golpe(1.8), .8 + .06 * k); f(q, bajo(33 + 2 * k, .7), .6); f(q + .1, campana(76 + 3 * k, 1.2), .12); f(q + .05, grito(.7), .16 + .08 * k)
    [m(.1 + i * .25, tabla(), .2) for i in range(int(e / .25))]; f(e, grito(a - e), .6); murga(e, a, 48, 1.05); [f(e + j * .09, campana(81 + j * 3, .9), .08) for j in range(5)]
    [m(a + i * .4, pluma((57, 60, 64, 63)[i % 4], .3), .3) for i in range(int((l - a) / .4))]; [f(a + .6 + i * .55, clic(), .4) for i in range(6)]; f(l, raya(.35), .4); f(l + .05, golpe(), .5); zz = lambda x, y, g: f(x, np.sin(2 * np.pi * (210 + 26 * np.sin(2 * np.pi * 5 * T(y - x))) * T(y - x)) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * T(y - x))), g); zz(a + 1.2, b, .035); [m(l + i * .4, bajo((33, 34)[i % 2], .35), .5) for i in range(int((b - l) / .4))]
    murga(b, c, 43, .5); [f(wd('am4', 4) + i * .08, pop(76 + i * 3), .3, -.4 + i * .2) for i in range(5)]; f(wd('am4', 7), golpe(), .5); m(c, pad((41, 48), d - c), .08); [f(c + .2 + i * 1.3, fil(ruido(1.0), 'low', 420) * np.sin(np.pi * T(1.0)) ** 2, .4) for i in range(int((d - c - .2) / 1.3))]; zz(c, d, .03); [m(c + i * .5, pluma((60, 63, 57, 60)[i % 4], .4), .26) for i in range(int((d - c) / .5))]; q = wd('am5', 9); [f(q + i * .06, clic(), .3) for i in range(24)]; f(q + 1.5, golpe(), .6)
    reve(d, D); murga(d + .3, D, 45, .55); q = wd('amz', 13); [f(q + j * .07, campana(88 + j * 4, .8), .08) for j in range(5)]
if N == 'rcjunior':
    a, b, c, d, e, j = (t0(q) - .08 for q in ('ju1', 'ju2', 'ju3', 'ju4', 'ju5', 'juz')); vallenato(.05, a, .55); f(wd('ju0', 2), pop(78), .4); g = wd('ju1', 3) - .05; f(a, barre(.3, 500, 4000, 'nada'), .3); f(g, golpe(), .7); f(g, grito(1.4), .6); vallenato(g, wd('ju1', 6) - .1, 1); q = wd('ju1', 6) - .1; t = T(b - q); f(q, np.sign(np.sin(2 * np.pi * 118 * t)) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)), .035); f(q, fil(ruido(b - q), 'band', [2000, 5000]), .05)
    vallenato(b, c, .5); f(wd('ju2', 1), pop(74), .4); f(c, fil(ruido(1.2), 'low', 700) * np.exp(-T(1.2) * 2.2), 1.0); m(c, pad((38, 45, 50), d - c), .12); f(c, fil(ruido(e - c), 'low', 300), .25); [f(c + .3 + i * .31, pop(84 + (i * 5) % 12), .16, np.sin(i * 2)) for i in range(int((e - c - .3) / .31))]; p = wd('ju3', 9) - .05; k = c + .3; n = 0
    while k < p: f(k, bajo(33 if n % 2 else 32, .3), .65); k += max(.17, .6 - .04 * n); n += 1
    f(p, golpe(2), .8); f(p, grito(d - p), .85); vallenato(p, d, 1.2, .36); q = wd('ju3', 11) - .05; f(q, golpe(2), .9); [m(q, campana(n, 2), .1) for n in (72, 76, 79, 84)]; f(d, golpe(), .5); vallenato(d, e, .5, .5); f(wd('ju4', 7), campana(91, 1), .12)
    f(e, raya(.3), .35); [m(e + i * .4, pluma((60, 64, 57, 62)[i % 4], .35), .28) for i in range(int((j - e) / .4))]; f(wd('ju5', 7), golpe(), .4); reve(j, D, (72, 76, 79, 84)); vallenato(j + .3, D, .7)
if N == 'rcmedellin':
    b, c, d, e, j = (t0(q) - .08 for q in ('me1', 'me2', 'me3', 'me4', 'me5')); re = wd('me5', 6) - .1; w = wd('me0', 7) - .05; m(.02, pad((45, 52, 57), b), .1); [m(.1 + i * .5, piano((57, 64, 69, 64)[i % 4], 2), .3) for i in range(int(b / .5))]; f(w, golpe(), .7); f(w, grito(b - w), .5); [f(w + i * .08, campana(76 + i * 4, .8), .08) for i in range(4)]
    q = wd('me1', 1) + .2; r = wd('me1', 4); f(q, barre(r - q, 150, 6000, 'sube'), .4); [f(q + (r - q) * (i / 22), clic(), .4) for i in range(22)]; f(r, golpe(2), .7); m(r, braam(31, c - r + .4), .3); g = wd('me2', 0) + .1; f(g, golpe(2.4), 1); m(g, braam(26, 2.2), .45); m(c, coro((50, 57, 62, 65), d - c), .1)
    [m(d + i * .3, pluma((60, 64, 67, 72, 71, 67, 64, 62)[i % 8] + (i // 8) * 2, .3), .3) for i in range(int((e - d) / .3))]; [m(d + i * .6, bombo(), .4) for i in range(int((e - d) / .6))]; [m(d + .3 + i * .6, tabla(), .26) for i in range(int((e - d - .3) / .6))]; m(d, pad((48, 55, 60), e - d), .07); f(wd('me3', 9), campana(84, 1.2), .14); f(wd('me3', 9) + .15, campana(88, 1.2), .14); f(wd('me3', 11), pop(84), .4); f(wd('me3', 14), grito(1.3), .25)
    f(e, golpe(2), .6); [f(e + i * .62, fil(ruido(.7), 'low', 900) * np.exp(-T(.7) * 6), .7, np.sin(i * 2)) for i in range(7)]; f(e, grito(j - e), .3); m(e, pad((41, 48, 53, 57), j - e), .12); [m(e + .1 + i * .52, piano((69, 72, 77, 72, 67, 72, 76, 72)[i % 8], 2.4), .34) for i in range(int((j - e) / .52))]
    [m(j + i * .42, pluma((57, 60, 64, 60)[i % 4], .35), .28) for i in range(int((re - j) / .42))]; reve(re, D); murga(re + .3, D, 45, .5)
if N == 'almuerzos':
    a, b, c, d, e, g, z = [t0(f'al{i}') - .08 for i in (1, 2, 3, 4, 5, 6)] + [t0('alz') - .05]
    def nana(x, y, ns, v=.32, p=.5): [m(x + i * p, piano(ns[i % len(ns)], 2.6), v, (-.15, .15)[i % 2]) for i in range(int((y - x) / p))]
    m(0, pad((45, 52, 57), a + .3), .1); nana(.05, a, (57, 60, 64, 69)); f(wd('al0', 8) - .06, campana(81, 1.8), .14); f(.05, fil(ruido(a), 'high', 5200), .02)
    f(a, fil(ruido(b - a), 'low', 170), .5); [m(a + i * .4, pluma((60, 64, 67, 64)[i % 4], .35), .24) for i in range(int((b - a) / .4))]; [f(wd('al1', i) - .06, pop(72 + j * 4), .4, (-.4, 0, .4)[j]) for j, i in enumerate((6, 7, 9))]; f(wd('al1', 14) - .06, golpe(), .3); m(a, pad((48, 55, 60), b - a), .07)
    w = wd('al2', 5) - .05; m(b, pad((41, 48, 53, 57), c - b), .12); [f(b + .1 + i * .027, campana(84 + (i * 7) % 24, .35), .045, np.sin(i)) for i in range(60)]; f(w, golpe(2), .45); [m(w, campana(n, 2.4), .1) for n in (69, 72, 76)]; nana(b, c, (65, 69, 72, 69), .26)
    m(c, pad((45, 52, 57, 60), d - c), .07); [m(c + i * .42, pluma((57, 64, 69, 72, 71, 69, 64, 60)[i % 8], .35), .26) for i in range(int((d - c) / .42))]; f(wd('al3', 4), pop(78), .35); [f(wd('al3', i) + .35, campana(96, .25), .12, .3) for i in (10, 13)]; [f(wd('al3', i) + .4, golpe(), .16) for i in (10, 13)]
    h = wd('al4', 5) - .08; m(d, pad((38, 45, 53), e - d), .13); nana(d, e, (62, 65, 69, 65, 60, 64, 69, 64), .34, .56); f(wd('al4', 2), barre(1.2, 2600, 300, 'baja'), .16); f(h, golpe(1.4), .4); m(h, campana(64, 2.6), .14)
    r = wd('al5', 2) - .08; f(r - .5, barre(.5, 300, 7000, 'sube'), .28); f(r, golpe(1.6), .4); [m(r, campana(n, 2.6), .11) for n in (69, 72, 76, 81)]; m(e, coro((53, 57, 60, 65), g - e), .09); m(e, pad((41, 48, 53), g - e), .1); nana(e, g, (65, 69, 72, 77, 76, 72, 69, 67), .3, .46)
    f(g, fil(ruido(1.8), 'low', 260) * np.exp(-T(1.8) * 1.2), .8); f(g + .4, pop(60), .3); q = wd('al6', 4) - .06; [m(q + i * .36, pluma((60, 64, 67, 72)[i % 4], .35), .28) for i in range(int((z - q) / .36))]; f(z, golpe(2), .55); [m(z, campana(n, 3), .12) for n in (72, 76, 79, 84)]; m(z - .2, coro((60, 64, 67, 72), D - z + .2), .12); nana(z, D, (72, 76, 79), .3, .3); f(z, grito(D - z), .04)
for q in J['f']: X.voz(q['toma'], [(q['t'], q['k'])])
X.guarda(out, vm=.17, celular=True)

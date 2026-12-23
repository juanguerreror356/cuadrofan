"""Banda sonora original de "¿Nos conocemos?": valsecito tipo pasillo (3/4, negra = 96) y efectos, 100 % sintetizados.
Los diálogos no llevan voz: cada uno "habla" con un instrumento (él, fagot; ella, flauta)."""
import wave
import numpy as np
from scipy.signal import fftconvolve
from banda_lucas import SR, rng, hz, tt, fil, cuerda, marimba, piano, cuerdas, bajo, chasq, hat, soplo, obtur, golpe
B = .625; C3 = 3 * B


def brillo(ms=(84, 88, 91, 96, 100), sp=.055):
    z = np.exp(-3.2 * tt(1.6)); x = np.zeros(len(z) + int((len(ms) + 1) * sp * SR))
    for i, m in enumerate(ms): a = int(i * sp * SR); x[a:a + len(z)] += np.sin(2 * np.pi * hz(m) * tt(1.6)) * z * .3
    return x


def habla(m, d, quien):
    t = tt(d); f = hz(m) * (1 + .012 * np.sin(2 * np.pi * 5.5 * t)) * (1 - .05 * np.exp(-30 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    if quien == 'el': y = sum(np.sin(k * ph) * a for k, a in ((1, .55), (2, .7), (3, .6), (4, .35), (5, .2), (6, .12))); y = fil(y, 'low', 1500)
    else: y = np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph) + .02 * fil(rng.standard_normal(len(t)), 'band', [1500, 5000])
    return y * np.minimum(1, t / .018) * np.minimum(1, (d - t) / .035) * .5


def _voces(m, voces):
    v = np.zeros_like(m); n = len(m)
    for l in voces:
        a = int(l['t'] * SR); x = l['x'][:n - a]; p = (-.18 if l['q'] == 'el' else .18); v[a:a + len(x), 0] += x * np.cos((p + 1) * np.pi / 4) * 1.41; v[a:a + len(x), 1] += x * np.sin((p + 1) * np.pi / 4) * 1.41
    k = int(.16 * SR); e = np.clip(fftconvolve(np.abs(v).max(1), np.ones(k) / k, 'same') * 14, 0, 1); e = fftconvolve(e, np.hanning(k) / np.hanning(k).sum(), 'same')
    t = tt(.5); ir = fil(rng.standard_normal(len(t)), 'low', 3800) * np.exp(-11 * t); ir /= np.sqrt((ir ** 2).sum())
    return m * (1 - .80 * np.clip(e, 0, 1))[:, None] + v + .07 * np.stack([fftconvolve(v[:, c], ir)[:n] for c in (0, 1)], 1)


def hacer(ruta, dur, voces=None, real=lambda t: t, gancho=True):
    """voces: frases grabadas (ver voces_cafe.py); reemplazan al instrumento de ese diálogo. Sin voces, la banda es la original."""
    con = {(v['q'], v['hist']) for v in voces or ()}
    n = int((dur + 4) * SR); mus, fx = np.zeros((n, 2)), np.zeros((n, 2))
    def pon(dst, t, x, g=1, pan=0):
        a = int(max(0, t) * SR); x = x[:n - a] * g; dst[a:a + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.41; dst[a:a + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.41
    # Sol mayor. acorde: (bajo, tríada)
    A = {'G': (43, (59, 62, 67)), 'Bm': (47, (59, 62, 66)), 'Em': (40, (59, 64, 67)), 'C': (48, (60, 64, 67)), 'Am': (45, (60, 64, 69)), 'D': (50, (60, 66, 69)), 'Gm': (43, (58, 62, 67)), 'Cm': (48, (60, 63, 67)), 'Eb': (51, (58, 63, 67)), 'B7': (47, (57, 63, 66))}
    TEMA = [[(0, 74, 1), (1, 79, 1), (2, 78, 1)], [(0, 76, 2), (2, 74, 1)], [(0, 72, 1), (1, 76, 1), (2, 79, 1)], [(0, 78, 2), (2, 76, .5), (2.5, 74, .5)], [(0, 71, 1), (1, 74, 1), (2, 79, 1)], [(0, 81, 1.5), (1.5, 79, .5), (2, 76, 1)], [(0, 74, 1), (1, 72, 1), (2, 69, 1)], [(0, 67, 3)]]
    def vals(t0, ac, g=1, guit=True, picar=False):
        for i, k in enumerate(ac):
            b, tri = A[k]; t = t0 + i * C3
            if guit:
                pon(mus, t, cuerda(b, 1.5, .25), .34 * g, -.1); pon(mus, t, bajo(b - 12 if b > 45 else b, .7), .16 * g)
                for q in (1, 2, 2.5) if picar else (1, 2):
                    for j, m in enumerate(tri): pon(mus, t + q * B + j * .013, cuerda(m, .8, .35), .15 * g * (.7 if q == 2.5 else 1), -.3 + .1 * j)
    def mel(t0, comp, inst, g, tr=0):
        for i, c in enumerate(comp):
            for q, m, d in c: pon(mus, t0 + i * C3 + q * B + rng.uniform(0, .012), inst(m + tr, d * B), g, .12)
    pn = lambda v: (lambda m, d: piano(m, max(1.6, d + 1.1), v)); gt = lambda m, d: cuerda(m, d + .5, .7)
    def colchon(t0, ac, g, a=.6, oct=0):
        for i, k in enumerate(ac): [pon(mus, t0 + i * C3, cuerdas(m + oct, C3 + .25, a), g, p) for m, p in zip(A[k][1], (-.5, 0, .5))]
    # 1-2 · coqueteo (0–16,875): pasillo juguetón
    vals(0, ['G', 'Em'], .9, picar=True); mel(0, TEMA[:2], gt, .3)
    vals(3.75, ['G', 'Bm', 'C', 'D', 'G', 'C', 'D'], 1, picar=True); mel(3.75, [TEMA[0], TEMA[1], TEMA[2], TEMA[3], TEMA[4], TEMA[5], TEMA[6]], gt, .27); [pon(mus, 3.75 + i * C3 + q * B, chasq(), .11, .3) for i in range(7) for q in (1, 2)]
    for a in (3.75 + 2.75, 13.125 + 1.95): [pon(mus, a + j * .13, cuerda(m, .3, .9), .3) for j, m in enumerate((62, 57))]        # remate cómico
    # 3 · jueves: queda el piano, menor
    for a, m, v in ((17.0, 55, .3), (17.0, 62, .3), (17.9, 70, .4), (18.9, 69, .4), (20.1, 67, .4), (20.1, 51, .3), (20.1, 58, .3), (21.3, 66, .4), (21.3, 50, .3), (22.0, 62, .4), (22.6, 60, .4), (22.6, 48, .3), (22.6, 55, .3), (23.4, 63, .4)): pon(mus, a, piano(m, 3.2, v), .34)
    # 4 · la foto: el mismo tema, lento y solo
    for a, m in ((24.6, 74), (25.4, 79), (26.2, 78), (27.0, 76), (28.4, 74), (29.0, 72), (29.7, 76), (30.4, 79)): pon(mus, a, piano(m, 3, .5), .34, .1)
    for a, k in ((24.6, 'G'), (27.0, 'Em'), (29.0, 'C'), (30.6, 'D')): [pon(mus, a + j * .09, piano(m, 3.4, .3), .2, -.2) for j, m in enumerate((A[k][0], *A[k][1]))]
    colchon(28.125, ['C', 'D'], .05, 1.2)
    # 5 · antes → después
    colchon(31.875, ['C', 'D'], .12, .9); [pon(mus, 31.9 + i * B / 4, cuerda((60, 64, 67, 72, 76, 79)[i % 6] + (2 if i > 6 else 0), .9, .5), .09 + .012 * i, (-1) ** i * .4) for i in range(12)]
    vals(33.75, ['G', 'Bm', 'C'], 1.05); colchon(33.75, ['G', 'Bm', 'C'], .17, .1); colchon(33.75, ['G', 'Bm', 'C'], .09, .1, 12); mel(33.75, TEMA[:3], pn(1), .5); mel(33.75, TEMA[:3], lambda m, d: cuerdas(m, d * B / B + .3, .1), .2, 12)
    # 6 · viernes: suave, dejando respirar los diálogos
    vals(39.375, ['G', 'Em', 'C', 'D', 'Em', 'C'], .62); colchon(39.375, ['G', 'Em', 'C', 'D', 'Em', 'C'], .07, .8); mel(39.375, [TEMA[0], TEMA[1], TEMA[2], TEMA[3], TEMA[4], [(0, 76, 3)]], pn(.5), .3)
    pon(mus, 48.95, piano(83, 3, .9), .34); pon(mus, 49.6, piano(86, 3, .9), .34)
    # 7-8 · abrazo y cierre
    vals(50.625, ['G', 'Bm', 'C', 'D'], 1.05, picar=True); colchon(50.625, ['G', 'Bm', 'C', 'D'], .17, .12); colchon(50.625, ['G', 'Bm', 'C', 'D'], .08, .12, 12); mel(50.625, [TEMA[4], TEMA[5], TEMA[2], [(0, 78, 1), (1, 81, 2)]], pn(1), .48); mel(50.625, [TEMA[4], TEMA[5], TEMA[2], [(0, 78, 1), (1, 81, 2)]], lambda m, d: cuerdas(m, d + .3, .1), .18, 12)
    [pon(mus, 58.125 - .0 + i * .03, piano(m, 1.0, .9), .3) for i, m in enumerate((43, 55, 62, 67, 71, 79))]; pon(mus, 58.125, cuerda(43, 1, .3), .4)
    # diálogos: (inicio, sílabas, quién, notas)
    D = [(0, 6, 'el', (55, 59, 57, 62, 59, 64)), (1.42, 4, 'ella', (74, 71, 74, 67)), (3.98, 6, 'el', (55, 57, 59, 57, 59, 64)), (5.52, 3, 'ella', (74, 71, 67)), (7.75, 5, 'el', (57, 59, 62, 60, 66)), (9.12, 3, 'ella', (71, 74, 67)), (10.55, 7, 'el', (59, 57, 55, 57, 54, 52, 50)), (13.5, 4, 'el', (57, 60, 64, 62)), (15.5, 5, 'ella', (72, 71, 72, 69, 66)),
         (18.3, 3, 'el', (55, 53, 50)), (19.6, 5, 'el', (50, 53, 55, 51, 50)), (21.9, 7, 'ella', (67, 70, 69, 67, 65, 63, 62)), (41.1, 6, 'el', (55, 59, 62, 60, 59, 62)), (43.3, 7, 'el', (52, 55, 59, 57, 55, 57, 59)), (45.3, 5, 'ella', (67, 71, 74, 72, 71)), (47.5, 4, 'el', (54, 57, 60, 66)), (48.95, 5, 'ella', (71, 74, 79, 78, 79))]
    for a, k, q, N in D:
        if (q, a) in con or (not gancho and a < 3.7): continue          # otro comienzo: sin el primer diálogo
        a = real(a)
        triste = 18 < a < 23
        for i in range(k): pon(fx, a + i * (.17 if triste else .125), habla(N[i % len(N)], .15 if triste else .11, q), .20 if triste else (.30 if q == 'el' else .24), -.3 if q == 'el' else .3)
    # efectos
    for i in range(24): pon(fx, i + .0, fil(chasq(), 'high', 2400), .10 if i < 17 else .2, .4)                         # tic-tac
    for a in (3.8, 7.55, 13.2, 16.95, 39.45): pon(fx, a, marimba(88, .5), .16); pon(fx, a, soplo(.18), .22)
    pon(fx, real(1.05), golpe(), .16, .4) if gancho else (pon(fx, .7, soplo(.2), .35), pon(fx, 2.0, golpe(), .5), pon(fx, 2.05, brillo((91, 96, 100), .05), .3)); pon(fx, 9.1, brillo((91, 96, 100), .05), .26, .1); pon(fx, 13.35, soplo(.25), .3); [pon(fx, 11.8 + i * .2, marimba(84 + 2 * i, .4), .14) for i in range(3)]
    t = tt(8); ll = fil(rng.standard_normal(len(t)), 'band', [700, 6500]) * np.minimum(1, t / .7) * np.minimum(1, (8 - t) / 1.2); pon(fx, 16.7, ll, .05, -.5); pon(fx, 16.7, np.roll(ll, 9000), .05, .5)
    pon(fx, 27.86, marimba(79, .5), .12); pon(fx, 28.95, soplo(.3), .35); pon(fx, 29.74, obtur(), .7); pon(fx, 30.1, soplo(.2), .4); pon(fx, 30.14, marimba(86, .4), .3); pon(fx, 30.26, marimba(91, .5), .3)
    t = tt(1.3); pon(fx, 32.5, fil(rng.standard_normal(len(t)), 'high', 3200) * (t / 1.3) ** 3, .2); pon(fx, 32.8, brillo((67, 71, 74, 79, 83, 86, 91, 95), .1), .4); pon(fx, 33.75, golpe(), .5); pon(fx, 33.95, brillo((91, 95, 98, 103)), .5); pon(fx, 38.0, brillo((91, 95, 98), .07), .25); pon(fx, 52.4, brillo((86, 91, 95, 98), .08), .3)
    for i, a in enumerate((54.45, 54.75, 54.9, 55.1, 55.6)): pon(fx, a, soplo(.16), .25, (-1) ** i * .3); pon(fx, a + .1, marimba((79, 83, 86, 88, 91)[i], .4), .2)
    # mezcla
    t = tt(1.5); ir = np.stack([fil(rng.standard_normal(len(t)), 'low', 4600) * np.exp(-4.2 * t) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, k], ir[:, k])[:n] for k in (0, 1)], 1)
    env = fftconvolve(np.abs(fx).max(1), np.ones(4000) / 4000, 'same'); duck = 1 - .32 * np.clip(env * 6, 0, 1)
    m = rev(mus * duck[:, None], .3) + rev(fx, .14); m = m[:int(dur * SR)]; m = np.stack([fil(m[:, k], 'high', 34) for k in (0, 1)], 1); m *= .1 / np.sqrt(np.mean(m ** 2)); e_ = np.interp(np.arange(len(m)) / SR, (0, 16.4, 17.2, 31.8, 33.8, 39.0, 40.0, 50.2, 50.8, 59), (1.5, 1.5, 1.05, 1.15, .9, .9, 1.35, 1.35, .9, .9)); m = np.tanh(m * e_[:, None] * 1.1) / 1.1; f = int(.5 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None]
    if voces: m = _voces(m, voces)
    with wave.open(str(ruta), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / max(1, abs(m).max() / .98) * 32000).astype('<i2').tobytes())

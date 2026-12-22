"""Banda sonora original de "Intento 64": comedia de pizzicato a 120 bpm que se frena en cada foto, y tema cálido al revelar el cuadro. 100 % síntesis."""
import wave
import numpy as np
from scipy.signal import fftconvolve
from banda_lucas import SR, rng, tt, fil, cuerda, marimba, piano, cuerdas, bajo, bombo, palma, hat, chasq, soplo, obtur, golpe, achis, resorte
from banda_cafe import brillo, habla
b = .5


def hacer(ruta, dur):
    n = int((dur + 4) * SR); mus, fx = np.zeros((n, 2)), np.zeros((n, 2))
    def pon(dst, t, x, g=1, pan=0):
        a = int(max(0, t) * SR); x = x[:n - a] * g; dst[a:a + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.41; dst[a:a + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.41
    pz = lambda m: cuerda(m, .3, .35)
    # 1 · intentos: el pizzicato camina de puntillas y se corta en seco con cada clic
    FR = [(60, 67, 64, 67, 63, 67, 64, 72), (57, 64, 60, 64, 59, 64, 60, 69), (62, 69, 65, 69, 64, 69, 65, 74), (55, 62, 59, 62, 58, 62, 59, 67)]
    for (a, cl, fin), F in zip(((0, 1.62, 3.0), (3.0, 1.5, 5.75), (5.75, 1.15, 8.0), (8.0, 1.25, 10.25)), FR):
        lento = a == 8.0; paso = .25 if not lento else .3125; k = 0
        while k * paso < cl - .08:
            t = a + k * paso; pon(mus, t, pz(F[k % 8]), .5, -.2); pon(mus, t, marimba(F[k % 8] + 12, .3), .13, .25)
            if k % 2 == 0: pon(mus, t, bajo(F[0] - 24 + (7 if k % 4 else 0), .22), .3); pon(mus, t, chasq(), .16, .3)
            k += 1
        for i in range(3): pon(fx, a + i * cl / 3, marimba(84, .16), .3)                       # 3, 2, 1
        pon(fx, a + cl, obtur(), .95); pon(fx, a + cl + .02, golpe(), .32)
        rem = {0: (67, 66, 65, 64), 3.0: (62, 61, 60, 55), 5.75: (69, 68, 67, 60), 8.0: (60, 59, 58, 53)}[a]       # remate: fagot con sordina
        for i, m in enumerate(rem): pon(mus, a + cl + .38 + i * .17, habla(m - 12, .15 if i < 3 else .42, 'el'), .34, .1)
        if a != 8.0: pon(fx, fin - .2, soplo(.22), .42)
    pon(fx, .95, resorte(), .4, .4); pon(fx, 1.36, golpe(), .5)
    for i in range(20): pon(fx, 3.3 + i * .065, marimba(96 + i % 2, .05), .1, -.8 + i * .08)     # uñitas del salchicha
    x = achis(); pon(fx, 6.84 - .62, x, .62)
    # 2 · fotos sueltas: piano que pregunta
    A = {'F': (41, (57, 60, 65)), 'G': (43, (59, 62, 67)), 'C': (48, (60, 64, 67)), 'Am': (45, (57, 60, 64)), 'Em': (40, (59, 64, 67))}
    for a, m in ((10.35, 72), (10.95, 76), (11.45, 77), (11.95, 79), (12.6, 76), (13.0, 77), (13.4, 79)): pon(mus, a, piano(m, 2.6, .7), .5, .1)
    for a, q in ((10.35, 'F'), (12.0, 'G')): [pon(mus, a, cuerdas(m, 1.75, .3), .12, p) for m, p in zip(A[q][1], (-.4, 0, .4))]; pon(mus, a, piano(A[q][0], 2.4, .4), .4)
    for i in range(3): pon(fx, 10.97 + i * .5, golpe(), .3, (0, -.4, .4)[i]); pon(fx, 10.8 + i * .5, soplo(.16), .26); pon(fx, 10.97 + i * .5, marimba((79, 83, 86)[i], .5), .26)
    # 3 · magia y tema
    t = tt(1.1); pon(fx, 13.8, fil(rng.standard_normal(len(t)), 'high', 3000) * (t / 1.1) ** 3, .22); pon(fx, 13.95, brillo((67, 72, 76, 79, 84, 88, 91, 96), .1), .4)
    for i in range(10): pon(mus, 13.8 + i * .11, cuerda((55, 59, 62, 65, 67, 71, 74, 77, 79, 83)[i], .6, .6), .13 + .02 * i, (-1) ** i * .4)
    pon(fx, 14.9, golpe(), .7); pon(fx, 14.95, brillo((91, 95, 98, 103)), .5)
    TEMA = [(0, 76, 1), (1, 79, 1), (2, 84, 1.5), (3.5, 83, .5), (4, 81, 1), (5, 79, 1), (6, 77, 1), (7, 76, 1), (8, 74, 1.5), (9.5, 76, .5), (10, 77, 1), (11, 79, 1), (12, 76, 3)]
    def banda(t0, ac, g, ritmo=True):
        for i, q in enumerate(ac):
            a, (bj, tri) = t0 + i * 1.0, A[q]
            for m, p in zip(tri, (-.5, 0, .5)): pon(mus, a, cuerdas(m, 1.2, .08), .15 * g, p); pon(mus, a, cuerdas(m + 12, 1.2, .08), .07 * g, -p)
            for k in range(2):
                pon(mus, a + k * b, bajo(bj if k == 0 else bj + 7, .4), .34 * g)
                for h, v in ((0, .7), (.25, 1)): [pon(mus, a + k * b + h + j * .01, cuerda(m, .4, .6), .15 * g * v, -.3 + .2 * j) for j, m in enumerate(tri)]
                if ritmo: pon(mus, a + k * b, bombo() if k == 0 else palma(), (.5 if k == 0 else .3) * g); [pon(mus, a + k * b + h, hat(), .06 * g, .4) for h in (0, .25)]
    def mel(t0, T, g, hasta=99): [(pon(mus, t0 + q * b, piano(m, d * b + 1.2, 1), .5 * g, .1), pon(mus, t0 + q * b, marimba(m, .5), .16 * g, -.2)) for q, m, d in T if q < hasta]
    banda(14.95, ['C', 'F'], 1.0); mel(14.95, TEMA, 1, 4)
    # 4 · ternura: baja a piano; silencio cómplice en "No se muevan"
    for i, (m, d) in enumerate(((81, 1), (79, 1), (77, 1))): pon(mus, 17.0 + i * .55, piano(m, 2, .7), .5, .1)
    for a, q in ((17.0, 'F'), ): [pon(mus, a, cuerdas(m, 1.9, .2), .13, p) for m, p in zip(A[q][1], (-.4, 0, .4))]; pon(mus, a, piano(A[q][0], 2.4, .5), .4)
    for i, m in enumerate((67, 69, 71, 67)): pon(fx, 19.02 + i * .14, habla(m, .11, 'ella'), .24)
    for i in range(5): pon(mus, 18.95 + i * .23, pz(79 if i % 2 else 74), .3)
    pon(fx, 20.1, obtur(), 1.0); pon(fx, 20.12, golpe(), .4); pon(fx, 20.45, brillo((88, 91, 95, 100), .06), .4)
    # 5 · cierre
    banda(20.15, ['Am', 'G', 'C', 'F', 'G'], 1.0); mel(20.15, [(0, 76, 1), (1, 79, 1), (2, 81, 1), (3, 83, 1), (4, 84, 2), (6, 81, 1), (7, 77, 1), (8, 79, 1), (9, 83, 1)], 1)
    for i, m in enumerate((36, 48, 55, 60, 64, 67, 72, 84)): pon(mus, 25.15 - .0 + i * .008, piano(m, .9, 1), .32)
    for i, a in enumerate((21.6, 21.85, 21.98, 22.1, 22.3, 22.7)): pon(fx, a, soplo(.14), .24, (-1) ** i * .4); pon(fx, a + .08, marimba((79, 81, 84, 86, 88, 91)[i], .35), .2)
    t = tt(1.1); ir = np.stack([fil(rng.standard_normal(len(t)), 'low', 5200) * np.exp(-6 * t) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, k], ir[:, k])[:n] for k in (0, 1)], 1)
    env = fftconvolve(np.abs(fx).max(1), np.ones(3000) / 3000, 'same'); m = rev(mus * (1 - .3 * np.clip(env * 5, 0, 1))[:, None], .2) + rev(fx, .1); m = m[:int(dur * SR)]
    m = np.stack([fil(m[:, k], 'high', 34) for k in (0, 1)], 1); m *= .1 / np.sqrt(np.mean(m ** 2)); e = np.interp(np.arange(len(m)) / SR, (0, 10.2, 10.4, 13.7, 14.9, 16.9, 17.1, 20.0, 20.2, 25.5), (1.5, 1.5, 1.35, 1.35, .95, .95, 1.4, 1.4, .95, .95)); m = np.tanh(m * e[:, None] * 1.1) / 1.1; f = int(.2 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None]
    with wave.open(str(ruta), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / max(1, abs(m).max() / .98) * 32000).astype('<i2').tobytes())

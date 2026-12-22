"""Banda sonora original del corto de Lucas: música y efectos 100 % sintetizados y sincronizados a la imagen."""
import wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR = 44100
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR
def fil(x, tipo, f, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x)
def cuerda(m, d=1.0, br=.5, dec=.996):
    N = int(SR / hz(m)); x = np.zeros(int(d * SR)); r = fil(rng.uniform(-1, 1, N), 'low', 2200 + 6000 * br); x[:N] = r - r.mean()
    y = lfilter([1], np.r_[1, np.zeros(N - 1), -dec * .5, -dec * .5], x); return y / (abs(y).max() + 1e-9) * np.minimum(1, (d - tt(d)) * 20)
def marimba(m, d=.7): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-6 * t) + .35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-18 * t)) * np.minimum(1, t * 500)
def piano(m, d=2.6, v=1):
    t = tt(d); f = hz(m); y = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 4e-4 * k * k) * t + k) * np.exp(-t * (1 + .7 * k)) / k ** (1.7 - .3 * v) for k in range(1, 9)); return y * np.minimum(1, t * 260) * np.minimum(1, (d - t) * 8) * .6
def cuerdas(m, d, a=.35):
    t = tt(d); f = hz(m); y = 0
    for q in (-.09, 0, .08): p = 2 * np.pi * hz(m + q) * t + .5 * np.sin(2 * np.pi * 5.1 * t + q * 9); y = y + sum(np.sin(k * p) / k for k in range(1, 9))
    return fil(y, 'low', min(9000, f * 5)) * np.minimum(1, t / a) * np.minimum(1, (d - t) / .3) * .22
def bajo(m, d=.4): t = tt(d); f = hz(m); return np.tanh(1.7 * (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t))) * np.exp(-3.4 * t) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 30)
def bombo(): t = tt(.32); return np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-22 * t)) / 2.2)) * np.exp(-9 * t)
def palma():
    t = tt(.22); n = fil(rng.standard_normal(len(t)), 'band', [900, 3800]); return n * sum((t > o) * np.exp(-60 * np.maximum(0, t - o)) for o in (0, .011, .023)) * .5
def hat(d=.05): t = tt(d); return fil(rng.standard_normal(len(t)), 'high', 7500) * np.exp(-t * 70)
def chasq(): t = tt(.09); return fil(rng.standard_normal(len(t)), 'band', [1700, 3000]) * np.exp(-60 * t)
def soplo(d=.35, a=500, b=5000):
    t = tt(d); n = rng.standard_normal(len(t)); lo, hi = fil(n, 'band', [a, a * 2.2]), fil(n, 'band', [b * .5, b]); u = t / d; return (lo * (1 - u) + hi * u) * np.sin(np.pi * u) ** 2
def obtur(): x = np.zeros(int(.2 * SR)); a = fil(rng.standard_normal(1500), 'band', [1500, 7000]) * np.exp(-np.arange(1500) / 240); x[:1500] += a; x[3300:4800] += a * .8; return x
def golpe(): t = tt(.4); y = np.sin(2 * np.pi * (60 * t + 4 * (1 - np.exp(-40 * t)))) * np.exp(-11 * t); y[:3000] += fil(rng.standard_normal(3000), 'low', 2500) * np.exp(-np.arange(3000) / 500) * .7; return y
def brillo(ms=(84, 88, 91, 96, 100), sp=.055): x = np.zeros(int(2.2 * SR)); [np.add.at(x, np.arange(len(z)) + int(i * sp * SR), z) for i, m in enumerate(ms) for z in [np.sin(2 * np.pi * hz(m) * tt(1.6)) * np.exp(-3.2 * tt(1.6)) * .3]]; return x
def ladrido(k=1):
    t = tt(.2); f = k * (250 + 330 * np.exp(-((t - .045) / .05) ** 2)); ph = 2 * np.pi * np.cumsum(f) / SR; s = np.tanh(3 * sum(np.sin(j * ph) / j ** .7 for j in range(1, 14))) + .5 * rng.standard_normal(len(t))
    y = fil(s, 'band', [480, 1100]) + .7 * fil(s, 'band', [1400, 2600]) + .3 * fil(s, 'low', 480); return y * np.minimum(1, t * 130) * np.exp(-((t - .05).clip(0) / .065) ** 1.6) * .8
def achis():
    a = tt(.62); ins = fil(rng.standard_normal(len(a)), 'band', [900, 2600]) * (a / .62) ** 2 * .22 * (1 + .5 * np.sin(2 * np.pi * 13 * a)); b = tt(.34); f = 760 * np.exp(-3.2 * b) + 170; v = np.tanh(2 * sum(np.sin(j * 2 * np.pi * np.cumsum(f) / SR) / j for j in range(1, 9)))
    n = fil(rng.standard_normal(len(b)), 'band', [1800, 8000]); return np.r_[ins, (fil(v, 'band', [500, 2400]) * .8 * np.exp(-9 * b) + n * np.exp(-11 * b) * 1.1) * np.minimum(1, b * 300)]
def crash():
    t = tt(1.6); y = fil(rng.standard_normal(len(t)), 'high', 2500) * np.exp(-9 * t) * .8 + np.sin(2 * np.pi * (44 * t + 6 * (1 - np.exp(-30 * t)))) * np.exp(-6 * t) * 1.2
    for i in range(26): o = int(abs(rng.normal(0, .16)) * SR); f = rng.uniform(2400, 8200); z = np.sin(2 * np.pi * f * tt(.35)) * np.exp(-17 * tt(.35)) * .16; y[o:o + len(z)] += z[:len(y) - o]
    return y
def chillon(): t = tt(.2); return fil(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(900 + 700 * np.sin(np.pi * t / .2)) / SR)), 'band', [800, 4000]) * np.sin(np.pi * t / .2) * .3
def resorte(): t = tt(.55); return np.sin(2 * np.pi * np.cumsum(190 + 420 * t + 60 * np.sin(2 * np.pi * 17 * t)) / SR) * np.exp(-5 * t) * .6


def hacer(ruta, dur):
    n = int((dur + 3) * SR); mus, fx = np.zeros((n, 2)), np.zeros((n, 2))
    def pon(dst, t, x, g=1, pan=0):
        a = int(t * SR); x = x[:n - a] * g; dst[a:a + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.41; dst[a:a + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.41
    ACO = [(48, (64, 67, 72)), (45, (64, 69, 72)), (41, (65, 69, 72)), (43, (62, 67, 71))]
    MEL = [(0, 76), (.5, 79), (.75, 76), (1.5, 72), (2, 76), (2.5, 74), (3, 72), (4, 72), (4.5, 76), (4.75, 72), (5.5, 69), (6, 72), (6.5, 74), (7, 76), (8, 77), (8.5, 81), (8.75, 77), (9.5, 72), (10, 77), (10.5, 76), (11, 74), (12, 74), (12.5, 79), (12.75, 74), (13.5, 71), (14, 74), (14.5, 76), (15, 79)]
    def groove(t0, t1, niv=1, mel=True):       # 120 bpm, swing leve
        b = .5; N = int(round((t1 - t0) / b))
        for k in range(N):
            r, ac = ACO[(k // 4) % 4]; t = t0 + k * b
            pon(mus, t, bajo(r if k % 2 == 0 else r + (7 if k % 4 == 1 else 12)), .34)
            for q, g in ((0, .5), (.29, .85)):
                for j, m in enumerate(ac): pon(mus, t + q + j * .009, cuerda(m, .42, .6), .13 * g, -.35 + j * .1)
            pon(mus, t, bombo(), .5 if k % 2 == 0 else 0); pon(mus, t, palma() if niv > 1 else chasq(), .3 if k % 2 else 0, .15)
            for q in (0, .29): pon(mus, t + q, hat(), .055 * niv, .4)
            if niv > 1 and k % 4 == 0: [pon(mus, t, cuerdas(m + 12, 2.0, .12), .075, -.2 + j * .25) for j, m in enumerate(ac) if t + 2 <= t1 + .1]
        if mel:
            for o, m in MEL:
                if o * b < t1 - t0 - .05: pon(mus, t0 + o * b + (.04 if o % 1 == .5 else 0), marimba(m), .3, .2); niv > 1 and pon(mus, t0 + o * b, marimba(m + 12, .5), .1, -.3)
    # 1 · gancho y fotos
    groove(0, 1, 1); t = tt(.8); pon(mus, .95, cuerdas(76, .8, .5) * (1 + .6 * np.sin(2 * np.pi * 14 * t[:int(.8 * SR)])), .3); pon(mus, .95, cuerdas(77, .8, .5), .22)
    pon(fx, 1.12, achis(), .75); pon(fx, 1.82, obtur(), .8)
    groove(2, 9, 1)
    for i in range(5): pon(fx, 2 + i, golpe(), .62); pon(fx, 2 + i, obtur(), .5, .2); i and pon(fx, 1.86 + i, soplo(.2), .5)
    t = tt(.3); pon(fx, 6.12, fil(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(620 + 260 * np.sin(np.pi * t / .3)) / SR)), 'band', [700, 3000]) * np.sin(np.pi * t / .3), .22)
    # 2 · se cae el celular
    t = tt(.72); pon(fx, 9.02, np.sin(2 * np.pi * np.cumsum(1500 - 1300 * t + 60 * np.sin(2 * np.pi * 9 * t)) / SR) * np.minimum(1, (0.72 - t) * 12), .2)
    for i in range(4): pon(fx, 9.05 + i * .16, chasq(), .5, (-1) ** i * .4)
    t = tt(1.0); pon(fx, 9.75, fil(rng.standard_normal(len(t)), 'low', 260) * np.sin(np.pi * t) * 1.6 + .5 * np.sin(2 * np.pi * np.cumsum(120 - 70 * t) / SR), .5); pon(fx, 9.85, bombo(), .7); pon(fx, 10.25, bombo(), .8)
    pon(fx, 10.75, crash(), 1.0); [pon(fx, 11.5 + i * .15, np.sign(np.sin(2 * np.pi * hz(m) * tt(.13))) * .5, .13) for i, m in enumerate((67, 63, 60, 55))]
    # 3 · noche, lluvia, piano
    t = tt(8.6); ll = fil(rng.standard_normal(len(t)), 'band', [900, 7000]) * np.minimum(1, t / .8) * np.minimum(1, (8.6 - t) / 1.6); pon(fx, 12.3, ll, .035, -.4); pon(fx, 12.3, np.roll(ll, 9000), .035, .4)
    for a, ns in ((12.6, (45, 57, 60, 64)), (13.4, (76,)), (13.8, (74,)), (14.2, (41, 53, 57, 60, 72))): [pon(mus, a + i * .03, piano(m, 2.4, .5), .17) for i, m in enumerate(ns)]
    pon(fx, 14.1, soplo(.25, 1500, 900), .4)
    for i, a in enumerate((14.5, 14.72, 14.95, 15.2, 15.42)): pon(fx, a, golpe() if i % 2 else chasq(), .3 if i % 2 else .7, .5)
    pon(fx, 14.82, chillon(), .8, .5); pon(fx, 15.3, chillon(), .6, .5); pon(fx, 15.68, resorte(), .5, .4); pon(fx, 15.95, marimba(88), .4, .4)
    for a, ns in ((16.5, (43, 55, 59, 62)), (16.95, (79,)), (17.3, (48, 55, 60, 64, 76)), (17.75, (79,)), (18.2, (84,)), (18.6, (41, 53, 57, 60, 81)), (19.1, (79,)), (19.5, (43, 55, 62, 77))): [pon(mus, a + i * .03, piano(m, 2.4, .8), .2) for i, m in enumerate(ns)]
    [pon(mus, a, cuerdas(m, d, .7), .1, p) for a, d, ns in ((16.6, 2.1, (60, 64, 67)), (18.6, 1.6, (60, 65, 69))) for m, p in zip(ns, (-.4, 0, .4))]
    # 4 · la transformación
    for k in range(15): r = (60, 64, 67, 72, 76, 79, 84)[k % 7]; pon(mus, 20.05 + k * .125, cuerda(r + (12 if k > 7 else 0), .8, .5), .1 + .012 * k, (-1) ** k * .4)
    [pon(mus, 20, cuerdas(m, 2.7, 1.6), .14, p) for m, p in zip((55, 59, 62, 67), (-.5, -.1, .2, .5))]; t = tt(1.05); pon(fx, 21.7, fil(rng.standard_normal(len(t)), 'high', 3000) * (t / 1.05) ** 3, .3)
    pon(fx, 21.9, brillo((72, 76, 79, 84, 88, 91, 96), .1), .4); pon(fx, 22.75, golpe(), .8); pon(fx, 22.75, brillo(), .7); pon(fx, 23.1, brillo((91, 96, 100, 103), .07), .35)
    for a, d, ns in ((22.75, 1.1, (48, 60, 64, 67, 72, 76)), (23.85, 1.15, (43, 59, 62, 67, 71, 79))): [pon(mus, a, cuerdas(m, d, .05), .17, (-1) ** i * .4) for i, m in enumerate(ns)]; [pon(mus, a + i * .03, piano(m, 2, 1), .22) for i, m in enumerate(ns)]; pon(mus, a, bombo(), .7)
    # 5 · él y su cuadro; nueva foto; cierre
    groove(25, 29, 2); pon(fx, 26.35, ladrido(), 1.15, .3); pon(fx, 26.85, ladrido(1.08), 1.15, .3); [pon(fx, 27.5 + i * .18, marimba(84 + i * 2, .4), .13, (-1) ** i * .5) for i in range(6)]
    groove(29, 30, 1, False); [pon(fx, 29 + i * .45, np.sin(2 * np.pi * (880 if i < 3 else 1760) * tt(.11)) * np.minimum(1, (.11 - tt(.11)) * 60), .25) for i in range(3)]
    pon(fx, 30.38, obtur(), .9); pon(fx, 30.5, golpe(), .8); pon(fx, 30.5, brillo(), .4); groove(30.5, 34.5, 2); pon(fx, 32.42, soplo(.3), .5); pon(fx, 32.75, resorte(), .25); pon(fx, 33.35, marimba(91), .3); pon(fx, 33.9, ladrido(1.05), .6)
    for i, m in enumerate((48, 60, 64, 67, 72, 76, 84)): pon(mus, 34.5 + i * .012, cuerda(m, 1.5, .7), .24, (-1) ** i * .3)
    pon(mus, 34.5, bombo(), .7); pon(fx, 34.5, brillo(), .4)
    # mezcla: sala, ducking por efectos, compresión y fundido
    t = tt(1.1); ir = np.stack([fil(rng.standard_normal(len(t)), 'low', 5200) * np.exp(-5.5 * t) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, k], ir[:, k])[:n] for k in (0, 1)], 1)
    env = fftconvolve(np.abs(fx).max(1), np.ones(3000) / 3000, 'same'); duck = 1 - .5 * np.clip(env * 4, 0, 1)
    m = rev(mus * duck[:, None], .2) * 1.05 + rev(fx, .1); m = m[:int(dur * SR)]; m = np.stack([fil(m[:, k], 'high', 32) for k in (0, 1)], 1); m *= .11 / np.sqrt(np.mean(m ** 2)); m = np.tanh(m * 1.1) / 1.1; m[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
    with wave.open(str(ruta) , 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / max(1, abs(m).max() / .98) * 32000).astype('<i2').tobytes())

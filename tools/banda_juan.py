"""Banda sonora original de "Él es Juan": murga de tribuna que se desinfla mes a mes y vuelve completa al final. 100 % síntesis, más la voz.
El final cae en el mismo compás del comienzo y su cola se suma al inicio, para que el bucle no se note."""
import wave
import numpy as np
from scipy.signal import fftconvolve
import voz_juan
from voz_juan import T, FIN, DUR
from banda_lucas import SR, rng, tt, hz, fil, cuerda, marimba, piano, cuerdas, bajo, bombo, palma, hat, chasq, soplo, golpe, resorte
from banda_cafe import brillo

def metal(m, d, br=1.0):
    """Trombón/trompeta de murga."""
    t = tt(d); f = hz(m) * (1 - .03 * np.exp(-t * 45)) * (1 + .004 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t * 4)); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.minimum(1, t / .025) * np.minimum(1, (d - t) / .05) * (.72 + .28 * np.exp(-t * 7))
    y = sum(np.sin(k * ph) * k ** (-.75 - .5 * (1 - e * br)) for k in range(1, 15)); return fil(y, 'low', 5200 * br + 600) * e * .26
def murga(ac): t = tt(.5); f = 62 + 70 * np.exp(-t * 26); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-7.5 * t); y[:900] += fil(rng.standard_normal(900), 'low', 3200) * np.exp(-np.arange(900) / 190) * .8; return y * ac
def redo(ac=1): t = tt(.13); return (fil(rng.standard_normal(len(t)), 'band', [1500, 8500]) * np.exp(-26 * t) + .5 * np.sin(2 * np.pi * 205 * t) * np.exp(-34 * t)) * ac * .5
def plato(): t = tt(1.4); return fil(rng.standard_normal(len(t)), 'high', 5200) * np.exp(-3.4 * t) * .5
def coro(d, sube=0, voc=((620, 1), (1080, .7), (2500, .25))):
    """Tribuna sintética: ruido con formantes."""
    t = tt(d); n = rng.standard_normal(len(t)); y = sum(fil(n, 'band', [f * .82, f * 1.2]) * g for f, g in voc); return y * np.minimum(1, t / (.12 + sube)) * np.minimum(1, (d - t) / (.4 * d)) * .6
def grillo(d): t = tt(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 34 * t) > .2) * ((t % .62) < .26) * .16
def silbato(d=.5): t = tt(d); return np.sin(2 * np.pi * (2350 * t + 9 * np.sin(2 * np.pi * 32 * t) / 6)) * np.minimum(1, t * 90) * np.minimum(1, (d - t) * 30) * .3


def hacer(ruta, E):
    n = int((DUR + 4) * SR); mus, fx, vz = (np.zeros((n, 2)) for _ in range(3))
    def pon(dst, t, x, g=1, pan=0):
        a = int(max(0, t) * SR); x = x[:n - a] * g; dst[a:a + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.41; dst[a:a + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.41
    S0, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12 = E
    ACO = [(48, (60, 64, 67)), (53, (60, 65, 69)), (55, (59, 62, 67)), (48, (60, 64, 67))]
    MEL = [(0, 67, .5), (.5, 72, .5), (1, 72, .75), (1.75, 71, .25), (2, 72, .5), (2.5, 76, 1.2), (4, 77, .5), (4.5, 77, .5), (5, 76, .5), (5.5, 74, .5), (6, 72, .75), (7, 74, .8), (8, 74, .5), (8.5, 79, .5), (9, 79, .75), (9.75, 77, .25), (10, 76, .5), (10.5, 74, 1.2), (12, 76, .5), (12.5, 74, .5), (13, 72, 1.6)]
    def fiesta(t0, t1, fase=0, g=1, b=.4615, fin=True):       # 130 pulsos por minuto
        k = 0
        while t0 + k * b < t1 - .04:
            t = t0 + k * b; q = k + fase; r, ac = ACO[(q // 4) % 4]
            pon(mus, t, murga(1 if q % 2 == 0 else .62), .82 * g); pon(mus, t + b * .5, murga(.35), .5 * g) if q % 4 == 3 else None
            for h, v in ((0, .5), (.25, .35), (.5, .8), (.75, .5)): pon(mus, t + h * b, redo(v), .34 * g, .25)
            pon(mus, t + b * .5, palma(), .3 * g, -.3); pon(mus, t, bajo(r - 12 if q % 2 == 0 else r - 5, b * .8), .38 * g)
            for h in (.5,): [pon(mus, t + h * b, metal(m, b * .32, .7), .22 * g, (-.5, 0, .5)[j]) for j, m in enumerate(ac)]
            for x, m, d in MEL:
                if q % 16 <= x < q % 16 + 1 and t + (x - q % 16) * b < t1 - .06: z = t + (x - q % 16) * b; pon(mus, z, metal(m, min(d * b, t1 - z), 1), .5 * g, -.12); pon(mus, z, metal(m - 12, min(d * b, t1 - z), .7), .26 * g, .3)
            if q % 8 == 0: pon(mus, t, plato(), .2 * g, .4)
            k += 1
    b = .4615; pul = round((DUR - T['gritan']) / b); bf = (DUR - T['gritan']) / pul       # el final cabe exacto en pulsos enteros
    fiesta(0, S2 - .02, 0, .92, S2 / round(S2 / b)); pon(fx, 0, coro(S1 + .3), .30, .1); pon(fx, T['campeones'] - .05, coro(2.0), .36, -.1); [pon(fx, S1 + a, marimba(m, .25), .2) for a, m in ((.18, 79), (.62, 81), (1.02, 84))]; [pon(fx, S1 + a + i * .055, fil(chasq(), 'high', 2600), .22, .3) for a in (.15, .62) for i in range(5)]
    # se acaba la fiesta: está solo
    pon(fx, S2 + .02, grillo(S3 - S2 - .1), .5, .4); pon(mus, S2 + .15, metal(67, .22, .35), .34); [pon(mus, T['fecha'] + .62 + i * .21, metal(m, .2 if i < 2 else .5, .3), .30) for i, m in enumerate((64, 63, 60))]; pon(fx, T['van'], marimba(88, .4), .16); pon(fx, T['fecha'], marimba(76, .4), .18)
    # febrero: la misma tonada, en pizzicato y cojeando
    pz = lambda m, d=.35: cuerda(m, d, .35); P = S4 - S3; paso = P / 16
    for i, m in enumerate((67, 72, 72, 71, 72, 75, None, 77, 77, 75, 74, 72, None, 68, 67, None)):
        if m: pon(mus, S3 + i * paso, pz(m), .46, -.2); pon(mus, S3 + i * paso + .012, marimba(m + 12, .25), .10, .2)
        if i % 2 == 0: pon(mus, S3 + i * paso, bajo((36, 36, 41, 43)[i // 4] + (7 if i % 4 else 0), .2), .34); pon(mus, S3 + (i + 1) * paso, chasq(), .18, .3)
    pon(fx, T['perdieron'] - .04, golpe(), .8); [pon(fx, T['perdieron'] + .1 + i * .13, metal(m, .13 if i < 3 else .4, .4), .28) for i, m in enumerate((60, 59, 58, 53))]; pon(fx, T['proceso'] - .02, soplo(.2), .4); [pon(fx, T['proceso'] + .2 + i * .14, marimba(m, .2), .16) for i, m in enumerate((79, 76, 77, 72, 73, 65))]
    # abril: piano, lluvia y radio
    for a, m in ((0, 72), (.62, 71), (1.24, 72), (1.86, 67), (2.5, 68), (3.1, 65)): pon(mus, S4 + a, piano(m, 2.4, .5), .46, -.1)
    for a, tri in ((0, (48, 55, 63)), (1.86, (41, 56, 60)), (3.3, (43, 55, 59))): [pon(mus, S4 + a + j * .03, piano(m, 2.6, .4), .3) for j, m in enumerate(tri)]
    t = tt(S5 - S4); pon(fx, S4, fil(rng.standard_normal(len(t)), 'band', [900, 7000]) * np.minimum(1, t * 3) * np.minimum(1, (t[-1] - t) * 5), .055)
    d = FIN['radio'] - T['radio'] + .1; t = tt(d); sil = np.sign(np.sin(2 * np.pi * 7.5 * t)) * .5 + .5; loc = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(190 + 120 * t / d + 40 * np.sin(2 * np.pi * 3.7 * t)) / SR)); pon(fx, T['radio'] - .05, fil(loc * fil(sil, 'low', 40) + .4 * rng.standard_normal(len(t)), 'band', [700, 2900]) * (.4 + .6 * t / d), .16, .5)
    pon(fx, FIN['radio'] - .02, coro(.75, 0, ((330, 1), (760, .8), (2100, .2))), .95, .1); pon(fx, FIN['radio'] - .02, golpe(), .5)
    # junio
    pon(fx, S5 + .05, murga(1), .8); pon(fx, T['eliminados'] + .08, golpe(), 1.1); pon(fx, T['eliminados'] + .08, murga(1), .9); [pon(mus, T['eliminados'] + .1, metal(m, .8, .6), .3) for m in (36, 43, 51)]
    d = FIN['jamas'] - S6; [pon(mus, S6 + i * .11, redo(.4 + .5 * i / (d / .11)), .4) for i in range(int(d / .11))]; [pon(mus, S6, cuerdas(m, d + .1, .1), .3) for m in (43, 50, 56, 59, 62)]; pon(mus, FIN['jamas'], murga(1), .9)       # y silencio
    # catorce renuncias
    a, z = T['catorce'] + .05, FIN['catorce'] - .1
    for i in range(14): q = a + (z - a) * i / 14; pon(mus, q, pz(60 + (0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23)[i]), .5, (-1) ** i * .3); pon(fx, q, soplo(.13), .3, (-1) ** i * .5); pon(fx, q + .27, golpe(), .16)
    pon(mus, z + .1, pz(84), .5); pon(mus, z + .1, brillo((84, 91), .03), .2)
    for i, m in enumerate((60, 63, 62, 60, 67, 66, 63, 60)): pon(mus, S8 + .05 + i * .26, pz(m - 12), .5, -.2); pon(mus, S8 + .18 + i * .26, chasq(), .12, .3)
    # julio: televisor, gol de rebote
    for i in range(int((S10 - S9) / .3)): pon(mus, S9 + i * .3, pz(48 if i % 2 == 0 else 55), .32)
    pon(fx, S9, coro(S11 - S9, .3), .10, .3); pon(fx, S10 + .02, silbato(.3), .5); pon(fx, T['rebote'] + .12, resorte(), .5); pon(fx, T['rebote'] + .12, golpe(), .6); pon(fx, T['rebote'] + .36, coro(.55), .5); pon(fx, T['rebote'] + .36, fil(rng.standard_normal(4000), 'high', 2000) * np.exp(-np.arange(4000) / 900), .2)
    for i in range(3): pon(fx, S11 + .1 + i * .42, murga(.8), .34); pon(fx, S11 + .22 + i * .42, murga(.5), .22)          # corazón
    pon(fx, S11 + .22, marimba(72, .2), .12); pon(fx, S11 + .42, marimba(79, .2), .12); pon(fx, T['susurro'] - .14, soplo(.18), .6); pon(fx, T['susurro'] - .08, brillo((84, 88, 91), .04), .3)
    d = T['gritan'] - T['susurro']; [pon(mus, T['susurro'] + i * d / 12, redo(.08 + .075 * i), .4) for i in range(12)]
    # todo otra vez, y empalme
    fiesta(T['gritan'], DUR, (16 - pul) % 16, 1.0, bf); pon(fx, T['gritan'], plato(), .5); pon(fx, T['gritan'] - .02, coro(1.7), .6); pon(fx, DUR - .7, coro(.7, .5), .34); paso = (T['cuadro'] - .05 - S12) / 5
    for i in range(5): pon(fx, S12 + i * paso, soplo(.14), .4, (-1) ** i * .4); pon(fx, S12 + i * paso + .07, marimba((79, 81, 84, 86, 88)[i], .3), .22)
    for i in range(6): pon(fx, T['cuadro'] + i * .04, marimba((72, 76, 79, 84, 88, 91)[i], .4), .16)
    pon(fx, DUR - .64, soplo(.62, 300, 6000), .5)
    # voz
    for k, a, y, _ in voz_juan.cargar(): pon(vz, a, y, 1 / 1.41 * 1.0)
    t = tt(1.0); ir = np.stack([fil(rng.standard_normal(len(t)), 'low', 5200) * np.exp(-7 * t) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, k], ir[:, k])[:n] for k in (0, 1)], 1)
    ev = fftconvolve(np.abs(vz).max(1), np.ones(5000) / 5000, 'same'); duck = 1 - .66 * np.clip(ev * 14, 0, 1); duck = fftconvolve(duck, np.ones(3000) / 3000, 'same')
    m = rev(mus, .16) * .34 + rev(fx, .12) * .42; m = np.stack([fil(m[:, k], 'high', 36) for k in (0, 1)], 1); m = np.tanh(m * 1.1) / 1.1 * duck[:, None]
    # hueco en 1,5–4 kHz mientras habla, para que se le entienda todo
    q = np.clip(ev * 14, 0, 1)[:, None]; m = m - q * .45 * np.stack([fil(m[:, k], 'band', [1400, 4200]) for k in (0, 1)], 1); m = m + rev(vz, .05) * 1.0
    N = round(DUR * SR); cola = m[N:N + int(1.2 * SR)].copy(); m = m[:N]; m[:len(cola)] += cola * .8
    with wave.open(str(ruta), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / max(1, abs(m).max() / .98) * 32000).astype('<i2').tobytes())
    return m, vz[:N], duck

"""Música y efectos originales de los cortos de enero (100 % síntesis) más la voz. Cada comienzo empalma con el mismo cuerpo."""
import re, subprocess, wave
import numpy as np
import guiones_voz
from scipy.signal import fftconvolve
from cortos_enero import VOZ, DIR, RIT, HIST, linea
from banda_lucas import SR, rng, tt, fil, cuerda, marimba, piano, cuerdas, bajo, palma, chasq, soplo, golpe, resorte, obtur
from banda_cafe import brillo
from banda_juan import metal, murga, redo, plato

def _pcm(f, filtro, x=None):
    a = ['ffmpeg', '-v', 'error'] + (['-i', str(f)] if x is None else ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']) + ['-af', filtro, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, input=None if x is None else x.astype('f4').tobytes(), capture_output=True, check=True).stdout, 'f4').astype(float)
def hacer(ruta, h, p):
    To, Fo, _, D0 = linea(VOZ[h]['op'][p]); Tc, Fc, _, Dc = linea(VOZ[h]['cu']); T = {**To, **{k: v + D0 for k, v in Tc.items()}}; FIN = {**Fo, **{k: v + D0 for k, v in Fc.items()}}; DUR = D0 + Dc; n = int((DUR + 3) * SR); mus, fx, vz = (np.zeros((n, 2)) for _ in range(3))
    def pon(dst, t, x, g=1, pan=0):
        a = int(max(0, t) * SR); x = x[:max(0, n - a)] * g; dst[a:a + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.41; dst[a:a + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.41
    pz = lambda m, d=.35: cuerda(m, d, .35)
    def sigilo(a, z, b=.30, g=1):          # pizzicato de detective
        for i in range(int((z - a) / b)):
            m = (48, None, 55, None, 51, None, 54, 55)[i % 8]; t = a + i * b
            if m: pon(mus, t, pz(m), .55 * g, -.2); pon(mus, t, bajo(m - 12, .2), .3 * g)
            if i % 2: pon(mus, t, chasq(), .16 * g, .35)
            if i % 16 in (10, 11, 13): pon(mus, t, marimba({10: 75, 11: 74, 13: 72}[i % 16], .3), .22 * g, .3)
    def alegre(a, z, b=.25, g=1):          # ukelele, marimba y palmas
        AC = [(48, (60, 64, 67)), (57, (60, 64, 69)), (53, (60, 65, 69)), (55, (59, 62, 67))]; ME = [76, None, 79, 76, None, 74, 72, None, 76, 77, None, 76, 74, None, 72, None, 77, None, 81, 79, None, 77, 76, None, 74, 76, None, 74, 71, None, 72, None]
        for i in range(int((z - a) / b)):
            t = a + i * b; r, ac = AC[(i // 8) % 4]
            if i % 8 in (0, 2, 3, 5, 6): [pon(mus, t + j * .012, cuerda(m, .4, .5), .26 * g, .3) for j, m in enumerate(ac)]
            if i % 4 == 0: pon(mus, t, bajo(r - 12, .4), .42 * g); pon(mus, t, murga(.5), .4 * g)
            if i % 4 == 2: pon(mus, t, palma(), .26 * g, -.3)
            pon(mus, t, redo(.22), .16 * g, .2)
            if ME[i % 32]: pon(mus, t, marimba(ME[i % 32], .4), .34 * g, -.15)
    def tierno(a, z, g=1):
        b = (z - a) / 8
        for i, (x, tri) in enumerate(((76, (48, 55, 64)), (74, None), (72, (45, 52, 60)), (71, None), (69, (41, 53, 57)), (72, None), (74, (43, 50, 59)), (79, None))):
            pon(mus, a + i * b, piano(x, 2.6, .6), .5 * g, -.1)
            if tri: [pon(mus, a + i * b + j * .05, piano(m, 2.8, .4), .32 * g) for j, m in enumerate(tri)]; [pon(mus, a + i * b, cuerdas(m + 12, 2 * b + .4, .5), .10 * g) for m in tri]
    E = {k: T[k] - .1 for k, _ in HIST[h]['esc']}
    if h == 'acusado':
        if p == 'A': [pon(mus, i * .3, metal(m, .24, .8), .34) for i, m in enumerate((60, 60, 67)) if i * .3 < T['torta'] - .1]; pon(fx, T['torta'], golpe(), .9); pon(fx, T['torta'], plato(), .4); sigilo(T['torta'] + .2, D0)
        if p == 'B': pon(fx, 0, obtur(), .8); pon(fx, T['segun'] - .02, obtur(), .6); sigilo(.15, D0); pon(fx, T['segun'] + .1, marimba(64, .5), .3)
        if p == 'C': sigilo(.1, D0); pon(fx, .15, resorte(), .4); pon(fx, T['ver'], resorte(), .45)
        if p == 'D': [pon(fx, .1 + i * .24, chasq(), .8, -.3) for i in range(5)]; [pon(mus, .05 + i * .3, pz(m), .6) for i, m in enumerate((48, 51, 54, 57))]; pon(fx, 1.35, golpe(), 1.0); pon(fx, 1.38, plato(), .3); [pon(fx, 1.5 + i * .2, metal(m, .18 if i < 2 else .5, .4), .3) for i, m in enumerate((63, 62, 60))]
        sigilo(D0, T['entonces'] - .1); pon(fx, T['dice'] + .1, marimba(63, .5), .24); pon(fx, T['hablar'] + .8 / RIT, soplo(.25), .5); pon(fx, T['fiscal'] + .69, golpe(), 1.0); [pon(fx, T['testigo'] + i * .3, marimba(m, .3), .14) for i, m in enumerate((67, 66, 65))]
        d = T['ojitos'] - T['entonces']; [pon(mus, T['entonces'] + i * .1, redo(.1 + .4 * i * .1 / d), .4) for i in range(int(d / .1))]; [pon(mus, T['entonces'], cuerdas(m, d, .8), .22) for m in (43, 50, 56, 59)]
        pon(fx, T['ojitos'] - .05, brillo(), .5); [pon(mus, T['ojitos'], cuerdas(m, 1.5, .1), .17) for m in (60, 64, 67, 72, 76)]; [pon(fx, T['ojitos'] + .3 + i * .16, marimba(m, .3), .2) for i, m in enumerate((84, 88, 91, 96))]
        pon(fx, T['caso'] + .2, golpe(), 1.1); [pon(mus, T['caso'] + .2 + i * .2, metal(m, .18 if i < 2 else .5, .4), .26) for i, m in enumerate((63, 62, 60))]
        for i in range(4): pon(fx, E['once'] + .1 + i * .34, soplo(.14), .4); pon(fx, E['once'] + .26 + i * .34, golpe(), .7)
        sigilo(E['once'], T['solo'] - .15, .3, .5); tierno(T['solo'] - .1, E['cuadro'], 1.1); pon(fx, E['cuadro'] + .75, soplo(.2), .6); pon(fx, E['cuadro'] + .85, brillo(), .4); alegre(E['cuadro'] + .02, E['gato'] - .1); pon(fx, T['manda'] + 1.5, plato(), .4); [pon(fx, T['manda'] + 1.95 + i * .3, marimba(84 + 3 * i, .4), .4) for i in (0, 1)]
        pon(fx, E['gato'], soplo(.3), .4); pon(fx, E['gato'] + .38, golpe(), .8); pon(fx, E['gato'] + .38, resorte(), .25); sigilo(E['gato'] + .4, DUR, .3, .8)
    else:
        if p == 'A': [pon(fx, .3 + i * .1, chasq(), .4) for i in range(4)]; alegre(0, T['serio'] - .06, .22, .8); pon(fx, T['serio'], golpe(), .8); [pon(fx, T['serio'] + .1 + i * .18, metal(m, .16 if i < 2 else .5, .4), .26) for i, m in enumerate((64, 63, 60))]
        if p == 'B': alegre(0, T['cero'] - .06, .22, .8); [pon(fx, .1 + i * .06, marimba(72 + i % 12, .1), .10) for i in range(16)]; pon(fx, T['cero'], golpe(), .9); [pon(fx, T['cero'] + .1 + i * .2, metal(m, .16 if i < 2 else .5, .4), .26) for i, m in enumerate((64, 63, 60))]
        if p == 'C': pon(fx, 0, obtur(), .8); sigilo(.1, D0, .26); pon(fx, T['pruebas'] + .12, golpe(), 1.0)
        for i, k in enumerate(('cumple', 'playa', 'navidad')): pon(fx, T[k] - .1, obtur(), .55); pon(fx, T[k] + (.95, .88, 1.08)[i] / RIT, soplo(.2), .4); pon(fx, T[k] + (1.15, 1.08, 1.28)[i] / RIT, marimba((79, 76, 60)[i], .5), .4)
        alegre(D0, E['dicem'] + .02, .25, .75); alegre(E['dicem'], T['junten'] - .05, .25, .5); [pon(fx, T['junten'] + i * .62, marimba(84 + 3 * i, .3), .25) for i in (0, 1)]; pon(fx, T['junten'] + 1.35, obtur(), .8)
        tierno(T['estuviera'] - .15, E['juntamos'], 1.15); pon(fx, T['mirando'] + .1, brillo((76, 79, 84, 88)), .22); alegre(E['juntamos'], E['ahora'] if 'ahora' in E else T['ahora'] - .1, .25, .8); [pon(fx, E['juntamos'] + i * .42, soplo(.16), .4) for i in range(3)]
        d = T['todos'] - T['ahora']; [pon(mus, T['ahora'] - .1 + i * .08, redo(.1 + .5 * i * .08 / d), .4) for i in range(int((d + .05) / .08))]; pon(fx, T['ahora'] + .1, soplo(d, 300, 6000), .6); pon(fx, T['todos'] - .1, plato(), .5); pon(fx, T['todos'] - .1, brillo(), .5); alegre(T['todos'] - .1, T['cedula'] - .04, .25, 1.05)
        pon(fx, T['cedula'], golpe(), .7); pon(fx, T['cedula'] + .05, resorte(), .4); sigilo(T['cedula'] + .3, FIN['cedula'], .26, .6); [pon(mus, FIN['cedula'] + .1 + i * .16, marimba(m, .5), .4) for i, m in enumerate((72, 76, 79, 84))]; alegre(T['cedula'] + 1.9, DUR - .5, .25, .9); pon(fx, T['cedula'] + 1.95, plato(), .4); [pon(fx, T['cedula'] + 2.45 + i * .3, marimba(84 + 3 * i, .4), .4) for i in (0, 1)]; [pon(mus, DUR - .5, metal(m, .4, .7), .2) for m in (60, 64, 67, 72)]
    lic = guiones_voz.licencia(h); x = _pcm(lic[0] if lic else DIR / f'voz/{h}.mp3', 'highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=110')
    for k, a, b, g, w in (VOZ[h]['op'][p] if isinstance(VOZ[h]['op'][p], list) else []) + VOZ[h]['cu']:
        y = _pcm(None, f'atempo={RIT}', x[int(a * SR):int(b * SR)]); y = y * {'gato': .11, 'solo': .13, 'mirando': .13, 'estuviera': .13}.get(k, .155) / np.sqrt(np.mean(y ** 2)); y = .85 * np.tanh(y / .85); q = int(.01 * SR); y[:q] *= np.linspace(0, 1, q); q = int(.03 * SR); y[-q:] *= np.linspace(1, 0, q); pon(vz, T[k], y, 1 / 1.41)
    if lic:      # «Trae stickers y hoja para colorear», dentro de la pausa del cierre
        y = x[int(lic[1]['trae']['a'] * SR):int(lic[1]['trae']['b'] * SR)]; y = np.tanh(y * .155 / np.sqrt(np.mean(y ** 2)) / .85) * .85; q = int(.02 * SR); y[:q] *= np.linspace(0, 1, q); y[-q:] *= np.linspace(1, 0, q); pon(vz, FIN['manda' if h == 'acusado' else 'cedula'] + (.45 if h == 'acusado' else .9), y, 1 / 1.41)
    t = tt(1.0); ir = np.stack([fil(rng.standard_normal(len(t)), 'low', 5200) * np.exp(-7 * t) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rev = lambda x, g: x + g * np.stack([fftconvolve(x[:, k], ir[:, k])[:n] for k in (0, 1)], 1)
    ev = fftconvolve(np.abs(vz).max(1), np.ones(5000) / 5000, 'same'); q = np.clip(ev * 14, 0, 1); duck = fftconvolve(1 - .62 * q, np.ones(3000) / 3000, 'same')
    m = rev(mus, .16) * .36 + rev(fx, .12) * .42; m = np.stack([fil(m[:, k], 'high', 36) for k in (0, 1)], 1); m = np.tanh(m * 1.1) / 1.1 * duck[:, None]; m -= q[:, None] * .45 * np.stack([fil(m[:, k], 'band', [1400, 4200]) for k in (0, 1)], 1); m += rev(vz, .05); m = m[:round(DUR * SR)]; f = int(.06 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None]
    b = ruta.with_suffix('.bruto.wav')
    with wave.open(str(b), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / max(1, abs(m).max() / .98) * 32000).astype('<i2').tobytes())
    g = 0
    for k in range(3):   # máster: −14 LUFS, pico contenido
        s = subprocess.run(['ffmpeg', '-nostats', '-i', str(ruta if k else b), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; g += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(b), '-af', f'volume={g:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(ruta)], check=True)

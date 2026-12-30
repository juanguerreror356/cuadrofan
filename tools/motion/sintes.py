"""Instrumentos y mezcla para las piezas de tools/motion. Todo sintetizado aquí: sin música ni sonidos de terceros."""
import re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'tools')); SR = 44100; rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def fil(x, b, f): return sosfilt(butter(2, f, b, fs=SR, output='sos'), x)
def ruido(d): return rng.standard_normal(int(d * SR))
def bombo(k=1): t = T(.4); return np.sin(2 * np.pi * (44 * t + 95 / 26 * (1 - np.exp(-26 * t)))) * np.exp(-8 * t) * k
def hat(): t = T(.05); return fil(ruido(.05)[:len(t)], 'high', 7500) * np.exp(-t * 90)
def caja(): t = T(.22); return fil(ruido(.22)[:len(t)], 'band', [900, 6000]) * np.exp(-t * 22) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26)
def bajo(m, d): t = T(d); f = hz(m); return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t))) * np.minimum(1, t * 90) * np.exp(-t * 2.4)
def piano(m, d=2.2): t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.3 + .9 * k)) / k ** 1.25 for k in range(1, 7)) * np.minimum(1, t * 500)
def pluma(m, d=.7): t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4.5 + 3 * k)) / k for k in (1, 2, 3, 5)) * np.minimum(1, t * 400)
def sierra(f, t): p = np.cumsum(np.full(len(t), f) if np.isscalar(f) else f) / SR; return sum(np.sin(2 * np.pi * k * p) / k for k in range(1, 14))
def arco(m, d=.16): t = T(d); return fil(sierra(hz(m), t) + sierra(hz(m) * 1.004, t), 'low', 2600) * np.minimum(1, t * 120) * np.exp(-t * 13)      # cuerda corta, de tensión
def braam(m=26, d=2.4): t = T(d); y = sum(sierra(hz(m + i) * (1 + e), t) for i in (0, 12, 19) for e in (-.004, .003)); c = np.exp(-t * 1.3); y = fil(y, 'low', 420) * .7 + fil(y, 'low', 1500) * c * .45; return np.tanh(y * .55) * np.minimum(1, t * 45) * np.exp(-t * 1.15)
def pad(ms, d): t = T(d); y = sum(np.sin(2 * np.pi * hz(m) * (1 + e) * t + i) for i, m in enumerate(ms) for e in (-.002, .0018)); return fil(y, 'low', 1800) * np.minimum(1, t / .35) * np.minimum(1, (d - t) / .4)
def coro(ms, d): t = T(d); v = 1 + .006 * np.sin(2 * np.pi * 5.2 * t); y = sum(sierra(hz(m) * v * (1 + e), t) for m in ms for e in (-.003, .002)); return (fil(y, 'band', [600, 1100]) + .5 * fil(y, 'band', [2300, 3100])) * np.minimum(1, t / .22) * np.minimum(1, (d - t) / .3)
def barre(d, f0, f1, forma):
    x = ruido(d); o = np.zeros_like(x); n = 20; w = len(x) // n
    for i in range(n + 1): f = f0 * (f1 / f0) ** (i / n); o += fil(x, 'band', [f * .7, min(20000, f * 1.4)]) * np.maximum(0, 1 - abs(np.arange(len(x)) - i * w) / w)
    u = np.linspace(0, 1, len(x)); return o * (u ** 2.4 * (1 - u) ** .25 * 2 if forma == 'sube' else (1 - u) ** 2.2 * np.minimum(1, u * 25) if forma == 'baja' else np.sin(np.pi * u) ** 2)
def golpe(d=1.4): t = T(d); return np.tanh(1.9 * np.sin(2 * np.pi * (32 * t + 62 / 13 * (1 - np.exp(-13 * t))))) * np.exp(-2.9 * t) + .5 * fil(ruido(d)[:len(t)], 'low', 900) * np.exp(-24 * t)
def pop(m=84): t = T(.12); return np.sin(2 * np.pi * (hz(m) * t + 30 * (1 - np.exp(-40 * t)))) * np.exp(-34 * t)
def clic(): t = T(.05); return fil(ruido(.05)[:len(t)], 'band', [1800, 8000]) * np.exp(-t * 130)
def campana(m, d=1.8): t = T(d); return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (2.2 + k)) / k for k in (1, 2.01, 3.02, 5.1))
def aullido(d=.95): t = T(d); u = t / d; f = np.interp(u, [0, .18, .45, .75, 1], [330, 560, 720, 690, 470]) * (1 + .014 * np.sin(2 * np.pi * 6.5 * t) * u); y = sierra(f, t); return (fil(y, 'band', [450, 1100]) + .5 * fil(y, 'band', [1300, 2600])) * np.sin(np.pi * np.clip(u, 0, 1)) ** .5 * (1 + .1 * ruido(d)[:len(t)])
def raya(d=.42): t = T(d); f = 900 * np.exp(-t * 5) + 120; return fil(sierra(f, t) * .5 + ruido(d)[:len(t)] * .7, 'band', [500, 4200]) * np.sin(np.pi * np.minimum(1, t / d)) * np.exp(-t * 3)
class Mezcla:
    def __init__(s, dur): s.n = int(dur * SR); s.M = np.zeros((s.n, 2)); s.F = np.zeros((s.n, 2)); s.V = np.zeros(s.n)
    def pon(s, B, t, y, k=1, pan=0):
        a = int(max(0, t) * SR); y = y[:max(0, s.n - a)] * k
        if len(y): B[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4) * 1.41; B[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4) * 1.41
    m = lambda s, *a, **k: s.pon(s.M, *a, **k)
    f = lambda s, *a, **k: s.pon(s.F, *a, **k)
    def voz(s, toma, L):
        import con_voz
        for t, k in L: y = con_voz.frase(toma, k); a = int(t * SR); y = y[:s.n - a]; s.V[a:a + len(y)] += y; print(k, t, round(t + len(y) / SR, 2))
    def guarda(s, out, vm=.30, vf=.42, sala=.16, eco=(0, 0), celular=False):      # celular: menos retumbe y más cuerpo, para parlantes pequeños
        ir = ruido(1.7) * np.exp(-np.arange(int(1.7 * SR)) / SR * 3.6); ir = fil(ir, 'low', 5200); ir /= np.sqrt(np.sum(ir ** 2))
        hum = lambda B: np.stack([B[:, c] + sala * 1.6 * fftconvolve(B[:, c], np.roll(ir, 331 * c))[:s.n] for c in (0, 1)], 1); M, F = hum(s.M), hum(s.F); V = s.V.copy()
        if eco[1]: a, b = int(eco[0] * SR), int(eco[1] * SR); q = np.zeros(s.n); q[a:b] = s.V[a:b]; V += .22 * fftconvolve(q, ir)[:s.n]
        for B in (M, F): B[:] = np.stack([fil(B[:, c], 'high', 30) for c in (0, 1)], 1)
        if celular: M = np.stack([M[:, c] - .6 * fil(M[:, c], 'low', 140) + 1.2 * fil(M[:, c], 'band', [250, 1400]) for c in (0, 1)], 1)
        q = np.convolve(np.abs(s.V), np.ones(5000) / 5000, 'same'); q = np.convolve(np.clip(q * 15, 0, 1), np.ones(3500) / 3500, 'same'); M *= .42 / max(1e-6, np.sqrt(np.mean(M ** 2))) * vm
        x = np.tanh((M * (1 - .55 * q)[:, None] + F * vf * (1 - .25 * q)[:, None] + V[:, None] * 1.2) * .95); x[-4000:] *= np.linspace(1, 0, 4000)[:, None]; out = Path(out); br = out.with_suffix('.bruto.wav')
        with wave.open(str(br), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / abs(x).max() * 31000).astype('<i2').tobytes())
        v = 0
        for k in range(3):
            r = subprocess.run(['ffmpeg', '-nostats', '-i', str(out if k else br), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; v += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(br), '-af', f'volume={v:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(out)], check=True)

"""Voz, música y efectos de tools/motion/pared.html. Uso: python3 tools/motion/banda_pared.py salida.wav"""
import json, sys, wave, subprocess, re
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'tools')); import con_voz
SR = 44100; D = 17.7; N = int(D * SR); rng = np.random.default_rng(7); M = np.zeros((N, 2)); FX = np.zeros((N, 2)); V = np.zeros(N)
def fil(x, b, f): return sosfilt(butter(2, f, b, fs=SR, output='sos'), x)
def pon(B, t, y, k=1, pan=0):
    a = int(max(0, t) * SR); y = y[:max(0, N - a)] * k
    if len(y): B[a:a + len(y), 0] += y * np.cos((pan + 1) * np.pi / 4) * 1.41; B[a:a + len(y), 1] += y * np.sin((pan + 1) * np.pi / 4) * 1.41
T = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bombo(): t = T(.32); return np.sin(2 * np.pi * (46 * t + 95 / 28 * (1 - np.exp(-28 * t)))) * np.exp(-9 * t) + .25 * rng.standard_normal(len(t)) * np.exp(-260 * t)
def hat(d=.05): t = T(d); return fil(rng.standard_normal(len(t)), 'high', 7500) * np.exp(-t * 90)
def chasq(): t = T(.16); return fil(rng.standard_normal(len(t)), 'band', [1300, 4200]) * (np.exp(-t * 60) + .6 * np.exp(-((t - .012) ** 2) * 9e4))
def bajo(m, d): t = T(d); f = hz(m); return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t))) * np.minimum(1, t * 90) * np.exp(-t * 2.4)
def pluma(m, d=.7): t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4.5 + 3 * k)) / k for k in (1, 2, 3, 5)) * np.minimum(1, t * 400)
def pad(ms, d): t = T(d); y = sum(np.sin(2 * np.pi * hz(m) * (1 + e) * t + i) for i, m in enumerate(ms) for e in (-.002, .0018)); return fil(y, 'low', 1500) * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3)
def barre(d, f0, f1, forma):
    x = rng.standard_normal(int(d * SR)); o = np.zeros_like(x); n = 20; w = len(x) // n
    for i in range(n + 1):
        c = np.zeros_like(x); m = i * w; q = np.maximum(0, 1 - abs(np.arange(len(x)) - m) / w); f = f0 * (f1 / f0) ** (i / n); o += fil(x, 'band', [f * .7, min(20000, f * 1.4)]) * q
    u = np.linspace(0, 1, len(x)); return o * (u ** 2.4 * (1 - u) ** .25 * 2 if forma == 'sube' else (1 - u) ** 2.2 * np.minimum(1, u * 25))
def golpe(): t = T(1.1); return np.tanh(1.8 * np.sin(2 * np.pi * (34 * t + 60 / 14 * (1 - np.exp(-14 * t))))) * np.exp(-3.4 * t) + .5 * fil(rng.standard_normal(len(t)), 'low', 900) * np.exp(-26 * t)
def pop(m=84): t = T(.12); return np.sin(2 * np.pi * (hz(m) * t + 30 * (1 - np.exp(-40 * t)))) * np.exp(-34 * t)
def clic(): t = T(.05); return fil(rng.standard_normal(len(t)), 'band', [1800, 8000]) * np.exp(-t * 130)
def campana(m): t = T(1.8); return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (2.2 + k)) / k for k in (1, 2.01, 3.02, 5.1))
# ---- música: tensión corta, silencio en la pared vacía y entra completa con «Mándanos tres»
B = .5; AC = [(45, (57, 60, 64, 67)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 69))]
for i in range(14): pon(M, i * .25, hat(), .25 if i % 2 else .15, .3); pon(M, i * .25, bajo(33, .2), .30) if i % 2 == 0 else None
for i in range(7): pon(M, i * .5, chasq(), .16, -.3)
t0 = 5.38
for i in range(int((13.9 + 3.3 - t0) / B)):
    t = t0 + i * B; r, ac = AC[(i // 4) % 4]; fin = t > 13.85
    pon(M, t, bombo(), .85); pon(M, t + B / 2, hat(), .34, .25); pon(M, t + B / 4, hat(), .12, -.3); pon(M, t + 3 * B / 4, hat(), .14, .4)
    if i % 2: pon(M, t, chasq(), .42, -.1)
    pon(M, t + B / 2, bajo(r, .24), .55); pon(M, t + 3 * B / 4, bajo(r + (12 if i % 4 == 3 else 0), .12), .38)
    if i % 4 == 0: pon(M, t, pad(ac, min(2.3, 17.2 - t)), .045)
    for j, (o, a) in enumerate(((0, 0), (.75 * B, 2), (1.25 * B, 1), (1.5 * B, 3))[:4] if i % 2 == 0 else ()): pon(M, t + o, pluma(ac[a] + 12), .16, (-.4, .4)[j % 2])
pon(M, 17.0, pad((57, 60, 64, 69), .7), .06); pon(M, 17.0, golpe(), .3); pon(M, 17.0, campana(81), .12)
# ---- efectos, pegados a la imagen
[pon(FX, x, clic(), .3 + .1 * (i % 3), (-.5, 0, .5)[i % 3]) for i, x in enumerate(np.concatenate([np.arange(.12, 1.8, .15), np.arange(1.8, 3.0, .055)]))]
pon(FX, 1.8, golpe(), .5); pon(FX, 2.62, golpe(), .35); pon(FX, 2.95, barre(.75, 300, 6500, 'sube'), .5); pon(FX, 3.42, barre(.5, 5000, 250, 'baja'), .55); pon(FX, 4.55, golpe(), 1.15)
[pon(FX, 5.5 + i * .13, barre(.35, 900, 3500, 'baja'), .3, (0, -.6, .6)[i]) for i in range(3)]; [pon(FX, 5.62 + i * .13, pop(79 + 3 * i), .25) for i in range(3)]
pon(FX, 7.12, barre(1.02, 250, 9000, 'sube'), .65); pon(FX, 8.12, golpe(), .9); pon(FX, 8.14, campana(76), .16); pon(FX, 8.2, campana(83), .1, .4)
pon(FX, 9.74, pop(76), .4); pon(FX, 9.86, pop(83), .45); pon(FX, 10.2, barre(.95, 700, 4200, 'baja'), .42); pon(FX, 10.78, golpe(), .5); pon(FX, 11.6, barre(.3, 800, 3000, 'baja'), .3); pon(FX, 11.72, golpe(), .7); pon(FX, 12.7, pop(81), .25)
[pon(FX, x, barre(.28, 900, 3200, 'baja'), .22, p) for x, p in ((13.95, 0), (14.12, -.6), (14.5, .6))]; pon(FX, 14.45, pop(79), .3); pon(FX, 14.8, pop(84), .3); pon(FX, 15.25, pop(88), .2)
for t, k in ((.10, 'mo0'), (1.75, 'mo1'), (3.55, 'mo2'), (5.35, 'mo3'), (7.15, 'mo4'), (9.5, 'mo5'), (11.42, 'mo8'), (14.15, 'mo7')):
    y = con_voz.frase('pmo2' if k == 'mo8' else 'pmo', k); a = int(t * SR); V[a:a + len(y)] += y[:N - a]; print(k, t, round(t + len(y) / SR, 2))
for B_ in (M, FX): B_[:] = np.stack([fil(B_[:, c], 'high', 32) for c in (0, 1)], 1)
q = np.convolve(np.abs(V), np.ones(5000) / 5000, 'same'); q = np.convolve(np.clip(q * 15, 0, 1), np.ones(3500) / 3500, 'same')
M *= .30 / np.sqrt(np.mean(M ** 2)) * .42; mudo = np.ones(N); a, b = int(4.62 * SR), int(5.32 * SR); x = np.tanh((M * (1 - .52 * q)[:, None] + FX * .42 + V[:, None] * 1.15) * .95); x[-3000:] *= np.linspace(1, 0, 3000)[:, None]
out = Path(sys.argv[1]); br = out.with_suffix('.bruto.wav')
with wave.open(str(br), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / abs(x).max() * 31000).astype('<i2').tobytes())
v = 0
for k in range(3):
    s = subprocess.run(['ffmpeg', '-nostats', '-i', str(out if k else br), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; v += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(br), '-af', f'volume={v:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(out)], check=True)

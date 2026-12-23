"""Voces de "¿Nos conocemos?". Lee videos/salida/corto_cafe_voz/voces/{el,ella}.mp3 y cortes.json (inicio y fin de cada frase).
Si falta una voz, ese personaje sigue hablando con su instrumento. Los audios son privados: no van al repositorio."""
import json, subprocess
import guiones_voz
from pathlib import Path
import numpy as np
SR = 44100
DIR = Path(__file__).resolve().parent.parent / 'videos/salida/corto_cafe_voz'
# inicio de cada frase en la historia; es el mismo orden de los diálogos del guion
TIEMPOS = {'el': (0, 3.98, 7.75, 10.55, 13.5, 18.3, 19.6, 41.1, 43.3, 47.5), 'ella': (1.42, 5.52, 9.12, 15.5, 21.9, 45.3, 48.95)}
# el gancho necesita aire: la primera frase dura más que con el fagot y ella responde un poco después
REAL, HIST = (0, 1.80, 3.75), (0, 1.35, 3.30)
def historia(t): return float(np.interp(t, REAL, HIST)) if t < 3.75 else t
def real(t): return float(np.interp(t, HIST, REAL)) if t < 3.30 else t


def _lee(f, filtro='anull', entrada=None):
    a = ['ffmpeg', '-v', 'error'] + (['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-'] if entrada is not None else ['-i', str(f)]) + ['-af', filtro, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, input=None if entrada is None else entrada.astype('f4').tobytes(), capture_output=True, check=True).stdout, 'f4').astype(float)
def _junta(x, hueco=.11):
    """Acorta los silencios internos largos de una frase."""
    r = np.sqrt(np.convolve(x ** 2, np.ones(882) / 882, 'same')); q = r < .012; k = int(hueco * SR); fuera = np.zeros(len(x), bool); i = 0
    while i < len(x):
        if q[i]:
            j = i
            while j < len(x) and q[j]: j += 1
            if i > 0 and j < len(x) and j - i > k: m = (i + j) // 2; e = (j - i - k) // 2; fuera[m - e:m + e] = True
            i = j
        else: i += 1
    return x[~fuera]


def cargar(gan='A'):
    """gan B o C: otro comienzo. Se quita el primer diálogo y lo cuenta Sofía (toma r_sofia.mp3 de con_voz.py)."""
    global HIST
    if gan != 'A': HIST = REAL
    C = json.loads((DIR / 'voces/cortes.json').read_text()); L = []
    for q, T in TIEMPOS.items():
        f = DIR / f'voces/{q}.mp3'; n = guiones_voz.licencia(q)
        if n: f = n[0]; C[q] = [[d['a'], d['b']] for d in n[1].values()]
        if not f.exists() or q not in C: continue
        assert len(C[q]) == len(T), f'{q}: {len(C[q])} cortes y {len(T)} frases'
        x = _lee(f, 'highpass=f=85,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=3:attack=8:release=120'); g = np.sqrt(np.mean(np.concatenate([x[int(a * SR):int(b * SR)] for a, b in C[q]]) ** 2))
        for i, ((a, b), t) in enumerate(zip(C[q], T)):
            y = x[max(0, int((a - .03) * SR)):int((b + .06) * SR)].copy()
            if q == 'el' and i == 0: y = _lee(None, 'atempo=1.12', _junta(y))
            y *= (.17 / g) ** .4 * (.17 / np.sqrt(np.mean(y ** 2))) ** .6      # iguala volumen sin aplanar la actuación
            y *= min(1, .95 / abs(y).max()); y = .8 * np.tanh(y / .8)          # picos suaves, sin recorte
            n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); n = int(.05 * SR); y[-n:] *= np.linspace(1, 0, n)
            e = np.sqrt(np.convolve(y ** 2, np.ones(1764) / 1764, 'same'))[::441]
            L.append(dict(q=q, i=i, hist=t, t=real(t), x=y, dur=len(y) / SR, boca=np.clip(e / np.percentile(e, 90), 0, 1) ** .75))
    if gan != 'A':
        L = [l for l in L if l['i']]; f, N = guiones_voz.licencia('mariana'); x = _lee(f, 'highpass=f=85,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=3:attack=8:release=120')
        for t, k in dict(B=((.02, 'ab0'), (1.86, 'ab1')), C=((.05, 'ab2'), (2.05, 'ab3')))[gan]:
            y = x[max(0, int((N[k]['a'] - .03) * SR)):int((N[k]['b'] + .06) * SR)].copy(); y *= .17 / np.sqrt(np.mean(y ** 2)); y = .8 * np.tanh(y / .8); n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); n = int(.05 * SR); y[-n:] *= np.linspace(1, 0, n); L.append(dict(q='narra', i=k, hist=t, t=t, x=y, dur=len(y) / SR, boca=np.zeros(1)))
    return sorted(L, key=lambda l: l['t'])

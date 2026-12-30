"""Pone voz a los rápidos y a las historias sin voz. Cada escena dura lo que necesita su frase y la música baja mientras hablan.
Uso: python3 tools/con_voz.py NOMBRE [--audio] [--cuadros t1,t2,… hoja.png]
Voces: videos/salida/enero/voz/r_{dan,edwin,sofia}.mp3 (prueba) o las de guiones_voz.py (con licencia). CORTES tiene el inicio y el fin de cada frase en su toma."""
import subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image
import ano_nuevo
import ganchos_fuertes
import guiones_voz
import historias_mudas as HM
import rapidos_enero as Q
import rapidos_mas as M
import regalo_navidad
import san_valentin
from rapidos_mas import DIR, FPS, W, H, X264
SR = 44100; INI, COLA = .06, .20      # aire antes y después de cada frase
def _c(s): return {k: (float(a), float(b)) for k, a, b in (x.split() for x in s.split(','))}
CORTES = dict(
 dan=_c('pe0 0 1.32,pe1 1.72 3.26,pe2 3.68 4.10,pe3 4.56 5.94,pe4 6.48 6.86,pe5 7.36 8.60,pe6 8.98 9.80,pe7 10.30 13.02,ga0 13.48 14.54,ga1 15.12 16.18,ga2 16.54 17.14,ga3 17.58 18.56,ga4 18.94 19.48,ga5 19.94 20.86,ga6 21.25 21.94,ga7 22.34 24.30,hi0 24.61 27.20,hi1 27.54 28.82,hi2 29.20 30.10,hi3 30.40 31.76,hi4 32.09 32.94,hi5 33.27 34.18,hi6 34.44 35.08,hi7 35.22 36.84,qu0 37.12 38.14,qu1 38.40 39.48,qu2 39.83 41.90,qu3 42.24 44.30,qu4 44.63 45.56,qu5 45.88 47.64,je1 47.94 49.76,je2 50.12 51.76,je3 52.05 53.10,je4 53.39 54.12,je5 54.47 55.00,kit 55.30 58.95'),
 edwin=_c('pr0 0 2.12,pr1 2.48 3.08,pr2 3.40 3.94,pr3 4.40 4.84,pr4 5.10 5.90,pr5 6.24 7.58,pr6 7.80 8.50,pr7 8.82 10.36,bo0 10.64 12.94,bo1 13.22 13.84,bo2 14.22 14.76,bo3 14.98 15.98,bo4 16.12 16.78,bo5 17.06 17.96,bo6 18.20 21.48,pa0 21.88 23.34,pa1 23.62 25.10,pa2 25.38 27.54,pa3 28.06 29.40,pa4 29.60 30.20,pa5 30.52 31.98,pp0 32.28 34.08,pp1 34.46 35.90,pp2 36.20 37.64,pp3 37.86 39.84,pp4 40.14 41.76,pp5 42.06 43.88,pp6 44.12 45.48,pp7 45.76 47.46,pp8 47.68 49.48,kit 49.66 53.28'),
 sofia=_c('ma0 0 1.36,ma1 1.60 2.52,ma2 2.84 3.92,ma3 4.12 5.52,ma4 5.80 6.90,ma5 7.28 8.32,ma6 8.58 9.30,ma7 9.68 11.44,re0 11.84 13.64,re1 13.98 14.68,re2 15.02 15.64,re3 16.00 16.66,re4 16.98 17.90,re5 18.42 20.06,re6 20.24 20.94,re7 21.26 22.70,es0 23.06 24.34,es1 24.80 25.40,es2 25.72 26.24,es3 26.58 27.64,es4 27.98 28.62,es5 29.00 29.66,es6 29.84 30.86,es7 31.04 32.74,tr0 33.04 34.16,tr1 34.50 36.08,tr2 36.36 37.74,tr3 38.12 39.70,pn0 40.08 41.52,pn1 41.80 43.06,pn2 43.46 45.14,pn3 45.56 46.92,pn4 47.30 48.64,ab0 49.02 50.74,ab1 51.08 53.16,ab2 53.44 54.82,ab3 55.30 56.02,kit 56.42 60.36'))
def lista(q, k, tr=0, mu='alegre', hoy=()):
    """rápido de lista: gancho, tres propósitos con su remate, resultado y cierre"""
    a = [(0, k + '0')] + [x for i in range(3) for x in ((2 + 2.25 * i, f'{k}{2 * i + 1}'), (3.22 + 2.25 * i, f'{k}{2 * i + 2}'))] + [(8.75, k + '7'), (10.25, 'kit')]; rem = [3.25 + 2.25 * i for i in range(3)]
    return dict(q=q, seg=a, c0=10.25, dur=14.5, tr=tr, mus=[(0, rem[0] - .25, mu), (rem[0] + .3, rem[1] - .25, mu), (rem[1] + .3, rem[2] - .25, mu), (rem[2] + .3, 99, 'alegre')], fx=[(0, 'bien')] + [(2 + 2.25 * i, 'pop') for i in range(3)] + [(r, 'golpe') for r in rem] + [(8.75, 'bien')])
def suelto(q, seg, **k): g = M.L[k.pop('de')]; return dict(q=q, seg=seg, c0=g['c0'], dur=g['dur'], tr=k.get('tr', 0), mus=g['mus'], fx=[e for e in g['fx'] if e[1] not in ('habla', 'miau')])
_p = lambda D: [(D, 'pp1'), (D + 2.2, 'pp2'), (D + 4.4, 'pp3'), (D + 6.6, None), (D + 6.95, 'pp4'), (D + 9.2, 'pp5'), (D + 10.62, 'pp6'), (D + 11.8, 'mariana:pn2'), (D + 13.25, 'pp7'), (D + 15.35, 'mariana:pn3'), (D + 17.2, 'mariana:pn4'), (D + 19.7, 'mariana:kit'), (D + 24.0, 'pp8')]
V = dict(perro=lista('costeno', 'pe', 2), gato=lista('grave', 'ga', -2, 'sigilo'), hincha=lista('paisa', 'hi'), persona=lista('parce', 'pr'), mama=lista('mamacosta', 'ma', 3), regalos=lista('mariana', 're', -1, 'sigilo'), escucha=lista('mariana', 'es', 1),
 quincena=suelto('parce', [(0, 'qu0'), (2.0, None), (2.3, 'qu1'), (3.5, None), (4.3, 'qu2'), (5.5, None), (6.3, 'qu3'), (7.5, None), (8.05, 'qu4'), (9.7, 'qu5'), (12.1, 'kit')], de='quincena'),
 borrosa=suelto('parce', [(0, 'bo0'), (1.75, 'bo1'), (2.45, 'bo2'), (3.15, 'bo3'), (4.1, 'bo4'), (5.3, 'bo5'), (8.2, 'bo6'), (10.4, 'kit')], de='borrosa'),
 pared=suelto('ronco', [(0, 'pa0'), (2.0, 'pa1'), (4.1, 'pa2'), (6.4, 'pa3'), (8.6, 'pa4'), (9.65, 'pa5'), (12.2, 'kit')], de='pared'),
 tres=suelto('mariana', [(0, 'tr0'), (1.8, 'tr1'), (3.5, 'tr2'), (7.4, 'tr3'), (10.3, 'kit')], de='tres'),
 perro_A=suelto('edwin', [(0, 'pp0')] + _p(3.1), de='perro_A'), perro_B=suelto('edwin', [(0, 'mariana:pn0'), (2.0, 'mariana:pn1')] + _p(3.3), de='perro_B'))
_j = lambda D: [(D, 'jn4'), (D + 2.3, None), (D + 2.75, 'grave:je1'), (D + 5.0, None), (D + 5.45, 'grave:je2'), (D + 7.7, None), (D + 9.0, 'grave:je3'), (D + 10.3, None), (D + 11.55, 'grave:je4'), (D + 12.9, 'jn5'), (D + 15.65, 'jn6'), (D + 18.6, 'jn7'), (D + 21.1, 'kit'), (D + 25.4, 'jn8'), (D + 26.55, 'grave:je5')]
V.update(persona2=lista('lina', 'pd', 2), daselo=dict(q='julieta', seg=[(i, f'da{i}') for i in range(11)] + [(11.5, 'kit')], c0=11.5, dur=15.75, tr=0, mus=[(0, 99, 'alegre')], fx=[(i, 'pop') for i in range(1, 10)] + [(10, 'bien')]),
 trae=suelto('julieta', [(0, 'tb0'), (1.7, 'tb1'), (4.5, 'tb2'), (7.1, 'traedos:tb3'), (9.9, 'pide')], de='trae'), escena=suelto('julieta', [(0, 'ec0'), (1.9, 'ec1'), (4.0, 'ec2'), (6.1, 'ec3'), (8.2, 'ec4'), (10.4, 'kit')], de='escena'),
 jefe_A=suelto('lina', [(0, 'jn0'), (1.7, 'jn1')] + _j(3.0), de='jefe_A'), jefe_B=suelto('lina', [(0, 'jn2'), (1.5, 'jn3')] + _j(3.3), de='jefe_B'))      # falta la toma de Lina: r_lina.mp3 y sus CORTES
V['regalo'] = suelto('navg', regalo_navidad.SEG, de='regalo'); V['ano'] = suelto('anon', ano_nuevo.SEG, de='ano'); V.update({h: suelto(q, seg, de=h) for h, (q, seg) in {**ganchos_fuertes.SEGS, **san_valentin.SEGS}.items()})
def _pcm(f, filtro='anull', x=None):
    a = ['ffmpeg', '-v', 'error'] + (['-i', str(f)] if x is None else ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']) + ['-af', filtro, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, input=None if x is None else x.astype('f4').tobytes(), capture_output=True, check=True).stdout, 'f4').astype(float)
TOMA, PIDELO = {}, {}      # tomas ya leídas y dónde empieza «Pídelo…» en el cierre
def frase(q, k):
    """una frase limpia: sin silencio a los lados y con volumen parejo"""
    if ':' in k: q, k = k.split(':')
    if q not in TOMA:
        n = guiones_voz.licencia(q)
        if n: CORTES[q] = {c: (d['a'], d['b']) for c, d in n[1].items()}
        PIDELO[q] = next((t for w, t in n[1]['kit']['w'] if w.startswith('Escríb')), None) if n and 'kit' in n[1] else None
        TOMA[q] = _pcm(n[0] if n else DIR / f'voz/r_{q}.mp3', 'highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=110')
    solo = k == 'pide' and PIDELO[q]; k = 'kit' if k == 'pide' else k      # «pide»: el cierre sin repetir stickers y hoja
    o = sorted(CORTES[q].values()); a, b = CORTES[q][k]; i = o.index((a, b)); a1 = max(a - .10, (o[i - 1][1] + a) / 2 if i else 0); b1 = min(b + .14, (o[i + 1][0] + b) / 2 if i + 1 < len(o) else 1e9); a1 = solo - .03 if solo else a1; y = TOMA[q][int(a1 * SR):int(b1 * SR)].copy()
    e = np.sqrt(np.convolve(y ** 2, np.ones(661) / 661, 'same')); z = np.where(e > e.max() * .035)[0]; y = y[max(0, z[0] - 700):z[-1] + 1800]; y *= .155 / np.sqrt(np.mean(y[np.abs(y) > .004] ** 2)); y = .85 * np.tanh(y / .85); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); n = int(.03 * SR); y[-n:] *= np.linspace(1, 0, n); return y
def plan(h):
    """tramos (historia → video) y voces con su instante"""
    g = V[h]; S = g['seg'] + [(g['dur'], None)]; r = 0; X, Y, vo = [0.], [0.], []
    for (a, k), (b, _) in zip(S, S[1:]):
        d = b - a
        if k: y = frase(g['q'], k); vo.append((r + INI, y, k)); d = max(d, INI + len(y) / SR + COLA)
        r += d; X.append(b); Y.append(r)
    r = np.ceil(r * FPS) / FPS; return np.array(X), np.array(Y), vo, r
def sonido(h, ruta):
    X, Y, vo, D = plan(h); g = V[h]; f = lambda t: float(np.interp(t, X, Y)) if t <= X[-1] else 99.
    M.L['_v'] = dict(dur=D, c0=f(g['c0']), tr=g['tr'], mus=[(f(a), f(b), e) for a, b, e in g['mus']], fx=[(f(a), e) for a, e in g['fx']]); M.banda_l('_v', ruta)
    with wave.open(str(ruta)) as w: m = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768
    n = round(D * SR); m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]; v = np.zeros(n)
    for t, y, _ in vo: a = int(t * SR); y = y[:n - a]; v[a:a + len(y)] += y
    q = np.convolve(np.abs(v), np.ones(6000) / 6000, 'same'); q = np.convolve(np.clip(q * 16, 0, 1), np.ones(4000) / 4000, 'same'); x = m * (.50 - .34 * q)[:, None] + v[:, None]; br = ruta.with_suffix('.mezcla.wav')
    with wave.open(str(br), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x / max(1, abs(x).max() / .98) * 32000).astype('<i2').tobytes())
    import re; k = 0
    for i in range(3):
        s = subprocess.run(['ffmpeg', '-nostats', '-i', str(ruta if i else br), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; k += -14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(br), '-af', f'volume={k:.2f}dB,aresample=176400,alimiter=limit=0.80:attack=3:release=60:level=false,aresample=44100', str(ruta)], check=True)
    return D
PLAN = {}
def imagen(h, t):
    if h not in PLAN: PLAN[h] = plan(h)[:2]
    X, Y = PLAN[h]; s = float(np.interp(t, Y, X)); return M.cuadro_l(h, s) if h in M.L else Q.cuadro_r(h, s)
def _t(a): return np.ascontiguousarray(imagen(a[0], a[1] / FPS)).tobytes()
def _m(a): return Image.fromarray(imagen(*a)).resize((270, 480), Image.LANCZOS)
def main():
    h = sys.argv[1]
    if '--cuadros' in sys.argv:
        ts = [float(x) for x in sys.argv[3].split(',')]; im = Image.new('RGB', (270 * 8, 480 * ((len(ts) + 7) // 8)))
        with Pool(4) as q: [im.paste(a, (k % 8 * 270, k // 8 * 480)) for k, a in enumerate(q.imap(_m, [(h, t) for t in ts]))]
        im.save(sys.argv[4]); return
    tmp = DIR / 'tramos'; m = tmp / f'v_{h}.wav'; D = sonido(h, m); out = DIR / f'voz_{h}.mp4'
    if '--audio' in sys.argv: print(h, round(D, 2), ' '.join(f'{k}@{t:.2f}' for t, _, k in plan(h)[2])); return
    with Pool(4) as q:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(m), *X264, '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
        for b in q.imap(_t, [(h, i) for i in range(round(D * FPS))], chunksize=4): ff.stdin.write(b)
        ff.stdin.close(); assert ff.wait() == 0
    print('ok', h, round(D, 2))
if __name__ == '__main__': main()

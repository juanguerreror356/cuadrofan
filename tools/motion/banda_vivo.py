"""Sonido de la demostración del cuadro vivo. Uso: python3 tools/motion/banda_vivo.py salida.wav env.json"""
import sys, json
from sintes import *
V = 2.7; X = Mezcla(13.4); m, f = X.m, X.f; mp = R / 'videos/salida/licencia/vivo.mp3'
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype(float); a = int(V * SR); X.V[a:a + len(v)] += v[:X.n - a]
e = np.array([np.sqrt(np.mean(v[max(0, int((i / 60 - .02) * SR)):int((i / 60 + .025) * SR)] ** 2)) for i in range(int(len(v) / SR * 60))]); e = np.clip(e / np.percentile(e, 92), 0, 1); s = 0; o = []
for x in e: s += (x - s) * (.6 if x > s else .32); o.append(round(float(s), 3))
json.dump(o, open(sys.argv[2], 'w'))
for i in range(3): f(.15 + i * .5, clic(), .4)
f(.65, barre(.8, 400, 3000, 'nada'), .5); f(1.7, barre(1.0, 300, 7000, 'sube'), .5); f(V - .02, campana(84), .3); f(V + .05, campana(91), .2)
[f(V + .3 + i * .47, pop(78 + (i * 5) % 14), .12, np.sin(i * 2)) for i in range(20)]
for i in range(18): r = (48, 45, 41, 43)[(i // 4) % 4]; m(V + .2 + i * .55, bajo(r - 12 if i % 2 else r - 5, .35), .4); m(V + .47 + i * .55, pluma(r + (12, 16, 19)[i % 3], .4), .22, (-.3, .3)[i % 2])
X.guarda(sys.argv[1], vm=.16)

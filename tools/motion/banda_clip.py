"""Sonido de los clips con remate 3D. Uso: python3 tools/motion/banda_clip.py perro|gato|media audio_del_clip.wav salida.wav"""
import sys
from sintes import *
q, clip, out = sys.argv[1:4]; co, dc = {'perro': ('co0', 3.95), 'gato': ('co1', 3.25), 'media': ('co2', 3.25), 'mama': ('ma0', 4.75)}[q]
T = 14.8; Vz = T + .55; Mm = Vz + dc + .1; mama = q == 'mama'; L = Mm + (3.65 if mama else 3.15); Z = L if mama else L + 1.75; X = Mezcla(Z + 2.6); m, f = X.m, X.f
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype(float)[:int((T + .25) * SR)]
x = fil(x, 'high', 70); x[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR)); hab = np.percentile(np.abs(x), 98); X.V[:len(x)] += x / hab * .42
# debajo del clip, casi nada: solo el tono de la escena
if q == 'perro': [m(1.0 + i * 1.7, pluma((50, 53, 49, 50, 56, 53, 49, 50)[i]), .32) for i in range(8)]; f(12.0, bombo(), .4); f(13.3, bombo(), .5)
if q == 'gato': [m(.6 + i * .62, bajo((33, 40, 36, 38)[i % 4], .5), .3) for i in range(17)]; [m(.91 + i * 1.24, hat(), .10) for i in range(9)]
if q == 'media': [m(.3 + i * .95, piano(n, 2.4), .24) for i, n in enumerate((69, 64, 65, 60, 62, 57, 65, 64, 60, 57))]; [m(11.4 + i * .16, pluma(n), .3) for i, n in enumerate((60, 64, 67, 72, 71, 72, 67, 72, 76))]
if mama: [m(t, piano(n, 3.2), .42) for t, n in ((9.6, 60), (10.1, 64), (10.6, 67), (11.1, 72), (12.6, 69), (13.1, 72), (13.6, 76), (14.1, 72), (14.6, 67))]; m(9.6, pad((48, 55, 60), 5.4), .12)
# se mete en el marco, gira y aparece el cuadro
f(T - .1, barre(.7, 400, 2600, 'nada'), .5); f(T + .5, barre(.75, 700, 5200, 'nada'), .5); f(T + 1.4, golpe(), .55); [f(T + 1.4 + i * .06, campana(84 + (0, 4, 7, 12)[i]), .13) for i in range(4)]
AC = [(48, (60, 64, 67)), (43, (59, 62, 67)), (45, (60, 64, 69)), (41, (60, 65, 69))]; B = .5; t0 = T + 1.45
for i in range(int((Z + 1.9 - t0) / B)):
    t = t0 + i * B; r, a = AC[(i // 4) % 4]
    if mama:      # sin batería: piano y colchón
        if i % 4 == 0: m(t, pad(a, 2.3), .16); m(t, piano(r, 2.6), .4)
        m(t, piano(a[i % 3] + (12 if i % 4 == 3 else 0), 2.2), .3, (-.3, .3)[i % 2]); continue
    m(t, bombo(), .6); m(t + B / 2, hat(), .3, .25); m(t + B / 2, bajo(r - 12, .24), .6)
    if i % 2: m(t, caja(), .22)
    if i % 4 == 0: m(t, pad(a, 2.1), .07)
    for j, (o, k) in enumerate(((0, 0), (.75 * B, 2), (1.25 * B, 1), (1.5 * B, 2)) if i % 2 == 0 else ()): m(t + o, pluma(a[k] + 12), .17, (-.4, .4)[j % 2])
[f(Mm + .38 + i * .16, barre(.25, 900, 4000, 'nada'), .3, (-.5, .5, 0)[i]) for i in range(3 if q in ('media', 'mama') else 2)]; f(Mm + 1.8, barre(.5, 500, 5000, 'sube'), .4); f(Mm + 2.25, campana(88), .16)
if not mama: f(L + .05, pop(76), .5); f(L + .13, pop(83), .45); f(L + .8, pop(74), .35); f(L + 1.3, clic(), .9); f(L + 1.34, campana(88, 1.2), .2); f(L + 1.42, campana(93, 1.2), .16)
f(Z, barre(.45, 700, 3600, 'baja'), .4); f(Z + .1, golpe(), .35); f(Z + .4, pop(79), .28); f(Z + .55, pop(84), .28); m(Z + 1.9, pad((60, 64, 67, 72), .7), .14)
X.voz(*(('mamafoto', [(Vz, 'ma0'), (Vz + 2.62, 'ma1'), (Mm + .02, 'ma2')]) if mama else ('colas', [(Vz, co), (Mm + .02, 'co3'), (L, 'co4')]))); X.guarda(out, vm=.20)

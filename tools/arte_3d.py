"""Saca el dibujo de los diseños que solo existen dentro de una imagen con marco, para la vista 3D.
Encuentra las cuatro esquinas de la ventana del marco y la endereza. Uso: python3 tools/arte_3d.py [--hoja prueba.png]
Salida: web_preview/assets/banco/arte3d/ID.webp. Las esquinas que no se dejan medir solas van en A_MANO (en partes de 1)."""
import json, sys
from pathlib import Path
import cv2, numpy as np
ROOT = Path(__file__).resolve().parent.parent; WEB = ROOT / 'web_preview'; D = WEB / 'assets/banco/arte3d'
A_MANO = {'H-manchester-city-haaland-chilena': [(.1678, .1529), (.8333, .1529), (.8344, .8382), (.1689, .8382)],
          'H-real-madrid-bellingham-valverde-selfie': [(.18, .1627), (.8, .1778), (.83, .856), (.1911, .8844)]}


def sin_marco(a):
    """Si quedó marco blanco alrededor, lo recorta lado por lado."""
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); m = (hsv[..., 2] > 120) & (hsv[..., 1] < 60); h, w = m.shape; x, y = m[h // 6:-h // 6].mean(0) > .6, m[:, w // 6:-w // 6].mean(1) > .6
    def borde(v):
        n = len(v) // 5; k = np.where(v[:n])[0]; s = np.where(np.diff(np.r_[k, 9999]) > 14)[0]; fin = k[s[0]] if len(k) else 0; return int(fin) + 9 if len(k) and k[0] < 15 and fin > 12 else 0
    l, r, t, b = borde(x), borde(x[::-1]), borde(y), borde(y[::-1])
    return a[t:h - b, l:w - r] if sum(v > 0 for v in (l, r, t, b)) >= 3 else a


def ventana(im):
    h, w = im.shape[:2]; hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((hsv[..., 2] > 165) & (hsv[..., 1] < 60)).astype('u1') * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), 'u1')); cs, _ = cv2.findContours(255 - m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    ok = [c for c in cs if .2 < cv2.contourArea(cv2.convexHull(c)) / (h * w) < .72 and (lambda b: b[0] > w * .06 and b[1] > h * .05 and b[0] + b[2] < w * .95 and b[1] + b[3] < h * .95)(cv2.boundingRect(c))]
    if not ok: return None
    c = cv2.convexHull(max(ok, key=lambda c: cv2.contourArea(cv2.convexHull(c)))); s = c.reshape(-1, 2).astype(float)
    q = np.array([s[(s @ v).argmax()] for v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); return q


def main():
    cat = [i for i in json.loads((ROOT / 'data/catalogo.json').read_text('utf-8'))['items'] if i['disponible_publicar'] and not i['id'].startswith('B-') and not i.get('imagen')]
    D.mkdir(parents=True, exist_ok=True); hoja = []
    ims = {i['id']: cv2.imread(str(WEB / i['mockup'].lstrip('/'))) for i in cat}; q = {k: ventana(v) for k, v in ims.items()}
    # los de fondo blanco comparten plantilla: se usa la mediana de los que sí se midieron
    pl = [k for k, v in ims.items() if v.shape[:2] == (1085, 900)]; med = np.median([q[k] for k in pl if q[k] is not None], 0)
    for k in pl:
        if q[k] is None or np.abs(q[k] - med).max() > 14: q[k] = med
    for k, v in ims.items():
        h, w = v.shape[:2]
        if k in A_MANO: q[k] = np.array(A_MANO[k]) * (w, h)
        if q[k] is None: print('SIN MEDIR', k); continue
        an, al = (np.linalg.norm(q[k][1] - q[k][0]) + np.linalg.norm(q[k][2] - q[k][3])) / 2, (np.linalg.norm(q[k][3] - q[k][0]) + np.linalg.norm(q[k][2] - q[k][1])) / 2
        if an / al > .88:   # una franja clara del dibujo se confundió con el marco: se baja hasta la proporción del cuadro
            for x, y in ((3, 0), (2, 1)): q[k][x] = q[k][y] + (q[k][x] - q[k][y]) * (an / .8 / al)
            print('completado', k, round(an / al, 2))
        c = q[k].mean(0); src = (q[k] + (c - q[k]) / np.linalg.norm(c - q[k], axis=1, keepdims=True) * 9).astype('f4')   # un poco hacia adentro: sin la sombra del marco
        out = cv2.warpPerspective(v, cv2.getPerspectiveTransform(src, np.float32([[0, 0], [800, 0], [800, 1000], [0, 1000]])), (800, 1000), flags=cv2.INTER_CUBIC)
        out = cv2.resize(sin_marco(out), (800, 1000), interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(str(D / f'{k}.webp'), out, [cv2.IMWRITE_WEBP_QUALITY, 86]); mu = cv2.resize(out, (184, 230)); cv2.putText(mu, k[2:26], (3, 225), 0, .36, (0, 255, 255), 1); hoja.append(mu)
    if '--hoja' in sys.argv:
        while len(hoja) % 10: hoja.append(np.zeros((230, 184, 3), 'u1'))
        cv2.imwrite(sys.argv[sys.argv.index('--hoja') + 1], np.vstack([np.hstack(hoja[i:i + 10]) for i in range(0, len(hoja), 10)]))
    print(len(list(D.glob('*.webp'))), 'dibujos')


if __name__ == '__main__': main()

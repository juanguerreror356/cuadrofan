"""Saca del dibujo de un cuadro su hoja para colorear y sus stickers, para mostrarlos en un video.
Uso: python3 tools/motion/kit_de.py DIBUJO SALIDA isnet.onnx '{"nombre":[[x,y],…],…}'   (cada polígono, de 0 a 1, separa un sticker)
Es una muestra para pantalla: la hoja que se imprime para el cliente se dibuja aparte."""
import json, sys
import cv2, numpy as np, onnxruntime as ort
from PIL import Image
def linea(im, fino=1.0):      # bordes gruesos y limpios: se aplana el color y se marca donde cambia
    g = im.copy()
    for _ in range(5): g = cv2.bilateralFilter(g, 9, 28, 9)
    L = cv2.cvtColor(g, cv2.COLOR_BGR2LAB).astype('f4'); A = np.zeros(L.shape[:2], 'f4')
    for c, p in ((0, 1.0), (1, .9), (2, .7)): a = cv2.GaussianBlur(L[..., c], (0, 0), 1.5 * fino); b = cv2.GaussianBlur(L[..., c], (0, 0), 3.4 * fino); A = np.maximum(A, (b - a) * p if c == 0 else np.abs(b - a) * p * .8)
    t = np.clip((A - 1.7) / 1.6, 0, 1); m = (t > .45).astype('u1'); n, l, s, _ = cv2.connectedComponentsWithStats(m); q = np.isin(l, np.flatnonzero(s[:, 4] < 110)); t[q] = 0
    return np.clip(255 - 235 * cv2.GaussianBlur(t, (0, 0), .7), 0, 255).astype('u1')
def figura(im, red):
    s = ort.InferenceSession(red, providers=['CPUExecutionProvider']); h, w = im.shape[:2]; x = cv2.resize(im, (1024, 1024)).astype('f4')[..., ::-1] / 255 - .5; m = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype('f4')})[0].squeeze(); m = (m - m.min()) / (np.ptp(m) + 1e-6)
    return np.clip((cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC) - .3) / .4, 0, 1)
def main(f, out, red, pol):
    im = cv2.imread(f) if not f.endswith('.webp') else cv2.cvtColor(np.array(Image.open(f).convert('RGB')), cv2.COLOR_RGB2BGR); h, w = im.shape[:2]
    Image.fromarray(linea(im)).convert('RGB').save(out + 'hoja1.webp', quality=92); m = figura(im, red)
    solo = im.astype('f4') * m[..., None] + 255 * (1 - m[..., None]); Image.fromarray(linea(solo.astype('u1'))).convert('RGB').save(out + 'hoja2.webp', quality=92)
    for n, p in json.loads(pol).items():
        k = np.zeros((h, w), 'u1'); cv2.fillPoly(k, [np.array([[a * w, b * h] for a, b in p], 'i4')], 255); k = cv2.GaussianBlur(k, (0, 0), 3).astype('f4') / 255 * m; k[k < .4] = 0
        B = cv2.GaussianBlur(cv2.dilate((k > .5).astype('u1') * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))), (0, 0), 2).astype('f4') / 255; k = np.clip(k * 1.6, 0, 1)
        r = im[..., ::-1] * k[..., None] + 255 * (1 - k[..., None]); y, x = np.where(B > .05); A = np.dstack([r, B * 255])[y.min():y.max() + 1, x.min():x.max() + 1].astype('u1'); I = Image.fromarray(A); I.thumbnail((620, 620)); I.save(out + n + '.webp', quality=92)
if __name__ == '__main__': main(*sys.argv[1:5])

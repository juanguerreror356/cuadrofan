"""Copias de los diseños de fútbol para los videos: tapa escudos y marcas de ropa con el color de alrededor.
Los originales del catálogo no se tocan. Uso: python3 tools/sin_escudos.py  ->  videos/salida/sin_escudos/CLAVE.webp"""
import pathlib, cv2, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent; D = R / 'videos/salida/sin_escudos'
Z = {      # zonas en una rejilla de 600 x 750: x0, y0, x1, y1
 'papa-hijo-cumple': [(380, 520, 450, 604), (242, 560, 272, 616), (272, 574, 322, 620), (446, 396, 554, 486), (168, 470, 242, 502)],
 'mama-hijo-cumple': [(98, 384, 146, 428), (176, 384, 242, 462), (0, 284, 70, 350)],
 'hincha-millos': [(92, 70, 246, 232), (300, 614, 408, 716), (132, 568, 212, 644), (490, 352, 550, 424)],
 'hincha-nacional': [(476, 88, 582, 216), (214, 348, 312, 406), (374, 332, 460, 440), ],
 'hincha-junior': [(446, 130, 600, 296), (378, 356, 456, 436), (208, 372, 290, 424)],
 'pareja-america': [(432, 0, 600, 158), (212, 378, 296, 484), (424, 400, 498, 468), (84, 344, 156, 404), (576, 352, 600, 410)],
 'papa-hija-santafe': [(10, 24, 112, 160), (8, 452, 108, 566), (106, 448, 182, 510), (196, 466, 268, 546), (324, 384, 412, 440), (416, 374, 504, 474), (514, 422, 600, 540)]}
PLANO = {'hincha-nacional': [(262, 648, 362, 750, 180, 700)], 'hincha-junior': [(104, 662, 200, 750, 215, 738)]}      # sobre el cartel: se rellena con el color del punto x, y
def limpia(k):
    a = np.array(Image.open(R / f'web_preview/assets/images-cuadros-art-{k}.webp').convert('RGB')); h, w = a.shape[:2]; m = np.zeros((h, w), 'u1')
    for x0, y0, x1, y1 in Z[k]: cv2.rectangle(m, (int(x0 * w / 600), int(y0 * h / 750)), (int(x1 * w / 600), int(y1 * h / 750)), 255, -1)
    for x0, y0, x1, y1, x, y in PLANO.get(k, []): a[int(y0 * h / 750):int(y1 * h / 750), int(x0 * w / 600):int(x1 * w / 600)] = a[int(y * h / 750), int(x * w / 600)]
    return Image.fromarray(cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA))
if __name__ == '__main__':
    D.mkdir(parents=True, exist_ok=True)
    for k in Z: limpia(k).save(D / f'{k}.webp', quality=92)

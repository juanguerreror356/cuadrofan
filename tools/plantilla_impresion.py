"""Impresión sin franjas ni textos cortados.
  python3 tools/plantilla_impresion.py medir salida.pdf
      Hoja carta con reglas numeradas: se imprime al 100 %, se recorta al tamaño del vidrio,
      se mete al marco y los números que se ven dicen cuánto tapa cada borde.
  python3 tools/plantilla_impresion.py preparar diseño.png salida.pdf --papel 200x250 --tapa 5,5,5,5
      Archivo listo para imprimir a 300 ppi. --tapa: mm que tapa el marco (arriba,derecha,abajo,izquierda).
      El diseño llena todo el papel, sin franjas. Guarda una revisión (.png) con lo que
      no se verá en rojo: si un texto o una cara toca el rojo, hay que rehacer el diseño."""
import sys, argparse
from pathlib import Path
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

def medir(sal, w=200, h=250):
    PW, PH = 215.9, 279.4
    c = canvas.Canvas(str(sal), pagesize=(PW * mm, PH * mm)); x0, y0 = (PW - w) / 2, (PH - h) / 2
    c.setLineWidth(1); c.rect(x0 * mm, y0 * mm, w * mm, h * mm)
    c.setFont('Helvetica', 8); c.drawCentredString(PW / 2 * mm, (y0 + h + 4) * mm, f'Recorta por esta línea: {w/10:g} x {h/10:g} cm. Imprime al 100 %, sin "ajustar a la página".')
    for i in range(1, 21):                       # un marco por milímetro, hasta 20 mm
        g = i % 5 == 0; c.setLineWidth(.7 if g else .2); c.setStrokeGray(0 if g else .55)
        c.rect((x0 + i) * mm, (y0 + i) * mm, (w - 2 * i) * mm, (h - 2 * i) * mm)
    c.setStrokeGray(0)
    for i in range(1, 21):                       # números escalonados para que no se pisen
        c.setFont('Helvetica-Bold', 7); s = 34 + i * 6.4
        def n(x, y):
            c.setFillGray(1); c.rect((x - 2) * mm, (y - 1.3) * mm, 4 * mm, 2.6 * mm, stroke=0, fill=1); c.setFillGray(0); c.drawCentredString(x * mm, (y - .9) * mm, str(i))
        n(x0 + s, y0 + h - i); n(x0 + s, y0 + i); n(x0 + i, y0 + s + 20); n(x0 + w - i, y0 + s + 20)
    cx, cy = PW / 2, PH / 2; c.setFont('Helvetica-Bold', 20); c.drawCentredString(cx * mm, (cy + 58) * mm, 'ARRIBA')
    c.setFont('Helvetica', 12)
    for k, t in enumerate(['1. Mide esta línea: debe dar exactamente 10 cm.', '2. Recorta por el borde de afuera y métela al marco.', '3. Tómale una foto de frente.', '4. El número más pequeño que veas en cada lado', '    son los milímetros que tapa el marco.']):
        c.drawString((cx - 47) * mm, (cy + 36 - 8 * k) * mm, t)
    c.setLineWidth(1.4); y = cy - 22; c.line((cx - 50) * mm, y * mm, (cx + 50) * mm, y * mm)
    for x in (-50, 50): c.line((cx + x) * mm, (y - 3) * mm, (cx + x) * mm, (y + 3) * mm)
    c.setFont('Helvetica-Bold', 11); c.drawCentredString(cx * mm, (y - 7) * mm, '10 cm'); c.save()

def preparar(ent, sal, w, h, tapa, ppi=300):
    im = Image.open(ent).convert('RGB'); p = lambda v: round(v / 25.4 * ppi); W, H = p(w), p(h); ar, de, ab, iz = map(p, tapa)
    k = max(W / im.width, H / im.height); n = (max(W, round(im.width * k)), max(H, round(im.height * k)))
    x, y = (n[0] - W) // 2, (n[1] - H) // 2; f = im.resize(n, Image.LANCZOS).crop((x, y, x + W, y + H))
    c = canvas.Canvas(str(sal), pagesize=(w * mm, h * mm)); c.drawImage(ImageReader(f), 0, 0, w * mm, h * mm); c.save()
    r = im.resize(n, Image.BICUBIC); g = ImageDraw.Draw(r, 'RGBA'); a = (x + iz, y + ar, x + W - de, y + H - ab)   # todo el diseño, con lo que NO se verá en rojo
    for q in ((0, 0, n[0], a[1]), (0, a[3], n[0], n[1]), (0, a[1], a[0], a[3]), (a[2], a[1], n[0], a[3])): g.rectangle(q, fill=(230, 20, 60, 150))
    g.rectangle(a, outline=(255, 255, 255), width=8); r.resize((n[0] // 3, n[1] // 3)).save(Path(sal).with_suffix('.png'))
    P = [100 * v for v in (a[1] / n[1], 1 - a[2] / n[0], 1 - a[3] / n[1], a[0] / n[0])]
    print('no se verá: arriba %.1f %%, derecha %.1f %%, abajo %.1f %%, izquierda %.1f %%' % tuple(P), '| nitidez %.0f ppi' % (ppi / k))
    if max(P) > 6: print('REHACER: se pierde demasiado borde. Pedir el diseño en 4:5 con textos y caras lejos del borde.')
    if ppi / k < 200: print('AVISO: archivo pequeño para imprimir; usar el original grande (ideal 300 ppi, mínimo 200).')

if __name__ == '__main__':
    P = argparse.ArgumentParser(); s = P.add_subparsers(dest='o', required=True); m = s.add_parser('medir'); m.add_argument('sal'); q = s.add_parser('preparar'); q.add_argument('ent'); q.add_argument('sal')
    for z in (m, q): z.add_argument('--papel', default='200x250')
    q.add_argument('--tapa', default='5,5,5,5'); A = P.parse_args(); w, h = map(float, A.papel.split('x'))
    medir(A.sal, w, h) if A.o == 'medir' else preparar(A.ent, A.sal, w, h, [float(v) for v in A.tapa.split(',')])

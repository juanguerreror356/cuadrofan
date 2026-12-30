"""Dos cortos animados con tres comienzos cada uno: "El acusado" (mascotas) y "Mamá no sale en ninguna" (juntar fotos). Historias de ficción.
La voz es privada (videos/salida/enero/voz) y hoy es solo de prueba: para publicar hay que regenerarla en un plan con uso comercial.
Uso: python3 tools/cortos_enero.py acusado|mama [--cuadros A|B|C|cuerpo t1,t2,… hoja.png]   |   sin más argumentos: tres videos"""
import math, re, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import skia
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import elenco
from elenco import *
from corto_lucas import R, W, H, FPS, RGBA, CACHE, SAM, fte, pr, sm, back, res, mez, parpadeo, img, pinta, caja, luz, vineta, marco, corazon, camara, logo, fondo
from corto_cafe import blur, globo, resp
TINTA = (43, 20, 62); AMA = (255, 206, 64); BLA = (255, 255, 255); ROJ = (214, 40, 48)
DIR = R / 'videos/salida/enero'; RIT = 1.12; INI = .12
ESTILO['nino'] = dict(pelo='corto', cab=((150, 96, 58), (104, 62, 40), (70, 40, 28), (38, 20, 16)), ropa=((255, 214, 110), (244, 172, 56), (200, 124, 30), (104, 58, 12)), corta=1, cejas=(74, 44, 28))
ESTILO['nina'] = dict(pelo='largo', cab=ESTILO['ella']['cab'], ropa=((255, 160, 150), (236, 104, 104), (186, 66, 80), (96, 24, 40)), mujer=1, cejas=(50, 30, 26))
# clave: (inicio, fin en la toma, pausa después, palabras)
VOZ = {
 'acusado': dict(op=dict(
   A=[('atencion', 0, .66, .16, 'Atención. 0'), ('torta', .90, 3.32, .22, '¡Alguien .92|se 1.3|comió 1.52|la 1.8|torta 1.94|de 2.34|cumpleaños! 2.46')],
   B=[('inocente', 3.78, 5.07, .30, 'Este 3.8|perro 3.98|es 4.34|inocente. 4.46'), ('segun', 5.44, 6.08, .34, 'Según 5.46|él. 5.72')],
   C=[('casa', 6.40, 8.96, .10, 'Si 6.46|en 6.58|tu 6.66|casa 6.76|vive 6.98|un 7.2|culpable 7.38|de 7.8|cuatro 7.98|patas, 8.3'), ('ver', 9.12, 10.09, .22, 'tienes 9.14|que 9.42|ver 9.62|esto. 9.82')]),
  cu=[('crema', 10.47, 11.79, .20, 'Tiene 10.49|crema 10.66|en 11.12|el 11.22|hocico. 11.34'), ('dice', 12.12, 13.10, .42, 'Dice 12.18|que 12.34|no 12.5|es 12.62|de 12.74|él. 12.84'),
   ('testigo', 13.44, 14.50, .12, 'El 13.44|único 13.58|testigo… 13.8'), ('hablar', 14.63, 15.47, .40, 'no 14.63|quiere 14.82|hablar. 15.06'), ('fiscal', 15.81, 18.14, .34, 'La 15.84|fiscal 15.92|pide 16.16|diez 16.58|años 16.98|sin 17.26|galletas. 17.5'),
   ('entonces', 18.41, 21.88, .22, 'Entonces, 18.43|el 19.4|acusado 19.52|usa 20.0|su 20.32|última 20.58|defensa: 21.08'), ('ojitos', 22.33, 23.24, .62, 'los 22.38|ojitos. 22.52'), ('caso', 23.58, 24.58, .42, 'Caso 23.62|cerrado. 23.88'),
   ('once', 24.91, 27.60, .30, 'En 24.92|once 25.06|años, 25.28|nunca 26.0|ha 26.46|ganado 26.7|un 27.02|juicio. 27.14'), ('solo', 28.00, 29.54, .72, 'Pero 28.02|tampoco 28.14|ha 28.56|dormido 28.82|solo. 29.16'),
   ('cuadro', 29.86, 31.76, .14, 'En 29.88|CuadroFan 30.0|le 30.6|hacemos 30.76|su 31.1|cuadro. 31.32'), ('cara', 31.99, 33.87, .22, 'Con 32.0|esa 32.12|misma 32.32|cara 32.74|de 33.12|inocente. 33.26'),
   ('manda', 34.12, 35.64, 2.90, 'Mándaselo 34.14|al 34.56|abogado 34.68|de 35.04|la 35.14|casa. 35.22'), ('gato', 35.97, 37.74, .75, 'El 35.98|gato 36.1|sigue 36.44|sin 36.84|declarar. 37.06')]),
 'mama': dict(op=dict(
   A=[('busca', .16, 2.30, .26, 'Busca .2|una .34|foto .48|de .74|tu .94|mamá 1.04|en 1.34|el 1.44|último 1.56|paseo. 1.76'), ('serio', 2.58, 3.86, .30, 'En 2.6|serio, 2.72|búscala. 3.3')],
   B=[('milfotos', 4.15, 6.10, .22, 'En 4.17|esta 4.28|casa 4.5|hay 4.8|dos 5.0|mil 5.18|fotos. 5.44'), ('cero', 6.31, 7.43, .34, 'Mamá 6.33|sale 6.6|en 6.78|cero. 7.02')],
   C=[('sifue', 7.75, 9.17, .24, 'Mamá 7.78|sí 8.1|fue 8.4|al 8.58|paseo. 8.68'), ('pruebas', 9.49, 10.45, .34, 'Pero 9.51|no 9.64|hay 9.78|pruebas. 9.9')]),
  cu=[('cumple', 10.75, 12.72, .24, 'En 10.77|el 10.9|cumpleaños, 11.02|salió 11.8|su 12.18|dedo. 12.34'), ('playa', 12.98, 14.75, .24, 'En 13.0|la 13.1|playa, 13.22|salió 13.76|su 14.08|sombra. 14.24'),
   ('navidad', 15.02, 16.98, .42, 'Y 15.04|en 15.12|Navidad… 15.22|salió 15.95|la 16.28|cartera. 16.42'), ('dicem', 17.19, 19.02, .06, 'Porque 17.21|mamá 17.38|siempre 17.72|es 18.12|la 18.34|que 18.42|dice: 18.58'),
   ('junten', 19.08, 20.48, .44, '¡júntense, 19.14|júntense! 19.8'), ('estuviera', 20.80, 22.20, .44, 'No 20.82|es 21.06|que 21.22|no 21.32|estuviera. 21.46'), ('mirando', 22.64, 24.02, .80, 'Es 22.68|que 22.8|los 22.9|estaba 23.06|mirando. 23.38'),
   ('juntamos', 24.38, 26.22, .08, 'En 24.4|CuadroFan 24.52|juntamos 25.04|las 25.56|fotos, 25.76'), ('aunque', 26.24, 28.16, .22, 'aunque 26.32|cada 26.5|uno 26.9|salga 27.18|por 27.52|su 27.7|lado. 27.84'), ('ahora', 28.47, 29.17, .20, 'Y 28.49|ahora 28.56|sí… 28.78'),
   ('todos', 29.33, 30.35, .66, 'están 29.34|todos. 29.6'), ('mandanos', 30.60, 31.74, .10, 'Mándanos 30.64|una 31.0|de 31.2|ella. 31.42'), ('encuentres', 31.86, 32.77, .20, 'La 31.88|que 32.02|encuentres. 32.14'), ('cedula', 32.95, 34.50, 3.90, 'Aunque 32.97|sea 33.16|la 33.5|de 33.7|la 33.82|cédula. 33.94')])}


import guiones_voz
for _h, _v in VOZ.items():      # tomas con licencia, si ya están
    if guiones_voz.licencia(_h): _v['cu'] = guiones_voz.frases(_h, _v['cu']); _v['op'] = {p: guiones_voz.frases(_h, q) if isinstance(q, list) else q for p, q in _v['op'].items()}
def linea(F):
    """tiempos de cada frase en su tramo: inicio, fin, palabras y duración total"""
    if not isinstance(F, list): return {}, {}, [], round(F * FPS) / FPS      # comienzo sin voz: solo su duración
    T, FIN, PAL, t = {}, {}, [], INI
    for k, a, b, g, w in F:
        T[k], FIN[k] = t, t + (b - a) / RIT; PAL.append((k, [(x.rsplit(' ', 1)[0], t + max(0, float(x.rsplit(' ', 1)[1]) - a) / RIT) for x in w.split('|')])); t = FIN[k] + g
    return T, FIN, PAL, round(t * FPS) / FPS
def en(c, x, y, z, f, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(z or .001, z or .001); f(); c.restore()
def grande(c, p): c.drawRect(skia.Rect.MakeLTRB(-500, -400, 1580, 2320), p)
def letra(c, s, x, y, tam, col, peso=800, borde=None, maxw=None):
    f = fte(tam, peso); w = f.measureText(s)
    if maxw and w > maxw: f.setSize(tam * maxw / w); w = maxw
    if borde: c.drawString(s, x - w / 2, y, f, trazo(borde[1], borde[0]))
    c.drawString(s, x - w / 2, y, f, rell(col)); return w
def sello(c, s, x, y, t, tam=110, rot=-9, col=ROJ):
    if t <= 0: return
    e = back(t / .16, 1.4); f = fte(tam, 900); w = f.measureText(s); en(c, x, y, 2.2 - 1.2 * e, lambda: (caja(c, -w / 2 - 34, -tam * .72, w / 2 + 34, tam * .72, 18, rell((255, 250, 240), 235), 12, col), c.drawString(s, -w / 2, tam * .36, f, rell(col))), rot)
def flash(c, t, d=.22): c.drawRect(skia.Rect.MakeWH(W, H), rell(BLA, int(240 * max(0, 1 - t / d)))) if 0 <= t < d else None
def rayos(c, x, y, t, col=BLA, a=22):
    for i in range(12): c.save(); c.translate(x, y); c.rotate(i * 30 + t * 7); q = skia.Path(); q.moveTo(0, 0); q.lineTo(-130, -1900); q.lineTo(130, -1900); q.close(); c.drawPath(q, rell(col, a)); c.restore()
def circulo(c, x, y, rx, ry, t, txt, tx, ty):
    """círculo a mano alzada con su letrero"""
    u = sm(t, 0, .28)
    if u <= 0: return
    q = skia.Path(); q.addArc(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), -110, 359 * u); c.drawPath(q, trazo(20, BLA)); c.drawPath(q, trazo(12, ROJ))
    if t > .2: en(c, tx, ty, back((t - .2) / .18, 2), lambda: letra(c, txt, 0, 0, 66, ROJ, 900, (BLA, 18)), -5)
def subs(c, t, PAL, T, FIN, arriba=(), sin=()):
    for i, (k, L) in enumerate(PAL):
        if T[k] - .03 <= t < min(FIN[k] + .18, T[PAL[i + 1][0]] - .03 if i + 1 < len(PAL) else 99):
            if k in sin: return
            G, a = [], []
            for w in L:
                a.append(w)
                if len(' '.join(x[0] for x in a)) >= 15 or len(a) == 4: G.append(a); a = []
            if a: G.append(a) if not G or len(a) > 1 or len(a[0][0]) > 7 else G[-1].extend(a)
            g = next(q for q in reversed(G) if t >= q[0][1] - .06 or q is G[0]); act = max((j for j, w in enumerate(g) if t >= w[1] - .04), default=0)
            y = 330 if k in arriba else 1565; tam = 80; f = fte(tam, 900); esp = tam * .28; an = sum(f.measureText(w[0]) for w in g) + esp * (len(g) - 1); q = min(1, 900 / an); u = back((t - g[0][1] + .1) / .16, 2)
            c.save(); c.translate(540, y); c.scale(max(.01, q * u), max(.01, q * u))
            for paso in (0, 1):
                x = -an / 2
                for j, (w, _) in enumerate(g):
                    if paso == 0: c.drawString(w, x, tam * .36 + 7, f, blur(trazo(26, (20, 8, 34), 170), 8)); c.drawString(w, x, tam * .36, f, trazo(20, TINTA))
                    else: c.drawString(w, x, tam * .36, f, rell(AMA if j == act else BLA))
                    x += f.measureText(w) + esp
            c.restore(); return
def obra_limpia(k): q = R / f'videos/salida/sin_escudos/{k}.webp'; return q if q.exists() else R / f'web_preview/assets/images-cuadros-art-{k}.webp'      # fútbol: ver sin_escudos.py
def cuadro_de(c, k, an, brillo=-1):
    if k not in CACHE: CACHE[k] = ARTE[k]() if k in ARTE else skia.Image.fromarray(np.array(Image.open(obra_limpia(k)).convert('RGBA')), colorType=RGBA)
    CACHE['arte'] = CACHE[k]; marco(c, an, brillo)
PRECIO = '$79.000, envío incluido'      # solo sale en los videos de producto (precio=True)
CON_PRECIO = False      # Sebastián, 30 dic 2026: sin precio en videos por ahora. Para volver a mostrarlo, True.
def sello_marca(c, x, y, r, u=1):
    """logo original dentro de su círculo, sin tocarlo"""
    im = CACHE.setdefault('logo_disco', skia.Image.fromarray(np.array(Image.open(R / 'web_preview/assets/images-cuadrofan-logo-disc.webp').convert('RGBA')), colorType=RGBA))
    def f(): elipse(c, 0, 0, r + 9, r + 9, BLA, 7, TINTA); q = skia.Path(); q.addCircle(0, 0, r); c.save(); c.clipPath(q, True); c.drawImageRect(im, skia.Rect.MakeLTRB(-r, -r, r, r), SAM); c.restore()
    en(c, x, y, u, f)
def oferta(c, t, y0=1290, precio=False):
    precio = precio and CON_PRECIO
    """Cierre obligatorio: logo, «Escríbenos por WhatsApp» y «Link en la descripción». Sin notas ni aclaraciones (Sebastián, 23 dic)."""
    u = back(pr(t, 0, .25), 1.8)
    if u <= .01: return
    y = y0 + (110 if precio else 134); sello_marca(c, 182, y + 40, 120, u); en(c, 668, y, u * (1 + .02 * math.sin(t * 7)), lambda: (caja(c, -324, -64, 324, 64, 64, degr((0, -64), (0, 64), [(64, 224, 124), (28, 178, 88)]), 8, (12, 70, 44)), letra(c, 'Escríbenos por WhatsApp', 0, 15, 44, BLA, 900, maxw=580)))
    en(c, 668, y + 126 + 5 * math.sin(t * 6), u, lambda: (letra(c, 'Link en la descripción', 0, 0, 46, AMA, 900, (TINTA, 16)), forma(c, curva([(-26, 22), (26, 22), (0, 52)]), rell(AMA), 6, TINTA)))
    if precio: en(c, 540, y + 236, u, lambda: (caja(c, -345, -40, 345, 40, 40, rell(AMA), 7, TINTA), letra(c, PRECIO, 0, 15, 42, TINTA, 900, maxw=640)))
def hoja(k): return CACHE.setdefault('h_' + k, skia.Image.fromarray(np.array(Image.open(R / f'web_preview/assets/images-kit-art-{k}.webp').convert('RGBA')), colorType=RGBA))
def kit(c, t, base, otros, titulo='Trae stickers y hoja para colorear', hojas=None, precio=False):
    """Cierre: referencias reales del catálogo y las dos hojas que vienen con el cuadro."""
    letra(c, titulo, 540, 340, 62, BLA, 900, (TINTA, 20), 980)
    for i, k in enumerate(otros):
        u = back(pr(t, .05 + .08 * i, .35 + .08 * i), 1.5); l = -1 if i % 2 else 1
        if u > .01: en(c, 540 + l * 400 * u, 640 + 20 * math.sin(t * 1.6 + i), u, lambda k=k: cuadro_de(c, k, 320), l * 8)
    en(c, 540, 680, 1 + .02 * math.sin(t * 2), lambda: cuadro_de(c, base, 430, pr(t, .3, 1.0)))
    for i, (h, x, s, g) in enumerate((('stickers', 292, 'stickers', -5), ('colorear', 788, 'para colorear', 5))):
        v = t - .45 - .3 * i; u = back(pr(v, 0, .25), 1.7)
        if v <= 0: continue
        en(c, x, 1010, u, lambda: (caja(c, -178, -178, 178, 178, 12, rell(BLA), 6, (120, 96, 90)), c.drawImageRect(hoja(f'{hojas or base}-{h}'), skia.Rect.MakeLTRB(-164, -164, 164, 164), SAM)), g + 1.5 * math.sin(t * 2.4 + i))
        en(c, x, 1206, u, lambda: (caja(c, -186, -38, 186, 38, 38, rell(AMA), 6, TINTA), letra(c, s, 0, 14, 40, TINTA, 900, maxw=320)))
    oferta(c, 9 + t, precio=precio)
def pildora(c, y, u=1):
    """el mismo cierre en una sola pieza, para los planos del chiste final"""
    sello_marca(c, 165, y, 80, u); en(c, 612, y, u, lambda: (caja(c, -340, -76, 340, 76, 60, degr((0, -76), (0, 76), [(64, 224, 124), (28, 178, 88)]), 7, (12, 70, 44)), letra(c, 'Escríbenos por WhatsApp', 0, -8, 45, BLA, 900, maxw=600), letra(c, 'Link en la descripción', 0, 46, 37, (255, 240, 130), 900, maxw=520)))


# ================================================================ EL ACUSADO
def en_cabeza(c, e, f, gato=False):
    hx, hy = e.get('cab', (0, 0)); tx, ty = e.get('gira', (0, 0)); c.save(); c.translate(hx, (-290 if gato else -330) + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -74 if gato else -44)
    f((tx * 24, ty * 18) if gato else (tx * 26, ty * 20)); c.restore()
def crema(c, e, gato=False):
    def f(d):
        nx, ny = d[0] * (1.4 if gato else 1.6), (30 if gato else 42) + d[1] * 1.2; k = .8 if gato else 1; P = [(-46, 34, 20), (-22, 44, 15), (44, 30, 22), (26, 46, 13), (2, -22 if not gato else -14, 15), (-62, 16, 11)]
        for x, y, r in P: elipse(c, nx + x * k, ny + y * k, r * k, r * .82 * k, degr((0, ny + (y - r) * k), (0, ny + (y + r) * k), [(255, 255, 255), (250, 226, 226)]), 4, (150, 110, 120))
        elipse(c, nx + 50 * k, ny + 24 * k, 6, 6, (232, 60, 80))
    en_cabeza(c, e, f, gato)
def ojitos(c, e, k, t):
    def f(d):
        for l in (-1, 1):
            x, y = l * 44 + d[0], -14 + d[1]; rx, ry = 22 + 17 * k, 26 + 19 * k; p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); c.drawPath(p, rell(BLA)); recorte(c, p)
            elipse(c, x, y + 2, rx * .92, ry * .94, degr((0, y - ry), (0, y + ry), [(34, 16, 14), (84, 44, 26), (190, 120, 60)])); elipse(c, x, y, rx * .62, ry * .66, (16, 8, 12)); elipse(c, x - rx * .3, y - ry * .36, rx * .34, ry * .34, BLA); elipse(c, x + rx * .34, y + ry * .36, rx * .17, ry * .17, BLA); elipse(c, x + 2 * math.sin(t * 9), y + ry * .92, rx * .9, ry * .3, rell((190, 230, 255), 210)); c.restore(); c.drawPath(p, trazo(6, elenco.NE[3]))
            c.save(); c.translate(x, y - ry - 12); c.rotate(-l * 20); elipse(c, 0, 0, 17, 8, elenco.FU[1]); c.restore()
    en_cabeza(c, e, f)
def gorro(c, e, k=1): en_cabeza(c, e, lambda d: en(c, 34 + d[0] * .3, -84, k, lambda: (forma(c, curva([(-46, 6), (0, -128), (46, 6), (0, 18)]), degr((-46, 0), (46, 0), [(90, 210, 220), (40, 150, 190)]), 6, TINTA), [elipse(c, x, y, 8, 8, AMA) for x, y in ((-14, -20), (16, -34), (0, -70), (22, -4))], elipse(c, 0, -132, 18, 18, (255, 110, 130), 5, TINTA)), 12))
def huella(c, x, y, s, rot, col=(250, 226, 226)):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); elipse(c, 0, 8, 26, 21, col); [elipse(c, a, b, 10, 13, col) for a, b in ((-30, -14), (-11, -31), (11, -31), (30, -14))]; c.restore()
def torta(c, t, rota=True):
    elipse(c, 0, 14, 330, 46, degr((0, -20), (0, 60), [BLA, (206, 200, 214)]), 7, (110, 96, 120)); p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-230, -210, 230, 10), 34, 34))
    if rota:
        for x, y, r in ((236, -200, 120), (170, -250, 110), (90, -262, 84), (250, -80, 78), (196, -110, 60)): o = skia.Path(); o.addCircle(x, y, r); p = skia.Op(p, o, skia.PathOp.kDifference_PathOp)
    c.drawPath(p, degr((0, -210), (0, 10), [(255, 178, 196), (240, 120, 150)])); recorte(c, p); c.drawRect(skia.Rect.MakeLTRB(-240, -124, 240, -92), rell((255, 246, 228))); q = [(-250, -240), (250, -240), (250, -176)] + [(x, -160 + (26 if i % 2 else -10)) for i, x in enumerate(range(220, -260, -40))]; c.drawPath(curva(q), rell((255, 252, 246))); c.restore(); c.drawPath(p, trazo(7, (120, 40, 70)))
    for x in ((-170, -90, -10) if rota else (-160, -80, 0, 80, 160)): elipse(c, x, -214, 22, 20, radial((x - 6, -222), 30, [(255, 120, 130), (206, 30, 60)]), 5, (110, 10, 34))
    c.save(); c.translate(-128 if rota else 0, -214); c.rotate(-14 if rota else 0); caja(c, -11, -110, 11, 0, 8, degr((0, -110), (0, 0), [(120, 220, 240), (60, 150, 210)]), 5, (24, 60, 100)); f = 1 + .12 * math.sin(t * 23); forma(c, curva([(0, -166 * f), (15, -132), (0, -112), (-15, -132)]), degr((0, -166), (0, -112), [(255, 236, 130), (255, 140, 40)]), 4, (170, 70, 10)); c.restore()
    if rota: [elipse(c, x, y, r, r * .7, k, 3, (120, 40, 70)) for x, y, r, k in ((150, -8, 17, (250, 170, 190)), (214, 6, 12, (255, 246, 228)), (100, -4, 12, (255, 246, 228)), (262, 16, 14, (240, 120, 150)), (54, 2, 8, (250, 170, 190)))]
def juzgado(c, t, x=540, foco=1):
    grande(c, degr((0, 0), (0, 1500), [(112, 62, 44), (84, 44, 38), (46, 24, 34)]))
    for i in range(-1, 6): caja(c, i * 220 + 20, 250, i * 220 + 200, 1240, 14, degr((i * 220, 0), (i * 220 + 200, 0), [(150, 88, 56), (112, 62, 44)]), 6, (52, 24, 26)); c.drawLine(i * 220 + 44, 290, i * 220 + 44, 1200, trazo(6, (190, 124, 80), 130))
    c.drawRect(skia.Rect.MakeLTRB(-400, 1240, 1500, 2320), degr((0, 1240), (0, 1900), [(70, 36, 40), (34, 16, 28)]))
    if foco: q = skia.Path(); q.moveTo(x - 70, -200); q.lineTo(x + 70, -200); q.lineTo(x + 470, 1700); q.lineTo(x - 470, 1700); q.close(); p = blur(degr((0, 0), (0, 1700), [(255, 240, 190), (255, 226, 150)]), 26); p.setAlphaf(.24 * foco); p.setBlendMode(skia.BlendMode.kPlus); c.drawPath(q, p)
def estrado(c, s, y=1300, x=540, an=430):
    caja(c, x - an, y + 40, x + an, y + 700, 10, degr((0, y), (0, y + 600), [(176, 104, 62), (112, 60, 42)]), 8, (50, 22, 24)); caja(c, x - an - 36, y, x + an + 36, y + 66, 14, degr((0, y), (0, y + 66), [(222, 148, 92), (164, 96, 58)]), 8, (50, 22, 24))
    if not s: return
    f = fte(50, 900); w = f.measureText(s) / 2 + 40; caja(c, x - w, y + 82, x + w, y + 164, 12, degr((0, y + 82), (0, y + 164), [(255, 226, 140), (220, 166, 60)]), 6, (90, 52, 10)); c.drawString(s, x - w + 40, y + 141, f, rell((70, 34, 14)))
def ficha(c, t, m, txt, z=1, pie=None, cr=True, flash_=False):
    """foto de reseña: pared con medidas y tablero"""
    c.drawRect(skia.Rect.MakeLTRB(-540, -960, 540, 960), degr((0, -900), (0, 900), [(226, 232, 238), (178, 188, 204)]))
    for i in range(9): y = -760 + i * 170; c.drawLine(-540, y, 540, y, trazo(6 if i % 2 else 10, (120, 130, 150), 150)); letra(c, f'{90 - i * 10} cm', -430, y - 14, 40, (96, 106, 128), 800)
    en(c, 40, 560, 2.05, lambda: (teckel(c, m), crema(c, m) if cr else None))
    en(c, 40, 300, 1, lambda: (caja(c, -350, -120, 350, 150, 16, degr((0, -120), (0, 150), [(58, 60, 74), (28, 28, 40)]), 8, (10, 10, 18)), letra(c, txt[0], 0, -28, 66, BLA, 900), letra(c, txt[1], 0, 54, 44, AMA, 800), letra(c, txt[2], 0, 116, 34, (210, 214, 226), 700) if len(txt) > 2 else None), -2)
def a_A(c, t, T):
    k = T['torta']; cam = 1 + .16 * sm(t, k, k + 2.4); c.save(); c.translate(540, 1000); c.scale(cam, cam); c.translate(-540, -1000); grande(c, degr((0, 0), (1080, 1700), [(74, 28, 120), (150, 32, 84), (240, 96, 70)])); rayos(c, 540, 1000, t, BLA, 20)
    for i in range(7): x = 60 + i * 160; c.drawLine(x, 420 + 14 * (i % 2), x + 160, 420 + 14 * ((i + 1) % 2), trazo(6, TINTA)); q = skia.Path(); q.moveTo(x + 20, 424); q.lineTo(x + 140, 428); q.lineTo(x + 80, 540 + 6 * math.sin(t * 4 + i)); q.close(); c.drawPath(q, rell([AMA, (90, 210, 220), (255, 130, 150)][i % 3])); c.drawPath(q, trazo(6, TINTA))
    caja(c, -300, 1260, 1400, 2300, 0, degr((0, 1260), (0, 1700), [(255, 236, 206), (232, 190, 150)]), 8, (120, 70, 60)); s = 3 * math.sin(t * 40) * (1 - pr(t, k, k + .35)) * (t > k); en(c, 500 + s, 1240, 1.42, lambda: torta(c, t, t > k))
    if t > k: [huella(c, 700 + i * 92, 1330 + (i % 2) * 60, 1.25, 80 + 8 * (i % 2)) for i in range(5) if t > k + .3 + i * .14]
    c.restore(); flash(c, t - k)
    u = back(t / .25, 1.3); c.save(); c.translate(-1100 * (1 - u), 0); caja(c, 70, 270, 1010, 390, 14, rell(ROJ), 8, BLA); letra(c, 'ÚLTIMA HORA', 540, 356, 74, BLA, 900); c.restore()
def a_B(c, t, T):
    k = T['segun']; m = dict(respira=resp(t), gira=(0, 0), mira=(mez(0, .95, sm(t, k - .05, k + .1)), -.1), ojo=parpadeo(t, 2.6, 1.2), oreja=4 * math.sin(t * 3), cola=0, ladea=-3 * sm(t, k, k + .2)); z = 1.02 + .14 * sm(t, 0, 2.2); c.save(); c.translate(540, 960); c.scale(z, z); ficha(c, t, m, ('SALCHICHA', 'Cargo: una torta', 'Entera')); c.restore(); vineta(c, 110); flash(c, t, .3); flash(c, t - k + .02, .16)
def a_C(c, t, T):
    u = back(pr(t, .15, .6), 1.4); b = T['ver']; y = 1640 - 330 * u - 90 * back(pr(t, b, b + .25), 1.6); c.save(); camara(c, 540, 1000, 1.16 + .1 * sm(t, 0, 3)); fondo(c); m = dict(respira=resp(t), mira=(mez(-.9, .9, sm(t, .9, 1.2)) if t < b - .3 else 0, -.2), ojo=parpadeo(t, 2.3, .3), oreja=6 * math.sin(t * 5), gira=(mez(-.4, .4, sm(t, .9, 1.2)) if t < b - .3 else 0, 0))
    en(c, 640, y + 210, 1.7, lambda: (teckel(c, m), crema(c, m))); caja(c, -200, 1330, 1300, 2300, 0, degr((0, 1330), (0, 1700), [(222, 148, 92), (150, 86, 54)]), 9, (70, 32, 26)); [huella(c, 700 + i * 88, 1410 + (i % 2) * 50, 1.1, 78) for i in range(4)]; en(c, 270, 1350, .92, lambda: torta(c, t)); c.restore(); luz(c, False, t); vineta(c, 90)
    if t > .5: letra(c, '¿Lo reconoces?', 540, 380, 88, BLA, 900, (TINTA, 24)) if t < b - .1 else None
def dog(c, t, m, x=540, y=1560, z=2.2, extra=None): en(c, x, y, z, lambda: (teckel(c, m), extra(m) if extra else None, crema(c, m)))
def a1(c, t, T):
    k = T['dice'] - T['crema']; z = 1.12 - .1 * sm(t, 0, 1.0); c.save(); camara(c, 540, 1000, z); juzgado(c, t); m = dict(respira=resp(t), mira=(mez(0, -1, sm(t, k, k + .15)), 0), gira=(mez(0, .5, sm(t, k - .05, k + .15)), 0), ojo=parpadeo(t, 3.1, .5), oreja=5 * math.sin(t * 3)); dog(c, t, m, y=1590, z=1.95); estrado(c, 'ACUSADO', 1330); c.restore(); vineta(c, 150)
    if .35 < t < k + .1: circulo(c, 545, 975, 190, 120, t - .35, 'crema', 820, 800)
def a2(c, t, T):
    k = T['hablar'] - T['testigo']; z = 1.04 + .16 * sm(t, k, k + .9); c.save(); camara(c, 540, 1020, z); juzgado(c, t); en(c, 540, 1500, 1.7, lambda: michi_espalda(c, dict(cola=10 * math.sin(t * 2.2) + (26 * res(t - k, 12, 4) if t > k else 0)))); estrado(c, 'TESTIGO', 1330)
    c.drawPath(curva([(800, 1330), (800, 1180), (740, 1090)], False), trazo(18, (40, 40, 54))); en(c, 726, 1072, 1, lambda: caja(c, -30, -52, 30, 42, 30, degr((-30, 0), (30, 0), [(150, 156, 176), (60, 62, 80)]), 6, (20, 20, 30)), -34); c.restore(); vineta(c, 150)
    if t > k + .75: en(c, 540, 470, back((t - k - .75) / .2, 2), lambda: letra(c, '…', 0, 0, 200, BLA, 900, (TINTA, 26)))
def galletas(c, s=1): c.save(); c.scale(s, s); [elipse(c, x, y, 40, 36, radial((x - 10, y - 10), 50, [(250, 204, 136), (208, 144, 78)]), 5, (110, 62, 26)) for x, y in ((-50, -40), (40, -34), (-6, -84), (-52, -120), (50, -112), (0, -150))]; caja(c, -110, -200, 110, 10, 34, rell((214, 238, 250), 90), 8, (90, 120, 150)); caja(c, -92, -244, 92, -196, 14, degr((0, -244), (0, -196), [(255, 130, 120), (200, 50, 60)]), 7, (100, 16, 30)); c.restore()
def a3(c, t, T):
    c.save(); camara(c, 540, 980, 1.04 + .06 * sm(t, 0, 2.4)); juzgado(c, t, 420); h = .5 + .5 * abs(math.sin(t * 9)) if .1 < t < 2.0 else 0; q = 8 * math.sin(t * 9)
    en(c, 430, 1420, 1.28, lambda: persona(c, dict(respira=resp(t), habla=h, ceja=-4, ceja_inc=16, mira=(.8, .1), gira=(.5, 0), ojo=parpadeo(t, 2.7, .7), mano_i=(-150, -60, 20), mano_d=(300, -330 + q, 78)), 'lectora')); estrado(c, 'FISCAL', 1335, 430, 390); en(c, 900, 1331, .95, lambda: galletas(c)); c.restore(); vineta(c, 130)
    sello(c, '10 AÑOS', 790, 350, t - (16.58 - 15.81) / RIT, 92, 8)
def a4(c, t, T):
    k = T['ojitos'] - T['entonces']; o = sm(t, k - .1, k + .35); u = sm(t, .2, k); z = 1 + .55 * u + .12 * o; c.save(); camara(c, 540, mez(1000, 990, u), z); juzgado(c, t, 540, 1 + .5 * o)
    if o: p = radial((540, 960), 900, [(255, 150, 200), (220, 80, 160), (0, 0, 0)], [int(150 * o), int(70 * o), 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p)
    m = dict(respira=resp(t), gira=(0, mez(0, .25, u) - .3 * o), ojo=1 if t > .7 else parpadeo(t, 5, .1), cab=(0, 16 * u - 6 * o), ladea=mez(0, -11, o), oreja=mez(0, -7, u)); dog(c, t, m, y=1590, z=1.95, extra=(lambda m_: ojitos(c, m_, o, t)) if o else None); estrado(c, '', 1330); c.restore(); vineta(c, int(190 - 100 * o))
    if t > k + .3: [corazon(c, 540 + 390 * math.sin(i * 2.1), 900 - ((t - k - .3) * 260 + i * 130) % 560, 26 + i % 3 * 8, 14 * math.sin(t * 3 + i), 230) for i in range(7)]
def a5(c, t, T):
    c.save(); camara(c, 540, 1000, 1.06 + .05 * sm(t, 0, 1.4)); juzgado(c, t, 440); w = 3 * math.sin(t * 16) * (1 - sm(t, .6, 1.0)); en(c, 380, 1440, 1.24, lambda: persona(c, dict(respira=resp(t), boca='tiembla' if t < .5 else 'sonrie', ceja=10, ceja_inc=-18, mira=(.7, .4), gira=(.5, .2), llanto=1, lagrima=pr(t, .1, 1.0), ojo=parpadeo(t, 3, .4), ladea=5, cab=(w, 0), mano_i=(-30, -330, 20, 'abierta'), mano_d=(268, -190, 80)), 'lectora'))
    en(c, 742, 1196, 1, lambda: elipse(c, 0, 0, 46, 42, radial((-10, -10), 60, [(250, 204, 136), (208, 144, 78)]), 6, (110, 62, 26))); m = dict(respira=resp(t), gira=(-.6, .1), boca=.6, mira=(-.6, 0), cola=30 * math.sin(t * 22), ladea=-6, ojo=0 if t > .8 else 1, feliz=1); en(c, 850, 1500, 1.35, lambda: (teckel(c, m), crema(c, m))); estrado(c, '', 1390, 330, 330); c.restore(); vineta(c, 110); sello(c, 'CASO CERRADO', 540, 300, t - .28, 92, -7)
JUI = [('Juicio 1', 'el zapato', dict(ojo=1, gira=(0, 0), mira=(0, 0))), ('Juicio 14', 'el sofá', dict(ojo=.6, gira=(.5, 0), mira=(-.9, 0))), ('Juicio 37', 'el pollo', dict(ojo=1, gira=(-.4, -.2), mira=(.9, -.4), boca=.5)), ('Juicio 52', 'la torta', dict(ojo=0, gira=(0, .2), ladea=8))]
def a6(c, t, T):
    k = T['solo'] - T['once'] - .1
    if t < k:
        grande(c, degr((0, 0), (0, 1920), [(206, 160, 112), (160, 112, 76)])); [c.drawLine(-20, y, 1100, y + 14, trazo(4, (120, 78, 50), 60)) for y in range(60, 1920, 90)]
        for i, (a, b, m) in enumerate(JUI):
            v = t - .1 - i * .34; e = back(pr(v, 0, .2), 1.5)
            if v <= 0: continue
            def f():
                caja(c, -218, -290, 218, 300, 10, rell((252, 248, 240)), 6, (110, 80, 70)); c.save(); c.clipRect(skia.Rect.MakeLTRB(-196, -268, 196, 150)); en(c, 0, -20, .46, lambda: ficha(c, t, m, ('', ''), cr=i == 3)); c.restore(); letra(c, a, 0, 208, 40, TINTA, 900); letra(c, b, 0, 262, 44, ROJ, 900)
            en(c, (300, 780, 300, 780)[i], (560, 560, 1130, 1130)[i], 1.6 - .6 * e, f, (-4, 3, 3, -3)[i]); sello(c, 'CULPABLE', (300, 780, 300, 780)[i], (590, 590, 1160, 1160)[i], v - .16, 46, -12)
        vineta(c, 80)
    else:
        v = t - k; r = resp(v * .55); c.save(); camara(c, 540, 1060, 1.16 + .07 * sm(v, 0, 2.4)); fondo(c, True); en(c, 440, 1640, 1.22, lambda: persona(c, dict(respira=r, ojo=0, boca='sonrie', ladea=12, cab=(26, 10 + r), mano_i=(-60, -120, 60), mano_d=(150, -190, 60)), 'lectora')); en(c, 768, 1600, 1.45, lambda: teckel(c, dict(ojo=0, respira=r, ladea=-20, cab=(-34, 34 + r), oreja=3)))
        co = curva([(-160, 1500), (150, 1400 + r), (560, 1452), (900, 1392 + r), (1260, 1500), (1280, 2300), (-200, 2300)]); forma(c, co, degr((0, 1380), (0, 1900), [(120, 196, 206), (60, 130, 156)]), 8, (20, 60, 80)); [c.drawPath(curva([(x, 1430 + 20 * (i % 2)), (x - 30, 1600), (x + 10, 1900)], False), trazo(20, (240, 246, 240), 110)) for i, x in enumerate(range(0, 1200, 170))]; c.restore(); luz(c, True, v); p = radial((620, 1050), 760, [(255, 190, 110), (180, 90, 50), (0, 0, 0)], [96, 40, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p); vineta(c, 130)
        for i in range(3): w = (v * .5 + i / 3) % 1; letra(c, 'z', 900 + 60 * w + 14 * math.sin(v * 3 + i), 900 - 240 * w, 50 + 40 * w, (255, 250, 230), 900, (TINTA, 10)) if v > .2 else None
def arte_perro():
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (1536, 1920), [(108, 196, 214), (120, 150, 226), (150, 110, 214)])); c.save(); c.translate(230, 0); rayos(c, 540, 1000, 1, BLA, 34); c.restore()
        for i in range(70): c.save(); c.translate((i * 397) % 1536, (i * 251) % 1500); c.rotate(i * 47); c.drawRect(skia.Rect.MakeWH(26, 14), rell([AMA, (255, 130, 150), BLA, (120, 230, 180)][i % 4])); c.restore()
        for x, y, k in ((230, 480, (255, 120, 140)), (1310, 420, AMA), (1220, 720, (120, 230, 180))): c.drawLine(x, y + 130, x + 20, y + 620, trazo(5, BLA, 160)); elipse(c, x, y, 105, 128, radial((x - 34, y - 46), 190, [BLA, k, k]), 6, TINTA)
        m = dict(ladea=-7, boca=.35, gira=(0, -.1), oreja=-4); c.drawRect(skia.Rect.MakeLTRB(0, 1560, 1536, 1920), degr((0, 1560), (0, 1920), [(255, 236, 206), (236, 190, 150)])); en(c, 850, 1830, 2.85, lambda: (teckel(c, m), ojitos(c, m, .55, 0), crema(c, m), gorro(c, m))); en(c, 330, 1760, 1.0, lambda: torta(c, 0))
    return img('arte_perro', f, 1536, 1920)
def a7(c, t, T):
    k = T['cara'] - T['cuadro']; b = T['manda'] - T['cuadro']; grande(c, radial((540, 780), 1500, [(255, 190, 90), (240, 112, 72), (130, 34, 84)])); rayos(c, 540, 800, t)
    a = .85
    if t > b + 1.5: kit(c, t - b - 1.5, 'globo-golden', ('gato-submarino', 'yorkie-bici')); return
    if t < a: e = back(t / .2, 1.6); en(c, 540, 860, .62 * (.8 + .2 * e), lambda: (caja(c, -470, -640, 470, 700, 14, rell((252, 248, 240)), 8, (110, 80, 70)), c.save(), c.clipRect(skia.Rect.MakeLTRB(-430, -600, 430, 560)), en(c, 0, -60, .92, lambda: ficha(c, t, dict(), ('SALCHICHA', 'Cargo: una torta'))), c.restore(), letra(c, 'una foto cualquiera', 0, 648, 66, TINTA, 900)), -4)
    else:
        v = t - a; e = back(v / .24, 1.6); w = sm(t, b - .15, b + .2); y = mez(880, 800, w); an = mez(720, 560, w)
        if w > 0: [en(c, 540 + l * 385 * w, y + 60, w, lambda kk=kk: cuadro_de(c, kk, 330), l * 7) for l, kk in ((-1, 'gato-submarino'), (1, 'yorkie-bici'))]
        en(c, 540, y, .8 + .2 * e, lambda: cuadro_de(c, 'arte_perro', an, pr(v, .15, .9)), 1.5 * math.sin(t * 1.4)); flash(c, v, .2)
        if t > b: oferta(c, t - b - .1)
def a8(c, t, T):
    k = .35; u = sm(t, k, k + .16); c.save(); camara(c, 540, 1000, 1.05 + .5 * sm(t, k + .1, 1.9)); juzgado(c, t)
    if t < k: en(c, 540, 1500, 1.7, lambda: michi_espalda(c, dict(cola=12 * math.sin(t * 3))))
    else: m = dict(respira=resp(t), mira=(mez(0, -1, sm(t, 1.1, 1.2)) + 2 * sm(t, 1.5, 1.6) - sm(t, 1.95, 2.05), 0), gira=(0, 0), ojo=.75 if t < 2.0 else parpadeo(t, 9, 6.8), rendija=.16, oreja=6 * res(t - k, 16, 6), cola=10 * math.sin(t * 2)); en(c, 540, 1500, 1.7 * (1 + .05 * res(t - k, 20, 8)), lambda: (michi(c, m), crema(c, m, True)))
    estrado(c, '', 1330); c.restore(); vineta(c, 190); pildora(c, 336)


# ================================================================ MAMÁ NO SALE EN NINGUNA
def gente(c, t, L, k=1):
    for q, x, y, z, m in L: en(c, x, y, z, lambda: persona(c, {**dict(respira=k * resp(t + x), ojo=parpadeo(t, 3.1, x % 2.3) if k else 1, mano_i=(-96, -44), mano_d=(96, -44)), **m}, q))
def arboles(c, w=1000):
    for x, y, s in ((60, 560, 1), (900, 520, 1.15)): c.drawLine(x, y, x, y + 420, trazo(60, (120, 76, 50))); [elipse(c, x + a * s, y + b * s, 140 * s, 120 * s, radial((x + a - 40, y + b - 40), 200 * s, [(150, 214, 120), (76, 160, 96)]), 5, (34, 90, 60)) for a, b in ((-90, 30), (90, 20), (0, -80))]
def esc_paseo(c, t, k=1, mama=False):      # 1000 × 1000
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 700), [(120, 204, 250), (236, 248, 255)])); elipse(c, 780, 170, 80, 80, (255, 236, 150)); c.drawPath(curva([(-60, 560), (200, 380), (420, 520), (700, 360), (1060, 540), (1060, 1100), (-60, 1100)]), rell((122, 190, 140))); arboles(c); c.drawRect(skia.Rect.MakeLTRB(0, 780, 1000, 1000), degr((0, 780), (0, 1000), [(126, 200, 104), (76, 150, 84)]))
    gente(c, t, [('el', 450, 980, .80, dict(boca='rie', mano_d=(230, -150, 60))), ('nino', 660, 1010, .58, dict(boca='rie', mano_i=(-150, -480, -20, 'abierta'))), ('nina', 850, 1010, .58, dict(boca='sonrie', ladea=5))], k)
def esc_cumple(c, t, k=1):
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), [(255, 226, 172), (240, 170, 120)]))
    for i in range(6): x = i * 190 - 30; q = skia.Path(); q.moveTo(x, 70); q.lineTo(x + 150, 74); q.lineTo(x + 75, 190); q.close(); c.drawPath(q, rell([AMA, (90, 210, 220), (255, 130, 150)][i % 3])); c.drawPath(q, trazo(5, TINTA))
    gente(c, t, [('el', 250, 930, .84, dict(boca='rie', gira=(.3, 0))), ('nina', 800, 940, .66, dict(boca='rie', gira=(-.3, 0))), ('nino', 530, 930, .70, dict(boca='o', gira=(0, .3), mira=(0, .5)))], k); caja(c, -40, 860, 1040, 1100, 0, degr((0, 860), (0, 1000), [BLA, (226, 214, 226)]), 6, (130, 100, 130)); en(c, 530, 880, .62, lambda: torta(c, t, False))
def esc_playa(c, t, k=1):
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 420), [(96, 190, 246), (214, 244, 255)])); elipse(c, 180, 150, 76, 76, (255, 240, 160)); c.drawRect(skia.Rect.MakeLTRB(0, 380, 1000, 560), degr((0, 380), (0, 560), [(40, 160, 200), (110, 220, 220)])); c.drawPath(curva([(-60, 540), (240, 520), (520, 550), (800, 518), (1060, 546), (1060, 1100), (-60, 1100)]), degr((0, 520), (0, 1000), [(255, 236, 180), (240, 200, 130)])); c.drawPath(curva([(-60, 540), (240, 520), (520, 550), (800, 518), (1060, 546)], False), trazo(14, BLA))
    gente(c, t, [('el', 250, 800, .66, dict(boca='rie')), ('nino', 470, 800, .50, dict(boca='rie', mano_i=(-150, -470, -20, 'abierta'), mano_d=(150, -470, 20, 'abierta'))), ('nina', 680, 800, .50, dict(boca='sonrie'))], k)
    p = blur(rell((90, 60, 60), 150), 4); q = skia.Path()       # sombra de quien toma la foto
    q.addPath(curva([(560, 1040), (600, 900), (640, 868), (760, 868), (800, 900), (840, 1040)])); o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(612, 700, 788, 884)); q = skia.Op(q, o, skia.PathOp.kUnion_PathOp); c.drawPath(q, p)
    for l in (-1, 1): c.drawPath(curva([(700 + l * 88, 920), (700 + l * 178, 830), (700 + l * 62, 690)], False), blur(trazo(40, (90, 60, 60), 150), 4))
    c.drawRect(skia.Rect.MakeLTRB(636, 640, 764, 712), p)
def cartera(c): c.drawPath(curva([(-70, -110), (-50, -230), (50, -230), (70, -110)], False), trazo(20, (70, 30, 30))); forma(c, curva([(-110, -120), (110, -120), (130, 0), (100, 30), (-100, 30), (-130, 0)]), degr((0, -120), (0, 30), [(206, 90, 80), (140, 44, 56)]), 7, (70, 16, 30)); forma(c, curva([(-112, -122), (112, -122), (70, -46), (0, -26), (-70, -46)]), degr((0, -120), (0, -30), [(226, 116, 96), (170, 62, 66)]), 6, (70, 16, 30)); elipse(c, 0, -40, 14, 14, AMA, 5, (110, 70, 10))
def esc_navidad(c, t, k=1):
    c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), [(120, 50, 80), (196, 92, 84)])); c.save(); c.translate(170, 760)
    for y, w in ((0, 210), (-160, 168), (-310, 122)): q = skia.Path(); q.moveTo(0, y - 270); q.lineTo(w, y); q.lineTo(-w, y); q.close(); c.drawPath(q, degr((-w, 0), (w, 0), [(70, 170, 110), (24, 100, 74)])); c.drawPath(q, trazo(6, (10, 56, 44)))
    for i in range(18): elipse(c, (i * 73 % 280) - 140, -20 - (i * 97 % 420), 13, 13, [AMA, (255, 110, 120), (130, 220, 250)][(i + int(t * 3 * k)) % 3])
    q = skia.Path(); [(q.lineTo if i else q.moveTo)((52 if i % 2 == 0 else 22) * math.sin(i * math.pi / 5), -590 - (52 if i % 2 == 0 else 22) * math.cos(i * math.pi / 5)) for i in range(10)]; q.close(); c.drawPath(q, rell(AMA)); c.drawPath(q, trazo(6, (110, 70, 10))); c.restore(); gente(c, t, [('el', 420, 960, .80, dict(boca='rie')), ('nina', 640, 980, .60, dict(boca='sonrie')), ('nino', 290, 1000, .58, dict(boca='rie'))], k)
    caja(c, 760, 700, 980, 742, 12, rell((170, 104, 64)), 7, (70, 34, 24)); [c.drawLine(x, 742, x, 1000, trazo(24, (130, 74, 48))) for x in (786, 954)]; en(c, 870, 676, .82, lambda: cartera(c))
FOT = dict(paseo=esc_paseo, cumple=esc_cumple, playa=esc_playa, navidad=esc_navidad)
def foto(k): return img('f_' + k, lambda c: FOT[k](c, .7, 0), 1000, 1000)
def sola(q, m, cols):
    def f(c): c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 1000), cols)); en(c, 500, 1120, 1.32, lambda: persona(c, dict(mano_i=(-96, -44), mano_d=(96, -44), **m), q))
    return img('s_' + q + str(cols[0][0]), f, 1000, 1000)
def papel(c, im, an, pie=None, col=(252, 248, 240)):
    a = an / 2; caja(c, -a - an * .05, -a - an * .05, a + an * .05, a + an * (.17 if pie else .05), 8, rell(col), 5, (120, 96, 90)); c.drawImageRect(im, skia.Rect.MakeLTRB(-a, -a, a, a), SAM)
    if pie: letra(c, pie, 0, a + an * .115, an * .075, TINTA, 800, maxw=an)
def mesa_(c): grande(c, degr((0, 0), (400, 1920), [(214, 160, 110), (170, 112, 74)])); [c.drawLine(-20, y, 1100, y + 14, trazo(4, (120, 74, 48), 60)) for y in range(40, 1920, 84)]
def dedo(c, x, y, s): c.save(); c.translate(x, y); c.rotate(-38); c.scale(s, s); c.drawPath(curva([(-150, 420), (-140, 60), (-90, -80), (0, -120), (90, -80), (140, 60), (150, 420)]), blur(degr((-140, 0), (140, 0), [(255, 206, 178), (236, 164, 134), (206, 128, 104)]), 3)); c.drawPath(curva([(-66, 0), (-50, -78), (0, -98), (50, -78), (66, 0), (40, 40), (-40, 40)]), blur(rell((255, 226, 214), 235), 2)); c.restore()
def celular(c, x, y, s, pant, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); caja(c, -330, -640, 330, 640, 74, degr((-330, 0), (330, 0), [(70, 72, 96), (26, 26, 40)]), 9, (14, 14, 24)); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-302, -612, 302, 612), 52, 52), True); c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, 612), rell((250, 248, 252))); pant(); c.restore(); c.restore()
ORD = ['paseo', 'playa', 'cumple', 'navidad']
def rejilla(c, off, n=3, y0=-400):
    an = 604 / n; i0 = int(off // an)
    for f in range(i0, i0 + int(1300 / an) + 2):
        for j in range(n): x = -302 + j * an; y = y0 + f * an - off; c.drawImageRect(foto(ORD[(f * 3 + j * 5 + f // 2) % 4]), skia.Rect.MakeLTRB(x + 4, y + 4, x + an - 4, y + an - 4), SAM)
def m_A(c, t, T):
    k = T['serio']; grande(c, degr((0, 0), (1080, 1920), [(255, 214, 120), (250, 140, 110), (170, 70, 150)])); rayos(c, 540, 960, t); s = 1.06 + .08 * sm(t, 0, 3)
    def p():
        rejilla(c, 2300 * sm(t, .1, k) if t < k else 2300); c.drawRect(skia.Rect.MakeLTRB(-302, -612, 302, -400), rell((250, 248, 252))); caja(c, -270, -540, 270, -440, 50, rell((232, 228, 240)), 0); n = min(4, int(max(0, t - .3) / .11)); f = fte(50, 800); c.drawString('mamá'[:n], -220, -472, f, rell(TINTA)); c.drawLine(230, -500, 230, -480, trazo(1, TINTA))
        if t > k: c.drawRect(skia.Rect.MakeLTRB(-302, -400, 302, 620), rell((250, 248, 252), int(238 * sm(t, k, k + .12)))); en(c, 0, 40, back((t - k) / .2, 1.8), lambda: (letra(c, '0', 0, 0, 260, ROJ, 900), letra(c, 'fotos de mamá', 0, 90, 58, TINTA, 900)))
    celular(c, 540, 900, s, p, -3 + (2 * math.sin(t * 34) * (1 - pr(t, k, k + .3)) if t > k else 0))
def m_B(c, t, T):
    k = T['cero']; grande(c, rell((40, 22, 60))); c.save(); c.translate(540, 700); c.scale(1.84, 1.84); rejilla(c, 700 * sm(t, 0, k + .2) + 40 * t, 3, -560); c.restore(); grande(c, rell((30, 12, 50), 90 + int(90 * sm(t, k, k + .2)))); u = sm(t, .15, (5.3 - 4.15) / RIT)
    if t < k - .04: en(c, 540, 820, 1 + .06 * math.sin(t * 30) * (u < 1), lambda: (letra(c, f'{int(2000 * u):,}'.replace(',', '.'), 0, 0, 250, BLA, 900, (TINTA, 40)), letra(c, 'fotos', 0, 130, 100, AMA, 900, (TINTA, 26))))
    else: en(c, 540, 820, back((t - k) / .18, 1.8), lambda: (letra(c, 'Mamá: 0', 0, 0, 168, BLA, 900, (ROJ, 44)),))
def m_C(c, t, T):
    k = T['pruebas']; mesa_(c); e = back(t / .22, 1.4); z = 1.02 + .08 * sm(t, 0, 2.6)
    def f():
        papel(c, foto('paseo'), 900, 'El paseo'); c.save(); c.translate(-450, -450); c.scale(.9, .9); a = sm(t, .5, .8)
        if a:       # el puesto vacío
            q = skia.Op(curva([(20, 1040), (26, 760), (90, 676), (160, 660), (230, 676), (292, 760), (300, 1040)]), curva([(160, 440), (242, 480), (256, 570), (212, 664), (160, 690), (108, 664), (64, 570), (78, 480)]), skia.PathOp.kUnion_PathOp); p = trazo(12, BLA, int(255 * a)); p.setPathEffect(skia.DashPathEffect.Make([30, 22], t * 40)); c.drawPath(q, rell((255, 255, 255), int(70 * a))); c.drawPath(q, p); letra(c, '¿?', 160, 850, 120, BLA, 900, (TINTA, 24))
        c.restore()
    en(c, 540, 860, z * (1.5 - .5 * e), f, -3); flash(c, t, .25); vineta(c, 100); sello(c, 'SIN PRUEBAS', 540, 1180, t - k - .1, 108, -8)
def m1(c, t, T):
    k1, k2 = T['playa'] - T['cumple'] - .1, T['navidad'] - T['cumple'] - .1; mesa_(c); G = [('cumple', 0, 'Cumpleaños', -4), ('playa', k1, 'La playa', 3), ('navidad', k2, 'Navidad', -2)]
    for i, (k, a, pie, r) in enumerate(G):
        v = t - a
        if v < 0: continue
        e = back(v / .22, 1.3); s = 1.02 + .05 * sm(v, 0, 2); d = {'cumple': (11.7 - 10.75), 'playa': (13.86 - 12.98), 'navidad': (16.1 - 15.02)}[k] / RIT
        def f():
            papel(c, foto(k), 900, pie)
            if k == 'cumple': c.save(); c.clipRect(skia.Rect.MakeLTRB(-450, -450, 450, 450)); dedo(c, 372, 300, 1.35); c.restore(); circulo(c, 318, 270, 200, 200, v - d, 'mamá', -10, 408)
            if k == 'playa': circulo(c, 180, 330, 230, 200, v - d, 'mamá', -190, 420)
            if k == 'navidad': circulo(c, 334, 110, 160, 160, v - d, 'mamá', 250, -120)
        en(c, 540, 830, s * (1.5 - .5 * e), f, r)
    vineta(c, 100)
def camf(c): caja(c, -84, -150, 84, 150, 26, degr((-84, 0), (84, 0), [(70, 72, 96), (26, 26, 40)]), 7, (14, 14, 24)); elipse(c, -40, -106, 20, 20, (30, 34, 54), 6, (120, 126, 150)); elipse(c, -44, -110, 6, 6, (150, 200, 255))
def esc_vacia(c, t, k=1): c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 700), [(255, 206, 130), (255, 240, 200)])); elipse(c, 640, 330, 110, 110, blur(rell((255, 250, 210)), 14)); c.drawPath(curva([(-60, 560), (200, 420), (420, 540), (700, 400), (1060, 540), (1060, 1100), (-60, 1100)]), rell((196, 190, 110))); arboles(c); c.drawRect(skia.Rect.MakeLTRB(0, 740, 1000, 1000), degr((0, 740), (0, 1000), [(190, 200, 96), (130, 150, 70)]))
FOT['paseo_vacio'] = esc_vacia
def m2(c, t, T):
    k, a, b = (T[x] - T['dicem'] for x in ('junten', 'estuviera', 'mirando')); j = k < t < a - .3; h = abs(math.sin(t * 13)) if j else 0
    u = sm(t, b - .1, b + .5); cy = mez(-560, -150, u); kx = mez(6, 60, u)          # el celular baja y por fin se le ve la cara
    m = dict(boca='rie' if j else 'sonrie', habla=h, ojo=parpadeo(t, 3.3, 1.1), ceja=mez(10 * j, 6, u), ceja_inc=mez(4, -8, u), llanto=u, lagrima=pr(t, b + .7, b + 1.6), ladea=mez(4 * math.sin(t * 10) * j, 6, u), mira=(mez(0, -.35, u), .05), gira=(mez(0, -.25, u), 0), mano_i=(mez(-104, -40, u), cy + 60, 14), mano_d=(mez(104, 150, u), cy + 60, -14))
    cel = lambda c_: en(c_, kx, cy + 40, 1, lambda: camf(c_), mez(0, 16, u)); z = mez(1.02, 1.24, sm(t, a - .1, b + 1.4))
    c.save(); camara(c, 540, mez(1060, 1010, sm(t, a, b)), z); c.save(); c.scale(1.94, 1.94); c.translate(-220, 0); c.drawImage(foto('paseo_vacio'), 0, 0); c.restore(); c.drawRect(skia.Rect.MakeLTRB(-400, 1900, 1500, 2400), rell((130, 150, 70)))
    en(c, 540, 1780, 1.5, lambda: (persona(c, dict(respira=resp(t), **m), 'ella', None, 'cuerpo'), persona(c, dict(respira=resp(t), **m), 'ella', cel, 'brazos'))); c.restore()
    for i in range(9): x = i * 150 - 60; [elipse(c, x + a, 1800 + b + 20 * (i % 2), 130, 110, degr((0, 1690), (0, 1920), [(140, 200, 96), (70, 140, 80)]), 6, (34, 90, 60)) for a, b in ((0, 0),)]; elipse(c, x + 30, 1760, 15, 15, [(255, 130, 150), BLA, AMA][i % 3], 4, TINTA)
    c.drawRect(skia.Rect.MakeLTRB(-10, 1830, 1090, 1930), rell((70, 140, 80)))
    p = radial((250, 500), 1200, [(255, 220, 140), (240, 150, 70), (0, 0, 0)], [70 + int(60 * u), 30, 0]); p.setBlendMode(skia.BlendMode.kPlus); grande(c, p); vineta(c, 90)
    for i, s in enumerate(('¡Júntense!', '¡Júntense!')): globo(c, s, 540 + (-215, 215)[i], (480, 330)[i], t - k - i * .62, a - k - .1 - i * .62, (540, 640), 62)
    if u > .3:      # lo que veía: los suyos, flotando como recuerdos
        for i, q in enumerate(('cumple', 'playa', 'navidad')): v = sm(t, b + .15 * i, b + .5 + .15 * i); en(c, (190, 540, 890)[i], 410 - 30 * v + 8 * math.sin(t * 2 + i), .01 + .99 * v, lambda: papel(c, foto(q), 250), (-7, 2, 8)[i]) if v > .02 else None
def arte_fam():
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1300), [(255, 170, 110), (255, 214, 150), (255, 244, 210)])); elipse(c, 768, 620, 210, 210, blur(rell((255, 252, 220)), 20)); c.save(); c.translate(230, -300); rayos(c, 540, 900, 1, BLA, 30); c.restore()
        c.drawPath(curva([(-80, 1040), (300, 800), (640, 980), (1060, 760), (1620, 1000), (1620, 2000), (-80, 2000)]), rell((150, 180, 120))); c.save(); c.translate(0, 380); c.scale(1.536, 1.3); arboles(c); c.restore(); c.drawRect(skia.Rect.MakeLTRB(0, 1420, 1536, 1920), degr((0, 1420), (0, 1920), [(150, 206, 110), (80, 150, 84)]))
        gente(c, .7, [('el', 470, 1700, 1.36, dict(boca='rie', gira=(.3, 0), ladea=4, mano_d=(240, -260, 80))), ('ella', 1060, 1700, 1.36, dict(boca='rie', gira=(-.3, 0), ladea=-5, mano_i=(-230, -230, -80))), ('nino', 560, 1850, .98, dict(boca='rie', gira=(.2, 0), mano_i=(-150, -480, -20, 'abierta'))), ('nina', 960, 1850, .98, dict(boca='rie', gira=(-.2, 0), ladea=-4))], 0)
        for i in range(40): x, y = (i * 389) % 1536, 1700 + (i * 97) % 220; [elipse(c, x + 11 * math.cos(a), y + 11 * math.sin(a), 9, 9, [(255, 130, 150), BLA, AMA][i % 3]) for a in (0, 1.26, 2.5, 3.77, 5.0)]; elipse(c, x, y, 7, 7, (240, 160, 50))
    return img('arte_fam', f, 1536, 1920)
ARTE = dict(arte_perro=arte_perro, arte_fam=arte_fam)
def fondo_m(c, t): grande(c, radial((540, 780), 1500, [(126, 206, 206), (60, 140, 170), (34, 60, 120)])); rayos(c, 540, 800, t)
def m3(c, t, T):
    k, b, d = (T[x] - T['juntamos'] for x in ('ahora', 'todos', 'mandanos')); fondo_m(c, t); q = k - .02
    P = [(sola('el', dict(boca='sonrie', ladea=-3), [(150, 200, 236), (90, 140, 200)]), -1, -1, 'papá, en la oficina'), (sola('ella', dict(boca='media', ladea=5, ojo=.8), [(236, 206, 160), (206, 160, 120)]), 1, -1, 'mamá, una selfie'), (foto('kids'), 0, 1, 'los niños, en la playa')]
    if t < b - .12:
        u = sm(t, q - .15, b - .12)
        for i, (im, sx, sy, pie) in enumerate(P):
            v = t + .08 - i * .42; e = back(pr(v, 0, .25), 1.5)
            if v > 0: en(c, mez(540 + sx * 250, 540, u ** 2), mez(860 + sy * 290, 840, u ** 2), e * mez(1, .5, u), lambda: papel(c, im, 440, pie), (-5, 5, -2)[i] + 240 * u ** 2)
    else:
        v = t - b + .12; e = back(v / .26, 1.6); en(c, 540, 860, .8 + .2 * e, lambda: cuadro_de(c, 'arte_fam', 800, pr(v, .2, 1.0)), -1.5 + 1.2 * math.sin(t)); flash(c, v, .24)
        for i in range(18): a = i * .35; r = 420 + 700 * (1 - math.exp(-3 * v)); c.save(); c.translate(540 + r * math.cos(a), 860 + r * math.sin(a) + 260 * v * v); c.rotate(i * 40 + v * 200); c.drawRect(skia.Rect.MakeWH(26, 14), rell([AMA, (255, 130, 150), BLA][i % 3])); c.restore()
def esc_kids(c, t, k=1): c.drawRect(skia.Rect.MakeWH(1000, 1000), degr((0, 0), (0, 420), [(96, 190, 246), (214, 244, 255)])); c.drawRect(skia.Rect.MakeLTRB(0, 420, 1000, 620), degr((0, 420), (0, 620), [(40, 160, 200), (110, 220, 220)])); c.drawRect(skia.Rect.MakeLTRB(0, 600, 1000, 1000), degr((0, 600), (0, 1000), [(255, 236, 180), (240, 200, 130)])); gente(c, t, [('nino', 320, 1020, .98, dict(boca='rie', mano_i=(-150, -480, -20, 'abierta'))), ('nina', 690, 1020, .98, dict(boca='rie', ladea=4))], k)
FOT['kids'] = esc_kids
def m4(c, t, T):
    k = T['cedula'] - T['mandanos']; fondo_m(c, t)
    if t > k + 2.0: kit(c, t - k - 2.0, 'papa-hijo-cumple', ('mama-hijo-cumple', 'grado-familia')); return
    w = sm(t, 0, .25); en(c, 540, mez(860, 760, w), 1, lambda: cuadro_de(c, 'arte_fam', mez(800, 620, w)), 1.2 * math.sin(t)); oferta(c, t - .12)
    if t > k:       # la foto que nadie quiere mostrar
        v = t - k; e = back(v / .22, 1.5); im = sola('ella', dict(boca='recta', ojo_i=.34, ojo_d=.72, ceja=6, ladea=-4, mira=(0, -.5), hombros=-10), [(232, 238, 242), (206, 216, 226)])
        def f():
            caja(c, -400, -250, 400, 250, 34, degr((-400, -250), (400, 250), [(255, 246, 206), (206, 228, 236)]), 9, TINTA); c.drawImageRect(im, skia.Rect.MakeLTRB(-365, -150, -45, 200), SAM); c.drawRect(skia.Rect.MakeLTRB(-365, -150, -45, 200), trazo(6, TINTA)); letra(c, 'LA FOTO DE LA CÉDULA', 0, -186, 42, TINTA, 900); [caja(c, 0, y, 0 + w_, y + 26, 13, rell((150, 160, 186)), 0) for y, w_ in ((-110, 330), (-50, 260), (10, 300), (70, 200))]; letra(c, 'Sirve.', 180, 180, 76, (22, 140, 80), 900)
        x = sm(v, 1.8, 2.05); en(c, 540 + 1100 * x, 900, 1.5 - .5 * e, f, -5 + 20 * x) if x < 1 else None


def a_D(c, t, T):
    """cámara de seguridad: lo pillan en la mitad de la torta (sin voz)"""
    k = 1.35; g = t > k; z = 1.0 + (.34 * sm(t, k + .1, k + .5)); c.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix([.16, .34, .08, 0, .01, .30, .74, .16, 0, .05, .18, .40, .12, 0, .03, 0, 0, 0, 1, 0]))); c.save(); camara(c, 540, mez(1040, 985, sm(t, k, k + .5)), z); fondo(c)
    b = abs(math.sin(t * 13)) * (not g); m = dict(respira=resp(t), mira=(-.7 * (not g), .5 * (not g)), gira=(-.5 * (not g), .3 * b), cab=(-26 * (not g), 34 * b), ojo=1, boca=.5 * b, oreja=8 * b, cola=30 * math.sin(t * 20) * (not g)); en(c, 650, 1590, 1.95, lambda: (teckel(c, m), crema(c, m))); caja(c, -300, 1400, 1400, 2300, 0, degr((0, 1400), (0, 1800), [(222, 148, 92), (150, 86, 54)]), 9, (70, 32, 26)); en(c, 300, 1424, 1.05, lambda: torta(c, t, t > .45)); [huella(c, 640 + i * 92, 1500 + (i % 2) * 60, 1.2, 80, BLA) for i in range(4)]
    if g: en_cabeza(c, m, lambda d: [elipse(c, l * 44, -14, 30, 30, blur(rell(BLA, 200), 9)) for l in (-1, 1)])
    c.restore(); c.restore()
    for y in range(int(-(t * 60) % 12), H, 12): c.drawRect(skia.Rect.MakeXYWH(0, y, W, 4), rell((0, 20, 8), 60))
    vineta(c, 190); f = fte(44, 800); c.drawString('CÁMARA 2', 80, 330, f, rell(BLA)); c.drawString('3:14 a. m.', 80, 390, f, rell(BLA)); elipse(c, 850, 316, 15, 15, ROJ) if t % .8 < .5 else None; c.drawString('REC', 880, 332, f, rell(BLA))
    for x, y, a, b_ in ((70, 440, 1, 1), (1010, 440, -1, 1), (70, 1620, 1, -1), (1010, 1620, -1, -1)): q = skia.Path(); q.moveTo(x + a * 90, y); q.lineTo(x, y); q.lineTo(x, y + b_ * 90); c.drawPath(q, trazo(8, BLA, 220))
    if g: en(c, 540, 500, back((t - k - .15) / .2, 1.8) if t > k + .15 else .01, lambda: letra(c, 'Lo pillaron.', 0, 0, 116, AMA, 900, (TINTA, 30)))
    flash(c, t - k, .14)
VOZ['acusado']['op']['D'] = 2.7
HIST = {'acusado': dict(op=dict(A=a_A, B=a_B, C=a_C, D=a_D), esc=[('crema', a1), ('testigo', a2), ('fiscal', a3), ('entonces', a4), ('caso', a5), ('once', a6), ('cuadro', a7), ('gato', a8)], arriba=('manda',), sin=()),
        'mama': dict(op=dict(A=m_A, B=m_B, C=m_C), esc=[('cumple', m1), ('dicem', m2), ('juntamos', m3), ('mandanos', m4)], arriba=('mandanos', 'encuentres', 'cedula'), sin=('junten',))}
def tramo(h, p): return linea(VOZ[h]['cu'] if p == 'cuerpo' else VOZ[h]['op'][p])
def cuadro(h, p, t):
    s = CACHE.get('sup') or skia.Surface(W, H); CACHE['sup'] = s; T, FIN, PAL, D = tramo(h, p)
    if p == 'cuerpo': a, f = next((T[k] - .1, f) for k, f in reversed(HIST[h]['esc']) if t >= T[k] - .1 or k == HIST[h]['esc'][0][0]); a = max(0, a) if a > .1 else 0
    else: a, f = 0, HIST[h]['op'][p]
    for k in ARTE.values() if (h, p) in (('acusado', 'cuerpo'), ('mama', 'cuerpo')) else (): k()
    with s as c: c.resetMatrix(); c.clear(C((0, 0, 0))); n = c.save(); f(c, t - a, T); c.restoreToCount(n); c.resetMatrix(); subs(c, t, PAL, T, FIN, HIST[h]['arriba'], HIST[h]['sin'])
    return s.makeImageSnapshot().toarray(colorType=RGBA)[:, :, :3]
def _trab(a): h, p, i = a; return np.ascontiguousarray(cuadro(h, p, i / FPS)).tobytes()
def _mini(a): return Image.fromarray(cuadro(*a)).resize((300, 533), Image.LANCZOS)
X264 = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
def main():
    h = sys.argv[1]
    if '--cuadros' in sys.argv:
        i = sys.argv.index('--cuadros'); p = sys.argv[i + 1]; ts = [float(x) for x in sys.argv[i + 2].split(',')]; col = 8; im = Image.new('RGB', (300 * col, 533 * ((len(ts) + col - 1) // col)))
        with Pool(4) as q:
            for k, a in enumerate(q.imap(_mini, [(h, p, t) for t in ts])): im.paste(a, (k % col * 300, k // col * 533))
        im.save(sys.argv[i + 3]); return
    import banda_enero
    tmp = DIR / 'tramos'; tmp.mkdir(parents=True, exist_ok=True)
    with Pool(4) as q:
        P = sys.argv[sys.argv.index('--solo') + 1] if '--solo' in sys.argv else ''.join(VOZ[h]['op'])      # --solo D: rehace ese comienzo y usa el cuerpo ya hecho
        for p in (*P, *(() if '--solo' in sys.argv else ('cuerpo',))):
            D = tramo(h, p)[3]; ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *X264, str(tmp / f'{h}_{p}.mp4')], stdin=subprocess.PIPE)
            for b in q.imap(_trab, [(h, p, i) for i in range(round(D * FPS))], chunksize=4): ff.stdin.write(b)
            ff.stdin.close(); assert ff.wait() == 0
    for p in P:
        m = tmp / f'{h}_{p}.wav'; banda_enero.hacer(m, h, p); l = tmp / f'{h}_{p}.txt'; l.write_text(f"file '{h}_{p}.mp4'\nfile '{h}_cuerpo.mp4'\n")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(l), '-i', str(m), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(DIR / f'{h}_comienzo_{p}.mp4')], check=True)
    print('ok', h)
if __name__ == '__main__': main()

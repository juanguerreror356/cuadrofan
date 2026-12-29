#!/usr/bin/env python3
"""Video de historia CuadroFan v2: narrado, con personajes animados y escenas programadas (1080×1920, 30 fps).

- Voz: cada escena se narra con Piper (TTS local): --voz modelo.onnx. Sin voz, los tiempos se estiman.
- Personajes: la ilustración se separa en capas con u2netp (tools/modelos) y se anima por código:
  cabezas que se mecen al reír, parpadeos, perro jadeando, corazones.
- Escenas programadas: foto, celular con galería, boceto que se dibuja y se pinta, ilustración viva,
  comparación con barra, marco que se arma, kit que llega por partes, sala y cierre.
- Subtítulos palabra por palabra sincronizados con la voz; música con ducking, efectos y -14 LUFS.

Uso: python3 tools/video_historia.py videos/historias/pareja_perro.json --voz voz.onnx
"""
import json, re, math, random, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageFont

R = Path(__file__).resolve().parent.parent
A = R / 'web_preview' / 'assets'
W, H, FPS, SR = 1080, 1920, 30, 44100
AMARILLO, NARANJA, TINTA = (255, 209, 73), (255, 138, 31), (26, 16, 48)
MORADO, CREMA, ROJO, TURQ = (91, 43, 209), (255, 247, 234), (240, 68, 47), (47, 211, 200)
TMP = Path(tempfile.mkdtemp(prefix='cfvid_'))


def fuente(tam, peso=900):
    f = ImageFont.truetype(str(R / 'tools' / 'fuentes' / 'Unbounded.ttf'), tam)
    f.set_variation_by_axes([peso])
    return f


def manrope(tam):
    return ImageFont.truetype(str(R / 'fuente_home' / 'fonts' / 'Manrope.ttf'), tam)


def suave(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def rebote(t):  # ease-out-back: llega pasándose un poco y vuelve
    t = min(1, max(0, t)); c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def nitida(im, f):
    im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))


def cubrir(im, z=1.0, cx=.5, cy=.5, extra=(0, 0)):
    s = max(W / im.width, H / im.height) * z
    vw, vh = W / s, H / s
    x0 = min(max(cx * im.width - vw / 2, 0), im.width - vw) + extra[0] / s
    y0 = min(max(cy * im.height - vh / 2, 0), im.height - vh) + extra[1] / s
    return im.transform((W, H), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), resample=Image.BILINEAR)


_FONDOS = {}


def fondo_marca(c1=(43, 22, 88), c2=MORADO):
    if (c1, c2) not in _FONDOS:
        y = np.linspace(0, 1, H)[:, None, None]
        _FONDOS[(c1, c2)] = Image.fromarray((np.array(c1) * (1 - y) + np.array(c2) * y).repeat(W, axis=1).astype('uint8'), 'RGB')
    return _FONDOS[(c1, c2)].copy()


_r = random.Random(11)
CONFETI = [(_r.randrange(W), _r.randrange(H), _r.randrange(8, 18), _r.choice([AMARILLO, NARANJA, TURQ, ROJO]), _r.uniform(.4, 1.4)) for _ in range(60)]


def confeti(img, t, caida=60):
    d = ImageDraw.Draw(img)
    for x, y, s, c, v in CONFETI:
        yy = (y + t * caida * v * 10) % H
        xx = x + 14 * math.sin(t * 2 * v + y)
        d.rectangle([xx, yy, xx + s, yy + s * .55], fill=c)


def corazon(d, x, y, s, color=ROJO, borde=TINTA):
    pts = [(x + s * .5 * math.sin(a) ** 3, y - s * .5 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
           for a in np.linspace(0, 2 * math.pi, 40)]
    d.polygon(pts, fill=color, outline=borde, width=max(2, int(s / 12)))


def enmarcar(art, ancho):
    borde = int(ancho * .075)
    aw = ancho - 2 * borde
    ah = int(aw * 5 / 4)
    fr = Image.new('RGB', (ancho, ah + 2 * borde), (247, 245, 240))
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, fr.width - 1, fr.height - 1], outline=(214, 210, 202), width=3)
    d.rectangle([borde - 4, borde - 4, borde + aw + 3, borde + ah + 3], fill=(222, 218, 210))
    a = art
    r = aw / ah
    if a.width / a.height > r:
        nw = int(a.height * r); a = a.crop(((a.width - nw) // 2, 0, (a.width + nw) // 2, a.height))
    else:
        nh = int(a.width / r); a = a.crop((0, (a.height - nh) // 2, a.width, (a.height + nh) // 2))
    fr.paste(a.resize((aw, ah), Image.BILINEAR), (borde, borde))
    return fr, borde


def sombra(lienzo, caja, desenf=40, op=140, dx=18, dy=30):
    x0, y0, x1, y1 = caja
    sh = Image.new('L', lienzo.size, 0)
    ImageDraw.Draw(sh).rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], fill=op)
    lienzo.paste((12, 6, 24), (0, 0) + lienzo.size, sh.filter(ImageFilter.GaussianBlur(desenf)))


def pegar_rot(lienzo, pieza, cx, cy, ang=0, esc=1.0):
    p = pieza.convert('RGBA')
    if esc != 1:
        p = p.resize((max(1, int(p.width * esc)), max(1, int(p.height * esc))), Image.BILINEAR)
    if ang:
        p = p.rotate(ang, resample=Image.BICUBIC, expand=True)
    lienzo.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)


# ======================================================= personajes animados (ilustración viva)
class Personajes:
    """Capas de la ilustración (coordenadas del recorte 765×700; se anima a escala ×2)."""
    K = 2

    def __init__(self, ilus):
        import onnxruntime as ort
        self.base = nitida(ilus, self.K)
        s = ort.InferenceSession(str(R / 'tools' / 'modelos' / 'u2netp.onnx'), providers=['CPUExecutionProvider'])
        x = np.asarray(ilus.resize((320, 320)), dtype=np.float32) / 255.
        x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
        o = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
        o = (o - o.min()) / (o.max() - o.min())
        self.fg = Image.fromarray((o * 255).astype('uint8')).resize(self.base.size, Image.BILINEAR)
        k = self.K
        self.cabezas = []  # (nombre, caja, pieza RGBA, pivote, amplitud, fase)
        for nombre, (x0, y0, x1, y1), piv, amp, fase in [
                ('ella', (10, 95, 425, 470), (250, 470), 2.6, 0.0),
                ('el', (270, 0, 690, 450), (470, 450), 2.2, 1.7),
                ('perro', (240, 400, 660, 700), (450, 700), 3.4, .8)]:
            caja = tuple(v * k for v in (x0, y0, x1, y1))
            pieza = self.base.crop(caja)
            m = Image.new('L', pieza.size, 0)
            ImageDraw.Draw(m).ellipse([18 * k, 18 * k, pieza.width - 18 * k, pieza.height - 18 * k], fill=255)
            m = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(14 * k)), self.fg.crop(caja))
            pieza.putalpha(m)
            self.cabezas.append((nombre, caja, pieza, (piv[0] * k, piv[1] * k), amp, fase))
        self.ojos = []  # (centro, rx, ry, color del párpado, de quién)
        for ex, ey, rx, ry, quien in [(252, 313, 30, 22, 'ella'), (355, 288, 28, 21, 'ella'),
                                      (420, 252, 27, 20, 'el'), (512, 203, 25, 19, 'el'),
                                      (400, 494, 26, 24, 'perro'), (532, 515, 26, 24, 'perro')]:
            col = self.base.getpixel((ex * k, (ey - ry - 14) * k))
            self.ojos.append(((ex * k, ey * k), rx * k, ry * k, col, quien))
        self._cache = {}

    def cuadro(self, t, energia=1.0):
        clave = (round(t * FPS), energia)
        if clave in self._cache:
            return self._cache[clave]
        img = self.base.copy()
        offs = {}
        for nombre, caja, pieza, piv, amp, fase in self.cabezas:
            if nombre == 'perro':
                ang = amp * energia * math.sin(t * 2.2 + fase)
                dy = 5 * energia * abs(math.sin(t * 9))  # jadeo
            else:
                ang = amp * energia * math.sin(t * 3.1 + fase)  # risa: balanceo
                dy = 4 * energia * abs(math.sin(t * 6.2 + fase))
            p = pieza.rotate(ang, resample=Image.BICUBIC, center=(piv[0] - caja[0], piv[1] - caja[1]))
            img.paste(p, (caja[0], int(caja[1] - dy)), p)
            offs[nombre] = (ang, dy, piv)
        d = ImageDraw.Draw(img)
        for (ex, ey), rx, ry, col, quien in self.ojos:  # parpadeo
            per = {'ella': 3.1, 'el': 3.7, 'perro': 2.6}[quien]
            fase = (t + {'ella': .3, 'el': 1.4, 'perro': .9}[quien]) % per
            if fase < .18 and energia > 0:
                ang, dy, (px, py) = offs[quien]
                a = math.radians(-ang)
                x = px + (ex - px) * math.cos(a) - (ey - py) * math.sin(a)
                y = py + (ex - px) * math.sin(a) + (ey - py) * math.cos(a) - dy
                c = math.sin(fase / .18 * math.pi)
                d.ellipse([x - rx, y - ry, x + rx, y - ry + 2 * ry * c], fill=col)
                d.line([x - rx, y - ry + 2 * ry * c, x + rx, y - ry + 2 * ry * c], fill=(45, 25, 20), width=5)
        self._cache = {clave: img}
        return img


# ======================================================= escenas programadas
class Escenas:
    def __init__(self):
        base = Image.open(R / 'marca' / 'fuente_fundador' / 'antes_despues_pareja_perro.png').convert('RGB')
        self.foto_s = base.crop((0, 0, 765, 700))
        self.ilus_s = base.crop((771, 0, 1536, 700))
        self.foto = nitida(self.foto_s, 2)
        self.pj = Personajes(self.ilus_s)
        ilus = self.pj.base
        # boceto a lápiz de la ilustración ("color dodge")
        g = np.asarray(ImageOps.grayscale(ilus), dtype=np.float32)
        bl = np.asarray(ImageOps.invert(ImageOps.grayscale(ilus)).filter(ImageFilter.GaussianBlur(14)), dtype=np.float32)
        sk = np.clip(g * 255 / (256 - bl), 0, 255)
        sk = np.clip((sk - 150) * 2.2, 0, 255)
        a = (sk / 255)[..., None]
        self.boceto = Image.fromarray((np.array([250, 244, 230]) * a + np.array([70, 60, 80]) * (1 - a)).astype('uint8'), 'RGB')
        self.logo = Image.open(A / 'images-cuadrofan-logo-disc.webp').convert('RGBA').resize((440, 440), Image.LANCZOS)
        self.hoja = Image.new('RGB', (440, 560), (252, 251, 246))
        self.hoja.paste(Image.open(A / 'images-kit-art-globo-golden-colorear.webp').convert('RGB').resize((400, 400), Image.LANCZOS), (20, 50))
        self.stk = Image.new('RGB', (420, 520), (250, 249, 244))
        self.stk.paste(Image.open(A / 'images-kit-art-globo-golden-stickers.webp').convert('RGB').resize((380, 380), Image.LANCZOS), (20, 50))
        self.sala = Image.open(A / 'images-rooms-sala.webp').convert('RGB')
        rnd = random.Random(3)
        self.tiles = []
        for _ in range(80):
            c = tuple(rnd.randrange(40, 160) for _ in range(3))
            c2 = tuple(min(255, v + rnd.randrange(30, 90)) for v in c)
            tl = Image.new('RGB', (180, 180), c)
            ImageDraw.Draw(tl).ellipse([rnd.randrange(-80, 60), 60, 200, 260], fill=c2)
            self.tiles.append(tl.filter(ImageFilter.GaussianBlur(7)))
        t = self.foto_s.resize((int(765 * 180 / 700), 180))
        self.tile_foto = t.crop(((t.width - 180) // 2, 0, (t.width + 180) // 2, 180))

    def foto_cam(self, t, p, e):
        """Foto real: quieta; solo se mueve la cámara."""
        z0, z1, x0, y0, x1, y1 = e['mov']
        s = suave(p)
        z, extra = z0 + (z1 - z0) * s, (0, 0)
        if e.get('fx') == 'punch' and t < .25: z *= 1 + .2 * (1 - t / .25)
        if e.get('fx') == 'shake' and t < .45:
            a = 22 * (1 - t / .45); extra = (a * math.sin(t * 90), a * math.cos(t * 70))
        return cubrir(self.foto, z, x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, extra)

    def celular(self, t, p, e):
        """Celular: la galería baja rápido y frena en la foto; contador de fotos; luego se apaga."""
        img = fondo_marca((20, 14, 40), (48, 26, 96))
        d = ImageDraw.Draw(img)
        pw, ph = 760, 1480
        px = (W - pw) // 2
        py = 250 + int(900 * (1 - rebote(t / .5))) if not e.get('apagar') else 250 + int(700 * suave(p) ** 2)
        d.rounded_rectangle([px - 22, py - 22, px + pw + 22, py + ph + 22], 90, fill=(18, 18, 22), outline=(70, 70, 80), width=4)
        scr = Image.new('RGB', (pw, ph), (12, 12, 14))
        ds = ImageDraw.Draw(scr)
        ts, gap, cols, fila = 180, 7, 4, 30
        prog = 1 if e.get('apagar') else 1 - (1 - min(1, p * 1.25)) ** 3
        desp = (fila * (ts + gap) - ph / 2 + ts / 2) * prog
        x_ini = (pw - (cols * (ts + gap) + gap)) // 2 + gap
        for i in range(36 * cols):
            r, c = divmod(i, cols)
            y = 150 + r * (ts + gap) - desp
            if y < -ts or y > ph: continue
            x = x_ini + c * (ts + gap)
            es_foto = r == fila and c == 1
            scr.paste(self.tile_foto if es_foto else self.tiles[i % 80], (int(x), int(y)))
            if es_foto and prog > .97:
                pu = 6 + 4 * math.sin(t * 10)
                ds.rounded_rectangle([x - pu, y - pu, x + ts + pu, y + ts + pu], 12, outline=AMARILLO, width=7)
        ds.rectangle([0, 0, pw, 130], fill=(12, 12, 14))
        n = 3214 if e.get('apagar') else int(3214 * min(1, p * 1.6))
        txt = f'{n:,}'.replace(',', '.') + ' fotos'
        ds.text((34, 50), 'Recientes', font=manrope(44), fill=(240, 240, 240))
        ds.text((pw - 34 - ds.textlength(txt, font=manrope(34)), 60), txt, font=manrope(34), fill=(160, 160, 170))
        if e.get('apagar'):
            scr = Image.blend(scr, Image.new('RGB', scr.size, (0, 0, 0)), min(.85, p * 1.3))
        m = Image.new('L', scr.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw, ph], 70, fill=255)
        img.paste(scr, (px, py), m)
        d.rounded_rectangle([px + pw // 2 - 90, py + 18, px + pw // 2 + 90, py + 58], 20, fill=(0, 0, 0))
        return img

    def boceto_esc(self, t, p, e):
        """Sobre la foto se dibuja el boceto a lápiz y luego se pinta la ilustración, trazo a trazo."""
        cam = lambda im: cubrir(im, 1.05 + .05 * p, .5, .45)
        img = cam(self.foto)

        def mascara(q, ancho):
            m = Image.new('L', (W, H), 0)
            dm = ImageDraw.Draw(m)
            filas, punta = 9, None
            paso = (H - 240) / (filas - 1)
            hechos = q * filas * 2
            for i in range(filas * 2):
                if i > hechos: break
                f = min(1, hechos - i)
                y = 120 + (i // 2) * paso
                if i % 2 == 0: xa, ya, xb, yb = -80, y, W + 80, y + paso / 2
                else: xa, ya, xb, yb = W + 80, y + paso / 2, -80, y + paso
                xe, ye = xa + (xb - xa) * f, ya + (yb - ya) * f
                dm.line([xa, ya, xe, ye], fill=255, width=ancho)
                punta = (xe, ye)
            return m.filter(ImageFilter.GaussianBlur(6)), punta

        m1, punta = mascara(min(1, p / .5), 230)
        img.paste(cam(self.boceto), (0, 0), m1)
        pincel = p > .45
        if pincel:
            q2 = min(1, (p - .45) / .5)
            m2, punta = mascara(q2, 260)
            img.paste(cam(self.pj.cuadro(t, 0 if q2 < 1 else 1)), (0, 0), m2)
            if q2 >= 1: punta = None
        if punta:
            d = ImageDraw.Draw(img)
            x, y = punta
            d.polygon([(x, y), (x + 40, y - 90), (x + 95, y - 70), (x + 55, y + 20)], fill=(250, 220, 170), outline=TINTA, width=4)
            d.polygon([(x + 40, y - 90), (x + 95, y - 70), (x + 260, y - 330), (x + 205, y - 350)],
                      fill=(210, 140, 70) if pincel else AMARILLO, outline=TINTA, width=5)
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=NARANJA if pincel else TINTA)
        return img

    def vida(self, t, p, e):
        """La ilustración cobra vida: cabezas que se mecen, parpadeos, perro jadeando, corazones."""
        z0, z1, x0, y0, x1, y1 = e['mov']
        s = suave(p)
        z = z0 + (z1 - z0) * s
        if e.get('fx') == 'punch' and t < .25: z *= 1 + .2 * (1 - t / .25)
        img = cubrir(self.pj.cuadro(t, e.get('energia', 1.0)), z, x0 + (x1 - x0) * s, y0 + (y1 - y0) * s)
        if e.get('corazones'):
            d = ImageDraw.Draw(img)
            for i in range(7):
                ti = (t * .9 + i / 7) % 1
                if ti < .9:
                    corazon(d, W * (.15 + .7 * ((i * 37) % 10) / 10) + 30 * math.sin(t * 3 + i), H * (.95 - .8 * ti),
                            (40 + 30 * math.sin(i) ** 2) * (1 - ti * .3))
        return img

    def comparar(self, t, p, e):
        """Foto real contra ilustración viva, con una barra que barre de lado a lado."""
        a = cubrir(self.foto, 1.15, .5, .42)
        b = cubrir(self.pj.cuadro(t, 1), 1.15, .5, .42)
        x = int(W * (.5 - .38 * math.cos(t * 2.4)))
        img = a.copy()
        img.paste(b.crop((x, 0, W, H)), (x, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([x - 6, 0, x + 6, H], fill=CREMA)
        d.ellipse([x - 52, H // 2 - 52, x + 52, H // 2 + 52], fill=CREMA, outline=TINTA, width=6)
        d.polygon([(x - 30, H // 2), (x - 10, H // 2 - 18), (x - 10, H // 2 + 18)], fill=TINTA)
        d.polygon([(x + 30, H // 2), (x + 10, H // 2 - 18), (x + 10, H // 2 + 18)], fill=TINTA)
        f = fuente(38)
        for txt, izq, yy in [('FOTO REAL', True, 300), ('ILUSTRACIÓN CUADROFAN', False, 1640)]:
            tw = d.textlength(txt, font=f)
            xx = 40 if izq else W - 40 - tw - 56
            d.rounded_rectangle([xx, yy, xx + tw + 56, yy + 70], 35, fill=CREMA, outline=TINTA, width=5)
            d.text((xx + 28, yy + 14), txt, font=f, fill=TINTA)
        return img

    def marco(self, t, p, e):
        """El marco se arma listón por listón alrededor de la ilustración viva; brillo y cotas 20 × 25."""
        img = fondo_marca()
        confeti(img, t, 30)
        fr, borde = enmarcar(self.pj.cuadro(t, .8), 820)
        x0, y0 = (W - fr.width) // 2, 300
        if e.get('armar'):
            q = [rebote((t - .15 * i) / .45) if t > .15 * i else 0 for i in range(4)]
            sombra(img, (x0, y0, x0 + fr.width, y0 + fr.height), op=int(140 * min(1, q[3])))
            img.paste(fr.crop((borde, borde, fr.width - borde, fr.height - borde)), (x0 + borde, y0 + borde))
            lis = [(fr.crop((0, 0, fr.width, borde)), (x0, y0), (0, -900)),
                   (fr.crop((0, fr.height - borde, fr.width, fr.height)), (x0, y0 + fr.height - borde), (0, 900)),
                   (fr.crop((0, 0, borde, fr.height)), (x0, y0), (-900, 0)),
                   (fr.crop((fr.width - borde, 0, fr.width, fr.height)), (x0 + fr.width - borde, y0), (900, 0))]
            for (pz, (lx, ly), (dx, dy)), qq in zip(lis, q):
                img.paste(pz, (int(lx + dx * (1 - qq)), int(ly + dy * (1 - qq))))
            return img
        sombra(img, (x0, y0, x0 + fr.width, y0 + fr.height))
        img.paste(fr, (x0, y0))
        g = (t * .7) % 1.8 - .4  # brillo del vidrio
        m = Image.new('L', (W, H), 0)
        xx = x0 + g * fr.width
        ImageDraw.Draw(m).polygon([(xx, y0), (xx + 120, y0), (xx - 200, y0 + fr.height), (xx - 320, y0 + fr.height)], fill=70)
        caja = Image.new('L', (W, H), 0)
        ImageDraw.Draw(caja).rectangle([x0 + borde, y0 + borde, x0 + fr.width - borde, y0 + fr.height - borde], fill=255)
        img.paste((255, 255, 255), (0, 0, W, H), ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(10)), caja))
        d = ImageDraw.Draw(img)
        q = suave(t / .8)
        yb = y0 + fr.height + 36
        d.line([x0, yb, x0 + fr.width * q, yb], fill=AMARILLO, width=6)
        d.line([x0, yb - 16, x0, yb + 16], fill=AMARILLO, width=6)
        if q > .95:
            f = fuente(40)
            d.line([x0 + fr.width, yb - 16, x0 + fr.width, yb + 16], fill=AMARILLO, width=6)
            d.text((x0 + fr.width / 2 - d.textlength('20 cm', font=f) / 2, yb + 14), '20 cm', font=f, fill=AMARILLO, stroke_width=6, stroke_fill=TINTA)
            tx = Image.new('RGBA', (220, 64), (0, 0, 0, 0))
            ImageDraw.Draw(tx).text((6, 4), '25 cm', font=f, fill=AMARILLO, stroke_width=6, stroke_fill=TINTA)
            pegar_rot(img, tx, x0 + fr.width - 70, y0 + fr.height / 2, 90)
        return img

    def kit(self, t, p, e):
        """El kit llega por partes: hoja para colorear, stickers y el cuadro con rebote."""
        img = fondo_marca((255, 236, 196), (255, 200, 110))
        confeti(img, t, 20)
        fr, _ = enmarcar(self.pj.cuadro(t, .8), 520)
        q1, q2, q3 = (rebote((t - d0) / .5) if t > d0 else 0 for d0 in (0, .5, 1.0))
        if q1: pegar_rot(img, self.hoja, 260 - 700 * (1 - q1), 640, 8 * (1 - q1) + 6)
        if q2: pegar_rot(img, self.stk, W - 240 + 700 * (1 - q2), 1150, -6 - 8 * (1 - q2))
        if q3: pegar_rot(img, fr, W / 2, 850 + 900 * (1 - q3), -2 * (1 - q3), .6 + .4 * q3)
        d = ImageDraw.Draw(img)
        nota = 'Hoja y stickers de ejemplo (otro diseño)'
        d.text(((W - d.textlength(nota, font=manrope(30))) // 2, 1760), nota, font=manrope(30), fill=TINTA)
        return img

    def sala_esc(self, t, p, e):
        """El cuadro (con la ilustración viva) en la pared de una sala; la cámara se acerca."""
        sala = self.sala.copy()
        s = sala.width
        fw = int(.215 * s)
        fr, _ = enmarcar(self.pj.cuadro(t, .6), fw)
        x, y = int(.50 * s - fw / 2), int(.556 * s - fr.height)
        sh = Image.new('L', sala.size, 0)
        ImageDraw.Draw(sh).rectangle([x + 12, y + 10, x + fr.width + 12, y + fr.height], fill=120)
        sala.paste((40, 30, 20), (0, 0) + sala.size, sh.filter(ImageFilter.GaussianBlur(fw * .05)))
        sala.paste(fr, (x, y))
        img = cubrir(sala, 1 + .35 * suave(p), .5, .5 - .08 * suave(p))
        d = ImageDraw.Draw(img)
        for i in range(5):
            ti = (t * .7 + i / 5) % 1
            corazon(d, W * (.3 + .1 * i) + 20 * math.sin(t * 3 + i), H * (.55 - .4 * ti), 44)
        return img

    def final(self, t, p, e):
        """Cierre: logo que gira y rebota, eslogan, precio y botón de WhatsApp que late."""
        img = fondo_marca()
        confeti(img, t, 80)
        q = rebote(t / .6)
        pegar_rot(img, self.logo, W / 2, 560, 360 * (1 - q), max(.05, q))
        d = ImageDraw.Draw(img)
        f = fuente(70)
        for i, (txt, col, y) in enumerate([('HISTORIAS QUE SÍ', CREMA, 840), ('PUEDES ENMARCAR.', AMARILLO, 930)]):
            qq = suave((t - .5 - .2 * i) / .3)
            if qq > 0:
                d.text(((W - d.textlength(txt, font=f)) // 2, y + 40 * (1 - qq)), txt, font=f, fill=col, stroke_width=8, stroke_fill=TINTA)
        for txt, y in [('Cuadro 20 × 25 + hoja para colorear + stickers', 1490), ('Desde $79.000 COP · envío incluido', 1540)]:
            d.text(((W - d.textlength(txt, font=manrope(36))) // 2, y), txt, font=manrope(36), fill=CREMA)
        pul = 1 + .05 * math.sin(t * 7)
        bw, bh, by = int(660 * pul), int(116 * pul), 1620
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], bh // 2, fill=(37, 211, 102), outline=TINTA, width=5)
        tt = 'Escríbenos por WhatsApp'
        d.text(((W - d.textlength(tt, font=fuente(40, 700))) // 2, by + bh / 2 - 26), tt, font=fuente(40, 700), fill=(11, 36, 20))
        return img


# ======================================================= texto
_FT = fuente(86)


def golpes(texto):
    return [[(w.strip('*').upper(), w.startswith('*') or w.endswith('*')) for w in g.split()] for g in texto.split('|')]


def dibujar_texto(frame, pal, escala, yc):
    f = _FT if abs(escala - 1) < .01 else fuente(max(10, int(86 * escala)))
    d = ImageDraw.Draw(frame)
    esp = d.textlength(' ', font=f)
    lineas, cur, ancho = [], [], 0
    for w, enf in pal:
        lw = d.textlength(w, font=f)
        if cur and ancho + esp + lw > 960:
            lineas.append((cur, ancho)); cur, ancho = [], 0
        ancho += (esp if cur else 0) + lw; cur.append((w, enf, lw))
    lineas.append((cur, ancho))
    alto = int(f.size * 1.18)
    y = yc - alto * len(lineas) // 2
    for linea, aw in lineas:
        x = (W - aw) / 2
        for w, enf, lw in linea:
            d.text((x, y), w, font=f, fill=NARANJA if enf else AMARILLO, stroke_width=max(4, int(11 * escala)), stroke_fill=TINTA)
            x += lw + esp
        y += alto


def cabecera(titulo):
    capa = Image.new('RGBA', (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    f = fuente(62)
    d.text(((W - d.textlength(titulo.upper(), font=f)) / 2, 70), titulo.upper(), font=f, fill=AMARILLO, stroke_width=9, stroke_fill=TINTA)
    f2 = fuente(34); tw = d.textlength('CUADROFAN', font=f2)
    d.rounded_rectangle([(W - tw) / 2 - 26, 160, (W + tw) / 2 + 26, 214], 14, fill=AMARILLO, outline=TINTA, width=5)
    d.text(((W - tw) / 2, 168), 'CUADROFAN', font=f2, fill=TINTA)
    return capa


_v = np.zeros((H, 1)); _y = np.arange(H)
_v[:, 0] = np.clip((420 - _y) / 420, 0, 1) * 150 + np.clip((_y - 1050) / 870, 0, 1) * 110
VINETA = Image.fromarray(_v.repeat(W, axis=1).astype('uint8'), 'L')


# ======================================================= voz y sonido
def narrar(texto, voz, i, vel):
    limpio = texto.replace('|', ' ').replace('*', '').replace('×', 'por').replace('…', ',')
    out = TMP / f'voz_{i:02d}.wav'
    subprocess.run([sys.executable, '-m', 'piper', '-m', voz, '--length-scale', str(vel), '--noise-scale', '0.5', '--noise-w-scale', '0.5', '-f', str(out)],
                   input=limpio.encode(), check=True, capture_output=True)
    with wave.open(str(out)) as w:
        sr, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32) / 32768
    idx = np.where(np.abs(x) > .02)[0]
    if len(idx): x = x[max(0, idx[0] - int(.03 * sr)): idx[-1] + int(.06 * sr)]
    return np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)


def sintetizar(eventos, dur, bpm=108):
    """Música (acordes, bajo, arpegio, bombo, hi-hat, palmas) y efectos, todo sintetizado: sin licencias."""
    n = int(dur * SR) + SR
    musica, efectos = np.zeros(n), np.zeros(n)

    def sumar(dst, a0, x):
        if 0 <= a0 < n: dst[a0:a0 + len(x)] += x[:n - a0]
    beat = 60 / bpm
    acordes = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
    for i in range(int(dur / (beat * 4)) + 1):
        seg = np.arange(int(beat * 4 * SR)) / SR
        env = np.minimum(1, seg * 6) * np.exp(-seg * .35)
        ac = acordes[i % 4]
        x = sum(.03 * env * (np.sin(2 * np.pi * f * seg) + .3 * np.sin(4 * np.pi * f * seg)) for f in ac)
        x += .07 * env * np.sin(np.pi * ac[0] * seg)
        s = np.arange(int(beat / 2 * SR)) / SR
        for k in range(8):
            pl = .04 * np.sin(2 * np.pi * ac[k % 3] * 2 * s) * np.exp(-s * 9)
            a0 = int(k * beat / 2 * SR); x[a0:a0 + len(pl)] += pl[:len(x) - a0]
        sumar(musica, int(i * beat * 4 * SR), x)
    for k in range(int(dur / beat)):
        s = np.arange(int(.25 * SR)) / SR
        sumar(musica, int(k * beat * SR), .32 * np.sin(2 * np.pi * (55 + 90 * np.exp(-s * 30)) * s) * np.exp(-s * 14))
        hs = np.arange(int(.05 * SR)) / SR
        sumar(musica, int((k + .5) * beat * SR), .05 * np.random.default_rng(k).standard_normal(len(hs)) * np.exp(-hs * 90))
        if k % 2:
            cs = np.arange(int(.18 * SR)) / SR
            sumar(musica, int(k * beat * SR), .12 * np.random.default_rng(k + 99).standard_normal(len(cs)) * np.exp(-cs * 25))
    rng = np.random.default_rng(1)
    for st, tipo in eventos:
        if tipo == 'whoosh':
            s = np.arange(int(.38 * SR)) / SR
            x = .6 * np.convolve(rng.standard_normal(len(s)), np.ones(9) / 9, 'same') * np.sin(np.pi * s / s[-1]) ** 2
        elif tipo == 'pop':
            s = np.arange(int(.1 * SR)) / SR
            x = .22 * np.sin(2 * np.pi * (700 - 2000 * s) * s) * np.exp(-s * 40)
        elif tipo == 'brillo':
            s = np.arange(int(1.4 * SR)) / SR
            x = sum(.09 * np.sin(2 * np.pi * f * s) * np.exp(-s * 2.5) * (s > j * .07) for j, f in enumerate((1318.5, 1567.98, 2093.0, 2637.0)))
        elif tipo == 'golpe':
            s = np.arange(int(.35 * SR)) / SR
            x = .8 * np.sin(2 * np.pi * (40 + 120 * np.exp(-s * 25)) * s) * np.exp(-s * 9)
        elif tipo == 'lapiz':
            s = np.arange(int(2.0 * SR)) / SR
            ru = rng.standard_normal(len(s)); ru = ru - np.convolve(ru, np.ones(30) / 30, 'same')
            x = .14 * ru * (.6 + .4 * np.sin(2 * np.pi * 5 * s) ** 2)
        elif tipo == 'clic':
            s = np.arange(int(.05 * SR)) / SR
            x = .4 * np.sin(2 * np.pi * 2400 * s) * np.exp(-s * 120)
        else:
            continue
        sumar(efectos, int(st * SR), x)
    return musica[:int(dur * SR)], efectos[:int(dur * SR)]


# ======================================================= render
def main():
    hist = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    voz = sys.argv[sys.argv.index('--voz') + 1] if '--voz' in sys.argv else None
    vel = float(hist.get('velocidad', .9))
    E = Escenas()
    cab = cabecera(hist['titulo'])
    aviso_f = manrope(28)

    gancho = sys.argv[sys.argv.index('--gancho') + 1] if '--gancho' in sys.argv else None
    escenas = ([hist['ganchos'][gancho]] if gancho else []) + hist['escenas']
    nombre = hist['salida'] + (f'_{gancho}' if gancho else '')
    plan, t, voces, eventos = [], .2, [], []
    for i, esc in enumerate(escenas):
        gs = golpes(esc['texto'])
        v = narrar(esc['texto'], voz, i, vel) if voz else None
        dur_voz = len(v) / SR if v is not None else sum(.36 + .29 * len(g) for g in gs)
        ini = t
        pesos = [sum(len(w) + 1 for w, _ in g) for g in gs]
        acum, lista = 0, []
        for g, pz in zip(gs, pesos):
            lista.append((ini + dur_voz * acum / sum(pesos), g)); acum += pz
        if v is not None: voces.append((ini, v))
        fin = ini + max(dur_voz + esc.get('pausa', .22), esc.get('min', 0))
        if esc.get('final'): fin += 2.8
        plan.append((ini, fin, esc, lista))
        fx = esc.get('fx')
        eventos.append((ini - .05, {'flash': 'brillo', 'punch': 'golpe'}.get(fx, 'whoosh')))
        if esc['tipo'] == 'boceto_esc': eventos += [(ini, 'lapiz'), (ini + (fin - ini) * .45, 'brillo')]
        if esc['tipo'] == 'celular' and not esc.get('apagar'): eventos += [(ini + k * .09, 'clic') for k in range(10)]
        if esc['tipo'] == 'kit': eventos += [(ini + d0 + .1, 'golpe') for d0 in (0, .5, 1.0)]
        if esc.get('armar'): eventos += [(ini + .15 * k + .25, 'golpe') for k in range(4)]
        for tg, _ in lista[1:]: eventos.append((tg, 'pop'))
        t = fin
    # el gancho arranca con texto en pantalla desde el fotograma 0 (como la referencia)
    l0 = plan[0][3]
    plan[0] = (0.0, plan[0][1], plan[0][2], [(0.0, l0[0][1])] + l0[1:])
    dur = t
    print(f'duración {dur:.1f} s · {len(plan)} escenas · voz: {"sí" if voz else "no"}')

    musica, efectos = sintetizar(eventos, dur)
    vozmix = np.zeros(len(musica))
    for st, v in voces:
        a0 = int(st * SR); vozmix[a0:a0 + len(v)] += v[:max(0, len(vozmix) - a0)]
    env = np.convolve(np.abs(vozmix), np.ones(4410) / 4410, 'same')
    duck = 1 - .6 * np.clip(env * 12, 0, 1)  # la música baja cuando habla la voz
    mezcla = vozmix + musica * .55 * duck + efectos * .6
    fade = int(1.5 * SR); mezcla[-fade:] *= np.linspace(1, 0, fade)
    mezcla = np.tanh(mezcla * 1.2)
    carpeta = R / 'videos' / 'salida' / nombre
    carpeta.mkdir(parents=True, exist_ok=True)

    def guardar_wav(ruta, x):
        with wave.open(str(ruta), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 30000).astype('<i2').tobytes())
    wav = TMP / 'mezcla.wav'
    guardar_wav(wav, mezcla)
    guardar_wav(carpeta / 'pista_voz.wav', vozmix)
    guardar_wav(carpeta / 'pista_musica.wav', musica * .55)
    guardar_wav(carpeta / 'pista_efectos.wav', efectos * .6)
    # subtítulos SRT y storyboard con tiempos
    def ts(x):
        ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    srt, n_ = [], 1
    for ini, fin, esc, lista in plan:
        for j, (tg, pal) in enumerate(lista):
            fin_g = lista[j + 1][0] if j + 1 < len(lista) else fin
            srt.append(f'{n_}\n{ts(tg)} --> {ts(fin_g)}\n' + ' '.join(w for w, _ in pal) + '\n'); n_ += 1
    (carpeta / 'subtitulos.srt').write_text('\n'.join(srt), encoding='utf-8')
    guion = [{'inicio': round(ini, 2), 'fin': round(fin, 2), 'tipo': esc['tipo'], 'efecto': esc.get('fx', ''),
              'texto': esc['texto'].replace('*', '').replace(' | ', ' ')} for ini, fin, esc, _ in plan]
    (carpeta / 'storyboard.json').write_text(json.dumps({'video': nombre, 'gancho': gancho, 'duracion': round(dur, 2),
        'hipotesis': hist.get('hipotesis', {}), 'escenas': guion}, ensure_ascii=False, indent=1), encoding='utf-8')
    (carpeta / 'guion.txt').write_text('\n'.join(f"[{g['inicio']:5.1f}s] {g['texto']}" for g in guion), encoding='utf-8')
    out = carpeta / f'{nombre}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', str(wav), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    total = int(dur * FPS)
    for fi in range(total):
        tt = fi / FPS
        k = max(i for i, pl in enumerate(plan) if pl[0] <= tt + 1e-6)
        ini, fin, esc, lista = plan[k]
        local = tt - ini
        frame = getattr(E, esc['tipo'])(local, min(1, local / max(fin - ini, .01)), esc)
        if esc.get('fx') == 'whip' and local < .22:
            a = 1 - local / .22
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, -260 * a, 0, 1, 0), resample=Image.BILINEAR).filter(ImageFilter.BoxBlur(int(18 * a) + 1))
        if esc.get('fx') == 'flash' and local < .3:
            # en el gancho (k == 0) el destello es parcial y corto: el fotograma 0 nunca queda en blanco
            tope, dur_f = (.45, .18) if k == 0 else (1, .3)
            if local < dur_f:
                frame = Image.blend(frame, Image.new('RGB', frame.size, 'white'), tope * (1 - local / dur_f))
        frame.paste((0, 0, 0), (0, 0, W, H), VINETA)
        if not esc.get('final'):
            frame.paste(cab, (0, 0), cab)
        actual = [g for g in lista if g[0] <= tt + 1e-6]
        if actual:
            tg, pal = actual[-1]
            e_ = tt - tg
            dibujar_texto(frame, pal, 1.22 - .22 * suave(e_ / .14) if e_ < .14 else 1.0, esc.get('ty', 1260))
        d = ImageDraw.Draw(frame)
        d.text(((W - d.textlength(hist['aviso'], font=aviso_f)) / 2, H - 70), hist['aviso'], font=aviso_f, fill=(235, 235, 235))
        ff.stdin.write(frame.tobytes())
        if fi in (0, 9, 30, 60, 90):  # fotogramas del gancho: 0, 0.3, 1, 2 y 3 s
            frame.resize((270, 480)).save(TMP / f'g_{fi:03d}.png')
        if fi == int(plan[min(1, len(plan) - 1)][0] * FPS) + 12:
            frame.save(carpeta / 'miniatura.jpg', quality=90)
        if fi % 300 == 0: print(f'  {fi}/{total}', flush=True)
    ff.stdin.close(); ff.wait()
    # loudnorm de una pasada no clava el objetivo; se mide y se ajusta a ~-14 LUFS con limitador (pico < -0,5 dBFS)
    medida = subprocess.run(['ffmpeg', '-nostats', '-i', str(out), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    integrada = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', medida)[-1])
    tmp_out = TMP / 'ajuste.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out), '-c:v', 'copy', '-af', f'volume={-14 - integrada:.2f}dB,alimiter=limit=0.89:level=false',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(tmp_out)], check=True)
    tmp_out.replace(out)
    hoja = Image.new('RGB', (270 * 5 + 40, 520), (20, 20, 24))
    dh = ImageDraw.Draw(hoja)
    for j, (fi, et) in enumerate([(0, '0 s'), (9, '0,3 s'), (30, '1 s'), (60, '2 s'), (90, '3 s')]):
        if (TMP / f'g_{fi:03d}.png').exists():
            hoja.paste(Image.open(TMP / f'g_{fi:03d}.png'), (j * 278, 0)); dh.text((j * 278 + 8, 486), et, font=manrope(24), fill='white')
    hoja.save(carpeta / 'gancho_fotogramas.jpg', quality=88)
    print('listo', out)


if __name__ == '__main__':
    main()

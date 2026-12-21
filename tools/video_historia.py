#!/usr/bin/env python3
"""Video vertical de historia CuadroFan (1080×1920, 30 fps), al estilo de los explicativos de TikTok.

Un plano nuevo cada 1 a 2 s, cámara siempre en movimiento, subtítulos palabra por palabra en amarillo
con borde, palabras clave en naranja, efectos de sonido sintetizados y una base musical simple.
La historia se escribe en un JSON (videos/historias/*.json): por escena, la imagen, el movimiento de
cámara [zoom0, zoom1, cx0, cy0, cx1, cy1], el efecto y el texto. "|" separa los golpes de texto y
*palabra* la resalta.

Uso:  python3 tools/video_historia.py videos/historias/pareja_perro.json
Para sincronizar con una voz real: pasar --tiempos tiempos.json (lista de segundos de inicio por golpe).
"""
import json, math, random, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path(__file__).resolve().parent.parent
A = R / 'web_preview' / 'assets'
W, H, FPS = 1080, 1920, 30
AMARILLO, NARANJA, TINTA = (255, 209, 73), (255, 138, 31), (26, 16, 48)
MORADO, CREMA = (91, 43, 209), (255, 247, 234)
SR = 44100


def fuente(tam, peso=900):
    f = ImageFont.truetype(str(R / 'tools' / 'fuentes' / 'Unbounded.ttf'), tam)
    f.set_variation_by_axes([peso])
    return f


def manrope(tam):
    return ImageFont.truetype(str(R / 'fuente_home' / 'fonts' / 'Manrope.ttf'), tam)


# ---------------------------------------------------------------- imágenes fuente
def nitida(im, factor):
    im = im.resize((int(im.width * factor), int(im.height * factor)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))


def fondo_marca(w, h, c1=(43, 22, 88), c2=MORADO):
    y = np.linspace(0, 1, h)[:, None, None]
    g = (np.array(c1) * (1 - y) + np.array(c2) * y).repeat(w, axis=1)
    im = Image.fromarray(g.astype('uint8'), 'RGB')
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(70):  # confeti suave con los colores de marca
        x, yy, s = rnd.randrange(w), rnd.randrange(h), rnd.randrange(6, 16)
        d.ellipse([x, yy, x + s, yy + s], fill=rnd.choice([AMARILLO, NARANJA, (47, 211, 200), (240, 68, 47)]))
    return im.filter(ImageFilter.GaussianBlur(1.2))


def enmarcar(art, ancho):
    borde = int(ancho * .075)
    aw = ancho - 2 * borde
    ah = int(aw * 5 / 4)
    fr = Image.new('RGB', (ancho, ah + 2 * borde), (247, 245, 240))
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 0, fr.width - 1, fr.height - 1], outline=(214, 210, 202), width=3)
    d.rectangle([borde - 4, borde - 4, borde + aw + 3, borde + ah + 3], fill=(222, 218, 210))
    a = art.copy()
    r = aw / ah
    if a.width / a.height > r:
        nw = int(a.height * r); a = a.crop(((a.width - nw) // 2, 0, (a.width + nw) // 2, a.height))
    else:
        nh = int(a.width / r); a = a.crop((0, (a.height - nh) // 2, a.width, (a.height + nh) // 2))
    fr.paste(a.resize((aw, ah), Image.LANCZOS), (borde, borde))
    brillo = Image.new('L', fr.size, 0)
    ImageDraw.Draw(brillo).polygon([(int(fr.width * .58), 0), (fr.width, 0), (fr.width, int(fr.height * .32))], fill=34)
    return Image.composite(Image.new('RGB', fr.size, 'white'), fr, brillo)


def con_sombra(lienzo, pieza, x, y, desenfoque=40, opacidad=140, dx=18, dy=30):
    sh = Image.new('L', lienzo.size, 0)
    ImageDraw.Draw(sh).rectangle([x + dx, y + dy, x + pieza.width + dx, y + pieza.height + dy], fill=opacidad)
    lienzo.paste(Image.new('RGB', lienzo.size, (12, 6, 24)), (0, 0), sh.filter(ImageFilter.GaussianBlur(desenfoque)))
    lienzo.paste(pieza, (x, y))


def fuentes_imagen():
    base = Image.open(R / 'marca' / 'fuente_fundador' / 'antes_despues_pareja_perro.png').convert('RGB')
    foto = nitida(base.crop((0, 0, 765, 700)), 2)           # sin rótulos ni logo
    despues = nitida(base.crop((771, 0, 1536, 700)), 2)
    S = {'foto': foto, 'despues': despues}

    # galería del celular: la foto perdida entre muchas
    gw, gh = int(W * 1.0), int(H * 1.0)
    gal = Image.new('RGB', (gw, gh), (16, 16, 20))
    d = ImageDraw.Draw(gal)
    cols, gap = 4, 8
    t = (gw - gap * (cols + 1)) // cols
    rnd = random.Random(3)
    tiles = [foto.resize((foto.width // 6, foto.height // 6))]
    for n, (x0, y0) in enumerate([(gap + c * (t + gap), 120 + r * (t + gap)) for r in range(9) for c in range(cols)]):
        if n == 17:
            tile = foto.copy(); s = max(t / tile.width, t / tile.height)
            tile = tile.resize((int(tile.width * s), int(tile.height * s)), Image.LANCZOS)
            tile = tile.crop(((tile.width - t) // 2, (tile.height - t) // 2, (tile.width + t) // 2, (tile.height + t) // 2))
            gal.paste(tile, (x0, y0))
        else:
            c = tuple(rnd.randrange(40, 150) for _ in range(3))
            c2 = tuple(min(255, v + rnd.randrange(20, 80)) for v in c)
            tile = Image.new('RGB', (t, t), c)
            ImageDraw.Draw(tile).ellipse([rnd.randrange(-t // 2, t // 2), t // 3, t, t + t // 2], fill=c2)
            gal.paste(tile.filter(ImageFilter.GaussianBlur(10)), (x0, y0))
    S['galeria'] = gal
    S['galeria_foco'] = ((gap + 1 * (t + gap) + t / 2) / gw, (120 + 4 * (t + gap) + t / 2) / gh)

    # comparación lado a lado
    comp = Image.new('RGB', (W, H), CREMA)
    mitad = H // 2
    for i, (im, rot) in enumerate([(foto, 'FOTO REAL'), (despues, 'ILUSTRACIÓN CUADROFAN')]):
        s = max(W / im.width, mitad / im.height)
        p = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        p = p.crop(((p.width - W) // 2, int(p.height * .05), (p.width - W) // 2 + W, int(p.height * .05) + mitad))
        comp.paste(p, (0, i * mitad))
        dd = ImageDraw.Draw(comp)
        f = fuente(40)
        bw = dd.textlength(rot, font=f) + 56
        y = i * mitad + (300 if i == 0 else mitad - 110)
        dd.rounded_rectangle([40, y, 40 + bw, y + 72], 36, fill=CREMA, outline=TINTA, width=5)
        dd.text((68, y + 14), rot, font=f, fill=TINTA)
    ImageDraw.Draw(comp).rectangle([0, mitad - 5, W, mitad + 5], fill=CREMA)
    S['comparar'] = comp

    # el cuadro enmarcado sobre fondo de marca
    marco = fondo_marca(W, H)
    fr = enmarcar(despues, 860)
    con_sombra(marco, fr, (W - fr.width) // 2, 330)
    S['marco'] = marco

    # kit: cuadro + hoja para colorear + stickers (de ejemplo: otro diseño de mascotas)
    kit = fondo_marca(W, H, (255, 236, 196), (255, 209, 120))
    hoja = Image.open(A / 'images-kit-art-globo-golden-colorear.webp').convert('RGB').resize((520, 520), Image.LANCZOS)
    papel = Image.new('RGB', (580, 740), (252, 251, 246)); papel.paste(hoja, (30, 60))
    stk = Image.open(A / 'images-kit-art-globo-golden-stickers.webp').convert('RGB').resize((470, 470), Image.LANCZOS)
    papel2 = Image.new('RGB', (520, 640), (250, 249, 244)); papel2.paste(stk, (25, 60))
    papel = papel.resize((440, 562), Image.LANCZOS); papel2 = papel2.resize((420, 517), Image.LANCZOS)
    con_sombra(kit, papel, 20, 330, 30, 90)
    con_sombra(kit, papel2, W - 440, 860, 30, 90)
    fr2 = enmarcar(despues, 520)
    con_sombra(kit, fr2, (W - fr2.width) // 2, 470, 40, 150)
    dk = ImageDraw.Draw(kit)
    nota = 'Hoja y stickers de ejemplo (otro diseño)'
    dk.text(((W - dk.textlength(nota, font=manrope(30))) // 2, 1700), nota, font=manrope(30), fill=TINTA)
    S['kit'] = kit

    # ambiente: el cuadro en una sala real
    sala = Image.open(A / 'images-rooms-sala.webp').convert('RGB')
    s = sala.width
    fw = int(.215 * s)
    fr3 = enmarcar(despues, fw)
    x, y = int(.50 * s - fw / 2), int(.556 * s - fr3.height)
    con_sombra(sala, fr3, x, y, int(fw * .05), 120, int(fw * .06), int(fr3.height * .04))
    S['sala'] = nitida(sala, 1.9)

    # cierre
    fin = fondo_marca(W, H)
    logo = Image.open(A / 'images-cuadrofan-logo-disc.webp').convert('RGBA').resize((420, 420), Image.LANCZOS)
    fin.paste(logo, ((W - 420) // 2, 330), logo)
    df = ImageDraw.Draw(fin)
    for txt, f, col, y in [('HISTORIAS QUE SÍ', fuente(70), CREMA, 820), ('PUEDES ENMARCAR.', fuente(70), AMARILLO, 905),
                           ('Cuadro 20 × 25 + hoja para colorear + stickers', manrope(36), CREMA, 1530),
                           ('Desde $79.000 COP · envío aparte', manrope(36), CREMA, 1580)]:
        df.text(((W - df.textlength(txt, font=f)) // 2, y), txt, font=f, fill=col, stroke_width=0)
    bw, by = 640, 1660
    df.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + 110], 55, fill=(37, 211, 102))
    t = 'Escríbenos por WhatsApp'
    df.text(((W - df.textlength(t, font=fuente(40, 700))) // 2, by + 30), t, font=fuente(40, 700), fill=(11, 36, 20))
    S['final'] = fin
    return S


# ---------------------------------------------------------------- cámara y texto
def suave(t):
    return t * t * (3 - 2 * t)


def camara(im, z, cx, cy, extra=(0, 0)):
    s = max(W / im.width, H / im.height) * z
    vw, vh = W / s, H / s
    x0 = min(max(cx * im.width - vw / 2, 0), im.width - vw) + extra[0] / s
    y0 = min(max(cy * im.height - vh / 2, 0), im.height - vh) + extra[1] / s
    return im.transform((W, H), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), resample=Image.BILINEAR)


def golpes(texto):
    out = []
    for g in texto.split('|'):
        pal = []
        for w in g.split():
            pal.append((w.strip('*').upper(), w.startswith('*') or w.endswith('*')))
        out.append(pal)
    return out


_FT = fuente(86)


def dibujar_texto(frame, pal, escala, y_centro=1260):
    if escala <= 0:
        return
    f = _FT if abs(escala - 1) < .01 else fuente(max(10, int(86 * escala)))
    d = ImageDraw.Draw(frame)
    esp = d.textlength(' ', font=f)
    lineas, cur, ancho = [], [], 0
    for w, enf in pal:  # envolver a 2 líneas si no cabe
        lw = d.textlength(w, font=f)
        if cur and ancho + esp + lw > 960:
            lineas.append((cur, ancho)); cur, ancho = [], 0
        ancho += (esp if cur else 0) + lw; cur.append((w, enf, lw))
    lineas.append((cur, ancho))
    alto = int(f.size * 1.18)
    y = y_centro - alto * len(lineas) // 2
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
    f2 = fuente(34)
    t = 'CUADROFAN'
    tw = d.textlength(t, font=f2)
    d.rounded_rectangle([(W - tw) / 2 - 26, 160, (W + tw) / 2 + 26, 214], 14, fill=AMARILLO, outline=TINTA, width=5)
    d.text(((W - tw) / 2, 168), t, font=f2, fill=TINTA)
    return capa


# ---------------------------------------------------------------- sonido (todo sintetizado, sin licencias)
def audio(eventos, dur, bpm=104):
    n = int(dur * SR) + SR
    mix = np.zeros(n)
    t = np.arange(n) / SR
    beat = 60 / bpm
    # base: bajo + acordes suaves + bombo y hi-hat
    acordes = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
    for i in range(int(dur / (beat * 4)) + 1):
        a0 = int(i * beat * 4 * SR)
        seg = np.arange(int(beat * 4 * SR)) / SR
        env = np.minimum(1, seg * 6) * np.exp(-seg * .35)
        for fr in acordes[i % 4]:
            tono = .028 * env * (np.sin(2 * np.pi * fr * seg) + .3 * np.sin(4 * np.pi * fr * seg))
            mix[a0:a0 + len(seg)] += tono[:max(0, min(len(seg), n - a0))]
        b = acordes[i % 4][0] / 2
        mix[a0:a0 + len(seg)] += (.05 * env * np.sin(2 * np.pi * b * seg))[:max(0, min(len(seg), n - a0))]
    for k in range(int(dur / beat)):
        a0 = int(k * beat * SR)
        s = np.arange(int(.25 * SR)) / SR
        bombo = .22 * np.sin(2 * np.pi * (55 + 90 * np.exp(-s * 30)) * s) * np.exp(-s * 14)
        mix[a0:a0 + len(s)] += bombo[:max(0, min(len(s), n - a0))]
        h0 = int((k + .5) * beat * SR)
        hs = np.arange(int(.05 * SR)) / SR
        hat = .035 * np.random.default_rng(k).standard_normal(len(hs)) * np.exp(-hs * 90)
        mix[h0:h0 + len(hs)] += hat[:max(0, min(len(hs), n - h0))]
    rng = np.random.default_rng(1)
    for seg_t, tipo in eventos:
        a0 = int(seg_t * SR)
        if tipo == 'whoosh':
            s = np.arange(int(.38 * SR)) / SR
            ruido = rng.standard_normal(len(s))
            ruido = np.convolve(ruido, np.ones(9) / 9, 'same')
            env = np.sin(np.pi * s / s[-1]) ** 2
            x = .30 * ruido * env * np.sin(2 * np.pi * (300 + 1800 * s / s[-1]) * s) ** 2
        elif tipo == 'pop':
            s = np.arange(int(.12 * SR)) / SR
            x = .25 * np.sin(2 * np.pi * (900 - 2500 * s) * s) * np.exp(-s * 40)
        elif tipo == 'brillo':
            s = np.arange(int(1.2 * SR)) / SR
            x = sum(.06 * np.sin(2 * np.pi * f * s) * np.exp(-s * 3) for f in (1318.5, 1567.98, 2093.0, 2637.0))
        elif tipo == 'golpe':
            s = np.arange(int(.35 * SR)) / SR
            x = .5 * np.sin(2 * np.pi * (40 + 120 * np.exp(-s * 25)) * s) * np.exp(-s * 9)
        else:
            continue
        mix[a0:a0 + len(x)] += x[:max(0, min(len(x), n - a0))]
    mix = mix[:int(dur * SR)]
    fade = int(1.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.4) * .85
    return (mix * 32767).astype('<i2')


# ---------------------------------------------------------------- render
def main():
    hist = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    tiempos = None
    if '--tiempos' in sys.argv:
        tiempos = json.loads(Path(sys.argv[sys.argv.index('--tiempos') + 1]).read_text())
    S = fuentes_imagen()
    cab = cabecera(hist['titulo'])
    aviso_f = manrope(28)

    # línea de tiempo: cada golpe dura según sus palabras (≈ 2,6 palabras por segundo) o según la voz
    plan, t, gi = [], 0.0, 0
    for esc in hist['escenas']:
        gs = golpes(esc['texto'])
        ini = t
        lista = []
        for g in gs:
            d = .36 + .29 * len(g)
            if tiempos and gi + 1 < len(tiempos):
                d = tiempos[gi + 1] - tiempos[gi]
            lista.append((t, g)); t += d; gi += 1
        if esc.get('final'):
            t += 3.2
        plan.append((ini, t, esc, lista))
    dur = t
    print(f'duración {dur:.1f} s, {len(plan)} escenas, {gi} golpes de texto')

    eventos = []
    for ini, fin, esc, lista in plan:
        fx = esc.get('fx')
        eventos.append((ini, {'flash': 'brillo', 'drop': 'golpe', 'punch': 'golpe'}.get(fx, 'whoosh')))
        for tg, _ in lista[1:]:
            eventos.append((tg, 'pop'))
    wav = Path(tempfile.gettempdir()) / 'cf_audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio(eventos, dur).tobytes())

    out = R / 'videos' / 'salida' / hist['salida']
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', str(wav), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    total = int(dur * FPS)
    for fi in range(total):
        tt = fi / FPS
        k = max(i for i, p in enumerate(plan) if p[0] <= tt + 1e-6)
        ini, fin, esc, lista = plan[k]
        p = suave(min(1, (tt - ini) / max(fin - ini, .01)))
        z0, z1, x0, y0, x1, y1 = esc['mov']
        img = S[esc['img']]
        if esc['img'] == 'galeria' and z0 > z1:  # empezar sobre la foto y alejarse
            fx_, fy_ = S['galeria_foco']
            x0, y0 = fx_, fy_
        z, cx, cy = z0 + (z1 - z0) * p, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
        local = tt - ini
        extra = (0, 0)
        fx = esc.get('fx')
        if fx == 'shake' and local < .45:
            a = 22 * (1 - local / .45)
            extra = (a * math.sin(local * 90), a * math.cos(local * 70))
        if fx == 'punch' and local < .25:
            z *= 1 + .18 * (1 - local / .25)
        if fx == 'drop' and local < .5:
            z *= 1 + .45 * (1 - suave(local / .5)) ** 2
        frame = camara(img, z, cx, cy, extra)
        if fx == 'whip' and local < .22:  # barrido con desenfoque de movimiento
            a = 1 - local / .22
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, -260 * a, 0, 1, 0), resample=Image.BILINEAR).filter(ImageFilter.BoxBlur(int(18 * a) + 1))
        if fx == 'flash' and local < .35:
            frame = Image.blend(frame, Image.new('RGB', frame.size, 'white'), 1 - local / .35)
        # oscurecer arriba y abajo para que se lea el texto
        frame.paste((0, 0, 0), (0, 0, W, H), VIÑETA)
        if not esc.get('final'):
            frame.paste(cab, (0, 0), cab)
        # golpe de texto actual con "pop"
        actual = [g for g in lista if g[0] <= tt + 1e-6]
        if actual:
            tg, pal = actual[-1]
            e = tt - tg
            esc_t = 1.22 - .22 * suave(min(1, e / .14)) if e < .14 else 1.0
            dibujar_texto(frame, pal, esc_t, esc.get('ty', 1250 if esc.get('final') else 1260))
        d = ImageDraw.Draw(frame)
        d.text(((W - d.textlength(hist['aviso'], font=aviso_f)) / 2, H - 70), hist['aviso'], font=aviso_f, fill=(235, 235, 235))
        ff.stdin.write(frame.tobytes())
        if fi % 300 == 0:
            print(f'  {fi}/{total}', flush=True)
    ff.stdin.close(); ff.wait()
    print('listo', out)


_v = np.zeros((H, 1), dtype=float)
_y = np.arange(H)
_v[:, 0] = np.clip((420 - _y) / 420, 0, 1) * 150 + np.clip((_y - 1050) / 870, 0, 1) * 120
VIÑETA = Image.fromarray(_v.repeat(W, axis=1).astype('uint8'), 'L')

if __name__ == '__main__':
    main()

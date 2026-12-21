"""Animación de títeres 2D estilo "cutout" (personajes vectoriales por piezas), programada.

Qué hace, al estilo de los explicativos animados de TikTok:
- Personajes dibujados en vectores (Skia) con piezas articuladas: cabeza, cejas, ojos con parpadeo y mirada,
  boca sincronizada con la voz (Rhubarb Lip Sync, modo fonético, 9 formas de boca), brazos con codo,
  respiración y rebote. Perro con cola, orejas, lengua y saltos.
- Escenario por capas (pared, ventana con nubes, sofá, lámpara), cámara con planos, cortes y empujes.
- Subtítulos de 2–3 palabras, música y efectos sintetizados (sin licencias de terceros).

Uso:  python3 tools/titere.py videos/historias/titere_lucas.json --voz <modelo_piper.onnx> --rhubarb <ruta_binario>
      Con --locucion <carpeta> usa voz grabada por una persona: linea_01.wav, linea_02.wav… (una por línea del guion).
"""
import json, math, subprocess, sys, wave
from pathlib import Path

import numpy as np
import skia
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import video_historia as vh  # subtítulos, voz Piper, música y efectos

W, H, FPS, SR = vh.W, vh.H, vh.FPS, vh.SR
R = vh.R
INK = skia.Color(43, 29, 22)


# ------------------------------------------------------------------ utilidades de dibujo
def P(col, a=255):
    return skia.Paint(AntiAlias=True, Color=skia.Color(*col, a))


def S(w, col=None):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      Color=INK if col is None else skia.Color(*col),
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def oval(c, cx, cy, rx, ry, col, w=7):
    r = skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)
    c.drawOval(r, P(col))
    if w: c.drawOval(r, S(w))


def rrect(c, x0, y0, x1, y1, rad, col, w=7):
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    c.drawRoundRect(r, rad, rad, P(col))
    if w: c.drawRoundRect(r, rad, rad, S(w))


def poly(c, pts, col, w=7, cerrar=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if cerrar: p.close()
    if col: c.drawPath(p, P(col))
    if w: c.drawPath(p, S(w))


def extremidad(c, pts, grosor, col, w=7):
    """Brazo/pierna: polilínea gruesa con borde de tinta, puntas redondas (look cutout)."""
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, S(grosor + 2 * w))
    c.drawPath(p, S(grosor, col))


def corazon(c, x, y, s, col=(240, 68, 47)):
    p = skia.Path()
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 40)):
        q = (x + s * .5 * math.sin(a) ** 3, y - s * .5 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
        p.moveTo(*q) if i == 0 else p.lineTo(*q)
    p.close(); c.drawPath(p, P(col)); c.drawPath(p, S(max(3, s / 12)))


def suave(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def kf(t, claves):
    """Interpolación suave entre claves [(t, valor o tupla)]."""
    if t <= claves[0][0]: return claves[0][1]
    for (t0, v0), (t1, v1) in zip(claves, claves[1:]):
        if t <= t1:
            u = suave((t - t0) / (t1 - t0)) if t1 > t0 else 1
            return tuple(a + (b - a) * u for a, b in zip(v0, v1)) if isinstance(v0, tuple) else v0 + (v1 - v0) * u
    return claves[-1][1]


# ------------------------------------------------------------------ bocas (formas de Rhubarb)
def boca(c, forma, x, y, ancho=1.0):
    k = ancho
    oscuro, diente, lengua = (92, 26, 30), (255, 255, 255), (232, 98, 104)
    if forma in ('X', 'A'):  # reposo (sonrisa leve) / labios cerrados M-B-P
        p = skia.Path(); p.moveTo(x - 30 * k, y - 2); p.quadTo(x, y + (12 if forma == 'X' else 3), x + 30 * k, y - 2)
        c.drawPath(p, S(7)); return
    if forma == 'B':
        rrect(c, x - 30 * k, y - 9, x + 30 * k, y + 9, 8, oscuro, 6)
        c.drawRect(skia.Rect.MakeLTRB(x - 24 * k, y - 6, x + 24 * k, y - 1), P(diente)); return
    if forma == 'G':  # F-V: dientes sobre el labio
        rrect(c, x - 28 * k, y - 8, x + 28 * k, y + 10, 6, oscuro, 6)
        c.drawRect(skia.Rect.MakeLTRB(x - 22 * k, y - 5, x + 22 * k, y + 3), P(diente)); return
    dims = {'C': (34, 20), 'D': (38, 32), 'E': (24, 22), 'F': (14, 14), 'H': (32, 22)}[forma]
    rx, ry = dims[0] * k, dims[1]
    r = skia.Rect.MakeLTRB(x - rx, y - ry * .6, x + rx, y + ry * 1.2)
    c.drawOval(r, P(oscuro))
    c.save(); pth = skia.Path(); pth.addOval(r); c.clipPath(pth, doAntiAlias=True)
    if forma in ('C', 'D', 'H'):
        c.drawRect(skia.Rect.MakeLTRB(x - rx, y - ry * .6, x + rx, y - ry * .6 + 9), P(diente))
    if forma in ('D', 'H'):
        oval(c, x, y + ry * (1.0 if forma == 'D' else .2), rx * .7, ry * .55, lengua, 0)
    c.restore(); c.drawOval(r, S(6))


# ------------------------------------------------------------------ personajes
PIEL, PELO, CAMISA, PANTALON = (214, 150, 104), (38, 26, 20), (112, 128, 72), (52, 74, 120)


def brazo(c, hombro, lado, a1, a2, manga, largo=(125, 118), grosor=44, telefono=False):
    """a1: ángulo del brazo desde 'colgando' (+ hacia afuera); a2: ángulo del codo relativo."""
    sx, sy = hombro
    r1, r2 = math.radians(a1), math.radians(a1 + a2)
    codo = (sx + lado * largo[0] * math.sin(r1), sy + largo[0] * math.cos(r1))
    mano = (codo[0] + lado * largo[1] * math.sin(r2), codo[1] + largo[1] * math.cos(r2))
    extremidad(c, [hombro, codo, mano], grosor, PIEL)
    extremidad(c, [hombro, ((hombro[0] + codo[0]) / 2, (hombro[1] + codo[1]) / 2)], grosor + 10, manga)
    if telefono:
        c.save(); c.translate(*mano); c.rotate(-8 * lado)
        rrect(c, -34, -88, 34, 28, 12, (30, 30, 40), 6)
        rrect(c, -26, -78, 26, 14, 6, (130, 210, 255), 0)
        for j in range(3): c.drawRect(skia.Rect.MakeXYWH(-20, -70 + j * 28, 40, 18), P((255, 255, 255), 150))
        c.restore()
    oval(c, mano[0], mano[1], 27, 27, PIEL)
    return mano


def hombre(c, t, est):
    """Personaje 1 (ficticio): joven de pelo rizado. Origen = cadera, sentado."""
    c.save(); c.translate(*est['pos']); c.translate(0, est.get('salto', 0))
    resp = 1 + .012 * math.sin(t * 2.6)
    # piernas sentadas (de frente): muslos cortos, canillas hacia el piso
    for lado in (-1, 1):
        extremidad(c, [(lado * 50, -10), (lado * 62, 70), (lado * 66, 200)], 60, PANTALON)
        oval(c, lado * 74, 214, 46, 22, (245, 245, 240))
    c.save(); c.scale(1, resp)
    # cuello y torso
    rrect(c, -28, -372, 28, -300, 10, PIEL)
    p = skia.Path(); p.moveTo(-122, -300); p.quadTo(0, -330, 122, -300); p.lineTo(98, 10); p.quadTo(0, 24, -98, 10); p.close()
    c.drawPath(p, P(CAMISA)); c.drawPath(p, S(7))
    pc = skia.Path(); pc.moveTo(-34, -318); pc.quadTo(0, -280, 34, -318); c.drawPath(pc, S(6))
    c.restore()
    # cabeza (rota sobre el cuello)
    c.save(); c.translate(0, -350 * resp); c.rotate(est.get('cabeza', 0)); c.translate(0, -112)
    for ang in range(-150, 151, 30):  # pelo rizado de atrás
        a = math.radians(ang - 90)
        oval(c, 118 * math.cos(a), -38 + 108 * math.sin(a), 46, 46, PELO)
    oval(c, 0, -38, 118, 104, PELO, 0)
    oval(c, -118, 6, 20, 26, PIEL); oval(c, 118, 6, 20, 26, PIEL)  # orejas
    pc = skia.Path(); pc.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-112, -96, 112, 140), 100, 110))
    c.drawPath(pc, P(PIEL)); c.drawPath(pc, S(7))
    for i, x in enumerate(range(-96, 97, 38)):  # flequillo
        oval(c, x, -92 + 10 * (i % 2), 34, 30, PELO, 0)
    pf = skia.Path(); pf.moveTo(-112, -60); pf.quadTo(0, -40, 112, -60); c.drawPath(pf, S(0, PELO))
    # ojos
    mx, my = est.get('mirada', (0, 0))
    cerrado = est.get('parpado', 0)
    for lado in (-1, 1):
        ex, ey = lado * 46, -6
        r = skia.Rect.MakeLTRB(ex - 30, ey - 36 * est.get('ojo', 1), ex + 30, ey + 36 * est.get('ojo', 1))
        c.drawOval(r, P((255, 255, 255)))
        c.save(); pe = skia.Path(); pe.addOval(r); c.clipPath(pe, doAntiAlias=True)
        oval(c, ex + mx * 13, ey + my * 14, 11 * est.get('pupila', 1), 11 * est.get('pupila', 1), (25, 18, 14), 0)
        if cerrado > 0:
            c.drawRect(skia.Rect.MakeLTRB(ex - 32, ey - 40, ex + 32, ey - 40 + 80 * cerrado), P(PIEL))
            c.drawLine(ex - 30, ey - 40 + 80 * cerrado, ex + 30, ey - 40 + 80 * cerrado, S(6))
        c.restore(); c.drawOval(r, S(6))
        # cejas
        ce, inc = est.get('ceja', 0), est.get('ceja_inc', 0)
        c.save(); c.translate(ex, ey - 54 - ce); c.rotate(-lado * inc)
        c.drawLine(-26, 0, 26, -4 * lado * 0, S(13, PELO)); c.restore()
    # nariz y boca
    pn = skia.Path(); pn.moveTo(-6, 30); pn.quadTo(14, 54, -8, 60); c.drawPath(pn, S(6))
    c.save(); c.translate(0, 94); c.scale(1.35, 1.35); boca(c, est.get('boca', 'X'), 0, 0); c.restore()
    c.restore()
    # brazos (al frente)
    brazo(c, (-118, -296 * resp), -1, *est['brazo_izq'], CAMISA, telefono=est.get('telefono', False))
    brazo(c, (118, -296 * resp), 1, *est['brazo_der'], CAMISA)
    c.restore()


DORADO, DORADO_OSC, CREMA_P, PANUELO = (231, 168, 78), (196, 128, 52), (246, 214, 160), (206, 42, 44)


def perro(c, t, est):
    """Personaje 2 (ficticio): golden con pañoleta roja. Origen = donde se sienta."""
    c.save(); c.translate(*est['pos']); c.translate(0, est.get('salto', 0))
    # cola
    c.save(); c.translate(70, -50); c.rotate(-40 + est.get('cola', 0))
    extremidad(c, [(0, 0), (40, -50), (60, -110)], 30, DORADO); c.restore()
    # cuerpo
    oval(c, 0, -95, 90, 108, DORADO)
    oval(c, 0, -70, 52, 70, CREMA_P, 0)
    for lado in (-1, 1):
        rrect(c, lado * 38 - 22, -80, lado * 38 + 22, 6, 18, DORADO)
        oval(c, lado * 38, 6, 28, 16, CREMA_P)
    # pañoleta
    poly(c, [(-72, -178), (72, -178), (0, -112)], PANUELO, 6)
    # cabeza
    c.save(); c.translate(0, -238); c.rotate(est.get('cabeza', 0))
    for lado in (-1, 1):  # orejas
        c.save(); c.translate(lado * 70, -30); c.rotate(lado * (12 + est.get('orejas', 0)))
        oval(c, 0, 40, 30, 56, DORADO_OSC); c.restore()
    oval(c, 0, 0, 92, 84, DORADO)
    oval(c, 0, 40, 54, 38, CREMA_P)
    mx, my = est.get('mirada', (0, 0)); cerrado = est.get('parpado', 0)
    for lado in (-1, 1):
        ex, ey = lado * 36, -20
        r = skia.Rect.MakeLTRB(ex - 20, ey - 24, ex + 20, ey + 24)
        c.drawOval(r, P((255, 255, 255)))
        c.save(); pe = skia.Path(); pe.addOval(r); c.clipPath(pe, doAntiAlias=True)
        oval(c, ex + mx * 8, ey + my * 9, 10, 10, (25, 18, 14), 0)
        if cerrado > 0: c.drawRect(skia.Rect.MakeLTRB(ex - 22, ey - 26, ex + 22, ey - 26 + 52 * cerrado), P(DORADO))
        c.restore(); c.drawOval(r, S(5))
    oval(c, 0, 22, 20, 14, (30, 22, 20), 0)
    pm = skia.Path(); pm.moveTo(-26, 52); pm.quadTo(-12, 64, 0, 50); pm.quadTo(12, 64, 26, 52); c.drawPath(pm, S(5))
    if est.get('lengua', 0) > 0:
        L = est['lengua']
        rrect(c, -15, 54, 15, 54 + 46 * L, 14, (238, 110, 120), 5)
    c.restore(); c.restore()


# ------------------------------------------------------------------ escenario
def sala(c, t, cuadro_img=None, cuadro=None):
    c.drawRect(skia.Rect.MakeLTRB(-400, -600, 2200, 1360), P((246, 200, 118)))
    for x in range(-400, 2200, 120): c.drawRect(skia.Rect.MakeLTRB(x, -600, x + 54, 1360), P((250, 210, 138)))
    c.drawRect(skia.Rect.MakeLTRB(-400, 1350, 2200, 2600), P((190, 122, 74)))
    for y in range(1420, 2600, 90): c.drawLine(-400, y, 2200, y, S(4, (160, 98, 56)))
    rrect(c, -400, 1330, 2200, 1362, 0, (255, 250, 240), 6)
    # ventana con nubes que pasan
    rrect(c, 40, 240, 360, 640, 12, (255, 255, 250), 9)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(60, 260, 340, 620))
    c.drawRect(skia.Rect.MakeLTRB(60, 260, 340, 620), P((126, 204, 244)))
    for k, (y, s) in enumerate([(330, 1), (460, .7), (560, .85)]):
        x = (t * 18 * (1 + k * .4) + k * 140) % 460 - 60
        for dx, rr in ((0, 34), (34, 44), (72, 32)): oval(c, x + dx, y, rr * s * 1.3, rr * s, (255, 255, 255), 0)
    c.restore()
    c.drawLine(200, 260, 200, 620, S(10, (255, 255, 250))); c.drawLine(60, 440, 340, 440, S(10, (255, 255, 250)))
    c.drawRoundRect(skia.Rect.MakeLTRB(40, 240, 360, 640), 12, 12, S(9))
    # lámpara y planta
    c.drawLine(1330, 700, 1330, 1350, S(10)); poly(c, [(1250, 700), (1410, 700), (1370, 590), (1290, 590)], (255, 234, 170))
    rrect(c, -120, 1180, 20, 1350, 18, (210, 96, 60))
    for k in range(5):
        c.save(); c.translate(-50, 1185); c.rotate(-60 + k * 30 + 3 * math.sin(t * 1.5 + k)); oval(c, 0, -90, 26, 90, (70, 160, 90), 6); c.restore()
    # puntilla y cuadro
    oval(c, 900, 300, 9, 9, (120, 120, 120), 4)
    if cuadro_img is not None and cuadro is not None:
        cy, ang = cuadro
        w_, h_ = cuadro_img.width(), cuadro_img.height()
        c.save(); c.translate(900, cy); c.rotate(ang)
        sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 90), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        c.drawRect(skia.Rect.MakeXYWH(-w_ / 2 + 14, 18, w_, h_), sh)
        c.drawLine(-60, 0, 0, -0, S(4)); c.drawLine(0, 0, 60, 0, S(4))
        c.drawImageRect(cuadro_img, skia.Rect.MakeXYWH(-w_ / 2, 6, w_, h_), skia.SamplingOptions(skia.FilterMode.kLinear))
        c.drawRect(skia.Rect.MakeXYWH(-w_ / 2, 6, w_, h_), S(6))
        c.restore()
    # sofá (respaldo)
    rrect(c, 140, 790, 1120, 1090, 60, (106, 66, 214))
    for x0 in (170, 640): rrect(c, x0, 820, x0 + 450, 1080, 40, (122, 86, 226), 6)


def sofa_frente(c):
    rrect(c, 150, 1060, 1110, 1220, 30, (128, 94, 232))
    rrect(c, 90, 930, 200, 1270, 40, (106, 66, 214)); rrect(c, 1060, 930, 1170, 1270, 40, (106, 66, 214))
    for x in (180, 1080): rrect(c, x - 14, 1268, x + 14, 1320, 6, (60, 40, 30))


def leer_locucion(ruta):
    """Voz grabada por una persona (celular → WAV). Se recortan silencios y se lleva a 44,1 kHz mono."""
    tmp = vh.TMP / f'loc_{ruta.stem}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ruta), '-ac', '1', '-ar', str(SR),
                    '-af', 'highpass=f=80,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                    str(tmp)], check=True)
    with wave.open(str(tmp)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float32) / 32768


def golpes(texto):
    return [[(w.replace('*', '').upper(), '*' in w) for w in g.split()] for g in texto.split('|')]


# ------------------------------------------------------------------ guion → tiempos
def main():
    hist = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    voz, rhubarb, locucion = arg('--voz'), arg('--rhubarb'), arg('--locucion')
    lineas = hist['lineas']
    nombre = hist['salida']
    carpeta = R / 'videos' / 'salida' / nombre; carpeta.mkdir(parents=True, exist_ok=True)
    # voz: TTS por línea (o locución grabada con tiempos del JSON)
    t, tramos, voces = .25, [], []
    for i, ln in enumerate(lineas):
        t += ln.get('antes', 0)
        v = leer_locucion(Path(locucion) / f'linea_{i + 1:02d}.wav') if locucion else vh.narrar(ln['texto'], voz, i, hist.get('velocidad', 1.0))
        tramos.append((t, t + len(v) / SR)); voces.append((t, v))
        t += len(v) / SR + ln.get('despues', .16)
    dur = t + hist.get('cola', 2.6)
    vozmix = np.zeros(int(dur * SR) + SR)
    for st, v in voces: a0 = int(st * SR); vozmix[a0:a0 + len(v)] += v
    def guardar_wav(ruta, x):
        with wave.open(str(ruta), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 30000).astype('<i2').tobytes())
    guardar_wav(carpeta / 'pista_voz.wav', vozmix)
    # sincronía de labios con Rhubarb (reconocedor fonético: sirve para español)
    cues_json = vh.TMP / 'boca.json'
    subprocess.run([rhubarb, '-r', 'phonetic', '-f', 'json', '-o', str(cues_json), str(carpeta / 'pista_voz.wav')], check=True, capture_output=True)
    cues = [(q['start'], q['end'], q['value']) for q in json.loads(cues_json.read_text())['mouthCues']]
    def forma_boca(tt):
        for a, b, v in cues:
            if a <= tt < b: return v
        return 'X'
    env = np.convolve(np.abs(vozmix), np.ones(2205) / 2205, 'same'); env /= env.max() + 1e-9

    # tiempos clave
    L = tramos
    t_corte2, t_corte3 = L[1][0] - .08, L[2][0] - .08
    t_cae = L[2][1] - .35           # el cuadro aterriza con "esto"
    t_cerca, t_celebra = L[3][0] - .06, (L[3][0] + L[3][1]) / 2
    t_final = L[4][0] - .1
    # subtítulos
    subt = []
    for (a, b), ln in zip(L, lineas):
        gs = golpes(ln['texto']); pesos = [sum(len(w) + 1 for w, _ in g) for g in gs]; acc = 0
        for g, pz in zip(gs, pesos):
            subt.append((a + (b - a) * acc / sum(pesos), g)); acc += pz
    subt[0] = (0.0, subt[0][1])
    eventos = [(t_corte2 - .05, 'whoosh'), (t_corte3 - .05, 'whoosh'), (t_cae - .45, 'whoosh'), (t_cae, 'golpe'), (t_cae + .1, 'brillo'),
               (t_cerca - .05, 'whoosh'), (t_celebra - .05, 'whoosh'), (t_final - .05, 'brillo')] + [(s, 'pop') for s, _ in subt[1:]]
    musica, efectos = vh.sintetizar(eventos, dur)
    n = min(len(musica), len(vozmix)); musica, efectos, vm = musica[:n], efectos[:n], vozmix[:n]
    envm = np.convolve(np.abs(vm), np.ones(4410) / 4410, 'same')
    mezcla = np.tanh((vm + musica * .5 * (1 - .6 * np.clip(envm * 12, 0, 1)) + efectos * .6) * 1.2)
    fade = int(1.2 * SR); mezcla[-fade:] *= np.linspace(1, 0, fade)
    guardar_wav(vh.TMP / 'mezcla.wav', mezcla)
    guardar_wav(carpeta / 'pista_musica.wav', musica * .5); guardar_wav(carpeta / 'pista_efectos.wav', efectos * .6)
    ts = lambda x: f'{int(x // 3600):02d}:{int(x // 60 % 60):02d}:{int(x % 60):02d},{int(round(x * 1000)) % 1000:03d}'
    (carpeta / 'subtitulos.srt').write_text('\n'.join(
        f'{i + 1}\n{ts(s)} --> {ts(subt[i + 1][0] if i + 1 < len(subt) else dur)}\n' + ' '.join(w for w, _ in g) + '\n' for i, (s, g) in enumerate(subt)), encoding='utf-8')
    (carpeta / 'guion.txt').write_text('\n'.join(f'[{a:5.1f}s] {ln["texto"].replace("|", "").replace("*", "")}' for (a, _), ln in zip(L, lineas)), encoding='utf-8')
    (carpeta / 'boca_rhubarb.json').write_text(json.dumps(cues), encoding='utf-8')

    # cuadro real (ilustración del catálogo) enmarcado
    art = Image.open(R / 'web_preview' / 'assets' / hist['arte']).convert('RGB')
    fr, _ = vh.enmarcar(art, 270)
    cuadro_img = skia.Image.fromarray(np.array(fr.convert('RGBA')), colorType=skia.kRGBA_8888_ColorType)
    cab = vh.cabecera(hist['cabecera'])
    logo = Image.open(R / 'web_preview' / 'assets' / 'images-cuadrofan-logo-disc.webp').convert('RGBA').resize((340, 340))
    aviso_f = vh.manrope(26)

    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', str(vh.TMP / 'mezcla.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(carpeta / f'{nombre}.mp4')], stdin=subprocess.PIPE)
    superficie = skia.Surface(W, H)
    total = int(dur * FPS)
    for fi in range(total):
        tt = fi / FPS
        e = env[min(len(env) - 1, int(tt * SR))]
        hablando = any(a - .05 <= tt <= b + .05 for a, b in L)
        if tt >= t_final:
            img = final_card(tt - t_final, logo, hist)
        else:
            # ---- estados de personajes
            parp_h = 1 - abs(((tt + .4) % 3.1) - .07) / .07 if ((tt + .4) % 3.1) < .14 else 0
            parp_p = 1 - abs(((tt + 1.7) % 2.6) - .07) / .07 if ((tt + 1.7) % 2.6) < .14 else 0
            u_cae = (tt - (t_cae - .45)) / .45
            aterrizo = tt >= t_cae
            post = tt - t_cae
            rebote_h = -60 * math.exp(-5 * post) * abs(math.sin(post * 11)) if aterrizo else 0
            gesto = math.sin(tt * 5.3) * 8 * e
            if tt < t_corte2:     # plano 1: mira el celular, scroll
                eh = dict(brazo_izq=(28 + 2 * math.sin(tt * 9), -152), brazo_der=(14 + gesto, -30), telefono=True,
                          mirada=kf(tt, [(0, (-.5, .7)), (L[0][0] + .9, (-.5, .7)), (L[0][0] + 1.3, (0, 0))]), cabeza=kf(tt, [(0, -6), (1.3, 3)]) + 2 * e * math.sin(tt * 8))
                ep = dict(mirada=(-1, -.3), cola=18 * math.sin(tt * 6), lengua=.6, cabeza=6 * math.sin(tt * 1.7), orejas=0)
            elif tt < t_corte3:   # plano 2: "ni una en la pared" → encogerse de hombros
                u = suave((tt - t_corte2) / .35)
                eh = dict(brazo_izq=(28 + 14 * u, -152 + 250 * u), brazo_der=(14 + 30 * u, -30 + 130 * u), telefono=True,
                          mirada=kf(tt, [(t_corte2, (0, 0)), (t_corte2 + .5, (1, -.6)), (t_corte3 - .5, (1, -.6)), (t_corte3, (0, 0))]),
                          cabeza=8 * u + 2 * e * math.sin(tt * 8), ceja=-6, ceja_inc=-14)
                ep = dict(mirada=(1, -.6), cola=4 * math.sin(tt * 3), lengua=0, cabeza=-6, orejas=18)
            else:                 # plano 3: cae el cuadro → sorpresa → celebración
                arriba = suave((tt - t_cae) / .3) if aterrizo else 0
                cele = tt >= t_celebra
                eh = dict(brazo_izq=(28 + 120 * arriba + (25 * math.sin(tt * 9) if cele else 0), -152 + 160 * arriba), brazo_der=(14 + 140 * arriba + (25 * math.sin(tt * 9 + 1) if cele else 0), -30 + 40 * arriba),
                          telefono=not aterrizo, mirada=(1, -1) if not aterrizo else ((1, -.8) if tt < t_celebra else (0, 0)),
                          cabeza=10 * (1 - arriba) + 2 * e * math.sin(tt * 8), ceja=26 * arriba, ojo=1 + .18 * arriba, pupila=1 - .3 * arriba, salto=rebote_h)
                ep = dict(mirada=(1, -1) if tt < t_celebra else (-.6, -.4), cola=30 * math.sin(tt * 16) if aterrizo else 0, lengua=1 if aterrizo else 0,
                          cabeza=8 * math.sin(tt * 4), orejas=-14 if aterrizo else 10, salto=-80 * abs(math.sin(post * 7)) * math.exp(-1.2 * post) if aterrizo else 0)
            eh.update(pos=(430, 1100), parpado=0 if tt >= t_cae and tt < t_cae + .6 else parp_h, boca=forma_boca(tt) if hablando else ('D' if aterrizo and post < .5 else 'X'))
            ep.update(pos=(840, 1150), parpado=parp_p)
            # ---- cámara (planos y cortes)
            if tt < t_corte2: cam = (600, 1000, 1.42 + .08 * tt / t_corte2)
            elif tt < t_corte3: cam = (680, 880, kf(tt, [(t_corte2, 1.12), (t_corte3, 1.2)]))
            elif tt < t_cerca: cam = (700, 860, kf(tt, [(t_corte3, 1.22), (t_cerca, 1.3)]))
            elif tt < t_celebra: cam = (900, 500 + 30 * (tt - t_cerca), 2.0 + .1 * (tt - t_cerca))
            else: cam = (640, 940, kf(tt, [(t_celebra, 1.32), (t_final, 1.4)]))
            sacudida = 14 * math.exp(-6 * post) * math.sin(post * 50) if aterrizo and post < .8 else 0
            if tt < t_cae - .45: ccuadro = None
            elif not aterrizo: ccuadro = (-500 + (300 + 500) * u_cae ** 2, 0)
            else: ccuadro = (300, 9 * math.exp(-3 * post) * math.sin(post * 9))
            with superficie as c:
                c.clear(skia.Color(0, 0, 0))
                c.save(); c.translate(W / 2 + sacudida, H / 2 + sacudida * .6); c.scale(cam[2], cam[2]); c.translate(-cam[0], -cam[1])
                sala(c, tt, cuadro_img, ccuadro)
                hombre(c, tt, eh)
                perro(c, tt, ep)
                sofa_frente(c)
                if aterrizo and post < 2.4:
                    for k in range(7):
                        u = (post * .7 + k / 7) % 1
                        corazon(c, 700 + 90 * k % 330 + 30 * math.sin(u * 9 + k), 1000 - 520 * u, 34 + 14 * (k % 3))
                c.restore()
            img = Image.fromarray(superficie.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')
            img.paste(cab, (0, 0), cab)
        act = [g for g in subt if g[0] <= tt + 1e-6]
        if act and tt < dur - .8:
            s0, pal = act[-1]; e_ = tt - s0
            vh.dibujar_texto(img, pal, 1.22 - .22 * suave(e_ / .14) if e_ < .14 else 1.0, 1300 if tt < t_final else 1560)
        from PIL import ImageDraw
        d = ImageDraw.Draw(img); d.text(((W - d.textlength(hist['aviso'], font=aviso_f)) / 2, H - 70), hist['aviso'], font=aviso_f, fill=(240, 240, 240), stroke_width=2, stroke_fill=(30, 20, 20))
        ff.stdin.write(img.tobytes())
        if fi in (0, 9, 30, 60, 90): img.resize((270, 480)).save(vh.TMP / f'g_{fi:03d}.png')
        if fi == int((t_cae + .5) * FPS): img.save(carpeta / 'miniatura.jpg', quality=90)
        if fi % 150 == 0: print(f'  {fi}/{total}', flush=True)
    ff.stdin.close(); ff.wait()
    out = carpeta / f'{nombre}.mp4'
    medida = subprocess.run(['ffmpeg', '-nostats', '-i', str(out), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    integ = float(vh.re.findall(r'I:\s+(-?[\d.]+) LUFS', medida)[-1])
    tmp = vh.TMP / 'aj.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out), '-c:v', 'copy', '-af', f'volume={-14 - integ:.2f}dB,alimiter=limit=0.89:level=false',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(tmp)], check=True)
    tmp.replace(out)
    hoja = Image.new('RGB', (278 * 5, 480), (20, 20, 24))
    for j, fi in enumerate((0, 9, 30, 60, 90)):
        if (vh.TMP / f'g_{fi:03d}.png').exists(): hoja.paste(Image.open(vh.TMP / f'g_{fi:03d}.png'), (j * 278, 0))
    hoja.save(carpeta / 'gancho_fotogramas.jpg', quality=88)
    print('listo', out, f'{dur:.1f}s')


def final_card(t, logo, hist):
    img = vh.fondo_marca().copy() if callable(getattr(vh, 'fondo_marca', None)) else Image.new('RGB', (W, H), (60, 30, 140))
    vh.confeti(img, t)
    from PIL import ImageDraw
    esc = min(1, vh.rebote(min(1, t / .5)))
    lg = logo.resize((max(1, int(340 * esc)), max(1, int(340 * esc))))
    img.paste(lg, ((W - lg.width) // 2, 430 + (340 - lg.height) // 2), lg)
    d = ImageDraw.Draw(img); f = vh.fuente(64)
    for k, txt in enumerate(['HISTORIAS QUE SÍ', 'PUEDES ENMARCAR.']):
        d.text(((W - d.textlength(txt, font=f)) / 2, 840 + k * 84), txt, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=vh.TINTA)
    p = 1 + .05 * math.sin(t * 7)
    bw, bh = 760 * p, 120 * p
    d.rounded_rectangle([(W - bw) / 2, 1110 - bh / 2, (W + bw) / 2, 1110 + bh / 2], 55, fill=(37, 211, 102), outline=vh.TINTA, width=6)
    f2 = vh.fuente(36); tx = 'Escríbenos por WhatsApp'
    d.text(((W - d.textlength(tx, font=f2)) / 2, 1088), tx, font=f2, fill=(255, 255, 255))
    f3 = vh.manrope(40)
    for k, txt in enumerate(hist.get('pie', [])):
        d.text(((W - d.textlength(txt, font=f3)) / 2, 1220 + k * 46), txt, font=f3, fill=(235, 230, 255))
    return img


if __name__ == '__main__':
    main()

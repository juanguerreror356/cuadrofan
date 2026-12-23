# Escenarios de papel (lotes 01 y 02), trío de fotos con su cuadro, cortos en 20 cuadros y letreros nuevos.
# Uso: python3 7_escenarios.py carpeta_lotes carpeta_historias carpeta_img letras.json fuente.ttf
import sys, json, subprocess, io, numpy as np
from pathlib import Path
from PIL import Image
L, H, S, J, F = map(Path, sys.argv[1:6])
# escenarios: se recortan al borde real y se guarda su proporción
for n, o in {'bosque': 'b/05_BOSQUE_AVENTURA_CuadroFan.png', 'terraza': 'a/MONSERRATE_01.png', 'estadio': 'a/ESTADIO_02.png', 'jardin': 'b/06_JARDIN_CUMPLEANOS_CuadroFan.png'}.items():
    im = Image.open(L/o).convert('RGBA'); a = np.asarray(im).copy(); a[a[..., 3] < 24] = 0; ys, xs = np.nonzero(a[..., 3] > 60); im = Image.fromarray(a).crop((xs.min()-2, ys.min()-2, xs.max()+3, ys.max()+3))
    im.save(S/f'e-{n}.webp', quality=84, alpha_quality=90, method=6); print(n, im.size, round(im.width/im.height, 4), (S/f'e-{n}.webp').stat().st_size//1024, 'KB')
# fotos sueltas de ejemplo y su cuadro (pendientes de aprobación para publicar: no van al repositorio)
for a, b in (('antes', 't-fotos'), ('despues', 't-cuadro')): Image.open(H/f'mascotas-{a}.webp').convert('RGB').save(S/f'{b}.webp', quality=86, method=6)
# cortos: 20 cuadros en una sola imagen, para que se muevan dentro del marco sin cargar el video
for n, s, y, paso in (('3000-fotos-de-lucas', 27.5, 230, .1), ('intento-64', 17.7, 250, .09), ('nos-conocemos', 51.0, 150, .12)):
    o = Image.new('RGB', (1600, 1600))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(s), '-i', H/f'{n}.mp4', '-vf', f'fps={1/paso},crop=608:760:0:{y},scale=320:400', '-frames:v', '20', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; q = np.frombuffer(r, 'uint8').reshape(-1, 400, 320, 3)
    for i in range(20): o.paste(Image.fromarray(q[min(i, len(q)-1)]), (i % 5*320, i//5*400))
    o.save(S/f'v-{n}.webp', quality=72, method=6); print(n, len(q), (S/f'v-{n}.webp').stat().st_size//1024, 'KB')
# letreros
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
d = json.load(open(J)); f = TTFont(F); face = hb.Face(F.read_bytes()); fo = hb.Font(face); u = f['head'].unitsPerEm; gs = f.getGlyphSet()
for t in ['Tres fotos sueltas.', 'Un solo cuadro.', 'Historias de un minuto.', 'Tres fotos', 'sueltas.', 'Un solo', 'cuadro.', 'Historias de', 'un minuto.']:
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(fo, b); x = 0; l = []
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        n = f.getGlyphName(i.codepoint); l.append([n, round((x+p.x_offset)/u, 4)]); x += p.x_advance-.018*u
        if n not in d['g']:
            pen = DecomposingRecordingPen(gs); gs[n].draw(pen); o = []
            for op, a in pen.value:
                if op in ('moveTo', 'lineTo'): o += [op[0], *a[0]]
                elif op == 'curveTo': o += ['c', *[v for pt in a for v in pt]]
                elif op == 'qCurveTo':
                    for k in range(len(a)-1): c = a[k]; e = a[k+1] if k == len(a)-2 else ((c[0]+a[k+1][0])/2, (c[1]+a[k+1][1])/2); o += ['q', *c, *e]
            d['g'][n] = [v if isinstance(v, str) else round(v/u, 4) for v in o]
    d['t'][t] = {'w': round(x/u, 4), 'g': l}; print(t, d['t'][t]['w'])
json.dump(d, open(J, 'w'), separators=(',', ':'), ensure_ascii=False)

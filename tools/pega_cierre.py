"""Cambia el final viejo de un video por el cierre completo de marca. La historia no se toca; el chiste de después del cierre viejo queda antes del nuevo.
Uso: python3 tools/pega_cierre.py plan.json RAIZ_VIDEOS CARPETA_CIERRES [corta|une]
plan.json: [[archivo, segundo aproximado del final viejo, segundo aproximado del chiste o null, cierre], …]      cierre: el nombre de un mp4 de CARPETA_CIERRES (con su propio sonido si no hay cierre.wav)
corta → busca el cuadro exacto de cada corte, lo guarda en plan.json y deja cortes.jpg para mirarlo.   une → arma los videos en CARPETA_CIERRES/listos"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
def dura(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout)
def salto(f, t, m=.75):      # el cambio de escena más fuerte alrededor de t, en segundos
    a = max(0, round((t - m) * 30) / 30); b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.4f}', '-i', str(f), '-t', str(2 * m), '-vf', 'fps=30,scale=54:96', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    x = np.frombuffer(b, 'u1').reshape(-1, 96, 54, 3).astype('f4'); d = np.abs(np.diff(x, axis=0)).mean((1, 2, 3)); k = int(np.argmax(d)); return round(a + (k + 1) / 30, 4), round(float(d[k]), 1), round(float(np.median(d)), 1)
def foto(f, t): return Image.open(BytesIO(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.4f}', '-i', str(f), '-frames:v', '1', '-vf', 'scale=120:214', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout)).convert('RGB')
def corta(P, R, C):
    def uno(p): f = R / p[0]; c = salto(f, p[1]); g = salto(f, p[2]) if p[2] else None; return c, g, [foto(f, c[0] - .05), foto(f, c[0] + .02)] + ([foto(f, g[0] - .05), foto(f, g[0] + .02)] if g else [])
    with ThreadPoolExecutor(2) as h: L = list(h.map(uno, P))
    H = Image.new('RGB', (6 * 490, -(-len(P) // 6) * 240), 'black'); d = ImageDraw.Draw(H); S = []
    for i, (p, (c, g, F)) in enumerate(zip(P, L)):
        x, y = i % 6 * 490, i // 6 * 240; d.text((x + 3, y + 3), f"{i} {p[0].split('/')[-1][:44]} {c[0]:.2f}" + (f' / {g[0]:.2f}' if g else ''), fill='yellow'); [H.paste(im, (x + k * 121, y + 20)) for k, im in enumerate(F)]; S.append([p[0], c[0], g[0] if g else None, p[3]]); print(i, c, g, p[0].split('/')[-1])
    H.save(C / 'cortes.jpg', quality=88); json.dump(S, open(C / 'plan_exacto.json', 'w'), ensure_ascii=False, indent=1)
def une(P, R, C):
    (C / 'listos').mkdir(exist_ok=True)
    def uno(p):
        f, c, g, z = R / p[0], p[1], p[2], p[3]; s = C / 'listos' / Path(p[0]).name; T = [(0, c)] + ([(g, dura(f))] if g else []); q = []
        for k, (a, b) in enumerate(T): q.append(f'[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{k}];[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,afade=t=in:d={.03 if k else .001},afade=t=out:st={b - a - .14:.4f}:d=0.14[a{k}]')
        n = len(T); q.append(f'[1:v]fps=30,format=yuv420p,setsar=1[v{n}];[2:a]aresample=44100,aformat=channel_layouts=stereo[a{n}]'); q.append(''.join(f'[v{k}]setsar=1[w{k}];' for k in range(n)) + ''.join(f'[w{k}][a{k}]' for k in range(n)) + f'[v{n}][a{n}]concat=n={n + 1}:v=1:a=1[v][a]')
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', str(f), '-i', str(C / f'{z}.mp4'), '-i', str(C / 'cierre.wav' if (C / 'cierre.wav').exists() else C / f'{z}.mp4'), '-filter_complex', ';'.join(q), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(s)], capture_output=True, text=True); print(s.name, r.stderr[:200] or 'bien', round(dura(s), 1), flush=True)
    with ThreadPoolExecutor(2) as h: list(h.map(uno, P))
if __name__ == '__main__': a = sys.argv; {'corta': corta, 'une': une}[a[4]](json.load(open(a[1])), Path(a[2]), Path(a[3]))

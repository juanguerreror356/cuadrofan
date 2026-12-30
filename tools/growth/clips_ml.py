"""Revisa clips contra los requisitos oficiales de Mercado Libre Colombia (nota «Conoce los requisitos para aprobar tus videos», leída el 30 dic 2026).
Uso: python3 tools/growth/clips_ml.py CARPETA HOJA.png        Solo lee: no sube ni cambia nada.
Mide: vertical 9:16, de 10 a 60 segundos, audio, peso (280 MB), partes quietas y copias repetidas (cada video sirve para una sola publicación).
La hoja es para mirar lo que no se puede medir: precios, contacto, logos, marcas ajenas y menores de edad."""
import hashlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent)); from puerta_video import tecnico
def fallas(v, mb, repetido):
    F = []
    if abs(v['ancho'] / v['alto'] - 9 / 16) > .01: F.append(f"no es vertical 9:16 ({v['ancho']}×{v['alto']})")
    if not 10 <= v['segundos'] <= 60: F.append(f"dura {v['segundos']} s; debe durar de 10 a 60")
    if not v['audio']: F.append('sin audio')
    if mb > 280: F.append(f'pesa {mb:.0f} MB')
    if v['congelado'] > 2: F.append(f"{v['congelado']} s con la imagen quieta")
    if repetido: F.append(f'es el mismo archivo que {repetido}')
    return F
def main(carpeta, hoja):
    V, visto = sorted(Path(carpeta).glob('*.mp4')), {}; H = Image.new('RGB', (4 * 200, 356 * len(V)) if len(V) < 5 else (12 * 150, 268 * -(-len(V) // 3))); mal = 0; an, al, col = (200, 356, 1) if len(V) < 5 else (150, 268, 3)
    with ThreadPoolExecutor(3) as x: T = list(x.map(tecnico, V))
    for n, (f, v) in enumerate(zip(V, T)):
        h = hashlib.md5(f.read_bytes()).hexdigest(); F = fallas(v, f.stat().st_size / 1e6, visto.get(h)); visto[h] = f.name; mal += bool(F); print('MAL ' if F else 'BIEN', f"{v['segundos']:5} s", f.name, '·', ' · '.join(F))
        for k in range(4):
            q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(v['segundos'] * (.06 + .29 * k)), '-i', str(f), '-frames:v', '1', '-vf', f'scale={an - 2}:{al - 4}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
            H.paste(Image.open(BytesIO(q)), ((n % col * 4 + k) * an, n // col * al))
    H.save(hoja); print(len(V) - mal, 'de', len(V), 'cumplen lo que se puede medir')
if __name__ == '__main__': main(*sys.argv[1:3])

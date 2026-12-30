"""Puerta de Doom: ningún video sale sin pasar por aquí. Une el auditor de Growth OS con las reglas de CuadroFan.
Uso: python3 tools/growth/puerta_video.py INDICE.json RAIZ_VIDEOS SALIDA.csv [--oido CARPETA_WHISPER] [--solo texto]
Mira: formato, cuadros por segundo, volumen, negros, congelados, silencios, en qué segundo empieza la voz, si se dice el precio y si está el cierre.
Con --cierres hoja.png pega el último segundo de cada video: el texto en pantalla (un precio, por ejemplo) solo se ve ahí, y hay que mirarlo.
No predice retención ni ventas: solo encuentra fallas que se pueden medir."""
import argparse, csv, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent / 'os'))
PRECIO = re.compile(r'\$\s?\d|\b(\d{2,3})[.\s]?(000|mil)\b|setenta y nueve|noventa y nueve|\bmil pesos\b', re.I); CIERRE = re.compile(r'whats\s?app|guasap', re.I); FRASE = re.compile(r'(?=.*cuadro de tus sueños)(?=.*alta calidad)(?=.*marco blanco)(?=.*vidrio)(?=.*dos hojas para colorear)(?=.*stickers)', re.I | re.S)
def corre(*a): return subprocess.run(a, capture_output=True, text=True, timeout=300)
def tecnico(f):
    j = json.loads(corre('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(f)).stdout); v = next(s for s in j['streams'] if s['codec_type'] == 'video'); a = [s for s in j['streams'] if s['codec_type'] == 'audio']; d = float(j['format']['duration']); n, m = map(int, v['r_frame_rate'].split('/'))
    e = corre('ffmpeg', '-nostats', '-threads', '1', '-i', str(f), '-vf', 'fps=10,scale=180:-2,blackdetect=d=0.4:pix_th=0.05,freezedetect=n=0.0004:d=2', '-af', 'ebur128=peak=true,silencedetect=n=-45dB:d=1.5', '-f', 'null', '-').stderr
    lu = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    return dict(segundos=round(d, 1), ancho=v['width'], alto=v['height'], fps=round(n / m, 2), codec=v['codec_name'], audio=len(a), lufs=float(lu[-1]) if lu else None, pico=float(pk[-1]) if pk else None, negros=len(re.findall('black_start', e)), congelado=round(sum(map(float, re.findall(r'freeze_duration: ([\d.]+)', e))), 1), silencios=len(re.findall('silence_start', e)))
def onda(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
class Oido:
    def __init__(s, c):
        import sherpa_onnx; m = str(Path(c) / 'turbo-'); s.r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m + 'encoder.int8.onnx', decoder=m + 'decoder.int8.onnx', tokens=m + 'tokens.txt', language='es', task='transcribe', num_threads=2)
    def oye(s, x): t = s.r.create_stream(); t.accept_waveform(16000, x); s.r.decode_stream(t); return t.result.text.strip()
    def todo(s, x): return ' '.join(s.oye(x[i:i + 28 * 16000]) for i in range(0, len(x), 28 * 16000))
    def inicio(s, x):      # primer tramo corto donde ya se entienden palabras
        for fin in (.8, 1.2, 1.6, 2.0, 2.5, 3.0, 4.0):
            t = re.sub(r'[^a-záéíóúñü ]', '', s.oye(x[:int(fin * 16000)]).lower()).split()
            if len(t) >= 2 and t[0] not in ('gracias', 'subtítulos', 'suscríbete'): return fin
        return None
def fallas(r, v):
    B, A = [], []
    if (v['ancho'], v['alto']) != (1080, 1920): B.append(f"tamaño {v['ancho']}×{v['alto']}")
    if not v['audio']: B.append('sin audio')
    if v['lufs'] is None or abs(v['lufs'] + 14) > 1.5: A.append(f"volumen {v['lufs']} LUFS")
    if v['pico'] is not None and v['pico'] > -.5: A.append(f"pico {v['pico']} dBFS")
    if v['negros']: A.append(f"{v['negros']} pantallas negras")
    if v['congelado'] > 2.5: A.append(f"imagen quieta {v['congelado']} s")
    if v['segundos'] > 47: A.append('dura más de 47 s (el cierre completo son 11,5)')
    t = r.get('texto', '') + ' ' + r.get('descripcion', '').replace('Sin precio', '')
    if re.search(r'\$\s?\d', r.get('texto', '')): B.append('precio en la descripción')
    if v.get('dicho') is not None:
        if PRECIO.search(v['dicho']): B.append('dice el precio')
        if not CIERRE.search(v['dicho']): A.append('la voz no menciona WhatsApp')
        if not FRASE.search(v['dicho']): B.append('falta el cierre completo: «el cuadro de tus sueños», el marco con vidrio y los regalos')
        if v['voz_desde'] is None or v['voz_desde'] > 1.6: A.append(f"la voz arranca tarde ({v['voz_desde'] or 'más de 4'} s)")
    if 'pausa' in r.get('estado', '') or 'rechazado' in r.get('estado', ''): B.append(r['estado'])
    n = len(re.findall(r'#\w+', r.get('texto', '')))
    if n > 5: A.append(f'{n} hashtags')
    return B, A
def main():
    p = argparse.ArgumentParser(); p.add_argument('indice'); p.add_argument('raiz'); p.add_argument('salida'); p.add_argument('--oido'); p.add_argument('--solo', default=''); p.add_argument('--cierres'); a = p.parse_args()
    I = [x for x in json.load(open(a.indice)) if any(k in x['archivo'] for k in a.solo.split(','))]; F = [Path(a.raiz) / x['archivo'] for x in I]
    with ThreadPoolExecutor(3) as h: V = list(h.map(tecnico, F))
    if a.cierres:
        from io import BytesIO; from PIL import Image
        q = 12; H = Image.new('RGB', (q * 200, -(-len(F) // q) * 356))
        for i, (f, v) in enumerate(zip(F, V)): H.paste(Image.open(BytesIO(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, v['segundos'] - 1.2)), '-i', str(f), '-frames:v', '1', '-vf', 'scale=198:352', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout)), (i % q * 200, i // q * 356))
        H.save(a.cierres)
    o = Oido(a.oido) if a.oido else None
    for f, v in zip(F, V):
        if o: x = onda(f); v['dicho'] = o.todo(x); v['voz_desde'] = o.inicio(x); print(f.name, v['voz_desde'], flush=True)
    with open(a.salida, 'w', newline='', encoding='utf-8') as g:
        w = csv.writer(g); C = ['segundos', 'fps', 'lufs', 'pico', 'negros', 'congelado', 'voz_desde']; w.writerow(['veredicto', 'titulo', 'estado', *C, 'bloqueos', 'avisos', 'dicho', 'archivo'])
        for r, v in zip(I, V): B, A = fallas(r, v); w.writerow(['BLOQUEADO' if B else 'REVISAR' if A else 'PASA', r['titulo'], r['estado'], *(v.get(c) for c in C), ' · '.join(B), ' · '.join(A), v.get('dicho', ''), r['archivo']])
if __name__ == '__main__': main()

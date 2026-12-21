"""Voz neuronal gratis en español latino: Chatterbox Multilingual es-mx-latam (Resemble AI, licencia MIT) + control de calidad con Whisper.

Genera N tomas por línea, las transcribe con Whisper (faster-whisper 'small') y se queda con la que mejor coincide con el guion
(CER) y tiene velocidad natural (11–17 caracteres/s). Descarta solas las tomas que inventan palabras o se comen sílabas.

Instalación (entorno aparte, Python 3.11):  uv venv -p 3.11 cbx && VIRTUAL_ENV=cbx uv pip install chatterbox-tts faster-whisper jiwer "setuptools<81"
Pesos (HF_HUB_DISABLE_XET=1): ResembleAI/chatterbox (ve.pt, conds.pt…) y ResembleAI/Chatterbox-Multilingual-es-mx-latam (t3_es_mx_latam.safetensors, s3gen_v3.pt).
Uso:  HF_HOME=<cache> cbx/bin/python tools/voz_chatterbox.py <cache> guion_voz.json
      guion_voz.json = {"salida": "...", "refs": ["voz_referencia.wav"], "tomas": 3, "exag": 0.65, "cfg": 0.4, "temp": 0.8, "lineas": [...]}
La voz de referencia (10–20 s, sin ruido) define el timbre. Para publicar: solo voces con permiso del dueño (p. ej. la de Sebastián).
Salida: <salida>/<ref>/linea_01.wav… → tools/titere.py --locucion <carpeta>
"""
import sys, json, time, re, unicodedata, torch, torchaudio, jiwer
from pathlib import Path
from safetensors.torch import load_file
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from chatterbox.models.t3 import T3
from chatterbox.models.t3.modules.t3_config import T3Config
from chatterbox.models.s3gen import S3Gen
from chatterbox.models.voice_encoder import VoiceEncoder
from chatterbox.models.tokenizers import MTLTokenizer
torch.set_num_threads(4)
H = Path(sys.argv[1]); BASE = next((H/'hub/models--ResembleAI--chatterbox/snapshots').iterdir()); LAT = next((H/'hub/models--ResembleAI--Chatterbox-Multilingual-es-mx-latam/snapshots').iterdir())
ve = VoiceEncoder(); ve.load_state_dict(torch.load(BASE/'ve.pt', map_location='cpu', weights_only=True)); ve.eval()
t3 = T3(T3Config.multilingual()); st = load_file(LAT/'t3_es_mx_latam.safetensors'); st = st['model'][0] if 'model' in st else st
print('t3', t3.load_state_dict(st, strict=False)); t3.eval()
s3 = S3Gen(); print('s3gen', s3.load_state_dict(torch.load(LAT/'s3gen_v3.pt', map_location='cpu', weights_only=True), strict=False)); s3.eval()
tok = MTLTokenizer(str(LAT/'grapheme_mtl_merged_expanded_v1.json'))
m = ChatterboxMultilingualTTS(t3, s3, ve, tok, 'cpu')
from faster_whisper import WhisperModel
asr = WhisperModel('small', device='cpu', compute_type='int8')
NUM = {'3.000': 'tres mil', '3000': 'tres mil'}
def norm(s):
    for k, v in NUM.items(): s = s.replace(k, v)
    s = unicodedata.normalize('NFKD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-zñ ]', ' ', s).split().__str__()
cfg = json.loads(Path(sys.argv[2]).read_text())
for ref in cfg['refs']:
    out = Path(cfg['salida']) / Path(ref).stem; out.mkdir(parents=True, exist_ok=True)
    m.prepare_conditionals(ref, exaggeration=cfg['exag'])
    for i, txt in enumerate(cfg['lineas']):
        tomas = []
        for k in range(cfg['tomas']):
            torch.manual_seed(1000 * i + k)
            wav = m.generate(txt, 'es', exaggeration=cfg['exag'], cfg_weight=cfg['cfg'], temperature=cfg['temp'])
            f = out / f'toma_{i+1:02d}_{k}.wav'; torchaudio.save(str(f), wav, m.sr)
            dur = wav.shape[-1] / m.sr
            oido = ' '.join(s.text for s in asr.transcribe(str(f), language='es')[0])
            a, b = ' '.join(eval(norm(txt))), ' '.join(eval(norm(oido)))
            cer = jiwer.cer(a, b) if b else 1.0
            vel = len(a) / dur  # caracteres por segundo: 11–17 es natural
            pen = cer + max(0, 11 - vel) * .03 + max(0, vel - 17) * .03
            tomas.append((pen, k, f, cer, dur, oido.strip()))
            print(f'{Path(ref).stem} L{i+1} toma{k}: cer={cer:.2f} {dur:.1f}s vel={vel:.1f} «{oido.strip()}»', flush=True)
        mejor = min(tomas)
        (out / f'linea_{i+1:02d}.wav').write_bytes(mejor[2].read_bytes())
        print(f'  → elegida toma {mejor[1]} (cer {mejor[3]:.2f})', flush=True)

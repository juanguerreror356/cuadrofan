"""Edita un clip real grabado con el celular: estabiliza, limpia ruido, corrige luz y color, enfoca suave, limpia la voz, quita silencios y pone textos.
No inventa detalle: un clip desenfocado o movido sigue desenfocado. El original nunca se toca.
Uso: python3 tools/editar_clip.py ENTRADA SALIDA [--cortes 0-3.2,5-9.4] [--auto] [--textos textos.json] [--suave] [--sin-estabilizar] [--musica m.wav]
textos.json: [{"a": 0, "b": 2.4, "t": "Llevamos cero ventas", "arriba": true}, …] en segundos del video final. Cada cuadro sale en 1080×1920 a 30 por segundo."""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def ff(*a, salida=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *map(str, a)], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-1500:])
    return r.stderr
def dato(f, k, s='v:0'): return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', k, '-of', 'default=nw=1:nk=1', str(f)], capture_output=True, text=True).stdout.split('\n')[0].strip()
def hablados(f, dur, piso=-34, minimo=.45, aire=.12):
    """tramos con voz: corta las pausas de más de 0,45 s y deja un poco de aire"""
    e = ff('-i', f, '-af', f'highpass=f=100,silencedetect=n={piso}dB:d={minimo}', '-f', 'null', '-'); i = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', e)]; z = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)] + [dur]
    t, L = 0, []
    for a, b in zip(i, z): L.append((max(0, t - aire), min(dur, a + aire))); t = b
    L.append((max(0, t - aire), dur)); return [(a, b) for a, b in L if b - a > .3]
def letra(d):
    """la fuente de la marca viene variable; aquí se fija en su peso más grueso para que los subtítulos la encuentren"""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    f = instantiateVariableFont(TTFont(R / 'tools/fuentes/Unbounded.ttf'), {'wght': 800})
    for n in f['name'].names:
        if n.nameID in (1, 4, 16): n.string = 'CuadroFanTitulo'
        if n.nameID == 6: n.string = 'CuadroFanTitulo-Regular'
        if n.nameID in (2, 17): n.string = 'Regular'
    f.save(d / 'titulo.ttf')
def pies(L, ruta):
    """subtítulos .ass grandes, dentro de la zona segura de TikTok y Reels"""
    h = lambda s: f'{int(s // 3600)}:{int(s % 3600 // 60):02}:{s % 60:05.2f}'
    e = 'Style: {},CuadroFanTitulo,84,&H00FFFFFF,&H00FFFFFF,&H003E142B,&H80000000,0,0,0,0,100,100,0,0,1,7,2,{},90,150,{},1'
    ruta.write_text('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n' + e.format('abajo', 2, 420) + '\n' + e.format('arriba', 8, 260) + '\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n' + '\n'.join(f"Dialogue: 0,{h(x['a'])},{h(x['b'])},{'arriba' if x.get('arriba') else 'abajo'},,0,0,0,,{{\\fscx80\\fscy80\\t(0,120,\\fscx100\\fscy100)}}{x['t'].replace(chr(10), chr(92) + 'N')}" for x in L) + '\n')
def main():
    p = argparse.ArgumentParser(); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('--cortes'); p.add_argument('--textos'); p.add_argument('--musica')
    for k in ('auto', 'suave', 'sin-estabilizar'): p.add_argument('--' + k, action='store_true')
    a = p.parse_args(); f = Path(a.entrada).resolve(); o = Path(a.salida).resolve(); assert f != o, 'la salida no puede ser el original'; o.parent.mkdir(parents=True, exist_ok=True)
    dur = float(dato(f, 'format=duration')); voz = bool(dato(f, 'stream=codec_type', 'a:0')); hdr = dato(f, 'stream=color_transfer') in ('arib-std-b67', 'smpte2084')
    T = [tuple(map(float, x.split('-'))) for x in a.cortes.split(',')] if a.cortes else hablados(f, dur) if a.auto and voz else [(0, dur)]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); v = []
        if hdr: v += ['zscale=t=linear:npl=100', 'format=gbrpf32le', 'zscale=p=bt709', 'tonemap=hable:desat=0', 'zscale=t=bt709:m=bt709:r=tv', 'format=yuv420p']      # iPhone graba en HDR
        if not a.sin_estabilizar: ff('-i', f, '-vf', f'vidstabdetect=shakiness=5:accuracy=12:result={d}/m.trf', '-f', 'null', '-'); v.append(f'vidstabtransform=input={d}/m.trf:smoothing=18:zoom=2:optzoom=1:interpol=bicubic')
        v += ['hqdn3d=1.5:1.2:4:3' if a.suave else 'hqdn3d=3:2.4:6:5', 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos', 'crop=1080:1920', 'fps=30']
        m = re.findall(r'YAVG=([\d.]+)', subprocess.run(['ffprobe', '-v', 'error', '-f', 'lavfi', '-i', f"movie='{f}',fps=2,scale=160:-2,signalstats", '-show_entries', 'frame_tags=lavfi.signalstats.YAVG', '-of', 'default=nw=1'], capture_output=True, text=True).stdout.replace('TAG:lavfi.signalstats.', '')); y = sum(map(float, m)) / max(1, len(m)) if m else 118
        v += [f'eq=gamma={min(1.35, max(.85, (118 / max(y, 40)) ** .6)):.3f}:contrast=1.04:saturation=1.07', 'cas=0.45' if not a.suave else 'cas=0.3']
        n = len(T); g = ''.join(f'[v{i}]trim={x}:{z},setpts=PTS-STARTPTS[a{i}];' for i, (x, z) in enumerate(T)); fc = f"[0:v]{','.join(v)},split={n}{''.join(f'[v{i}]' for i in range(n))};{g}"
        if voz: fc += f"[0:a]highpass=f=85,afftdn=nr=14:nf=-32,equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=140,asplit={n}{''.join(f'[w{i}]' for i in range(n))};" + ''.join(f'[w{i}]atrim={x}:{z},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={z - x - .03:.3f}:d=0.03[b{i}];' for i, (x, z) in enumerate(T))
        fc += ''.join(f'[a{i}]' + (f'[b{i}]' if voz else '') for i in range(n)) + f"concat=n={n}:v=1:a={int(voz)}[vv]" + ('[aa]' if voz else ''); fin = '[vv]'
        if a.textos: pies(json.loads(Path(a.textos).read_text()), d / 't.ass'); letra(d); fc += f";[vv]subtitles={d}/t.ass:fontsdir={d}[vt]"; fin = '[vt]'
        en = ['-i', f]; au = '[aa]' if voz else None
        if a.musica:
            en += ['-stream_loop', '-1', '-i', a.musica]; k = 2 if voz else 1; fc += (f";[aa]asplit=2[a1][a2];[1:a]volume=0.5[mu];[mu][a1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[md];[a2][md]amix=inputs=2:duration=first:normalize=0[am]" if voz else ';[1:a]volume=0.8[am]'); au = '[am]'
        sal = ['-map', fin] + (['-map', au] if au else []); ff(*en, '-filter_complex', fc, *sal, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-shortest', '-map_metadata', '-1', d / 'p.mov')
        if au:       # volumen final en dos pasadas
            j = json.loads(re.findall(r'\{[^{}]+\}', ff('-i', d / 'p.mov', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'))[-1]); lo = ['-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000", '-c:a', 'aac', '-b:a', '256k']
        else: lo = []
        ff('-i', d / 'p.mov', '-c:v', 'copy', *lo, '-movflags', '+faststart', '-map_metadata', '-1', o)
    print(f'{o.name}: {dur:.1f} s → {float(dato(o, "format=duration")):.1f} s, {len(T)} tramos, luz media {y:.0f}/255' + (', HDR convertido' if hdr else ''))
if __name__ == '__main__': main()

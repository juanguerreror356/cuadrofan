"""Voz de "Él es Juan": corta la toma única (videos/salida/juan/voz/dan.mp3) en frases, las aprieta y arma la línea de tiempo.
El audio es privado y no va al repositorio. Los tiempos de cada palabra vienen de la generación de la voz."""
import subprocess
from pathlib import Path
import numpy as np
SR = 44100
DIR = Path(__file__).resolve().parent.parent / 'videos/salida/juan/voz'
RIT = 1.13
# clave: (inicio, fin en la toma, pausa después, [(palabra, inicio)…])
F = [('juan', .04, .82, .22, 'Él .08|es .24|Juan. .52'), ('enero', 1.04, 1.55, .22, 'Enero. 1.04'), ('cuentas', 1.80, 3.05, .05, 'Juan 1.84|ya 2.16|hizo 2.32|cuentas: 2.56'),
     ('campeones', 3.15, 5.42, .28, '¡Este 3.22|semestre 3.52|somos 4.0|campeones! 4.56'), ('van', 5.61, 6.76, .22, 'Van 5.76|1 6.08|a 6.24|0. 6.4'), ('fecha', 6.86, 7.98, .38, 'Es 6.96|la 7.08|primera 7.2|fecha. 7.52'),
     ('febrero', 8.33, 8.97, .12, 'Febrero. 8.4'), ('perdieron', 9.28, 10.0, .22, 'Perdieron. 9.28'), ('proceso', 10.14, 12.02, .32, 'Juan 10.16|dice 10.52|que 10.72|es 10.88|parte 11.04|del 11.28|proceso. 11.52'),
     ('abril', 12.40, 12.92, .12, 'Abril. 12.4'), ('otra', 13.19, 14.60, .18, 'Perdieron 13.2|otra 13.76|vez. 14.16'), ('nove', 14.71, 16.33, .12, 'Juan 14.8|ya 15.12|no 15.28|ve 15.4|los 15.52|partidos… 15.68'), ('radio', 16.48, 17.78, .62, 'los 16.56|sufre 16.76|por 17.12|radio. 17.36'),
     ('junio', 18.16, 18.72, .12, 'Junio. 18.24'), ('eliminados', 19.03, 20.0, .62, 'Eliminados. 19.04'), ('jamas', 20.13, 22.12, .62, '¡Jamás 20.2|vuelvo 20.8|a 21.06|apoyar 21.12|a 21.4|este 21.52|equipo! 21.68'),
     ('catorce', 22.38, 24.58, .12, 'Juan 22.6|ha 22.8|renunciado 22.96|14 23.52|veces. 24.08'), ('casa', 24.69, 26.93, .36, 'La 24.72|camiseta 24.88|nunca 25.52|ha 25.84|salido 26.0|de 26.36|la 26.44|casa. 26.56'),
     ('julio', 27.37, 27.89, .10, 'Julio. 27.44'), ('primer', 28.15, 29.02, .16, 'Primer 28.16|partido. 28.48'), ('gol', 29.24, 29.79, .18, 'Un 29.28|gol. 29.44'), ('rebote', 29.93, 30.68, 1.90, 'De 30.0|rebote. 30.16'),
     ('susurro', 31.15, 32.14, .12, 'Este 31.2|semestre… 31.56'), ('gritan', 32.39, 33.74, .34, '¡somos 32.65|campeones! 33.0'), ('eres', 34.06, 34.90, .06, 'Si 34.16|eres 34.36|Juan, 34.56'), ('conoces', 34.98, 36.03, .30, 'o 35.0|conoces 35.12|a 35.48|un 35.56|Juan, 35.68'),
     ('cuadro', 36.16, 38.65, .16, 'en 36.24|CuadroFan 36.4|le 36.92|hacemos 37.0|el 37.44|cuadro 37.6|de 38.0|su 38.08|equipo. 38.24'), ('mandaselo', 38.86, 40.0, 1.62, 'Mándaselo 38.96|a 39.46|tu 39.52|Juan. 39.76')]
INI = .10
T, FIN, PAL = {}, {}, []      # inicio y fin de cada frase en el video; palabras [(clave, texto, inicio)]
_t = INI
for k, a, b, g, w in F:
    T[k], FIN[k] = _t, _t + (b - a) / RIT
    PAL.append((k, [(x.rsplit(' ', 1)[0], _t + max(0, float(x.rsplit(' ', 1)[1]) - a) / RIT) for x in w.split('|')])); _t = FIN[k] + g
DUR = round(_t * 30) / 30


def _lee(f, filtro, entrada=None):
    a = ['ffmpeg', '-v', 'error'] + (['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-'] if entrada is not None else ['-i', str(f)]) + ['-af', filtro, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, input=None if entrada is None else entrada.astype('f4').tobytes(), capture_output=True, check=True).stdout, 'f4').astype(float)
def cargar():
    """[(clave, inicio, onda, boca a 100 Hz)]"""
    x = _lee(DIR / 'dan.mp3', 'highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=110'); L = []
    for k, a, b, g, w in F:
        y = _lee(None, f'atempo={RIT}', x[int(a * SR):int(b * SR)]); r = np.sqrt(np.mean(y ** 2)); m = {'susurro': .085, 'campeones': .19, 'jamas': .20, 'gritan': .20}.get(k, .16)
        y = y * m / r; y = .85 * np.tanh(y / .85); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); n = int(.03 * SR); y[-n:] *= np.linspace(1, 0, n)
        e = np.sqrt(np.convolve(y ** 2, np.ones(1764) / 1764, 'same'))[::441]; L.append((k, T[k], y, np.clip(e / np.percentile(e, 88), 0, 1) ** .8))
    return L
if __name__ == '__main__': print(DUR); [print(k, round(T[k], 2), round(FIN[k], 2)) for k in T]

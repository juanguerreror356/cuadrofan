"""Voz de "Él es Juan": corta la toma única (videos/salida/juan/voz, archivo TOMA) en frases, las aprieta y arma la línea de tiempo.
El audio es privado y no va al repositorio. Los tiempos de cada palabra vienen de la generación de la voz."""
import subprocess
from pathlib import Path
import numpy as np
SR = 44100
DIR = Path(__file__).resolve().parent.parent / 'videos/salida/juan/voz'
RIT = 1.10
TOMA = 'edwin.mp3'      # Edwin Orozco, la voz que escogió Sebastián el 23 dic 2026
# clave: (inicio, fin en la toma, pausa después, [(palabra, inicio)…])
F = [('juan', .04, .82, .14, 'Él .08|es .24|Juan. .48'), ('arranca', .88, 2.0, .16, '¡Arranca .90|la 1.50|liga! 1.58'), ('cuentas', 2.10, 3.52, .05, 'Y 2.14|Juan 2.24|ya 2.56|hizo 2.72|cuentas: 3.04'),
     ('campeones', 3.54, 5.78, .30, '¡Este 3.6|semestre 4.04|somos 4.56|campeones! 4.96'), ('van', 5.92, 7.06, .20, 'Van 5.96|1 6.4|a 6.62|0. 6.74'), ('fecha', 7.40, 8.38, .40, 'Es 7.44|la 7.58|primera 7.68|fecha. 8.08'),
     ('febrero', 8.76, 9.29, .12, 'Febrero. 8.8'), ('perdieron', 9.55, 10.18, .24, 'Perdieron. 9.58'), ('proceso', 10.42, 12.32, .34, 'Juan 10.46|dice 10.72|que 11.02|es 11.2|parte 11.4|del 11.74|proceso. 11.88'),
     ('abril', 12.58, 13.07, .12, 'Abril. 12.62'), ('otra', 13.24, 14.31, .20, 'Perdieron 13.28|otra 13.72|vez. 14.0'), ('nove', 14.50, 16.12, .12, 'Juan 14.54|ya 14.9|no 15.08|ve 15.22|los 15.34|partidos… 15.48'), ('radio', 16.20, 17.40, .62, 'los 16.24|sufre 16.48|por 16.84|radio. 17.0'),
     ('junio', 17.60, 18.05, .12, 'Junio. 17.64'), ('eliminados', 18.24, 19.12, .62, 'Eliminados. 18.28'), ('jamas', 19.20, 20.99, .66, '¡Jamás 19.24|vuelvo 19.84|a 20.1|apoyar 20.18|a 20.44|este 20.52|equipo! 20.62'),
     ('catorce', 21.30, 23.56, .12, 'Juan 21.34|ha 21.68|renunciado 21.8|14 22.5|veces. 22.98'), ('casa', 23.68, 25.82, .38, 'La 23.72|camiseta 23.84|nunca 24.5|ha 24.84|salido 24.96|de 25.24|la 25.34|casa. 25.42'),
     ('julio', 26.12, 26.58, .10, 'Julio. 26.16'), ('primer', 26.76, 27.66, .16, 'Primer 26.8|partido. 27.12'), ('gol', 27.82, 28.34, .20, 'Un 27.86|gol. 28.0'), ('rebote', 28.50, 29.17, 1.90, 'De 28.54|rebote. 28.68'),
     ('susurro', 29.55, 30.84, .02, 'Este 29.6|semestre… 29.9'), ('gritan', 30.84, 32.17, .34, '¡somos 30.9|campeones! 31.42'), ('eres', 32.42, 33.32, .06, 'Si 32.46|eres 32.68|Juan, 32.92'), ('conoces', 33.34, 34.58, .24, 'o 33.38|conoces 33.5|a 33.94|un 34.02|Juan, 34.16'),
     ('cuadro', 34.58, 37.03, .20, 'en 34.62|CuadroFan 34.8|le 35.32|hacemos 35.4|el 35.92|cuadro 36.06|de 36.42|su 36.52|equipo. 36.62'), ('mandaselo', 37.18, 38.27, .30, 'Mándaselo 37.22|a 37.7|tu 37.8|Juan. 37.94'), ('renuncie', 38.44, 39.63, 1.0, 'antes 38.48|de 38.8|que 38.9|renuncie 39.06')]
import guiones_voz
LICENCIA = guiones_voz.licencia('juan')      # toma con licencia: reemplaza a la de prueba
if LICENCIA: DIR, TOMA = LICENCIA[0].parent, LICENCIA[0].name; F = guiones_voz.frases('juan', F)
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
    x = _lee(DIR / TOMA, 'highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=6:release=110'); L = []
    for k, a, b, g, w in F:
        y = _lee(None, f'atempo={RIT}', x[int(a * SR):int(b * SR)]); r = np.sqrt(np.mean(y ** 2)); m = {'susurro': .085, 'campeones': .19, 'jamas': .20, 'gritan': .20}.get(k, .16)
        y = y * m / r; y = .85 * np.tanh(y / .85); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); n = int(.03 * SR); y[-n:] *= np.linspace(1, 0, n)
        e = np.sqrt(np.convolve(y ** 2, np.ones(1764) / 1764, 'same'))[::441]; L.append((k, T[k], y, np.clip(e / np.percentile(e, 88), 0, 1) ** .8))
    return L
if __name__ == '__main__': print(DUR); [print(k, round(T[k], 2), round(FIN[k], 2)) for k in T]

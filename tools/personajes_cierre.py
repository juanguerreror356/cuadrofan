"""Saca los personajes de las historias con fondo transparente, y los cuadros dibujados, para el cierre de cada video.
Uso: python3 tools/personajes_cierre.py CARPETA   ->  CARPETA/p_NOMBRE_a.webp (tranquilo), p_NOMBRE_b.webp (celebrando), p_NOMBRE_c.webp (dormido) y arte_NOMBRE.webp"""
import sys, pathlib
import ano_nuevo, san_valentin as SV, corto_juan as CJ, ganchos_fuertes as GF, historias_mudas as HM
from historias_mudas import *
import rapidos_enero as RE
O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); w, h = 1500, 1500
def saca(n, f):
    s = skia.Surface.MakeRaster(skia.ImageInfo.MakeN32Premul(w, h)); c = s.getCanvas(); c.clear(0); c.translate(750, 1400); f(c)
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType) if hasattr(skia, 'kUnpremul_AlphaType') else s.toarray(); I = Image.fromarray(a, 'RGBA'); I = I.crop(I.getbbox()); I.thumbnail((900, 900), Image.LANCZOS); I.save(O / f'p_{n}.webp', quality=92); print(n, I.size)
ARR = dict(mano_i=(-300, -640, -20, 'puno'), mano_d=(300, -640, 20, 'puno')); BR = dict(mano_i=(-96, -44), mano_d=(96, -44))
def gente(n, q, a={}, b={}, k={}):
    for l, m in (('a', dict(boca='sonrie', ladea=-3, **{**BR, **a})), ('b', dict(boca='rie', feliz=1, ladea=5, **{**ARR, **b})), ('c', dict(boca='sonrie', ojo=0, ladea=12, **{**BR, **k}))): saca(f'{n}_{l}', lambda c: (c.scale(1.5, 1.5), persona(c, m, q)))
def bicho(n, f, extra=None):
    for l, m in (('a', dict(ladea=-5, boca=0, oreja=2)), ('b', dict(ladea=7, boca=.9, oreja=14, ojo=1)), ('c', dict(ojo=0, ladea=-14, oreja=-6))): saca(f'{n}_{l}', lambda c: (c.scale(2, 2), f(c, m), extra(c, m) if extra else None))
bicho('salchicha', teckel, gorro); bicho('luna', teckel, GF.lazo); bicho('cachorro', teckel); bicho('gato', lambda c, m: michi(c, {**dict(rendija=.15), **m, 'ojo': 0 if m.get('ojo') == 0 else .55}), lambda c, m: corbata(c, m)); bicho('gatorey', lambda c, m: michi(c, {**dict(rendija=.2), **m}))
for n, q in (('mama', 'ella'), ('el', 'el'), ('lectora', 'lectora'), ('suegra', 'suegra'), ('papa', 'papa'), ('abuelo', 'abuelo'), ('abuela', 'abuela'), ('hincha', 'hin'), ('marido', 'marido'), ('senora', 'senora'), ('lejos', 'lejos'), ('novia', 'novia')): gente(n, q)
gente('azul', 'el_c', GF.AZU, GF.AZU, GF.AZU); gente('verde', 'ella_c', GF.VER, GF.VER, GF.VER)
try: J = dict(ropa=CJ.AZUL if hasattr(CJ, 'AZUL') else GF.AZU['ropa']); gente('juan', 'juan', GF.AZU, GF.AZU, GF.AZU)
except Exception as e: print('juan', e)
def ojos(c, fel):      # la pared que habla
    for l in (-1, 1): elipse(c, l * 230, -700, 118, 128 if not fel else 104, rell((255, 252, 244)), 10, (110, 70, 66)); elipse(c, l * 220, -690, 56, 60, radial((l * 220 - 16, -706), 80, [(120, 84, 70), (50, 30, 34)])); elipse(c, l * 220 - 20, -712, 17, 17, BLA); c.drawPath(curva([(l * 230 - 90, -870), (l * 230, -900), (l * 230 + 90, -870)], False), trazo(30, (120, 78, 70)))
    forma(c, curva([(-140, -350), (0, -320), (140, -350), (80, -240), (0, -220), (-80, -240)]), rell((130, 50, 56)), 10, (110, 60, 56)) if fel else c.drawPath(curva([(-100, -330), (0, -300), (100, -330)], False), trazo(18, (110, 60, 56)))
saca('pared_a', lambda c: ojos(c, 0)); saca('pared_b', lambda c: ojos(c, 1))
def arte_suegra():
    def f(c): c.drawRect(skia.Rect.MakeWH(1536, 1920), degr((0, 0), (0, 1920), [(170, 210, 236), (250, 206, 170), (240, 150, 130)])); [c.drawCircle((i * 233) % 1536, (i * 149) % 1100, 26 + 9 * (i % 4), blur(rell((255, 250, 220), 150), 9)) for i in range(26)]; en(c, 768, 2060, 2.5, lambda: persona(c, dict(boca='rie', ceja=8, ladea=-5, **BR), 'suegra'))
    return img('arte_suegra', f, 1536, 1920)
for n, f in (('perro', arte_perro), ('fam', arte_fam), ('luna', GF.arte_luna), ('clasico', GF.arte_clasico), ('pp', HM.arte_pp), ('sombrilla', SV.arte_sombrilla), ('suegra', arte_suegra)):
    r = f(); r = K.CACHE.get('arte_' + n, r) if r is None else r; a = r.toarray(colorType=RGBA); Image.fromarray(a).convert('RGB').resize((1000, 1250), Image.LANCZOS).save(O / f'arte_{n}.webp', quality=94); print('arte', n)

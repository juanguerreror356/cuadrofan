"""Elenco de hinchas del fútbol colombiano, con fondo transparente. Uso: python3 tools/personajes_fpc.py CARPETA  ->  CARPETA/NOMBRE_POSE.webp
Poses: a tranquilo, h hablando, b celebrando, c dormido, y las propias de cada uno."""
import sys, pathlib
import elenco, historias_mudas
from historias_mudas import *
O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); PIEL = elenco.PM
MORENA = ((226, 164, 118), (190, 124, 82), (142, 86, 56)); NEGRA = ((166, 108, 78), (124, 74, 52), (84, 48, 36)); TRIG = ((246, 194, 152), (222, 158, 114), (180, 114, 78))
def cam(a, b, c_, l): return (a, b, c_, l)
AZ = cam((84, 132, 250), (30, 72, 208), (16, 42, 140), (8, 20, 80)); RO = cam((250, 92, 92), (216, 34, 46), (150, 14, 34), (76, 4, 20)); BLN = cam((255, 255, 255), (244, 244, 246), (206, 206, 214), (70, 60, 70)); VE = cam((60, 176, 104), (18, 124, 66), (8, 82, 44), (2, 44, 24)); AM = cam((255, 228, 96), (248, 200, 24), (208, 150, 10), (96, 60, 0))
NEG = ((74, 62, 66), (44, 34, 38), (24, 18, 22), (12, 8, 10)); CAF = elenco.CAFE; CAS = ((176, 116, 72), (128, 76, 46), (84, 46, 30), (44, 22, 16)); GR = elenco.GRIS
E_ = elenco.ESTILO
E_['profe'] = dict(pelo='mono', cab=((178, 150, 140), (132, 104, 100), (88, 66, 68), (46, 32, 36)), ropa=((126, 196, 180), (66, 146, 132), (34, 98, 92), (10, 50, 48)), gafas=1, mujer=1, arrugas=1, cejas=(80, 58, 60))
E_['h_el'] = dict(pelo='corto', cab=CAF, ropa=AZ, corta=1, cejas=(40, 24, 22)); E_['h_barba'] = dict(E_['h_el'], barba=1, cab=NEG); E_['h_ella'] = dict(pelo='largo', cab=NEG, ropa=RO, corta=1, mujer=1, cejas=(36, 22, 22)); E_['h_mono'] = dict(pelo='largo', cab=CAS, ropa=AM, corta=1, mujer=1, cejas=(90, 52, 34)); E_['h_papa'] = dict(pelo='corto', cab=((150, 140, 142), (104, 96, 100), (66, 60, 66), (34, 28, 34)), ropa=RO, corta=1, bigote=1, arrugas=1, cejas=(74, 66, 70)); E_['h_abu'] = dict(pelo='calva', cab=GR, ropa=BLN, corta=1, bigote=1, arrugas=1, cejas=(214, 212, 220))
RJ, BL_, VD, AZ_, AM_ = (220, 36, 48), (255, 255, 255), (22, 134, 72), (34, 78, 214), (252, 206, 30); VT = (122, 20, 40)
U = dict(millos=('h_barba', TRIG, dict(ropa=AZ, cuello=BL_, pintura=(AZ_, BL_))), nal=('h_el', PIEL, dict(ropa=BLN, cuello=VD, franja=VD, pintura=(VD, BL_))), ame=('h_ella', MORENA, dict(ropa=RO, cuello=BL_, pintura=(RJ, RJ))), jun=('h_el', NEGRA, dict(ropa=BLN, cuello=(24, 40, 110), franja=RJ, pintura=(RJ, BL_), vuel=1)), sfe=('h_papa', PIEL, dict(ropa=RO, cuello=BL_)), cali=('h_el', MORENA, dict(ropa=VE, cuello=BL_, pintura=(BL_, VD))), buc=('h_mono', TRIG, dict(ropa=AM, cuello=VD, pintura=(AM_, VD))),
 hija=('h_ella', PIEL, dict(ropa=RO, cuello=BL_)), nieto=('h_el', NEGRA, dict(ropa=BLN, cuello=(24, 40, 110), franja=RJ)), abu=('h_abu', NEGRA, dict(ropa=BLN, cuello=(24, 40, 110), franja=RJ, vuel=1)), profe=('profe', PIEL, {}))
def vueltiao(c, e):
    hx, hy = e.get('cab', (0, 0)); c.save(); c.translate(hx, -452 + hy); c.rotate(e.get('ladea', 0)); c.translate(0, -128); T_, K_ = (246, 226, 176), (44, 30, 26)
    ala = lambda r, q: skia.Rect.MakeLTRB(-r, -122 - q, r, -122 + q)
    for r, q, col in ((214, 50, K_), (207, 45, T_), (188, 38, K_), (176, 33, T_), (160, 27, K_), (150, 23, T_)): c.drawOval(ala(r, q), rell(col))
    co = curva([(-104, -120), (-100, -210), (-62, -258), (0, -246), (62, -258), (100, -210), (104, -120), (0, -96)]); forma(c, co, degr((-100, 0), (100, 0), [(255, 240, 196), (240, 214, 158), (200, 168, 116)]), 6, K_); recorte(c, co)
    for y, g in ((-126, 22), (-166, 11), (-196, 18), (-230, 8)): c.drawPath(curva([(-120, y), (0, y + 20), (120, y)], False), trazo(g, K_))
    for x in range(-100, 110, 25): forma(c, curva([(x - 8, -122 + 18 * (1 - (x / 110) ** 2)), (x, -132 + 18 * (1 - (x / 110) ** 2)), (x + 8, -122 + 18 * (1 - (x / 110) ** 2)), (x, -112 + 18 * (1 - (x / 110) ** 2))]), rell(T_), 0)
    c.restore(); c.restore()
def saca(n, f):
    s = skia.Surface.MakeRaster(skia.ImageInfo.MakeN32Premul(1500, 1500)); c = s.getCanvas(); c.clear(0); c.translate(750, 1430); c.scale(1.5, 1.5); f(c)
    I = Image.fromarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType), 'RGBA'); I = I.crop((90, 0, 1410, 1500)); I.thumbnail((792, 900), Image.LANCZOS); I.save(O / f'{n}.webp', quality=92)      # todas del mismo tamaño: se cambian sin saltos
Q = dict(mano_i=(-96, -44), mano_d=(96, -44)); B = dict(mano_i=(-300, -640, -20, 'puno'), mano_d=(300, -640, 20, 'puno')); LEV = dict(mano_i=(-96, -44), mano_d=(250, -680, 6, 'abierta'))
POSES = dict(a=dict(boca='sonrie', ladea=-3, **Q), h=dict(boca='rie', habla=.8, ladea=3, **LEV), k=dict(boca='sonrie', ladea=3, **LEV), b=dict(boca='rie', feliz=1, ladea=5, **B), g=dict(boca='grita', habla=1, ladea=-4, ojo=1.05, ceja=8, **B), c=dict(boca='recta', ojo=0, ladea=14, **Q), r=dict(boca='recta', ojo=.5, ceja=-6, ceja_inc=10, ladea=-3, **Q), o=dict(boca='o', ojo=1.08, ceja=14, ladea=0, **Q), e=dict(boca='grita', habla=.7, ceja=-10, ceja_inc=24, ladea=-6, mano_i=(-96, -44), mano_d=(330, -520, 60, 'puno')), l=dict(boca='tiembla', ojo=.8, llanto=1, lagrima=.55, ceja=6, ceja_inc=-16, ladea=5, **Q),
 v=dict(boca='grita', habla=.9, ladea=6, ojo=.9, mano_i=(-150, -470, 30, 'abierta'), mano_d=(150, -470, -30, 'abierta')))
HACE = dict(millos='ahkbc', nal='ahkbc', ame='ahkbr', jun='ahkb', sfe='ahkb', cali='ahkbr', buc='ahkbl', hija='akhbr', nieto='ahkbvor', abu='acgbolr', profe='ahr')
for n, (q, piel, m) in U.items():
    for p in HACE[n]:
        elenco.PM = piel; e = {**POSES[p], **{k: v for k, v in m.items() if k != 'vuel'}}
        if n == 'profe' and p == 'h': e.update(mano_d=(260, -560, 20, 'puno'), boca='grita', habla=.7)
        if n == 'profe': e['parp'] = (240, 184, 146)
        e['parp'] = piel[1]; saca(f'{n}_{p}', lambda c: (persona(c, e, q), vueltiao(c, e) if m.get('vuel') else None))
# hinchas de Santa Fe con su camiseta de mangas blancas, papá regañando y llorando
for p in 'aeblr': elenco.PM = PIEL; e = {**POSES[p], 'ropa': RO, 'cuello': BL_, 'parp': PIEL[1]}; saca(f'papa_{p}', lambda c: persona(c, e, 'h_papa'))
NJ0 = elenco.NJ; elenco.NJ = ((212, 208, 214), (160, 156, 168), (104, 100, 116), (48, 44, 58))
def bufanda(c, e):
    forma(c, curva([(-92, -300), (0, -268), (92, -300), (98, -256), (0, -220), (-98, -256)]), rell(VT), 6, (50, 4, 16))
    for x in (-62, -20, 24, 64): c.drawLine(x, -290 + abs(x) * -.12 + 18, x + 6, -240 + abs(x) * -.2 + 8, trazo(13, AM_))
    forma(c, curva([(20, -250), (70, -256), (84, -120), (34, -112)]), rell(VT), 6, (50, 4, 16)); [c.drawLine(32 + i * 3, -210 + i * 34, 78 + i * 3, -214 + i * 34, trazo(13, AM_)) for i in range(3)]
for p, m in (('a', dict(ojo=.5, rendija=.15)), ('c', dict(ojo=0)), ('h', dict(ojo=.6, rendija=.2, boca=1, ladea=-4)), ('b', dict(ojo=1, rendija=.5, ladea=6))): saca(f'gatotol_{p}', lambda c: (c.scale(1.35, 1.35), michi(c, m), bufanda(c, m)))
elenco.NJ = NJ0
# segundo elenco: las siete historias que faltaban
POSES.update(w=dict(boca='rie', feliz=0, ladea=3, ceja=8, mano_i=(-330, -330, -60, 'abierta'), mano_d=(330, -330, 60, 'abierta')), z=dict(boca='sonrie', ojo=0, feliz=1, ladea=9, mano_i=(30, -250, 60), mano_d=(-30, -190, -60)), y=dict(boca='sonrie', ojo=0, feliz=1, ladea=-9, mano_i=(-60, -300, 40), mano_d=(200, -420, 50, 'abierta')), t=dict(boca='tiembla', ojo=.9, ceja=8, ceja_inc=-14, **Q))
VTO = cam((168, 40, 64), (122, 20, 40), (80, 8, 26), (36, 2, 12)); JEAN = cam((110, 150, 196), (70, 108, 158), (42, 70, 112), (18, 32, 60)); MOST = cam((250, 206, 120), (228, 168, 70), (178, 118, 40), (84, 50, 14)); ROSA = cam((250, 170, 180), (228, 118, 138), (176, 74, 100), (84, 24, 44))
E_['c_ella'] = dict(pelo='largo', cab=CAF, ropa=ROSA, mujer=1, cejas=(50, 30, 26)); E_['c_el'] = dict(pelo='corto', cab=CAS, ropa=JEAN, cejas=(80, 48, 32)); E_['h_tio'] = dict(pelo='calva', cab=NEG, ropa=AM, corta=1, bigote=1, cejas=(50, 36, 34)); E_['c_sueg'] = dict(E_['suegra']) if 'suegra' in E_ else dict(E_['profe'])
U2 = dict(tol=('h_barba', TRIG, dict(ropa=VTO, cuello=AM_)), esposa=('c_ella', PIEL, {}), amen=('h_barba', TRIG, dict(ropa=RO, cuello=BL_, pintura=(RJ, BL_))), calin=('h_ella', TRIG, dict(ropa=VE, cuello=BL_)), novio=('c_el', PIEL, {}), abubuc=('h_abu', TRIG, dict(ropa=AM, cuello=VD)), papabuc=('h_papa', TRIG, dict(ropa=AM, cuello=VD)), millosa=('h_ella', PIEL, dict(ropa=AZ, cuello=BL_)), sueg=('c_sueg', PIEL, {}), papan=('h_papa', PIEL, dict(ropa=BLN, cuello=VD, franja=VD)), nino=('h_el', PIEL, dict(ropa=BLN, cuello=VD, franja=VD)), papac=('h_papa', TRIG, dict(ropa=AM, cuello=(20, 50, 130))), tio=('h_tio', MORENA, dict(ropa=AM, cuello=(20, 50, 130))))
HACE2 = dict(tol='abkhzr', esposa='ahrwotl', amen='ablrkt', calin='abrho', novio='ahrto', abubuc='acbl', papabuc='abrl', millosa='abro', sueg='aohr', papan='ahkr', nino='abckho', papac='abrelzy', tio='abrelyz')
for n, (q, piel, m) in U2.items():
    for p in HACE2[n]: elenco.PM = piel; e = {**POSES[p], **m, 'parp': piel[1]}; saca(f'{n}_{p}', lambda c: persona(c, e, q))
# tercer elenco: récords por equipo
GRC = cam((176, 160, 156), (128, 112, 112), (84, 72, 76), (40, 32, 36)); E_['h_mama'] = dict(E_['c_ella'], cab=GRC, arrugas=1, ropa=cam((150, 214, 226), (92, 168, 190), (52, 116, 142), (16, 56, 76))); E_['h_gaf'] = dict(E_['h_ella'], gafas=1); E_['h_abuela'] = dict(E_['c_sueg'], corta=1); MARINO = (24, 40, 110)
U3 = dict(pamer=('h_papa', TRIG, dict(ropa=RO, cuello=BL_)), mamer=('h_mama', PIEL, {}), abuaj=('h_abuela', NEGRA, dict(ropa=BLN, cuello=MARINO, franja=RJ)), sfn=('h_el', PIEL, dict(ropa=RO, cuello=BL_)), dimn=('h_el', TRIG, dict(ropa=RO, cuello=MARINO)), dimj=('h_barba', TRIG, dict(ropa=RO, cuello=MARINO)), dimp=('h_papa', TRIG, dict(ropa=RO, cuello=MARINO)), dimm=('h_gaf', PIEL, dict(ropa=RO, cuello=MARINO)), dimh=('h_ella', PIEL, dict(ropa=RO, cuello=MARINO)))
HACE3 = dict(pamer='abhkcz', mamer='aherbo', abuaj='aheb', sfn='abko', dimn='abo', dimj='abr', dimp='ablr', dimm='abhkr', dimh='abo')
CREMA = cam((250, 238, 214), (228, 206, 170), (176, 150, 116), (84, 64, 48)); VINO = cam((196, 78, 88), (152, 44, 58), (104, 24, 40), (48, 8, 20))
E_['c_hija'] = dict(E_['c_ella'], cab=NEG, ropa=CREMA, cejas=(36, 22, 22)); E_['c_mama'] = dict(E_['h_mama'], pelo='mono', cab=CAF, ropa=VINO, cejas=(60, 36, 30)); U3.update(hijam=('c_hija', PIEL, {}), mamac=('c_mama', PIEL, {})); HACE3.update(hijam='ahbloryk', mamac='ahbklyo')
for n, (q, piel, m) in U3.items():
    for p in HACE3[n]: elenco.PM = piel; e = {**POSES[p], **m, 'parp': piel[1]}; saca(f'{n}_{p}', lambda c: persona(c, e, q))
elenco.PM = PIEL; NE0 = elenco.NE; elenco.NE = ((252, 214, 140), (232, 176, 92), (190, 126, 56), (92, 54, 18))
def panuelo(col):
    def f(c): forma(c, curva([(-66, -286), (0, -262), (66, -286), (40, -230), (0, -176), (-40, -230)]), rell(col), 6, (20, 30, 40))
    return f
for n, col in (('goldnal', VD), ('goldmil', (30, 72, 208))):
    for p, m in (('a', dict(ladea=-4, oreja=2)), ('b', dict(ladea=6, boca=.9, oreja=12)), ('c', dict(ojo=0, ladea=-14, oreja=-6))): saca(f'{n}_{p}', lambda c: (c.scale(1.45, 1.45), teckel(c, m), panuelo(col)(c)))
elenco.NE = NE0; print(len(list(O.glob('*.webp'))))

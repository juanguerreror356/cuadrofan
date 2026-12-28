#!/usr/bin/env python3
"""Mercado Libre: fotos, copia de seguridad y cambios de título y descripción.

  fotos            (archivo) arma 3 fotos de 1200 × 1200 por publicación (portada limpia, en la casa, kit completo)
  leer             guarda una copia completa de la tienda antes de tocar nada
  plan             muestra qué cambiaría; no cambia nada
  buscan           solo lee: lo que más busca la gente y los datos que admite la ficha
  medir            solo lee: calidad, qué falta, diagnóstico de fotos y costo de envío
  aplicar ID... [--dias N]  título, ficha, descripción y días de elaboración (o «todas»); no toca fotos, precio ni cantidad
  pausar ID...   y   activar ID...
  volver ID        deja una publicación como estaba en la copia

El permiso va en Network secrets del entorno (host api.mercadolibre.com, header Authorization); aquí nunca se escribe.
Las carpetas de trabajo quedan en revision_privada/mercado_libre, que no va a git."""
import json, os, re, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
R = Path(__file__).resolve().parent.parent; O = R / 'revision_privada/mercado_libre'; API = os.environ.get('ML_API', 'https://api.mercadolibre.com')
# publicación: diseño de portada, segundo diseño, kit. None = falta una foto sin escudos ni marcas
FOTOS = {'MCO4446603566': ('B-CF-060', 'H-globo-golden', 'globo-golden'), 'MCO2247957595': ('B-CF-116', 'B-CF-013', 'globo-golden'), 'MCO2247979253': ('B-CF-110', 'B-CF-038', 'globo-golden'),
 'MCO2247954169': ('H-globo-golden', 'B-CF-077', 'globo-golden'), 'MCO2248004581': ('B-CF-051', 'B-CF-038', 'globo-golden'), 'MCO2185348375': ('B-CF-112', 'B-CF-053', 'globo-golden'),
 'MCO2247980823': ('H-picnic-monserrate', 'B-CF-012', 'picnic-monserrate'), 'MCO2247981513': ('B-CF-053', 'H-noche-gamer-pareja', 'picnic-monserrate'), 'MCO4446225768': ('H-pareja-brindis', 'B-CF-018', 'picnic-monserrate'),
 'MCO4643384998': ('B-CF-052', 'B-CF-122', 'picnic-monserrate'), 'MCO4449575840': ('B-CF-065', 'B-CF-114', 'picnic-monserrate'),
 'MCO4449824586': None, 'MCO2209154071': None, 'MCO2207701073': None, 'MCO2207694679': None, 'MCO4496492868': None}


def fotos():
    import escenas
    arte = lambda d: Image.open(R / 'web_preview' / escenas.CAT[d]['art'].lstrip('/')).convert('RGB')
    def lienzo(L):      # piezas sobre blanco con sombra suave, sin letreros ni logos: lo pide Mercado Libre
        im = Image.new('RGB', (1200, 1200), 'white'); s = Image.new('L', im.size, 0)
        for p, x, y in L: s.paste(90, (x + 6, y + 14, x + p.width + 6, y + p.height + 14))
        im.paste((70, 66, 60), (0, 0), s.filter(ImageFilter.GaussianBlur(16)))
        for p, x, y in L: im.paste(p, (x, y))
        return im
    for i, v in FOTOS.items():
        if not v: continue
        d = O / 'fotos' / i; d.mkdir(parents=True, exist_ok=True); a, b, k = v
        m = escenas.marco(arte(a), 900, (255, 255, 255)); lienzo([(m, (1200 - m.width) // 2, (1200 - m.height) // 2)]).save(d / '1.jpg', quality=92)
        m = escenas.marco(arte(b), 900, (255, 255, 255)); lienzo([(m, (1200 - m.width) // 2, (1200 - m.height) // 2)]).save(d / '3.jpg', quality=92)
        q = next((p for p in (R / 'web_preview/assets/escenas').glob(f'*-{a}.webp') if not p.name.startswith('portada')), None)
        if q: Image.open(q).convert('RGB').resize((1200, 1200), Image.LANCZOS).save(d / '2.jpg', quality=92)
        m = escenas.marco(arte('H-' + k), 640, (255, 255, 255)); h = [Image.open(R / f'web_preview/assets/images-kit-art-{k}-{n}.webp').convert('RGB').resize((400, 400), Image.LANCZOS) for n in ('stickers', 'colorear')]
        lienzo([(m, 40, (1200 - m.height) // 2), (h[0], 740, 170), (h[1], 740, 630)]).save(d / '4.jpg', quality=92)
        print(i, sorted(p.name for p in d.glob('*.jpg')))


def pide(ruta, metodo='GET', datos=None, archivo=None):
    c, h = None, {'Accept': 'application/json'}
    if archivo: b = uuid.uuid4().hex; c = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{archivo.name}"\r\nContent-Type: image/jpeg\r\n\r\n').encode() + archivo.read_bytes() + f'\r\n--{b}--\r\n'.encode(); h['Content-Type'] = f'multipart/form-data; boundary={b}'
    elif datos is not None: c = json.dumps(datos, ensure_ascii=False).encode(); h['Content-Type'] = 'application/json'
    try: return json.load(urllib.request.urlopen(urllib.request.Request(API + ruta, data=c, method=metodo, headers=h), timeout=60))
    except urllib.error.HTTPError as e: raise SystemExit(f'{metodo} {ruta}: {e.code} {e.read().decode()[:400]}')


def leer():
    yo = pide('/users/me')['id']; ids, off = [], 0
    while True:
        r = pide(f'/users/{yo}/items/search?limit=50&offset={off}'); ids += r['results']; off += 50
        if off >= r['paging']['total']: break
    d = O / 'copias' / time.strftime('%Y%m%d_%H%M%S'); d.mkdir(parents=True, exist_ok=True)
    for i in ids:
        x = pide(f'/items/{i}')
        try: x['_descripcion'] = pide(f'/items/{i}/description').get('plain_text', '')
        except SystemExit: x['_descripcion'] = ''
        (d / f'{i}.json').write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding='utf-8')
        print(i, x['status'], x.get('sold_quantity'), 'ventas', x['price'], len(x.get('pictures', [])), 'fotos |', x['title'])
    print(len(ids), 'publicaciones guardadas en', d.name)


def copia(k=-1):      # -1: la última lectura; 0: la primera, que es como estaba la tienda
    c = sorted((O / 'copias').glob('*'))
    if not c: raise SystemExit('Primero corre: leer')
    return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in c[k].glob('*.json')}


# Una publicación por diseño: título, tema y modelo distintos para que Mercado Libre no las agrupe como variantes (decisión de Sebastián, 28 dic 2026).
# El título va sin «Blanco»: el color se agrega solo al final. Título, tema, modelo, primera frase, frase con lo que la gente busca, para quién es.
NUEVO = {
 'MCO2247957595': ('Cuadro Personalizado Con Fotos Niño Y Perro 20x25 Cm', 'Mascota', 'Niño Y Perro', 'Uno hace el gol y el otro se lleva el balón. Tu hijo y su perro, por fin en el mismo equipo.', 'Cuadro personalizado de niño con su perro', 'cumpleaños de niños, decorar su cuarto y familias con mascota'),
 'MCO2248004581': ('Cuadro Personalizado Con Fotos Mamá Y Perro 20x25 Cm', 'Mascota', 'Mamá Y Su Perro', 'Mamá no quería perro. Hoy él duerme en toda la cama y ella en la orillita. Aquí los pusimos a bailar.', 'Cuadro personalizado de mamá con su mascota', 'Día de la Madre, cumpleaños de mamá y amantes de los perros'),
 'MCO2247979253': ('Cuadro Personalizado Con Fotos Perro Husky 20x25 Cm', 'Mascota', 'Perro En La Nieve', 'En la casa le tiene miedo a la licuadora. En el cuadro cruza la nieve contigo como si nada.', 'Cuadro de perro personalizado, sea husky o de cualquier raza', 'dueños de husky, amantes de los perros y regalos de cumpleaños'),
 'MCO2247954169': ('Cuadro Personalizado Con Fotos Perro Golden 20x25 Cm', 'Mascota', 'Paseo Con Golden', 'Le dices que van a salir y ya te está esperando en la puerta. Ese paseo, en un cuadro hecho con sus fotos.', 'Cuadro de perro personalizado, sea golden o de cualquier raza', 'dueños de golden, amantes de los perros y decoración del hogar'),
 'MCO4446603566': ('Retrato De Mascota Personalizado Con Fotos 20x25 Cm', 'Mascota', 'Retrato De Mascota', 'Tú y tu perro corriendo juntos, con sus manchas, sus orejas y su cara de siempre.', 'Retrato de mascota personalizado, de perro o de gato', 'recordar a tu mascota, regalar a quien la quiere y decorar la sala'),
 'MCO2185348375': ('Cuadro Personalizado Con Fotos De Mascota 20x25 Cm', 'Mascota', 'Tú Y Tu Mascota', '¿Quién saca a pasear a quién? Cuéntanos esa historia de tu mascota y la volvemos un cuadro.', 'Cuadro personalizado de mascota y su dueño', 'cumpleaños, Amor y Amistad y amantes de las mascotas'),
 'MCO2247888551': ('Regalo Amante De Perros Cuadro Personalizado 20x25 Cm', 'Mascota', 'Regalo Amantes De Perros', 'Para quien tiene más fotos del perro que de la familia. Dibujamos a los dos caminando por la ciudad que escojas.', 'Regalo para amantes de los perros: un cuadro personalizado', 'cumpleaños, regalo de amiga, de novia o de quien vive para su perro'),
 'MCO2247981513': ('Cuadro Personalizado Pareja Con Mascota 20x25 Cm', 'Pareja', 'Pareja Con Mascota', 'Uno parpadea, el otro sale cortado y el perro mira para otro lado. Aquí por fin salen bien los tres.', 'Cuadro personalizado de pareja con su mascota', 'aniversario, casa nueva y parejas con perro o gato'),
 'MCO2247980823': ('Cuadro Personalizado Con Fotos Pareja Hincha 20x25 Cm', 'Pareja', 'Pareja De Hinchas', 'Cada uno con su color, pero en el mismo cuadro. Para la pareja que discute el domingo y se contenta el lunes.', 'Cuadro personalizado de pareja de hinchas de fútbol', 'aniversario, regalo para novio futbolero y parejas de equipos distintos'),
 'MCO4446225768': ('Cuadro Personalizado Con Fotos Para Pareja 20x25 Cm', 'Pareja', 'Retrato De Pareja', 'Uno escoge la película y el otro se duerme a los diez minutos. Los dibujamos en la escena que más se les parezca.', 'Cuadro personalizado para parejas', 'regalo para novio o novia, San Valentín y Amor y Amistad'),
 'MCO4449824586': ('Regalo Aniversario Cuadro De Pareja Con Foto 20x25 Cm', 'Pareja', 'Aniversario Viajes', 'El viaje en que se perdieron, el del aguacero y el que repetirían mañana: todos en un solo cuadro.', 'Regalo de aniversario para pareja: un cuadro personalizado con sus viajes', 'aniversario de novios o de casados y parejas viajeras'),
 'MCO4643384998': ('Cuadro Personalizado Con Fotos Mamá E Hija 20x25 Cm', 'Familia', 'Mamá E Hija', 'Mamá toma todas las fotos y por eso no sale en ninguna. Aquí va contigo, de la mano.', 'Cuadro personalizado de mamá e hija', 'Día de la Madre, cumpleaños de mamá y recuerdos de familia'),
 'MCO2373567269': ('Regalo Para Abuela Cuadro Personalizado 20x25 Cm', 'Familia', 'Abuela Y Nietos', 'La abuela con sus nietos en un solo abrazo, aunque cada uno esté en una foto distinta.', 'Regalo para abuela: un cuadro personalizado con sus nietos', 'cumpleaños de la abuela, Día de la Madre y reuniones de familia'),
 'MCO4496492868': ('Cuadro Personalizado Con Fotos Niño Fútbol 20x25 Cm', 'Fútbol', 'Niño Futbolista', 'En la sala ya ganó como tres finales. Ahora tu hijo levanta la copa, en un cuadro hecho con sus fotos.', 'Cuadro personalizado de niño futbolista', 'cumpleaños de niños, Día del Niño y decorar su cuarto'),
 'MCO2207694679': ('Cuadro Personalizado Con Fotos De Fútbol 20x25 Cm', 'Fútbol', 'Tú En La Cancha', 'Ese partido lo has jugado mil veces en la cabeza. Aquí por fin sales en la cancha.', 'Cuadro personalizado de fútbol', 'cumpleaños, regalo para novio y amantes del fútbol'),
 'MCO2209154071': ('Cuadro Personalizado Futbolista Con Foto 20x25 Cm', 'Fútbol', 'Celebración En La Cancha', 'De la tribuna a la cancha, sin pasar por el entrenamiento. Tú, celebrando en tu propio cuadro.', 'Cuadro personalizado de futbolista con tu cara', 'regalo para hombre, para hermano y para el que juega los domingos'),
 'MCO4449575840': ('Regalo Para Hincha De Fútbol Cuadro Con Foto 20x25 Cm', 'Fútbol', 'Regalo Para Hincha', 'El que grita cada gol como si lo hubiera hecho él, ahora sí está en la foto de la celebración.', 'Regalo para hincha de fútbol: un cuadro personalizado', 'Día del Padre, cumpleaños y el fanático de la casa'),
 'MCO2207701073': ('Cuadro Decorativo Fútbol Personalizado Fotos 20x25 Cm', 'Fútbol', 'Después Del Partido', 'Sentado en el césped, después del partido que siempre te imaginaste. Lo hacemos con tus fotos.', 'Cuadro decorativo de fútbol personalizado', 'decorar el cuarto, la oficina o el rincón de ver los partidos'),
 'MCO2210372203': ('Cuadro Personalizado De Hincha Con Tus Fotos 20x25 Cm', 'Fútbol', 'Hincha En El Estadio', 'Para el que no falta a un partido y todavía no tiene una buena foto en el estadio.', 'Cuadro personalizado de hincha en el estadio', 'regalo para papá futbolero, amigos de tribuna y cumpleaños')}
# Decisión de Sebastián (28 dic 2026): las cinco de fútbol se quedan activas. No se tocan sus fotos ni sus diseños.
FUTBOL = ['MCO2207694679', 'MCO2209154071', 'MCO4449575840', 'MCO2207701073', 'MCO2210372203']
# Dos tenían el paquete mal (130 cm y 5 kg: $25.200 de envío; 61 cm y 1,5 kg). Se usa el que ya declara la de mamá e hija; confirmar con un cuadro empacado.
PAQUETE = {i: {'SELLER_PACKAGE_HEIGHT': '33 cm', 'SELLER_PACKAGE_WIDTH': '27 cm', 'SELLER_PACKAGE_LENGTH': '5 cm', 'SELLER_PACKAGE_WEIGHT': '687 g'} for i in ('MCO2247981513', 'MCO4496492868')}
CUERPO = """{clave}, hecho con tus fotos. Mide 20 x 25 cm aprox. y trae marco blanco y vidrio.
Ves la ilustración antes de imprimir y puedes pedir hasta 2 ajustes sin costo.
Trae 2 hojas para colorear, stickers y empaque de regalo.

CÓMO FUNCIONA
1. Haces la compra.
2. Nos mandas las fotos y la idea por los mensajes de tu compra. Sirven las del celular, aunque cada uno salga en una distinta.
3. Te mostramos la ilustración por ahí mismo.
4. Cuando la apruebas, la imprimimos, la enmarcamos y la despachamos.

QUÉ FOTOS SIRVEN
Una por persona o mascota, con la cara visible y buena luz. El fondo no importa.

IDEAL PARA
Regalo personalizado para {ideal}.

BUENO SABER
Ilustramos con ayuda de inteligencia artificial. Nosotros escogemos y corregimos el resultado, y tú lo apruebas. Es una ilustración, no una foto retocada. Las imágenes de esta publicación son ejemplos: el tuyo se hace con tus fotos."""


def atr(x, k): return next((a.get('value_name') for a in x['attributes'] if a['id'] == k), None)


def cambios(x, i, dias=None):
    t, tema, modelo, d, clave, ideal = NUEVO[i]; q = {}; d = d + '\n\n' + CUERPO.format(clave=clave, ideal=ideal) + ('\nEs una ilustración de hincha: no es un producto oficial de ningún club ni jugador.' if i in FUTBOL else '')
    if t != x.get('family_name') and not x.get('sold_quantity'): q['family_name'] = t
    F = {'COLOR': 'Blanco', 'FRAME_COLOR': 'Blanco', 'BRAND': 'CuadroFan', **PAQUETE.get(i, {})}
    if not atr(x, 'GTIN') and not atr(x, 'EMPTY_GTIN_REASON'): F['EMPTY_GTIN_REASON'] = 'El producto no tiene código registrado'
    A = [{'id': k, 'value_name': v} for k, v in (*F.items(), ('PAINTING_THEME', tema), ('MODEL', modelo), ('HEIGHT', '25 cm'), ('WIDTH', '20 cm')) if atr(x, k) != v]
    if A: q['attributes'] = A
    if dias: q['sale_terms'] = [{'id': z['id'], 'value_name': z['value_name']} for z in x.get('sale_terms', []) if z['id'] != 'MANUFACTURING_TIME'] + [{'id': 'MANUFACTURING_TIME', 'value_name': f'{dias} días'}]
    if d != x['_descripcion'].strip(): q['descripcion'] = d
    return q


def plan(ids=()):
    C = copia()
    for i in ids or NUEVO:
        q = cambios(C[i], i); print(f"{i}  {C[i]['title']}\n      → {NUEVO[i][0]} Blanco | cambia: {', '.join(q) or 'nada'}")


def guarda(i, q):
    q = dict(q); d = q.pop('descripcion', None); t = q.pop('family_name', None)
    if t: pide(f'/items/{i}/family_name', 'PUT', {'family_name': t})      # el título va por su propia ruta
    if q: pide(f'/items/{i}', 'PUT', q)
    if d is not None: pide(f'/items/{i}/description?api_version=2', 'PUT', {'plain_text': d})


def aplicar(ids, dias=None):
    if not ids: raise SystemExit('Nombra las publicaciones, o escribe: todas')
    C = copia()
    for i in (NUEVO if ids == ['todas'] else ids):
        q = cambios(C[i], i, dias); guarda(i, q); y = pide(f'/items/{i}'); d = pide(f'/items/{i}/description')['plain_text'].strip()
        ok = all(y[k] == C[i][k] for k in ('status', 'price', 'available_quantity')) and [p['id'] for p in y['pictures']] == [p['id'] for p in C[i]['pictures']] and ('descripcion' not in q or d == q['descripcion']) and all(atr(y, a['id']) == a['value_name'] for a in q.get('attributes', []))
        t = next((z['value_name'] for z in y.get('sale_terms', []) if z['id'] == 'MANUFACTURING_TIME'), 'sin definir')
        print(i, y['status'], '|', y['title'], '| elaboración:', t, '|', 'precio, cantidad, fotos y textos: bien' if ok else 'REVISAR')

    time.sleep(15); fam = {}      # el grupo se recalcula unos segundos después
    for i in NUEVO: fam.setdefault(pide(f'/items/{i}').get('family_id'), []).append(i)
    print('agrupadas:', [v for v in fam.values() if len(v) > 1] or 'ninguna')



# Publicaciones creadas con diseños del catálogo: diseño -> (título, tema, modelo, primera frase, clave, ideal para)
CATALOGO = {
    'B-CF-060': ('Cuadro Gato Personalizado Con Fotos 20x25 Cm', 'Animales', 'Gato Rey', 'En la casa manda el gato. Ya era hora de que tuviera su retrato oficial.', 'Cuadro de gato personalizado', 'amantes de los gatos, cumpleaños, o para el que dice que el gato no es el consentido'),
    'B-CF-110': ('Cuadro De Gato Astronauta Personalizado 20x25 Cm', 'Animales', 'Gato Astronauta', 'A las tres de la mañana sale corriendo por toda la casa. Ahora sabemos a dónde iba.', 'Cuadro personalizado de gato astronauta', 'amantes de los gatos, cuarto de niños y cumpleaños'),
    'B-CF-038': ('Regalo Amante De Los Gatos Cuadro Con Foto 20x25 Cm', 'Animales', 'Persona Y Gato', 'Él lee, el gato duerme y nadie se mueve hasta que el gato diga.', 'Cuadro personalizado de persona y gato', 'amantes de los gatos, lectores y cumpleaños'),
    'B-CF-068': ('Regalo Perro Adoptado Cuadro Personalizado 20x25 Cm', 'Animales', 'Perro Adoptado', 'Dicen que lo rescataste. Los dos saben que fue al revés.', 'Cuadro personalizado de perro adoptado', 'celebrar una adopción, amantes de los perros y recuerdos de mascota'),
    'B-CF-073': ('Regalo Para Hermana O Amiga Cuadro Con Foto 20x25 Cm', 'Familia', 'Hermanas', 'Para la que sale en todas tus fotos y sabe todas las historias.', 'Cuadro personalizado para hermanas o amigas', 'hermana, mejor amiga, cumpleaños o recuerdo de un viaje'),
    'B-CF-114': ('Cuadro Familiar Personalizado Con Fotos 20x25 Cm', 'Familia', 'Familia', 'Por fin salen todos, hasta el que siempre toma la foto.', 'Cuadro familiar personalizado', 'mamá, papá, aniversario o familias que viven lejos'),
    'B-CF-122': ('Regalo Cumpleaños Cuadro Personalizado Foto 20x25 Cm', 'Familia', 'Cumpleaños', 'La torta dura una tarde. El cuadro se queda en la pared.', 'Cuadro personalizado de cumpleaños', 'cumpleaños de mamá, papá, hijos o pareja'),
    'H-boda-anillos': ('Regalo De Bodas Cuadro Personalizado Fotos 20x25 Cm', 'Romántico', 'Boda', 'Un regalo de matrimonio que no es otra licuadora.', 'Cuadro personalizado de bodas', 'recién casados, aniversario o pedida de mano'),
    'H-grado-familia': ('Regalo De Grado Cuadro Personalizado Foto 20x25 Cm', 'Familia', 'Grado', 'Trasnochó, lloró, se graduó. Eso merece pared.', 'Cuadro personalizado de grado', 'graduación de colegio, universidad o posgrado'),
    'H-picnic-monserrate': ('Cuadro Pareja En Bogotá Personalizado Foto 20x25 Cm', 'Romántico', 'Pareja En Bogotá', 'Ustedes dos, un cafecito y Monserrate al fondo.', 'Cuadro personalizado de pareja en Bogotá', 'novios, aniversario o alguien que extraña a Bogotá'),
    'B-CF-054': ('Regalo Casa Nueva Cuadro De Pareja Con Foto 20x25 Cm', 'Romántico', 'Casa Nueva', 'El primer cuadro para las paredes que todavía están vacías.', 'Cuadro personalizado para casa nueva', 'pareja que estrena casa o apartamento, trasteo y matrimonio'),
}

if (O / 'nichos.json').exists():      # nichos investigados el 28 dic: mismos campos
    for z in json.loads((O / 'nichos.json').read_text(encoding='utf-8')): CATALOGO[z['id']] = tuple(z[k] for k in ('titulo', 'tema', 'modelo', 'frase', 'clave', 'ideal'))

SEIS = ('portada', 'medidas', 'hoja1', 'hoja2', 'stickers', 'kit')      # sin las seis no se publica


def crear(ids, valor=79000, solo_validar=False):      # crea activas; anota cada una para no duplicarla
    from concurrent.futures import ThreadPoolExecutor
    f = O / 'nuevas' / 'creadas.json'; hechas = json.loads(f.read_text()) if f.exists() else {}
    def uno(d):
        if d in hechas: return f'{d} ya existe: {hechas[d]}'
        F = [O / 'nuevas' / f'{d}_{k}.jpg' for k in SEIS]; falta = [x.name for x in F if not x.exists()]
        if falta: return f'{d} no se publica, faltan fotos: {falta}'
        t, tema, modelo, frase, clave, ideal = CATALOGO[d]; assert len(t) <= 53, t
        q = {'family_name': t, 'category_id': 'MCO1635', 'price': valor, 'currency_id': 'COP', 'available_quantity': 50, 'buying_mode': 'buy_it_now', 'condition': 'new', 'listing_type_id': 'gold_special',
             'sale_terms': [{'id': 'WARRANTY_TYPE', 'value_name': 'Garantía del vendedor'}, {'id': 'WARRANTY_TIME', 'value_name': '7 días'}], 'shipping': {'mode': 'me2', 'free_shipping': True, 'local_pick_up': False},
             'attributes': [{'id': k, 'value_name': v} for k, v in {'BRAND': 'CuadroFan', 'MODEL': modelo, 'COLOR': 'Blanco', 'FRAME_COLOR': 'Blanco', 'PAINTING_THEME': tema, 'HEIGHT': '25 cm', 'WIDTH': '20 cm', 'INCLUDES_FRAME': 'Sí', 'WITH_GLASS': 'Sí',
                 'WITH_PHRASES': 'Sí' if d == 'H-grado-familia' else 'No', 'PANEL_TYPE': 'Panel único', 'SALE_FORMAT': 'Unidad', 'UNITS_PER_PACK': '1', 'EMPTY_GTIN_REASON': 'El producto no tiene código registrado', **PAQUETE['MCO2247981513']}.items()]}
        q['pictures'] = [{'id': pide('/pictures/items/upload', 'POST', archivo=x)['id']} for x in F]
        if solo_validar:
            try: urllib.request.urlopen(urllib.request.Request(API + '/items/validate', data=json.dumps(q).encode(), method='POST', headers={'Content-Type': 'application/json'}), timeout=60); return d + ' válida'
            except urllib.error.HTTPError as e: return f'{d} {e.code} {e.read().decode()[:900]}'
        y = pide('/items', 'POST', q); hechas[d] = y['id']; f.write_text(json.dumps(hechas, indent=1))
        pide(f"/items/{y['id']}/description", 'POST', {'plain_text': frase + '\n\n' + CUERPO.format(clave=clave, ideal=ideal)})
        return f"{d} {y['id']} {y['status']} {y['title']} {y['permalink']}"
    with ThreadPoolExecutor(3) as t: print(*t.map(uno, ids), sep='\n')


def precio(valor, ids):      # precio de lista; un descuento solo es verdadero si este precio de verdad se cobró antes
    from concurrent.futures import ThreadPoolExecutor
    def uno(i):
        a = pide(f'/items/{i}')
        if a['price'] != valor: pide(f'/items/{i}', 'PUT', {'price': valor}); time.sleep(6)
        b = pide(f'/items/{i}'); ok = b['price'] == valor and all(a[k] == b[k] for k in ('title', 'status', 'available_quantity', 'listing_type_id')) and len(a['pictures']) == len(b['pictures'])
        return f"{i} {a['price']} -> {b['price']} {'bien' if ok else 'REVISAR'}"
    with ThreadPoolExecutor(3) as t: print(*t.map(uno, ids), sep='\n')


def estado(ids, v):
    for i in ids: print(i, pide(f'/items/{i}', 'PUT', {'status': v})['status'])


def buscan():      # solo lee: lo más buscado en Colombia, en cuadros decorativos y en general
    for k in ('/MCO1635', ''): print(k or 'general', '→', [z['keyword'] for z in pide('/trends/MCO' + k)])
    print('atributos de la ficha:', [(z['id'], z['name']) for z in pide('/categories/MCO1635/attributes') if not (z.get('tags') or {}).get('read_only') and not (z.get('tags') or {}).get('hidden')])


def medir():       # solo lee: calidad, lo que falta, diagnóstico de cada foto y costo de envío que paga el vendedor
    yo = pide('/users/me')['id']; C = copia(); o = {}
    for i in C:
        if C[i]['status'] != 'active': continue
        r = {}
        for n, f in (('calidad', lambda: pide(f'/item/{i}/performance')), ('envio', lambda: pide(f'/users/{yo}/shipping_options/free?item_id={i}&verbose=true&free_shipping=true')), ('visitas', lambda: pide(f'/items/{i}/visits/time_window?last=30&unit=day').get('total_visits'))):
            try: r[n] = f()
            except SystemExit as e: r[n] = str(e)[:160]
        r['fotos'] = []
        for k, p in enumerate(C[i]['pictures']):
            try: g = pide('/moderations/pictures/diagnostic', 'POST', {'picture_id': p['id'], 'context': {'category_id': C[i]['category_id'], 'title': C[i]['title'], 'picture_type': 'other' if k else 'thumbnail'}}); r['fotos'].append([h['name'] for z in g['diagnostics'] for h in z['detections']])
            except SystemExit as e: r['fotos'].append(str(e)[:120])
        o[i] = r; c = r['calidad']; e = r['envio']
        print(i, 'calidad', c['score'] if isinstance(c, dict) else c, '| falta:', [v['key'] for z in c['buckets'] for v in z['variables'] if v['status'] == 'PENDING'] if isinstance(c, dict) else '', '| envío', e['coverage']['all_country']['list_cost'] if isinstance(e, dict) else e, '| visitas', r['visitas'], '| portada:', r['fotos'][0] or 'bien')
    (O / f"medicion_{time.strftime('%Y%m%d_%H%M')}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')


def volver(i):
    x = copia(0)[i]; guarda(i, {'family_name': x.get('family_name'), 'attributes': [{'id': k, 'value_name': atr(x, k)} for k in ('COLOR', 'FRAME_COLOR', 'BRAND', 'PAINTING_THEME', 'MODEL', 'HEIGHT', 'WIDTH', *PAQUETE['MCO2247981513'])], 'status': x['status'], 'descripcion': x['_descripcion'],
                                'sale_terms': [{'id': z['id'], 'value_name': z['value_name']} for z in x.get('sale_terms', [])] + [{'id': 'MANUFACTURING_TIME', 'value_id': None, 'value_name': None}]}); print(i, 'como estaba')


if __name__ == '__main__':
    q, a = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    dias = int(a.pop(a.index('--dias') + 1)) if '--dias' in a else None; a = [z for z in a if z != '--dias']
    {'validar': lambda: crear(a or list(CATALOGO), solo_validar=True), 'crear': lambda: crear(a or list(CATALOGO)), 'precio': lambda: precio(int(a[0]), list(NUEVO) if a[1:] == ['todas'] else a[1:]), 'fotos': fotos, 'leer': leer, 'medir': medir, 'buscan': buscan, 'plan': lambda: plan(a), 'aplicar': lambda: aplicar(a, dias), 'pausar': lambda: estado(a, 'paused'),
     'activar': lambda: estado(a, 'active'), 'volver': lambda: volver(a[0])}.get(q, lambda: print(__doc__))()

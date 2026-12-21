#!/usr/bin/env python3
"""Genera data/catalogo.json: fuente única de los 117 conceptos de CuadroFan.

Entradas: catalogo_maestro.json (histórico, 58) y data/banco_catalogo_original.json (banco, 128 archivos / 59 conceptos).
Uso: python3 tools/build_catalogo.py
Las etiquetas se infieren por reglas desde el título y el concepto; revisar a mano las marcadas en `revisar`.
"""
import json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRECIO = 79000
MARCO_NO_BLANCO = {'aventura-andina-familia', 'aventura-amanecer-mar', 'aurora-boreal-en-familia',
                   'globo-al-atardecer', 'bosque-magico-mascota'}
CAT = {'familia': 'familia', 'familias': 'familia', 'mascotas': 'mascotas', 'parejas': 'parejas', 'futbol': 'futbol'}
EQUIPOS = {  # nombre normalizado, ámbito
    'millonarios': ('Millonarios', 'colombia'), 'millonarios fc': ('Millonarios', 'colombia'),
    'santa fe': ('Independiente Santa Fe', 'colombia'), 'independiente santa fe': ('Independiente Santa Fe', 'colombia'),
    'atletico nacional': ('Atlético Nacional', 'colombia'), 'america de cali': ('América de Cali', 'colombia'),
    'junior': ('Junior de Barranquilla', 'colombia'), 'junior de barranquilla': ('Junior de Barranquilla', 'colombia'),
    'atletico bucaramanga': ('Atlético Bucaramanga', 'colombia'), 'deportivo cali': ('Deportivo Cali', 'colombia'),
    'deportes tolima': ('Deportes Tolima', 'colombia'), 'seleccion colombia': ('Selección Colombia', 'seleccion'),
    'real madrid': ('Real Madrid', 'internacional'), 'fc barcelona': ('FC Barcelona', 'internacional'),
    'arsenal': ('Arsenal', 'internacional'), 'bayern munich': ('Bayern Múnich', 'internacional'),
    'chelsea': ('Chelsea', 'internacional'), 'inter de milan': ('Inter de Milán', 'internacional'),
    'liverpool': ('Liverpool', 'internacional'), 'manchester city': ('Manchester City', 'internacional'),
    'manchester united': ('Manchester United', 'internacional'), 'psg': ('PSG', 'internacional'),
}
TILDES = {  # títulos del banco llegaron sin tildes
    'companero': 'compañero', 'companera': 'compañera', 'pequeno': 'pequeño', 'cumpleanos': 'cumpleaños',
    'cancion': 'canción', 'corazon': 'corazón', 'pasion': 'pasión', 'empezo': 'empezó', 'cafe': 'café',
    'tiburon': 'tiburón', 'Mision': 'Misión', 'tambien': 'también', 'campeon': 'campeón',
}
TITULO_FIX = {
    'Tu yo y nuestros peludos': 'Tú, yo y nuestros peludos', 'Mama mi lugar seguro': 'Mamá, mi lugar seguro',
    'Abuelos nuestro mayor tesoro': 'Abuelos, nuestro mayor tesoro', 'Mi hermana mi mejor amiga': 'Mi hermana, mi mejor amiga',
}
# (etiqueta, patrones) sobre título + concepto normalizados
REGLAS = {
    'destinatario': {
        'pareja': r'pareja|amor|beso|boda|casamos|aniversario|novi|juntos alentamos|primera-cita|donde empezo|cancion|nuestro hogar|nuestro lugar|tu yo|corazon contigo|brindis|confeti|picnic|cocinando|gamer|rojo de corazon|primer-hogar',
        'papa': r'papa|padre',
        'mama': r'mama|madre',
        'hijos': r'hijo|hija|nino|pequeno hincha|pequeno madridista|pequeno campeon|heredada|se hereda|primera vez alentando',
        'abuelos': r'abuel|generaciones',
        'hermanos': r'herman',
        'familia': r'familia|juntos somos hogar',
        'yo-mismo': r'hincha|selfi|mejor amigo|companer|mi gato|mi golden|mi pequeno peludo|rey de la casa|me rescataste',
    },
    'ocasion': {
        'aniversario': r'aniversario|brindis|cancion|beso|amor',
        'cumpleanos': r'cumple|pastel|deseo|confeti',
        'grado': r'grado|orgullo|suenos|la mejor',
        'boda': r'boda|casamos|nupcial',
        'homenaje-mascota': r'homenaje|siempre a mi lado',
        'dia-de-la-madre': r'mama|madre',
        'dia-del-padre': r'papa|padre|heredada|se hereda',
        'amor-y-amistad': r'amor|pareja|beso|corazon|amig',
        'adopcion': r'rescat|adopcion',
    },
    'mascota': {
        'perro': r'perro|golden|yorkie|pastor|bulldog|peludo|cuatro patas',
        'gato': r'gato|felin|ronroneo',
        'hamster': r'hamster',
    },
    'situacion': {
        'estadio': r'estadio|tribuna|alent|hincha|celebra|selfi|pasion|campeon|copa|gol|tunel|jugada|chilena',
        'hogar': r'hogar|casa|sofa|peliculas|cocinando|lluvia|lectura|cafe',
        'aventura': r'aventura|globo|aurora|submarin|velero|explorador|espacial|astronauta|bosque|nubes|moto|ruedas|viajer|playa|verano|bici|parque|picnic',
        'celebracion': r'cumple|grado|boda|brindis|globos|confeti|deseo|celebra',
    },
}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'\s+', ' ', s).strip()


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')


def acentuar(t):
    t = TITULO_FIX.get(t, t)
    for a, b in TILDES.items():
        t = re.sub(rf'\b{a}\b', b, t)
    return t


def etiquetar(texto, categoria):
    out = {}
    for grupo, reglas in REGLAS.items():
        out[grupo] = sorted(k for k, pat in reglas.items() if re.search(pat, texto))
    if categoria == 'mascotas' and not out['mascota']:
        out['mascota'] = ['perro']  # revisar: valor por defecto
    defecto = {'mascotas': 'amante-mascotas', 'parejas': 'pareja', 'familia': 'familia', 'futbol': 'hincha'}
    if not out['destinatario']:
        out['destinatario'] = [defecto[categoria]]
    if categoria != 'futbol':
        out['situacion'] = [t for t in out['situacion'] if t != 'estadio']
    if categoria == 'futbol' and not out['situacion']:
        out['situacion'] = ['estadio']
    return out


def equipo(raw):
    k = norm(raw)
    return EQUIPOS.get(k, (None, None)) if k else (None, None)


def main():
    hist = json.loads((ROOT / 'catalogo_maestro.json').read_text(encoding='utf-8'))['referencias']
    banco = json.loads((ROOT / 'data/banco_catalogo_original.json').read_text(encoding='utf-8'))['disenos']
    items = []
    for x in hist:
        eq, ambito = equipo(x.get('team', ''))
        enmarcada = x['kind'] != 'ilustracion'
        mock = x['image'] if enmarcada else f"/assets/banco/mockups/H-{x['id']}.webp"
        items.append({'id': 'H-' + x['id'], 'origen': 'historico', 'slug': slugify(x['title']) or x['id'],
                      'titulo': x['title'], 'categoria': CAT[x['category']], 'equipo': eq, 'ambito_futbol': ambito,
                      'imagen': None if enmarcada else x['image'], 'mockup': mock,
                      'variantes': [], 'texto_base': norm(x['title'] + ' ' + x['id']),
                      'marco_blanco': x['id'] not in MARCO_NO_BLANCO,
                      'apto_impresion': None, 'derechos_confirmados': False})
    grupos = {}
    for x in banco:
        grupos.setdefault(x['concepto'], []).append(x)
    for concepto, vs in grupos.items():
        pref = next((v for v in vs if v['preferida']), vs[0])
        eq, ambito = equipo(pref['equipo'])
        if pref['categoria'] == 'futbol' and not eq and norm(pref['equipo']) not in ('', 'club no confirmado'):
            raise SystemExit(f'Equipo sin normalizar: {pref["equipo"]}')
        titulo = acentuar(pref['titulo'])
        items.append({'id': 'B-' + pref['id'], 'origen': 'banco_2026-12-21', 'slug': slugify(titulo),
                      'titulo': titulo, 'categoria': CAT[pref['categoria']], 'equipo': eq, 'ambito_futbol': ambito,
                      'imagen': '/assets/banco/disenos/' + Path(pref['archivo']).name,
                      'mockup': f"/assets/banco/mockups/{pref['id']}.webp",
                      'variantes': [{'id': v['id'], 'imagen': '/assets/banco/disenos/' + Path(v['archivo']).name,
                                     'mockup': f"/assets/banco/mockups/{v['id']}.webp"} for v in vs if v is not pref],
                      'texto_base': norm(pref['titulo'] + ' ' + concepto), 'marco_blanco': True,
                      'apto_impresion': pref['apto_impresion_300ppp'], 'ppp_20x25': pref['ppp_estimados_encaje_8x10'],
                      'derechos_confirmados': False})
    slugs = set()
    for it in items:
        tags = etiquetar(it.pop('texto_base'), it['categoria'])
        if it['categoria'] == 'futbol':
            tags['destinatario'] = sorted(set(tags['destinatario']) | {'hincha'})
            it['aviso'] = 'Ilustración personalizada de hincha. Producto no oficial, sin afiliación con el club.'
        it['etiquetas'] = tags
        it['revisar'] = [g for g in ('destinatario',) if not tags[g]]
        if it['slug'] in slugs:
            it['slug'] += '-' + it['id'].split('-', 1)[1].lower()
        slugs.add(it['slug'])
        it['precio_cop'] = PRECIO
        it['incluye'] = 'Cuadro 20 × 25 cm con marco blanco y vidrio + hoja para colorear + stickers'
        it['disponible_publicar'] = it['marco_blanco']
    out = {'schema': 1, 'generado_por': 'tools/build_catalogo.py', 'precio_cop': PRECIO,
           'envio': 'Envío a todo Colombia, costo según ciudad (se cotiza por WhatsApp).',
           'tiempo': 'Producción y despacho en menos de 24 h con los datos completos.',
           'pago': 'Por WhatsApp.', 'total': len(items), 'items': items}
    (ROOT / 'data/catalogo.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    from collections import Counter
    print('total', len(items), Counter(i['categoria'] for i in items))
    print('para revisar', sum(1 for i in items if i['revisar']), [i['id'] for i in items if i['revisar']][:20])
    print('no publicables (marco)', [i['id'] for i in items if not i['disponible_publicar']])


if __name__ == '__main__':
    main()

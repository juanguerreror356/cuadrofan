"""Revisa las publicaciones propias de Mercado Libre a partir de la copia local. No se conecta ni cambia nada.
Uso: python3 tools/growth/revisa_ml.py CARPETA_COPIA VISITAS.json SALIDA.csv     (VISITAS.json: {"desde","hasta","fuente","visitas":{id:n}})
Agrega a la auditoría de Growth OS lo que sabemos de la tienda: marcas ajenas en el título, «Con IA», «Ídolo», video, número de fotos y ficha."""
import csv, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'os')); from audit_marketplace import audit
AJENO = re.compile(r'pixar|disney|dreamworks|marvel|messi|ronaldo|barcelona|real madrid|nacional|millonarios|santa fe|am[eé]rica|junior', re.I)
def main(copia, visitas, salida):
    V = json.load(open(visitas)); R, E = [], {}
    for f in sorted(Path(copia).glob('MCO*.json')):
        d = json.load(open(f)); d = d.get('item', d); i = d['id']; vacios = [x['name'] for x in d['attributes'] if not x.get('value_name')]; n = V['visitas'].get(i)
        E[i] = dict(titulo=d['title'], fotos=len(d['pictures']), ficha_vacia=len(vacios), video=bool(d.get('video_id')), vendidos=d['sold_quantity'])
        R.append(dict(item_id=i, user_product_id=d.get('user_product_id') or '', categoria=d['category_id'], stock_real=str(d['available_quantity']), visitas='' if n is None else str(n), pedidos=str(d['sold_quantity']), ventana_inicio=V['desde'] if n is not None else '', ventana_fin=V['hasta'] if n is not None else '', fuente='copia local ' + V['fuente'], foto_principal_ok='', atributos_ok='si' if not vacios else '', clip_real='si' if d.get('video_id') else '', estado=d['status']))
    out = []
    for r, a in zip(R, audit(R)['rows']):
        e = E[r['item_id']]; L = []
        m = AJENO.search(e['titulo']);  L += [f'marca o nombre ajeno en el título: «{m.group(0)}»'] if m else []
        if re.search(r'\b[ií]dolo', e['titulo'], re.I): L.append('ofrece «ídolo»: imagen de una persona real')
        if re.search(r'\bia\b', e['titulo'], re.I): L.append('gasta espacio del título en «IA»')
        if e['fotos'] < 6: L.append(f"{e['fotos']} fotos")
        if not e['video']: L.append('sin clip registrado')
        L += ['con visitas y sin pedidos'] if any('Visits without orders' in f for f in a['review_flags']) else []; L += ['comparte producto con otra publicación'] if any('Shared User' in f for f in a['review_flags']) else []
        out.append([r['item_id'], r['estado'], r['visitas'], r['pedidos'], len(L), ' · '.join(L), e['titulo']])
    out.sort(key=lambda x: (-int(x[2] or 0), -x[4]))
    with open(salida, 'w', newline='', encoding='utf-8') as g: w = csv.writer(g); w.writerow(['id', 'estado', 'visitas_30d', 'pedidos', 'alertas', 'que_revisar', 'titulo']); w.writerows(out)
    return out
if __name__ == '__main__':
    o = main(*sys.argv[1:4]); print(len(o), 'publicaciones'); [print(*x[:5], '|', x[5]) for x in o]

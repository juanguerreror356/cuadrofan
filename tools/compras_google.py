#!/usr/bin/env python3
"""Lista de productos para Google Merchant Center: mascotas, parejas y familia, sin fútbol ni marcas ajenas.

Uso: python3 tools/compras_google.py CARPETA   (no publica nada: deja google.xml y las imágenes en CARPETA)
Las imágenes se sirven después en https://cuadrofan.com/assets/compras/. Todas llevan la etiqueta IPTC de imagen
hecha con IA y los textos van en structured_title y structured_description, como pide Google.
No subir la lista hasta que la web permita terminar la compra: Google no admite sitios que solo cotizan."""
import json, sys
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenas

R = Path(__file__).resolve().parent.parent
SITIO, LADO = 'https://cuadrofan.com', 1200
QUIEN = {'mascotas': 'de mascota', 'parejas': 'para parejas', 'familia': 'para la familia'}
INCLUYE = 'Se ilustra desde tus fotos. Incluye cuadro de 20 × 25 cm con marco blanco y vidrio, dos hojas para colorear y hoja de stickers. Ves el diseño antes de imprimir. El envío está incluido.'
XMP = ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" '
       'xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" Iptc4xmpExt:DigitalSourceType="http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"/>'
       '</rdf:RDF></x:xmpmeta>').encode()


def elegidos():
    cat = json.loads((R / 'data/catalogo.json').read_text(encoding='utf-8'))
    marcas = set(json.loads((R / 'data/marcas_visibles.json').read_text(encoding='utf-8'))['ids'])
    textos = json.loads((R / 'data/seo.json').read_text(encoding='utf-8'))['disenos']
    for i in cat['items']:
        if i['disponible_publicar'] and i['categoria'] in QUIEN and i['id'] not in marcas:
            yield i, textos[i['id']], cat['precio_cop']


def imagen(i, destino):
    """El cuadro completo sobre fondo claro, sin letreros. Las recuperadas ya traen marco y fondo: van tal cual."""
    if escenas.CAT[i['id']].get('framed'):
        im = Image.open(R / 'web_preview' / i['mockup'].lstrip('/')).convert('RGB')
    else:
        fr = escenas.marco(Image.open(R / 'web_preview' / escenas.CAT[i['id']]['art'].lstrip('/')).convert('RGB'), 800, (255, 255, 255))
        im = Image.new('RGB', (LADO, LADO), 'white'); x, y = (LADO - fr.width) // 2, (LADO - fr.height) // 2
        s = Image.new('L', im.size, 0); s.paste(95, (x + 6, y + 16, x + fr.width + 6, y + fr.height + 16))
        im.paste((70, 66, 60), (0, 0), s.filter(ImageFilter.GaussianBlur(18))); im.paste(fr, (x, y))
    im.save(destino, quality=90, xmp=XMP); return im.size


def main(sal):
    (sal / 'imagenes').mkdir(parents=True, exist_ok=True); filas = []
    ia = lambda campo, t: f'<g:structured_{campo}><g:digital_source_type>trained_algorithmic_media</g:digital_source_type><g:content>{escape(t)}</g:content></g:structured_{campo}>'
    for i, texto, precio in elegidos():
        assert min(imagen(i, sal / 'imagenes' / f"{i['id']}.jpg")) >= 500, i['id']
        titulo = f"Cuadro personalizado {QUIEN[i['categoria']]} con tus fotos: {i['titulo']}, 20 × 25 cm"
        assert len(titulo) <= 150
        filas.append(f"<item><g:id>{i['id']}</g:id>{ia('title', titulo)}{ia('description', f'{texto} {INCLUYE}')}<g:link>{SITIO}/disenos/{i['slug']}/</g:link>"
                     f"<g:image_link>{SITIO}/assets/compras/{i['id']}.jpg</g:image_link><g:availability>in_stock</g:availability><g:price>{precio} COP</g:price><g:condition>new</g:condition>"
                     f"<g:brand>CuadroFan</g:brand><g:identifier_exists>no</g:identifier_exists><g:google_product_category>500044</g:google_product_category>"
                     f"<g:product_type>Cuadros personalizados &gt; {i['categoria'].capitalize()}</g:product_type><g:size>20 × 25 cm</g:size><g:color>Blanco</g:color></item>")
    (sal / 'google.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>CuadroFan</title>'
        f'<link>{SITIO}/</link><description>Cuadros personalizados con tus fotos</description>\n' + '\n'.join(filas) + '\n</channel></rss>\n', encoding='utf-8')
    print(len(filas), 'productos')


if __name__ == '__main__':
    main(Path(sys.argv[1]))

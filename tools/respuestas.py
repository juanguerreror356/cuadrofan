"""Respuestas que la gente busca antes de comprar: bloque por colección y guía de precios.
Solo datos confirmados del negocio (data/catalogo.json y /envios-y-condiciones/). Los precios de otros formatos son precios públicos vistos en diciembre de 2026:
revisarlos cada tres meses y cambiar FECHA; si no se pueden comprobar, se quitan."""
from html import escape as x

FECHA = 'diciembre de 2026'
Q = {
 'mascotas': [('¿Sirven las fotos que tengo en el celular?', 'Sí. Lo que importa es que se le vean bien la cara, los ojos y las manchas. Dos o tres fotos con luz de día ayudan más que una sola en movimiento.'),
              ('¿Pueden juntar a mi perro y a mi gato si nunca posan juntos?', 'Sí. Mándanos una foto clara de cada uno, aunque sean de días distintos, y los reunimos en la misma escena.', ('/juntar-fotos-en-un-cuadro/', 'Cómo juntamos fotos separadas')),
              ('¿Hacen cuadros de una mascota que ya no está?', 'Sí. Trabajamos con las fotos que tengas, incluso viejas, y tú decides el tono: tranquilo, divertido o en su lugar favorito.', ('/cuadro-recuerdo-de-mascota/', 'Cuadro de recuerdo')),
              ('¿Es mi foto impresa o un dibujo?', 'Es una ilustración nueva hecha a partir de tus fotos. Tu mascota aparece en otra escena: un globo, el espacio, un café o la sala de tu casa.')],
 'parejas': [('¿Qué fotos mandamos?', 'Una foto clara de cada uno. No tiene que ser de los dos juntos ni del mismo día.', ('/juntar-fotos-en-un-cuadro/', 'Cómo juntamos fotos separadas')),
             ('¿Se puede poner el lugar donde nos conocimos?', 'Sí. Cuéntanos el lugar y mándanos una foto si la tienes: un café, Monserrate, la playa o el primer apartamento.'),
             ('¿Alcanza a llegar para el aniversario?', 'Sale en menos de 24 horas desde que tenemos las fotos, los datos y el diseño aprobado. Después depende de la transportadora y de tu ciudad, así que pídelo con unos días de margen.', ('/envios-y-condiciones/', 'Envíos y condiciones')),
             ('¿Puedo pedirlo de sorpresa?', 'Sí. Todo se coordina contigo por WhatsApp. Avísanos que es sorpresa y a qué dirección va.')],
 'familia': [('¿Cuántas personas caben en el cuadro?', 'Depende de la escena. Cuéntanos quiénes van, también las mascotas, y te decimos con cuántos se ve bien antes de que pagues.'),
             ('¿Pueden juntar familiares que viven lejos?', 'Sí. Con una foto clara de cada persona armamos una escena donde aparecen todos.', ('/juntar-fotos-en-un-cuadro/', 'Cómo juntamos fotos separadas')),
             ('¿Qué hace especial este regalo para los niños?', 'La misma escena llega también en hoja para colorear y en stickers, así que el regalo se comparte.'),
             ('¿Y si no me gusta cómo quedó?', 'Ves la propuesta antes de imprimir y puedes pedir hasta 2 ajustes sin costo. Pagas cuando la apruebas.')],
}


def bloque(cat, precio, guia=True):
    comun = ('¿Cuánto cuesta y qué incluye?', f'Cuesta {precio} e incluye el cuadro de 20 × 25 cm con marco blanco y vidrio, la hoja para colorear y los stickers. El envío se paga aparte, según tu ciudad.', ('/guias/cuanto-cuesta-un-cuadro-personalizado/', 'Cuánto cuesta un cuadro personalizado en Colombia'))
    return '<section class="blk prose"><h2>Preguntas antes de pedir</h2>' + ''.join(
        f'<h3>{x(q[0])}</h3><p>{x(q[1])}' + (f' <a href="{q[2][0]}">{x(q[2][1])}</a>.' if len(q) > 2 and (guia or '/cuanto-cuesta' not in q[2][0]) else '') + '</p>' for q in [comun, *Q[cat]]) + '</section>'


def guia_precio(B, paginas):
    path = '/guias/cuanto-cuesta-un-cuadro-personalizado/'
    h1, desc = 'Cuánto cuesta un cuadro personalizado en Colombia', f'Precios publicados según el tipo de cuadro: foto impresa, ilustración o pintura al óleo. Qué incluye cada uno, qué preguntar y cuánto cuesta en CuadroFan: {B.PRECIO}.'
    filas = [('Foto impresa con marco', 'Desde $21.900 (14 × 20 cm) hasta cerca de $104.000 (45 × 45 cm)', 'Quieres la foto tal como la tomaste.'),
             ('Cuadro con tu imagen en papel fino, tamaño 20 × 30 cm', 'Alrededor de $92.000', 'Ya tienes una imagen lista y de buena resolución.'),
             ('Ilustración con tus fotos, marco, hoja para colorear y stickers (CuadroFan, 20 × 25 cm)', B.PRECIO, 'Quieres una escena que nunca pudiste fotografiar.'),
             ('Foto sobre lienzo con marco, 20 × 30 cm', 'Alrededor de $133.000', 'Prefieres textura de tela y sin vidrio.'),
             ('Pintura a mano sobre lienzo', 'Desde $470.400', 'Buscas una obra única y puedes esperar de días a semanas.')]
    c = (f'<section class="hero"><h1>{h1}</h1><p class="lead">Entre $22.000 y $470.000 o más, según si es una foto impresa, una ilustración o una pintura. En CuadroFan, la ilustración con marco, hoja para colorear y stickers cuesta {B.PRECIO}, con envío aparte.</p></section>'
         f'<section class="blk prose"><h2>Precios por tipo de cuadro</h2><div class="tabla"><table><thead><tr><th scope="col">Tipo</th><th scope="col">Precio publicado</th><th scope="col">Te conviene si</th></tr></thead><tbody>'
         + ''.join(f'<tr><th scope="row">{x(a)}</th><td>{x(b)}</td><td>{x(d)}</td></tr>' for a, b, d in filas)
         + f'</tbody></table></div><p>Son precios que tiendas en Colombia muestran en sus páginas, consultados en {FECHA}. Cambian, y no todos incluyen envío: confirma antes de pagar.</p>'
         '<h2>Por qué cambia tanto</h2><p>Imprimir una foto toma minutos. Una ilustración pide decidir la escena, conservar el parecido y revisarla contigo. Una pintura al óleo son días de trabajo manual y de secado. También suman el tamaño, el marco, el vidrio y el empaque.</p>'
         '<h2>Qué preguntar antes de pagar</h2><ul><li>¿El marco y el vidrio están incluidos?</li><li>¿Veo el diseño antes de que lo impriman? ¿Cuántos cambios puedo pedir?</li><li>¿Cuánto vale el envío a mi ciudad y quién responde si llega roto?</li><li>¿Cuándo pago: antes o después de aprobar?</li><li>¿Qué hacen con mis fotos cuando terminan?</li></ul>'
         f'<h2>Cómo funciona en CuadroFan</h2><p>Cuesta {B.PRECIO}. Mandas las fotos por WhatsApp, ves la propuesta antes de imprimir y puedes pedir hasta 2 ajustes sin costo. Pagas por Nequi, Daviplata o transferencia cuando la apruebas. Sale en menos de 24 horas desde que están las fotos, los datos y el diseño aprobado; el viaje depende de la transportadora. Si llega dañado, avísanos en 48 horas con fotos y lo reponemos.</p>'
         f'<p class="acts"><a class="btn btn-wa" href="{B.wa("Hola CuadroFan, quiero saber cuánto me cuesta un cuadro con envío a mi ciudad: ")}">Preguntar el envío a mi ciudad</a><a class="btn btn-g" href="/catalogo/">Ver diseños</a></p></section>')
    c += B.enlaces('Sigue por aquí', [('/cuadros-personalizados-mascotas/', 'Cuadros de mascotas'), ('/cuadros-personalizados-parejas/', 'Cuadros para parejas'), ('/cuadros-personalizados-familia/', 'Cuadros de familia'), ('/juntar-fotos-en-un-cuadro/', 'Juntar fotos separadas'), ('/envios-y-condiciones/', 'Envíos y condiciones')])
    org = {'@id': B.S['url'] + '/#org'}
    B.escribir(path, B.layout(path, 'Cuánto cuesta un cuadro personalizado en Colombia', desc, [('Inicio', '/'), ('Cuánto cuesta', None)], c,
                              ld=[{'@type': 'Article', 'headline': h1, 'description': desc, 'inLanguage': 'es-CO', 'datePublished': '2026-12-23', 'dateModified': '2026-12-23', 'author': org, 'publisher': org}]), paginas)

"""Página /pedir/: pedido corto con diseño, datos, envío y pago en línea. Hoy es una demostración: no cobra ni guarda nada.
Los precios de envío salen de data/publicacion.json."""
import json
from pathlib import Path

CSS = '''<style>
.mbar,.cf-wa-flot{display:none!important}
.ped[hidden],.listo[hidden],.res2 img[hidden]{display:none!important}
.demo{margin:28px 0;padding:14px 18px;border:1.5px dashed #8f8a82;border-radius:8px;background:#fff8e2;font-size:15px}
.ped{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:0 56px;align-items:start;margin:36px 0 64px}
.ped fieldset{border:0;margin:0 0 40px;padding:0;min-width:0}.ped legend{font:700 24px/1.2 var(--titulo);color:var(--tinta);padding:0;margin:0 0 16px}
.ped .c{display:block;margin:0 0 16px}.ped .c>span,.ped .c>b{display:block;font-size:15px;font-weight:700;color:var(--tinta);margin:0 0 6px}.ped .c small{display:block;color:var(--soft);font-size:14px;margin-top:5px}
.ped input:not([type=radio]):not([type=checkbox]),.ped select,.ped textarea{width:100%;min-height:50px;border-radius:8px;border:1.5px solid #8f8a82;background:#fff;color:var(--txt);font:inherit;font-size:16px;padding:11px 13px}
.ped textarea{min-height:92px;resize:vertical}.ped :is(input,select,textarea):focus-visible{outline:3px solid #0a6fd6;outline-offset:2px}
.ped [aria-invalid=true]{border-color:#b3261e!important}.ped .err{color:#b3261e;font-size:14px;margin:5px 0 0}
.ped .dosc{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}
.ped .elec{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:0 0 16px}.ped .elec label{display:block;position:relative}.ped .elec input{position:absolute;opacity:0}
.ped .elec span{display:block;border:1.5px solid #8f8a82;border-radius:8px;padding:13px 15px;font-weight:700;color:var(--tinta);cursor:pointer}.ped .elec small{display:block;font-weight:400;color:var(--soft);font-size:14px}
.ped .elec input:checked+span{border-color:var(--tinta);box-shadow:inset 0 0 0 1.5px var(--tinta)}.ped .elec input:focus-visible+span{outline:3px solid #0a6fd6;outline-offset:2px}
.ped .ok{display:grid;grid-template-columns:24px 1fr;gap:12px;margin:0 0 14px;font-size:15px;line-height:1.5}.ped .ok input{width:22px;height:22px;margin:1px 0 0;accent-color:var(--tinta)}
.res2{position:sticky;top:96px;background:var(--pared);border-radius:8px;padding:24px}.res2 img{display:block;width:150px;height:auto;margin:0 auto 18px;filter:drop-shadow(0 8px 14px rgba(40,34,26,.28))}
.res2 h2{font-size:20px;margin:0 0 14px}.res2 dl{margin:0 0 18px}.res2 dl div{display:flex;justify-content:space-between;gap:16px;padding:9px 0;border-bottom:1px solid #d3cfc8;font-size:15px}.res2 dd{margin:0;text-align:right;color:var(--tinta)}.res2 .tot{font-size:20px;font-weight:700;border:0;color:var(--tinta)}
.res2 .btn{width:100%;margin:0 0 10px}.res2 p{font-size:14px;color:var(--soft);margin:8px 0 0}
.listo{border:1.5px solid var(--tinta);border-radius:8px;padding:26px;margin:36px 0 64px;max-width:680px}.listo h2{margin-top:0}.listo .btn{margin-top:8px}
@media(max-width:900px){.ped{grid-template-columns:1fr;gap:0}.res2{position:static}}@media(max-width:480px){.ped .dosc{grid-template-columns:1fr}}
</style>'''


def pagina(B, paginas):
    conf = json.loads((Path(__file__).resolve().parent.parent / 'data/publicacion.json').read_text(encoding='utf-8'))
    bog, nac = conf['envio_bogota'], conf['envio_nacional']; m = lambda n: f'${n:,}'.replace(',', '.')
    campo = lambda i, t, extra, ayuda='': f'<div class="c"><label for="{i}"><b>{t}</b></label><input id="{i}" name="{i}" {extra}>{f"<small>{ayuda}</small>" if ayuda else ""}</div>'
    cats = ''.join(f'<option value="{k}">{v}</option>' for k, v in [('mascotas', 'Mascotas'), ('parejas', 'Parejas'), ('familia', 'Familia'), ('futbol', 'Fútbol')])
    cuerpo = (CSS + '<section class="hero"><h1>Pide tu cuadro</h1><p class="lead">Pagas aquí y nos mandas las fotos por WhatsApp. Ves el diseño antes de que lo imprimamos.</p></section>'
        '<p class="demo"><b>Demostración.</b> Esta página todavía no cobra y no guarda lo que escribas.</p>'
        '<form class="ped" id="ped" novalidate><div>'
        f'<fieldset><legend>1. Tu diseño</legend><div class="dosc"><div class="c"><label for="cat"><b>Categoría</b></label><select id="cat" required><option value="">Escoge una categoría</option>{cats}</select></div>'
        '<div class="c"><label for="dis"><b>Diseño de partida</b></label><select id="dis" required disabled><option value="">Escoge un diseño</option></select></div></div>'
        '<div class="c"><label for="idea"><b>¿Qué quieres que salga? (opcional)</b></label><textarea id="idea" name="idea" maxlength="400" placeholder="Nombres, lugar, frase o fecha"></textarea></div>'
        f'<p class="aviso" id="avf" hidden>{B.AVISO_FUTBOL}</p></fieldset>'
        '<fieldset><legend>2. A dónde lo mandamos</legend>'
        f'<div class="elec"><label><input type="radio" name="zona" value="bogota" checked><span>Bogotá<small>Envío {m(bog)}</small></span></label><label><input type="radio" name="zona" value="nacional"><span>Otra ciudad<small>Envío {m(nac)}</small></span></label></div>'
        '<div id="cc" hidden>' + campo('ciudad', 'Ciudad y departamento', 'autocomplete="address-level2" maxlength="80"', 'Si la transportadora no llega a tu zona, te avisamos y te devolvemos el dinero.') + '</div>'
        + campo('dir', 'Dirección', 'required autocomplete="street-address" maxlength="140"') + campo('ind', 'Barrio, apartamento o indicaciones', 'maxlength="140"') + '</fieldset>'
        '<fieldset><legend>3. Quién lo recibe</legend>' + campo('nom', 'Nombre y apellido', 'required autocomplete="name" maxlength="80"')
        + '<div class="dosc">' + campo('cel', 'Celular con WhatsApp', 'required type="tel" inputmode="numeric" autocomplete="tel-national" maxlength="16"') + campo('mail', 'Correo', 'required type="email" autocomplete="email" maxlength="100"', 'Ahí llega el resumen del pedido.') + '</div></fieldset>'
        '<fieldset><legend>4. Reglas claras antes de pagar</legend><ul>'
        '<li>Te mostramos el diseño por WhatsApp antes de imprimir y puedes pedir hasta 2 ajustes sin costo.</li>'
        '<li>Si después de los ajustes no te gusta, y todavía no lo hemos impreso, escoges: guardas el valor completo como saldo para otro cuadro o te devolvemos el dinero.</li>'
        '<li>Cuando lo apruebas, lo imprimimos. Como es un producto personalizado, hecho solo para ti, no tiene derecho de retracto.</li>'
        '<li>Si llega dañado o con un defecto, respondemos. Escríbenos apenas lo recibas, ojalá en las primeras 48 horas, con fotos del cuadro y del empaque. Esto no limita tu garantía legal.</li>'
        '<li>Despachamos en menos de 24 horas desde que apruebas el diseño. Te mandamos la guía de la transportadora.</li></ul>'
        '<label class="ok"><input type="checkbox" id="ac1" required><span>Leí y acepto estas reglas y las <a href="/envios-y-condiciones/" target="_blank">condiciones</a>.</span></label>'
        '<label class="ok"><input type="checkbox" id="ac2" required><span>Autorizo a CuadroFan a usar mis datos y fotos para hacer y entregar este pedido, como explica <a href="/privacidad/" target="_blank">Fotos y privacidad</a>.</span></label>'
        '<p class="count">CuadroFan, Bogotá. WhatsApp +57 302 357 1724. Autoridad de protección al consumidor: <a href="https://www.sic.gov.co/" target="_blank" rel="noopener">Superintendencia de Industria y Comercio</a>.</p></fieldset></div>'
        '<aside class="res2" aria-labelledby="rt"><img id="rim" width="447" height="547" alt="Diseño elegido, montaje ilustrativo" hidden><h2 id="rt">Tu pedido</h2>'
        f'<dl><div><dt>Diseño</dt><dd id="rd">Por escoger</dd></div><div><dt>Cuadro 20 × 25 cm, dos hojas para colorear y stickers</dt><dd>{B.PRECIO}</dd></div><div><dt>Envío</dt><dd id="re">{m(bog)}</dd></div><div class="tot"><dt>Total</dt><dd id="rtot" aria-live="polite">{m(B.CAT["precio_cop"] + bog)}</dd></div></dl>'
        '<button class="btn btn-p" type="submit" id="pag">Pagar</button><a class="btn btn-g" id="pw" href="' + B.WA_GENERAL + '">Prefiero pedir por WhatsApp</a>'
        '<p>Por WhatsApp ves primero el diseño y pagas cuando lo apruebes.</p></aside></form>'
        '<section class="listo" id="listo" tabindex="-1" hidden><h2>Hasta aquí llega la demostración</h2><p>Aquí se abriría la página de pago segura por <b id="lt"></b>. No se cobró nada y tus datos no salieron de esta pantalla.</p>'
        '<p>Después de pagar, la persona vería este botón para mandar sus fotos:</p><a class="btn btn-wa" id="lw" href="' + B.WA_GENERAL + '">Mandar mis fotos por WhatsApp</a> <button class="btn btn-g" type="button" id="lv">Volver al pedido</button></section>'
        f'<script>window.CF_PED={{"precio":{B.CAT["precio_cop"]},"bogota":{bog},"nacional":{nac},"wa":"{B.S["whatsapp"]}"}}</script><script src="/assets/pedir.js" defer></script>')
    B.escribir('/pedir/', B.layout('/pedir/', 'Pide tu cuadro personalizado | CuadroFan', f'Pide tu cuadro de 20 × 25 cm en línea: escoges el diseño, pagas y mandas tus fotos. {B.PRECIO} más envío.',
                                   [('Inicio', '/'), ('Pedir', None)], cuerpo), paginas)

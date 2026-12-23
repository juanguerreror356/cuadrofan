/* CuadroFan: página de pedido. Demostración: valida, suma y arma el mensaje. No cobra, no guarda y no envía datos a ningún servidor. */
(function () {
  var C = window.CF_PED, $ = function (i) { return document.getElementById(i); }, f = $('ped'), D = [];
  var plata = function (n) { return '$' + String(n).replace(/\B(?=(\d{3})+$)/g, '.'); };
  var zona = function () { return f.zona.value; }, envio = function () { return C[zona()]; }, total = function () { return C.precio + envio(); };
  var dis = function () { return D.find(function (d) { return d.id === $('dis').value; }); };
  var nombre = function () { var d = dis(); return d ? d.title : $('dis').value === 'propia' ? 'Mi propia idea' : 'Por escoger'; };
  function mensaje(pago) {
    var d = dis(), l = [pago ? 'Hola CuadroFan, hice este pedido en la web y te mando mis fotos.' : 'Hola CuadroFan, quiero este pedido y ver el diseño antes de pagar.', '',
      'Diseño: ' + nombre() + (d ? ' (' + d.id + ')' : ''), 'Categoría: ' + ($('cat').value ? $('cat').selectedOptions[0].text : 'Por escoger')];
    if ($('idea').value.trim()) l.push('Idea: ' + $('idea').value.trim());
    l.push('Envío: ' + (zona() === 'bogota' ? 'Bogotá' : $('ciudad').value.trim() || 'otra ciudad') + ', ' + plata(envio()), 'Total: ' + plata(total()));
    if (pago) l.push('A nombre de: ' + $('nom').value.trim());
    return 'https://wa.me/' + C.wa + '?text=' + encodeURIComponent(l.join('\n'));
  }
  function pinta() {
    var d = dis(), im = $('rim');
    $('rd').textContent = nombre(); im.hidden = !d; if (d) { im.src = d.card || d.art; im.removeAttribute('height'); }
    $('re').textContent = plata(envio()); $('rtot').textContent = plata(total()); $('pag').textContent = 'Pagar ' + plata(total());
    $('cc').hidden = zona() === 'bogota'; $('ciudad').required = zona() !== 'bogota'; $('avf').hidden = $('cat').value !== 'futbol'; $('pw').href = mensaje(false);
  }
  function lista(id) {
    var s = $('dis'), c = $('cat').value; s.length = 1; s.disabled = !c; if (c) s.add(new Option('Mi propia idea', 'propia'));
    D.filter(function (d) { return d.category === c; }).forEach(function (d) { s.add(new Option(d.title + (d.clubName ? ' · ' + d.clubName : ''), d.id)); });
    s.value = id || ''; pinta();
  }
  function falla(el) {
    var v = el.value.trim();
    if (el.type === 'checkbox') return el.checked ? '' : 'Marca esta casilla para seguir.';
    if (el.required && !v) return el.id === 'cat' ? 'Escoge una categoría.' : el.id === 'dis' ? 'Escoge un diseño o «Mi propia idea».' : 'Falta este dato.';
    if (el.id === 'cel' && !/^3\d{9}$/.test(v.replace(/\D/g, '').replace(/^57(?=3\d{9}$)/, ''))) return 'Escribe un celular de 10 números que empiece por 3.';
    if (el.id === 'mail' && !/^\S+@\S+\.\S{2,}$/.test(v)) return 'Revisa el correo: algo como nombre@correo.com.';
    return '';
  }
  function marca(el) {
    var t = falla(el), id = 'e-' + el.id, p = $(id), caja = el.closest('.c,.ok');
    if (t && !p) { p = document.createElement('p'); p.id = id; p.className = 'err'; (el.type === 'checkbox' ? caja.lastElementChild : caja).appendChild(p); }
    if (p) p.textContent = t;
    if (t) { el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', id); } else { el.removeAttribute('aria-invalid'); el.removeAttribute('aria-describedby'); if (p) p.remove(); }
    return !t;
  }
  var campos = ['cat', 'dis', 'ciudad', 'dir', 'nom', 'cel', 'mail', 'ac1', 'ac2'].map($);
  /* El aviso se quita al escribir, no al salir del campo: si el botón se mueve entre apretar y soltar, se pierde el clic en Pagar. */
  campos.forEach(function (el) {
    el.addEventListener('input', function () { if (el.getAttribute('aria-invalid') && !falla(el)) marca(el); });
    if (el.type !== 'checkbox') el.addEventListener('change', function () { if (el.value.trim() && falla(el)) setTimeout(function () { marca(el); }, 250); });
  });
  f.addEventListener('input', pinta); $('cat').addEventListener('change', function () { lista(); });
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var mal = campos.filter(function (el) { return el.id === 'ciudad' && zona() === 'bogota' ? (marca(Object.assign(el, { required: false })), false) : !marca(el); });
    if (mal.length) { (mal[0].disabled ? $('cat') : mal[0]).focus(); return; }
    if (window.cfTrack) cfTrack('begin_checkout', { ref: $('dis').value, zona: zona(), value: total(), currency: 'COP' });
    $('lt').textContent = plata(total()); $('lw').href = mensaje(true); f.hidden = true; $('listo').hidden = false; $('listo').focus({ preventScroll: true }); $('listo').scrollIntoView({ block: 'center' });
  });
  $('lv').addEventListener('click', function () { $('listo').hidden = true; f.hidden = false; $('pag').focus(); });
  pinta();
  fetch('/data/catalogo.json').then(function (r) { return r.json(); }).then(function (d) {
    D = d; var q = D.find(function (x) { return x.id === new URLSearchParams(location.search).get('diseno'); });
    if (q) $('cat').value = q.category; lista(q && q.id);
  }).catch(function () { pinta(); });
})();

/* CuadroFan · fútbol: buscador combinado y armador de escena. Todo ocurre en el navegador. */
(function () {
  var $ = function (i) { return document.getElementById(i); }, g = $('fut-g'); if (!g) return;
  var cards = [].slice.call(g.children), q = $('fut-q'), E = $('fut-e'), W = $('fut-w'), M = $('fut-m'), S = $('fut-s'), PASO = 12, tope = PASO, timer;
  var plano = function (t) { return t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim(); };
  var wa = function (t) { return 'https://wa.me/' + window.CF_WA + '?text=' + encodeURIComponent(t); };
  var IGNORA = ['en', 'para', 'a', 'de', 'del', 'la', 'el', 'los', 'las', 'con', 'y', 'un', 'una', 'mi', 'fc', 'club', 'cuadro', 'cuadros', 'hincha', 'hinchas'];
  var ALIAS = { millos: 'millonarios', barca: 'barcelona', madrid: 'real madrid', america: 'america', seleccion: 'colombia', santafe: 'santa fe', bayern: 'bayern', novio: 'pareja', novia: 'pareja', esposo: 'pareja', esposa: 'pareja', perrito: 'perro', gatito: 'gato', abuelo: 'abuelos', abuela: 'abuelos', hijo: 'hijos', hija: 'hijos', nino: 'hijos', nina: 'hijos', casa: 'hogar', sala: 'hogar', city: 'manchester city', united: 'manchester united' };
  function tiene(c, k, v) { return !v || (c.getAttribute('data-' + k) || '').split('|').indexOf(v) > -1; }
  function correr(url) {
    var ps = plano(q.value).split(/\s+/).filter(function (p) { return p && IGNORA.indexOf(p) < 0; }), n = 0;
    cards.forEach(function (c) {
      var b = c.getAttribute('data-buscar'), ok = tiene(c, 'equipo', E.value) && tiene(c, 'destinatario', W.value) && tiene(c, 'mascota', M.value) && tiene(c, 'situacion', S.value) &&
        ps.every(function (p) { return b.indexOf(p) > -1 || (ALIAS[p] && b.indexOf(ALIAS[p]) > -1); });
      if (ok) n++; c.hidden = !ok || n > tope;
    });
    $('fut-n').textContent = n === 1 ? '1 diseño' : n + ' diseños'; $('fut-x').hidden = n > 0; $('fut-mas').hidden = n <= tope;
    var pide = [E.value || q.value.trim(), W.value && W.options[W.selectedIndex].text.toLowerCase(), M.value && 'con ' + M.value, S.value && S.options[S.selectedIndex].text.toLowerCase()].filter(Boolean).join(', ');
    $('fut-xwa').href = wa('Hola CuadroFan, busqué un cuadro de fútbol' + (pide ? ' (' + pide + ')' : '') + ' y quiero que me lo creen.');
    if (url) { var u = new URLSearchParams(); [['q', q], ['equipo', E], ['con', W], ['mascota', M], ['donde', S]].forEach(function (p) { if (p[1].value.trim()) u.set(p[0], p[1].value.trim()); });
      history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : '') + location.hash);
      clearTimeout(timer); timer = setTimeout(function () { if (window.cfTrack && u.toString()) cfTrack('futbol_busqueda', { filtros: u.toString(), resultados: n }); }, 900); }
  }
  var u = new URLSearchParams(location.search); [['q', q], ['equipo', E], ['con', W], ['mascota', M], ['donde', S]].forEach(function (p) { if (u.get(p[0])) p[1].value = u.get(p[0]); });
  [q, E, W, M, S].forEach(function (c) { c.addEventListener('input', function () { tope = PASO; correr(true); }); });
  $('fut-r').addEventListener('click', function () { $('fut-f').reset(); tope = PASO; correr(true); q.focus(); });
  $('fut-mas').firstChild.addEventListener('click', function () { var i = tope; tope += PASO; correr(); var v = cards.filter(function (c) { return !c.hidden; })[i]; if (v) v.querySelector('a').focus({ preventScroll: true }); });
  correr();

  var A = ['arm-e', 'arm-q', 'arm-s', 'arm-c'].map($);
  function armar() {
    var t = 'Hola CuadroFan, quiero un cuadro de hincha. Equipo: ' + (A[0].value.trim() || 'te cuento por aquí') + '. Salimos: ' + A[1].value.toLowerCase() + '. Lugar: ' + A[2].value.toLowerCase() + '. Camiseta: ' + A[3].value.toLowerCase() + '. Ya te mando las fotos.';
    $('arm-t').textContent = t; $('arm-wa').href = wa(t);
  }
  A.forEach(function (c) { c.addEventListener('input', armar); }); if (E.value) A[0].value = E.value; armar();
})();

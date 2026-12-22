/* CuadroFan · eventos de conversión. Sin cookies ni datos personales.
   Envía a dataLayer y, si está activo, a Cloudflare Zaraz (zaraz.track). Sin proveedor configurado no sale nada del navegador. */
(function () {
  window.dataLayer = window.dataLayer || [];
  window.cfTrack = function (nombre, datos) {
    var d = Object.assign({ pagina: location.pathname }, datos || {});
    window.dataLayer.push(Object.assign({ event: nombre }, d));
    try { if (window.zaraz && zaraz.track) zaraz.track(nombre, d); } catch (e) {}
  };
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('a'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (h.indexOf('wa.me/') > -1) {
      var ref = (decodeURIComponent(h).match(/(?:ref\. |\()([BH]-[\w-]+)/) || [])[1] || '';
      cfTrack('whatsapp_click', { ref: ref, origen: a.closest('.card') ? 'tarjeta' : a.closest('.mbar') ? 'barra_movil' : a.id === 'res-wa' ? 'buscador' : a.id === 'studio-whatsapp' ? 'personalizador' : 'general' });
    } else if (h.indexOf('#crear') > -1 && h.charAt(0) === '/') cfTrack('personalizador_click', {});
    else if (h.indexOf('/regalos/buscador/') > -1) cfTrack('buscador_click', {});
  }, true);
  document.addEventListener('click', function (ev) {
    var c = ev.target.closest('.chip'); if (c && c.dataset.f) cfTrack('filtro', { tipo: c.dataset.f, valor: c.dataset.v });
  });
})();

/* CuadroFan · medición. Cuenta qué se usa, nunca quién: ni fotos, ni textos, ni teléfonos.
   Envía a dataLayer, a Cloudflare Zaraz si está activo y a GA4 solo si la página trae <meta name="cf-ga4">. */
(function () {
  var id = (document.querySelector('meta[name="cf-ga4"]') || {}).content || '', una = {};
  window.dataLayer = window.dataLayer || [];
  if (id) {
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
    gtag('js', new Date()); gtag('config', id, { allow_google_signals: false });
    // se carga cuando la página ya respondió, para no quitarle velocidad
    var carga = function () { var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + id; document.head.appendChild(s); };
    addEventListener('load', function () { (window.requestIdleCallback || function (f) { setTimeout(f, 1200); })(carga, { timeout: 4000 }); });
  }
  window.cfTrack = function (nombre, datos) {
    var d = Object.assign({ pagina: location.pathname, canal: canal() }, datos || {});
    if (id) gtag('event', nombre, d); else dataLayer.push(Object.assign({ event: nombre }, d));
    try { if (window.zaraz && zaraz.track) zaraz.track(nombre, d); } catch (e) {}
  };
  function unaVez(n, d) { if (una[n]) return; una[n] = 1; cfTrack(n, d); }

  // De dónde llegó: sirve para saber qué canal vende cuando el pedido se cierra en WhatsApp
  function canal() {
    var g; try { g = sessionStorage.getItem('cf-canal'); } catch (e) {}
    if (g) return g;
    var u = (new URLSearchParams(location.search).get('utm_source') || '').toLowerCase(), r = '';
    try { r = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
    var s = u || r, t = [['chatgpt|openai', 'CHATGPT'], ['perplexity', 'PERPLEXITY'], ['gemini', 'GEMINI'], ['copilot', 'COPILOT'], ['claude', 'CLAUDE'], ['google', 'GOOGLE'], ['bing', 'BING'], ['instagram', 'INSTAGRAM'], ['tiktok', 'TIKTOK'], ['facebook|fb\\.', 'FACEBOOK'], ['mercadoli', 'MERCADOLIBRE'], ['whatsapp|wa\\.me', 'WHATSAPP']];
    g = !s || r === location.hostname && !u ? 'DIRECTO' : 'OTRO';
    for (var i = 0; i < t.length; i++) if (new RegExp(t[i][0]).test(s)) { g = t[i][1]; break; }
    try { sessionStorage.setItem('cf-canal', g); } catch (e) {}
    return g;
  }
  canal();

  addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (h.indexOf('wa.me/') > -1) {
      var ref = (decodeURIComponent(h).match(/(?:ref\. |\()([BH]-[\w-]+)/) || [])[1] || '';
      cfTrack('whatsapp_click', { ref: ref, origen: a.dataset.origen || (a.closest('.card') ? 'tarjeta' : a.closest('.mbar') ? 'barra_movil' : a.id === 'res-wa' ? 'buscador' : a.id === 'studio-whatsapp' ? 'personalizador' : 'general') });
      if (h.indexOf('text=') > -1 && h.indexOf('digo%20web') < 0) a.setAttribute('href', h + encodeURIComponent('\n(Código web: ' + canal() + ')'));
      // Analytics lee la dirección de los enlaces: mientras dura el clic ve solo el número, no lo que la persona escribió
      if (id && a.href.indexOf('?') > -1) {
        var completa = a.getAttribute('href'); a.setAttribute('href', completa.split('?')[0]);
        addEventListener('click', function () { a.setAttribute('href', completa); }, { once: true });
      }
    } else if (h.indexOf('#crear') > -1 && h.charAt(0) === '/') cfTrack('customization_start', { desde: 'enlace' });
    else if (h.indexOf('/regalos/buscador/') > -1) cfTrack('buscador_click', {});
  }, true);
  document.addEventListener('click', function (ev) {
    var c = ev.target.closest('.chip'); if (c && c.dataset.f) cfTrack('filtro', { tipo: c.dataset.f, valor: c.dataset.v });
    var f = ev.target.closest('[data-favorite]'); if (f && f.getAttribute('aria-pressed') !== 'true') cfTrack('add_to_wishlist', { ref: f.dataset.favorite });
    if (ev.target.closest('[data-transformation],.ad-b')) unaVez('compare_interact', {});
  }, true);
  document.addEventListener('input', function (ev) {
    if (ev.target.id === 'comparison-range') unaVez('compare_interact', {});
    else if (ev.target.closest('#crear,#studio,.studio-layout')) unaVez('customization_start', { desde: 'personalizador' });
  }, true);
  // los videos de la experiencia 3D (#cine) avisan por su cuenta: aquí no se cuentan dos veces
  function corto(v) { return v.tagName === 'VIDEO' && v.controls && !v.closest('#cine'); }
  document.addEventListener('play', function (ev) { if (corto(ev.target)) unaVez('story_play', { historia: location.pathname }); }, true);
  document.addEventListener('ended', function (ev) { if (corto(ev.target)) cfTrack('story_complete', { historia: location.pathname }); }, true);
  // La portada 3D avisa con este evento: experience_start, scene_view, frame_rotate, compare_interact, coloring_*, story_*, customization_start
  addEventListener('cf:medir', function (ev) { if (ev.detail.evento !== 'whatsapp_click') cfTrack(ev.detail.evento, ev.detail.datos); });
})();

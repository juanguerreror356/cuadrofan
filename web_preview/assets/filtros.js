/* CuadroFan: filtros de las páginas estáticas (sin dependencias). */
(function () {
  document.querySelectorAll('.flt').forEach(function (bar) {
    var sec = bar.parentElement, cards = sec.querySelectorAll('.card'), count = sec.querySelector('.count');
    bar.addEventListener('click', function (ev) {
      var b = ev.target.closest('.chip'); if (!b) return;
      bar.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', String(c === b)); });
      var f = b.dataset.f, v = b.dataset.v, n = 0;
      cards.forEach(function (c) {
        var ok = !f || (c.getAttribute('data-' + f) || '').split('|').indexOf(v) > -1;
        c.hidden = !ok; if (ok) n++;
      });
      if (count) count.textContent = n + (n === 1 ? ' diseño' : ' diseños');
    });
  });
})();

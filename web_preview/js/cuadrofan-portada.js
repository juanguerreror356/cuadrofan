// Portada v2: atajos a la galería, chips de equipo visibles solo en Fútbol.
const $ = s => document.querySelector(s);
const clubes = $('#cf-clubes'), notaFut = $('.cf-nota-fut');
function syncClubes() {
  const fut = document.querySelector('[data-category="futbol"]')?.getAttribute('aria-pressed') === 'true';
  if (clubes) clubes.hidden = !fut; if (notaFut) notaFut.hidden = !fut;
  const actual = $('#club-filter')?.value || 'todos';
  document.querySelectorAll('.cf-club').forEach(b => b.setAttribute('aria-pressed', String((b.dataset.cfClub || 'todos') === actual)));
}
function filtrar(cat, club, scroll) {
  document.querySelector(`[data-category="${cat}"]`)?.click();
  const sel = $('#club-filter');
  if (sel) { sel.value = club || 'todos'; sel.dispatchEvent(new Event('change')); }
  syncClubes();
  if (scroll) $('#disenos')?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  window.cfTrack?.('filtro', {origen: 'portada', categoria: cat, equipo: club || ''});
}
document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-cf-filtro]');
  if (b) { ev.preventDefault(); filtrar(b.dataset.cfFiltro, b.dataset.cfClub, !b.hasAttribute('data-noscroll')); return; }
  if (ev.target.closest('[data-category]')) setTimeout(syncClubes, 0);
});
syncClubes();

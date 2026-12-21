// Portada: filtros desde colecciones/fútbol hacia la galería, y enlaces de diseño al estudio.
const $ = s => document.querySelector(s);
function filtrar(cat, club) {
  const tab = document.querySelector(`[data-category="${cat}"]`);
  if (tab) tab.click();
  const sel = $('#club-filter');
  if (sel) { sel.value = club || 'todos'; sel.dispatchEvent(new Event('change')); }
  $('#disenos')?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  window.cfTrack?.('filtro', {origen: 'portada', categoria: cat, equipo: club || ''});
}
document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-cf-filtro]');
  if (b) { ev.preventDefault(); filtrar(b.dataset.cfFiltro, b.dataset.cfClub); return; }
  const a = ev.target.closest('[data-design-link]');
  if (a) {
    const card = document.querySelector(`.design-preview[data-design="${a.dataset.designLink}"]`);
    if (card) { ev.preventDefault(); card.click(); }
  }
});

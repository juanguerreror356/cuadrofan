const $ = (selector, context = document) => context.querySelector(selector);
const $$ = (selector, context = document) => [...context.querySelectorAll(selector)];
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
const normal = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const categories = {mascotas:'Mascotas', parejas:'Parejas', familia:'Familia', futbol:'Fútbol'};
const representatives = {mascotas:'H-globo-golden', parejas:'H-pareja-brindis', familia:'H-papa-hijo-cumple', futbol:'H-hincha-millos'};
const categoryPictures = {mascotas:'/assets/images-cuadros-art-globo-golden.webp', parejas:'/assets/images-cuadros-art-pareja-brindis.webp', familia:'/assets/images-cuadros-art-mama-grado.webp', futbol:'/assets/images-cuadros-art-hincha-millos.webp'};
const DRAFT_KEY = 'cuadrofan-studio-v9';
const FAVORITES_KEY = 'cuadrofan-favoritos-v9';
const readStorage = (key, fallback) => {try {return JSON.parse(localStorage.getItem(key)) ?? fallback;} catch {return fallback;}};
const saved = readStorage(DRAFT_KEY, {});
const futbolFields = ['equipo','camiseta','lugar'];
const state = {equipo:'', camiseta:'', lugar:'', category:'mascotas', designId:'H-globo-golden', occasion:'', phrase:'', idea:'', cropX:50, cropY:50, step:0, photos:[], activePhoto:0};
let catalog = [], listings = [], filtered = [], pageNumber = 0, galleryCategory = 'todos', club = 'todos', onlyFavorites = false, scene = null, worldView = 'front', presentation = [], toastTimer;
const favorites = new Set(Array.isArray(readStorage(FAVORITES_KEY, [])) ? readStorage(FAVORITES_KEY, []) : []);
const dialog = $('#studio-modal');
const pageSize = 8;
const findDesign = id => catalog.find(design => design.id === id);
const currentDesign = () => findDesign(state.designId);
const currentPhoto = () => state.photos[state.activePhoto] ?? state.photos[0];
const event = (name, props = {}) => {const data = {event:name, ...props}; document.dispatchEvent(new CustomEvent('cuadrofan:event', {detail:data})); if(Array.isArray(window.dataLayer)) window.dataLayer.push(data);};

function toast(message) {clearTimeout(toastTimer); $('#toast').textContent = message; $('#toast').hidden = false; toastTimer = setTimeout(() => $('#toast').hidden = true, 4500);}
function persist() {try {localStorage.setItem(DRAFT_KEY, JSON.stringify({version:1, category:state.category, designId:state.designId, occasion:state.occasion, phrase:state.phrase, idea:state.idea, equipo:state.equipo, camiseta:state.camiseta, lugar:state.lugar, cropX:state.cropX, cropY:state.cropY}));} catch {} }
function saveFavorites() {try {localStorage.setItem(FAVORITES_KEY, JSON.stringify([...favorites]));} catch {} $('#favorites-count').textContent = favorites.size;}
function syncFutbol() {$('#studio-futbol').hidden = state.category !== 'futbol'; const club = currentDesign()?.clubName; $('#studio-equipo').placeholder = club ? `${club}, o el que prefieras` : 'El que sea, hasta el del barrio';}
function syncFields() {futbolFields.forEach(key => $(`#studio-${key}`).value = state[key]); $('#studio-occasion').value = state.occasion; $('#studio-phrase').value = state.phrase; $('#studio-idea').value = state.idea; $('#crop-x').value = state.cropX; $('#crop-y').value = state.cropY;}

function updatePreview() {
  const design = currentDesign(), photo = currentPhoto();
  const image = $('#studio-art');
  $('#studio-modal').dataset.category = state.category;
  image.src = photo?.url ?? design?.art ?? categoryPictures[state.category];
  image.alt = photo ? 'Tu fotografía original como referencia en el marco' : `Referencia ilustrativa: ${design?.title ?? categories[state.category]}`;
  $('#studio-frame').classList.toggle('is-framed', !photo && !!design?.framed);
  $('#studio-frame').style.setProperty('--crop-x', `${state.cropX}%`);
  $('#studio-frame').style.setProperty('--crop-y', `${state.cropY}%`);
  $('#studio-preview-phrase').textContent = state.phrase;
  $('#studio-preview-phrase').hidden = !state.phrase;
  $('#preview-crop').hidden = !photo;
  $('#studio-preview-label').textContent = photo ? `Tu foto original · ${photo.width} × ${photo.height} px` : 'Ejemplo de estilo · 20 × 25 cm';
}

function updateWorld() {
  const design = currentDesign();
  const art = design?.art ?? categoryPictures[state.category];
  $('#world-label').textContent = (design?.title ?? `Tu propia idea · ${categories[state.category]}`).toUpperCase();
  const fallback = $('#world-fallback img');
  if(worldView === 'front' && !$('.cf-intro')) {fallback.src = art; fallback.alt = design?.title ?? 'Ilustración de referencia';}
  scene?.setArt(art, !!design?.framed);
}

function setWorldView(view, {stop = true} = {}) {
  if(stop) stopPresentation();
  worldView = view;
  $$('[data-world-view]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.worldView === view)));
  const fallback = $('#world-fallback');
  fallback.dataset.view = view;
  const img = $('img', fallback);
  img.src = view === 'kit' ? '/assets/images-kit-full.webp' : view === 'back' ? '/assets/images-kraft.webp' : currentDesign()?.art ?? categoryPictures[state.category];
  img.alt = view === 'kit' ? 'Ejemplo del kit completo CuadroFan' : view === 'back' ? 'Textura ilustrativa del respaldo kraft' : 'Ilustración de referencia en el marco';
  $('.fallback-frame', fallback).style.cssText = view === 'kit' ? 'border:0;padding:0;background:transparent;box-shadow:none;transform:rotate(-5deg);width:95%' : '';
  $('#world-caption').textContent = view === 'kit' ? 'Ejemplo del kit de mascotas · Cuadro, hoja y stickers' : view === 'back' ? 'Representación del respaldo y el soporte plegable' : 'Vista ilustrativa del producto · Marco blanco';
  scene?.setView(view);
}

function stopPresentation() {presentation.forEach(clearTimeout); presentation = []; $('#play-presentation span').textContent = 'Ver presentación';}
function playPresentation() {
  if(presentation.length) {stopPresentation(); return;}
  $('#play-presentation span').textContent = 'Detener';
  [{at:0,view:'front'},{at:2400,view:'back'},{at:4700,view:'kit'},{at:7600,view:'front'}].forEach(item => presentation.push(setTimeout(() => setWorldView(item.view, {stop:false}), item.at)));
  presentation.push(setTimeout(stopPresentation, 9000));
}

function chooseDesign(id, {open = false} = {}) {
  const design = findDesign(id); if(!design) return;
  state.category = design.category; state.designId = design.id;
  persist(); updatePreview(); updateWorld(); syncStudioOptions();
  event('design_select', {design:design.id, category:design.category});
  if(open) openStudio(1);
}

function syncStudioOptions() {
  $$('.studio-category').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.studioCategory === state.category)));
  const select = $('#studio-design');
  select.replaceChildren(new Option('Mi propia idea', ''));
  catalog.filter(design => design.category === state.category).forEach(design => select.add(new Option(design.title, design.id)));
  select.value = state.designId ?? '';
}

function openStudio(step = 0) {
  if(!catalog.length) {toast('El estudio está terminando de cargar. Puedes explorar las colecciones mientras tanto.'); return;}
  stopPresentation(); syncStudioOptions(); syncFields(); updatePreview(); showStep(step, false);
  if(!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  event('customizer_open', {category:state.category, design:state.designId});
}

function closeStudio() {dialog.close(); if(location.hash === '#crear') history.replaceState(null, '', location.pathname + location.search);}
function showStep(number, move = true) {syncFutbol(); 
  state.step = Math.min(2, Math.max(0, number));
  $$('.studio-step').forEach(step => step.hidden = Number(step.dataset.step) !== state.step);
  const titles = ['Elige un diseño', 'Cuéntanos los detalles', 'Revisa y envíalo'];
  $('#studio-title').innerHTML = titles[state.step];
  $('#studio-step-label').textContent = `Paso ${state.step + 1} de 3`;
  $('#studio-progress-fill').style.width = `${(state.step + 1) / 3 * 100}%`;
  $('#studio-back').hidden = state.step === 0;
  $('#studio-next').hidden = state.step === 2;
  $('#studio-next').textContent = state.step === 0 ? 'Seguir con los detalles' : 'Revisar mi pedido';
  if(state.step === 2) renderSummary();
  if(move) {$('#studio-title').focus({preventScroll:true}); if(innerWidth < 581) dialog.scrollTo({top:$('.studio-content').offsetTop - 58, behavior:reducedMotion ? 'instant' : 'smooth'});}
}

function getSummaryText() {
  const design = currentDesign();
  return ['Hola CuadroFan, quiero personalizar mi cuadro.', '', `Categoría: ${categories[state.category]}.`, ...(state.category === 'futbol' ? [`Equipo: ${state.equipo.trim() || design?.clubName || 'te cuento en el chat'}.`, state.camiseta ? `Camiseta: ${state.camiseta}.` : null, state.lugar ? `Lugar: ${state.lugar}.` : null] : []), `Referencia: ${design?.title ?? 'Mi propia idea'}${design ? ` (${design.id})` : ''}.`, state.occasion ? `Ocasión: ${state.occasion}.` : null, state.phrase.trim() ? `Frase: ${state.phrase.trim()}` : null, state.idea.trim() ? `Mi idea: ${state.idea.trim()}` : null, '', 'Formato: cuadro 20 × 25 cm, marco blanco.', 'Incluye dos hojas para colorear y stickers.', 'Precio de referencia: desde $79.000 COP. Envío aparte.', 'Quiero confirmar el diseño, el total y la fecha de entrega.', '', state.photos.length ? `Tengo ${state.photos.length} foto(s) de referencia para adjuntar en este chat.` : 'Comparto mis fotos de referencia en este chat.'].filter(line => line !== null).join('\n');
}

function renderSummary() {
  const design = currentDesign();
  const entries = [['Historia', categories[state.category]],['Referencia',design?.title ?? 'Mi propia idea'],['Fotos',state.photos.length ? `${state.photos.length} para compartir en el chat` : 'Las comparto en el chat'],...(state.category === 'futbol' ? [['Equipo',state.equipo.trim() || design?.clubName || 'Lo cuento en el chat'],['Camiseta',state.camiseta || 'Que me propongan'],['Lugar',state.lugar || 'Como en la referencia']] : []),['Ocasión',state.occasion || 'Porque sí también cuenta'],['Frase',state.phrase.trim() || 'Sin frase'],['Mi idea',state.idea.trim() || 'La cuento en el chat'],['El kit','Cuadro 20 × 25 cm, dos hojas para colorear y stickers']].filter(([,value]) => !['Que me propongan','Como en la referencia','Porque sí también cuenta','Sin frase','La cuento en el chat'].includes(value));
  $('#order-summary').innerHTML = entries.map(([label,value]) => `<div><dt>${escapeHTML(label)}</dt><dd>${escapeHTML(value)}</dd></div>`).join('') + '<div class="summary-total"><dt>Precio</dt><dd>$79.000<small>Envío aparte. Te confirmamos el total por WhatsApp.</small></dd></div>';
  $('#attachment-reminder').textContent = state.photos.length ? `Al abrir WhatsApp, adjunta tus ${state.photos.length} foto(s) con el clip del chat. La web no las envía automáticamente.` : '';
  $('#studio-whatsapp').href = 'https://wa.me/573023571724?text=' + encodeURIComponent(getSummaryText());
  $('#share-photos').hidden = true;
  try {$('#share-photos').hidden = !state.photos.length || !navigator.canShare?.({files:state.photos.map(photo => photo.file)});} catch {}
  const related = listings.filter(listing => listing.category === state.category);
  $('#market-summary').textContent = `Ver publicaciones de ${categories[state.category].toLowerCase()} en Mercado Libre (${related.length})`;
  $('#market-links').replaceChildren();
  for(const listing of related) {const link = document.createElement('a'); link.href = listing.url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = `${listing.name} · ${listing.id}`; $('#market-links').append(link);}
  event('order_review', {category:state.category, design:state.designId, photos:state.photos.length});
}

function renderPhotos() {
  if(state.activePhoto >= state.photos.length) state.activePhoto = Math.max(0, state.photos.length - 1);
  $('#photo-thumbs').innerHTML = state.photos.map((photo,index) => `<div class="photo-thumb ${index === state.activePhoto ? 'is-active' : ''}"><button type="button" data-photo-preview="${index}" aria-label="Previsualizar foto ${index + 1}"><img src="${photo.url}" alt="Foto de referencia ${index + 1}"></button><button type="button" class="photo-remove" data-photo-remove="${index}" aria-label="Quitar foto ${index + 1}">×</button></div>`).join('');
  updatePreview();
}

async function addPhotos(files) {
  const messages = [];
  for(const file of [...files]) {
    if(state.photos.length >= 4) {messages.push('Puedes elegir hasta 4 fotos.'); break;}
    if(!['image/jpeg','image/png','image/webp','image/avif'].includes(file.type)) {messages.push('Usa JPG, PNG, WebP o AVIF. Para fotos HEIC de iPhone, exporta una copia como JPG.'); continue;}
    if(file.size > 15 * 1024 * 1024) {messages.push('Una foto supera 15 MB. Elige una copia más pequeña.'); continue;}
    if(state.photos.some(photo => photo.file.name === file.name && photo.file.size === file.size && photo.file.lastModified === file.lastModified)) continue;
    const url = URL.createObjectURL(file), image = new Image();
    try {image.src = url; await image.decode(); if(!image.naturalWidth) throw new Error('Invalid image'); state.photos.push({file,url,width:image.naturalWidth,height:image.naturalHeight}); if(Math.min(image.naturalWidth,image.naturalHeight) < 800) messages.push('Una foto es pequeña. Si tienes la original con más resolución, será una mejor referencia.');}
    catch {URL.revokeObjectURL(url); messages.push('No pudimos abrir una foto. Prueba una copia JPG o PNG.');}
  }
  $('#photo-status').textContent = messages.length ? [...new Set(messages)].join(' ') : `${state.photos.length} de 4 fotos elegidas. Se previsualizan solo en esta pestaña; debes compartirlas al continuar.`;
  renderPhotos(); event('photos_select', {count:state.photos.length});
}

function searchCorpus(design) {
  let terms = `${design.title} ${design.category} ${design.club ?? ''}`;
  if(design.category === 'parejas') terms += ' aniversario boda amor novios pareja regalo';
  if(design.category === 'familia') terms += ' familia mama papa hijo hija madre padre grado cumpleanos';
  if(design.category === 'futbol') terms += ' futbol equipo hincha estadio idolo jugador';
  if(design.category === 'mascotas') terms += design.id.includes('gato') ? ' mascota gato felino' : ' mascota perro perrito peludo';
  return normal(terms);
}

function renderCatalog() {
  const query = normal($('#catalog-search').value.trim());
  const words = query.split(/\s+/).filter(Boolean);
  filtered = catalog.filter(design => (galleryCategory === 'todos' || design.category === galleryCategory) && (club === 'todos' || design.club === club) && (!onlyFavorites || favorites.has(design.id)) && words.every(word => searchCorpus(design).includes(word)));
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize)); pageNumber = Math.min(pageNumber, pages - 1);
  const visible = filtered.slice(0, (pageNumber + 1) * pageSize);
  $('#design-grid').innerHTML = visible.map(design => `<article class="design-card"><div class="design-picture ${design.framed ? 'is-framed' : ''} ${design.card ? 'is-card' : ''}"><button type="button" class="design-preview" data-design="${design.id}" aria-label="Personalizar: ${escapeHTML(design.title)}"><img src="${design.card ?? design.art}" alt="Ilustración de referencia: ${escapeHTML(design.title)}" width="447" height="547" loading="lazy" decoding="async"></button><button type="button" class="design-favorite" data-favorite="${design.id}" aria-pressed="${favorites.has(design.id)}" aria-label="${favorites.has(design.id) ? 'Quitar de guardadas' : 'Guardar'}: ${escapeHTML(design.title)}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8Z"/></svg></button><button type="button" class="design-select" data-design="${design.id}" aria-label="Elegir ${escapeHTML(design.title)}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 19 19 5M5 5h14v14"/></svg></button></div><div class="design-meta"><div><h3>${escapeHTML(design.title)}</h3><p>${escapeHTML(design.clubName ?? categories[design.category])}</p></div></div></article>`).join('');
  $('#design-grid').setAttribute('aria-busy', 'false'); $('#design-grid').hidden = !visible.length;
  $('#catalog-empty').hidden = !!visible.length;
  $('#catalog-count').textContent = `${filtered.length} ${filtered.length === 1 ? 'historia' : 'historias'}${query ? ' para tu búsqueda' : ' para hacer tuyas'}`;
  $('#catalog-page').textContent = `Viendo ${visible.length} de ${filtered.length}`; $('#catalog-next').textContent = `Ver ${Math.min(pageSize, filtered.length - visible.length)} diseños más`;
  $('#catalog-prev').disabled = pageNumber === 0; $('#catalog-next').disabled = pageNumber >= pages - 1;
  $$('[data-category]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.category === galleryCategory)));
  $('.club-filter').hidden = galleryCategory !== 'futbol';
  $('#favorites-filter').setAttribute('aria-pressed', String(onlyFavorites));
}

const compareExamples = {
  'pareja-perro':{before:'/assets/transformacion-pareja-perro-antes.webp',after:'/assets/transformacion-pareja-perro-despues.webp',label:'pareja con su perro'},
  mascotas:{before:'/assets/images-cuadros-foto-original-pastor.webp',after:'/assets/images-cuadros-art-pastor-parque.webp',label:'paseo con una mascota'},
  parejas:{before:'/assets/images-cuadros-foto-original-picnic.webp',after:'/assets/images-cuadros-art-picnic-monserrate.webp',label:'pareja en un picnic'},
  familia:{before:'/assets/images-cuadros-foto-original-cumple.webp',after:'/assets/images-cuadros-art-papa-hijo-cumple.webp',label:'celebración de cumpleaños'}
};

function bindEvents() {
  $$('[data-open-studio]').forEach(button => button.addEventListener('click', () => openStudio(0)));
  $$('[data-own-idea]').forEach(button => button.addEventListener('click', () => {state.designId = null; state.idea = $('#catalog-search').value.slice(0,400); persist(); openStudio(1);}));
  $('#studio-close').addEventListener('click', closeStudio);
  dialog.addEventListener('click', e => {if(e.target !== dialog) return; const box = dialog.getBoundingClientRect(); if(e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) closeStudio();});
  dialog.addEventListener('close', () => {if(location.hash === '#crear') history.replaceState(null, '', location.pathname + location.search);});
  $('#studio-next').addEventListener('click', () => showStep(state.step + 1));
  $('#studio-back').addEventListener('click', () => showStep(state.step - 1));
  $('#studio-design').addEventListener('change', e => {state.designId = e.target.value || null; persist(); updatePreview(); updateWorld();});
  $('#own-idea-option').addEventListener('click', () => {state.designId = null; persist(); syncStudioOptions(); updatePreview(); showStep(1);});
  $('#studio-categories').addEventListener('click', e => {const button = e.target.closest('[data-studio-category]'); if(!button) return; state.category = button.dataset.studioCategory; state.designId = representatives[state.category]; syncStudioOptions(); persist(); updatePreview(); updateWorld();});
  [...futbolFields.map(key => [`studio-${key}`,key]),['studio-occasion','occasion'],['studio-phrase','phrase'],['studio-idea','idea']].forEach(([id,key]) => $(`#${id}`).addEventListener('input', e => {state[key] = e.target.value; persist(); if(key === 'phrase') updatePreview();}));
  [['crop-x','cropX'],['crop-y','cropY']].forEach(([id,key]) => $(`#${id}`).addEventListener('input', e => {state[key] = Number(e.target.value); persist(); updatePreview();}));
  $('#studio-photos').addEventListener('change', async e => {const files = [...e.target.files]; e.target.value = ''; await addPhotos(files);});
  const zone = $('.upload-zone');
  zone.addEventListener('dragover', e => {e.preventDefault(); zone.classList.add('is-over');});
  zone.addEventListener('dragleave', () => zone.classList.remove('is-over'));
  zone.addEventListener('drop', async e => {e.preventDefault(); zone.classList.remove('is-over'); await addPhotos(e.dataTransfer.files);});
  $('#photo-thumbs').addEventListener('click', e => {const remove = e.target.closest('[data-photo-remove]'), preview = e.target.closest('[data-photo-preview]'); if(remove) {const index = Number(remove.dataset.photoRemove); URL.revokeObjectURL(state.photos[index].url); state.photos.splice(index,1); $('#photo-status').textContent = state.photos.length ? `${state.photos.length} de 4 fotos elegidas. Se comparten manualmente en el chat.` : 'Opcional. También puedes compartirlas directamente en el chat.'; renderPhotos();} else if(preview) {state.activePhoto = Number(preview.dataset.photoPreview); renderPhotos();}});
  $('#clear-draft').addEventListener('click', () => {state.photos.forEach(photo => URL.revokeObjectURL(photo.url)); Object.assign(state,{equipo:'',camiseta:'',lugar:'',category:'mascotas',designId:'H-globo-golden',occasion:'',phrase:'',idea:'',cropX:50,cropY:50,photos:[],activePhoto:0}); try {localStorage.removeItem(DRAFT_KEY);} catch {} syncFields(); syncStudioOptions(); renderPhotos(); updateWorld(); showStep(0); $('#photo-status').textContent = 'Opcional. También puedes compartirlas directamente en el chat.'; toast('Borrador borrado de este dispositivo.');});
  $('#copy-summary').addEventListener('click', async () => {try {await navigator.clipboard.writeText(getSummaryText()); toast('Resumen copiado.');} catch {const area = document.createElement('textarea'); area.value = getSummaryText(); dialog.append(area); area.select(); const copied = document.execCommand('copy'); area.remove(); toast(copied ? 'Resumen copiado.' : 'Selecciona el resumen del pedido y cópialo desde tu navegador.');}});
  $('#studio-whatsapp').addEventListener('click', () => event('whatsapp_open', {category:state.category, design:state.designId, photos:state.photos.length}));
  $('#share-photos').addEventListener('click', async () => {try {await navigator.share({title:'Mi solicitud CuadroFan',text:getSummaryText(),files:state.photos.map(photo => photo.file)});} catch(error) {if(error.name !== 'AbortError') toast('No se pudo compartir. Puedes adjuntar las fotos directamente en WhatsApp.');}});
  $$('[data-category]').forEach(button => button.addEventListener('click', () => {galleryCategory = button.dataset.category; club = 'todos'; $('#club-filter').value = 'todos'; pageNumber = 0; renderCatalog(); if(galleryCategory !== 'todos') {state.category = galleryCategory; state.designId = representatives[galleryCategory]; persist(); updateWorld(); updatePreview();}}));
  $('#catalog-search').addEventListener('input', () => {pageNumber = 0; renderCatalog();});
  $('#club-filter').addEventListener('change', e => {club = e.target.value; pageNumber = 0; renderCatalog();});
  $('#favorites-filter').addEventListener('click', () => {onlyFavorites = !onlyFavorites; pageNumber = 0; renderCatalog();});
  $('#design-grid').addEventListener('click', e => {const favorite = e.target.closest('[data-favorite]'), design = e.target.closest('[data-design]'); if(favorite) {const id = favorite.dataset.favorite; favorites.has(id) ? favorites.delete(id) : favorites.add(id); saveFavorites(); renderCatalog();} else if(design) chooseDesign(design.dataset.design,{open:true});});
  for(const [id,delta] of [['catalog-prev',-1],['catalog-next',1]]) $(`#${id}`).addEventListener('click', () => {pageNumber += delta; renderCatalog();});
  $$('[data-transformation]').forEach(button => button.addEventListener('click', () => {const item = compareExamples[button.dataset.transformation]; $('#compare-before').src = item.before; $('#compare-after').src = item.after; $('#compare-before').alt = `Fotografía de referencia: ${item.label}`; $('#compare-after').alt = `Ilustración de referencia: ${item.label}`; $$('[data-transformation]').forEach(other => other.setAttribute('aria-pressed', String(other === button)));}));
  $('#comparison-range').addEventListener('input', e => {$('#comparison').style.setProperty('--split', `${e.target.value}%`); e.target.setAttribute('aria-valuetext', `${e.target.value}% fotografía y ${100 - e.target.value}% ilustración`);});
  $$('[data-world-view]').forEach(button => button.addEventListener('click', () => setWorldView(button.dataset.worldView)));
  $('#play-presentation').addEventListener('click', playPresentation);
  const menu = $('.menu-toggle');
  menu.addEventListener('click', () => {const open = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(open)); menu.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú'); $('#mobile-nav').hidden = !open;});
  $$('#mobile-nav a').forEach(link => link.addEventListener('click', () => {$('#mobile-nav').hidden = true; menu.setAttribute('aria-expanded','false'); menu.setAttribute('aria-label','Abrir menú');}));
  document.addEventListener('keydown', e => {if(e.key === 'Escape') {$('#mobile-nav').hidden = true; menu.setAttribute('aria-expanded','false');}});
  new IntersectionObserver(([entry]) => {$('.mobile-order-bar').hidden = entry.isIntersecting;}, {threshold:.1}).observe($('#inicio'));
  window.addEventListener('hashchange', () => {if(location.hash === '#crear') openStudio(0);});
  window.addEventListener('pagehide', e => {if(e.persisted)return;state.photos.forEach(photo => URL.revokeObjectURL(photo.url)); stopPresentation(); scene?.dispose();});
}

async function start() {
  try {
    const responses = await Promise.all([fetch('data/catalogo.json'),fetch('data/publicaciones.json')]);
    if(responses.some(response => !response.ok)) throw new Error('No se pudo cargar el catálogo.');
    [catalog,listings] = await Promise.all(responses.map(response => response.json()));
    const first = ['H-globo-golden','H-gato-submarino','H-pareja-brindis','H-yorkie-bici','H-papa-hijo-cumple','H-hincha-millos','H-picnic-monserrate','H-hincha-nacional'];
    catalog.sort((a,b) => {const ai = first.indexOf(a.id), bi = first.indexOf(b.id); return (ai < 0 ? 99 : ai) - (bi < 0 ? 99 : bi);});
    if(saved && typeof saved === 'object') {
      if(categories[saved.category]) state.category = saved.category;
      state.designId = findDesign(saved.designId)?.category === state.category ? saved.designId : representatives[state.category];
      if(saved.designId === null) state.designId = null;
      for(const key of ['occasion','phrase','idea',...futbolFields]) if(typeof saved[key] === 'string') state[key] = saved[key].slice(0,key === 'idea' ? 400 : 60);
      for(const key of ['cropX','cropY']) if(Number.isFinite(saved[key])) state[key] = Math.min(100,Math.max(0,saved[key]));
    }
    const params = new URLSearchParams(location.search);
    if(categories[params.get('categoria')]) {state.category = params.get('categoria'); state.designId = representatives[state.category]; galleryCategory = state.category;}
    if(findDesign(params.get('diseno'))) {const design = findDesign(params.get('diseno')); state.category = design.category; state.designId = design.id; galleryCategory = state.category;}
    if(params.get('equipo')) {state.equipo = params.get('equipo').slice(0,50); state.category = 'futbol'; state.designId = null; galleryCategory = 'futbol';}
    $('#studio-equipos').innerHTML = [...new Set(catalog.map(design => design.clubName).filter(Boolean))].sort().map(name => `<option value="${escapeHTML(name)}">`).join('');
    const linked = (params.get('idea') ?? '').trim().slice(0,400);
    if(linked) {let previous = ''; try {previous = localStorage.getItem('cf-idea-enlace') ?? ''; localStorage.setItem('cf-idea-enlace', linked);} catch {}
      state.designId = null; if(!state.idea.trim() || state.idea === previous) state.idea = linked;}
    $('#studio-categories').innerHTML = Object.entries(categories).map(([id,label]) => `<button type="button" class="studio-category" data-studio-category="${id}" aria-pressed="${id === state.category}"><img src="${categoryPictures[id]}" alt="" width="400" height="270" loading="lazy"><span>${label}</span></button>`).join('');
    for(const id of [...favorites]) if(!findDesign(id)) favorites.delete(id);
    saveFavorites(); syncFields(); syncStudioOptions(); updatePreview(); updateWorld(); renderCatalog(); bindEvents();
    if(location.hash === '#crear' || params.has('diseno') || params.has('categoria')) openStudio(params.has('diseno') || linked ? 1 : 0);
    event('page_enter', {page:location.pathname});
    // El 3D pesa: se carga cuando la persona empieza a usar la página, no mientras se pinta la primera pantalla.
    if(!navigator.connection?.saveData) await new Promise(ready => {const start = () => {signals.forEach(name => window.removeEventListener(name, start)); ready();}; const signals = ['pointerdown','pointermove','touchstart','wheel','scroll','keydown']; signals.forEach(name => window.addEventListener(name, start, {passive:true}));});
    else return;
    try {const module = await import('./cuadrofan-world.js'); scene = await module.createWorld($('#world-canvas'), $('#world')); updateWorld(); scene.setView(worldView); window.cfWorld = scene; dispatchEvent(new CustomEvent('cf:world')); $('#world').classList.add('ready'); $('#world').dataset.renderer = 'webgl';}
    catch(error) {$('#world').dataset.renderer = 'fallback'; $('#world-hint span').textContent = 'Explora el cuadro, el reverso y el kit'; console.warn('CuadroFan: se usa la vista alternativa del producto.',error.message);}
  } catch(error) {$('#design-grid').setAttribute('aria-busy','false'); $('#catalog-count').textContent = 'Explora las colecciones completas en los enlaces de abajo.'; console.error(error);}
}

start();

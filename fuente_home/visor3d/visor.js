// Visor 3D de un diseño: el mismo marco del recorrido (copiado del cuadro real) con el dibujo que escogió la persona.
// Se arma con esbuild hacia fuente_home/js/cuadrofan-visor3d.js (ver operacion/CONTINUAR.md).
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {marco, laminaDe} from '../../prototipos/recorrido-3d/fuente/piezas.js';

const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches, su = t => t * t * (3 - 2 * t);
let R, E, cam, m, sombra, vivo = false, lienzo, texAct = null, medida = '';
const giro = {y: -.5, x: .06, vy: 0, meta: null}, est = {ex: 0, exM: 0, pata: 0, pataM: 0}; let tocado = false;

function monta(canvas) {
  lienzo = canvas; R = new THREE.WebGLRenderer({canvas, antialias: true}); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.05;
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; E = new THREE.Scene(); E.background = new THREE.Color('#edebe8'); cam = new THREE.PerspectiveCamera(28, 1, .1, 30);
  const pm = new THREE.PMREMGenerator(R); E.environment = pm.fromScene(new RoomEnvironment(), .04).texture; E.environmentIntensity = .75;
  const sol = new THREE.DirectionalLight('#fff4e4', 1.9); sol.position.set(2.2, 2.6, 3.4); const atras = new THREE.DirectionalLight('#fff6ea', .95); atras.position.set(-2.4, 2.6, -2.2); atras.castShadow = true; atras.shadow.mapSize.set(1024, 1024); Object.assign(atras.shadow.camera, {left: -1.2, right: 1.2, top: 1.2, bottom: -1.2, near: .5, far: 8}); atras.shadow.normalBias = .01; atras.shadow.radius = 4; E.add(sol, atras);
  m = marco(laminaDe(null)); E.add(m); m.userData.vidrio.material.envMapIntensity = .5; const [gan, pata] = m.userData.tabla.children; Object.assign(gan.material, {metalness: .85, roughness: .32, envMapIntensity: 1}); gan.material.color.set('#a9adb1'); gan.castShadow = true; m.userData.tabla.material.envMapIntensity = .5; pata.material.color.set('#e9e2d8');
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, '#2a221866'); g.addColorStop(1, '#2a221800'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  sombra = new THREE.Mesh(new THREE.PlaneGeometry(2.1, .7), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false})); sombra.rotation.x = -Math.PI / 2; sombra.position.y = -.82; E.add(sombra);
  let ax = 0, ay = 0, abajo = false;
  canvas.addEventListener('pointerdown', e => { abajo = true; tocado = true; ax = e.clientX; ay = e.clientY; giro.meta = null; giro.vy = 0; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', e => { if (!abajo) return; const dx = (e.clientX - ax) * .009; giro.y += dx; giro.vy = dx * 60; giro.x = Math.min(.6, Math.max(-.5, giro.x + (e.clientY - ay) * .005)); ax = e.clientX; ay = e.clientY; });
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => abajo = false);
  canvas.addEventListener('keydown', e => { const d = {ArrowLeft: -.35, ArrowRight: .35}[e.key]; if (d) { tocado = true; giro.meta = (giro.meta ?? giro.y) + d; e.preventDefault(); } });
}

function talla() {
  const w = lienzo.clientWidth, h = lienzo.clientHeight, k = w + 'x' + h; if (k === medida || !w || !h) return; medida = k;
  R.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); R.setSize(w, h, false); cam.aspect = w / h; const alto = 1.72, ancho = 1.62, t = Math.tan(cam.fov * Math.PI / 360);
  cam.position.set(0, .06, Math.max(alto / 2 / t, ancho / 2 / t / cam.aspect) + .3); cam.lookAt(0, -.03, 0); cam.updateProjectionMatrix();
}

let antes = 0;
function cuadro(ms) {
  if (!vivo) return; requestAnimationFrame(cuadro); const dt = Math.min(.05, (ms - antes) / 1000 || .016); antes = ms; talla();
  if (giro.meta !== null) { giro.y += (giro.meta - giro.y) * (1 - Math.exp(-dt * 5)); if (Math.abs(giro.meta - giro.y) < .002) giro.meta = null; }
  else { giro.y += giro.vy * dt; giro.vy *= Math.exp(-dt * 3.2); if (!tocado && !calmo) giro.y = -.42 * Math.cos(ms / 1700); }
  const paso = calmo ? 1 : dt / .9; for (const k of ['ex', 'pata']) { const f = est[k + 'M']; est[k] = est[k] < f ? Math.min(f, est[k] + paso) : Math.max(f, est[k] - paso); }
  const ex = su(est.ex), u = m.userData; m.rotation.set(giro.x, giro.y, 0); u.mold.position.z = ex * .34; u.vidrio.position.z = .045 + ex * .14; u.tabla.position.z = .006 - ex * .26; u.pata.rotation.x = .5 * su(est.pata);
  m.scale.setScalar(1 - .1 * ex); sombra.scale.x = .55 + .45 * Math.abs(Math.cos(giro.y)); R.render(E, cam);
}

const cerca = a => a + Math.round((giro.y - a) / (2 * Math.PI)) * 2 * Math.PI;
export function vista(v) { tocado = true; giro.vy = 0; est.exM = v === 'partes' ? 1 : 0; est.pataM = v === 'detras' ? 1 : 0; giro.meta = cerca(v === 'detras' ? Math.PI + .5 : v === 'partes' ? -.78 : -.28); }
export async function abre(canvas, url) {
  if (!R) monta(canvas);
  const im = new Image(); im.src = url; await im.decode();
  const t = new THREE.Texture(im); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const r = im.width / im.height / .8; if (r > 1) { t.repeat.x = 1 / r; t.offset.x = (1 - 1 / r) / 2; } else { t.repeat.y = r; t.offset.y = (1 - r) / 2; } t.needsUpdate = true;
  const mat = m.userData.lamina.material; mat.map = t; mat.needsUpdate = true; texAct?.dispose(); texAct = t;
  tocado = false; Object.assign(giro, {y: -.42, x: .06, vy: 0, meta: null}); Object.assign(est, {ex: 0, exM: 0, pata: 0, pataM: 0}); medida = ''; if (!vivo) { vivo = true; requestAnimationFrame(cuadro); }
}
export const cierra = () => { vivo = false; };

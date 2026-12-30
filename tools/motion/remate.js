// Remate 3D de los clips: el último cuadro del video se mete en un marco, gira y del otro lado está la ilustración.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {marco, laminaDe} from '../../prototipos/recorrido-3d/fuente/piezas.js';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), pr = (t, a, b) => cl((t - a) / (b - a)), io = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, sal = x => 1 - (1 - x) ** 4;
const R = new THREE.WebGLRenderer({canvas: document.getElementById('c'), antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setPixelRatio(1); R.setSize(1080, 1920, false);
const P = new THREE.Scene(), D = .8889 / Math.tan(15 * Math.PI / 180), C = new THREE.PerspectiveCamera(30, .5625, .05, 40); C.position.z = D;
P.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture; P.environmentIntensity = .62; const s = new THREE.DirectionalLight('#fff1dc', 2); s.position.set(-2.4, 3, 4); P.add(s);
const tex = async (u, cx = .5) => { const i = new Image(); i.src = u; await i.decode(); const t = new THREE.Texture(i); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const r = i.width / i.height / .8; if (r > 1) { t.repeat.x = 1 / r; t.offset.x = cl(cx - .5 / r, 0, 1 - 1 / r); } else { t.repeat.y = r; t.offset.y = (1 - r) / 2; } t.needsUpdate = true; return t; };
const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'); x.filter = 'blur(20px)'; x.fillStyle = '#2a1c10'; x.fillRect(48, 48, 160, 160);
export async function arma({cuadro, cx, dibujo, T}) {
  const a = await tex(cuadro, cx), b = await tex(dibujo), g = new THREE.Group(), A = marco(laminaDe(a)), B = marco(laminaDe(b)); for (const m of [A, B]) { m.userData.vidrio.material.envMapIntensity = .5; g.add(m); m.scale.setScalar(1); }
  A.userData.lamina.material = new THREE.MeshBasicMaterial({map: a, toneMapped: false});
  const so = new THREE.Mesh(new THREE.PlaneGeometry(1.95, 2.3), new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false})); so.position.z = -.35; P.add(so, g);
  return t => { const d = t - T, u = io(pr(d, 0, .85)), v = io(pr(d, .5, 1.45)), k = 1 + (.68 - 1) * u, giro = v * Math.PI * 2, w = pr(d, 1.45, 6); R.domElement.style.visibility = d >= 0 ? 'visible' : 'hidden'; if (d < 0) return;
    const e = 1 - sal(pr(d, 5.0 + (window.SUB || 0), 5.6 + (window.SUB || 0))) * .0; g.scale.setScalar(k * e); g.rotation.y = giro + .16 * Math.sin((d - 1.45) * 1.1) * pr(d, 1.45, 2.2); g.rotation.z = -.05 * Math.sin(Math.PI * v); g.position.set(0, (window.ALTO ? window.ALTO(t) : 0), .5 * Math.sin(Math.PI * v)); A.visible = v < .5; B.visible = !A.visible;
    so.scale.set(k * (.35 + .65 * Math.abs(Math.cos(giro))), k, 1); so.position.y = g.position.y - .05; so.material.opacity = .55 * u; R.render(P, C); };
}

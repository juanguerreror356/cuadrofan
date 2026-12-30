// El marco real en 3D, cuadro por cuadro y con fondo transparente. Lo usa tools/motion/giro_cuadros.js
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {marco, laminaDe} from '../../prototipos/recorrido-3d/fuente/piezas.js';
let R, E, cam, m;
window.prepara = async (url, tam) => {
  const c = document.createElement('canvas'); document.body.append(c); R = new THREE.WebGLRenderer({canvas: c, antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setPixelRatio(1); R.setSize(tam, tam, false); R.setClearColor(0, 0); R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = .96;
  E = new THREE.Scene(); cam = new THREE.PerspectiveCamera(26, 1, .1, 30); const pm = new THREE.PMREMGenerator(R); E.environment = pm.fromScene(new RoomEnvironment(), .04).texture; E.environmentIntensity = .7;
  const sol = new THREE.DirectionalLight('#fff4e4', 2.1); sol.position.set(2.4, 2.8, 3.2); const atras = new THREE.DirectionalLight('#fff6ea', 1.1); atras.position.set(-2.4, 2.6, -2.4); E.add(sol, atras);
  m = marco(laminaDe(null)); E.add(m); m.userData.vidrio.material.envMapIntensity = .75; const [gan] = m.userData.tabla.children; Object.assign(gan.material, {metalness: .85, roughness: .32}); gan.material.color.set('#a9adb1');
  const im = new Image(); im.src = url; await im.decode(); const t = new THREE.Texture(im); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const r = im.width / im.height / .8; if (r > 1) { t.repeat.x = 1 / r; t.offset.x = (1 - 1 / r) / 2; } else { t.repeat.y = r; t.offset.y = (1 - r) / 2; } t.needsUpdate = true;
  m.userData.lamina.material.map = t; m.userData.lamina.material.needsUpdate = true; cam.position.set(0, .02, 1.9 / 2 / Math.tan(13 * Math.PI / 180)); cam.lookAt(0, 0, 0);
};
window.saca = (y, x) => { m.rotation.set(x, y, 0); R.render(E, cam); return R.domElement.toDataURL('image/webp', .95); };

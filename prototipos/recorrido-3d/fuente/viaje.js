// Recorrido 3D de CuadroFan. El scroll dice en qué momento vamos (T, de 0 a 7); los objetos se mueven con su propio
// tiempo y peso, y el dedo los toca. Nunca se bloquea el scroll del navegador.
import * as THREE from 'three';
import * as P from './piezas.js';

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t, su = t => t * t * (3 - 2 * t);
const tr = (x, a, b) => su(lim((x - a) / (b - a))), rebote = t => { const n = 7.5625, d = 2.75; return t < 1 / d ? n * t * t : t < 2 / d ? n * (t -= 1.5 / d) * t + .75 : t < 2.5 / d ? n * (t -= 2.25 / d) * t + .9375 : n * (t -= 2.625 / d) * t + .984375; };
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches, V3 = THREE.Vector3;

const FILA = [['H-golden-aurora', 'Bajo la aurora boreal', 0], ['H-picnic-monserrate', 'La tarde en Monserrate', 1], ['H-hincha-millos-ella', 'Hincha hasta en la pared', 2], ['H-papa-hijo-cumple', 'El cumpleaños de tu hijo', 3], ['H-gato-velero', 'Navegando bajo las estrellas', 0], ['B-CF-023', 'Amor sobre dos ruedas', 1], ['B-CF-106', 'Familia tricolor', 2], ['H-mama-grado', 'Eres nuestro orgullo', 3], ['H-globo-golden', 'A bordo del globo', 0]];
const CAT = [['Mascotas', 'mascotas'], ['Parejas', 'parejas'], ['Fútbol', 'futbol'], ['Familia', 'familia']], NF = FILA.length, SUELO = -.707;

// ---------- tiempo propio: valores que van hacia su meta en segundos, no en píxeles ----------
const an = {}; let dt = .016;
const va = (n, meta, dur, ini = 0) => { let v = an[n] ?? ini; const p = dt / dur; v = v < meta ? Math.min(meta, v + p) : Math.max(meta, v - p); return an[n] = v; };
const res = {}; const resorte = (n, meta, k = 90, c = 12) => { const r = res[n] ??= {x: meta, v: 0}, pasos = 2; for (let i = 0; i < pasos; i++) { const h = Math.min(dt, .05) / pasos; r.v += ((meta - r.x) * k - r.v * c) * h; r.x += r.v * h; } return r.x; };

async function empezar() {
  const R = new THREE.WebGLRenderer({canvas: $('#gl'), antialias: true, powerPreference: 'high-performance'});
  R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.02; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
  const E = new THREE.Scene(), cam = new THREE.PerspectiveCamera(35, 1, .05, 60), NOCHE = new THREE.Color('#2b343d'), TALLER = new THREE.Color('#46525d'); E.background = NOCHE.clone(); E.fog = new THREE.Fog(NOCHE.clone(), 30, 60);

  // reflejos: un cuarto oscuro con ventana y dos difusores
  { const s = new THREE.Scene(); s.background = new THREE.Color('#12171c'); const pl = (w, h, x, y, z, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k), side: 2})); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
    for (const x of [-1, 1]) for (const y of [-1, 1]) pl(1.7, 2.1, -4.5 + x * .95, 3 + y * 1.15, 6, '#dfe9f5', 7); pl(5, 1.2, 5, 4, 3, '#ffdcae', 4); pl(9, 9, 0, 9, 0, '#8fa2b5', .7); pl(3, 6, 8, 0, -2, '#93a8bd', 1.1);
    E.environment = new THREE.PMREMGenerator(R).fromScene(s, .03).texture; }

  const I = n => `img/${n}.webp`, artes = {};
  const [luz, estuco, carton, lineas, stk, logo, tAtras, tMasc, tCan] = await Promise.all([P.textura(I('luz'), {color: false}), P.textura(I('estuco'), {color: false, repite: .8}), P.textura(I('carton'), {color: false, repite: 1}), P.textura(I('lineas')), P.textura(I('stickers')), P.textura(I('logo')), P.textura(I('m-canasto-atras')), P.textura(I('m-mascotas')), P.textura(I('m-canasto')),
    ...[...FILA.map(f => f[0]), 'H-gato-submarino'].map(async n => artes[n] = await P.textura(I(n))), document.fonts.load('700 100px Familjen'), document.fonts.load('700 40px Manrope')]);
  P.aire.uG.value = carton; const gris = carton.clone(); gris.colorSpace = THREE.SRGBColorSpace;

  // luces reales: una con sombra (la mueve el dedo) y el ambiente
  const foco = new THREE.SpotLight('#ffe6c8', 0, 0, .5, .75, 2); foco.castShadow = true; foco.shadow.mapSize.set(1024, 1024); foco.shadow.camera.near = .5; foco.shadow.camera.far = 14; foco.shadow.bias = -.0006; foco.shadow.normalBias = .012; foco.shadow.radius = 5; E.add(foco, foco.target);
  const amb = new THREE.HemisphereLight('#a9bed2', '#4b4038', .5); E.add(amb);

  // ===== 1. PARED =====
  const pared = new THREE.Group(), uP = {tLuz: {value: luz}, uSep: {value: 1.7}}; E.add(pared);
  { const s = new THREE.Shape([[-9, -7], [9, -7], [9, 8], [-9, 8]].map(a => new THREE.Vector2(...a))); s.holes.push(new THREE.Path([[-.5, -.625], [-.5, .625], [.5, .625], [.5, -.625]].map(a => new THREE.Vector2(...a))));
    const m = new THREE.MeshStandardMaterial({color: '#5a6268', roughness: .93, normalMap: estuco, normalScale: new THREE.Vector2(.12, .12), envMapIntensity: .25});
    m.onBeforeCompile = q => { Object.assign(q.uniforms, uP, {uLk: {value: P.lamparas.k}}); q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vQ;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvQ=position.xy;');
      q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vQ; uniform sampler2D tLuz; uniform vec3 uLk; uniform float uSep; float lz(vec2 p){float v=texture2D(tLuz,clamp(vec2(p.x+2.,p.y+2.6)/4.,.003,.997)).r;return pow(v,2.2);}')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n float eL=uLk.y*lz(vQ)+uLk.x*lz(vQ+vec2(uSep,0.))+uLk.z*lz(vQ-vec2(uSep,0.)); totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.72,.44)*eL*2.7*clamp(1.+normal.y*2.4,.4,1.8);'); };
    const w = new THREE.Mesh(new THREE.ShapeGeometry(s), m); w.receiveShadow = true; pared.add(w); }
  const mIzq = P.marco(P.laminaDe(artes['H-picnic-monserrate'])), mDer = P.marco(P.laminaDe(artes['H-gato-submarino'])), mCen = P.marco(); mCen.userData.tabla.visible = false;
  const lams = [P.lampara(), P.lampara(), P.lampara()]; pared.add(mIzq, mDer, mCen, ...lams);
  let tit, tit2; const polvo = (() => { const n = 90, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([(Math.random() - .5) * 5, Math.random() * 3.4 - 1.5, .15 + Math.random() * 1.6], i * 3); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3));
    const m = new THREE.Points(g, new THREE.PointsMaterial({color: '#ffdfb0', size: .011, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false})); pared.add(m); return m; })();
  // el marco del final: vacío, para la foto de la persona
  const invita = P.lienzo(800, 1000, (x, w, h) => { x.fillStyle = '#efece4'; x.fillRect(0, 0, w, h); x.strokeStyle = '#8b9299'; x.lineWidth = 5; x.setLineDash([26, 20]); x.strokeRect(70, 70, w - 140, h - 140); x.setLineDash([]); x.lineWidth = 12; x.strokeStyle = '#2b343d'; x.beginPath(); x.moveTo(w / 2 - 62, 440); x.lineTo(w / 2 + 62, 440); x.moveTo(w / 2, 378); x.lineTo(w / 2, 502); x.stroke(); x.fillStyle = '#2b343d'; x.textAlign = 'center'; x.font = '600 78px Familjen'; x.fillText('Tu foto', w / 2, 640); });
  const matTu = P.matColorea(invita, invita, luz, true), mTu = P.marco(matTu); mTu.visible = false; pared.add(mTu);

  // ===== 2. MUNDO DE PAPEL =====
  const mundo = new THREE.Group(); E.add(mundo); const nubes = [], globos = [];
  { const cielo = new THREE.Mesh(new THREE.PlaneGeometry(150, 80), new THREE.ShaderMaterial({uniforms: P.aire, depthWrite: false, vertexShader: 'varying float y;void main(){y=position.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uB; uniform vec3 uS0,uS1,uS2; varying float y;void main(){vec3 a=uS0,b=uS1,c=uS2;float t=y/14.;vec3 k=mix(a,b,smoothstep(-.16,.12,t));k=mix(k,c,smoothstep(.05,1.,t));gl_FragColor=vec4(k*uB,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'})); cielo.position.set(0, 0, -34); cielo.renderOrder = -10; mundo.add(cielo);
    const sol = new THREE.Mesh(new THREE.CircleGeometry(1.7, 48), P.papel({color: '#fbe3b4', lejos: 400})); sol.position.set(-6.5, 3.4, -33); mundo.add(sol);
    [['#8fa9ba', -30, 1.1, 2.3, 60], ['#6f8fa0', -25, .5, 2.0, 50], ['#54767f', -20, -.1, 1.7, 42], ['#3f6260', -15.5, -.9, 1.5, 36], ['#2f4d43', -11.5, -1.75, 1.2, 30]].forEach(([c, z, y, a, an_], i) => { const m = new THREE.Mesh(P.cordillera(i + 2, an_, a, 2.2 + i * .3), P.papel({color: c, lejos: 60})); m.position.set(i * 1.3 - 2, y, z); mundo.add(m); });
    const g = [1, 2, 3, 4].map(k => P.nube(k)), bl = P.papel({color: '#fff6e6', pie: '#c3d0dc', lejos: 60}), az = P.papel({color: '#c9d7e2', pie: '#93a9bb', lejos: 60}), DZ = -2.1;
    const pon = (x, y, z, e, v = .1, m = bl) => { const n = new THREE.Mesh(g[nubes.length % 4], m); z += DZ; n.position.set(x, y, z); n.scale.set(e, e, 1); n.userData = {x, y, v, f: Math.random() * 6}; nubes.push(n); mundo.add(n); };
    pon(-1.12, -1.1, -1.85, 1.15, .015); pon(-1.25, -.6, -1.9, .95, .015); pon(-2.1, -.8, -2.1, 1.1, .02, az); pon(1.05, -1.16, -1.75, 1.2, .015); pon(-.05, -1.42, -1.6, 1.7, .015); pon(-1.7, -.62, -2.5, 1.2, .03, az); pon(1.85, -.55, -3.2, 1.3, .03, az);
    pon(-1.7, .55, -4, .9, .09); pon(1.9, .2, -4.6, 1.1, .08); pon(3, 1.7, -6, 1.3, .07); pon(-2.6, 1.6, -7, 1.5, .07); pon(2.4, -.6, -7.5, 1.7, .06); pon(-3.4, -.7, -8.5, 2, .06); pon(.8, 2.6, -9.5, 1.6, .06); pon(5, .6, -11, 2.4, .05); pon(-5.5, .9, -12, 2.4, .05);
    // banco de nubes que tapa la salida
    for (let i = 0; i < 15; i++) { pon((i % 5 - 2) * 1.7 + (i % 3) * .3, .3 + Math.floor(i / 5) * .85, -13.6 - (i % 4) * .22, 2.1, .03, i % 3 ? bl : az); nubes.at(-1).userData.banco = i % 5 < 2 || i % 5 === 2 && i % 2 ? -1 : 1; }
    const col = [['#c2542f', '#f1e4c7', '#d99b36'], ['#2f5d6e', '#f1e4c7'], ['#7a2f3c', '#e8b48a', '#f1e4c7'], ['#d99b36', '#f1e4c7', '#54767f']];
    [[2.5, 1.05, -6.2, .62], [-2.3, 1.5, -8.2, .8], [1.3, 2.2, -10.6, .7], [-4.6, 2.5, -13, .9]].forEach(([x, y, z, e], i) => { const b = P.globo(col[i]); b.position.set(x, y, z + DZ); b.scale.setScalar(e); b.userData = {y, f: i * 1.7, v: .1 + i * .03}; globos.push(b); mundo.add(b); }); }
  // cuatro mundos en el mismo sitio: cada uno entra y sale a su manera. Medidas: el vidrio del cuadro mide 1 × 1,25
  const FZ = -4.1, esc = new THREE.Group(); mundo.add(esc); const M = [];
  const pieza = (t, w, h, orden, sombra = 0) => { const g = new THREE.Group(), geo = new THREE.PlaneGeometry(w, h); geo.translate(0, h / 2, 0); if (sombra) { const s = new THREE.Mesh(geo, P.papel({map: t, sombra: true, opac: .36})); s.position.set(sombra * .5, -sombra * .55, -sombra); s.renderOrder = orden; g.add(s); } const m = new THREE.Mesh(geo, P.papel({map: t, lejos: 90})); m.renderOrder = orden + 1; g.add(m); g.userData.t = t; return g; };
  const nuevo = i => { const g = new THREE.Group(); g.visible = false; esc.add(g); return M[i] = {g, z: {}}; };
  { const m = nuevo(0), W = 1.03, y0 = -.645, a = pieza(tAtras, W, W, 2), p = pieza(tMasc, W, W, 4, .03), c = pieza(tCan, W, W, 6, .04), gran = P.globo(['#b8432c', '#e0912f', '#6b2745', '#d9662b'], false); a.position.set(0, y0, -.06); p.position.set(0, y0, 0); c.position.set(0, y0, .06); gran.scale.setScalar(1.24); gran.position.set(0, 1.56, -.12); m.g.add(a, p, c, gran); m.z = {p, gran}; }
  // los otros tres llegan después de abrir la página
  const resto = Promise.all(['parejas', 'picnic', 'futbol', 'tribuna', 'familia', 'torta'].map(n => P.textura(I('m-' + n)))).then(([par, pic, fut, tri, fam, tor]) => {
    [par, pic, fut, tri, fam, tor].forEach(t => R.initTexture(t)); const papelN = P.papel({color: '#fff6e6', pie: '#c3d0dc', lejos: 60});
    { const m = nuevo(1), p = pieza(par, .8, .998, 2, .03), c = pieza(pic, .46, .396, 4, .05), n = new THREE.Mesh(P.nube(6), papelN); n.scale.set(.86, .62, 1); n.position.set(0, -.5, -.05); p.position.set(0, -.44, 0); c.position.set(.13, -.53, .13); m.g.add(n, p, c); m.z = {p, c}; }
    { const m = nuevo(2), t = pieza(tri, 1.62, 1.394, 2), p = pieza(fut, .514, 1.05, 4, .16); t.position.set(0, -.6, -.32); p.position.set(0, -.47, .02); m.g.add(t, p); m.z = {t, p}; }
    { const m = nuevo(3), p = pieza(fam, .379, 1.1, 2), c = pieza(tor, .42, .499, 4, .05); p.position.set(-.14, -.5, 0); c.position.set(.13, -.53, .14); m.g.add(p, c); m.z = {p, c}; }
    const ve = M.map(m => m.g.visible); M.forEach(m => m.g.visible = true); R.compile(E, cam); M.forEach((m, i) => m.g.visible = ve[i]); });
  const NP = 64, papelitos = new THREE.InstancedMesh(new THREE.PlaneGeometry(.028, .044), new THREE.MeshBasicMaterial({side: 2, fog: false}), NP), dP = [...Array(NP)].map((_, i) => ({x: (Math.random() - .5) * 1.7, f: Math.random(), z: -.5 + Math.random() * .9, v: .16 + Math.random() * .16, g: 1 + Math.random() * 3})), oP = new THREE.Object3D(); papelitos.frustumCulled = false; papelitos.visible = false; esc.add(papelitos);
  const COLP = {2: ['#1f3f9c', '#f7f3ea', '#3f63c4'], 3: ['#e0912f', '#c2442c', '#2f5d8e', '#f7f3ea']}; { const c = new THREE.Color('#fff'); for (let i = 0; i < NP; i++) papelitos.setColorAt(i, c); }
  const CIELO = [['#efda9c', '#ccdee8', '#6591b2', '#dfe6ea'], ['#f6c79a', '#efd9c6', '#8796b4', '#f2e0d2'], ['#e6ecef', '#b3d3ec', '#4a83bd', '#dbe7f2'], ['#f6dfa6', '#dfe6dc', '#7fb0bb', '#f3ead6']].map(l => l.map(c => new THREE.Color(c)));

  // ===== 3. TALLER: fila, kit, hoja y caja =====
  const taller = new THREE.Group(); taller.visible = false; E.add(taller);
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({color: '#5b6873', roughness: .95, envMapIntensity: .2})); piso.rotation.x = -Math.PI / 2; piso.position.y = SUELO; piso.receiveShadow = true; taller.add(piso);
  const fila = FILA.map(([id], i) => { const piv = new THREE.Group(), m = P.marco(P.laminaDe(artes[id])); m.position.y = P.H / 2; piv.add(m); piv.position.y = SUELO; taller.add(piv); return {piv, m, ang: 0, v: 0, hun: 0}; });
  const F = fila[NF - 1], fM = F.m.userData;
  const palabra = t => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, .36), new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, fog: false, toneMapped: false, map: P.lienzo(2048, 737, (x, w, h) => { x.font = '700 400px Familjen'; x.letterSpacing = '-14px'; let f = 400; const k = x.measureText(t).width; f = Math.min(560, 400 * 1960 / k); x.font = `700 ${f}px Familjen`; x.letterSpacing = `${-f * .035}px`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#93a2ae'; x.fillText(t, w / 2, h * .74); })})); m.position.z = -5.2; m.renderOrder = -5; taller.add(m); return m; };
  const palabras = [...CAT.map(c => palabra(c[0])), palabra('$79.000')];
  // hoja y máscara de color
  const cM = document.createElement('canvas'); cM.width = 320; cM.height = 400; const xM = cM.getContext('2d'); xM.fillRect(0, 0, 320, 400); xM.lineCap = xM.lineJoin = 'round'; const tM = new THREE.CanvasTexture(cM);
  const matH = P.matColorea(lineas, artes['H-globo-golden'], tM), gH = new THREE.PlaneGeometry(1.06, 1.31, 14, 14); { const a = gH.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i); a.setZ(i, .008 + .03 * Math.max(0, (x + y) * .8 - .55) ** 1.5 * 3 + .02 * Math.max(0, (-x - y) * .8 - .6)); } gH.computeVertexNormals(); }
  const hoja = new THREE.Mesh(gH, matH); hoja.castShadow = hoja.receiveShadow = true; hoja.visible = false; taller.add(hoja);
  const cP = document.createElement('canvas'); cP.width = 72; cP.height = 90; const xP = cP.getContext('2d', {willReadFrequently: true}); xP.drawImage(artes['H-globo-golden'].image, 0, 0, 72, 90); const pix = xP.getImageData(0, 0, 72, 90).data;
  const lap = P.lapiz(); lap.visible = false; taller.add(lap);
  // calcomanías
  const plancha = new THREE.Group(), gP = new THREE.Mesh(new THREE.BoxGeometry(1, .006, 1), new THREE.MeshStandardMaterial({color: '#e9e4d8', roughness: .55})); gP.castShadow = gP.receiveShadow = true; plancha.add(gP); plancha.visible = false; taller.add(plancha);
  const calc = [...Array(6)].map((_, i) => { const m = P.calcomania(stk, i); m.receiveShadow = true; taller.add(m); m.visible = false; return m; }); let extra = 0;
  // caja
  const paso = (n, a, b) => P.lienzo(1024, 1220, (x, w, h) => { x.fillStyle = '#b88e5f'; x.fillRect(0, 0, w, h); x.globalAlpha = .55; x.globalCompositeOperation = 'multiply'; x.drawImage(carton.image, 0, 0, w, h); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.fillStyle = '#2c1f12'; x.font = '700 620px Familjen'; x.textBaseline = 'alphabetic'; x.fillText(n, 60, 560); x.font = '700 104px Familjen'; x.letterSpacing = '-3px'; a.forEach((l, i) => x.fillText(l, 76, 740 + i * 104)); x.letterSpacing = '0px'; x.font = '600 52px Manrope'; b.forEach((l, i) => x.fillText(l, 78, 760 + a.length * 104 + i * 68)); });
  const caja = P.caja(gris, [paso('1', ['Mandas', 'tus fotos'], ['Por WhatsApp. Sirven', 'las del celular.']), paso('2', ['Apruebas', 'la propuesta'], ['Con hasta 2 ajustes', 'sin costo.']), paso('3', ['Pagas'], ['Nequi, Daviplata', 'o transferencia.']), paso('4', ['Sale para', 'tu casa'], ['En menos de 24 horas desde', 'que apruebas. El viaje', 'depende de tu ciudad.'])]); taller.add(caja);
  const cinta = new THREE.Mesh(new THREE.PlaneGeometry(1, .24), new THREE.MeshStandardMaterial({roughness: .4, map: P.lienzo(1600, 260, (x, w, h) => { x.fillStyle = '#f1ede3'; x.fillRect(0, 0, w, h); x.fillStyle = '#2b343d'; x.font = '600 86px Familjen'; x.letterSpacing = '-2px'; x.textBaseline = 'middle'; x.fillText('Historias que sí puedes enmarcar.', 70, h / 2 + 4); })})); cinta.rotation.x = -Math.PI / 2; cinta.receiveShadow = true; const cintaG = new THREE.Group(); cintaG.add(cinta); caja.add(cintaG);
  const sello = new THREE.Mesh(new THREE.CircleGeometry(.23, 48), new THREE.MeshStandardMaterial({map: logo, transparent: true, roughness: .4})); sello.rotation.x = -Math.PI / 2; sello.castShadow = true; caja.add(sello);

  // ---------- medidas según pantalla ----------
  let cel = false, asp = 1, K = {}; const dist = h => h * 1.5858;
  function medidas() {
    const w = innerWidth, h = $('#gl').clientHeight || innerHeight; R.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75) * calidad); R.setSize(w, h, false); asp = w / h; cel = asp < .85; cam.aspect = asp; cam.updateProjectionMatrix();
    const Hp = cel ? Math.max(4.35, 2.02 / asp) : Math.max(2.95, 5.2 / asp), cy = cel ? .52 : .3, sep = cel ? 1.42 : 1.72, D = dist(Hp); uP.uSep.value = sep; mIzq.position.x = -sep; mDer.position.x = sep; lams.forEach((l, i) => l.position.x = (i - 1) * sep);
    P.lamparas.pos.forEach((v, i) => v.set((i - 1) * sep, 1, .46));
    for (const x of [tit, tit2]) if (x) { pared.remove(x); x.geometry.dispose(); }
    if (cel) { const t = Math.min(.335, Hp * asp * .93 / 5.65); tit = P.letrero(['Historias que', 'sí puedes', 'enmarcar.'], t, .95); tit.position.set(0, 1.4 + t * 1.95, .004); tit2 = P.letrero(['¿Y la tuya?'], Math.min(.42, Hp * asp * .8 / 4.6)); tit2.position.set(0, 1.42, .004); }
    else { const t = Math.min(.33, Hp * asp * .9 / 14.42); tit = P.letrero(['Historias que sí puedes enmarcar.'], t); tit.position.set(0, 1.27, .004); tit2 = P.letrero(['¿Y la tuya?'], .4); tit2.position.set(0, 1.24, .004); }
    pared.add(tit, tit2);
    // las capas del cuadro calzan con el marco vistas desde la entrada
    { const s = (D - FZ) / D; esc.scale.setScalar(s); esc.position.set(0, cy * (1 - s), FZ); }
    const zin = FZ + (cel ? 3.95 : 3.7), yf = esc.position.y; K.D = D; K.cy = cy;
    K.a = [[0, 0, cy, D, 0, cy, 0], [.42, 0, cy, D * .97, 0, cy, 0], [.93, 0, yf * .5, .95, 0, yf * .7, FZ], [1.07, (cel ? 0 : -.85) - .34, yf + .1, zin, cel ? 0 : -.85, yf + .02, FZ], [1.63, (cel ? 0 : -.7) + .36, yf + .14, zin - .1, cel ? 0 : -.85, yf + .04, FZ], [1.75, 1.75, yf + .7, -2.7, .9, .7, -7.5], [1.87, .8, 1.15, -7.8, 0, 1.2, -15], [2, .2, 1.3, -15, 0, 1.3, -17.7]];
    const hq = cel ? Math.max(3.3, 1.62 / asp) : 2.5, dq = dist(hq), qy = cel ? 1.5 : 1.2, ql = cel ? .2 : .12, hs = cel ? Math.max(3.45, 1.5 / asp) : 2.25, ds = dist(hs), hb = cel ? Math.max(3.5, 1.62 / asp) : 2.5, db = dist(hb); K.hq = hq;
    K.sx = cel ? 0 : .72; K.cz = 4.2; K.hz = cel ? -.12 : 0;
    const mz = cel ? .04 : 0;
    K.b = [[2, 0, 1.7, dq * 1.5, 0, 0, -.4], [2.1, 0, qy, dq, 0, ql, 0], [2.93, 0, qy, dq, 0, ql, 0], [3.14, 0, .42, dq * (cel ? 1.24 : 1.1), 0, cel ? .2 : .06, 0], [3.86, 0, .42, dq * (cel ? 1.24 : 1.1), 0, cel ? .2 : .06, 0], [4.13, 0, SUELO + ds, mz + .35, 0, SUELO, mz], [4.9, 0, SUELO + ds, mz + .35, 0, SUELO, mz], [5.08, 0, SUELO + db, K.cz + .45 - (cel ? .28 : .1), 0, SUELO, K.cz - (cel ? .28 : .1)], [5.93, 0, SUELO + db * .97, K.cz + .3 - (cel ? .28 : .1), 0, SUELO, K.cz - (cel ? .28 : .1)], [6, 0, SUELO + db * .7, K.cz + .2, 0, SUELO, K.cz]];
    const H6 = cel ? Math.max(3.7, 1.75 / asp) : 3.25, c6 = cel ? .1 : .06; K.c = [[6, 0, c6, dist(H6) * .72, 0, c6, 0], [6.3, 0, c6, dist(H6), 0, c6, 0], [7, 0, c6, dist(H6), 0, c6, 0]];
    palabras.forEach((m, i) => { const z = 5.2 + dq, a = 2 * z * .3153 * asp * (cel ? 1.0 : .92); m.scale.set(a, a, 1); m.userData.y = cel ? 1.35 + .12 * a : 1.15 - .02 * a; m.userData.a = a; });
    // plancha de calcomanías: 3×2 acostada en celular, 2×3 parada en computador
    const co = cel ? 3 : 2, fi = 6 / co; gP.scale.set(co * .3 + .06, 1, fi * .3 + .06); K.pl = cel ? [0, .99] : [1.72, .02]; K.cal = calc.map((_, i) => [(i % co - (co - 1) / 2) * .3, (Math.floor(i / co) - (fi - 1) / 2) * .3]);
    K.des = cel ? [[-.5, -.62, .3], [.52, .42, -.25], [-.52, .4, .2], [.52, -.66, -.3], [-.2, 1.42, .1], [.36, 1.42, -.2]] : [[.2, -.55, .25], [1.22, .56, -.3], [.18, .5, -.2], [1.26, -.56, .2], [-.12, .1, .3], [1.3, .05, -.15]]; }
  function camara(T) {
    const L = T < 2 ? K.a : T < 6 ? K.b : K.c; let i = 0; while (i < L.length - 2 && T > L[i + 1][0]) i++;
    const a = L[Math.max(0, i - 1)], b = L[i], c = L[i + 1], d = L[Math.min(L.length - 1, i + 2)], h = c[0] - b[0], t = lim((T - b[0]) / h), t2 = t * t, t3 = t2 * t, r = [];
    for (let j = 1; j < 7; j++) { const quieto = (p, q) => Math.abs(p[j] - q[j]) < .03; let m1 = i ? (c[j] - a[j]) / (c[0] - a[0]) * h : 0, m2 = i < L.length - 2 ? (d[j] - b[j]) / (d[0] - b[0]) * h : 0; if (quieto(b, c)) m1 = m2 = 0; if (i && quieto(a, b)) m1 = 0; if (i < L.length - 2 && quieto(c, d)) m2 = 0; r.push((2 * t3 - 3 * t2 + 1) * b[j] + (t3 - 2 * t2 + t) * m1 + (3 * t2 - 2 * t3) * c[j] + (t3 - t2) * m2); } return r; }

  // ---------- dedo ----------
  const dedo = {x: 0, y: 0, sx: 0, sy: 0, t: -9, giro: 0, vg: 0, toca: false, x0: 0, y0: 0, ax: 0}, rayo = new THREE.Raycaster(), gl = $('#gl'); let ahora = 0, T = 0, Tm = 0;
  const mueve = (x, y) => { dedo.x = x / innerWidth * 2 - 1; dedo.y = 1 - y / innerHeight * 2; dedo.t = ahora; };
  gl.addEventListener('touchstart', e => { const t = e.touches[0]; mueve(t.clientX, t.clientY); Object.assign(dedo, {toca: true, x0: t.clientX, y0: t.clientY, ax: t.clientX, li: e.timeStamp}); }, {passive: true});
  gl.addEventListener('touchmove', e => { const t = e.touches[0]; dedo.vg += (t.clientX - dedo.ax) * .012; dedo.ax = t.clientX; mueve(t.clientX, t.clientY); }, {passive: true});
  gl.addEventListener('touchend', e => { dedo.toca = false; const t = e.changedTouches[0], dx = t.clientX - dedo.x0, dy = t.clientY - dedo.y0; if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) { const d = dx < 0 ? 1 : -1; if (T > 2 && T < 3) irA(actual + d); else if (T > 1 && T < 1.66) irMundo(mu + d); } }, {passive: true});
  addEventListener('mousemove', e => { if (e.buttons && dedo.toca) dedo.vg += (e.clientX - dedo.ax) * .009; dedo.ax = e.clientX; mueve(e.clientX, e.clientY); });
  gl.addEventListener('mousedown', e => { dedo.toca = true; dedo.x0 = dedo.ax = e.clientX; }); addEventListener('mouseup', e => { if (dedo.toca && T > 2 && T < 3 && Math.abs(e.clientX - dedo.x0) > 60) irA(actual + (e.clientX < dedo.x0 ? 1 : -1)); dedo.toca = false; });
  gl.addEventListener('click', () => { if (T > 6.1) $('#foto').click(); else if (T > 1 && T < 1.66) irMundo(mu + 1); else if (T > 4 && T < 5) extra++; else if (T > 2 && T < 3) irA(actual + 1); });
  addEventListener('keydown', e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d && T > 2 && T < 3) irA(actual + d); else if (d && T > 1 && T < 1.66) irMundo(mu + d); });
  if (matchMedia('(pointer: coarse)').matches && (!document.featurePolicy || document.featurePolicy.allowsFeature('accelerometer'))) addEventListener('deviceorientation', e => { if (e.gamma == null || ahora - dedo.t < 1.5) return; dedo.x = lim(e.gamma / 28, -1, 1); dedo.y = lim((45 - e.beta) / 35, -1, 1); dedo.gi = true; }, {passive: true});

  // ---------- scroll ----------
  const sec = $$('section'); const tiempo = () => { const y = scrollY + 1; let k = 0; while (k < sec.length - 1 && sec[k + 1].offsetTop <= y) k++; const s = sec[k], alto = k === sec.length - 1 ? s.offsetHeight - innerHeight : s.offsetHeight; return k + lim((y - s.offsetTop) / alto, 0, .9999); };
  let actual = 0; const irA = i => { i = lim(i, 0, NF - 1); const s = sec[2]; scrollTo({top: s.offsetTop + s.offsetHeight * (.1 + (i + .5) / NF * .84), behavior: calmo ? 'auto' : 'smooth'}); };
  let mu = 0; const M0 = 1.06, M1 = 1.64, irMundo = i => { i = lim(i, 0, 3); const s = sec[1]; scrollTo({top: s.offsetTop + s.offsetHeight * (M0 - 1 + (i + .5) / 4 * (M1 - M0)), behavior: calmo ? 'auto' : 'smooth'}); };
  const bot = $$('#mundos button'), frase = $('#frase'), FRASE = ['Tú y tu perro, en globo sobre los Andes.', 'Ustedes dos, de picnic entre las nubes.', 'Tu hincha, en pleno grito de gol.', 'Papá e hijo, el día del cumpleaños.']; bot.forEach((b, i) => b.onclick = () => irMundo(i));
  const textos = [[-1, .16], [1.05, 1.66], [2.09, 2.95], [3.1, 3.9], [4.1, 4.86], [5.5, 5.95], [6.2, 9]].map(([a, b], k) => [sec[k].querySelector('.t'), a, b]), rot = $$('#rot b'), velo = $('#velo'), nombre = $('#nombre'), ver = $('#ver');

  // ---------- pintar la hoja ----------
  let ult = null, auto = 0; const trazo = (u, v, g = 40) => { xM.strokeStyle = xM.fillStyle = 'rgba(255,255,255,.24)'; xM.lineWidth = g; const a = [u * 320, (1 - v) * 400]; xM.beginPath(); xM.moveTo(...(ult || a)); xM.lineTo(a[0] + .1, a[1]); xM.stroke(); ult = a; tM.needsUpdate = true; };
  const cTmp = new THREE.Color(), punta = new V3(), v = new V3(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), eu = new THREE.Euler();

  let listo = 0, antes = 0, lento = 0; const caidas = [];
  function cuadro(ms) {
    requestAnimationFrame(cuadro); const s = ms / 1000; dt = lim(s - antes, .001, .05); if (s - antes < .25) { lento += ((s - antes > .027 ? 1 : 0) - lento) * .03; if (lento > .7 && calidad > .5 && s - listo > 3) { calidad -= .17; lento = 0; medidas(); } } antes = s; ahora = s;
    Tm = tiempo(); const sal = Math.abs(Tm - T) > .9; T = calmo || sal && Math.abs(Tm - T) > 2.5 ? Tm : T + (Tm - T) * (1 - Math.exp(-dt * 5.5));
    if (scrollY > sec[6].offsetTop + sec[6].offsetHeight) return;
    const t0 = s - listo, idle = s - dedo.t > 2.2 && !dedo.gi; if (idle && !calmo) { dedo.x += (Math.sin(s * .5) * .55 - dedo.x) * dt * .8; dedo.y += (.25 + Math.cos(s * .37) * .35 - dedo.y) * dt * .8; } dedo.sx += (dedo.x - dedo.sx) * (1 - Math.exp(-dt * 6)); dedo.sy += (dedo.y - dedo.sy) * (1 - Math.exp(-dt * 6));
    textos.forEach(([e, a, b]) => e.classList.toggle('on', T >= a && T < b));
    const A = T < 2, B = T >= 2 && T < 6, C = T >= 6; pared.visible = A || C; mundo.visible = A; taller.visible = B;
    document.body.classList.toggle('claro', A && (cel ? mu > 0 && T > 1.1 : T > .95) || B && T < 2.03);
    const c = camara(T), ab = A && T > .85 ? tr(T, .85, 1.05) : 0, mv = calmo ? 0 : 1;
    cam.position.set(c[0] + dedo.sx * mv * (A ? mez(.12, .16, ab) : B ? (T < 3.95 ? .18 : .05) : .2), c[1] + dedo.sy * mv * (A ? mez(.12, .07, ab) : B && T > 3.95 ? 0 : .1), c[2]); cam.up.set(0, 1, 0); cam.lookAt(c[3], c[4], c[5]);
    velo.style.opacity = A ? tr(T, 1.92, 1.985) : B ? (T < 5 ? 1 - tr(T, 2, 2.05) : tr(T, 5.95, 5.995)) : 1 - tr(T, 6, 6.06); velo.style.background = T > 4 ? '#1b2229' : '#eef2f4';
    E.background.copy(B ? TALLER : NOCHE); E.fog.color.copy(E.background); E.fog.near = B ? 6 : 30; E.fog.far = B ? 13 : 60;
    if (A || C) escenaPared(A, t0, s); if (A) escenaMundo(s); if (B) escenaTaller(s);
    R.render(E, cam);
  }
  const parpadeo = (t, a) => t < a ? 0 : t < a + .07 ? .7 : t < a + .16 ? .08 : t < a + .22 ? .5 : t < a + .3 ? .2 : lim(.2 + (t - a - .3) * 2.4);
  function escenaPared(A, t0, s) {
    const tu = va('tu', T > 6.05 ? 1 : 0, 1.1), k = P.lamparas.k; mIzq.visible = mDer.visible = mCen.visible = tit.visible = A; lams[0].visible = lams[2].visible = A; mTu.visible = tit2.visible = !A;
    if (A) k.set(parpadeo(t0, 1.05), parpadeo(t0, .45), parpadeo(t0, 1.5)).multiplyScalar(1.25 + (calmo ? 0 : .03 * Math.sin(s * 7.3) * Math.sin(s * 3.1))); else k.set(0, parpadeo(tu * 1.1, .15) * 1.35, 0);
    lams.forEach((l, i) => l.userData.luz.color.setRGB(1, .84, .6).multiplyScalar(.05 + 2.2 * k.getComponent(i)));
    const f = A ? lim((t0 - 1.7) / 1.4) : tu; foco.intensity = 26 * su(f); foco.angle = .46; foco.color.set('#ffe2bf'); foco.position.set(dedo.sx * 2.3, .9 + dedo.sy * 1.5, 2.7); foco.target.position.set(dedo.sx * 1.15, (A ? K.cy : .3) + dedo.sy * .9, 0); amb.intensity = .42;
    polvo.material.opacity = .5 * Math.min(1, k.y); polvo.rotation.y = Math.sin(s * .05) * .1; polvo.position.y = (s * .012) % .4 - .2;
    if (!A) { mTu.rotation.y = resorte('tuY', dedo.sx * .16); mTu.position.z = .02; const m = matTu.userData.u; if (m.uP.value > 0 && m.uP.value < 1) m.uP.value = Math.min(1, m.uP.value + dt / 2.6); }
  }
  function escenaMundo(s) {
    P.aire.uB.value = mez(.0, 1, su(lim((s - listo - .55) / .7))); const w = calmo ? 0 : 1;
    const ce = tr(T, 1.76, 1.94), ya = T < M0 ? 0 : Math.min(3, Math.floor((T - M0) / (M1 - M0) * 4)); if (ya !== mu || !bot[mu].hasAttribute('aria-current')) { mu = ya; bot.forEach((b, i) => i === mu ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')); frase.textContent = FRASE[mu]; const c = new THREE.Color(); if (COLP[mu]) { for (let i = 0; i < NP; i++) papelitos.setColorAt(i, c.set(COLP[mu][i % COLP[mu].length])); papelitos.instanceColor.needsUpdate = true; } }
    [P.aire.uS0, P.aire.uS1, P.aire.uS2, P.aire.uN].forEach((u, j) => u.value.lerp(CIELO[mu][j], calmo ? 1 : 1 - Math.exp(-dt * 3.2)));
    // sale el que estaba y, cuando ya casi no está, entra el siguiente
    const sale = M.some((m, i) => i !== mu && (an['m' + i] ?? 0) > .45), q = M.map((m, i) => { const on = i === mu, p = calmo ? +on : va('m' + i, on && !sale ? 1 : on ? an['m' + i] ?? 0 : 0, on ? .95 : .5, i === 0 && mu === 0 ? 1 : 0); m.g.visible = p > 0; return [p, on ? 1 - (1 - p) ** 3 : su(p), on]; }), bam = (p, a, b) => { const t = lim((p - a) / (b - a)); return 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2; };
    if (M[0].g.visible) { const m = M[0], [p, e] = q[0]; m.g.position.set(w * .012 * Math.sin(s * .6), (1 - e) * 2.9 + w * .014 * Math.sin(s * 1.1), 0); m.g.rotation.z = w * .014 * Math.sin(s * .8) + (1 - e) * .1; m.z.gran.rotation.y = .13 + w * .1 * Math.sin(s * .25); m.z.p.position.y = -.645 + w * .006 * Math.sin(s * 2.2); }
    if (M[1]?.g.visible) { const m = M[1], [p, e, on] = q[1]; m.g.position.set((1 - e) * (on ? 1.9 : -1.9), w * .014 * Math.sin(s * .9), 0); m.z.p.rotation.z = w * .008 * Math.sin(s * .7); m.z.c.scale.setScalar(on ? Math.max(.001, bam(p, .45, 1)) : 1); }
    if (M[2]?.g.visible) { const m = M[2], [p, e, on] = q[2], sa = Math.abs(Math.sin(s * 2.5)); m.z.t.rotation.x = -(1 - (on ? bam(p, 0, .75) : e)) * 1.5; m.z.p.position.y = (cel ? -.41 : -.53) - (1 - (on ? bam(p, .35, 1) : e)) * 1.7 + w * .1 * sa; m.z.p.rotation.z = w * .05 * Math.sin(s * 2.5); }
    if (M[3]?.g.visible) { const m = M[3], [p, e, on] = q[3]; m.z.p.rotation.x = -(1 - (on ? bam(p, 0, .7) : e)) * 1.5; m.z.p.rotation.z = w * .018 * Math.sin(s * 1.6); const c = on ? rebote(lim((p - .3) / .7)) : e; m.z.c.position.y = (cel ? -.53 : -.585) + (1 - c) * 1.9; m.z.c.rotation.z = (1 - c) * .25; }
    const pa = va('pap', COLP[mu] && q[mu] && q[mu][0] > .6 && T > 1 ? 1 : 0, .5); papelitos.visible = pa > 0; if (pa > 0) { dP.forEach((d, i) => { const t = (d.f + (calmo ? 0 : s * d.v)) % 1; oP.position.set(d.x + .05 * Math.sin(s * d.g + i), .85 - t * 1.6, d.z); oP.rotation.set(s * d.g * w + i, s * d.g * .7 * w, i); oP.scale.setScalar(pa); oP.updateMatrix(); papelitos.setMatrixAt(i, oP.matrix); }); papelitos.instanceMatrix.needsUpdate = true; }
    for (const n of nubes) { n.position.x = n.userData.x + (n.userData.banco ? n.userData.banco * (1 - ce) * 9 : 0) + w * .16 * Math.sin(s * n.userData.v * 2 + n.userData.f); n.position.y = n.userData.y + w * .02 * Math.sin(s * .7 + n.userData.f); }
    for (const b of globos) { b.position.y = b.userData.y + w * .09 * Math.sin(s * .6 + b.userData.f); b.rotation.y = s * b.userData.v * w; b.rotation.z = w * .05 * Math.sin(s * .5 + b.userData.f); }
  }
  function escenaTaller(s) {
    foco.position.set(-2.4 + dedo.sx * .9, 4.6, 2.6 + (T > 4.9 ? K.cz * tr(T, 4.9, 5.08) : 0) - dedo.sy * .5); foco.target.position.set(0, SUELO, T > 4.9 ? K.cz * tr(T, 4.9, 5.08) : 0); foco.angle = .62; foco.intensity = 150; foco.color.set('#fff3e2'); amb.intensity = 1.45; P.lamparas.k.set(0, 0, 0);
    // --- fila: cada cuadro cae con su propio peso
    const u = lim((T - 2.1) / .84), idx = T < 2.1 ? 0 : Math.min(NF - 1, Math.floor(u * NF)); actual = idx;
    fila.forEach((f, i) => { const meta = i < idx, G = 15; if (meta) { f.v += (G * Math.sin(f.ang + .05) + .6) * dt; f.ang += f.v * dt; if (f.ang > Math.PI / 2) { f.ang = Math.PI / 2; f.v = f.v > .8 ? -f.v * .24 : 0; } } else { f.v = 0; f.ang += (0 - f.ang) * (1 - Math.exp(-dt * 7)); }
      const quieto = meta && f.ang > 1.53; f.hun = lim(f.hun + (quieto ? dt / .5 : -dt / .35)); const p = resorte('f' + i, Math.max(0, i - idx), 60, 13); f.p = p;
      if (f === F && T > 3) return; f.piv.visible = f.hun < 1 && T < 3.3; f.piv.rotation.x = f.ang; f.piv.position.set(0, SUELO + .004 - su(f.hun) * .25 + (p > .01 ? 0 : 0), -p * .8 + .1 + (meta ? f.hun * .5 : 0)); f.m.rotation.y = i === idx ? resorte('ry' + i, dedo.sx * .3) : resorte('ry' + i, 0); f.m.position.y = P.H / 2; });
    const cat = T > 3.03 ? 4 : FILA[idx][2]; palabras.forEach((m, i) => { const o = va('w' + i, i === cat && T > 2.04 && T < 3.96 ? 1 : 0, i === cat ? .55 : .3), e = 1 - (1 - o) ** 3; m.visible = o > 0; m.material.opacity = e; v.set(0, (cel ? (i === 4 ? .62 : .66) : i === 4 ? .4 : .5) - (1 - e) * .22 * (i === cat ? 1 : -1), .5).unproject(cam).sub(cam.position); m.position.y = cam.position.y + v.y * (-5.2 - cam.position.z) / v.z; m.position.x = -dedo.sx * .12; });
    if (nombre.dataset.i != idx) { nombre.dataset.i = idx; nombre.textContent = FILA[idx][1]; const q = CAT[FILA[idx][2]]; ver.textContent = 'Ver ' + q[0].toLowerCase(); ver.href = `https://cuadrofan.com/cuadros-personalizados-${q[1]}/`; }
    // --- kit desarmado
    const ex = su(va('ex', T > 3.1 && T < 3.88 ? 1 : 0, 1.15)), k3 = tr(T, 3, 3.12), k4 = su(va('hoja', T > 3.9 ? 1 : 0, 1.0)), enc = va('cajon', T > 5.12 ? 1 : 0, 1.7);
    dedo.vg *= Math.exp(-dt * 2.6); if (T > 3 && T < 3.9) dedo.giro += dedo.vg * dt * 6; else dedo.giro += (Math.round(dedo.giro / 6.2832) * 6.2832 - dedo.giro) * (1 - Math.exp(-dt * 5));
    const gy = (-.62 + (calmo ? 0 : .1 * Math.sin(s * .5)) + dedo.sx * .12) * ex + dedo.giro, gx = .16 * ex, sep = cel ? .74 : 1;
    if (T > 3) { F.piv.visible = true; F.piv.rotation.x = 0; F.piv.position.set(0, SUELO, .1); const cae = lim(enc * 1.7 - .7), arr = Math.sin(lim(enc * 1.7 - .4) * Math.PI) * .5;
      // del centro a un lado de la mesa y luego a la caja
      F.m.position.set(0, P.H / 2 + .12 * k3 * (1 - k4) - k4 * (P.H / 2 - .02) + (calmo ? 0 : .015 * Math.sin(s * .9) * ex), mez(0, -2.6, k4)); eu.set(gx - k4 * Math.PI / 2, gy * (1 - k4), k4 * .12); F.m.rotation.copy(eu);
      if (k4 > .5 && T < 5.4 && enc === 0) F.m.position.x += 0; 
      if (enc > 0) { const e = lim(enc * 2.2 - 1.2), c0 = F.m.position; c0.lerp(v.set(0, .06, K.cz - .1), su(lim(e * 1.6))); c0.y += Math.sin(lim(e * 1.6) * Math.PI) * .7 + (e > 0 && e < 1 ? .5 * (1 - rebote(e)) * lim(e * 1.6) : 0); F.m.rotation.set(-Math.PI / 2, 0, .12 * (1 - e)); }
      fM.mold.position.z = ex * .6 * sep; fM.vidrio.position.z = .045 + ex * .3 * sep; fM.tabla.position.z = .006 - ex * .22 * sep; fM.lamina.position.z = .022; } else { fM.mold.position.z = 0; fM.vidrio.position.z = .045; fM.tabla.position.z = .006; }
    // --- hoja: sale de atrás del cuadro y se acuesta en la mesa
    const aloc = (o, z) => { v.set(0, 0, z); F.m.updateWorldMatrix(true, false); o.position.copy(v.applyMatrix4(F.m.matrixWorld)); F.m.getWorldQuaternion(o.quaternion); };
    hoja.visible = plancha.visible = T > 3.02 && ex + k4 > .02; const cEnc = (o, a, yF, gz) => { const e = lim(enc * 2.2 - a); if (e <= 0) return; const l = su(lim(e * 1.5)); o.position.lerp(v.set(0, SUELO + yF, K.cz), l); o.position.y += Math.sin(l * Math.PI) * .8; o.quaternion.slerp(q2.setFromEuler(eu.set(-Math.PI / 2, 0, gz)), l); };
    if (hoja.visible) { aloc(hoja, -.5 * ex * sep); q1.setFromEuler(eu.set(-Math.PI / 2, 0, cel ? .02 : -.04)); hoja.position.lerp(v.set(K.sx, SUELO + .006, K.hz), k4); hoja.position.y += Math.sin(k4 * Math.PI) * .5; hoja.quaternion.slerp(q1, k4); cEnc(hoja, 0, .035, 0);
      aloc(plancha, -.8 * ex * sep); plancha.quaternion.multiply(q2.setFromAxisAngle(v.set(1, 0, 0), Math.PI / 2)); q1.setFromEuler(eu.set(0, cel ? .03 : -.06, 0)); plancha.position.lerp(v.set(K.pl[0], SUELO + .004, K.pl[1]), k4); plancha.position.y += Math.sin(k4 * Math.PI) * .7; plancha.quaternion.slerp(q1, k4);
      const e = su(lim((enc * 2.2 - .5) * 1.5)); if (e > 0) { plancha.position.lerp(v.set(0, SUELO + .05, K.cz + .2), e); plancha.position.y += Math.sin(e * Math.PI) * .8; } }
    // --- calcomanías
    plancha.updateMatrixWorld(); calc.forEach((m, i) => { m.visible = plancha.visible; if (!m.visible) return; const fuera = T > 4.12 && T < 5.1 && (T > 4.3 + i * .075 || extra > i), p = va('c' + i, fuera ? 1 : 0, 1.25), de = lim(p * 2.2), vu = su(lim(p * 1.9 - .55)), [x, z] = K.cal[i];
      despegaSi(m, de < 1 ? de * .82 : .82 * (1 - lim((p - .62) / .3))); m.position.set(x, .0065 + i * .0002, z).applyMatrix4(plancha.matrixWorld); q1.setFromAxisAngle(v.set(1, 0, 0), -Math.PI / 2); m.quaternion.copy(plancha.quaternion).multiply(q1);
      if (vu > 0) { const d = K.des[i]; m.position.lerp(v.set(d[0], SUELO + .022 + i * .001, d[1]), vu); m.position.y += Math.sin(vu * Math.PI) * .45; m.quaternion.slerp(q2.setFromEuler(eu.set(-Math.PI / 2, 0, d[2])), vu); } });
    // --- lápiz
    const pin = T > 4.1 && T < 4.93, lv = va('lap', pin ? 1 : 0, .7); lap.visible = lv > 0; matH.userData.u.uP.value = su(va('lleno', T > 4.72 ? 1 : 0, 1.6)); if (T < 3.6 && an.lleno === 0 && auto > 0) { auto = 0; xM.fillStyle = '#000'; xM.fillRect(0, 0, 320, 400); tM.needsUpdate = true; ult = null; }
    if (lap.visible) { let u_, v_, toca = false; if (pin && s - dedo.t < 1.6 && k4 === 1) { rayo.setFromCamera({x: dedo.x, y: dedo.y}, cam); const h = rayo.intersectObject(hoja)[0]; if (h) { u_ = h.uv.x; v_ = h.uv.y; toca = true; } }
      if (!toca) { if (k4 === 1 && pin) auto += dt * .55; const a = auto; v_ = .80 - .62 * (a * .11 % 1) + .05 * Math.sin(a * 9); u_ = .5 + .38 * Math.sin(a * 5.2); } if (toca !== lap.userData.toca) ult = null; lap.userData.toca = toca;
      if (k4 === 1 && pin && T < 4.8) trazo(u_, v_, toca ? 58 : 44); punta.set((u_ - .5) * 1.06, (v_ - .5) * 1.31, .012); hoja.updateMatrixWorld(); hoja.localToWorld(punta); const l = 1 - (1 - lv) ** 3; lap.position.x = resorte('lx', punta.x, 900, 44); lap.position.z = resorte('lz', punta.z, 900, 44); lap.position.y = punta.y + (1 - l) * 2.2 + (matH.userData.u.uP.value > .2 ? su(lim((T - 4.76) / .1)) * 1.6 : 0);
      lap.rotation.set(.62 + res.lz.v * .035, 0, -.62 - res.lx.v * .035); const j = (Math.floor((1 - v_) * 89) * 72 + Math.floor(u_ * 71)) * 4; cTmp.setRGB(pix[j] / 255, pix[j + 1] / 255, pix[j + 2] / 255, THREE.SRGBColorSpace); lap.userData.color.color.lerp(cTmp, 1 - Math.exp(-dt * 9)); lap.userData.mina.color.copy(lap.userData.color.color); }
    // --- caja
    caja.visible = T > 4.75; caja.position.set(0, SUELO, K.cz); let cerr = 0; caja.userData.tapas.forEach((t, i) => { const p = va('t' + i, T > 5.29 + i * .135 ? 1 : 0, .75), e = p < .8 ? (p / .8) ** 2 : 1 - .035 * Math.sin((p - .8) / .2 * Math.PI), ab = 2.62 * (1 - e), [x, z] = t.userData.lado; t.rotation.set(z ? z * ab : 0, 0, x ? -x * ab : 0); cerr = i === 3 ? p : cerr; });
    if (cerr === 1 && enc === 1) { F.piv.visible = hoja.visible = plancha.visible = false; calc.forEach(m => m.visible = false); }
    const ci = su(va('cinta', T > 5.82 ? 1 : 0, .55)), se = va('sello', T > 5.86 ? 1 : 0, .5, 0), yT = P.CJ.a + .012 + 4 * .007; cintaG.visible = ci > 0; cintaG.position.set(-P.CJ.w / 2, yT, .2); cintaG.scale.x = Math.max(.001, ci); cinta.position.x = .5 * P.CJ.w; cinta.scale.x = P.CJ.w; sello.visible = se > 0; const re = rebote(se); sello.position.set(.4, yT + .004 + (1 - re) * .9, -.5); sello.rotation.z = -.2 - (1 - re) * 1.2;
    // --- rótulos del kit
    const pts = [[fM.mold, -.56, .5, .05], [fM.vidrio, -.5, -.42, 0], [fM.lamina, .5, .42, 0], [hoja, .53, .02, 0], [plancha, .33, 0, .3]]; rot.forEach((b, i) => { const vis = ex > .92 && T > 3.05 && T < 3.86; b.style.opacity = vis ? 1 : 0; if (ex < .05) return; const [o, x, y, z] = pts[i]; v.set(x, y, z); o.updateWorldMatrix(true, false); v.applyMatrix4(o.matrixWorld).project(cam); const X = (v.x * .5 + .5) * innerWidth, Y = (.5 - v.y * .5) * gl.clientHeight; b.style.transform = `translate(${i < 2 ? X - b.offsetWidth - 6 : X + 6}px,${Y - 8}px)`; });
  }
  const despegaSi = (m, p) => P.despega(m, Math.round(p * 200) / 200);

  // ---------- la foto de la persona ----------
  $('#poner').onclick = () => $('#foto').click();
  $('#foto').onchange = async e => { const f = e.target.files[0]; if (!f) return; const im = new Image(); im.src = URL.createObjectURL(f); try { await im.decode(); } catch { nombre.textContent = ''; return; }
    const w = 800, h = 1000, k = Math.max(w / im.width, h / im.height), dib = x => x.drawImage(im, (w - im.width * k) / 2, (h - im.height * k) * .35, im.width * k, im.height * k), arte = P.lienzo(w, h, dib);
    const linea = P.lienzo(w, h, x => { dib(x); const d = x.getImageData(0, 0, w, h), g = new Float32Array(w * h); for (let i = 0; i < g.length; i++) g[i] = d.data[i * 4] * .3 + d.data[i * 4 + 1] * .59 + d.data[i * 4 + 2] * .11; const caj = (a, r) => { const b = new Float32Array(a.length), o = new Float32Array(a.length); for (let y = 0; y < h; y++) { let z = 0; for (let x = -r; x < w; x++) { if (x + r < w) z += a[y * w + x + r]; if (x - r - 1 >= 0) z -= a[y * w + x - r - 1]; if (x >= 0) b[y * w + x] = z / (Math.min(w - 1, x + r) - Math.max(0, x - r) + 1); } } for (let x = 0; x < w; x++) { let z = 0; for (let y = -r; y < h; y++) { if (y + r < h) z += b[(y + r) * w + x]; if (y - r - 1 >= 0) z -= b[(y - r - 1) * w + x]; if (y >= 0) o[y * w + x] = z / (Math.min(h - 1, y + r) - Math.max(0, y - r) + 1); } } return o; };
      const a = caj(g, 1), b = caj(caj(g, 4), 4); for (let i = 0; i < g.length; i++) { const e_ = a[i] - b[i] * .985, l = 255 * lim(e_ > -1 ? 1 : 1 + Math.tanh(.11 * (e_ + 1))); d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = l; } x.putImageData(d, 0, 0); });
    matTu.map = linea; matTu.userData.u.tA.value = arte; matTu.userData.u.uP.value = .001; res.tuY && (res.tuY.v = 9); $('#poner').textContent = 'Cambiar la foto'; URL.revokeObjectURL(im.src); };

  medidas(); let ra; addEventListener('resize', () => { clearTimeout(ra); ra = setTimeout(() => { if (Math.abs(innerWidth / ($('#gl').clientHeight || 1) - asp) > .004) medidas(); }, 120); });
  // compila todo antes de abrir la cortina, para que no dé tirones después
  taller.visible = pared.visible = mundo.visible = mTu.visible = true; for (const o of [lap, hoja, plancha, caja, ...calc]) o.visible = true; R.compile(E, cam); R.render(E, cam);
  T = Tm = tiempo(); listo = performance.now() / 1000; antes = listo; document.documentElement.classList.add('listo'); requestAnimationFrame(cuadro); window.cf = {an, resto,  get T() { return T; }, R, saltar() { T = tiempo(); }};
}
let calidad = 1;
empezar().catch(e => { console.error(e); document.documentElement.classList.add('listo', 'sin3d'); $$('.t').forEach(t => t.classList.add('on')); });

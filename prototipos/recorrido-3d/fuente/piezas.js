// Piezas del mundo: materiales, marco, letras en volumen, papel recortado, lápiz, calcomanías y caja.
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import letras from './letras.json';

export const CALIDA = new THREE.Color(1, .74, .46);
export const lamparas = {pos: [new THREE.Vector3(-9, 0, 0), new THREE.Vector3(0, 0, 0), new THREE.Vector3(9, 0, 0), new THREE.Vector3(18, 0, 0)], k: new THREE.Vector4(0, 0, 0, 0)};
const uLam = {uLp: {value: lamparas.pos}, uLk: {value: lamparas.k}};

const carga = async url => { const dentro = globalThis.CF_IMG?.[url]; if (dentro) { const im = new Image(); im.src = dentro; await im.decode(); return im; } const r = await fetch(url); if (!r.ok) throw new Error(url); const b = await r.blob(), im = new Image(); im.src = URL.createObjectURL(b); await im.decode(); return im; };
export async function textura(url, {color = true, repite = 0} = {}) {
  const t = new THREE.Texture(await carga(url)); if (color) t.colorSpace = THREE.SRGBColorSpace;
  if (repite) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repite, repite); }
  t.anisotropy = 8; t.needsUpdate = true; return t;
}
// Textura que se puede usar ya y se llena cuando llega su imagen. Primero bajan las marcadas con «ya»; las demás esperan a que la pared esté lista.
const urgentes = [], cola = []; let abre, R_; const turno = new Promise(f => abre = f), bmp = typeof createImageBitmap === 'function' && !!navigator.userAgentData;
// En la portada, lo que no se ve en la pared espera a que la persona toque o baje (o 4 segundos): quien se va de una no gasta datos.
export const listas = () => Promise.all(urgentes).then(() => { if (!document.querySelector('#recorrido')) return abre(); for (const e of ['scroll', 'pointerdown', 'touchstart', 'wheel', 'keydown']) addEventListener(e, abre, {once: true, passive: true}); setTimeout(abre, 4000); });
export const libera = R => { R_ = R; const sube = () => { const t = cola.shift(); if (t) { if (t.image?.width > 1) R.initTexture(t); (window.requestIdleCallback || setTimeout)(sube, {timeout: 200}); } else setTimeout(sube, 250); }; sube(); };
export function diferida(url, {color = true, repite = 0, ya = 0, fondo = '#d9d4c8'} = {}) {
  const c = document.createElement('canvas'); c.width = c.height = 1; if (fondo) { const x = c.getContext('2d'); x.fillStyle = fondo; x.fillRect(0, 0, 1, 1); }
  const t = new THREE.Texture(c); if (color) t.colorSpace = THREE.SRGBColorSpace; if (repite) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repite, repite); } t.anisotropy = 8; t.needsUpdate = true;
  const p = (async () => { if (!ya) await turno; let im; if (bmp && !repite && !globalThis.CF_IMG) { const r = await fetch(url); if (!r.ok) throw new Error(url); im = await createImageBitmap(await r.blob(), {imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none'}); t.flipY = false; } else im = await carga(url); t.dispose(); t.image = im; t.needsUpdate = true; if (!ya) cola.push(t); })();
  if (ya) urgentes.push(p); else p.catch(e => console.warn(e)); return t;
}
export function lienzo(w, h, pinta) { const c = document.createElement('canvas'); c.width = w; c.height = h; pinta(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

// Luz de las lámparas de cuadro sobre cualquier material (sin costo de luces reales)
export function conLamparas(m, extra) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uLam); extra?.(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMundo;').replace('#include <project_vertex>', '#include <project_vertex>\nvMundo=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vMundo; uniform vec3 uLp[4]; uniform vec4 uLk;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { vec3 nW=inverseTransformDirection(normal,viewMatrix); float e=0.; for(int i=0;i<4;i++){ vec3 d=uLp[i]-vMundo; float r2=dot(d,d); e+=uLk[i]*(max(dot(nW,d)/sqrt(r2),0.)*.85+.05)/(.25+r2); } totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.80,.58)*e; }`);
  }; m.customProgramCacheKey = () => 'lam' + (extra ? extra.toString().length : ''); return m;
}

const blanco = conLamparas(new THREE.MeshStandardMaterial({color: '#f3f2ee', roughness: .24, envMapIntensity: .7}));
const vidrioM = new THREE.MeshStandardMaterial({color: 0, roughness: .06, metalness: 0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, envMapIntensity: .85});
const tabla = new THREE.MeshStandardMaterial({color: '#fff', vertexColors: true, roughness: .88, envMapIntensity: .6});
const metal = new THREE.MeshStandardMaterial({color: '#e4e6e8', metalness: .25, roughness: .25, envMapIntensity: 1.4});

// Moldura barrida con ingletes: el perfil es (hacia afuera, hacia el frente)
function moldura(w, h, perfil) {
  const pos = [], idx = [], esq = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let l = 0; l < 4; l++) { const a = esq[l], b = esq[(l + 1) % 4], base = pos.length / 3;
    for (const [d, z] of perfil) for (const c of [a, b]) pos.push(c[0] * (w / 2 + d), c[1] * (h / 2 + d), z);
    for (let i = 0; i < perfil.length - 1; i++) { const q = base + i * 2; idx.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const curva = (p, n = 5) => { const c = new THREE.CatmullRomCurve3(p.map(([x, y]) => new THREE.Vector3(x, y, 0)), false, 'catmullrom', .35); return c.getPoints(n * p.length).map(v => [v.x, v.y]); };
// Perfil del marco real (video del 29 dic 2026): labio, media caña lisa hacia adentro, tres escalones finos afuera y reborde atrás donde se hunde la tapa.
// Un punto repetido deja la arista viva.
const vivo = p => p.flatMap(q => [q, q]);
const PERFIL = [...vivo([[0, .012], [0, .046], [.005, .046]]), ...curva([[.005, .05], [.014, .056], [.026, .07], [.038, .084], [.047, .088], [.054, .086]]), ...vivo([[.056, .08], [.061, .08], [.063, .066], [.068, .066], [.07, .052], [.075, .052], [.077, .038], [.082, .038], [.082, -.03], [.03, -.03], [.03, .012]])];
const gMold = moldura(1, 1.25, PERFIL), gLam = new THREE.PlaneGeometry(1, 1.25), conColor = (g, c) => { const k = new THREE.Color(c), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) k.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; }, KRAFT = '#bda68a';
// Reverso: tapa café hundida, ranura de la pata, cuatro ganchos de metal (dos por lado) y pata plegable
const BIS = .13, gTabla = mergeGeometries([conColor(new THREE.BoxGeometry(1.056, 1.306, .012), KRAFT), conColor(new THREE.BoxGeometry(.19, .008, .003).translate(0, BIS + .008, -.0065), '#2c2118')]);
const gPata = conColor(new THREE.BoxGeometry(.18, .74, .012).translate(0, -.37, -.007), '#b59d80');
const gGancho = mergeGeometries([[-1, .36], [1, .36], [-1, -.36], [1, -.36]].flatMap(([l, y]) => [new THREE.BoxGeometry(.075, .03, .004).translate(l * .475, y, -.012), new THREE.BoxGeometry(.03, .034, .007).translate(l * .505, y, -.014), new THREE.CylinderGeometry(.015, .015, .004, 16).rotateX(Math.PI / 2).translate(l * .4375, y, -.012), new THREE.SphereGeometry(.007, 10, 8).translate(l * .4375, y, -.014)].map(g => g.toNonIndexed())));
export const W = 1.164, H = 1.414;

export function laminaDe(tex) { return conLamparas(new THREE.MeshStandardMaterial({map: tex, roughness: .8, envMapIntensity: .5})); }
export function marco(mat) {
  const g = new THREE.Group(), m = new THREE.Mesh(gMold, blanco), v = new THREE.Mesh(gLam, vidrioM), t = new THREE.Mesh(gTabla, tabla);
  m.castShadow = m.receiveShadow = true; t.castShadow = true; v.position.z = .045; v.renderOrder = 5; t.position.z = .006; g.add(m, v, t);
  const gan = new THREE.Mesh(gGancho, metal), pata = new THREE.Mesh(gPata, tabla); pata.position.set(0, BIS, -.006); pata.castShadow = true; pata.receiveShadow = t.receiveShadow = true; t.add(gan, pata);
  let l = null; if (mat) { l = new THREE.Mesh(gLam, mat); l.position.z = .022; l.receiveShadow = true; g.add(l); }
  g.userData = {mold: m, vidrio: v, lamina: l, tabla: t, pata}; return g;
}

// Letras con cuerpo, puestas en la pared
export function letrero(lineas, tam, interlinea = .98) {
  const gs = []; lineas.forEach((t, k) => { const T = letras.t[t]; for (const [n, x] of T.g) { const o = letras.g[n]; if (!o?.length) continue;
      const p = new THREE.ShapePath(); for (let i = 0; i < o.length;) { const c = o[i++]; if (c === 'm') p.moveTo(o[i++], o[i++]); else if (c === 'l') p.lineTo(o[i++], o[i++]); else if (c === 'q') p.quadraticCurveTo(o[i++], o[i++], o[i++], o[i++]); else p.bezierCurveTo(o[i++], o[i++], o[i++], o[i++], o[i++], o[i++]); }
      const g = new THREE.ExtrudeGeometry(p.toShapes(), {depth: .1, bevelEnabled: true, bevelThickness: .012, bevelSize: .007, bevelOffset: -.004, bevelSegments: 2, curveSegments: 6}); g.translate(x - T.w / 2, -k * interlinea, 0); gs.push(g); } });
  const g = mergeGeometries(gs); g.scale(tam, tam, tam); const m = new THREE.Mesh(g, conLamparas(new THREE.MeshStandardMaterial({color: '#f1ede4', roughness: .55, envMapIntensity: .5}))); m.castShadow = m.receiveShadow = true; return m;
}

export const anchoLetrero = t => letras.t[t].w;
export function lampara() {
  const g = new THREE.Group(), laton = new THREE.MeshStandardMaterial({color: '#b39154', metalness: 1, roughness: .32}), luz = new THREE.MeshBasicMaterial({color: '#000'});
  const tubo = new THREE.Mesh(new THREE.CapsuleGeometry(.03, .5, 6, 18), laton); tubo.rotation.z = Math.PI / 2; tubo.position.set(0, 1.03, .4);
  const tira = new THREE.Mesh(new THREE.PlaneGeometry(.47, .03), luz); tira.position.set(0, 1.0, .392); tira.rotation.x = Math.PI * .62;
  const brazo = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, .82, 0], [0, .84, .1], [0, .96, .22], [0, 1.06, .33], [0, 1.04, .4]].map(a => new THREE.Vector3(...a))), 24, .011, 8), laton);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(.045, .05, .018, 24), laton); base.rotation.x = Math.PI / 2; base.position.set(0, .82, .009);
  tubo.castShadow = true; g.add(tubo, tira, brazo, base); g.userData.luz = luz; return g;
}

// ---------- mundo de papel recortado ----------
export const aire = {uN: {value: new THREE.Color('#dfe6ea')}, uB: {value: 1}, uG: {value: null}, uS0: {value: new THREE.Color('#efda9c')}, uS1: {value: new THREE.Color('#ccdee8')}, uS2: {value: new THREE.Color('#6591b2')}};
export function papel({color = '#fff', pie = null, map = null, sombra = false, lejos = 26, opac = 1} = {}) {
  return new THREE.ShaderMaterial({transparent: !!map || sombra, depthWrite: !sombra && !map, side: THREE.DoubleSide, vertexColors: false,
    uniforms: {...aire, map: {value: map}, uC: {value: new THREE.Color(color)}, uL: {value: lejos}, uO: {value: opac}, uF: {value: new THREE.Color(pie ?? color)}},
    vertexShader: `varying vec2 vU; varying vec3 vN; varying float vD; varying vec3 vP;\n${'#ifdef TINTE\nattribute vec3 tinte; varying vec3 vT;\n#endif'}
      void main(){ vU=uv; vP=position; vN=normalize(mat3(modelMatrix)*normal);
      #ifdef TINTE
      vT=tinte;
      #endif
      vec4 m=viewMatrix*modelMatrix*vec4(position,1.); vD=-m.z; gl_Position=projectionMatrix*m; }`,
    fragmentShader: `uniform sampler2D map,uG; uniform vec3 uC,uN,uF; uniform float uL,uO,uB; varying vec2 vU; varying vec3 vN; varying float vD; varying vec3 vP;
      #ifdef TINTE
      varying vec3 vT;
      #endif
      void main(){ vec3 c=mix(uF,uC,smoothstep(-.12,.62,vP.y)); float a=1.;
      #ifdef TINTE
      c*=vT;
      #endif
      ${sombra ? 'a=texture2D(map,vU,3.).a*uO; c=vec3(.10,.14,.22);' : map ? 'vec4 t=texture2D(map,vU); if(t.a<.02) discard; c=t.rgb; a=t.a;' : `c*=.9+.12*texture2D(uG,vP.xy*.7+vP.z).r;`}
      ${sombra ? '' : `vec3 n=gl_FrontFacing?vN:-vN; float l=max(dot(n,normalize(vec3(-.45,.75,.6))),0.); c*=${map ? '.98' : '.62+.52*l'};`}
      c=mix(c,uN,smoothstep(2.5,uL,vD)*${sombra ? '.0' : '.82'}); gl_FragColor=vec4(c*uB,a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`});
}
const azar = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export function nube(semilla, an = 1.6) {
  const r = azar(semilla * 7919 + 11), cs = []; const n = 4 + (r() * 3 | 0); for (let i = 0; i < n; i++) { const u = (i + .5) / n; cs.push([(u - .5) * an * .8 + (r() - .5) * .1, .02, (.16 + .22 * Math.sin(u * Math.PI)) * (.8 + r() * .4) * an / 1.6]); }
  const x0 = Math.min(...cs.map(c => c[0] - c[2])), x1 = Math.max(...cs.map(c => c[0] + c[2])), s = new THREE.Shape(); s.moveTo(x0, 0); const N = 90;
  for (let i = 1; i < N; i++) { const x = x0 + (x1 - x0) * i / N; let y = .015; for (const c of cs) { const d = c[2] ** 2 - (x - c[0]) ** 2; if (d > 0) y = Math.max(y, c[1] + Math.sqrt(d)); } s.lineTo(x, y); }
  s.lineTo(x1, 0); s.quadraticCurveTo(x1 - .05, -.07 * an, (x0 + x1) / 2, -.075 * an); s.quadraticCurveTo(x0 + .05, -.07 * an, x0, 0);
  return new THREE.ExtrudeGeometry(s, {depth: .035, bevelEnabled: true, bevelThickness: .008, bevelSize: .008, bevelSegments: 1, curveSegments: 6});
}
export function cordillera(semilla, ancho, alto, picos) {
  const r = azar(semilla * 104729 + 3), f = [...Array(7)].map((_, i) => [picos * 1.9 ** i, r() * 6.28, .52 ** i]), s = new THREE.Shape(), N = 260; s.moveTo(-ancho / 2, -7);
  for (let i = 0; i <= N; i++) { const x = i / N; let y = 0; for (const [k, p, a] of f) y += a * (1 - 2 * Math.abs(((x * k + p) % 1) - .5) * 2) ; s.lineTo((x - .5) * ancho, y * alto); }
  s.lineTo(ancho / 2, -7); return new THREE.ExtrudeGeometry(s, {depth: .09, bevelEnabled: false});
}
export function globo(colores, canasto = true) {
  const G = 12, pts = [...Array(23)].map((_, i) => { const t = i / 22 * Math.PI * .86; return new THREE.Vector2(Math.max(.001, Math.sin(t) * (1 - .22 * Math.max(0, t - 1.5))), Math.cos(t) * 1.12); }).reverse();
  let g = new THREE.LatheGeometry(pts, G * 8).toNonIndexed(); const p = g.attributes.position, uv = g.attributes.uv, c = new Float32Array(p.count * 3), k = colores.map(x => new THREE.Color(x));
  for (let i = 0; i < p.count; i += 3) { const u = (uv.getX(i) + uv.getX(i + 1) + uv.getX(i + 2)) / 3, q = k[Math.floor(u * G) % k.length]; for (let j = 0; j < 3; j++) { const v = uv.getX(i + j) * G % 1, y = p.getY(i + j), b = 1 + .075 * Math.sin(v * Math.PI) * Math.min(1, (1.12 - Math.abs(y)) * 2 + .3); p.setX(i + j, p.getX(i + j) * b); p.setZ(i + j, p.getZ(i + j) * b); const o = .74 + .26 * Math.min(1, Math.min(v, 1 - v) * 7); c.set([q.r * o, q.g * o, q.b * o], (i + j) * 3); } }
  g.setAttribute('tinte', new THREE.BufferAttribute(c, 3)); const otra = (h, hex) => { h = h.toNonIndexed(); const q = new THREE.Color(hex), a = new Float32Array(h.attributes.position.count * 3); for (let i = 0; i < a.length; i += 3) q.toArray(a, i); h.setAttribute('tinte', new THREE.BufferAttribute(a, 3)); return h; };
  const pie = []; if (canasto) for (const [x, z] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const h = new THREE.CylinderGeometry(.008, .008, .62, 5); h.rotateZ(x * -.22); h.rotateX(z * .22); h.translate(x * .22, -1.25, z * .22); pie.push(otra(h, '#e9dcc0')); }
  const can = new THREE.CylinderGeometry(.2, .16, .24, 4, 1); can.rotateY(Math.PI / 4); can.translate(0, -1.62, 0); if (canasto) pie.push(otra(can, '#8a5a34'));
  g = mergeGeometries([g, ...pie]); const m = papel({}); m.defines = {TINTE: 1}; return new THREE.Mesh(g, m);
}

// ---------- hoja que se colorea ----------
export function matColorea(linea, arte, masc, barrido = false) {
  const u = {tA: {value: arte}, tM: {value: masc}, uP: {value: 0}, uBar: {value: barrido ? 1 : 0}};
  const m = conLamparas(new THREE.MeshStandardMaterial({map: linea, roughness: .9, envMapIntensity: .5, side: THREE.DoubleSide}), s => { Object.assign(s.uniforms, u);
    s.fragmentShader = 'uniform sampler2D tA,tM; uniform float uP,uBar;\nfloat az(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);} float ru(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(az(i),az(i+vec2(1,0)),f.x),mix(az(i+vec2(0,1)),az(i+vec2(1,1)),f.x),f.y);}\n' + s.fragmentShader.replace('#include <map_fragment>', `
      { vec2 u=vMapUv; float l=texture2D(map,u).r; vec3 pap=vec3(.93,.915,.87); vec3 lin=mix(vec3(.05,.045,.05),pap,l);
        float raya=ru(vec2(u.x*70.+u.y*95.,u.x*9.-u.y*7.))*.6+ru(u*260.)*.4; float k=uBar>.5?uP*1.7-(1.-u.y)*.6-.12*ru(u*9.):max(texture2D(tM,u).r,uP*1.3-.15*raya);
        float m=smoothstep(.05,.5,k*1.25-raya*.62); vec3 c=texture2D(tA,u).rgb; diffuseColor.rgb=gl_FrontFacing?mix(lin,c*mix(1.,.86+.2*raya,1.-smoothstep(.7,1.3,k)),m):pap; }`); });
  m.userData.u = u; return m;
}
export function lapiz(hex) {                          // la punta queda en el origen; un solo cuerpo por lápiz
  const c = new THREE.Color(hex), mad = new THREE.Color('#dcb98c'), oro = new THREE.Color('#c9a35a'), cla = new THREE.Color('#f3eee2'), ps = [];
  const pone = (g, y, q) => { g = g.toNonIndexed(); g.translate(0, y, 0); g.deleteAttribute('uv'); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) q.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); ps.push(g); };
  pone(new THREE.ConeGeometry(.012, .05, 12).rotateX(Math.PI), .025, c); pone(new THREE.CylinderGeometry(.04, .012, .115, 18), .107, mad); pone(new THREE.CylinderGeometry(.042, .042, .74, 6), .534, c); pone(new THREE.CylinderGeometry(.0425, .0425, .03, 18), .919, oro); pone(new THREE.CylinderGeometry(.042, .042, .1, 6), .984, cla); pone(new THREE.CylinderGeometry(.036, .04, .02, 18), 1.044, c);
  const m = new THREE.Mesh(mergeGeometries(ps), conLamparas(new THREE.MeshStandardMaterial({vertexColors: true, roughness: .36, flatShading: true, envMapIntensity: .8}))); m.castShadow = m.receiveShadow = true; return m;
}
// ---------- repisa ----------
export const une = l => mergeGeometries(l.map(g => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); return g; }));
// ---------- ambientes de papel: cada mundo tiene el suyo ----------
const pz = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z), mp = (g, color, pie) => new THREE.Mesh(g, papel({color, pie, lejos: 90}));
const varios = (g, n, colores) => { const m = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({side: 2, fog: false}), n), c = new THREE.Color(), r = azar(91); for (let i = 0; i < n; i++) m.setColorAt(i, c.set(colores[Math.floor(r() * colores.length)])); m.frustumCulled = false; return m; };
export function estadio() {
  const g = new THREE.Group(), gradas = new THREE.Group(), o = new THREE.Object3D(), a = [], b = [], N = 6, C = 62; for (let i = 0; i < N; i++) (i % 2 ? a : b).push(pz(8.4, .15, .16, 0, -.52 + i * .15, -.62 - i * .16)); gradas.add(mp(une(a), '#2f5f9f'), mp(une(b), '#264d84'), mp(pz(8.4, .07, .1, 0, -.52 + N * .15 - .02, -.62 - N * .16), '#efe6d2'));
  const s = new THREE.Shape(); s.absellipse(0, 0, .046, .062, 0, Math.PI, false); const h = new THREE.Shape(); h.absarc(0, .088, .027, 0, 6.2832, false); const gente = varios(new THREE.ShapeGeometry([s, h], 10), N * C, ['#f3ead7', '#3f6fb5', '#88aede', '#1d3a70', '#d9c39c', '#f7f3ea']), r = azar(17), pos = [...Array(N * C)].map((_, k) => { const i = Math.floor(k / C); return [(k % C - C / 2) * .132 + (i % 2) * .066 + (r() - .5) * .03, -.445 + i * .15, -.6 - i * .16, r()]; }); gradas.add(gente);
  const luces = [], palos = []; for (const x of [-2.2, -1.02, 1.02, 2.2]) { palos.push(pz(.035, 1.9, .03, x, .35, -1.75), pz(.5, .3, .04, x, 1.32, -1.75)); for (let i = 0; i < 8; i++) luces.push(new THREE.CircleGeometry(.045, 20).translate(x - .165 + (i % 4) * .11, 1.26 + Math.floor(i / 4) * .12, -1.722)); } gradas.add(mp(une(palos), '#33414e'), new THREE.Mesh(une(luces), new THREE.MeshBasicMaterial({color: '#fff4cf', fog: false})));
  const cesped = mp(pz(9.6, .03, 6, 0, -.7, .8), '#5f8f52');
  const bg = new THREE.IcosahedronGeometry(.085, 14), bp = bg.attributes.position, bc = new Float32Array(bp.count * 3), ico = new THREE.IcosahedronGeometry(1, 0).attributes.position, q = new THREE.Vector3(), w = new THREE.Vector3(); for (let i = 0; i < bp.count; i++) { q.fromBufferAttribute(bp, i).normalize(); let m = 0; for (let j = 0; j < ico.count; j++) m = Math.max(m, q.dot(w.fromBufferAttribute(ico, j).normalize())); bc.fill(m > .945 ? .17 : .97, i * 3, i * 3 + 3); } bg.setAttribute('tinte', new THREE.BufferAttribute(bc, 3)); const bm = papel({lejos: 90}); bm.defines = {TINTE: 1}; const balon = new THREE.Mesh(bg, bm);
  g.add(gradas, cesped, balon); g.userData = {gradas, cesped, balon, ola(t) { pos.forEach(([x, y, z, f], k) => { o.position.set(x, y + .055 * Math.max(0, Math.sin(x * 1.5 - t * 3.2)) ** 2 + .012 * Math.sin(t * 5 + f * 9), z); o.updateMatrix(); gente.setMatrixAt(k, o.matrix); }); gente.instanceMatrix.needsUpdate = true; }}; g.userData.ola(0); return g;
}
export function atardecer() {
  const g = new THREE.Group(), loma = (rx, ry, x, y, z, c, p) => { const s = new THREE.Shape(); s.absellipse(0, 0, rx, ry, 0, Math.PI * 2, false); const m = mp(new THREE.ExtrudeGeometry(s, {depth: .05, bevelEnabled: false, curveSegments: 70}), c, p); m.position.set(x, y, z); return m; };
  const sol = new THREE.Mesh(new THREE.CircleGeometry(.6, 64), new THREE.MeshBasicMaterial({color: '#f6b98a', fog: false})); sol.position.set(.12, .2, -1.5); const lomas = new THREE.Group(); lomas.add(loma(3.4, .9, -1.9, -1.02, -1.2, '#a9826f'), loma(3.2, .85, 2.0, -1.05, -.9, '#8c7563'), loma(3.0, .75, .1, -1.16, -.12, '#6f8259'), loma(2.7, .7, -1.9, -1.3, .42, '#586f4c'), loma(2.7, .7, 2.0, -1.36, .5, '#4d6446'));
  const s = new THREE.Shape(); for (let i = 0; i <= 60; i++) { const a = i / 60 * 6.2832, r = .026 + .014 * Math.cos(a * 5); s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const n = 90, fl = varios(new THREE.ShapeGeometry(s), n, ['#f3e4d6', '#d98a80', '#e7b8a4', '#f2cf7f']), o = new THREE.Object3D(), r = azar(33); for (let i = 0; i < n; i++) { const L = [[3, .75, .1, -1.16, -.06], [2.7, .7, -1.9, -1.3, .48], [2.7, .7, 2, -1.36, .56]][i % 3], u = (r() - .5) * 1.7, y = L[1] * Math.sqrt(1 - u * u) * (.62 + .36 * r()); o.position.set(L[2] + u * L[0], L[3] + y, L[4]); o.rotation.z = r() * 6; o.scale.setScalar(.7 + r() * .7); o.updateMatrix(); fl.setMatrixAt(i, o.matrix); } lomas.add(fl);
  const cuerda = new THREE.Group(), P0 = [[-3.4, 1.0], [-1.15, .78], [1.05, .86], [3.4, 1.05]], bul = []; for (let k = 0; k < 3; k++) { const [a, b] = [P0[k], P0[k + 1]], ps = [...Array(23)].map((_, i) => { const t = i / 22; return new THREE.Vector3(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - Math.sin(t * Math.PI) * .2, -.5); }); cuerda.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(ps), 40, .005, 5), new THREE.MeshBasicMaterial({color: '#4a4038', fog: false}))); for (let i = 1; i < 22; i += 2) bul.push(new THREE.SphereGeometry(.026, 14, 10).translate(ps[i].x, ps[i].y - .035, -.5)); } cuerda.add(new THREE.Mesh(une(bul), new THREE.MeshBasicMaterial({color: '#fff0bd', fog: false})));
  g.add(sol, lomas, cuerda); g.userData = {sol, lomas, cuerda}; return g;
}
export function sala(arte) {
  const g = new THREE.Group(), muro = new THREE.Group(), suelo = new THREE.Group(); muro.add(mp(pz(9.6, 3.6, .04, 0, 1.0, -.86), '#dcc8a6'), mp(une([pz(9.6, .09, .05, 0, -.55, -.82), ...[-3.6, -2.7, -1.8, 1.9, 2.8, 3.7].map(x => pz(.012, 3.6, .01, x, 1, -.835))]), '#c8b089'));
  const X = .98, Y = .42; muro.add(mp(pz(.66, .8, .02, X, Y, -.83), '#9dbccb'), mp(une([pz(.74, .05, .06, X, Y + .42, -.8), pz(.8, .06, .1, X, Y - .42, -.79), pz(.05, .84, .06, X - .35, Y, -.8), pz(.05, .84, .06, X + .35, Y, -.8), pz(.03, .8, .04, X, Y, -.8), pz(.66, .03, .04, X, Y, -.8)]), '#f5efe2')); const cu = marco(laminaDe(arte)); cu.scale.setScalar(.34); cu.position.set(-.64, .42, -.82); muro.add(cu);
  const t = new THREE.Shape(); t.moveTo(-.07, 0); t.lineTo(.07, 0); t.lineTo(0, -.15); t.closePath(); const n = 56, ban = varios(new THREE.ShapeGeometry(t), n, ['#b8452f', '#dfa23b', '#3f6d8f', '#f5efe2', '#7f9a6b']), o = new THREE.Object3D(); for (let i = 0; i < n; i++) { const x = (i - n / 2 + .5) * .165, f = ((x + 9) % 1.7) / 1.7; o.position.set(x, 1.0 - .16 * Math.sin(f * Math.PI), -.6); o.rotation.z = -.28 * Math.cos(f * Math.PI); o.updateMatrix(); ban.setMatrixAt(i, o.matrix); } muro.add(ban);
  const tb = [[], []]; for (let i = 0; i < 22; i++) tb[i % 2].push(pz(9.6, .03, .17, 0, -.62, -.8 + i * .17)); suelo.add(mp(une(tb[0]), '#a98762'), mp(une(tb[1]), '#9d7c59')); 
  const reg = (x, z, w, h, c, l) => { const q = new THREE.Group(); q.add(mp(pz(w, h, w * .9, 0, h / 2, 0), c), mp(une([pz(w * .18, h + .008, w * .92, 0, h / 2, 0), pz(w + .008, h + .006, w * .16, 0, h / 2, 0), pz(w * 1.06, h * .2, w * .96, 0, h * .92, 0)]), l)); q.position.set(x, -.6, z); q.rotation.y = .35 * Math.sign(x); return q; }; const regalos = [reg(-.56, -.1, .25, .24, '#3f6d8f', '#f1dfb6'), reg(-.74, .2, .19, .16, '#b8452f', '#f5efe2'), reg(.66, -.12, .27, .2, '#7f9a6b', '#f5efe2')]; suelo.add(...regalos);
  const bombas = [[-.5, .62, -.4, '#b8452f'], [-.68, .84, -.5, '#dfa23b'], [-.4, .92, -.55, '#f1e6d0'], [.42, .72, -.45, '#3f6d8f'], [.58, .94, -.5, '#dfa23b'], [.3, .98, -.55, '#b8452f']].map(([x, y, z, c]) => { const b = mp(une([new THREE.SphereGeometry(.105, 28, 20).scale(1, 1.2, 1), new THREE.ConeGeometry(.02, .03, 10).translate(0, -.135, 0)]), c), h = mp(new THREE.CylinderGeometry(.0025, .0025, 1.3, 4).translate(0, -.8, 0), '#f5efe2'); b.add(h); b.position.set(x, y, z); b.userData = {x, y, f: x * 9}; g.add(b); return b; });
  suelo.children[0].visible = suelo.children[1].visible = false; g.add(suelo); g.userData = {muro, suelo, bombas, regalos, ban}; return g;
}
// ---------- escenario ilustrado, doblado como un libro que se abre: el piso viene hacia ti y los lados te rodean ----------
export function escenario(tex, ancho, piso = .32, fondo = .55, lados = .3) {
  const alto = ancho * tex.image.height / tex.image.width, g = new THREE.PlaneGeometry(ancho, alto, 40, 40), p = g.attributes.position; g.translate(0, alto / 2, 0);
  for (let i = 0; i < p.count; i++) { const u = p.getX(i) / ancho * 2, w = p.getY(i) / alto; p.setZ(i, fondo * Math.max(0, 1 - w / piso) ** 1.15 + lados * Math.abs(u) ** 2.4 * Math.max(0, w - .08)); }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, papel({map: tex, lejos: 90})); m.renderOrder = 1; return m;
}
// ---------- fotos sueltas que se deshacen en papelitos y se vuelven un cuadro ----------
export function mosaico(tF, tC, CO = 36, FI = 44) {
  const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); const n = CO * FI, c = new Float32Array(n * 3), r = new Float32Array(n * 4), a = azar(777);
  for (let i = 0; i < n; i++) { const x = i % CO, y = Math.floor(i / CO); c.set([x, y, y >= FI / 2 ? 0 : x < CO / 2 ? 1 : 2], i * 3); r.set([a(), a(), a(), a()], i * 4); }
  g.setAttribute('aC', new THREE.InstancedBufferAttribute(c, 3)); g.setAttribute('aR', new THREE.InstancedBufferAttribute(r, 4)); g.instanceCount = n;
  const u = {tF: {value: tF}, tC: {value: tC}, uP: {value: 0}, uK: {value: 1}, uM: {value: [0, 1, 2].map(() => new THREE.Matrix4())}, uT: {value: new THREE.Matrix4()}, uS: {value: [0, 1, 2].map(() => new THREE.Vector2(1, 1))}};
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({uniforms: u, side: THREE.DoubleSide,
    vertexShader: `attribute vec3 aC; attribute vec4 aR; uniform mat4 uM[3],uT; uniform vec2 uS[3]; uniform float uP; varying vec2 vF,vC; varying float vL;
      mat3 gira(vec3 e,float a){ float s=sin(a),c=cos(a),k=1.-c; return mat3(k*e.x*e.x+c,k*e.x*e.y+e.z*s,k*e.x*e.z-e.y*s,k*e.x*e.y-e.z*s,k*e.y*e.y+c,k*e.y*e.z+e.x*s,k*e.x*e.z+e.y*s,k*e.y*e.z-e.x*s,k*e.z*e.z+c); }
      void main(){ const vec2 N=vec2(${CO}.,${FI}.); int f=int(aC.z+.5); vec2 n0=f==0?vec2(0.,N.y*.5):f==1?vec2(0.):vec2(N.x*.5,0.), nn=f==0?vec2(N.x,N.y*.5):N*.5; vec2 lo=aC.xy-n0;
        vec4 rc=f==0?vec4(0.,.504,1.,.496):f==1?vec4(0.,0.,.497,.497):vec4(.505,0.,.495,.497);
        vec2 lp=(lo+.5)/nn; vF=rc.xy+rc.zw*(lo+position.xy+.5)/nn; vC=(aC.xy+vec2(-position.x,position.y)+.5)/N;
        mat4 M=f==0?uM[0]:f==1?uM[1]:uM[2]; vec2 S=f==0?uS[0]:f==1?uS[1]:uS[2];
        float d=mix(aR.x,length(lp-.5)*1.1,.45); float t=clamp((uP*1.75-d*.75),0.,1.), e=t*t*t*(t*(t*6.-15.)+10.), h=sin(3.14159*t);
        vec3 a=(M*vec4((lp-.5)*S,.004,1.)).xyz, b=(uT*vec4((aC.xy+.5)/N*vec2(1.,1.25)-vec2(.5,.625),0.,1.)).xyz;
        float an=aR.y*6.283+t*(5.+3.*aR.z), ra=h*(.22+.75*aR.z); vec3 c=mix(a,b,e)+vec3(cos(an)*ra,sin(an)*ra*.85,h*(.35+.55*aR.w));
        vec2 z=mix(S/nn,vec2(1.,1.25)/N,e)*1.015; mat3 R=gira(normalize(vec3(aR.x-.5,1.,(aR.w-.5)*h*2.)),3.14159265*(e+2.*floor(aR.y*2.)*e));
        vec3 o=R*vec3(position.xy*z,0.), nz=R*vec3(0.,0.,1.); o=mix(mat3(M)*o,o,e); vL=mix(1.,.5+.65*abs(nz.z)+.5*pow(abs(nz.x),6.),h); gl_Position=projectionMatrix*viewMatrix*vec4(c+o,1.); }`,
    fragmentShader: `uniform sampler2D tF,tC; uniform float uK; varying vec2 vF,vC; varying float vL; void main(){ vec3 c=gl_FrontFacing?texture2D(tF,vF).rgb:texture2D(tC,vC).rgb; gl_FragColor=vec4(c*vL*uK,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`})); m.frustumCulled = false; m.userData.u = u; return m;
}
export function copia(w, h, texto) { // foto impresa con su borde blanco; el mosaico va encima
  const b = .035, p = .13, W_ = w + b * 2, H_ = h + b + p, m = new THREE.Mesh(new THREE.BoxGeometry(W_, H_, .006), [0, 1, 2, 3, 4, 5].map(i => conLamparas(new THREE.MeshStandardMaterial({color: '#f4f0e6', roughness: .6, envMapIntensity: .5, ...(i === 4 ? {color: '#fff', map: lienzo(700, Math.round(700 * H_ / W_), (x, a, c) => { x.fillStyle = '#f4f0e6'; x.fillRect(0, 0, a, c); x.fillStyle = '#2b343d'; let f = c * p / H_ * .5; x.font = `600 ${f}px Familjen`; const k = x.measureText(texto).width; if (k > a * .88) x.font = `600 ${f * a * .88 / k}px Familjen`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(texto, a / 2, c - c * p / H_ * .47); })} : {})}))));
  m.geometry.translate(0, -(p - b) / 2, -.004); m.castShadow = m.receiveShadow = true; m.userData = {w, h}; return m;
}
export function ave() { const g = new THREE.Group(), m = papel({color: '#f7f1e4', lejos: 90}), alas = [-1, 1].map(l => { const s = new THREE.Shape(); s.moveTo(0, -.012); s.quadraticCurveTo(l * .07, .035, l * .15, .0); s.quadraticCurveTo(l * .07, -.012, 0, -.03); const a = new THREE.Mesh(new THREE.ShapeGeometry(s, 8), m); g.add(a); return a; }); g.userData = {alas}; return g; }
export function planta() {
  const g = new THREE.Group(), loza = conLamparas(new THREE.MeshStandardMaterial({color: '#d9d2c4', roughness: .5, envMapIntensity: .6})), hojaM = conLamparas(new THREE.MeshStandardMaterial({color: '#4f6b4a', roughness: .6, side: THREE.DoubleSide, envMapIntensity: .5}));
  const p = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [.062, 0], [.07, .01], [.092, .15], [.094, .158], [.084, .158], [.08, .14], [0, .135]].map(a => new THREE.Vector2(...a)), 40), loza); p.castShadow = p.receiveShadow = true; g.add(p);
  const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(.055, .09, 0, .24); s.quadraticCurveTo(-.055, .09, 0, 0); const r = azar(4242), hs = [];
  for (let i = 0; i < 15; i++) { const h = new THREE.ShapeGeometry(s, 10), a = h.attributes.position, cae = .5 + r() * 1.3, e = .8 + r() * .55; for (let k = 0; k < a.count; k++) { const y = a.getY(k) * e, x = a.getX(k); a.setXYZ(k, x, y * Math.cos(cae * y * 2.2), Math.sin(cae * y * 2.2) * y + Math.abs(x) * .5); } h.rotateX(.12 + r() * .5); h.rotateY(i * 2.4 + r() * .5); h.translate(0, .13, 0); hs.push(h); }
  const f = mergeGeometries(hs); f.computeVertexNormals(); const m = new THREE.Mesh(f, hojaM); m.castShadow = true; g.add(m); g.userData.hojas = m; return g;
}
export function vaso(colores) {
  const g = new THREE.Group(), v = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [.074, 0], [.08, .008], [.08, .2], [.074, .206], [.07, .2], [.07, .02], [0, .02]].map(a => new THREE.Vector2(...a)), 40), conLamparas(new THREE.MeshStandardMaterial({color: '#39434c', roughness: .35, envMapIntensity: .8}))); v.castShadow = v.receiveShadow = true; g.add(v);
  colores.forEach((c, i) => { const l = lapiz(c), a = i / colores.length * 6.283; l.scale.setScalar(.36); l.rotation.set(Math.PI + Math.sin(a) * .2, 0, Math.cos(a) * .2); l.position.set(Math.cos(a) * .035 - Math.cos(a) * -.07, .39 - (i % 3) * .022, Math.sin(a) * .035 + Math.sin(a) * .07); g.add(l); }); return g;
}
// el dibujo se abre como papel y deja ver el mundo que hay detrás
export function laminaQueSeAbre(tex, uD) {
  return conLamparas(new THREE.MeshStandardMaterial({map: tex, roughness: .8, envMapIntensity: .5}), s => { s.uniforms.uD = uD;
    s.fragmentShader = 'uniform float uD;\nfloat az(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);} float ru(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(az(i),az(i+vec2(1,0)),f.x),mix(az(i+vec2(0,1)),az(i+vec2(1,1)),f.x),f.y);}\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      if(uD>0.){ vec2 q=vMapUv-vec2(.5,.52); q.y*=1.25; float b=length(q)*1.05+(ru(vMapUv*5.)-.5)*.34+(ru(vMapUv*17.)-.5)*.12+(ru(vMapUv*70.)-.5)*.02, k=uD*1.35-.12; if(b<k) discard; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.95,.93,.88),1.-smoothstep(k+.018,k+.026,b)); diffuseColor.rgb*=mix(.55,1.,smoothstep(k+.024,k+.10,b)*.999+step(b,k+.022)); }`); });
}

// ---------- calcomanías que se despegan ----------
export function calcomania(tex, i, lado = .27) {
  const n = 12, g = new THREE.PlaneGeometry(lado, lado, n, n), uv = g.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, (i % 3 + uv.getX(k)) / 3, 1 - (Math.floor(i / 3) + 1 - uv.getY(k)) / 2);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: tex, transparent: true, alphaTest: .35, roughness: .35, side: THREE.DoubleSide, envMapIntensity: .7})); m.castShadow = true;
  m.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: .5}); m.userData.base = g.attributes.position.array.slice(); m.userData.lado = lado; return m;
}
export function despega(m, p) {                     // enrolla desde la esquina, como con la uña
  if (m.userData.p === p) return; m.userData.p = p; const b = m.userData.base, a = m.geometry.attributes.position, L = m.userData.lado, R = .055, c = .7071, fr = L * .72 - p * L * 1.5;
  for (let i = 0; i < a.count; i++) { const x = b[i * 3], y = b[i * 3 + 1], d = x * c - y * c, e = d - fr; if (e <= 0) { a.setXYZ(i, x, y, 0); continue; } const an = Math.min(e / R, 2.6), res = e - an * R, nd = fr + Math.sin(an) * R + Math.cos(an) * res, z = (1 - Math.cos(an)) * R + Math.sin(an) * res; a.setXYZ(i, x + (nd - d) * c, y - (nd - d) * c, z); }
  a.needsUpdate = true; m.geometry.computeVertexNormals();
}

// ---------- caja de cuatro tapas ----------
export const CJ = {w: 1.36, h: 1.62, a: .36};
export function caja(grano, dibujos) {
  const g = new THREE.Group(), kraft = new THREE.MeshStandardMaterial({color: '#b88e5f', map: grano, roughness: .95, envMapIntensity: .35}), e = .022, {w, h, a} = CJ, tapas = [];
  const pared = (sx, sy, sz, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), kraft); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; g.add(m); };
  pared(w, e, h, 0, e / 2, 0); pared(e, a, h, -w / 2, a / 2, 0); pared(e, a, h, w / 2, a / 2, 0); pared(w, a, e, 0, a / 2, -h / 2); pared(w, a, e, 0, a / 2, h / 2);
  dibujos.forEach((t, i) => { const lado = [[0, -1], [-1, 0], [1, 0], [0, 1]][i], piv = new THREE.Group(), y = a + .012 + i * .007, cara = new THREE.MeshStandardMaterial({map: t, roughness: .92, envMapIntensity: .35});
    piv.position.set(lado[0] * w / 2, y, lado[1] * h / 2); const m = new THREE.Mesh(new THREE.BoxGeometry(w, .006, h), [kraft, kraft, cara, kraft, kraft, kraft]); m.position.set(-lado[0] * w / 2, 0, -lado[1] * h / 2); m.castShadow = m.receiveShadow = true; piv.add(m); piv.userData = {lado}; g.add(piv); tapas.push(piv); });
  g.userData.tapas = tapas; return g;
}

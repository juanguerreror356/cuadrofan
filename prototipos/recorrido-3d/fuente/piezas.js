// Piezas del mundo: materiales, marco, letras en volumen, papel recortado, lápiz, calcomanías y caja.
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import letras from './letras.json';

export const CALIDA = new THREE.Color(1, .74, .46);
export const lamparas = {pos: [new THREE.Vector3(-9, 0, 0), new THREE.Vector3(0, 0, 0), new THREE.Vector3(9, 0, 0)], k: new THREE.Vector3(0, 0, 0)};
const uLam = {uLp: {value: lamparas.pos}, uLk: {value: lamparas.k}};

const carga = async url => { const dentro = globalThis.CF_IMG?.[url]; if (dentro) { const im = new Image(); im.src = dentro; await im.decode(); return im; } const r = await fetch(url); if (!r.ok) throw new Error(url); const b = await r.blob(), im = new Image(); im.src = URL.createObjectURL(b); await im.decode(); return im; };
export async function textura(url, {color = true, repite = 0} = {}) {
  const t = new THREE.Texture(await carga(url)); if (color) t.colorSpace = THREE.SRGBColorSpace;
  if (repite) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repite, repite); }
  t.anisotropy = 8; t.needsUpdate = true; return t;
}
export function lienzo(w, h, pinta) { const c = document.createElement('canvas'); c.width = w; c.height = h; pinta(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

// Luz de las lámparas de cuadro sobre cualquier material (sin costo de luces reales)
export function conLamparas(m, extra) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uLam); extra?.(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMundo;').replace('#include <project_vertex>', '#include <project_vertex>\nvMundo=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vMundo; uniform vec3 uLp[3]; uniform vec3 uLk;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { vec3 nW=inverseTransformDirection(normal,viewMatrix); float e=0.; for(int i=0;i<3;i++){ vec3 d=uLp[i]-vMundo; float r2=dot(d,d); e+=(i==0?uLk.x:i==1?uLk.y:uLk.z)*(max(dot(nW,d)/sqrt(r2),0.)*.85+.05)/(.25+r2); } totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.80,.58)*e; }`);
  }; m.customProgramCacheKey = () => 'lam' + (extra ? extra.toString().length : ''); return m;
}

const blanco = conLamparas(new THREE.MeshStandardMaterial({color: '#efece5', roughness: .42, envMapIntensity: .55}));
const vidrioM = new THREE.MeshStandardMaterial({color: 0, roughness: .06, metalness: 0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, envMapIntensity: .85});
const tabla = new THREE.MeshStandardMaterial({color: '#8c7355', roughness: .9});

// Moldura barrida con ingletes: el perfil es (hacia afuera, hacia el frente)
function moldura(w, h, perfil) {
  const pos = [], idx = [], esq = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let l = 0; l < 4; l++) { const a = esq[l], b = esq[(l + 1) % 4], base = pos.length / 3;
    for (const [d, z] of perfil) for (const c of [a, b]) pos.push(c[0] * (w / 2 + d), c[1] * (h / 2 + d), z);
    for (let i = 0; i < perfil.length - 1; i++) { const q = base + i * 2; idx.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const curva = (p, n = 5) => { const c = new THREE.CatmullRomCurve3(p.map(([x, y]) => new THREE.Vector3(x, y, 0)), false, 'catmullrom', .35); return c.getPoints(n * p.length).map(v => [v.x, v.y]); };
const PERFIL = [[0, .012], ...curva([[0, .05], [.006, .062], [.016, .066], [.03, .078], [.05, .087], [.066, .088], [.078, .082], [.082, .07]]), [.082, 0]];
const gMold = moldura(1, 1.25, PERFIL), gLam = new THREE.PlaneGeometry(1, 1.25), gTabla = new THREE.BoxGeometry(1.14, 1.39, .012);
export const W = 1.164, H = 1.414;

export function laminaDe(tex) { return conLamparas(new THREE.MeshStandardMaterial({map: tex, roughness: .8, envMapIntensity: .5})); }
export function marco(mat) {
  const g = new THREE.Group(), m = new THREE.Mesh(gMold, blanco), v = new THREE.Mesh(gLam, vidrioM), t = new THREE.Mesh(gTabla, tabla);
  m.castShadow = m.receiveShadow = true; t.castShadow = true; v.position.z = .045; v.renderOrder = 5; t.position.z = .006; g.add(m, v, t);
  let l = null; if (mat) { l = new THREE.Mesh(gLam, mat); l.position.z = .022; l.receiveShadow = true; g.add(l); }
  g.userData = {mold: m, vidrio: v, lamina: l, tabla: t}; return g;
}

// Letras con cuerpo, puestas en la pared
export function letrero(lineas, tam, interlinea = .98) {
  const gs = []; lineas.forEach((t, k) => { const T = letras.t[t]; for (const [n, x] of T.g) { const o = letras.g[n]; if (!o?.length) continue;
      const p = new THREE.ShapePath(); for (let i = 0; i < o.length;) { const c = o[i++]; if (c === 'm') p.moveTo(o[i++], o[i++]); else if (c === 'l') p.lineTo(o[i++], o[i++]); else if (c === 'q') p.quadraticCurveTo(o[i++], o[i++], o[i++], o[i++]); else p.bezierCurveTo(o[i++], o[i++], o[i++], o[i++], o[i++], o[i++]); }
      const g = new THREE.ExtrudeGeometry(p.toShapes(), {depth: .1, bevelEnabled: true, bevelThickness: .012, bevelSize: .007, bevelOffset: -.004, bevelSegments: 2, curveSegments: 6}); g.translate(x - T.w / 2, -k * interlinea, 0); gs.push(g); } });
  const g = mergeGeometries(gs); g.scale(tam, tam, tam); const m = new THREE.Mesh(g, conLamparas(new THREE.MeshStandardMaterial({color: '#f1ede4', roughness: .55, envMapIntensity: .5}))); m.castShadow = m.receiveShadow = true; return m;
}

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
export function lapiz() {
  const g = new THREE.Group(), color = new THREE.MeshStandardMaterial({color: '#c4552d', roughness: .38, flatShading: true}), mina = new THREE.MeshStandardMaterial({color: '#c4552d', roughness: .6}), mad = new THREE.MeshStandardMaterial({color: '#d9b487', roughness: .8});
  const pone = (geo, y, m) => { geo.translate(0, y, 0); const x = new THREE.Mesh(geo, m); x.castShadow = true; g.add(x); };
  pone(new THREE.ConeGeometry(.012, .05, 12).rotateX(Math.PI), .025, mina); pone(new THREE.CylinderGeometry(.04, .012, .115, 18), .107, mad); pone(new THREE.CylinderGeometry(.042, .042, .92, 6), .624, color); pone(new THREE.CylinderGeometry(.036, .036, .01, 18), 1.088, mad);
  g.userData = {color, mina}; return g;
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

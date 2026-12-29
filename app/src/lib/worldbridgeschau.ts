// 3D-Welt: zeichnet die Brücken, die der Faden gebaut hat (worldbridgebau.ts): Mauerwerk mit Quaderbild, dazu Geländer, Lampen und Figuren als Serienteile
import { weltdatei } from './weltquelle.ts';
import { BufferAttribute, BufferGeometry, Color, Group, InstancedMesh, Matrix4, Mesh, MeshLambertMaterial, MeshStandardMaterial, NoColorSpace, RepeatWrapping, Sphere, SRGBColorSpace, Vector2, Vector3, type Material, type Object3D, type Texture } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Bildlader } from './bildlader';
import { STUECK, type Brueckenteile, type Stoff } from './worldbridgebau';
import { FORMEN, umrissVon, WEIT } from './worldbridgeform';
import { formFrei } from './worldfrei';
import { weathered, type Look } from './worldlook';
import type { Flat } from './worldmesh';

const form = (f: Flat) => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.norm, 3)); g.setAttribute('uv', new BufferAttribute(f.uv, 2)); g.setAttribute('color', new BufferAttribute(f.col, 3)); g.setIndex(new BufferAttribute(f.idx, 1)); return g; };

export type Brueckenschau = { /** Netze einer Kachel. free gibt nur frei, was dieser Kachel gehört */ meshes(d: Brueckenteile): { list: Object3D[]; free: () => void }; dispose(): void };
export function brueckenschau(o: { tier: number; fine: boolean; aniso: number; L: Look; /** Beton der Welt */ beton: Material }): Brueckenschau {
  const base = weltdatei('models/bruecke/'), K = o.fine ? '' : '_k', BL = new Bildlader(), bilder: Texture[] = [], stoffe = new Map<string, Material>(), formen = new Map<string, Promise<BufferGeometry[]>>(), geos: BufferGeometry[] = []; let tot = false;
  const bild = (n: string, farbe: boolean) => { const t = BL.load(base + n + K + '.webp'); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = o.aniso; t.colorSpace = farbe ? SRGBColorSpace : NoColorSpace; bilder.push(t); return t; };
  const mk = (p: { map?: Texture; color?: Color; normalMap?: Texture; roughness?: number; metalness?: number; tief?: number }) => { const { normalMap, roughness = .9, metalness = 0, tief = 1, ...q } = p; return o.fine ? new MeshStandardMaterial({ vertexColors: true, roughness, metalness, ...(normalMap ? { normalMap, normalScale: new Vector2(tief, tief) } : {}), ...q }) : new MeshLambertMaterial({ vertexColors: true, ...q }); };
  /* Das Quaderbild ist grau mit Mittelwert .62: so aufgehellt, dass die Farbe der Ecken das Ergebnis ist */ const AUF = 1 / .342;
  /** Verwitterung und Unterschiede von Stein zu Stein. Die Fugen des Quaderbilds sind bekannt (scripts/bruecke-stein.mjs), so bekommt jeder Stein seinen eigenen Ton: die meisten fast gleich, einzelne ersetzte heller, einzelne dunkel. Flecken über Steine hinweg bleiben schwach */
  const gemauert = <T extends Material>(m: T, je: number): T => { m.onBeforeCompile = sh => { sh.uniforms.uErde = { value: o.L.erde }; sh.fragmentShader = 'uniform highp sampler2DArray uErde;\n' + sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
{ float bLage = floor(vMapUv.y * 5.0); int bR = 4 - int(mod(bLage, 5.0)); vec4 bF = bR == 0 ? vec4(0.1915, 0.4917, 0.7893, 2.0) : bR == 1 ? vec4(0.0424, 0.3416, 0.6356, 2.0) : bR == 2 ? vec4(0.1724, 0.2692, 0.5678, 0.8670) : bR == 3 ? vec4(0.1139, 0.3494, 0.4684, 0.7246) : vec4(0.0026, 0.2950, 0.5901, 2.0);
  float bU = floor(vMapUv.x), bX = vMapUv.x - bU, bN = dot(step(bF, vec4(bX)), vec4(1.0)); if (bN < 0.5) { bU -= 1.0; bN = bF.w > 1.0 ? 3.0 : 4.0; }
  float bH = fract(sin(dot(vec3(mod(bU, 61.0), bN, mod(bLage, 83.0)), vec3(12.9898, 78.233, 37.719))) * 43758.5453), bG = fract(bH * 91.7);
  float bTon = bH < 0.09 ? 1.0 + 0.22 * ${je.toFixed(2)} : bH > 0.86 ? 1.0 - 0.26 * ${je.toFixed(2)} : 1.0 + (bG - 0.5) * 0.12 * ${je.toFixed(2)};
  float blot = texture(uErde, vec3(vMapUv * 0.11, 0.0)).g / 0.2158, run = texture(uErde, vec3(vMapUv.x * 0.9 + 0.3, vMapUv.y * 0.045 + 0.3, 0.0)).g / 0.2158;
  diffuseColor.rgb *= bTon * mix(1.0, clamp(blot, 0.5, 1.3), 0.1) * mix(1.0, clamp(run, 0.55, 1.2), 0.08); }`); }; m.customProgramCacheKey = () => 'gemauert' + je; return m; };
  let relief: Texture | null = null; const stoff = (s: Stoff): Material => { if (s === 'beton') return o.beton; let m = stoffe.get(s); if (!m) { if (s === 'quader' || s === 'alt') { const n = o.fine ? relief ??= bild('quader_n', false) : undefined; m = gemauert(mk({ map: bild(s === 'alt' ? 'quader_alt_c' : 'quader_c', true), color: new Color(AUF, AUF, AUF), normalMap: n, tief: 1.1 }), s === 'alt' ? 1 : .45); } else if (s === 'ziegel') m = weathered(mk({ map: bild('../bau/Bricks094_c', true), normalMap: o.fine ? bild('../bau/Bricks094_n', false) : undefined }), o.L); else m = mk(s === 'lack' ? { roughness: .5, metalness: .15 } : { roughness: .72 }); m.name = 'bruecke-' + s; stoffe.set(s, m); } return m; };
  /** Liebesschlösser: Farbe, Höhen, Glanz und Wölbung aus dem Bild. Jedes Feld beginnt an einer anderen Stelle des Bilds, sonst wiederholte sich der Zaun alle zwei Meter */
  const schloss = (): Material => { let m = stoffe.get('schloesser'); if (!m) { const map = bild('schloesser_c', true), color = new Color(1, 1, 1); if (o.fine) { const orm = bild('schloesser_orm', false); m = new MeshStandardMaterial({ vertexColors: true, color, map, normalMap: bild('schloesser_n', false), roughnessMap: orm, metalnessMap: orm, displacementMap: orm, displacementScale: .048, roughness: 1, metalness: 1 }); } else m = new MeshLambertMaterial({ vertexColors: true, color, map });
    m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
#ifdef USE_INSTANCING
{ float sV = fract(sin(dot(floor(instanceMatrix[3].xz * 4.0 + 0.5), vec2(12.9898, 78.233))) * 43758.5453); vMapUv.x += sV;
${o.fine ? 'vNormalMapUv.x += sV; vRoughnessMapUv.x += sV; vMetalnessMapUv.x += sV; vDisplacementMapUv.x += sV;' : ''} }
#endif`); }; m.customProgramCacheKey = () => 'schloesser' + o.fine; m.name = 'bruecke-schloesser'; stoffe.set('schloesser', m); } return m; };
  const stein = (ton: Color) => { const k = 'figur' + ton.getHexString(); let m = stoffe.get(k); if (!m) { m = mk({ color: ton, roughness: .82 }); m.name = 'bruecke-figur'; stoffe.set(k, m); } return m; };
  let glb: Promise<Map<string, BufferGeometry>> | null = null; const figuren = () => glb ??= new GLTFLoader().loadAsync(base + 'figuren.glb').then(g => { const out = new Map<string, BufferGeometry>(); g.scene.traverse(q => { const m = q as Mesh; if (m.isMesh) { out.set(m.name, m.geometry); geos.push(m.geometry); if (tot) m.geometry.dispose(); } }); return out; });
  /** Die Feinheiten einer Form, fein zuerst, dazu der Umriss für ganz weit weg */ const holen = (n: string) => { let p = formen.get(n); if (!p) { const zahl = (f: Flat) => { const g = form(f); geos.push(g); return g; }, fern = umrissVon(n), dazu = fern ? [zahl(fern())] : []; formen.set(n, p = FORMEN[n] ? Promise.resolve([...[0, 1, 2].map(i => zahl(FORMEN[n](i))), ...dazu]) : figuren().then(m => { const l = [0, 1, 2].map(i => m.get(`${n}_${i}`)).filter(q => !!q); return l.length === 3 ? [...l, ...dazu] : []; })); } return p; };
  const HOCH = new Vector3(0, 1, 0), M = new Matrix4(), O = new Vector3();
  /** Eine Reihe gleicher Teile: jedes zeigt je nach Abstand zur Kamera die feine, mittlere oder grobe Form oder nur den Umriss */
  function reihe(g: BufferGeometry[], mat: Material, lage: Float32Array, grenzen: readonly number[], dick: boolean): InstancedMesh[] {
    const n = lage.length / STUECK, mitte = new Vector3(), alle = new Float32Array(n * 16); for (let i = 0; i < n; i++) { const q = i * STUECK, [x, y, z, w, l, h, k] = [0, 1, 2, 3, 4, 5, 6].map(j => lage[q + j]); M.makeRotationAxis(HOCH, w); const e = M.elements; /* längs strecken und dabei der Neigung der Fahrbahn folgen */ e[0] *= l; e[2] *= l; e[1] = k * l; e[5] = h; if (dick) { e[8] *= l; e[10] *= l; } e[12] = x; e[13] = y; e[14] = z; alle.set(e, i * 16); mitte.x += x / n; mitte.y += y / n; mitte.z += z / n; }
    let r = 0; for (let i = 0; i < n; i++) r = Math.max(r, Math.hypot(lage[i * STUECK] - mitte.x, lage[i * STUECK + 1] - mitte.y, lage[i * STUECK + 2] - mitte.z)); const kugel = new Sphere(mitte, r + 6), letzte = g.length - 1, stufen = g.map((_, i) => i).filter(i => i === letzte || grenzen[i] > 0), netze = stufen.map(i => { const m = new InstancedMesh(g[i], mat, n); m.boundingSphere = kugel.clone(); m.castShadow = i < letzte || letzte < 3; m.receiveShadow = true; m.count = 0; return m; }), wo = new Uint8Array(n).fill(9), zahl = new Int32Array(netze.length), neu = new Int32Array(netze.length); let warX = Infinity, warZ = Infinity, warte = false;
    const ordne = (x: number, y: number, z: number) => { let anders = false; for (let i = 0; i < n; i++) { const d = Math.hypot(alle[i * 16 + 12] - x, alle[i * 16 + 13] - y, alle[i * 16 + 14] - z), s = stufen.findIndex(q => q === letzte || /* etwas Spiel, damit nichts hin und her springt */ d < grenzen[q] + (stufen[wo[i]] === q ? 4 : 0)); if (s !== wo[i]) { wo[i] = s; anders = true; } } if (!anders) return false; neu.fill(0); for (let i = 0; i < n; i++) { const s = wo[i]; (netze[s].instanceMatrix.array as Float32Array).set(alle.subarray(i * 16, i * 16 + 16), neu[s]++ * 16); } for (const q of netze) q.instanceMatrix.needsUpdate = true; return true; };
    // Am Anfang ohne Kamera: alles in der groben Form. Danach neu verteilen, sobald die Kamera sich waagrecht bewegt hat (die Spiegelung im Wasser sieht dieselbe Stelle)
    ordne(1e6, 0, 0); netze.forEach((q, i) => { q.count = zahl[i] = neu[i]; });
    if (netze.length > 1) for (const q of netze) q.onBeforeRender = (_g, _s, cam) => { if (warte) { warte = false; netze.forEach((m, i) => { m.count = zahl[i] = neu[i]; }); return; } O.setFromMatrixPosition(cam.matrixWorld); if (Math.abs(O.x - warX) + Math.abs(O.z - warZ) < 2) return; warX = O.x; warZ = O.z; warte = ordne(O.x, O.y, O.z); };
    return netze;
  }
  return {
    meshes(d) { const list: Object3D[] = [], frei: (() => void)[] = []; let weg = false;
      for (const { stoff: s, f } of d.teile) { const g = form(f), m = new Mesh(g, stoff(s)); formFrei(g); m.castShadow = m.receiveShadow = true; m.name = 'Brücke'; list.push(m); frei.push(() => g.dispose()); }
      for (const q of d.saetze) { const halt = new Group(); halt.name = 'Brücke ' + q.form; const figur = !FORMEN[q.form], lampe = q.form.startsWith('lampe'); list.push(halt); void holen(q.form).then(g => { if (weg || tot || !g.length) return; const mat = figur ? stein(new Color(q.ton[0], q.ton[1], q.ton[2])) : q.form === 'schloesser' ? schloss() : stoff('lack'), r = reihe(g, mat, q.lage, WEIT[figur ? 'figur' : lampe ? 'lampe' : 'reihe'][o.tier], figur || lampe); for (const m of r) { m.name = 'Brücke ' + q.form; halt.add(m); frei.push(() => m.dispose()); } }).catch(e => console.warn('Brückenteil fehlt', q.form, e)); }
      return { list, free: () => { weg = true; frei.forEach(f => f()); } }; },
    dispose() { tot = true; for (const m of stoffe.values()) m.dispose(); for (const t of bilder) t.dispose(); for (const g of geos) g.dispose(); },
  };
}

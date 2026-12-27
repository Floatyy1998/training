// Pflanzen der 3D-Welt: fertige Modelle (Quaternius, CC0), einmal geladen und dann vielfach in die Landschaft gesetzt
import { Box3, BufferAttribute, BufferGeometry, Color, DoubleSide, DynamicDrawUsage, Group, InstancedBufferAttribute, InstancedBufferGeometry, InstancedMesh, Mesh, MeshDepthMaterial, MeshLambertMaterial, MeshStandardMaterial, NoColorSpace, RepeatWrapping, RGBADepthPacking, ShaderChunk, SRGBColorSpace, TextureLoader, Vector3, Vector4, type Material, type Object3D, type PerspectiveCamera, type Texture } from 'three';
import type { Tier } from './worldtier';
// Die Uhr der Welt (für den Wind) wird erst geholt, wenn wirklich Pflanzen gezeichnet werden: so bleibt die Datei für den Hintergrundrechner leicht, der nur die Tabellen braucht
let CLOCK = { value: 0 };
const clock = () => import('./worldlook').then(w => { CLOCK = w.CLOCK; });
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

export type Plant = { name: string; /** Höhe in Metern, wie das Modell geliefert wird */ high: number; parts: { geo: BufferGeometry; mat: Material; depth: Material | null }[] };
const KINDS = { leafy: /^CommonTree/, pine: /^Pine/, birch: /^BirchTree/, palm: /PalmTree/, bush: /^Bush/, grass: /^Grass_Common_Short/, tall: /^Grass_Common_Tall/, flower: /^Flower/, rock: /Rock/ } as const;
export type Flora = Record<keyof typeof KINDS, Plant[]>;
let cache: Promise<Flora | null> | null = null;
/** Wie weit die Spitze ausschlägt, als Anteil der Höhe: Gras und Blumen stark, Büsche wenig, Bäume kaum. Blätter etwas mehr als der Stamm */
const SWAY: Record<keyof typeof KINDS, number> = { leafy: .011, pine: .008, birch: .014, palm: .016, bush: .03, grass: .17, tall: .2, flower: .13, rock: 0 };
const windy = /*#__PURE__*/ new WeakSet<Material>();
function wind(mat: Material) {
  if (windy.has(mat)) return; windy.add(mat);
  mat.onBeforeCompile = sh => { sh.uniforms.uTime = CLOCK; sh.vertexShader = 'attribute float bend; uniform float uTime;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
{
#ifdef USE_INSTANCING
  float ph = instanceMatrix[3].x * 0.37 + instanceMatrix[3].z * 0.23;
#else
  float ph = 0.0;
#endif
  // Böen kommen und gehen, darunter ein schnelles Zittern der Blätter
  float gust = 0.55 + 0.45 * sin(uTime * 0.31 + ph * 0.17), w1 = sin(uTime * 1.5 + ph) * 0.65 + sin(uTime * 2.7 + ph * 1.9) * 0.35, w2 = sin(uTime * 4.6 + position.x * 2.3 + position.y * 1.9 + ph * 3.1);
  transformed.x += (w1 + w2 * 0.22) * bend * gust; transformed.z += (w1 * 0.55 - w2 * 0.2) * bend * gust;
}`); };
  mat.customProgramCacheKey = () => 'wind';
}

export const flora = () => cache ??= clock().then(() => new GLTFLoader().loadAsync(import.meta.env.BASE_URL + 'models/natur.glb')).then(g => {
  const out = Object.fromEntries(Object.keys(KINDS).map(k => [k, [] as Plant[]])) as Flora, done = new Set<Material>(), box = new Box3(), mid = new Vector3(), v = new Vector3();
  const take = (o: Object3D, kind: keyof Flora) => {
    const parts: Plant['parts'] = []; let high = 0;
    o.traverse(c => {
      const m = c as Mesh; if (!m.isMesh) return; const geo = m.geometry.clone().applyMatrix4(m.matrixWorld), mat = m.material as MeshStandardMaterial, cut = mat.transparent || mat.alphaTest > 0, soft = kind === 'grass' || kind === 'tall' || kind === 'flower';
      geo.computeBoundingBox(); high = Math.max(high, geo.boundingBox!.max.y);
      if (!done.has(mat)) { done.add(mat); mat.metalness = 0; mat.roughness = 1; if (cut) { mat.transparent = false; mat.alphaTest = .5; mat.depthWrite = true; } if (cut || soft) mat.side = DoubleSide; }
      // Blätter werden weich beleuchtet, als wäre die Krone eine Kugel. Gras und Blumen so hell wie der Boden
      if (cut || soft) { const n = geo.getAttribute('normal'), p = geo.getAttribute('position'); box.copy(geo.boundingBox!).getCenter(mid); for (let i = 0; i < n.count; i++) { if (soft) v.set(0, 1, 0); else { v.set(p.getX(i) - mid.x, p.getY(i) - mid.y, p.getZ(i) - mid.z).normalize(); v.y = Math.max(.1, v.y + .45); v.normalize(); } n.setXYZ(i, v.x, v.y, v.z); } }
      const depth = cut ? new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map: mat.map, alphaTest: .5, side: DoubleSide }) : null; wind(mat); if (depth) wind(depth); parts.push({ geo, mat, depth, cut } as Plant['parts'][number] & { cut: boolean });
    });
    for (const part of parts) { const p = part.geo.getAttribute('position'), b = new Float32Array(p.count), k = SWAY[kind] * ((part as { cut?: boolean }).cut && SWAY[kind] < .05 ? 1.7 : 1); for (let i = 0; i < p.count; i++) { const y = Math.max(0, p.getY(i)) / (high || 1); b[i] = y * y * k * high; } part.geo.setAttribute('bend', new BufferAttribute(b, 1)); }
    if (parts.length && high > 0) out[kind].push({ name: o.name, high, parts });
  };
  const walk = (o: Object3D) => { const kind = (Object.keys(KINDS) as (keyof Flora)[]).find(k => KINDS[k].test(o.name)); if (kind) take(o, kind); else o.children.forEach(walk); };
  for (const s of g.scenes) { s.updateMatrixWorld(true); walk(s); }
  return out.leafy.length && out.pine.length && out.grass.length ? out : null;
}).catch(() => null);

// ====================================================================================================================
// Neue Pflanzenwelt: Pakete je Gegend, in Blender gewachsen (scripts/blender/flora.py und flora_pack.mjs).
// Jeder Baum hat drei Stufen: nah (volles Netz), mittel (ausgedünnt, ein Material) und fern (Bild aus acht Richtungen).
// Dazu Wind im Zeichenprogramm, Schatten, weiche Übergänge zwischen den Stufen und feste Budgets je Grafikstufe.
// ====================================================================================================================
export const PAKETE = ['mitte', 'nadel', 'mittelmeer', 'japan', 'tropen', 'trocken', 'boden'] as const;
export type PackId = typeof PAKETE[number];
export type Kind = 'baum' | 'busch' | 'boden';
/** Eine Pflanzenart: Schlüssel wie in den Paketen, übliche Höhe und Kronenradius in Metern (für das Verteilen im Hintergrund) */
export type Art = { key: string; name: string; paket: PackId; art: Kind; h: number; r: number };
const art = (key: string, name: string, paket: PackId, kind: Kind, h: number, r: number): Art => ({ key, name, paket, art: kind, h, r });
/** Alle Arten. Die Nummer einer Art ist ihre Stelle in dieser Liste: nur hinten anfügen, nie umsortieren */
export const ARTEN: readonly Art[] = [
  art('eiche', 'Eiche', 'mitte', 'baum', 16, 10), art('buche', 'Buche', 'mitte', 'baum', 24, 9.6), art('linde', 'Linde', 'mitte', 'baum', 20, 9.3), art('platane', 'Platane', 'mitte', 'baum', 22, 11), art('pappel', 'Säulenpappel', 'mitte', 'baum', 27, 4.1), art('birke', 'Birke', 'mitte', 'baum', 18, 6.4),
  art('fichte', 'Fichte', 'nadel', 'baum', 22, 5), art('tanne', 'Tanne', 'nadel', 'baum', 26, 5), art('kiefer', 'Waldkiefer', 'nadel', 'baum', 22, 7.1), art('latsche', 'Latsche', 'nadel', 'busch', 2.3, 2),
  art('pinie', 'Pinie', 'mittelmeer', 'baum', 18, 8.6), art('zypresse', 'Zypresse', 'mittelmeer', 'baum', 18, 2.5), art('olive', 'Olivenbaum', 'mittelmeer', 'baum', 7.8, 4.4),
  art('kirsche', 'Kirschblüte', 'japan', 'baum', 9.1, 5.1), art('ahorn', 'Fächerahorn', 'japan', 'baum', 5.3, 4.4), art('schwarzkiefer', 'Schwarzkiefer', 'japan', 'baum', 10, 4.7), art('bambus', 'Bambus', 'japan', 'baum', 11, 4.3),
  art('kokospalme', 'Kokospalme', 'tropen', 'baum', 18, 6.9), art('tropenbaum', 'Tropenbaum', 'tropen', 'baum', 25, 11), art('banane', 'Bananenstaude', 'tropen', 'busch', 4, 2.4),
  art('akazie', 'Schirmakazie', 'trocken', 'baum', 9.6, 6), art('eukalyptus', 'Eukalyptus', 'trocken', 'baum', 24, 8.7), art('dattelpalme', 'Dattelpalme', 'trocken', 'baum', 15, 4.4), art('kaktus', 'Kaktus', 'trocken', 'busch', 6.1, .9), art('wuestenbusch', 'Wüstenbusch', 'boden', 'busch', 1.4, 1.1), art('trockengras', 'Trockenes Gras', 'boden', 'boden', .8, .8),
  art('busch', 'Busch', 'boden', 'busch', 2.5, 1.5), art('hecke', 'Hecke', 'boden', 'busch', 1.5, 1.1), art('farn', 'Farn', 'boden', 'boden', .6, 1), art('schilf', 'Schilf', 'boden', 'boden', 2.8, 1.1), art('blume', 'Blumen', 'boden', 'boden', .6, .5), art('grasbusch', 'Hohes Gras', 'boden', 'boden', .8, .8),
];
/** Nummer einer Art aus ihrem Schlüssel: ART.eiche */
export const ART = Object.fromEntries(ARTEN.map((a, i) => [a.key, i])) as Record<string, number>;

/** Budget je Grafikstufe. Entfernungen in Metern bei 1080 Bildpunkten Höhe und 55 Grad Bildwinkel; sie wachsen mit der Bildhöhe mit.
 *  near: bis hier das volle Netz, mid: bis hier das ausgedünnte, far: bis hier das Bild, small: Sichtweite von Kleinem (Farn, Blumen, Büsche mal ihrem eigenen Faktor).
 *  max…: Obergrenzen der Stückzahl; wird eine überschritten, rückt die Entfernung näher. half: halb so große Bilder laden. normals: Relief auf Laub, Rinde und Fernbildern.
 *  wind: 0 aus, 1 einfach (Stamm und Zweige wiegen), 2 voll (dazu flattern die Blätter). shadows: 0 Pflanzen werfen keine, 1 nur die nahen, 2 nahe und mittlere */
export type FloraBudget = { near: number; mid: number; far: number; small: number; maxNear: number; maxMid: number; maxFar: number; maxSmall: number; half: boolean; normals: boolean; wind: 0 | 1 | 2; shadows: 0 | 1 | 2 };
export const FLORA_TIERS: Record<Tier, FloraBudget> = {
  0: { near: 0, mid: 34, far: 700, small: 16, maxNear: 0, maxMid: 24, maxFar: 1500, maxSmall: 160, half: true, normals: false, wind: 0, shadows: 0 },
  1: { near: 0, mid: 80, far: 1000, small: 30, maxNear: 0, maxMid: 130, maxFar: 3200, maxSmall: 600, half: true, normals: false, wind: 1, shadows: 0 },
  2: { near: 32, mid: 110, far: 1600, small: 50, maxNear: 34, maxMid: 260, maxFar: 6000, maxSmall: 1800, half: false, normals: true, wind: 2, shadows: 2 },
  3: { near: 60, mid: 190, far: 2400, small: 85, maxNear: 90, maxMid: 620, maxFar: 10000, maxSmall: 4500, half: false, normals: true, wind: 2, shadows: 2 },
};

/** Eine Pflanze an ihrem Platz sind SPOT Zahlen hintereinander: x, y (Boden), z, Nummer der Art, Größe (1 = wie gewachsen), Drehung in Bogenmaß, Ton (-1 dunkler bis 1 heller), Dürre (0 frisch bis 1 vergilbt) */
export const SPOT = 8;

type Far = { uv: [number, number, number, number]; w: number; h: number; cols: number; rows: number };
type PlantInfo = { art: string; name: string; var: number; h: number; r: number; nah: string; mittel?: string | null; rinde?: string | null; tris: number[]; wind: [number, number, number]; ton: [number, number, number]; fern?: Far | null; /** Kleines ohne Fernbild: Faktor auf die Sichtweite */ weit?: number };
type PackInfo = { paket: string; name: string; laub: string; fern: string | null; rinden: Record<string, { bild: string; kachel: number; ton: [number, number, number] }>; pflanzen: PlantInfo[]; uvk: number; nah: string | null; bytes: Record<string, number>; quellen?: unknown };
type Part = { geo: BufferGeometry; mat: string; tris: number };
type Slot = { meshes: InstancedMesh[]; im: InstancedBufferAttribute; ic: InstancedBufferAttribute; n: number; cap: number };
type Grown = { info: PlantInfo; /** 0 nah, 1 mittel */ parts: [Part[] | null, Part[] | null]; slots: [Slot | null, Slot | null]; /** Stelle der Sorte, die das Fernbild liefert */ far: number; small: boolean };
type PackRt = { id: PackId; info: PackInfo; plants: Grown[]; byArt: Map<number, number[]>; tex: Record<string, Texture | undefined>; mats: Map<string, Material>; depth: Map<string, Material>; near: 0 | 1 | 2; /** Bilder liegen erst in halber Größe vor: Laub, Fernbild */ half: [boolean, boolean]; farMesh: Mesh | null; farN: number; farCap: number; farTris: number };

const NEAR = 0, MID = 1, SMALL = 2, FAR = 3;
const base = () => import.meta.env.BASE_URL + 'models/flora/', clean = (s: string) => s.replace(/[[\].:/]/g, '');
const picture = (name: string, color: boolean, repeat = 0) => new TextureLoader().loadAsync(base() + name + '.webp').then(t => { t.colorSpace = color ? SRGBColorSpace : NoColorSpace; if (repeat) { t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(repeat, repeat); } t.anisotropy = 4; return t; });
let decoder: Promise<GLTFLoader> | null = null;
const loader = () => decoder ??= import('three/examples/jsm/libs/meshopt_decoder.module.js').then(m => new GLTFLoader().setMeshoptDecoder(m.MeshoptDecoder));
/** Netze eines Pakets: Punkte zurück in Meter, Wind in Meter Ausschlag je Punkt (Stamm, Ast, Blatt) und die eingebrannte Tiefe der Krone */
async function meshes(file: string, info: PackInfo): Promise<Map<string, Part[]>> {
  const g = await (await loader()).loadAsync(base() + file + '.glb'), out = new Map<string, Part[]>(), amp = new Map(info.pflanzen.flatMap(p => [p.nah, p.mittel].filter(Boolean).map(n => [clean(n!), p] as const))), v = new Vector3();
  for (const o of g.scene.children) {
    o.updateMatrix(); const p = amp.get(clean(o.name)), parts: Part[] = []; if (!p) continue;
    for (const m of ((o as Mesh).isMesh ? [o] : o.children) as Mesh[]) {
      if (!m.isMesh) continue; const src = m.geometry, P = src.getAttribute('position'), W = src.getAttribute('_wind'), n = P.count, pos = new Float32Array(n * 3), wind = new Float32Array(n * 4), geo = new BufferGeometry();
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrix); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; if (W) { wind[i * 4] = W.getX(i) * p.wind[0] * p.h; wind[i * 4 + 1] = W.getY(i) * p.wind[1] * p.h; wind[i * 4 + 2] = W.getZ(i) * p.wind[2]; wind[i * 4 + 3] = W.getW(i); } else wind[i * 4 + 3] = 1; }
      geo.setAttribute('position', new BufferAttribute(pos, 3)); geo.setAttribute('normal', src.getAttribute('normal')); geo.setAttribute('uv', src.getAttribute('uv')); geo.setAttribute('wind', new BufferAttribute(wind, 4)); geo.setIndex(src.getIndex());
      parts.push({ geo, mat: (m.material as Material).name || 'laub', tris: (src.getIndex()?.count ?? n) / 3 });
    }
    out.set(clean(o.name), parts);
  }
  return out;
}

// Gemeinsame Werte aller Pflanzen: Standort der Kamera, Sonne, Windstärke und die Entfernungen der vier Stufen
// Erst beim ersten Gebrauch angelegt: wer aus dieser Datei nur die Tabellen holt (der Hintergrundrechner), zieht so kein three mit
type Shared = { EYE: { value: Vector3 }; SUNDIR: { value: Vector3 }; SUNCOL: { value: Color }; GUST: { value: number }; RANGE: { value: Vector4 }[]; NORMAL_BEGIN: string };
let shared: Shared | undefined;
const uni = (): Shared => shared ??= { EYE: { value: new Vector3() }, SUNDIR: { value: new Vector3(-.58, .62, .5).normalize() }, SUNCOL: { value: new Color(1, .95, .86) }, GUST: { value: 1 }, RANGE: [0, 1, 2, 3, 4].map(() => ({ value: new Vector4(-2, -1, 1e9, 2e9) })),
  NORMAL_BEGIN: ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', '') };
const IGN = 'float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }\n';
const FADE = '#include <clipping_planes_fragment>\n  { float dn = ign(gl_FragCoord.xy); if (vFade.y <= dn && vFade.y < .999 || vFade.x < 1. - dn && vFade.x < .999) discard; }';
/** Baut Wind, weiche Übergänge und das besondere Licht von Blättern in ein fertiges Material ein. lit: mit Licht (nicht für Schattenkarten), leaf: Blattwerk */
function living<T extends Material>(mat: T, level: number, windy: 0 | 1 | 2, leaf: boolean, lit: boolean): T {
  const { EYE, SUNDIR, SUNCOL, GUST, RANGE, NORMAL_BEGIN } = uni();
  mat.defines = { ...mat.defines, WIND: windy };
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uTime: CLOCK, uEye: EYE, uRange: RANGE[level], uGust: GUST, uSun: SUNDIR, uSunCol: SUNCOL });
    sh.vertexShader = 'attribute vec4 wind; uniform float uTime; uniform float uGust; uniform vec3 uEye; uniform vec4 uRange; varying vec2 vFade; varying float vShade; varying float vFar;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
{
#ifdef USE_INSTANCING
  vec3 org = (modelMatrix * instanceMatrix[3]).xyz; mat3 turn = mat3(instanceMatrix);
#else
  vec3 org = modelMatrix[3].xyz; mat3 turn = mat3(1.);
#endif
  float away = distance(org.xz, uEye.xz); vFade = vec2(smoothstep(uRange.x, uRange.y, away), 1. - smoothstep(uRange.z, uRange.w, away)); vShade = wind.w; vFar = smoothstep(14., 80., away);
#if WIND > 0
  // Böen kommen und gehen. Der Stamm wiegt langsam in Windrichtung, Äste nicken, Blätter flattern
  float ph = org.x * .37 + org.z * .23, gust = uGust * (.55 + .45 * sin(uTime * .31 + ph * .17)), w1 = sin(uTime * 1.1 + ph) * .65 + sin(uTime * 2.3 + ph * 1.9) * .35;
  vec3 lee = normalize(vec3(.8, 0., .6) * turn); transformed += lee * (w1 * .6 + .4) * wind.x * gust;
  #if WIND > 1
    float bp = dot(position, vec3(1.7, .9, 2.3)), w2 = sin(uTime * 2.1 + bp * .6 + ph * 2.), w3 = sin(uTime * 6.3 + bp * 3.1 + ph * 3.) + .5 * sin(uTime * 9.7 + bp * 5.3);
    transformed += (lee * w2 * .7 + vec3(0., w2 * .5, 0.)) * wind.y * gust + vec3(w3 * .6, w3 * .5, -w3 * .45) * wind.z * gust;
  #else
    transformed += lee * sin(uTime * 2.6 + ph * 2. + position.y * .7) * (wind.y + wind.z) * gust;
  #endif
#endif
}`);
    let f = 'varying vec2 vFade; varying float vShade; varying float vFar; uniform vec3 uSun; uniform vec3 uSunCol;\n' + IGN + sh.fragmentShader;
    if (lit) f = f.replace('#include <clipping_planes_fragment>', FADE);
    if (leaf) f = f.replace('#include <alphatest_fragment>', 'if (diffuseColor.a < alphaTest * mix(1., .5, vFar)) discard;' + (lit ? ' diffuseColor.rgb *= mix(1., vShade, .7);' : ''));
    else if (lit) f = f.replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n  diffuseColor.rgb *= mix(1., vShade, .8);');
    // Blätter: die Richtung ist schon nach außen gebogen und gilt für beide Seiten. Dazu scheint die Sonne durch: im Gegenlicht leuchtet der Kronenrand
    if (leaf && lit) f = f.replace('#include <normal_fragment_begin>', NORMAL_BEGIN).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  { vec3 toSun = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float back = max(dot(-normalize(vViewPosition), toSun), 0.), thru = max(dot(-normal, toSun), 0.);
    totalEmissiveRadiance += diffuseColor.rgb * uSunCol * vec3(1., 1.06, .5) * (thru * .2 + back * back * back * (.25 + thru * .5)) * vShade; }`);
    sh.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => `flora${level}${windy}${+leaf}${+lit}`;
  return mat;
}

/** Fernbild: ein Rechteck je Baum, das sich zur Kamera dreht und die passende der acht Ansichten zeigt */
function billboard<T extends Material>(mat: T, nor: Texture | null): T {
  const { EYE, RANGE } = uni();
  mat.defines = { ...mat.defines, FERN_RELIEF: nor ? 1 : 0 };
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uEye: EYE, uRange: RANGE[FAR], tNor: { value: nor } });
    sh.vertexShader = 'attribute vec4 aSpot; attribute vec4 aBox; attribute vec4 aDim; uniform vec3 uEye; uniform vec4 uRange; varying vec2 vImp; varying vec2 vQuad; varying vec3 vRightW; varying vec3 vBackW; varying vec3 vRightA; varying vec2 vFade; varying vec3 vTint;\n' + sh.vertexShader
      .replace('#include <beginnormal_vertex>', `vec3 bOrg = (modelMatrix * vec4(aSpot.xyz, 1.)).xyz, bTo = uEye - bOrg; float bAz = atan(bTo.x, bTo.z), bK = mod(floor((bAz - aSpot.w) / .78539816 + .5), 8.), bFa = bK * .78539816 + aSpot.w, bD = length(bTo.xz);
  vRightA = vec3(cos(bAz), 0., -sin(bAz)); vRightW = vec3(cos(bFa), 0., -sin(bFa)); vBackW = vec3(sin(bFa), 0., cos(bFa)); vQuad = uv; vTint = vec3(aDim.z * (1. + aDim.w * .38), aDim.z * (1. + aDim.w * .04), aDim.z * (1. - aDim.w * .45));
  vImp = aBox.xy + (vec2(mod(bK, 4.), floor(bK / 4.)) + clamp(uv, .006, .994)) * aBox.zw * vec2(.25, .5);
  vFade = vec2(smoothstep(uRange.x, uRange.y, bD), 1. - smoothstep(uRange.z, uRange.w, bD));
  vec3 objectNormal = normalize(vec3(sin(bAz), .6, cos(bAz)));`)
      .replace('#include <begin_vertex>', 'vec3 transformed = aSpot.xyz + vRightA * (position.x * aDim.x) + vec3(0., position.y * aDim.y, 0.);');
    sh.fragmentShader = 'varying vec2 vImp; varying vec2 vQuad; varying vec3 vRightW; varying vec3 vBackW; varying vec3 vRightA; varying vec2 vFade; varying vec3 vTint; uniform sampler2D tNor;\n' + IGN + sh.fragmentShader
      .replace('#include <clipping_planes_fragment>', FADE)
      .replace('#include <map_fragment>', 'diffuseColor *= texture2D(map, vImp); diffuseColor.rgb *= vTint;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
#if FERN_RELIEF > 0
  { vec3 nm = texture2D(tNor, vImp).xyz * 2. - 1.; normal = normalize((viewMatrix * vec4(vRightW * nm.x + vec3(0., nm.y, 0.) + vBackW * nm.z, 0.)).xyz); }
#else
  { vec2 q = vec2(vQuad.x * 2. - 1., (vQuad.y - .5) * 1.5); vec3 nl = normalize(vec3(q.x, q.y + .3, sqrt(max(.08, 1. - q.x * q.x)))); normal = normalize((viewMatrix * vec4(vRightA * nl.x + vec3(0., nl.y, 0.) + cross(vRightA, vec3(0., 1., 0.)) * nl.z, 0.)).xyz); }
#endif`);
  };
  mat.customProgramCacheKey = () => 'florafern' + (nor ? 1 : 0);
  return mat;
}

export type Forest = {
  /** In die nahe Bühne hängen. Die Plätze gelten in den Koordinaten dieser Gruppe (nur verschieben, nicht drehen) */
  group: Group;
  /** Pflanzen eines Stücks Landschaft setzen oder ersetzen: je Pflanze SPOT Zahlen. Die nötigen Pakete werden von selbst geladen */
  put(key: string, spots: Float32Array): void;
  drop(key: string): void;
  /** Einmal je Bild aufrufen: verteilt die Pflanzen neu auf nah, mittel und fern, sobald sich die Kamera ein Stück bewegt hat */
  update(cam: PerspectiveCamera, viewHeight: number): void;
  /** Im Betrieb umstellen, ohne neu zu laden. tier: Grafikstufe. sun: Richtung zur Sonne (Welt), sunColour: Farbe mal Stärke des Durchlichts. gust: Windstärke (1 = üblich). tint: Farbton allen Laubs, etwa für Herbst oder Dürre */
  set(o: { tier?: Tier; sun?: Vector3; sunColour?: Color; gust?: number; tint?: Color }): void;
  /** Pakete dieser Arten (Nummern aus ARTEN) schon vorab laden */
  preload(arten: Iterable<number>): Promise<void>;
  /** Stand nach dem letzten Verteilen, ohne Schattenkarten: Stückzahlen je Stufe, Dreiecke, Zeichenaufrufe, geladene Pakete und ihre Größe in Bytes */
  /** Wird gerade noch etwas geladen? */
  readonly busy: boolean;
  readonly stats: { near: number; mid: number; far: number; small: number; triangles: number; calls: number; packs: string[]; bytes: number };
  dispose(): void;
};

const BUSH = 4;
const hash2 = (x: number, z: number) => ((Math.imul(Math.round(x * 4), 73856093) ^ Math.imul(Math.round(z * 4), 19349663)) >>> 0);
/** Der Wald: nimmt Plätze entgegen, lädt Pakete nach Bedarf und zeichnet jede Pflanze in der Stufe, die zu Entfernung und Grafikstufe passt.
 *  half: Bilder in halber Größe laden (Vorgabe: was die Stufe sagt). Es darf nur einen Wald je Seite geben: Kamera, Sonne und Entfernungen teilen sich alle Pflanzen */
export function forest(o: { tier: Tier; half?: boolean; /** nur für die Werkstatt: alles in dieser Stufe zeigen (0 nah, 1 mittel, 3 fern) */ only?: 0 | 1 | 3 }): Forest {
  let tier = o.tier, B = FLORA_TIERS[tier], dirty = true, dead = false, scale = 1, nearOk = false, loading = 0;
  const { EYE, SUNDIR, SUNCOL, GUST, RANGE } = uni();
  const group = new Group(), packs = new Map<PackId, PackRt>(), pending = new Map<PackId, Promise<void>>(), chunks = new Map<string, Float32Array>(), last = new Vector3(1e9, 0, 0), eye = new Vector3(), tint = new Color(1, 1, 1);
  const stats = { near: 0, mid: 0, far: 0, small: 0, triangles: 0, calls: 0, packs: [] as string[], bytes: 0 };
  const quad = (() => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]), 3)); g.setAttribute('uv', new BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; })();
  const smallScreen = () => Math.max(innerWidth, innerHeight) * Math.min(devicePixelRatio, 2) < 1300;

  // Materialien eines Pakets für die jetzige Stufe. Schwache Geräte rechnen einfacher (ohne Glanz und Relief)
  const material = (P: PackRt, name: string, level: number): Material => {
    const key = name + level; let m = P.mats.get(key); if (m) return m;
    const strong = B.normals, leaf = !name.startsWith('rinde');
    if (leaf) m = strong ? new MeshStandardMaterial({ map: P.tex.laub, normalMap: level === NEAR ? P.tex.laub_n ?? null : null, alphaTest: .5, side: DoubleSide, roughness: .58, metalness: 0, color: tint, envMapIntensity: .55 }) : new MeshLambertMaterial({ map: P.tex.laub, alphaTest: .5, side: DoubleSide, color: tint });
    else { const r = P.info.rinden[name.slice(6)], map = P.tex[name], c = new Color(...(r?.ton ?? [1, 1, 1])); if (!map) c.multiply(new Color('#6b5a4a')); m = strong ? new MeshStandardMaterial({ map: map ?? null, normalMap: P.tex[name + '_n'] ?? null, roughness: .95, metalness: 0, color: c, envMapIntensity: .4 }) : new MeshLambertMaterial({ map: map ?? null, color: c }); }
    if (leaf) (m as MeshStandardMaterial).shadowSide = DoubleSide;
    P.mats.set(key, living(m, level, B.wind, leaf, true)); return m;
  };
  const depth = (P: PackRt, name: string, level: number): Material => {
    const key = name + level; let m = P.depth.get(key); if (m) return m; const leaf = !name.startsWith('rinde');
    m = living(new MeshDepthMaterial({ depthPacking: RGBADepthPacking, ...(leaf ? { map: P.tex.laub, alphaTest: .5, side: DoubleSide } : {}) }), level, B.wind, leaf, false); P.depth.set(key, m); return m;
  };
  const dress = (P: PackRt) => {
    for (const m of [...P.mats.values(), ...P.depth.values()]) m.dispose(); P.mats.clear(); P.depth.clear();
    for (const g of P.plants) for (const s of g.slots) for (const m of s?.meshes ?? []) { const u = m.userData as { mat: string; level: number; high: boolean }; m.material = material(P, u.mat, u.level); m.customDepthMaterial = depth(P, u.mat, u.level); m.castShadow = casts(u.level, u.high); m.receiveShadow = B.shadows > 0; }
    if (P.farMesh) P.farMesh.material = farMat(P);
  };
  const casts = (level: number, high: boolean) => level === NEAR ? B.shadows >= 1 : level === MID ? B.shadows >= 2 : level === BUSH ? B.shadows >= 2 && high : false;
  const farMat = (P: PackRt) => { let m = P.mats.get('fern'); if (!m) { const nor = B.normals ? P.tex.fern_n ?? null : null; m = billboard(B.normals ? new MeshStandardMaterial({ map: P.tex.fern, alphaTest: .4, roughness: .8, metalness: 0, color: tint, envMapIntensity: .5 }) : new MeshLambertMaterial({ map: P.tex.fern, alphaTest: .4, color: tint }), nor); P.mats.set('fern', m); } return m; };

  const sized = (P: PackRt) => { const b = P.info.bytes ?? {}; let s = b.glb ?? 0; for (const k of Object.keys(P.tex)) if (P.tex[k]) s += b[(P.tex[k]!.userData as { file?: string }).file ?? ''] ?? 0; return s + (P.near === 2 ? b.nah ?? 0 : 0); };
  const pic = (file: string, color: boolean, repeat = 0) => picture(file, color, repeat).then(t => { t.userData = { file }; return t; });
  const load = (id: PackId) => { let p = pending.get(id); if (!p) { loading++; pending.set(id, p = (async () => {
    await clock(); const info = await fetch(base() + id + '.json').then(r => r.ok ? r.json() as Promise<PackInfo> : Promise.reject(new Error('Pflanzenpaket ' + id + ' fehlt')));
    const lk = (o.half ?? B.half) ? '_k' : '', fk = (o.half ?? (tier === 0 && smallScreen())) ? '_k' : '';
    const [parts, laub, fern] = await Promise.all([meshes(id, info), pic(info.laub + lk, true), info.fern ? pic(info.fern + fk, true) : undefined]); if (dead) return;
    const plants: Grown[] = info.pflanzen.map(p => ({ info: p, parts: [null, parts.get(clean(p.mittel ?? p.nah)) ?? null], slots: [null, null], far: -1, small: !p.fern })), byArt = new Map<number, number[]>();
    plants.forEach((g, i) => { g.far = g.info.fern ? i : plants.findIndex(q => q.info.art === g.info.art && q.info.fern); g.small = g.far < 0; const a = ART[g.info.art]; if (a !== undefined) byArt.set(a, [...(byArt.get(a) ?? []), i]); });
    packs.set(id, { id, info, plants, byArt, tex: { laub, fern }, mats: new Map(), depth: new Map(), near: 0, half: [!!lk, !!fk && !!info.fern], farMesh: null, farN: 0, farCap: 0, farTris: 0 }); dirty = true; strengthen();
  })().catch(e => { console.warn(e); }).finally(() => { loading--; })); } return p; };
  /** Starke Geräte holen nach: volle Netze, Rinde und Relief. Bis alles da ist, zeigt die mittlere Stufe den Baum */
  const strengthen = () => { for (const P of packs.values()) { if (!B.normals || P.near) continue; P.near = 1; loading++; const I = P.info;
    const big = o.half ? [null, null] : [P.half[0] ? pic(I.laub, true) : null, P.half[1] && I.fern ? pic(I.fern, true) : null]; // wer schwach angefangen hat, bekommt jetzt die großen Bilder
    Promise.all([I.nah ? meshes(I.nah, I) : null, pic(I.laub + '_n', false), I.fern ? pic(I.fern + '_n', false) : undefined, Promise.all(big), ...Object.entries(I.rinden).flatMap(([k, r]) => [pic(r.bild, true, I.uvk).then(t => { P.tex['rinde_' + k] = t; }), pic(r.bild + '_n', false, I.uvk).then(t => { P.tex['rinde_' + k + '_n'] = t; })])]).then(([parts, ln, fn, [laub, fern]]) => {
      if (dead) return; P.tex.laub_n = ln; P.tex.fern_n = fn; if (laub) { P.tex.laub?.dispose(); P.tex.laub = laub; P.half[0] = false; } if (fern) { P.tex.fern?.dispose(); P.tex.fern = fern; P.half[1] = false; } if (parts) for (const g of P.plants) if (g.info.mittel) g.parts[0] = parts.get(clean(g.info.nah)) ?? null; P.near = 2; dress(P); dirty = true;
    }).catch(e => { console.warn(e); P.near = 2; }).finally(() => { loading--; }); } };

  const slot = (P: PackRt, g: Grown, lv: 0 | 1, level: number, need: number): Slot => {
    const s = g.slots[lv]; if (s && s.cap >= need) return s;
    const cap = Math.max(8, 2 ** Math.ceil(Math.log2(need * 1.25))), im = new InstancedBufferAttribute(new Float32Array(cap * 16), 16), ic = new InstancedBufferAttribute(new Float32Array(cap * 3), 3); im.setUsage(DynamicDrawUsage); ic.setUsage(DynamicDrawUsage);
    if (s) for (const m of s.meshes) { group.remove(m); m.dispose(); }
    const high = g.info.h > 1, meshes = g.parts[lv]!.map(part => { const m = new InstancedMesh(part.geo, material(P, part.mat, level), cap); m.instanceMatrix = im; if (!part.mat.startsWith('rinde')) m.instanceColor = ic; m.frustumCulled = false; m.userData = { mat: part.mat, level, high, tris: part.tris }; m.customDepthMaterial = depth(P, part.mat, level); m.castShadow = casts(level, high); m.receiveShadow = B.shadows > 0; group.add(m); return m; });
    return g.slots[lv] = { meshes, im, ic, n: 0, cap };
  };
  const farRoom = (P: PackRt, need: number) => {
    if (P.farMesh && P.farCap >= need) return; const cap = Math.max(64, 2 ** Math.ceil(Math.log2(need * 1.25))), g = new InstancedBufferGeometry(); g.setAttribute('position', quad.getAttribute('position')); g.setAttribute('normal', quad.getAttribute('normal')); g.setAttribute('uv', quad.getAttribute('uv')); g.setIndex(quad.getIndex());
    for (const [n, k] of [['aSpot', 4], ['aBox', 4], ['aDim', 4]] as const) { const a = new InstancedBufferAttribute(new Float32Array(cap * k), k); a.setUsage(DynamicDrawUsage); g.setAttribute(n, a); }
    if (P.farMesh) { group.remove(P.farMesh); P.farMesh.geometry.dispose(); } const m = new Mesh(g, farMat(P)); m.frustumCulled = false; m.receiveShadow = false; m.castShadow = false; group.add(m); P.farMesh = m; P.farCap = cap;
  };

  // Entfernungen: was die Stufe erlaubt, und enger, wenn mehr Pflanzen dastehen als das Budget trägt
  const limit = (sorted: number[], from: number, reach: number, cap: number) => { let n = from; while (n < sorted.length && sorted[n] < reach) n++; return n - from > cap ? sorted[from + cap] : reach; };
  function sort() {
    const N = B.near * scale, M = B.mid * scale, F = B.far * Math.max(1, scale), S = B.small * scale, trees: number[] = [], smalls: number[] = [], kind = new Map<number, [PackRt, number[], boolean, boolean] | null>();
    const who = (a: number) => { let k = kind.get(a); if (k === undefined) { const A = ARTEN[a], P = A ? packs.get(A.paket) : undefined, v = P?.byArt.get(a); k = P && v ? [P, v, P.plants[v[0]].small, (P.plants[v[0]].info.weit ?? 1) > 1] : null; kind.set(a, k); } return k; };
    for (const sp of chunks.values()) for (let i = 0; i < sp.length; i += SPOT) { const k = who(sp[i + 3]); if (!k) continue; const d = Math.hypot(sp[i] - eye.x, sp[i + 2] - eye.z); if (k[2]) { const e = k[3] ? d / 3 : d; if (e < S) smalls.push(e); } else if (d < F) trees.push(d); }
    trees.sort((a, b) => a - b); smalls.sort((a, b) => a - b);
    nearOk = N > 0 && [...packs.values()].every(P => P.near === 2 || !P.info.nah);
    const tN = o.only !== undefined ? (o.only === 0 && nearOk ? 1e7 : 0) : nearOk ? limit(trees, 0, N, B.maxNear) : 0; let i0 = 0; while (i0 < trees.length && trees[i0] < tN) i0++;
    const tM = o.only !== undefined ? (o.only === 3 ? 0 : 2e7) : Math.max(tN, limit(trees, i0, M, B.maxMid)); let i1 = i0; while (i1 < trees.length && trees[i1] < tM) i1++;
    const tF = o.only !== undefined ? 4e7 : Math.max(tM, limit(trees, i1, F, B.maxFar)), tS = limit(smalls, 0, S, B.maxSmall), bN = Math.max(2.5, tN * .08), bM = Math.max(4, tM * .06);
    RANGE[NEAR].value.set(-2, -1, tN - bN, tN); RANGE[MID].value.set(tN > 0 ? tN - bN : -2, tN > 0 ? tN : -1, tM - bM, tM); RANGE[FAR].value.set(tM - bM, tM, tF * .9, tF); RANGE[SMALL].value.set(-2, -1, tS * .6, tS); RANGE[BUSH].value.set(-2, -1, tS * 3 * .75, tS * 3);
    // 1. zählen, 2. Platz schaffen, 3. füllen
    for (const P of packs.values()) { P.farN = 0; for (const g of P.plants) for (const s of g.slots) if (s) s.n = 0; }
    const count = new Map<Grown, [number, number]>(), farNeed = new Map<PackRt, number>();
    const each = (fn: (P: PackRt, g: Grown, sp: Float32Array, i: number, near: boolean, mid: boolean, far: boolean) => void) => {
      for (const sp of chunks.values()) for (let i = 0; i < sp.length; i += SPOT) {
        const k = who(sp[i + 3]); if (!k) continue; const [P, v, small, bush] = k, x = sp[i], z = sp[i + 2], d = Math.hypot(x - eye.x, z - eye.z), g = P.plants[v[hash2(x, z) % v.length]];
        if (small) { if ((bush ? d / 3 : d) < tS) fn(P, g, sp, i, false, true, false); continue; }
        if (d >= tF) continue; const near = d < tN && !!g.parts[0], mid = d < tM && (!near || d > tN - bN), far = d > tM - bM && g.far >= 0;
        fn(P, g, sp, i, near, mid && !!g.parts[1], far);
      }
    };
    each((P, g, _sp, _i, near, mid, far) => { let c = count.get(g); if (!c) count.set(g, c = [0, 0]); if (near) c[0]++; if (mid) c[1]++; if (far) farNeed.set(P, (farNeed.get(P) ?? 0) + 1); });
    for (const [g, c] of count) { const P = packs.get(ARTEN[ART[g.info.art]].paket)!; if (c[0]) slot(P, g, 0, NEAR, c[0]); if (c[1]) slot(P, g, 1, g.small ? ((g.info.weit ?? 1) > 1 ? BUSH : SMALL) : MID, c[1]); }
    for (const [P, n] of farNeed) farRoom(P, n);
    stats.near = stats.mid = stats.far = stats.small = stats.triangles = stats.calls = 0;
    each((P, g, sp, i, near, mid, far) => {
      const x = sp[i], y = sp[i + 1], z = sp[i + 2], s = sp[i + 4] || 1, yaw = sp[i + 5], tone = 1 + sp[i + 6] * .13, dry = sp[i + 7], T = g.info.ton, r = T[0] * tone * (1 + dry * .38), gr = T[1] * tone * (1 + dry * .04), b = T[2] * tone * (1 - dry * .45), c = Math.cos(yaw) * s, n = Math.sin(yaw) * s;
      for (const lv of [0, 1] as const) { if (lv ? !mid : !near) continue; const S = g.slots[lv]!, a = S.im.array as Float32Array, q = S.n * 16, col = S.ic.array as Float32Array; a[q] = c; a[q + 1] = 0; a[q + 2] = -n; a[q + 3] = 0; a[q + 4] = 0; a[q + 5] = s; a[q + 6] = 0; a[q + 7] = 0; a[q + 8] = n; a[q + 9] = 0; a[q + 10] = c; a[q + 11] = 0; a[q + 12] = x; a[q + 13] = y; a[q + 14] = z; a[q + 15] = 1; col[S.n * 3] = r; col[S.n * 3 + 1] = gr; col[S.n * 3 + 2] = b; S.n++; }
      if (far) { const f = P.plants[g.far].info, fb = f.fern!, k = s * g.info.h / f.h, ge = P.farMesh!.geometry, q = P.farN * 4, A = ge.getAttribute('aSpot').array as Float32Array, X = ge.getAttribute('aBox').array as Float32Array, D = ge.getAttribute('aDim').array as Float32Array;
        A[q] = x; A[q + 1] = y; A[q + 2] = z; A[q + 3] = yaw; X[q] = fb.uv[0]; X[q + 1] = fb.uv[1]; X[q + 2] = fb.uv[2] - fb.uv[0]; X[q + 3] = fb.uv[3] - fb.uv[1]; D[q] = fb.w * k; D[q + 1] = fb.h * k; D[q + 2] = tone; D[q + 3] = dry; P.farN++; }
    });
    for (const P of packs.values()) {
      for (const g of P.plants) g.slots.forEach((s, lv) => { if (!s) return; for (const m of s.meshes) { m.count = s.n; m.visible = s.n > 0; if (s.n) { stats.calls++; stats.triangles += s.n * (m.userData as { tris: number }).tris; } } if (s.n) { s.im.needsUpdate = true; s.ic.needsUpdate = true; s.im.clearUpdateRanges(); s.im.addUpdateRange(0, s.n * 16); s.ic.clearUpdateRanges(); s.ic.addUpdateRange(0, s.n * 3); if (lv === 0) stats.near += s.n; else if (g.small) stats.small += s.n; else stats.mid += s.n; } });
      if (P.farMesh) { const ge = P.farMesh.geometry as InstancedBufferGeometry; ge.instanceCount = P.farN; P.farMesh.visible = P.farN > 0; if (P.farN) { for (const n of ['aSpot', 'aBox', 'aDim']) { const a = ge.getAttribute(n) as InstancedBufferAttribute; a.needsUpdate = true; a.clearUpdateRanges(); a.addUpdateRange(0, P.farN * 4); } stats.calls++; stats.triangles += P.farN * 2; stats.far += P.farN; } }
    }
    stats.packs = [...packs.keys()]; stats.bytes = [...packs.values()].reduce((s, P) => s + sized(P), 0);
  }

  return {
    group, stats, get busy() { return loading > 0; },
    put(key, spots) { chunks.set(key, spots); dirty = true; const need = new Set<PackId>(); for (let i = 3; i < spots.length; i += SPOT) { const a = ARTEN[spots[i]]; if (a) need.add(a.paket); } for (const id of need) void load(id); },
    drop(key) { if (chunks.delete(key)) dirty = true; },
    update(cam, viewHeight) {
      cam.getWorldPosition(EYE.value); eye.copy(EYE.value); group.worldToLocal(eye);
      const k = Math.min(1.7, Math.max(.55, viewHeight / 1080 * Math.tan(27.5 * Math.PI / 180) / Math.tan(cam.fov * Math.PI / 360))); if (Math.abs(k - scale) > .04) { scale = k; dirty = true; }
      if (!dirty && eye.distanceToSquared(last) < Math.max(1.5, B.mid * .03) ** 2) return; dirty = false; last.copy(eye); sort();
    },
    set(s) {
      if (s.sun) SUNDIR.value.copy(s.sun).normalize(); if (s.sunColour) SUNCOL.value.copy(s.sunColour); if (s.gust !== undefined) GUST.value = s.gust;
      if (s.tint) { tint.copy(s.tint); for (const P of packs.values()) for (const [k, m] of P.mats) if (!k.startsWith('rinde')) (m as MeshLambertMaterial).color.copy(tint); }
      if (s.tier !== undefined && s.tier !== tier) { tier = s.tier; B = FLORA_TIERS[tier]; for (const P of packs.values()) dress(P); strengthen(); dirty = true; }
    },
    preload(arten) { const need = new Set<PackId>(); for (const a of arten) if (ARTEN[a]) need.add(ARTEN[a].paket); return Promise.all([...need].map(load)).then(() => undefined); },
    dispose() { dead = true; for (const P of packs.values()) { for (const m of [...P.mats.values(), ...P.depth.values()]) m.dispose(); for (const t of Object.values(P.tex)) t?.dispose(); for (const g of P.plants) { for (const s of g.slots) for (const m of s?.meshes ?? []) m.dispose(); for (const ps of g.parts) for (const p of ps ?? []) p.geo.dispose(); } P.farMesh?.geometry.dispose(); } group.clear(); quad.dispose(); packs.clear(); chunks.clear(); },
  };
}

// ---------- Was wo wächst: Daten für das Verteilen im Hintergrund (ohne three, nur Zahlen) ----------
/** [Nummer der Art, Gewicht] */
export type Share = [art: number, weight: number];
export type FloraMix = {
  /** Bäume in Wald und freier Landschaft */ wood: Share[]; /** Bäume an Straßen, in Parks und Gärten */ town: Share[]; /** Büsche */ shrubs: Share[]; /** Kleines am Boden */ ground: Share[]; /** am Ufer */ shore: Share[];
  /** Bäume je Hektar: im Wald, auf offenem Land (Wiese, Feld, Ödland), in Parks, in bebautem Gebiet */ trees: [wood: number, open: number, park: number, town: number];
  /** Büsche je Hektar: im Wald, auf offenem Land. Kleines je 100 m²: im Wald, auf offenem Land */ bushes: [number, number]; small: [number, number];
  /** Wie vergilbt das Laub ist, 0 bis 1: als Dürre in jeden Platz schreiben */ dry: number;
  /** Höhe über dem Meer, ab der hier keine Bäume mehr stehen */ line: number;
};
/** Baumgrenze in Metern über dem Meer nach Breitengrad: Tropen und Himalaya knapp 4000, Alpen gut 2100, Lappland wenige hundert */
export function treeLine(lat: number): number {
  const a = Math.abs(lat), l = (x: number, a0: number, a1: number, v0: number, v1: number) => v0 + (v1 - v0) * Math.min(1, Math.max(0, (x - a0) / (a1 - a0)));
  return a <= 28 ? 3900 : a <= 46 ? l(a, 28, 46, 3900, 2150) : a <= 62 ? l(a, 46, 62, 2150, 1000) : l(a, 62, 71, 1000, 0);
}
type Base = { wood: string; town: string; shrubs: string; ground: string; shore?: string; trees: [number, number, number, number]; dry?: number };
// Schreibweise: "art gewicht, art gewicht". Reihenfolge wie STYLES in worldstyle.ts
const TEMPERATE_GROUND = 'grasbusch 2, blume 2, farn 1', SHORE = 'schilf 4, busch 1.5, grasbusch 1';
const BASE: Base[] = [
  /* 0 Mitteleuropa */ { wood: 'buche 4, eiche 3, fichte 3, kiefer 1.5, birke 1.5, tanne 1, linde .5', town: 'linde 3, platane 2.5, eiche 1, birke 1, pappel .7, buche .5', shrubs: 'busch 3, hecke 1', ground: TEMPERATE_GROUND, trees: [320, 6, 60, 26] },
  /* 1 Mittelmeer */ { wood: 'pinie 3, olive 2, zypresse 1.5, eiche 1.5', town: 'platane 2, pinie 2, zypresse 2, olive 1.5, dattelpalme .6', shrubs: 'busch 2, wuestenbusch 1', ground: 'trockengras 2, blume 1, grasbusch 1', trees: [170, 5, 45, 20], dry: .25 },
  /* 2 Venedig */ { wood: 'pinie 2, pappel 1.5, eiche 1, zypresse 1', town: 'platane 2, pinie 1.5, linde 1, zypresse 1', shrubs: 'busch 2, hecke 1', ground: 'grasbusch 2, blume 1', trees: [140, 4, 40, 9], dry: .1 },
  /* 3 Kykladen */ { wood: 'olive 3, pinie 1, zypresse 1', town: 'olive 2, zypresse 1, dattelpalme .5, eukalyptus .3', shrubs: 'wuestenbusch 3, busch 1', ground: 'trockengras 3, blume .5', trees: [60, 2, 25, 7], dry: .5 },
  /* 4 Alpen */ { wood: 'fichte 6, tanne 2.5, buche 1, kiefer 1, birke .5', town: 'linde 1, birke 1, fichte 1.5, eiche .3', shrubs: 'busch 1.5, latsche .5', ground: 'blume 3, grasbusch 2, farn 1', trees: [380, 8, 50, 18] },
  /* 5 Nordwesteuropa */ { wood: 'eiche 4, buche 3, birke 2, kiefer 1.5, fichte 1', town: 'platane 3, linde 2.5, eiche 1.5, birke 1', shrubs: 'hecke 2.5, busch 2', ground: 'farn 2, grasbusch 2, blume 1.5', trees: [300, 7, 60, 24] },
  /* 6 Norden */ { wood: 'fichte 4.5, kiefer 4, birke 3', town: 'birke 3, linde 1.5, kiefer 1, fichte 1', shrubs: 'busch 1.5', ground: 'farn 1.5, grasbusch 2, blume 1', trees: [420, 10, 60, 22] },
  /* 7 Japan */ { wood: 'tanne 2.5, bambus 2, ahorn 2, schwarzkiefer 1.5, fichte 1, buche 1, kirsche 1', town: 'kirsche 3, linde 1.5, ahorn 1.5, schwarzkiefer 1.5, bambus .7', shrubs: 'busch 2, hecke 2', ground: 'farn 2.5, grasbusch 1, blume .7', trees: [450, 8, 70, 22] },
  /* 8 Nordamerika */ { wood: 'eiche 2.5, kiefer 2.5, fichte 2, tanne 1.5, birke 1.5, buche 1, linde .5', town: 'platane 2, eiche 2, linde 2, birke .7, kiefer .7, dattelpalme .5', shrubs: 'busch 2.5', ground: 'grasbusch 2.5, blume 1.5, farn 1', trees: [330, 7, 55, 26] },
  /* 9 Tropen */ { wood: 'tropenbaum 5, kokospalme 2, banane 1.5', town: 'kokospalme 3, tropenbaum 2, banane 1.5, dattelpalme .5', shrubs: 'busch 2, banane 1.5', ground: 'farn 3, grasbusch 2, blume 1', trees: [520, 12, 80, 26] },
  /* 10 Wüste */ { wood: 'akazie 1', town: 'dattelpalme 4, akazie 1, eukalyptus .7', shrubs: 'wuestenbusch 4, kaktus 1', ground: 'trockengras 1', trees: [0, .25, 18, 7], dry: .7 },
  /* 11 Welt */ { wood: 'eiche 2, kiefer 2, eukalyptus 1.5, pappel 1, birke 1, zypresse .5', town: 'platane 2, linde 1.5, eukalyptus 1, pappel 1, kiefer .7', shrubs: 'busch 2', ground: 'grasbusch 2, blume 1, trockengras 1', trees: [240, 5, 45, 20], dry: .15 },
  /* 12 Ostasien */ { wood: 'kiefer 2.5, bambus 2.5, tanne 1.5, eiche 1.5, birke 1.5, buche 1, ahorn 1, tropenbaum 1', town: 'platane 3, pappel 1.5, linde 1, kirsche 1, schwarzkiefer 1, tropenbaum 2, dattelpalme .8, bambus .8', shrubs: 'busch 2, hecke 2', ground: 'farn 2, grasbusch 1.5, blume 1', trees: [380, 7, 65, 24] },
  /* 13 Lateinamerika */ { wood: 'tropenbaum 4, eukalyptus 2, kokospalme 2, banane 1.5, kiefer 1, pappel 1', town: 'tropenbaum 2.5, platane 2, dattelpalme 1.5, kokospalme 1.5, eukalyptus 1.5, pappel 1, banane 1', shrubs: 'busch 2, banane 1, kaktus .3', ground: 'grasbusch 2, farn 2, blume 1', trees: [420, 8, 60, 22], dry: .1 },
  /* 14 Japan, alte Viertel */ { wood: 'tanne 2.5, bambus 2.5, ahorn 2.5, schwarzkiefer 1.5, kirsche 1, buche 1', town: 'kirsche 3, schwarzkiefer 2.5, ahorn 2.5, bambus 1.2', shrubs: 'hecke 2, busch 2', ground: 'farn 2.5, grasbusch 1, blume .7', trees: [450, 8, 80, 16] },
  /* 15 Paris */ { wood: 'eiche 3, buche 2.5, birke 1, kiefer .5', town: 'platane 5, linde 2.5, buche 1, pappel .5', shrubs: 'hecke 2.5, busch 1.5', ground: TEMPERATE_GROUND, trees: [300, 5, 70, 26] },
  /* 16 Osteuropa */ { wood: 'kiefer 3.5, birke 3.5, fichte 3, eiche 1.5, linde 1, pappel 1', town: 'linde 3, pappel 2.5, birke 2, platane .5, fichte .5', shrubs: 'busch 2.5', ground: TEMPERATE_GROUND, trees: [380, 6, 60, 24] },
  /* 17 Südostasien */ { wood: 'tropenbaum 5, kokospalme 2.5, banane 2', town: 'kokospalme 3, tropenbaum 2.5, banane 1.5', shrubs: 'busch 2, banane 1', ground: 'farn 3, grasbusch 2', trees: [550, 14, 85, 28] },
  /* 18 Südasien */ { wood: 'tropenbaum 3, kokospalme 2, akazie 1.5, eukalyptus 1.5, bambus 1, dattelpalme .7', town: 'tropenbaum 3, kokospalme 1.5, eukalyptus 1, akazie 1, dattelpalme .5', shrubs: 'busch 2, wuestenbusch .7', ground: 'grasbusch 2, trockengras 1.5', trees: [220, 8, 55, 20], dry: .25 },
  /* 19 Afrika */ { wood: 'akazie 5, eukalyptus 1, tropenbaum 1, dattelpalme .3', town: 'akazie 2, eukalyptus 2, tropenbaum 1.5, kokospalme 1, banane 1, zypresse .5', shrubs: 'busch 1.5, wuestenbusch 1.5', ground: 'trockengras 3, grasbusch 1.5', trees: [70, 5, 35, 14], dry: .4 },
  /* 20 Anden */ { wood: 'eukalyptus 3, kiefer 1.2, zypresse .6', town: 'eukalyptus 2.5, kiefer 1, zypresse 1, pappel .7', shrubs: 'wuestenbusch 2, kaktus .6, busch .6', ground: 'trockengras 3, grasbusch 1', trees: [55, 2, 25, 8], dry: .45 },
  /* 21 Himalaya */ { wood: 'kiefer 3, tanne 2.5, fichte 1.5, eiche 1.5, birke 1, bambus .7, ahorn .5', town: 'pappel 2, kiefer 1.5, birke .5', shrubs: 'busch 1.5, latsche 1', ground: 'grasbusch 2, blume 1.5, farn .7', trees: [280, 4, 30, 10], dry: .1 },
];
const shares = (s: string): Share[] => s.split(',').map(p => p.trim().split(' ')).filter(p => ART[p[0]] !== undefined).map(p => [ART[p[0]], +p[1]]);
const CONIFER = new Set(['fichte', 'tanne', 'kiefer', 'birke', 'latsche', 'schwarzkiefer']);
/** Welche Pflanzen an einem Ort wachsen. style: Nummer aus worldstyle.ts (styleOf). high: Höhe über dem Meer. arid: der Boden ist laut Luftbild trocken.
 *  Regeln obendrauf: keine Bäume über der Baumgrenze (kurz darunter nur noch Nadelbäume, Birken und Latschen), keine Bäume in echter Wüste außer Palmen und Akazien bei Häusern,
 *  Kokospalmen und Bananen nur im warmen Tiefland, Dattelpalmen nur bis zum 44. Breitengrad, Kakteen nur in Amerika, Bambus nicht im Hochgebirge */
export function floraMix(style: number, o: { lat: number; lon?: number; high: number; arid?: boolean }): FloraMix {
  const b = BASE[style] ?? BASE[11], a = Math.abs(o.lat), line = treeLine(o.lat), near = o.high > line - 350, above = o.high > line, lon = o.lon ?? 0;
  const ok = ([n]: Share) => { const k = ARTEN[n].key;
    if (above && k !== 'latsche') return ARTEN[n].art !== 'baum' && k !== 'banane' && k !== 'kaktus' && k !== 'hecke' && k !== 'schilf' && k !== 'farn';
    if (near && ARTEN[n].art === 'baum' && !CONIFER.has(k)) return false;
    if (k === 'kokospalme') return a < 26 && o.high < 500; if (k === 'banane') return a < 30 && o.high < 1800; if (k === 'tropenbaum') return a < 31 && o.high < 2400;
    if (k === 'dattelpalme') return a < 44 && o.high < 1300; if (k === 'kaktus') return lon < -30; if (k === 'bambus') return o.high < 2600 && a < 42; if (k === 'buche') return o.high < 1500; if (k === 'eiche' || k === 'linde' || k === 'platane') return o.high < 1900 || a < 30;
    if (k === 'olive' || k === 'pinie') return o.high < 1100; if (k === 'eukalyptus') return o.high < 3700; if (k === 'latsche') return o.high > line - 700; return true; };
  const pick = (s: string) => shares(s).filter(ok);
  let wood = pick(b.wood), town = pick(b.town), shrubs = pick(b.shrubs), ground = pick(b.ground), trees = [...b.trees] as FloraMix['trees'], dry = b.dry ?? 0, bushes: [number, number] = [70, 8], small: [number, number] = [3, 6];
  // Bergwald in gemäßigten Breiten: je höher, desto mehr Nadelbäume
  if (!above && o.high > 900 && a > 30 && wood.some(([n]) => ARTEN[n].key === 'fichte')) wood = wood.map(([n, w]) => [n, w * (ARTEN[n].key === 'fichte' || ARTEN[n].key === 'tanne' ? 1 + (o.high - 900) / 300 : 1)] as Share);
  // Afrika: am Äquator Regenwald statt Savanne; im Hochland Eukalyptus und Bananen
  if (style === 19 && a < 7 && o.high < 1300 && !o.arid) { wood = pick('tropenbaum 5, banane 2, kokospalme 1, akazie .5'); trees = [480, 10, 70, 22]; dry = .05; ground = pick('farn 3, grasbusch 2'); }
  else if (style === 19 && o.high > 1500) { wood = pick('eukalyptus 3, akazie 2, zypresse 1, banane 1.5'); trees = [160, 6, 45, 18]; dry = .2; }
  // Lateinamerika: im Hochland Eukalyptus und Kiefern, südlich der Tropen Platanen und Pappeln
  if (style === 13 && o.high > 1200) { wood = pick('eukalyptus 3, kiefer 1.5, tropenbaum 1.5, zypresse .7'); trees = [220, 6, 50, 18]; }
  else if (style === 13 && a > 24) { wood = pick('eukalyptus 2.5, pappel 2, kiefer 1.5, tropenbaum 1'); town = pick('platane 3, tropenbaum 1.5, dattelpalme 1.5, eukalyptus 1, pappel 1'); trees = [200, 5, 55, 22]; }
  // Trockener Boden außerhalb der Wüstengegenden: lichter, vergilbt, dazu Akazie und Eukalyptus
  if (o.arid && style !== 10) { wood = [...wood.map(([n, w]) => [n, w * .5] as Share), ...pick('akazie 2, eukalyptus 1.5')]; trees = [trees[0] * .2, trees[1] * .3, trees[2] * .6, trees[3] * .6]; dry = Math.max(dry, .6); shrubs = [...shrubs, ...pick('wuestenbusch 3, kaktus .7')]; ground = pick('trockengras 3, grasbusch .5'); bushes = [25, 12]; small = [1.5, 3]; }
  if (style === 10) { bushes = [0, 9]; small = [0, 1.2]; }
  if (near && !above) { const k = Math.max(.15, (line - o.high) / 350); trees = [trees[0] * k, trees[1] * k, trees[2] * k, trees[3] * k]; }
  if (above) { wood = []; town = []; trees = [0, 0, 0, 0]; bushes = o.high < line + 250 ? [0, 30] : [0, 0]; small = o.high < line + 900 ? [0, 5] : [0, 0]; }
  return { wood, town, shrubs, ground, shore: pick(b.shore ?? SHORE), trees, bushes, small, dry, line };
}

// Leben in der 3D-Welt: Passanten auf Gassen, Gehwegen und Plätzen und Boote auf dem Wasser.
// Alle Menschen einer Sorte laufen in einem Zeichenaufruf: die Lage der Knochen je Bild steht in einer Textur (aus scripts/blender/leben_leute.py),
// jeder Mensch liest daraus seine eigene Haltung. So kosten achtzig Passanten kaum mehr als einer. Boote kommen aus scripts/blender/leben_boote.py.
// Die Welt liefert nur Linien (Wege, Wasser, die eigene Strecke) und eine Höhenfunktion; mehr braucht das Leben nicht.
import { BufferAttribute, BufferGeometry, DataTexture, DoubleSide, DynamicDrawUsage, Group, HalfFloatType, InstancedBufferAttribute, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshDepthMaterial, MeshStandardMaterial, NearestFilter, PlaneGeometry, Quaternion, RGBADepthPacking, RGBAFormat, SRGBColorSpace, TextureLoader, Vector3, type Camera, type Material, type Texture } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { Tier } from './worldtier';

/** platz: Fläche (geschlossener Ring), gasse: Fußgängergasse, promenade: Uferweg, gehweg: Streifen neben einer Straße (off = Abstand zur Straßenmitte), weg: Parkweg, pfad: Wanderweg */
export type WayKind = 'platz' | 'gasse' | 'promenade' | 'gehweg' | 'weg' | 'pfad';
/** pts: x, z in Metern. width: begehbare Breite. off: bei gehweg der Abstand der Streifenmitte von der Linie (Menschen gehen auf beiden Seiten). busy: 0..3, wie belebt (1 = üblich) */
export type LifeWay = { pts: ArrayLike<number>; kind: WayKind; width: number; off?: number; busy?: number };
export type WaterLine = { pts: ArrayLike<number>; width: number; kind: 'kanal' | 'fluss' | 'see' | 'meer' | 'hafen' | 'teich'; /** Höhe der Wasserfläche */ y?: number; /** Liegeplätze nur links (-1), nur rechts (1) oder an beiden Ufern (0) */ bank?: -1 | 0 | 1; busy?: number };
/** Wellen: Hebung in Metern, Nicken und Rollen im Bogenmaß an einer Stelle */
export type Bob = (x: number, z: number, time: number) => { y: number; pitch: number; roll: number };
export type LifeOpts = { tier: Tier; /** Nummer aus worldstyle.ts */ style: number; /** Uhrzeit in Stunden, bestimmt wie viel los ist */ time?: number; lat?: number; lon?: number; seed?: number; bob?: Bob; base?: string; anisotropy?: number };
export type Rider = { x: number; z: number };

/** Was jede Stufe zeigt. people: höchstens so viele Passanten, reach: bis in diese Entfernung, near: bis hierhin das feine Netz, sorts: verschiedene Menschen (je einer ein Zeichenaufruf und ein Download),
 *  shadow: 0 nur ein dunkler Fleck am Boden, 1 nahe werfen Schatten, 2 alle. boats: höchstens so viele Boote, water: bis in diese Entfernung, crew: Menschen in Booten */
export const LIFE: Record<Tier, { people: number; reach: number; near: number; sorts: number; shadow: 0 | 1 | 2; boats: number; water: number; crew: boolean }> = {
  0: { people: 0, reach: 0, near: 0, sorts: 0, shadow: 0, boats: 4, water: 140, crew: false },
  1: { people: 10, reach: 55, near: 14, sorts: 5, shadow: 0, boats: 8, water: 220, crew: true },
  2: { people: 36, reach: 90, near: 26, sorts: 10, shadow: 1, boats: 14, water: 320, crew: true },
  3: { people: 72, reach: 130, near: 42, sorts: 14, shadow: 2, boats: 24, water: 450, crew: true },
};
// Wie belebt eine Weltgegend ist (Reihenfolge wie STYLES in worldstyle.ts) und wie viele Menschen auf 100 m Weg kommen
const STYLE_BUSY = [1, 1.2, 1.9, 1.1, .25, 1, .7, 1.6, .9, 1, .12, .8, 1.6, 1.2, 1.4, 1.5, .9, 1.4, 1.7, 1.1, .5, .4];
const PER_100M: Record<WayKind, number> = { platz: 0, gasse: 4.2, promenade: 3.6, gehweg: 2.4, weg: 1.1, pfad: .14 }, PER_100M2 = 1.5;
const dayFactor = (h: number) => h < 5.5 ? .06 : h < 8 ? .2 + (h - 5.5) * .32 : h < 20 ? 1 : h < 23.5 ? 1 - (h - 20) * .25 : .1;

/** Ruhiges Wasser steht nie ganz still: Vorgabe, wenn die Welt keine eigene Wellenfunktion mitgibt */
export const calmBob: Bob = (x, z, t) => { const a = x * .31 + z * .17; return { y: Math.sin(t * .9 + a) * .022 + Math.sin(t * .53 + a * 1.7) * .014, pitch: Math.sin(t * .7 + a * 1.3) * .01, roll: Math.sin(t * 1.1 + a * .7) * .028 }; };

type Clip = { start: number; n: number; dur: number; v: number };
type Lod = { v: number; t: number; pos: number[]; nrm: number[]; uv: number[]; bw: number[]; idx: number[] };
type Head = { id: string; sex: string; h: number; bones: number; frames: number; clips: Record<string, Clip>; lod: { nah: Lod; fern: Lod }; mat: number[] };
type Listed = { id: string; sex: string; tags: string[] };
type Sort = { id: string; sex: string; tags: string[]; h: number; clips: Record<string, Clip>; near: InstancedMesh; far: InstancedMesh; tris: [number, number]; map: Texture; bones: DataTexture; mats: Material[]; half: boolean; weight: number };
type BoatInfo = { len: number; wide: number; tris: number; rough: number; speed: number; crew: { p: number[]; yaw?: number; clip: string; opt?: boolean }[]; oar?: { p: number[]; swing: number } };
type BoatSort = { info: BoatInfo; mesh: InstancedMesh; oar: InstancedMesh | null; fade: InstancedBufferAttribute; oarFade: InstancedBufferAttribute | null };

const CAP = 112, CELL = 12, UP = new Vector3(0, 1, 0), AX = new Vector3(1, 0, 0), AZ = new Vector3(0, 0, 1);
const SKIN = `uniform sampler2D uBones; attribute vec4 aBone; attribute vec4 aAnim; varying float vFade;
mat4 lifeBone(float b, float f) { int x = int(b + .5) * 3; int y = int(f + .5); vec4 p = texelFetch(uBones, ivec2(x, y), 0), q = texelFetch(uBones, ivec2(x + 1, y), 0), r = texelFetch(uBones, ivec2(x + 2, y), 0); return mat4(p.x, q.x, r.x, 0., p.y, q.y, r.y, 0., p.z, q.z, r.z, 0., p.w, q.w, r.w, 1.); }
mat4 lifeSkin() { float w = aBone.z / 255.; mat4 a = lifeBone(aBone.x, aAnim.x) * w + lifeBone(aBone.y, aAnim.x) * (1. - w); mat4 b = lifeBone(aBone.x, aAnim.y) * w + lifeBone(aBone.y, aAnim.y) * (1. - w); return a * (1. - aAnim.z) + b * aAnim.z; }
`;
// Ein- und Ausblenden ohne Durchsicht: Bildpunkte fallen nach einem festen Muster weg
const FADE = 'if (vFade < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard;\n#include <clipping_planes_fragment>';

function skinned<M extends Material>(m: M, bones: DataTexture, depth: boolean): M {
  m.onBeforeCompile = s => { s.uniforms.uBones = { value: bones };
    s.vertexShader = SKIN + (depth ? s.vertexShader.replace('#include <begin_vertex>', 'mat4 lifeM = lifeSkin(); vFade = aAnim.w; vec3 transformed = (lifeM * vec4(position, 1.)).xyz;')
      : s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nmat4 lifeM = lifeSkin(); vFade = aAnim.w; objectNormal = mat3(lifeM) * objectNormal;').replace('#include <begin_vertex>', 'vec3 transformed = (lifeM * vec4(position, 1.)).xyz;'));
    s.fragmentShader = 'varying float vFade;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADE); };
  m.customProgramCacheKey = () => 'leben' + (depth ? 'T' : 'F'); return m;
}
function faded<M extends Material>(m: M): M {
  m.onBeforeCompile = s => { s.vertexShader = 'attribute float aFade; varying float vFade;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvFade = aFade;'); s.fragmentShader = 'varying float vFade;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADE); };
  m.customProgramCacheKey = () => 'lebenboot'; return m;
}

async function loadSort(base: string, p: Listed, half: boolean, aniso: number): Promise<Sort> {
  const [buf, map] = await Promise.all([fetch(base + p.id + '.bin').then(r => { if (!r.ok) throw new Error('Passant fehlt: ' + p.id); return r.arrayBuffer(); }), new TextureLoader().loadAsync(base + p.id + (half ? '.h.webp' : '.webp'))]);
  const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))) as Head, at = 4 + n;
  map.flipY = false; map.colorSpace = SRGBColorSpace; map.anisotropy = aniso; map.needsUpdate = true;
  const bones = new DataTexture(new Uint16Array(buf, at + head.mat[0], head.frames * head.bones * 12), head.bones * 3, head.frames, RGBAFormat, HalfFloatType); bones.minFilter = bones.magFilter = NearestFilter; bones.generateMipmaps = false; bones.needsUpdate = true;
  const mat = skinned(new MeshStandardMaterial({ map, roughness: .82, metalness: 0, alphaTest: .5, side: DoubleSide }), bones, false), depth = skinned(new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map, alphaTest: .5 }), bones, true);
  const make = (l: Lod) => { const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(buf, at + l.pos[0], l.v * 3), 3)); g.setAttribute('normal', new BufferAttribute(new Int8Array(buf, at + l.nrm[0], l.v * 4), 4, true));
    g.setAttribute('uv', new BufferAttribute(new Uint16Array(buf, at + l.uv[0], l.v * 2), 2, true)); g.setAttribute('aBone', new BufferAttribute(new Uint8Array(buf, at + l.bw[0], l.v * 4), 4)); g.setIndex(new BufferAttribute(new Uint16Array(buf, at + l.idx[0], l.t * 3), 1));
    const anim = new InstancedBufferAttribute(new Float32Array(CAP * 4), 4); anim.setUsage(DynamicDrawUsage); g.setAttribute('aAnim', anim);
    const m = new InstancedMesh(g, mat, CAP); m.customDepthMaterial = depth; m.instanceMatrix.setUsage(DynamicDrawUsage); m.frustumCulled = false; m.count = 0; m.receiveShadow = true; m.name = 'leben-' + p.id; return m; };
  return { id: p.id, sex: head.sex, tags: p.tags, h: head.h, clips: head.clips, near: make(head.lod.nah), far: make(head.lod.fern), tris: [head.lod.nah.t, head.lod.fern.t], map, bones, mats: [mat, depth], half, weight: 1 };
}

/** Wie gut ein Mensch in die Gegend passt: Kleidung nach Weltgegend, Büroleute in Großstädten, Sommerkleidung im Süden */
function fits(tags: string[], style: number, lat?: number, lon?: number) {
  const here = lat != null && lon != null, mena = here && lat! > 12 && lat! < 40 && lon! > -17 && lon! < 63, south = here && lat! > 5 && lat! < 37 && lon! >= 63 && lon! < 93; let w = 1;
  if (tags.includes('arab')) w = mena ? 4 : 0;
  if (tags.includes('kameez')) w = south ? 5 : mena ? .5 : 0;
  if (tags.includes('kopftuch')) w = mena ? 3 : south || style === 17 ? 1.5 : .2;
  if (tags.includes('buero')) w *= [7, 8, 12, 15].includes(style) ? 1.7 : [3, 4, 10, 20, 21].includes(style) ? .1 : .6;
  if (tags.includes('sommer')) w *= [1, 3, 9, 13, 17, 19].includes(style) ? 2 : [4, 6, 21].includes(style) ? .2 : 1;
  if (tags.includes('warm')) w *= [4, 6, 16, 20, 21].includes(style) ? 1.8 : [9, 17, 3].includes(style) ? .3 : 1;
  return w;
}

type Line = { pts: Float32Array; cum: Float32Array; len: number; box: number[] };
type Way = Line & { kind: WayKind; half: number; off: number; busy: number; area: boolean; a: number; b: number; m2: number; dens: number };
type Wat = Line & { kind: WaterLine['kind']; half: number; y: number; bank: number; busy: number };
function line(src: ArrayLike<number>): Line {
  const n = src.length >> 1, pts = new Float32Array(n * 2), cum = new Float32Array(n), box = [1e9, 1e9, -1e9, -1e9];
  for (let i = 0; i < n; i++) { const x = pts[i * 2] = src[i * 2], z = pts[i * 2 + 1] = src[i * 2 + 1]; if (i) cum[i] = cum[i - 1] + Math.hypot(x - pts[i * 2 - 2], z - pts[i * 2 - 1]); box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], z); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], z); }
  return { pts, cum, len: cum[n - 1] || 0, box };
}
const P = { x: 0, z: 0, tx: 0, tz: 1 };
/** Punkt und Richtung auf einer Linie nach s Metern */
function at(l: Line, s: number) { const c = l.cum, n = c.length; let i = 1; while (i < n - 1 && c[i] < s) i++; const d = c[i] - c[i - 1] || 1, f = Math.min(1, Math.max(0, (s - c[i - 1]) / d)), x0 = l.pts[i * 2 - 2], z0 = l.pts[i * 2 - 1], x1 = l.pts[i * 2], z1 = l.pts[i * 2 + 1]; P.x = x0 + (x1 - x0) * f; P.z = z0 + (z1 - z0) * f; P.tx = (x1 - x0) / d; P.tz = (z1 - z0) / d; return P; }
function inside(pts: Float32Array, x: number, z: number) { let c = false; const n = pts.length >> 1; for (let i = 0, j = n - 1; i < n; j = i++) { const xi = pts[i * 2], zi = pts[i * 2 + 1], xj = pts[j * 2], zj = pts[j * 2 + 1]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; }
const wrap = (a: number) => { a = (a + Math.PI) % (Math.PI * 2); return (a < 0 ? a + Math.PI * 2 : a) - Math.PI; }, clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), smooth = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

const WALK = 0, STAND = 1, WAIT = 2, SIT = 3;
type Agent = { on: boolean; sort: number; mode: number; way: number; s: number; dir: number; side: number; lat: number; tx: number; tz: number; x: number; z: number; yaw: number; face: number; v: number; clip: string; ph: number; from: number; blend: number; fade: number; out: boolean; quick: boolean; t: number; turned: number; scale: number; seat: number; stand: number; spot: boolean };

export function life(o: LifeOpts) {
  const group = new Group(); group.name = 'leben'; const base = o.base ?? import.meta.env.BASE_URL + 'models/leben/', bob = o.bob ?? calmBob, aniso = o.anisotropy ?? 4;
  let tier = o.tier, B = LIFE[tier], hour = o.time ?? 14, seed = (o.seed ?? 7) >>> 0, clock = 0, dead = false, gen = 0, first = true, scan = 0;
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const hash = (i: number, k = 0) => { const s = Math.sin(i * 127.1 + k * 311.7 + (o.seed ?? 7) * 1.3) * 43758.5453; return s - Math.floor(s); };
  const busy = (STYLE_BUSY[o.style] ?? 1);
  const sorts: Sort[] = []; let listed: Listed[] | null = null, pick: number[] = [];
  const agents: Agent[] = []; let ways: Way[] = [], nodes = new Map<number, { w: number; start: boolean }[]>(), seats = new Float32Array(0), stands = new Float32Array(0); const seatUsed = new Set<number>(), standUsed = new Set<number>();
  let route: Float32Array | null = null, clear = 2.5; const grid = new Map<number, number[]>();
  let waters: Wat[] = [], boats: Boat[] = [], moorPts = new Float32Array(0); const boatSorts = new Map<string, BoatSort>(); let boatMap: Texture | null = null, boatReady = false, boatLoad: Promise<void> | null = null;
  type Boat = { type: string; line: number; s: number; dir: number; lat: number; v: number; x: number; z: number; y: number; yaw: number; moored: boolean; id: number; fade: number; narrow: boolean; turn: number };
  const cand: { w: number; s: number; x: number; z: number; g: number }[] = []; let want = 0, total = 0;
  const counts = { people: 0, near: 0, far: 0, boats: 0, crew: 0, tris: 0, calls: 0, block: 0 }; let rpx = NaN, rpz = NaN, rdx = 0, rdz = 0;
  // Dunkler Fleck unter jedem Menschen: hält die Füße am Boden, auch wo es keine echten Schatten gibt
  const blobTex = (() => { const n = 32, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.hypot(x - 15.5, y - 15.5) / 15.5, a = Math.max(0, 1 - r); d[(y * n + x) * 4 + 3] = Math.round(255 * a * a * (3 - 2 * a)); } const t = new DataTexture(d, n, n); t.needsUpdate = true; return t; })();
  const blobGeo = new PlaneGeometry(1, 1); blobGeo.rotateX(-Math.PI / 2);
  const blobMat = new MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, opacity: .42, color: 0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const blob = new InstancedMesh(blobGeo, blobMat, CAP); blob.frustumCulled = false; blob.count = 0; blob.instanceMatrix.setUsage(DynamicDrawUsage); blob.renderOrder = 2; blob.name = 'leben-fleck'; group.add(blob);

  // ---------- Menschen laden ----------
  const shadows = () => { for (const s of sorts) { s.near.castShadow = B.shadow > 0; s.far.castShadow = B.shadow > 1; } };
  async function people() {
    const mine = ++gen; if (!B.sorts) return;
    listed ??= ((await fetch(base + 'leute.json').then(r => r.json())) as { leute: Listed[] }).leute; if (dead || mine !== gen) return;
    if (!pick.length) { // Auswahl nach Gegend, immer dieselbe Reihenfolge: höhere Stufen nehmen nur weitere dazu
      const pool = listed.map((p, i) => ({ i, w: fits(p.tags, o.style, o.lat, o.lon) })).filter(p => p.w > 0); let males = 0;
      while (pool.length) { let sum = 0; for (const p of pool) sum += p.w; let r = rnd() * sum, k = 0; while (k < pool.length - 1 && (r -= pool[k].w) > 0) k++; const [p] = pool.splice(k, 1); if (listed[p.i].sex === 'm' && !males++) pick.unshift(p.i); else pick.push(p.i); } }
    const half = tier < 2;
    await Promise.all(pick.slice(0, B.sorts).map(async i => { const p = listed![i], old = sorts.find(s => s.id === p.id); if (old && (old.half === half || half)) return;
      const s = await loadSort(base, p, half, aniso).catch(() => null); if (!s) return; if (dead || mine !== gen) { drop(s); return; }
      s.weight = fits(p.tags, o.style, o.lat, o.lon); const k = sorts.findIndex(q => q.id === s.id); if (k >= 0) { group.remove(sorts[k].near, sorts[k].far); drop(sorts[k]); sorts[k] = s; } else sorts.push(s); group.add(s.near, s.far); shadows(); }));
  }
  const drop = (s: Sort) => { s.near.geometry.dispose(); s.far.geometry.dispose(); s.map.dispose(); s.bones.dispose(); s.mats.forEach(m => m.dispose()); s.near.dispose(); s.far.dispose(); };
  const lately: number[] = [];   // die zuletzt gewählten Sorten: wer zusammen steht oder kurz nacheinander kommt, soll kein Zwilling sein
  const sortFor = () => { const n = sorts.map(() => 0); for (const a of agents) if (a.on) n[a.sort]++; const w = sorts.map((s, i) => lately.includes(i) && sorts.length > 4 ? 0 : s.weight / (1 + n[i])); let sum = 0; for (const x of w) sum += x; let r = rnd() * sum, k = 0; while (k < sorts.length - 1 && (r -= w[k]) > 0 || w[k] === 0 && k < sorts.length - 1) k++; if (w[k] === 0) k = w.findIndex(x => x > 0); if (k < 0) k = 0; lately.push(k); if (lately.length > 3) lately.shift(); return k; };

  // ---------- Boote laden ----------
  const fleet = () => boatLoad ??= loadFleet();
  async function loadFleet() {
    const half = tier < 2;
    const [info, glb, map] = await Promise.all([fetch(base + 'boote.json').then(r => r.json()) as Promise<{ boote: Record<string, BoatInfo> }>, new GLTFLoader().loadAsync(base + 'boote.glb'), new TextureLoader().loadAsync(base + (half ? 'boote.h.webp' : 'boote.webp'))]);
    if (dead) { map.dispose(); return; } map.flipY = false; map.colorSpace = SRGBColorSpace; map.anisotropy = aniso; boatMap = map;
    const geo = new Map<string, BufferGeometry>(); glb.scene.traverse(n => { const m = n as Mesh; if (m.isMesh) geo.set(m.name, m.geometry); });
    for (const [name, i] of Object.entries(info.boote)) { const g = geo.get(name); if (!g) continue;
      const one = (g: BufferGeometry): [InstancedMesh, InstancedBufferAttribute] => { const f = new InstancedBufferAttribute(new Float32Array(32), 1); f.setUsage(DynamicDrawUsage); g.setAttribute('aFade', f); const m = new InstancedMesh(g, faded(new MeshStandardMaterial({ map, roughness: i.rough, metalness: 0 })), 32); m.count = 0; m.frustumCulled = false; m.instanceMatrix.setUsage(DynamicDrawUsage); m.castShadow = m.receiveShadow = true; m.name = 'leben-' + name; group.add(m); return [m, f]; };
      const [mesh, fade] = one(g), og = i.oar ? geo.get(name + '_ruder') : undefined, oar = og ? one(og) : null; boatSorts.set(name, { info: i, mesh, oar: oar ? oar[0] : null, fade, oarFade: oar ? oar[1] : null }); }
    boatReady = true; placeBoats();
  }

  // ---------- Eingaben der Welt ----------
  const key = (cx: number, cz: number) => (cx + 32768) * 65536 + (cz + 32768);
  /** Wege, auf denen Menschen gehen. Enden, die aufeinander liegen, gelten als verbunden */
  function setWays(list: LifeWay[]) {
    kill(); nodes = new Map(); ways = [];
    for (const w of list) { const l = line(w.pts); if (l.cum.length < 2 || l.len < 2) continue; const area = w.kind === 'platz'; let m2 = 0;
      if (area) { const n = l.pts.length >> 1; for (let i = 0, j = n - 1; i < n; j = i++) m2 += l.pts[j * 2] * l.pts[i * 2 + 1] - l.pts[i * 2] * l.pts[j * 2 + 1]; m2 = Math.abs(m2) / 2; if (m2 < 12) continue; }
      const nk = (i: number) => key(Math.round(l.pts[i * 2] / 1.5), Math.round(l.pts[i * 2 + 1] / 1.5)), n = l.cum.length, way: Way = { ...l, kind: w.kind, half: Math.max(.3, w.width / 2), off: w.off ?? 0, busy: w.busy ?? 1, area, a: nk(0), b: nk(n - 1), m2, dens: 0 };
      way.dens = area ? PER_100M2 / 100 : PER_100M[w.kind] / 100 * (way.off > 0 ? 1.6 : 1);
      if (!area) for (const [k, start] of [[way.a, true], [way.b, false]] as [number, boolean][]) { let e = nodes.get(k); if (!e) nodes.set(k, e = []); e.push({ w: ways.length, start }); }
      ways.push(way); }
    scan = 0; first = true;
  }
  /** Die eigene Strecke: Menschen halten half + 0,6 m Abstand von ihrer Mitte und queren sie nur, wenn niemand kommt */
  function setRoute(pts: ArrayLike<number> | null, half = 2) {
    grid.clear(); route = pts && pts.length >= 4 ? Float32Array.from(pts) : null; clear = half + .6; if (!route) return; const pad = clear + 1.5;
    for (let i = 0; i + 3 < route.length; i += 2) { const x0 = Math.floor((Math.min(route[i], route[i + 2]) - pad) / CELL), x1 = Math.floor((Math.max(route[i], route[i + 2]) + pad) / CELL), z0 = Math.floor((Math.min(route[i + 1], route[i + 3]) - pad) / CELL), z1 = Math.floor((Math.max(route[i + 1], route[i + 3]) + pad) / CELL);
      for (let cx = x0; cx <= x1; cx++) for (let cz = z0; cz <= z1; cz++) { const k = key(cx, cz); let e = grid.get(k); if (!e) grid.set(k, e = []); e.push(i); } }
  }
  /** Sitzplätze: je vier Zahlen x, z, Blickrichtung (0 = nach Süden, +z), Sitzhöhe über dem Boden (üblich 0,45) */
  function setSeats(list: ArrayLike<number>) { kill(); seats = Float32Array.from(list); }
  /** Stellen, an denen Menschen stehen bleiben (Aussichtspunkte, Brücken, Denkmäler): je vier Zahlen x, z, Radius, Blickrichtung (NaN = beliebig). Sie sind auch dort besetzt, wo sonst niemand geht */
  function setStands(list: ArrayLike<number>) { kill(); stands = Float32Array.from(list); }
  /** Wasserlinien: Boote fahren in der Mitte (rechts versetzt, wenn Platz ist) und liegen an den Ufern */
  function setWater(list: WaterLine[]) { waters = list.map(w => ({ ...line(w.pts), kind: w.kind, half: w.width / 2, y: w.y ?? 0, bank: w.bank ?? 0, busy: w.busy ?? 1 })).filter(w => w.len > 4); placeBoats(); if (waters.length || moorPts.length) fleet().catch(() => { /* ohne Boote geht es auch */ }); }
  /** Feste Liegeplätze: je vier Zahlen x, z, Richtung des Bugs, Höhe der Wasserfläche */
  function setMoor(list: ArrayLike<number>) { moorPts = Float32Array.from(list); placeBoats(); if (moorPts.length) fleet().catch(() => { /* ohne Boote geht es auch */ }); }

  const R = { d: 1e9, nx: 0, nz: 0, tx: 0, tz: 1 };
  /** Abstand zur Mitte der eigenen Strecke, Richtung von dort weg und Richtung der Strecke */
  function routeAt(x: number, z: number) {
    R.d = 1e9; if (!route) return R; const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL), e = grid.get(key(cx, cz)); if (!e) return R;
    for (const i of e) { const x0 = route[i], z0 = route[i + 1], dx = route[i + 2] - x0, dz = route[i + 3] - z0, l2 = dx * dx + dz * dz || 1, t = clamp(((x - x0) * dx + (z - z0) * dz) / l2, 0, 1), px = x0 + dx * t, pz = z0 + dz * t, d = Math.hypot(x - px, z - pz);
      if (d < R.d) { const l = Math.sqrt(l2); R.d = d; R.tx = dx / l; R.tz = dz / l; if (d > .02) { R.nx = (x - px) / d; R.nz = (z - pz) / d; } else { R.nx = -R.tz; R.nz = R.tx; } } }
    return R;
  }

  // ---------- Menschen: entstehen, gehen, stehen, verschwinden ----------
  const blank = (): Agent => ({ on: false, sort: 0, mode: WALK, way: 0, s: 0, dir: 1, side: 1, lat: 0, tx: 0, tz: 0, x: 0, z: 0, yaw: 0, face: 0, v: 1, clip: 'geh', ph: 0, from: -1, blend: 1, fade: 0, out: false, quick: false, t: 0, turned: -9, scale: 1, seat: -1, stand: -1, spot: false });
  function kill() { for (const a of agents) a.on = false; seatUsed.clear(); standUsed.clear(); first = true; scan = 0; }
  function born(): Agent | null { if (!sorts.length) return null; let a = agents.find(a => !a.on); if (!a) { if (agents.length >= CAP - 16) return null; agents.push(a = blank()); } Object.assign(a, blank()); a.on = true; a.sort = sortFor(); a.scale = .94 + rnd() * .1; a.ph = rnd(); return a; }
  const walkClip = (a: Agent) => { const slow = rnd() < .3; a.v = slow ? .58 + rnd() * .2 : .95 + rnd() * .42; setClip(a, slow ? 'schlender' : 'geh'); };
  function setClip(a: Agent, c: string) { const S = sorts[a.sort]; if (!S.clips[c]) c = 'steh'; if (a.clip === c) return; if (a.fade > 0 && S.clips[a.clip]) { const k = S.clips[a.clip]; a.from = k.start + Math.floor(a.ph * k.n) % k.n; a.blend = 0; } a.clip = c; a.ph = rnd(); }
  const wayLat = (a: Agent, w: Way) => a.side * w.off + (w.off > 0 ? a.lat : a.dir * a.lat);
  function laneFor(a: Agent, w: Way) { a.side = rnd() < .5 ? -1 : 1; a.lat = w.off > 0 ? (rnd() * 2 - 1) * Math.max(0, w.half - .35) : Math.min(.3, w.half * .4) + rnd() * Math.max(0, w.half - .7); }
  function areaTarget(a: Agent, w: Way) { for (let i = 0; i < 12; i++) { const x = w.box[0] + rnd() * (w.box[2] - w.box[0]), z = w.box[1] + rnd() * (w.box[3] - w.box[1]); if (!inside(w.pts, x, z) || routeAt(x, z).d < clear + .3) continue; if (i < 8 && !inside(w.pts, (x + a.x) / 2, (z + a.z) / 2)) continue; a.tx = x; a.tz = z; return true; } return false; }
  function spawn(c: { w: number; s: number; x: number; z: number }, visible: (x: number, z: number) => boolean): boolean {
    const w = ways[c.w], still = rnd() < (w.area ? .5 : w.kind === 'gasse' || w.kind === 'promenade' ? .2 : .12);
    let x: number, z: number, tx = 0, tz = 1;
    if (w.area) { x = c.x + (rnd() - .5) * 6; z = c.z + (rnd() - .5) * 6; if (!inside(w.pts, x, z)) return false; const h = rnd() * 6.283; tx = Math.sin(h); tz = Math.cos(h); }
    else { const p = at(w, clamp(c.s + (rnd() - .5) * 8, 0, w.len)); x = p.x; z = p.z; tx = p.tx; tz = p.tz; }
    if (visible(x, z)) return false;
    if (still && (w.area || w.half + w.off > .9)) { // stehen: zu zweit im Gespräch oder allein, am Rand des Wegs
      const sideSign = rnd() < .5 ? -1 : 1, L = w.area ? 0 : sideSign * (w.off + w.half - .4), bx = x - tz * L, bz = z + tx * L; if (routeAt(bx, bz).d < clear + .4) return false;
      const pair = rnd() < .6, a = born(); if (!a) return false; a.way = c.w; a.mode = STAND; a.spot = true; a.t = 20 + rnd() * 70; a.x = bx; a.z = bz;
      if (pair) { const b = born(), ang = Math.atan2(tx, tz) + (rnd() - .5) * 1.2, gap = .8 + rnd() * .25; if (b) { b.way = c.w; b.mode = STAND; b.spot = true; b.t = a.t; b.x = bx + Math.sin(ang) * gap; b.z = bz + Math.cos(ang) * gap;
          if (routeAt(b.x, b.z).d < clear + .3 || (w.area && !inside(w.pts, b.x, b.z))) { b.on = false; } else { a.yaw = a.face = ang + (rnd() - .5) * .3; b.yaw = b.face = ang + Math.PI + (rnd() - .5) * .3; a.clip = ''; b.clip = ''; setClip(a, 'rede'); setClip(b, rnd() < .5 ? 'rede' : 'steh'); return true; } } }
      a.yaw = a.face = Math.atan2(tz * sideSign, -tx * sideSign) + (rnd() - .5) * 1.4; a.clip = ''; setClip(a, rnd() < .5 ? 'handy' : 'steh'); return true; }
    const a = born(); if (!a) return false; a.way = c.w; a.mode = WALK; a.clip = ''; walkClip(a);
    if (w.area) { a.x = x; a.z = z; if (routeAt(x, z).d < clear || !areaTarget(a, w)) { a.on = false; return false; } a.yaw = Math.atan2(a.tx - x, a.tz - z); return true; }
    a.dir = rnd() < .5 ? 1 : -1; laneFor(a, w); a.s = clamp(c.s, .5, w.len - .5); const p = at(w, a.s), L = wayLat(a, w); a.x = p.x - p.tz * L; a.z = p.z + p.tx * L; a.yaw = Math.atan2(p.tx * a.dir, p.tz * a.dir);
    if (routeAt(a.x, a.z).d < clear) { a.on = false; return false; } return true;
  }
  function stepWalk(a: Agent, dt: number, rider: Rider, fx: number, fz: number) {
    const w = ways[a.way]; let Tx: number, Tz: number;
    if (w.area) { Tx = a.tx; Tz = a.tz; if (Math.hypot(Tx - a.x, Tz - a.z) < .5) { if (rnd() < .5) { a.mode = STAND; a.spot = false; a.t = 4 + rnd() * 14; a.face = a.yaw; setClip(a, rnd() < .4 ? 'handy' : 'steh'); return; } if (!areaTarget(a, w)) { a.out = true; return; } Tx = a.tx; Tz = a.tz; } }
    else {
      if ((a.dir > 0 && a.s >= w.len - .05) || (a.dir < 0 && a.s <= .05)) { // am Ende: auf einen anschließenden Weg oder umkehren
        const e = nodes.get(a.dir > 0 ? w.b : w.a)?.filter(n => n.w !== a.way), n = e && e.length && rnd() < .85 ? e[Math.floor(rnd() * e.length)] : null;
        if (n) { const v = ways[n.w]; a.way = n.w; a.dir = n.start ? 1 : -1; a.s = n.start ? 0 : v.len; if (v.off > 0 !== w.off > 0) laneFor(a, v); else a.lat = clamp(a.lat, -Math.max(.1, v.half - .3), Math.max(.1, v.half - .3)); return; }
        a.dir = -a.dir; }
      const p = at(w, clamp(a.s + a.dir * 1.3, 0, w.len)), px = p.x, pz = p.z, ptx = p.tx, ptz = p.tz, L = wayLat(a, w); Tx = px - ptz * L; Tz = pz + ptx * L;
      const q = routeAt(Tx, Tz);
      if (q.d < clear && Math.abs(ptx * q.tx + ptz * q.tz) > .7) { // der Weg läuft neben der Strecke: an den Rand ausweichen, sonst umkehren
        Tx += q.nx * (clear - q.d); Tz += q.nz * (clear - q.d); const L2 = (Tx - px) * -ptz + (Tz - pz) * ptx;
        if (Math.abs(L2) > w.off + w.half + .15) { if (clock - a.turned < 4) { a.out = true; return; } a.dir = -a.dir; a.turned = clock; return; } }
      const gap = Math.hypot(Tx - a.x, Tz - a.z); a.s = clamp(a.s + a.dir * a.v * dt * clamp(1 + (1.3 - gap), .2, 2), 0, w.len);
    }
    // quert der nächste Schritt die Strecke und kommt jemand, wird am Rand gewartet
    const here = routeAt(a.x, a.z).d;
    if (here >= clear && routeAt(a.x + Math.sin(a.yaw) * 1.2, a.z + Math.cos(a.yaw) * 1.2).d < clear) { const dx = a.x - rider.x, dz = a.z - rider.z; if (dx * dx + dz * dz < 2500 && dx * fx + dz * fz > -5) { a.mode = WAIT; a.face = a.yaw; setClip(a, 'steh'); return; } }
    else if (here < clear - .4) { const dx = a.x - rider.x, dz = a.z - rider.z; if (dx * dx + dz * dz < 64) { a.out = a.quick = true; } }
    const dy = wrap(Math.atan2(Tx - a.x, Tz - a.z) - a.yaw), go = a.v * dt * Math.max(.3, Math.cos(dy)); a.yaw += Math.sign(dy) * Math.min(Math.abs(dy), 3.2 * dt);
    a.x += Math.sin(a.yaw) * go; a.z += Math.cos(a.yaw) * go; const k = sorts[a.sort].clips[a.clip]; a.ph = (a.ph + go / (k.v * k.dur * a.scale || 1)) % 1;
  }
  function step(a: Agent, dt: number, rider: Rider, fx: number, fz: number) {
    if (a.mode === WALK) { stepWalk(a, dt, rider, fx, fz); return; }
    const k = sorts[a.sort].clips[a.clip]; a.ph = (a.ph + dt / k.dur) % 1; const dy = wrap(a.face - a.yaw); a.yaw += Math.sign(dy) * Math.min(Math.abs(dy), 2.5 * dt);
    if (a.mode === WAIT) { const dx = a.x - rider.x, dz = a.z - rider.z; if (dx * dx + dz * dz > 2500 || dx * fx + dz * fz < -5) { a.mode = WALK; a.clip = ''; walkClip(a); } return; }
    if (a.mode === STAND && !a.spot && (a.t -= dt) <= 0) { const w = ways[a.way]; if (w.area && !areaTarget(a, w)) { a.out = true; return; } a.mode = WALK; a.clip = ''; walkClip(a); }
  }

  // ---------- Boote ----------
  function placeBoats() {
    boats = []; if (!boatReady) return; let id = 0; const has = (t: string) => boatSorts.has(t), ven = o.style === 2, asia = [7, 12, 14, 17].includes(o.style);
    const choose = (list: [string, number][], r: number) => { const ok = list.filter(l => has(l[0])); let sum = 0; for (const l of ok) sum += l[1]; if (!sum) return ''; let v = r * sum, k = 0; while (k < ok.length - 1 && (v -= ok[k][1]) > 0) k++; return ok[k][0]; };
    waters.forEach((w, wi) => {
      const open = w.kind === 'see' || w.kind === 'meer' || w.kind === 'hafen', small = w.kind === 'teich';
      const move: [string, number][] = small ? [] : ven ? [['gondel', 4], ['motorboot', 1]] : asia ? [['flachboot', 4], ['motorboot', open ? 2 : .5]] : open ? [['motorboot', 1]] : w.kind === 'kanal' ? [['motorboot', 1], ['flachboot', .5]] : [['motorboot', 1]];
      const moor: [string, number][] = ven ? [['gondel', 3], ['motorboot', 2], ['ruderboot', 1]] : asia ? [['flachboot', 3], ['ruderboot', 2]] : w.kind === 'hafen' || w.kind === 'meer' ? [['segelboot', 3], ['motorboot', 2], ['ruderboot', 1]] : w.kind === 'see' ? [['ruderboot', 3], ['segelboot', 2], ['motorboot', 1]] : [['ruderboot', 3], ['motorboot', 1]];
      const gap = (ven ? 70 : asia ? 140 : 220) / Math.max(.2, w.busy), narrow = w.half < 7, lane = w.half >= 3.2 ? Math.min(w.half * .45, 3) : 0, one = choose(move, hash(wi, 1));
      if (w.half >= 1.6 && one) for (let s = gap * (.2 + hash(wi, 2) * .6), n = 0; s < w.len - 6; s += gap * (.7 + hash(wi * 31 + n, 3) * .6), n++) { const type = narrow ? one : choose(move, hash(wi * 17 + n, 4)), info = boatSorts.get(type)!.info; if (info.wide > w.half * 1.5) continue; const dir = narrow || hash(wi * 13 + n, 5) < .5 ? 1 : -1, p = at(w, s);
          boats.push({ type, line: wi, s, dir, lat: lane, v: info.speed * (.85 + hash(n, 6) * .3), x: p.x - p.tz * lane * dir, z: p.z + p.tx * lane * dir, y: w.y, yaw: Math.atan2(p.tx * dir, p.tz * dir), moored: false, id: id++, fade: 0, narrow, turn: 0 }); }
      const every = (w.kind === 'hafen' ? 9 : ven ? 22 : 34) / Math.max(.2, w.busy), chance = w.kind === 'hafen' ? .75 : ven ? .5 : .38;
      for (const side of [-1, 1]) { if (w.bank && w.bank !== side) continue; for (let s = every * .5, n = 0; s < w.len - 3; s += every, n++) { if (hash(wi * 7 + n, 8 + side) > chance) continue; const type = choose(moor, hash(wi * 5 + n, 9 + side)); if (!type) continue; const info = boatSorts.get(type)!.info, L = side * (w.half - info.wide / 2 - .3); if (w.half < info.wide * 1.2 + (lane ? 1.2 : 0)) continue;
            const p = at(w, s + hash(n, 10 + side) * every * .5), dir = hash(n, 11 + side) < .5 ? 1 : -1; boats.push({ type, line: wi, s, dir, lat: 0, v: 0, x: p.x - p.tz * L, z: p.z + p.tx * L, y: w.y, yaw: Math.atan2(p.tx * dir, p.tz * dir) + (hash(n, 12) - .5) * .08, moored: true, id: id++, fade: 0, narrow, turn: 0 }); } }
    });
    for (let i = 0; i + 3 < moorPts.length; i += 4) { const type = choose(ven ? [['gondel', 3], ['motorboot', 1]] : asia ? [['flachboot', 2], ['ruderboot', 1]] : [['ruderboot', 2], ['motorboot', 1], ['segelboot', 1]], hash(i, 13)); if (type) boats.push({ type, line: -1, s: 0, dir: 1, lat: 0, v: 0, x: moorPts[i], z: moorPts[i + 1], y: moorPts[i + 3], yaw: moorPts[i + 2], moored: true, id: id++, fade: 0, narrow: false, turn: 0 }); }
  }
  function stepBoat(b: Boat, dt: number) {
    if (b.moored) return; const w = waters[b.line];
    if ((b.dir > 0 && b.s >= w.len - 1) || (b.dir < 0 && b.s <= 1)) { // am Ende: auf engem Wasser ausblenden und am anderen Ende neu beginnen, sonst wenden
      if (b.narrow) { b.turn = 1; if (b.fade <= 0) { b.s = b.dir > 0 ? 1.5 : w.len - 1.5; const p = at(w, b.s); b.x = p.x - p.tz * b.lat * b.dir; b.z = p.z + p.tx * b.lat * b.dir; b.yaw = Math.atan2(p.tx * b.dir, p.tz * b.dir); b.turn = 0; } return; } b.dir = -b.dir; }
    const p = at(w, clamp(b.s + b.dir * 6, 0, w.len)), L = b.lat * b.dir, Tx = p.x - p.tz * L, Tz = p.z + p.tx * L, gap = Math.hypot(Tx - b.x, Tz - b.z); b.s = clamp(b.s + b.dir * b.v * dt * clamp(1 + (6 - gap) * .3, .2, 2), 0, w.len);
    const dy = wrap(Math.atan2(Tx - b.x, Tz - b.z) - b.yaw), go = b.v * dt * Math.max(.35, Math.cos(dy)); b.yaw += Math.sign(dy) * Math.min(Math.abs(dy), .45 * dt); b.x += Math.sin(b.yaw) * go; b.z += Math.cos(b.yaw) * go;
  }

  // ---------- Jedes Bild ----------
  const M = new Matrix4(), M2 = new Matrix4(), Q = new Quaternion(), Q2 = new Quaternion(), V = new Vector3(), S = new Vector3(), F = new Vector3(), E = new Vector3();
  const nearN: number[] = [], farN: number[] = [];
  function put(si: number, m: Matrix4, clipName: string, ph: number, from: number, blend: number, fade: number, near: boolean) {
    const s = sorts[si], mesh = near ? s.near : s.far, n = near ? nearN : farN, i = n[si]; if (i >= CAP) return; const k = s.clips[clipName] ?? s.clips.steh, f = ph * k.n, f0 = Math.floor(f) % k.n, a = mesh.geometry.getAttribute('aAnim') as InstancedBufferAttribute;
    mesh.setMatrixAt(i, m); if (from >= 0 && blend < 1) a.setXYZW(i, from, k.start + f0, blend * blend * (3 - 2 * blend), fade); else a.setXYZW(i, k.start + f0, k.start + (f0 + 1) % k.n, f - Math.floor(f), fade); n[si] = i + 1;
  }
  /** dt in Sekunden. heightAt liefert die Höhe des Bodens. rider: wo der Fahrer ist (sonst die Kamera) */
  function update(dt: number, cam: Camera, heightAt: (x: number, z: number) => number, rider?: Rider) {
    dt = Math.min(dt, .1); clock += dt; cam.getWorldPosition(E); cam.getWorldDirection(F); const fl = Math.hypot(F.x, F.z) || 1, who = rider ?? E, reach = B.reach;
    // Fahrtrichtung: aus der Bewegung des Fahrers, sonst der Blick der Kamera
    { const mx = who.x - rpx, mz = who.z - rpz, ml = Math.hypot(mx, mz); if (ml > .02 && ml < 30) { rdx = mx / ml; rdz = mz / ml; } else if (!(rdx || rdz) || !rider) { rdx = F.x / fl; rdz = F.z / fl; } rpx = who.x; rpz = who.z; }
    const fx = F.x / fl, fz = F.z / fl, hx = rdx, hz = rdz;
    counts.people = counts.near = counts.far = counts.boats = counts.crew = counts.tris = counts.calls = counts.block = 0;
    for (let i = 0; i < sorts.length; i++) nearN[i] = farN[i] = 0; let blobs = 0;
    if (sorts.length && B.people && (ways.length || stands.length || seats.length)) {
      // wer außer Sicht ist, darf entstehen: hinter der Kamera, seitlich außerhalb des Bildes oder weiter weg als die Sichtgrenze
      const visible = (x: number, z: number) => { if (first) return false; const dx = x - E.x, dz = z - E.z, d = Math.hypot(dx, dz), along = dx * fx + dz * fz; return !(d > reach * .84 || along < -3 || (along < d * .5 && d > 12)); };
      if ((scan -= dt) <= 0) { scan = .5; cand.length = 0; total = 0; const f = busy * dayFactor(hour);
        ways.forEach((w, wi) => { if (w.box[0] > E.x + reach || w.box[2] < E.x - reach || w.box[1] > E.z + reach || w.box[3] < E.z - reach || !w.dens) return;
          if (w.area) { const g = Math.min(w.m2, reach * reach * 2) * w.dens * w.busy * f, n = Math.max(1, Math.min(12, Math.round(w.m2 / 80))); for (let i = 0; i < n; i++) { const x = w.box[0] + hash(wi, i) * (w.box[2] - w.box[0]), z = w.box[1] + hash(wi, i + 40) * (w.box[3] - w.box[1]); if (inside(w.pts, x, z) && Math.hypot(x - E.x, z - E.z) < reach) { cand.push({ w: wi, s: 0, x, z, g: g / n }); total += g / n; } } return; }
          for (let s = 4; s < w.len; s += 8) { const p = at(w, s); if (Math.hypot(p.x - E.x, p.z - E.z) < reach) { const g = 8 * w.dens * w.busy * f; cand.push({ w: wi, s, x: p.x, z: p.z, g }); total += g; } } });
        want = Math.min(B.people, Math.round(total));
        for (let i = 0; i + 3 < seats.length; i += 4) { const k = i >> 2; if (seatUsed.has(k) || hash(k, 20) > .55 * Math.min(1.5, busy * dayFactor(hour) + .3) || Math.hypot(seats[i] - E.x, seats[i + 1] - E.z) > reach || visible(seats[i], seats[i + 1])) continue; const a = born(); if (!a) break; a.mode = SIT; a.seat = k; a.spot = true; a.x = seats[i]; a.z = seats[i + 1]; a.yaw = a.face = seats[i + 2]; a.clip = ''; setClip(a, 'sitz'); seatUsed.add(k); }
        for (let i = 0; i + 3 < stands.length; i += 4) { const k = i >> 2; if (standUsed.has(k) || Math.hypot(stands[i] - E.x, stands[i + 1] - E.z) > reach || visible(stands[i], stands[i + 1])) continue; standUsed.add(k); const n = 2 + Math.floor(hash(k, 21) * 3) - (tier < 2 ? 1 : 0);
          for (let j = 0; j < n; j++) { const ang = hash(k, 22 + j) * 6.283, r = Math.sqrt(hash(k, 30 + j)) * stands[i + 2], x = stands[i] + Math.sin(ang) * r, z = stands[i + 1] + Math.cos(ang) * r; if (routeAt(x, z).d < clear + .3) continue; const a = born(); if (!a) break; a.mode = STAND; a.spot = true; a.stand = k; a.x = x; a.z = z; a.yaw = a.face = Number.isNaN(stands[i + 3]) ? ang : stands[i + 3] + (hash(k, 40 + j) - .5) * .9; a.clip = ''; setClip(a, hash(k, 50 + j) < .3 ? 'handy' : hash(k, 50 + j) < .55 ? 'rede' : 'steh'); } } }
      let alive = 0; for (const a of agents) if (a.on && !a.out && a.seat < 0 && a.stand < 0) alive++;
      for (let tries = first ? want * 6 : 6; alive < want && tries > 0 && cand.length; tries--) { let r = rnd() * total, k = 0; while (k < cand.length - 1 && (r -= cand[k].g) > 0) k++; const before = agents.reduce((n, a) => n + (a.on ? 1 : 0), 0); if (spawn(cand[k], visible)) alive += agents.reduce((n, a) => n + (a.on ? 1 : 0), 0) - before; }
      first = false;
      for (const a of agents) { if (!a.on) continue;
        const dx = a.x - E.x, dz = a.z - E.z, d = Math.hypot(dx, dz), along = dx * fx + dz * fz;
        if (d > reach + 14 || (along < -8 && d > 45) || (a.out && a.fade <= 0)) { a.on = false; if (a.seat >= 0) seatUsed.delete(a.seat); if (a.stand >= 0 && !agents.some(b => b.on && b.stand === a.stand)) standUsed.delete(a.stand); continue; }
        if (!a.out) step(a, dt, who, hx, hz);
        if (route && !a.out) { const rx = a.x - who.x, rz = a.z - who.z, ahead = rx * hx + rz * hz; if (ahead > 0 && ahead < 15 && Math.abs(rx * hz - rz * hx) < clear - .6 && routeAt(a.x, a.z).d < clear - .6) counts.block++; }
        a.fade = clamp(a.fade + (a.out ? (a.quick ? -5 : -1.6) : 1.4) * dt, 0, 1); if (a.blend < 1) a.blend = Math.min(1, a.blend + dt * 3);
        const fade = Math.min(a.fade, 1 - smooth(reach * .84, reach * .98, d)); if (fade <= .01 || along < -4) continue;
        const sit = a.mode === SIT, y = heightAt(a.x, a.z) + (sit ? seats[a.seat * 4 + 3] - .45 : 0), near = d < B.near;
        M.compose(V.set(a.x, y, a.z), Q.setFromAxisAngle(UP, a.yaw), S.setScalar(a.scale)); put(a.sort, M, a.clip, a.ph, a.from, a.blend, fade, near); counts.people++;
        if (blobs < CAP && (B.shadow === 0 || (!near && B.shadow === 1) || d < 30)) { const r = (sit ? 1.1 : .78) * fade; M.compose(V.set(a.x, y + .025, a.z), Q.identity(), S.set(r, 1, r)); blob.setMatrixAt(blobs++, M); } }
    }
    // Boote: alle fahren weiter, gezeichnet werden nur die nahen
    const cnt = new Map<string, number>(); let shown = 0;
    if (boatReady) for (const b of boats) { stepBoat(b, dt); const d = Math.hypot(b.x - E.x, b.z - E.z), vis = d < B.water && shown < B.boats && !(B.crew ? false : !b.moored && boatSorts.get(b.type)!.info.crew.some(c => !c.opt)) ? 1 - smooth(B.water * .86, B.water * .99, d) : 0;
        b.fade = clamp(b.fade + (b.turn ? -1.2 : 1.2) * dt, 0, 1); const fade = Math.min(b.fade, vis); if (fade <= .01) continue; const bs = boatSorts.get(b.type)!, i = cnt.get(b.type) ?? 0; if (i >= 32) continue; cnt.set(b.type, i + 1); shown++;
        const w = bob(b.x, b.z, clock + b.id * 1.7), lean = b.moored ? 1 : .6; M.compose(V.set(b.x, b.y + w.y, b.z), Q.setFromAxisAngle(UP, b.yaw).multiply(Q2.setFromAxisAngle(AX, w.pitch * lean)).multiply(Q2.setFromAxisAngle(AZ, w.roll * lean)), S.setScalar(1));
        bs.mesh.setMatrixAt(i, M); bs.fade.setX(i, fade); counts.boats++; counts.tris += bs.info.tris;
        const moving = !b.moored, ph = (clock / 2.8 + b.id * .37) % 1;
        if (bs.oar && bs.oarFade && bs.info.oar) { const sw = moving ? Math.sin(ph * 6.283) * bs.info.oar.swing : -.5; M2.compose(V.fromArray(bs.info.oar.p), Q2.setFromAxisAngle(UP, sw), S.setScalar(1)).premultiply(M); bs.oar.setMatrixAt(i, M2); bs.oarFade.setX(i, moving ? fade : 0); }
        if (B.crew && sorts.length && d < Math.max(reach, 70)) bs.info.crew.forEach((c, ci) => { if (c.opt ? (tier < 2 || hash(b.id, 60 + ci) > (moving ? .7 : .22)) : !moving) return; let si = Math.floor(hash(b.id, 70 + ci) * sorts.length); if (c.clip === 'ruder') { si = sorts.findIndex(s => s.sex === 'm' && !s.tags.includes('buero')); if (si < 0) si = 0; }
            M2.compose(V.fromArray(c.p), Q2.setFromAxisAngle(UP, c.yaw ?? 0), S.setScalar(1)).premultiply(M); put(si, M2, c.clip, c.clip === 'ruder' ? ph : (clock / 6 + hash(b.id, 80 + ci)) % 1, -1, 1, fade, d < B.near); counts.crew++; }); }
    for (const [name, bs] of boatSorts) { const n = cnt.get(name) ?? 0; bs.mesh.count = n; bs.mesh.instanceMatrix.needsUpdate = true; bs.fade.needsUpdate = true; if (n) counts.calls++; if (bs.oar && bs.oarFade) { bs.oar.count = n; bs.oar.instanceMatrix.needsUpdate = true; bs.oarFade.needsUpdate = true; if (n) counts.calls++; } }
    sorts.forEach((s, i) => { for (const [mesh, n, t] of [[s.near, nearN[i], s.tris[0]], [s.far, farN[i], s.tris[1]]] as [InstancedMesh, number, number][]) { mesh.count = n; if (!n) continue; mesh.instanceMatrix.needsUpdate = true; (mesh.geometry.getAttribute('aAnim') as InstancedBufferAttribute).needsUpdate = true; counts.calls++; counts.tris += n * t; if (mesh === s.near) counts.near += n; else counts.far += n; } });
    blob.count = blobs; blob.instanceMatrix.needsUpdate = true; if (blobs) counts.calls++;
  }

  /** Stufe oder Uhrzeit im Lauf ändern. Eine höhere Stufe lädt weitere Menschen und schärfere Bilder nach */
  function set(p: { tier?: Tier; time?: number }) {
    if (p.time != null) hour = p.time;
    if (p.tier != null && p.tier !== tier) { const up = p.tier > tier; tier = p.tier; B = LIFE[tier]; shadows(); if (!B.people) for (const a of agents) a.on = false; else { let n = 0; for (const a of agents) if (a.on && ++n > B.people) a.out = true; } if (up) people().catch(() => { /* bleibt bei dem, was da ist */ }); }
  }
  const ready = people().catch(() => { /* ohne Menschen geht es auch */ });
  return { group, /** fertig, sobald die Menschen der Stufe geladen sind */ ready, /** fertig, sobald auch die Boote da sind (nach setWater oder setMoor) */ settled: () => Promise.all([ready, boatLoad?.catch(() => { /* ohne Boote */ })]).then(() => { /* nichts */ }), setWays, setRoute, setSeats, setStands, setWater, setMoor, update, set,
    /** Zahlen des letzten Bildes: Menschen, davon nah und fern, Boote, Menschen in Booten, Dreiecke, Zeichenaufrufe (ohne Schatten), block: Menschen, die dem Fahrer in den nächsten 15 m im Weg stehen (soll 0 sein) */
    stats: () => ({ ...counts, sorts: sorts.length }),
    dispose() { dead = true; gen++; sorts.forEach(drop); sorts.length = 0; for (const b of boatSorts.values()) { b.mesh.geometry.dispose(); (b.mesh.material as Material).dispose(); b.mesh.dispose(); if (b.oar) { b.oar.geometry.dispose(); (b.oar.material as Material).dispose(); b.oar.dispose(); } } boatSorts.clear(); boatMap?.dispose(); blobGeo.dispose(); blobMat.dispose(); blobTex.dispose(); blob.dispose(); group.clear(); } };
}
export type Life = ReturnType<typeof life>;

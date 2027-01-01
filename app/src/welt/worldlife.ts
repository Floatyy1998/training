// Leben in der 3D-Welt: Passanten auf Gassen, Gehwegen und Plätzen und Boote auf dem Wasser.
// Alle Menschen einer Sorte laufen in einem Zeichenaufruf: die Lage der Knochen je Bild steht in einer Textur (aus scripts/blender/leben_leute.py),
// jeder Mensch liest daraus seine eigene Haltung. So kosten achtzig Passanten kaum mehr als einer. Boote kommen aus scripts/blender/leben_boote.py.
// Weiter weg ist jeder nur noch ein Bild von sich selbst (worldlebenfern.ts), auf der sparsamsten Stufe alle. Das Gedränge an Ampeln und Zebrastreifen bewegt worldlebenmenge.ts.
// Wo jemand gehen und fahren kann, kommt je Kachel aus worldleben.ts, wie sich alle bewegen, aus worldlebengang.ts. Hier wird geladen und gezeichnet.
import { weltdatei } from './weltquelle.ts';
import { BufferAttribute, BufferGeometry, DataTexture, DoubleSide, DynamicDrawUsage, Group, HalfFloatType, InstancedBufferAttribute, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshDepthMaterial, MeshStandardMaterial, NearestFilter, PlaneGeometry, Quaternion, RGBADepthPacking, RGBAFormat, SRGBColorSpace, Vector2, Vector3, type Camera, type Material, type Texture } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { entpacke } from './entpacken';
import { Bildlader } from './bildlader';
import type { Tier } from './worldtier';
import { hole } from './adresse.ts';
import { gang, type Fahrer, type Mensch } from './worldlebengang.ts';
import { sicht } from './worldlebensicht.ts';
import { fernbild, ferne } from './worldlebenfern.ts';
import { menge } from './worldlebenmenge.ts';
import type { Verkehrsnetz } from './worldverkehr.ts';
import { auswahl, figurwahl, gegend, kleidung, mischung, stoff } from './worldlebenkleidung';
import { WASSER, type Lebensnetz } from './worldleben.ts';
import { BOOTE, LIEGT } from './worldlebenboote.ts';
export type { Fahrer } from './worldlebengang.ts';

/** Wellen: Hebung in Metern, Nicken und Rollen im Bogenmaß an einer Stelle */
export type Bob = (x: number, z: number, time: number) => { y: number; pitch: number; roll: number };
export type LifeOpts = { tier: Tier; /** Nummer aus worldstyle.ts */ style: number; /** Uhrzeit in Stunden, bestimmt wie viel los ist */ time?: number; lat?: number; lon?: number; /** Höhe über dem Meer und Monat (0 bis 11), bestimmen die Kleidung */ hoehe?: number; monat?: number; /** Abstand zur Mitte der eigenen Strecke, bis etwa 6 m genau */ strecke?: (x: number, z: number) => number; /** So weit neben ihrer Mitte steht und geht niemand */ band?: number; /** Steht ein Haus dazwischen? */ verdeckt?(ax: number, az: number, bx: number, bz: number, genug?: number): boolean; seed?: number; bob?: Bob; base?: string; anisotropy?: number };
/** Was jede Stufe zeigt. people: höchstens so viele Passanten, reach: bis in diese Entfernung, near: bis hierhin das feine Netz, sorts: verschiedene Menschen (je einer ein Zeichenaufruf und ein Download),
 *  shadow: 0 nur ein dunkler Fleck am Boden, 1 nahe werfen Schatten, 2 alle. boats: höchstens so viele Boote, water: bis in diese Entfernung, crew: Menschen in Booten */
export const LIFE: Record<Tier, { people: number; /** dazu höchstens so viele an festen Plätzen: Cafétische, Bänke, Gruppen auf dem Platz */ fest: number; reach: number; near: number; sorts: number; shadow: 0 | 1 | 2; boats: number; water: number; crew: boolean; /** höchstens so viele im Gedränge an Überwegen, bis in diese Entfernung */ menge: number; mengeWeit: number; /** ab hier nur noch ein Bild */ bild: number }> = {
  0: { people: 60, fest: 90, reach: 75, near: 0, sorts: 6, shadow: 0, boats: 4, water: 140, crew: false, menge: 130, mengeWeit: 70, bild: 0 },
  1: { people: 140, fest: 140, reach: 90, near: 10, sorts: 9, shadow: 0, boats: 8, water: 220, crew: true, menge: 300, mengeWeit: 90, bild: 20 },
  2: { people: 144, fest: 140, reach: 120, near: 18, sorts: 14, shadow: 1, boats: 14, water: 320, crew: true, menge: 340, mengeWeit: 110, bild: 34 },
  3: { people: 144, fest: 140, reach: 150, near: 36, sorts: 18, shadow: 2, boats: 24, water: 450, crew: true, menge: 400, mengeWeit: 130, bild: 60 },
};
// Wie belebt eine Weltgegend ist (Reihenfolge wie STYLES in worldstyle.ts)
const STYLE_BUSY = [1, 1.2, 1.9, 1.1, .3, 1, .7, 1.6, .9, 1, .5, .8, 1.6, 1.2, 1.4, 1.5, .9, 1.5, 1.7, 1.1, .7, .5];
const dayFactor = (h: number) => h < 5.5 ? .06 : h < 8 ? .2 + (h - 5.5) * .32 : h < 20 ? 1 : h < 23.5 ? 1 - (h - 20) * .25 : .1;

/** Ruhiges Wasser steht nie ganz still: Vorgabe, wenn die Welt keine eigene Wellenfunktion mitgibt */
export const calmBob: Bob = (x, z, t) => { const a = x * .31 + z * .17; return { y: Math.sin(t * .9 + a) * .022 + Math.sin(t * .53 + a * 1.7) * .014, pitch: Math.sin(t * .7 + a * 1.3) * .01, roll: Math.sin(t * 1.1 + a * .7) * .028 }; };

type Clip = { start: number; n: number; dur: number; v: number };
type Lod = { v: number; t: number; pos: number[]; nrm: number[]; uv: number[]; bw: number[]; idx: number[] };
type Head = { id: string; sex: string; h: number; bones: number; frames: number; clips: Record<string, Clip>; lod: { nah: Lod; fern: Lod }; mat: number[] };
type Listed = { id: string; sex: string; tags: string[]; /** mittlere Helligkeit von Oberteil und Hose, siehe scripts/welt/leben-tuch.mjs */ tuch?: number[] };
type Sort = { id: string; sex: string; tags: string[]; h: number; clips: Record<string, Clip>; /** null: auf der sparsamsten Stufe gibt es nur das Bild */ netz: { near: InstancedMesh; far: InstancedMesh; map: Texture; maske: Texture | null; bones: DataTexture; mats: Material[] } | null; tris: [number, number]; half: boolean; weight: number };
/** Bewegungen, solange die Figur selbst nicht geladen ist. Schrittlänge wie in den Dateien */
const NURBILD: Record<string, Clip> = { geh: { start: 0, n: 16, dur: 1.2, v: 1.214 }, schlender: { start: 0, n: 16, dur: 1.4, v: .926 }, steh: { start: 0, n: 14, dur: 6, v: 0 }, rede: { start: 0, n: 30, dur: 7, v: 0 }, handy: { start: 0, n: 12, dur: 5, v: 0 } };
type BoatInfo = { len: number; wide: number; tris: number; rough: number; speed: number; crew: { p: number[]; yaw?: number; clip: string; opt?: boolean }[]; oar?: { p: number[]; swing: number } };
type BoatSort = { info: BoatInfo; mesh: InstancedMesh; oar: InstancedMesh | null; fade: InstancedBufferAttribute; oarFade: InstancedBufferAttribute | null };

const OHNE: readonly [number, number] = [-1, -1], CAP = 300, FLECKEN = 620, CELL = 12, UP = new Vector3(0, 1, 0), AX = new Vector3(1, 0, 0), AZ = new Vector3(0, 0, 1);
const SKIN = `uniform sampler2D uBones; attribute vec4 aBone; attribute vec4 aAnim; attribute vec2 aTuch; varying float vFade; varying vec4 vOben; varying vec4 vHose;
vec4 lifeTuch(float z) { if (z < 0.) return vec4(0.); vec3 c = vec3(floor(z / 65536.), floor(mod(z, 65536.) / 256.), mod(z, 256.)) / 255.; return vec4(pow(c, vec3(2.2)), 1.); }
mat4 lifeBone(float b, float f) { int x = int(b + .5) * 3; int y = int(f + .5); vec4 p = texelFetch(uBones, ivec2(x, y), 0), q = texelFetch(uBones, ivec2(x + 1, y), 0), r = texelFetch(uBones, ivec2(x + 2, y), 0); return mat4(p.x, q.x, r.x, 0., p.y, q.y, r.y, 0., p.z, q.z, r.z, 0., p.w, q.w, r.w, 1.); }
mat4 lifeSkin() { float w = aBone.z / 255.; mat4 a = lifeBone(aBone.x, aAnim.x) * w + lifeBone(aBone.y, aAnim.x) * (1. - w); mat4 b = lifeBone(aBone.x, aAnim.y) * w + lifeBone(aBone.y, aAnim.y) * (1. - w); return a * (1. - aAnim.z) + b * aAnim.z; }
`;
// Ein- und Ausblenden ohne Durchsicht: Bildpunkte fallen nach einem festen Muster weg
const FADE = 'if (vFade < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard;\n#include <clipping_planes_fragment>';

/** Stoff neu färben: Die Maske sagt, was Oberteil und was Hose ist, Falten und Muster bleiben als Helligkeit stehen */
const TUCH = `#include <map_fragment>
{ vec3 lifeM = texture2D(uTuch, vMapUv).rgb; float lifeH = dot(diffuseColor.rgb, vec3(.2126, .7152, .0722)); vec2 lifeE = .85 - .5 * smoothstep(vec2(.08), vec2(.58), vec2(dot(vOben.rgb, vec3(.2126, .7152, .0722)), dot(vHose.rgb, vec3(.2126, .7152, .0722)))); /* helle Stoffe zeigen weniger Zeichnung */ vec2 lifeK = min(vec2(1.9), pow(vec2(lifeH) / uHell, lifeE));
diffuseColor.rgb = mix(diffuseColor.rgb, min(vec3(.86), vOben.rgb * lifeK.x), smoothstep(.3, .7, lifeM.r) * vOben.a); diffuseColor.rgb = mix(diffuseColor.rgb, min(vec3(.86), vHose.rgb * lifeK.y), smoothstep(.3, .7, lifeM.g) * vHose.a); }`;
function skinned<M extends Material>(m: M, bones: DataTexture, depth: boolean, tuch?: { maske: Texture | null; hell: readonly number[] }): M {
  m.onBeforeCompile = s => { s.uniforms.uBones = { value: bones }; if (tuch?.maske) { s.uniforms.uTuch = { value: tuch.maske }; s.uniforms.uHell = { value: new Vector2(Math.max(.004, tuch.hell[0]), Math.max(.004, tuch.hell[1])) }; }
    s.vertexShader = SKIN + (depth ? s.vertexShader.replace('#include <begin_vertex>', 'mat4 lifeM = lifeSkin(); vFade = aAnim.w; vec3 transformed = (lifeM * vec4(position, 1.)).xyz;')
      : s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nmat4 lifeM = lifeSkin(); vFade = aAnim.w; vOben = lifeTuch(aTuch.x); vHose = lifeTuch(aTuch.y); objectNormal = mat3(lifeM) * objectNormal;').replace('#include <begin_vertex>', 'vec3 transformed = (lifeM * vec4(position, 1.)).xyz;'));
    s.fragmentShader = 'varying float vFade;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADE); if (tuch?.maske) s.fragmentShader = 'uniform sampler2D uTuch; uniform vec2 uHell; varying vec4 vOben; varying vec4 vHose;\n' + s.fragmentShader.replace('#include <map_fragment>', TUCH); };
  m.customProgramCacheKey = () => 'leben' + (depth ? 'T' : tuch?.maske ? 'S' : 'F'); return m;
}
function faded<M extends Material>(m: M): M {
  m.onBeforeCompile = s => { s.vertexShader = 'attribute float aFade; varying float vFade;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvFade = aFade;'); s.fragmentShader = 'varying float vFade;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADE); };
  m.customProgramCacheKey = () => 'lebenboot'; return m;
}

/** Alle Bilder hier kommen gepackt auf die Grafikkarte */ const lader = new Bildlader();
async function loadSort(base: string, p: Listed, half: boolean, aniso: number): Promise<Sort> {
  const [buf, map, maske] = await Promise.all([hole(base + p.id + '.bin').then(r => { if (!r.ok) throw new Error('Passant fehlt: ' + p.id); return r.arrayBuffer(); }).then(entpacke), lader.loadAsync(base + p.id + (half ? '.h.webp' : '.webp'), { flipY: false }), p.tuch ? lader.loadAsync(base + p.id + '.t.webp', { farbe: false, flipY: false }).catch(() => null) : null]);
  const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))) as Head, at = 4 + n;
  map.colorSpace = SRGBColorSpace; map.anisotropy = aniso;
  const bones = new DataTexture(new Uint16Array(buf, at + head.mat[0], head.frames * head.bones * 12), head.bones * 3, head.frames, RGBAFormat, HalfFloatType); bones.minFilter = bones.magFilter = NearestFilter; bones.generateMipmaps = false; bones.needsUpdate = true;
  const mat = skinned(new MeshStandardMaterial({ map, roughness: .82, metalness: 0, alphaTest: .5, side: DoubleSide }), bones, false, { maske, hell: p.tuch ?? [1, 1] }), depth = skinned(new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map, alphaTest: .5 }), bones, true);
  const make = (l: Lod) => { const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(buf, at + l.pos[0], l.v * 3), 3)); g.setAttribute('normal', new BufferAttribute(new Int8Array(buf, at + l.nrm[0], l.v * 4), 4, true));
    g.setAttribute('uv', new BufferAttribute(new Uint16Array(buf, at + l.uv[0], l.v * 2), 2, true)); g.setAttribute('aBone', new BufferAttribute(new Uint8Array(buf, at + l.bw[0], l.v * 4), 4)); g.setIndex(new BufferAttribute(new Uint16Array(buf, at + l.idx[0], l.t * 3), 1));
    const anim = new InstancedBufferAttribute(new Float32Array(CAP * 4), 4); anim.setUsage(DynamicDrawUsage); g.setAttribute('aAnim', anim); const tuch = new InstancedBufferAttribute(new Float32Array(CAP * 2).fill(-1), 2); tuch.setUsage(DynamicDrawUsage); g.setAttribute('aTuch', tuch);
    const m = new InstancedMesh(g, mat, CAP); m.customDepthMaterial = depth; m.instanceMatrix.setUsage(DynamicDrawUsage); m.frustumCulled = false; m.count = 0; m.receiveShadow = true; m.name = 'leben-' + p.id; return m; };
  return { id: p.id, sex: head.sex, tags: p.tags, h: head.h, clips: head.clips, netz: { near: make(head.lod.nah), far: make(head.lod.fern), map, maske, bones, mats: [mat, depth] }, tris: [head.lod.nah.t, head.lod.fern.t], half, weight: 1 };
}

/** Grobe Temperatur am Tag aus Breite, Höhe über dem Meer und Monat: danach richtet sich, wer eine Jacke trägt */
export const temperatur = (lat: number, hoehe: number, monat: number) => { const a = Math.abs(lat), sommer = Math.cos((monat - (lat >= 0 ? 6.5 : .5)) / 12 * Math.PI * 2); return 31 - .5 * Math.max(0, a - 12) + sommer * .23 * a - hoehe * .0062; };

type Wat = { id: object; pts: Float32Array /* x, z, Höhe des Wassers */; cum: Float32Array; len: number; kind: typeof WASSER[number]; half: number; busy: number; key: number; /** nur festgemachte Boote, siehe worldlebenboote.ts */ liegt?: Float32Array };
const P = { x: 0, y: 0, z: 0, tx: 0, tz: 1 };
/** Punkt und Richtung auf einer Wasserlinie nach s Metern */
function at(l: Wat, s: number) { const c = l.cum, n = c.length; let i = 1; while (i < n - 1 && c[i] < s) i++; const d = c[i] - c[i - 1] || 1, f = Math.min(1, Math.max(0, (s - c[i - 1]) / d)), a = i * 3 - 3, p = l.pts; P.x = p[a] + (p[a + 3] - p[a]) * f; P.z = p[a + 1] + (p[a + 4] - p[a + 1]) * f; P.y = p[a + 2] + (p[a + 5] - p[a + 2]) * f; P.tx = (p[a + 3] - p[a]) / d; P.tz = (p[a + 4] - p[a + 1]) / d; return P; }
const wrap = (a: number) => { a = (a + Math.PI) % (Math.PI * 2); return (a < 0 ? a + Math.PI * 2 : a) - Math.PI; }, clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), smooth = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** Was nur zum Zeichnen gehört: laufende Bewegung, Stelle darin (0 bis 1), Übergang von der vorigen */
type Bild = { clip: string; ph: number; from: number; blend: number; /** Farbe von Oberteil und Hose */ tuch: [number, number] };

export function life(o: LifeOpts) {
  const group = new Group(); group.name = 'leben'; const base = o.base ?? weltdatei('models/leben/'), bob = o.bob ?? calmBob, aniso = o.anisotropy ?? 4;
  let tier = o.tier, B = LIFE[tier], hour = o.time ?? 14, seed = (o.seed ?? 7) >>> 0, clock = 0, dead = false, gen = 0;
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const hash = (i: number, k = 0) => { const s = Math.sin(i * 127.1 + k * 311.7 + (o.seed ?? 7) * 1.3) * 43758.5453; return s - Math.floor(s); };
  const busy = (STYLE_BUSY[o.style] ?? 1);
  const sorts: Sort[] = []; let listed: Listed[] | null = null, pick: number[] = [];
  const bilder: Bild[] = [], grad = temperatur(o.lat ?? 45, o.hoehe ?? 0, o.monat ?? new Date().getMonth());
  let waters: Wat[] = [], boats: Boat[] = []; const boatSorts = new Map<string, BoatSort>(); const boatMaps: Texture[] = []; let boatReady = false, boatLoad: Promise<void> | null = null;
  let bootNr = 0; type Boat = { type: string; w: Wat; weg: boolean; s: number; dir: number; lat: number; v: number; x: number; z: number; y: number; yaw: number; moored: boolean; id: number; fade: number; narrow: boolean; turn: number };
  const counts = { /** Prüfhilfe: Abstand des nächsten Menschen vor der Kamera auf der Strecke */ vorn: 99, /** im Gedränge an Überwegen, als Bild gezeichnet, Rechenzeit des Gedränges in ms */ menge: 0, bilder: 0, mengeMs: 0, people: 0, near: 0, far: 0, boats: 0, crew: 0, tris: 0, calls: 0 };
  // Dunkler Fleck unter jedem Menschen: hält die Füße am Boden, auch wo es keine echten Schatten gibt
  const blobTex = (() => { const n = 32, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.hypot(x - 15.5, y - 15.5) / 15.5, a = Math.max(0, 1 - r); d[(y * n + x) * 4 + 3] = Math.round(255 * a * a * (3 - 2 * a)); } const t = new DataTexture(d, n, n); t.needsUpdate = true; return t; })();
  const blobGeo = new PlaneGeometry(1, 1); blobGeo.rotateX(-Math.PI / 2);
  const blobMat = new MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, opacity: .42, color: 0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const blob = new InstancedMesh(blobGeo, blobMat, FLECKEN); blob.frustumCulled = false; blob.count = 0; blob.instanceMatrix.setUsage(DynamicDrawUsage); blob.renderOrder = 2; blob.name = 'leben-fleck'; group.add(blob);

  // ---------- Menschen laden ----------
  const shadows = () => { for (const s of sorts) if (s.netz) { s.netz.near.castShadow = B.shadow > 0; s.netz.far.castShadow = B.shadow > 1; } };
  /** Ferne Menschen, ein Zeichenaufruf */ const FE = ferne(base); group.add(FE.mesh);
  /** Wer hier vorkommt und wie oft: nach Weltgegend und Wetter, siehe worldlebenkleidung.ts */ const wo = gegend(o.lat ?? 45, o.lon ?? 10, o.hoehe ?? 0); let anteil: number[] = [];
  async function people() {
    const mine = ++gen; if (!B.sorts) return;
    listed ??= ((await hole(base + 'leute.json').then(r => r.json())) as { leute: Listed[] }).leute; if (dead || mine !== gen) return;
    if (!pick.length) { anteil = mischung(listed, wo, grad); pick = auswahl(listed, wo, grad, rnd); }
    const half = tier < 2, wahl = pick.slice(0, B.sorts); await FE.lade(wahl.map(i => listed![i]), /* ab 20 m Entfernung reichen drei Viertel der Kante */ tier === 1 ? 480 : 640).catch(() => { /* dann bleiben die Figuren */ }); if (dead || mine !== gen) return;
    /* Sparsam: nur Bilder */ if (!B.near) { for (const i of wahl) { const p = listed[i]; if (!sorts.some(s => s.id === p.id)) sorts.push({ id: p.id, sex: p.sex, tags: p.tags, h: 1.7, clips: NURBILD, netz: null, tris: [0, 0], half: true, weight: anteil[i] }); } return; }
    await Promise.all(pick.slice(0, B.sorts).map(async i => { const p = listed![i], old = sorts.find(s => s.id === p.id); if (old?.netz && (old.half === half || half)) return;
      const s = await loadSort(base, p, half, aniso).catch(() => null); if (!s) return; if (dead || mine !== gen) { drop(s); return; }
      s.weight = anteil[i]; const k = sorts.findIndex(q => q.id === s.id); if (k >= 0) { const alt = sorts[k].netz; if (alt) group.remove(alt.near, alt.far); drop(sorts[k]); sorts[k] = s; } else sorts.push(s); group.add(s.netz!.near, s.netz!.far); shadows(); }));
  }
  const drop = (s: Sort) => { const n = s.netz; if (!n) return; n.near.geometry.dispose(); n.far.geometry.dispose(); n.map.dispose(); n.maske?.dispose(); n.bones.dispose(); n.mats.forEach(m => m.dispose()); n.near.dispose(); n.far.dispose(); };
  const lately: number[] = [];   // die zuletzt gewählten Sorten: wer zusammen steht oder kurz nacheinander kommt, soll kein Zwilling sein
  const sortFor = (x: number, z: number) => { const n = sorts.map(() => 0); for (const a of G.leute) if (a.an) { n[a.sorte]++; const d = Math.hypot(a.x - x, a.z - z); if (d < 22) n[a.sorte] += d < 12 ? 400 : 20; /* kein Zwilling in Sichtweite */ } const k = figurwahl(sorts.map(s => s.id), sorts.map(s => s.weight), n, sorts.length > 4 ? lately : [], wo, rnd(), rnd()); lately.push(k); if (lately.length > 3) lately.shift(); return k; };

  /** Jeder fünfte trägt die Farben, mit denen die Figur gebaut ist */ const farbig = (s: Sort, u = rnd(), v = rnd()): [number, number] => u < .2 ? [-1, -1] : stoff(kleidung(s.tags, s.sex), wo, grad, (u - .2) / .8, v);

  // ---------- Boote laden ----------
  const fleet = () => boatLoad ??= loadFleet();
  async function loadFleet() {
    const half = tier < 2;
    /* Das Linienschiff gibt es nur in Venedig, deshalb liegt es in eigenen Dateien */ await Promise.all((o.style === 2 ? ['boote', 'vaporetto'] : ['boote']).map(async datei => {
    const [info, glb, map] = await Promise.all([hole(base + datei + '.json').then(r => r.json()) as Promise<{ boote: Record<string, BoatInfo> }>, new GLTFLoader().loadAsync(base + datei + '.glb'), lader.loadAsync(base + datei + (half ? '.h.webp' : '.webp'), { flipY: false })]);
    if (dead) { map.dispose(); return; } map.colorSpace = SRGBColorSpace; map.anisotropy = aniso; boatMaps.push(map);
    const geo = new Map<string, BufferGeometry>(); glb.scene.traverse(n => { const m = n as Mesh; if (m.isMesh) geo.set(m.name, m.geometry); });
    for (const [name, i] of Object.entries(info.boote)) { const g = geo.get(name); if (!g) continue;
      const one = (g: BufferGeometry): [InstancedMesh, InstancedBufferAttribute] => { const f = new InstancedBufferAttribute(new Float32Array(32), 1); f.setUsage(DynamicDrawUsage); g.setAttribute('aFade', f); const m = new InstancedMesh(g, faded(new MeshStandardMaterial({ map, roughness: i.rough, metalness: 0 })), 32); m.count = 0; m.frustumCulled = false; m.instanceMatrix.setUsage(DynamicDrawUsage); m.castShadow = m.receiveShadow = true; m.name = 'leben-' + name; group.add(m); return [m, f]; };
      const [mesh, fade] = one(g), og = i.oar ? geo.get(name + '_ruder') : undefined, oar = og ? one(og) : null; boatSorts.set(name, { info: i, mesh, oar: oar ? oar[0] : null, fade, oarFade: oar ? oar[1] : null }); }
    }).map((p, i) => i ? p.catch(() => { /* ohne Linienschiff geht es auch */ }) : p));
    if (dead) return; boatReady = true; for (const w of waters) placeBoats(w);
  }

  // ---------- Eingaben der Welt ----------
  const G = gang({ seed: o.seed, platz: CAP - 16, strecke: o.strecke ?? (() => 99), band: o.band, verdeckt: (a, b, c, d, g) => o.verdeckt?.(a, b, c, d, g) ?? false, neu: m => { if (!sorts.length) return false; m.sorte = sortFor(m.x, m.z); bilder[m.nr] = { clip: '', ph: rnd(), from: -1, blend: 1, tuch: farbig(sorts[m.sorte]) }; return true; } });
  /** Gedränge an den Überwegen. Seine Bilder stehen unter der Nummer der Person */ const mengenbild = new Map<number, Bild>(), ME = menge({ seed: o.seed, neu: p => { if (!sorts.length) return false; const n = sorts.map(() => 0); for (const q of ME.leute) if (Math.abs(q.x - p.px) < 5 && Math.abs(q.z0 - p.pz) < 5) n[q.sorte]++; p.sorte = figurwahl(sorts.map(s => s.id), sorts.map(s => s.weight), n, [], wo, rnd(), rnd()); mengenbild.set(p.nr, { clip: '', ph: rnd(), from: -1, blend: 1, tuch: farbig(sorts[p.sorte]) }); return true; } });
  /** Wo gerade Menschen sind, für den Verkehr: x, z hintereinander */ const orte = { n: 0, d: new Float32Array(1600) };
  /** Eine Kachel dazu: Streifen für die Menschen, Linien für die Boote. id: irgendein Objekt, unter dem sie wieder geht */
  function dazu(id: object, n: Lebensnetz) {
    G.dazu(id, n); const neu: Wat[] = [];
    for (let i = 0; i < n.wasserlinien.length; i += 4) { const [a, c, k, b] = n.wasserlinien.subarray(i, i + 4), pts = new Float32Array(c * 3), cum = new Float32Array(c); for (let j = 0; j < c; j++) { const q = (a + j) * 4; pts.set([n.wasser[q], n.wasser[q + 1], n.wasser[q + 2]], j * 3); if (j) cum[j] = cum[j - 1] + Math.hypot(pts[j * 3] - pts[j * 3 - 3], pts[j * 3 + 1] - pts[j * 3 - 2]); } if (cum[c - 1] > 4) neu.push({ id, pts, cum, len: cum[c - 1], kind: WASSER[k], half: n.wasser[a * 4 + 3], busy: b / 100, key: Math.round(pts[0]) * 7 + Math.round(pts[1]) * 13 }); }
    /* festgemachte Boote */ if (n.boote.length) neu.push({ id, pts: new Float32Array(6), cum: new Float32Array(2), len: 0, kind: 'kanal', half: 0, busy: 1, key: 0, liegt: n.boote });
    for (const w of neu) waters.push(w); if (boatReady) for (const w of neu) placeBoats(w); if (neu.length) fleet().catch(() => { /* ohne Boote geht es auch */ });
  }
  /** Kachel wieder weg: wer dort geht oder fährt, verschwindet weich */
  function fort(id: object) { G.fort(id); waters = waters.filter(w => w.id !== id); for (const b of boats) if (b.w.id === id) b.weg = true; }

  // ---------- Boote ----------
  function placeBoats(w: Wat) {
    if (w.liegt) { const B = w.liegt; for (let i = 0; i < B.length; i += LIEGT) { const type = BOOTE[B[i]]; if (boatSorts.has(type)) boats.push({ type, w, weg: false, s: 0, dir: 1, lat: 0, v: 0, x: B[i + 1], z: B[i + 3], y: B[i + 2], yaw: B[i + 4], moored: true, id: ++bootNr, fade: 0, narrow: false, turn: 0 }); } return; }
    const wi = w.key, has = (t: string) => boatSorts.has(t), ven = o.style === 2, asia = [7, 12, 14, 17].includes(o.style);
    const choose = (list: [string, number][], r: number) => { const ok = list.filter(l => has(l[0])); let sum = 0; for (const l of ok) sum += l[1]; if (!sum) return ''; let v = r * sum, k = 0; while (k < ok.length - 1 && (v -= ok[k][1]) > 0) k++; return ok[k][0]; };
    {
      const open = w.kind === 'see' || w.kind === 'meer' || w.kind === 'hafen', small = w.kind === 'teich';
      const move: [string, number][] = small ? [] : ven ? w.half >= 9 && w.kind !== 'meer' /* Canal Grande und Bacino */ ? [['gondel', 2], ['motorboot', 3], ['vaporetto', 2]] : w.busy > 1.2 /* nahe den Gondelständen */ ? [['gondel', 3], ['motorboot', 1]] : [['gondel', 2], ['motorboot', 3]] : asia ? [['flachboot', 4], ['motorboot', open ? 2 : .5]] : open ? [['motorboot', 1]] : w.kind === 'kanal' ? [['motorboot', 1], ['flachboot', .5]] : [['motorboot', 1]];
      const gap = (ven ? 70 : asia ? 140 : 220) / Math.max(.2, w.busy), narrow = w.half < 7, lane = w.half >= 3.2 ? Math.min(w.half * .45, 3) : 0, one = choose(move, hash(wi, 1));
      if (w.half >= 1.6 && one) for (let s = gap * (.2 + hash(wi, 2) * .6), n = 0; s < w.len - 6; s += gap * (.7 + hash(wi * 31 + n, 3) * .6), n++) { const type = narrow ? one : choose(move, hash(wi * 17 + n, 4)), info = boatSorts.get(type)!.info; if (info.wide > w.half * 1.5) continue; const dir = narrow || hash(wi * 13 + n, 5) < .5 ? 1 : -1, p = at(w, s);
          boats.push({ type, w, weg: false, s, dir, lat: lane, v: info.speed * (.85 + hash(n, 6) * .3), x: p.x - p.tz * lane * dir, z: p.z + p.tx * lane * dir, y: p.y, yaw: Math.atan2(p.tx * dir, p.tz * dir), moored: false, id: ++bootNr, fade: 0, narrow, turn: 0 }); }
    }
  }
  function stepBoat(b: Boat, dt: number) {
    if (b.moored) return; const w = b.w;
    if ((b.dir > 0 && b.s >= w.len - 1) || (b.dir < 0 && b.s <= 1)) { // am Ende: auf engem Wasser ausblenden und am anderen Ende neu beginnen, sonst wenden
      if (b.narrow) { b.turn = 1; if (b.fade <= 0) { b.s = b.dir > 0 ? 1.5 : w.len - 1.5; const p = at(w, b.s); b.x = p.x - p.tz * b.lat * b.dir; b.z = p.z + p.tx * b.lat * b.dir; b.yaw = Math.atan2(p.tx * b.dir, p.tz * b.dir); b.turn = 0; } return; } b.dir = -b.dir; }
    const p = at(w, clamp(b.s + b.dir * 6, 0, w.len)), L = b.lat * b.dir, Tx = p.x - p.tz * L, Tz = p.z + p.tx * L, gap = Math.hypot(Tx - b.x, Tz - b.z); b.s = clamp(b.s + b.dir * b.v * dt * clamp(1 + (6 - gap) * .3, .2, 2), 0, w.len);
    const dy = wrap(Math.atan2(Tx - b.x, Tz - b.z) - b.yaw), go = b.v * dt * Math.max(.35, Math.cos(dy)); b.yaw += Math.sign(dy) * Math.min(Math.abs(dy), .45 * dt); b.x += Math.sin(b.yaw) * go; b.z += Math.cos(b.yaw) * go; b.y += (p.y - b.y) * Math.min(1, dt);
  }

  // ---------- Jedes Bild ----------
  const SI = sicht({ haus: o.verdeckt ? (a, b, c, d) => o.verdeckt!(a, b, c, d, 2) : undefined });
  const M = new Matrix4(), M2 = new Matrix4(), Q = new Quaternion(), Q2 = new Quaternion(), V = new Vector3(), S = new Vector3(), F = new Vector3(), E = new Vector3();
  const nearN: number[] = [], farN: number[] = [];
  function put(si: number, m: Matrix4, clipName: string, ph: number, from: number, blend: number, fade: number, near: boolean, tuch: readonly [number, number]) {
    const s = sorts[si], mesh = near ? s.netz?.near : s.netz?.far; if (!mesh) return; const n = near ? nearN : farN, i = n[si]; if (i >= CAP) return; const k = s.clips[clipName] ?? s.clips.steh, f = ph * k.n, f0 = Math.floor(f) % k.n, a = mesh.geometry.getAttribute('aAnim') as InstancedBufferAttribute;
    (mesh.geometry.getAttribute('aTuch') as InstancedBufferAttribute).setXY(i, tuch[0], tuch[1]); mesh.setMatrixAt(i, m); if (from >= 0 && blend < 1) a.setXYZW(i, from, k.start + f0, blend * blend * (3 - 2 * blend), fade); else a.setXYZW(i, k.start + f0, k.start + (f0 + 1) % k.n, f - Math.floor(f), fade); n[si] = i + 1;
  }
  /** dt in Sekunden. fahrer: wo jeder Läufer oder Radfahrer als Nächstes langkommt, damit ihm niemand im Weg steht */
  function update(dt: number, cam: Camera, fahrer: Fahrer[] = [], /** Uhr der Ampeln in Sekunden */ ampeluhr = 0, /** 0 Tag bis 1 Nacht */ nacht = 0) {
    dt = Math.min(dt, .1); clock += dt; cam.getWorldPosition(E); cam.getWorldDirection(F); SI.bild(cam, dt); const fl = Math.hypot(F.x, F.z) || 1, reach = B.reach, fx = F.x / fl, fz = F.z / fl;
    counts.vorn = 99; counts.menge = counts.bilder = 0; counts.people = counts.near = counts.far = counts.boats = counts.crew = counts.tris = counts.calls = 0;
    for (let i = 0; i < sorts.length; i++) nearN[i] = farN[i] = 0; let blobs = 0; orte.n = 0; FE.beginne();
    const merke = (x: number, z: number) => { if (orte.n < 800) { orte.d[orte.n * 2] = x; orte.d[orte.n * 2 + 1] = z; orte.n++; } };
    /** Einen Menschen zeichnen: nah als Figur, fern als Bild */ const zeige = (si: number, b: Bild, c: string, x: number, y: number, z: number, yaw: number, gross: number, fade: number, d: number) => { const S0 = sorts[si], near = d < B.near; if ((d > B.bild || !S0.netz) && c !== 'sitz' && FE.setz(S0.id, x, y, z, yaw, fernbild(c, b.ph), fade, gross, b.tuch[0], b.tuch[1])) counts.bilder++; else { if (!S0.netz) return; M.compose(V.set(x, y, z), Q.setFromAxisAngle(UP, yaw), S.setScalar(gross)); put(si, M, c, b.ph, b.from, b.blend, fade, near, b.tuch); }
      counts.people++; if (blobs < FLECKEN && (B.shadow === 0 || (!near && B.shadow === 1) || d < 30 || d > B.bild)) { const r = (c === 'sitz' ? 1.1 : .78) * fade; M.compose(V.set(x, y + .025, z), Q.identity(), S.set(r, 1, r)); blob.setMatrixAt(blobs++, M); } };
    let figur = 0; for (const f of fahrer) if (f.v !== undefined) { const l = (f.x - E.x) * fx + (f.z - E.z) * fz; if (l > 1 && l < 14 && Math.abs((f.x - E.x) * fz - (f.z - E.z) * fx) < l * .35 && (!figur || l < figur)) figur = l; }
    if (sorts.length && B.people && G.netze()) {
      /* Auf Plätzen stehen mehr, als gehen: Was an Gehenden frei bleibt, dürfen Stehende füllen */ let gehend = 0; for (const m of G.leute) if (m.an && m.fest < 0) gehend++; const stehend = Math.max(B.fest, Math.min(Math.round(B.fest * 1.45), CAP - 24 - gehend));
      G.bild(dt, { x: E.x, y: E.y, z: E.z, fx, fz, figur }, fahrer, { reichweite: reach, max: B.people, /* nachts leeren sich auch die Plätze */ fest: Math.round(stehend * Math.min(1, dayFactor(hour) * 1.2) * (1 - .4 * nacht)), dichte: busy * dayFactor(hour) * (1 - .35 * nacht) });
      for (const m of G.leute) { if (!m.an) continue; merke(m.x, m.z); const S0 = sorts[m.sorte], b = bilder[m.nr], dx = m.x - E.x, dz = m.z - E.z, d = Math.hypot(dx, dz); if (!S0) continue;
        const c = S0.clips[m.clip] ? m.clip : 'steh'; if (c !== b.clip) { const k = S0.clips[b.clip]; if (k && m.fade > 0) { b.from = k.start + Math.floor(b.ph * k.n) % k.n; b.blend = 0; } b.clip = c; b.ph = rnd(); }
        // Beim Gehen bestimmt der zurückgelegte Weg den Schritt, so rutscht kein Fuß
        const k = S0.clips[c], g = k.v > 0; b.ph = (b.ph + (g ? m.weg / (k.v * k.dur * m.gross || 1) : dt / k.dur)) % 1; if (b.blend < 1) b.blend = Math.min(1, b.blend + dt * 3);
        // Rund um die Kamera und auf dem Blick zur Figur ist niemand zu sehen, sonst schneidet der Bildrand ihn an (gilt für jede Kamera, auch „Hinten“)
        const fade = Math.min(m.fade, m.nah, 1 - smooth(reach * .84, reach * .98, d)); if (fade <= .01 || !SI.mensch(m.nr, m.x, m.y, m.z, clock, B.shadow > 0)) continue;
        zeige(m.sorte, b, c, m.x, m.y, m.z, m.yaw, m.gross, fade, d); if (d < counts.vorn && dx * fx + dz * fz > d * .85 && (o.strecke?.(m.x, m.z) ?? 0) < 4) counts.vorn = d;
}
    }
    if (sorts.length && B.menge) { const t0 = performance.now(); ME.schritt(dt, ampeluhr, { x: E.x, y: E.y, z: E.z, fx, fz, figur }, fahrer, B.menge, B.mengeWeit); if (mengenbild.size > ME.leute.length + 150) { const da = new Set(ME.leute.map(p => p.nr)); for (const nr of mengenbild.keys()) if (!da.has(nr)) mengenbild.delete(nr); }
      for (const m of ME.leute) { merke(m.x, m.z0); const S0 = sorts[m.sorte], b = mengenbild.get(m.nr), d = Math.hypot(m.x - E.x, m.z0 - E.z); if (!S0 || !b) continue; const c = S0.clips[m.clip] ? m.clip : 'steh'; if (c !== b.clip) { const k = S0.clips[b.clip]; if (k && m.fade > 0) { b.from = k.start + Math.floor(b.ph * k.n) % k.n; b.blend = 0; } b.clip = c; if (c !== 'geh') b.ph = rnd(); }
        const k = S0.clips[c]; b.ph = (b.ph + (k.v > 0 ? m.weg / (k.v * k.dur * m.gross || 1) : dt / k.dur)) % 1; if (b.blend < 1) b.blend = Math.min(1, b.blend + dt * 4); const fade = Math.min(m.fade, m.nah, 1 - smooth(B.mengeWeit + 22, B.mengeWeit + 40, d)); if (fade <= .01 || !SI.mensch(1e6 + m.nr, m.x, m.y, m.z0, clock, B.shadow > 0)) continue; zeige(m.sorte, b, c, m.x, m.y, m.z0, m.yaw, m.gross, fade, d); counts.menge++; } counts.mengeMs += (performance.now() - t0 - counts.mengeMs) * .05; }
    FE.ende(); if (FE.zahl()) { counts.calls++; counts.tris += FE.zahl() * 2; }
    // Boote: alle fahren weiter, gezeichnet werden nur die nahen
    const cnt = new Map<string, number>(); let shown = 0;
    if (boatReady) for (const b of boats) { const d = Math.hypot(b.x - E.x, b.z - E.z); if (d > B.water + 60) { if (b.weg) b.fade = 0; continue; } stepBoat(b, dt); const vis = d < B.water && shown < B.boats && !(B.crew ? false : !b.moored && boatSorts.get(b.type)!.info.crew.some(c => !c.opt)) ? 1 - smooth(B.water * .86, B.water * .99, d) : 0;
        b.fade = clamp(b.fade + (b.turn || b.weg ? -1.2 : 1.2) * dt, 0, 1); const fade = Math.min(b.fade, vis); if (fade <= .01) continue; const bs = boatSorts.get(b.type)!; if (!SI.imBild(b.x, b.y + 1, b.z, bs.info.len / 2 + 2)) { shown++; continue; } const i = cnt.get(b.type) ?? 0; if (i >= 32) continue; cnt.set(b.type, i + 1); shown++;
        const w = bob(b.x, b.z, clock + b.id * 1.7), lean = b.moored ? 1 : .6; M.compose(V.set(b.x, b.y + w.y, b.z), Q.setFromAxisAngle(UP, b.yaw).multiply(Q2.setFromAxisAngle(AX, w.pitch * lean)).multiply(Q2.setFromAxisAngle(AZ, w.roll * lean)), S.setScalar(1));
        bs.mesh.setMatrixAt(i, M); bs.fade.setX(i, fade); counts.boats++; counts.tris += bs.info.tris;
        const moving = !b.moored, ph = (clock / 2.8 + b.id * .37) % 1;
        if (bs.oar && bs.oarFade && bs.info.oar) { const sw = moving ? Math.sin(ph * 6.283) * bs.info.oar.swing : -.5; M2.compose(V.fromArray(bs.info.oar.p), Q2.setFromAxisAngle(UP, sw), S.setScalar(1)).premultiply(M); bs.oar.setMatrixAt(i, M2); bs.oarFade.setX(i, moving ? fade : 0); }
        if (B.crew && sorts.length && d < Math.max(reach, 70)) bs.info.crew.forEach((c, ci) => { if (c.opt ? (tier < 2 || hash(b.id, 60 + ci) > (moving ? .7 : .22)) : !moving) return; let si = Math.floor(hash(b.id, 70 + ci) * sorts.length); if (c.clip === 'ruder') { si = sorts.findIndex(s => s.sex === 'm' && !s.tags.includes('buero') && !s.tags.includes('kind')); if (si < 0) si = 0; }
            M2.compose(V.fromArray(c.p), Q2.setFromAxisAngle(UP, c.yaw ?? 0), S.setScalar(1)).premultiply(M); put(si, M2, c.clip, c.clip === 'ruder' ? ph : (clock / 6 + hash(b.id, 80 + ci)) % 1, -1, 1, fade, d < B.near, c.clip === 'ruder' ? OHNE : farbig(sorts[si], hash(b.id, 90 + ci), hash(b.id, 95 + ci))); counts.crew++; }); }
    if (boats.some(b => b.weg && b.fade <= 0)) boats = boats.filter(b => !b.weg || b.fade > 0);
    for (const [name, bs] of boatSorts) { const n = cnt.get(name) ?? 0; bs.mesh.count = n; bs.mesh.visible = n > 0; bs.mesh.instanceMatrix.needsUpdate = true; bs.fade.needsUpdate = true; if (n) counts.calls++; if (bs.oar && bs.oarFade) { bs.oar.count = n; bs.oar.visible = n > 0; bs.oar.instanceMatrix.needsUpdate = true; bs.oarFade.needsUpdate = true; if (n) counts.calls++; } }
    sorts.forEach((s, i) => { if (s.netz) for (const [mesh, n, t] of [[s.netz.near, nearN[i], s.tris[0]], [s.netz.far, farN[i], s.tris[1]]] as [InstancedMesh, number, number][]) { mesh.count = n; mesh.visible = n > 0; /* sonst kostet auch ein leeres Netz einen Aufruf */ if (!n) continue; mesh.instanceMatrix.needsUpdate = true; (mesh.geometry.getAttribute('aAnim') as InstancedBufferAttribute).needsUpdate = true; (mesh.geometry.getAttribute('aTuch') as InstancedBufferAttribute).needsUpdate = true; counts.calls++; counts.tris += n * t; if (mesh === s.netz.near) counts.near += n; else counts.far += n; } });
    blob.count = blobs; blob.visible = blobs > 0; blob.instanceMatrix.needsUpdate = true; if (blobs) counts.calls++;
  }

  /** Stufe oder Uhrzeit im Lauf ändern. Eine höhere Stufe lädt weitere Menschen und schärfere Bilder nach */
  function set(p: { tier?: Tier; time?: number }) {
    if (p.time != null) hour = p.time;
    if (p.tier != null && p.tier !== tier) { const up = p.tier > tier; tier = p.tier; B = LIFE[tier]; shadows(); if (!B.people) G.leeren(); else { let n = 0; for (const m of G.leute) if (m.an && ++n > B.people + B.fest) m.raus = true; } if (up) people().catch(() => { /* bleibt bei dem, was da ist */ }); }
  }
  const ready = people().catch(() => { /* ohne Menschen geht es auch */ });
  return { group, /** fertig, sobald die Menschen der Stufe geladen sind */ ready, /** fertig, sobald auch die Boote da sind */ settled: () => Promise.all([ready, boatLoad?.catch(() => { /* ohne Boote */ })]).then(() => { /* nichts */ }), dazu, fort, /** Überwege einer Kachel */ wege: ME.dazu, wegeFort: ME.fort, belegt: ME.belegt, wagen: ME.wagen, orte, gedraenge: ME.leute, /** Feste Plätze einer Kachel, z. B. Bänke: je fünf Zahlen x, y, z, Blickrichtung, Art (0 steht, 1 sitzt, 2 redet) */ fest: G.fest, tueren: G.tueren, herde: G.herde, update, set, leute: G.leute as readonly Mensch[],
    /** Zahlen des letzten Bildes: Menschen, davon nah und fern, Boote, Menschen in Booten, Dreiecke, Zeichenaufrufe (ohne Schatten) */
    stats: () => ({ ...counts, sorts: sorts.length }),
    dispose() { dead = true; gen++; FE.dispose(); sorts.forEach(drop); sorts.length = 0; for (const b of boatSorts.values()) { b.mesh.geometry.dispose(); (b.mesh.material as Material).dispose(); b.mesh.dispose(); if (b.oar) { b.oar.geometry.dispose(); (b.oar.material as Material).dispose(); b.oar.dispose(); } } boatSorts.clear(); for (const m of boatMaps) m.dispose(); blobGeo.dispose(); blobMat.dispose(); blobTex.dispose(); blob.dispose(); group.clear(); } };
}
export type Life = ReturnType<typeof life>;

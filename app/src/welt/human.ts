// Menschenfiguren der 3D-Welt: sechzehn Menschen aus der Rocketbox-Sammlung von Microsoft (MIT-Lizenz). Blender zerlegt sie in einen Körper je
// Geschlecht und einen Kopf je Mensch (scripts/blender/people_*.py), der Kopf sitzt nahtlos auf dem Hals. Kleidung malt die Grafikkarte auf die Haut:
// jede Ecke des Körpers weiß, wie weit sie am Arm (Rot) oder am Bein (Grün) liegt und ob sie zum Rumpf gehört (Blau). So kosten Farben und Schnitte
// nichts beim Laden. Läufer bekommen aufgezeichnete Bewegungen, Radfahrer werden jedes Bild neu aufs Rad gesetzt. Vorn ist +z, links +x
import { weltdatei } from './weltquelle.ts';
import { AnimationClip, AnimationMixer, Bone, BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, Float32BufferAttribute, Group, ImageBitmapLoader, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NoColorSpace, Quaternion, QuaternionKeyframeTrack, SRGBColorSpace, Skeleton, SkinnedMesh, Sphere, Texture, TextureLoader, Vector2, Vector3, Vector4, VectorKeyframeTrack, type Camera, type InterleavedBufferAttribute, type Material, type Object3D } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Bildlader, packtBilder } from './bildlader';
import { decode, gender, type Look } from '../lib/look';
import { device, guessTier, tierChoice, type Tier } from './worldtier';
import { einmal, holeJson, nochmal } from './adresse.ts';

/** Maße des Rads in Metern, auf die Rad und Fahrer gemeinsam bauen: Achsen, Tretlager, Kurbel, Sattel und Griff an den Bremshebeln */
export const FIT = { rear: -.5, front: .53, wheel: .34, bbY: .275, bbZ: -.095, crank: .1725, pedalX: .118, saddleY: .93, saddleZ: -.31, hoodX: .2, hoodY: .962, hoodZ: .462 };
/** Ab dieser Entfernung zur Kamera (out) reicht das vereinfachte Netz, unter back wird wieder das volle gezeigt. Je Grafikstufe, damit eine Gruppe von Freunden auf schwachen Rechnern wenig kostet. Die eigene Figur steht rund 5 m vor der Kamera und bleibt fein */
export const FAR: readonly { out: number; back: number }[] = [{ out: 6.6, back: 6 }, { out: 8, back: 7 }, { out: 16, back: 14 }, { out: 40, back: 35 }];

/** crank: Winkel der Kurbel, damit die Füße auf den Pedalen bleiben. far: ob gerade das vereinfachte Netz gezeigt wird */
export type Body = { root: Object3D; update: (dt: number, v: number, crank: number) => void; dispose: () => void; readonly far: boolean; /** Eine Hand hält etwas (Leine), nur beim Laufen. null: beide Arme schwingen */ halt: (h: Halt | null) => void; /** Mitte der geschlossenen Hand im Raum der Figur nach dem letzten update */ hand: (seite: 1 | -1, out: Vector3) => Vector3 };
/** seite 1 links, -1 rechts. ziel: wohin die Faust soll, im Raum der Figur. stark 0 bis 1 */
export type Halt = { seite: 1 | -1; ziel: Vector3; stark: number };
type G = 'm' | 'f';
type Index = { body: Record<G, { skin: number[]; neck: number[]; up: number[]; head: number[] }>; people: { id: string; g: G; skin: number[]; hair: boolean; nrm: boolean; top: number; eye: number[] | null }[] };
/** leg: Beinlänge der Aufnahme. Je Bewegung: v ist ihr Tempo in m/s, d die Drehung jedes Knochens im Raum gegenüber der Ruhelage, hips die Lage des Beckens */
type Moves = { leg: number; clips: Record<string, { dur: number; v: number; t: number[]; hips: number[]; d: Record<string, number[]> }> };
/** Ruhelage eines Knochens. p: Abstand zum Elternknochen, q: Drehung gegenüber dem Elternknochen, mq: Drehung im Raum der Figur, dir: wohin er zeigt, wp: Lage im Raum der Figur, inv: macht aus dem Raum der Figur den des Knochens */
type Rest = { p: Vector3; q: Quaternion; mq: Quaternion; dir: Vector3; wp: Vector3; parent: string; inv: Matrix4 };
/** Ein Netz, das an die Knochen des Körpers gehängt wird. joints: nur die Knochen, an denen wirklich etwas hängt */
type Part = { geo: BufferGeometry; joints: string[]; mat: string };
type Base = { hips: Object3D; rest: Map<string, Rest>; clips: Record<string, AnimationClip>; speed: Record<string, number>; parts: Part[]; curl: Map<string, Vector3> };
type U = Record<string, { value: unknown }>;

const DIR = weltdatei('models/people/');
/** Kugel um die ganze Figur in jeder Haltung: Wer hinter der Kamera ist, wird nicht gezeichnet */
const RAUM = new Sphere(new Vector3(0, .95, 0), 1.35);
const X = new Vector3(1, 0, 0), ID = new Quaternion(), ONE = new Matrix4(), tq = new Quaternion(), ta = new Vector3(), tb = new Vector3();
const SIDES = ['Left', 'Right'], LIMB = ['Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot'], TRUNK = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'];
/** Welcher Knochen am Ende eines Glieds ansetzt: daraus ergibt sich, wohin das Glied zeigt */
const KIDS = [['Arm', 'ForeArm'], ['ForeArm', 'Hand'], ['Hand', 'Finger2'], ['UpLeg', 'Leg'], ['Leg', 'Foot'], ['Foot', 'ToeBase']];
/** Hautton heller oder dunkler als fotografiert: Faktor je Farbkanal */
const TONE = [[.5, .46, .43], [.72, .69, .67], [1, 1, 1], [1.17, 1.19, 1.21], [1.32, 1.36, 1.4]];
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));

let AUTO: Tier | null = null;
/** Grafikstufe, wenn der Aufrufer keine nennt: die gewählte, sonst aus dem Gerät geschätzt */
export function autoTier(): Tier {
  const c = tierChoice(); if (c !== 'auto') return c; if (AUTO !== null) return AUTO; // die Wahl kann sich in der Welt ändern, die Schätzung nicht
  let gl: WebGLRenderingContext | WebGL2RenderingContext | null = null; try { const cv = document.createElement('canvas'); gl = cv.getContext('webgl2') ?? cv.getContext('webgl'); } catch { /* ohne Grafik: vorsichtig schätzen */ }
  const t = guessTier(device(gl)); gl?.getExtension('WEBGL_lose_context')?.loseContext(); return AUTO = t;
}

let INDEX: Promise<Index> | null = null;
/* Was nicht lädt, wird vergessen: der nächste Versuch (avatar.ts) fragt dann wirklich noch einmal */ const index = () => INDEX ??= holeJson<Index>(DIR + 'people.json').catch(e => { INDEX = null; throw e; });
const FILES = new Map<string, Promise<Object3D>>(), TEX = new Map<string, Promise<Texture | null>>();
/** In der Welt gepackte Bilder: Ihre Daten liegen nur auf der Grafikkarte dieser einen Welt. Darum gehen sie mit der letzten Figur, die sie trägt, statt wie TEX für die nächste Ansicht liegen zu bleiben */
const GEPACKT = new Map<string, { p: Promise<Texture | null>; n: number }>(), lader = new Bildlader();
/** Bild für eine Figur. frei: was sie beim Verschwinden wegräumt */
function bild(file: string, srgb: boolean, frei: { dispose: () => void }[]): Promise<Texture | null> {
  if (!packtBilder()) return tex(file, srgb);
  let e = GEPACKT.get(file); if (!e) { const q = e = { n: 0, p: lader.loadAsync(DIR + file, { farbe: srgb, flipY: false }).then(t => { t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace; t.anisotropy = 4; return t; }).catch(() => { if (GEPACKT.get(file) === q) GEPACKT.delete(file); return null; }) }; GEPACKT.set(file, e); }
  const q = e; q.n++; let weg = false; frei.push({ dispose() { if (weg) return; weg = true; if (--q.n) return; if (GEPACKT.get(file) === q) GEPACKT.delete(file); void q.p.then(t => t?.dispose()); } }); return q.p;
}
const glb = (file: string) => { let p = FILES.get(file); if (!p) FILES.set(file, p = nochmal(() => new GLTFLoader().loadAsync(DIR + file)).then(g => { g.scene.updateMatrixWorld(true); return g.scene; }).catch(e => { FILES.delete(file); throw e; })); return p; };
/** Bild laden, einmal für alle Figuren. Der Alphakanal trägt Kennungen, darf also nicht in die Farbe gerechnet werden */
function tex(file: string, srgb: boolean) {
  let p = TEX.get(file); if (p) return p;
  const set = (t: Texture) => { t.flipY = false; t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t; };
  p = (typeof createImageBitmap === 'function' ? new ImageBitmapLoader().setOptions({ premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).loadAsync(DIR + file).then(b => set(new Texture(b))) : new TextureLoader().loadAsync(DIR + file).then(set)).catch(() => { TEX.delete(file); return null; });
  TEX.set(file, p); return p;
}

/** Holt die Netze aus einer geladenen Datei und kürzt ihre Knochenliste auf die Knochen, an denen wirklich Ecken hängen */
function partsOf(scene: Object3D): Part[] {
  const out: Part[] = [];
  scene.traverse(o => {
    const m = o as SkinnedMesh; if (!m.isSkinnedMesh) return;
    const geo = m.geometry, si = geo.getAttribute('skinIndex') as BufferAttribute | InterleavedBufferAttribute, sw = geo.getAttribute('skinWeight') as BufferAttribute | InterleavedBufferAttribute, used = new Map<number, number>(), joints: string[] = [], idx = new Uint8Array(si.count * 4); /* Das Becken ist immer Knochen 0, der Saum des Oberteils richtet sich danach */ const becken = m.skeleton.bones.findIndex(b => b.name === 'Hips'); if (becken >= 0) { used.set(becken, 0); joints.push('Hips'); }
    for (let i = 0; i < si.count; i++) for (let c = 0; c < 4; c++) { if (sw.getComponent(i, c) <= 0) continue; const j = si.getComponent(i, c); let k = used.get(j); if (k === undefined) { k = joints.length; used.set(j, k); joints.push(m.skeleton.bones[j].name); } idx[i * 4 + c] = k; }
    geo.setAttribute('skinIndex', new BufferAttribute(idx, 4)); out.push({ geo, joints, mat: (m.material as Material).name });
  });
  return out;
}

const BASES = new Map<G, Promise<Base | null>>();
/** Körper und Bewegungen eines Geschlechts, einmal geladen. Klappt es nicht, bleibt es bei der einfachen Figur */
function base(g: G) {
  let p = BASES.get(g); if (p) return p;
  p = Promise.all([glb(`body_${g}.glb`), holeJson<Moves>(DIR + `moves_${g}.json`)]).then(([scene, moves]) => {
    const hips = scene.getObjectByName('Hips'), rest = new Map<string, Rest>(), order: string[] = []; if (!hips || !scene.getObjectByName('LeftToeBase')) return null;
    hips.traverse(o => { if ((o as Mesh).isMesh) return; order.push(o.name); rest.set(o.name, { p: o.position.clone(), q: o.quaternion.clone(), mq: o.getWorldQuaternion(new Quaternion()), dir: new Vector3(0, 1, 0), wp: o.getWorldPosition(new Vector3()), parent: o.parent?.name ?? '', inv: o.matrixWorld.clone().invert() }); });
    for (const s of SIDES) for (const [n, kid] of KIDS) { const a = rest.get(s + n), b = rest.get(s + kid); if (a && b) a.dir = b.wp.clone().sub(a.wp).normalize(); }
    // Finger: um welche Achse (im Raum des Knochens) sie sich zur Handfläche krümmen. Die Handfläche zeigt in der Ruhelage nach unten
    const curl = new Map<string, Vector3>();
    for (const s of SIDES) for (let i = 1; i <= 4; i++) for (const j of ['', '1', '2']) {
      const n = `${s}Finger${i}${j}`, a = rest.get(n), b = rest.get(`${s}Finger${i}${j === '' ? '1' : j === '1' ? '2' : 'Nub'}`) ?? rest.get(`${s}Finger${i}2`); if (!a || !b || a === b) continue;
      const d = b.wp.clone().sub(a.wp); if (d.lengthSq() < 1e-8) d.copy(rest.get(s + 'Hand')!.dir); d.normalize();
      const down = new Vector3(0, -1, 0).addScaledVector(d, d.y).normalize(); curl.set(n, d.cross(down).normalize().applyQuaternion(a.mq.clone().invert()));
    }
    // Bewegungen: aus der Drehung im Raum wird die Drehung gegenüber dem Elternknochen. Die Höhe des Beckens wird auf die Beinlänge dieser Figur umgerechnet
    const k0 = ((rest.get('LeftLeg')?.p.length() ?? .4) + (rest.get('LeftFoot')?.p.length() ?? .4)) / moves.leg, clips: Record<string, AnimationClip> = {}, speed: Record<string, number> = {};
    for (const [name, c] of Object.entries(moves.clips)) {
      const n = c.t.length, W = new Map<string, Quaternion[]>(), tracks: (QuaternionKeyframeTrack | VectorKeyframeTrack)[] = [];
      for (const b of order) {
        const r = rest.get(b)!, d = c.d[b], pw = W.get(r.parent), w: Quaternion[] = [], loc: number[] = []; let prev: Quaternion | null = null, moving = false;
        for (let k = 0; k < n; k++) {
          const pk = pw ? pw[k] : ID, o = d ? (d.length === 4 ? 0 : k * 4) : 0, wk = d ? new Quaternion(d[o], d[o + 1], d[o + 2], d[o + 3]).multiply(r.mq) : pk.clone().multiply(r.q); w.push(wk); if (!d) continue;
          const l = pk.clone().invert().multiply(wk); if (prev && l.dot(prev) < 0) l.set(-l.x, -l.y, -l.z, -l.w); if (prev && l.dot(prev) < 1 - 1e-7) moving = true; prev = l; loc.push(l.x, l.y, l.z, l.w);
        }
        W.set(b, w); if (d) tracks.push(new QuaternionKeyframeTrack(b + '.quaternion', moving ? c.t : [0], moving ? loc : loc.slice(0, 4)));
      }
      tracks.push(new VectorKeyframeTrack('Hips.position', c.t, c.hips.map(x => x * k0))); clips[name] = new AnimationClip(name, c.dur, tracks); speed[name] = c.v;
    }
    return { hips, rest, clips, speed, parts: partsOf(scene), curl };
  }).catch(e => { BASES.delete(g); einmal('Figur ' + g, e); return null; });
  BASES.set(g, p); return p;
}
const PARTS = new Map<string, Promise<Part[]>>();
const partsFile = (file: string) => { let p = PARTS.get(file); if (!p) PARTS.set(file, p = glb(file).then(partsOf).catch(e => { PARTS.delete(file); throw e; })); return p; };

/** Knochenbaum einer Figur nachbauen, ohne die Netze */
function tree(src: Object3D): Object3D { const b = new Bone(); b.name = src.name; b.position.copy(src.position); b.quaternion.copy(src.quaternion); b.scale.copy(src.scale); for (const k of src.children) if (!(k as Mesh).isMesh) b.add(tree(k)); return b; }

// ---------- Kleidung und Haut ----------
const V_HEAD = 'attribute vec4 color;\nvarying vec4 vZone; varying vec3 vRest;', V_BODY = 'vZone = color; vRest = position;';
// Höhe über dem Boden, gemessen am bewegten Becken: so bleibt der Saum beim Laufen eine gerade Linie und zackt nicht mit den Oberschenkeln
const V_SAUM = `#ifdef USE_SKINNING
{ mat4 H = getBoneMatrix(0.); vSaum = dot(H[1].xyz, skinned.xyz - H[3].xyz) / dot(H[1].xyz, H[1].xyz); }
#else
vSaum = position.y;
#endif`;
const F_BODY_HEAD = `varying vec4 vZone; varying vec3 vRest; varying float vSaum;
uniform vec3 uTop, uLow, uAccent, uShoe, uSock, uSkin, uNeck, uUp; uniform vec4 uCut, uFit; uniform float uBike;
float figFab = 0.0;
// 1 dort, wo x unter der Schwelle t liegt, mit einem genau ein Bildpunkt breiten Übergang: so bleiben Säume aus jeder Entfernung scharf
float figEdge(float x, float t) { return clamp((t - x) / max(fwidth(x), 1e-5) + .5, 0., 1.); }`;
const F_BODY = `{
  // Kennung im Alphakanal: 1 Haut, 0.75 Socke, 0.5 Schuh
  float code = diffuseColor.a; diffuseColor.a = 1.0;
  float skin = smoothstep(.86, .9, code), shoe = 1. - smoothstep(.58, .66, code), sock = (1. - skin) * (1. - shoe);
  float arm = vZone.r, leg = vZone.g, torso = step(.5, vZone.b);
  // Halsausschnitt: eine Kugel um den Halsansatz, nach vorn versetzt, damit er vorn tiefer sitzt
  float nd = length(vRest - uNeck - vec3(0., 0., uFit.y)), front = vRest.z - uNeck.z;
  float top = figEdge(arm, uCut.x) * (uFit.z < 0. ? figEdge(-vSaum, uFit.z) * figEdge(leg, .33) : figEdge(leg, uFit.z)) * (1. - figEdge(nd, uFit.x)) * skin;
  float low = figEdge(leg, uCut.y) * (1. - figEdge(leg, .19)) * skin, sockLeg = (1. - figEdge(leg, uCut.z)) * skin;
  vec3 col = diffuseColor.rgb * uSkin;
  col = mix(col, diffuseColor.rgb * uSock, sock); col = mix(col, diffuseColor.rgb * uShoe, shoe); col = mix(col, uSock * .9, sockLeg);
  // Hose mit schmalem Abschlussband
  col = mix(col, mix(uLow, uAccent, (1. - figEdge(leg, uCut.y - .016)) * uBike), low);
  // Oberteil mit Muster: 1 Brustband, 2 abgesetzte Ärmel, 3 Streifen
  vec3 tc = uTop; float pat = uCut.w;
  if (pat > .5 && pat < 1.5) tc = mix(tc, uAccent, torso * figEdge(abs(vRest.y - uFit.w), .05));
  else if (pat > 1.5 && pat < 2.5) tc = mix(tc, uAccent, 1. - figEdge(arm, .2));
  else if (pat > 2.5) { float sx = vRest.x / .085 + .25, tri = abs(fract(sx) - .5); tc = mix(tc, uAccent, torso * clamp((.25 - tri) / max(fwidth(sx), 1e-5) + .5, 0., 1.)); }
  // Bündchen an den Ärmeln, beim Trikot auch der Kragen, und der Reißverschluss vorn
  tc = mix(tc, uAccent, clamp((1. - figEdge(arm, uCut.x - .028)) + figEdge(nd, uFit.x + .014) * uBike, 0., 1.));
  tc *= 1. - .4 * uBike * torso * step(0., front) * figEdge(abs(vRest.x), .003);
  col = mix(col, tc, top); figFab = max(max(top, low), sockLeg); diffuseColor.rgb = col;
}`;
const F_HEAD_HEAD = 'varying vec4 vZone; varying vec3 vRest; uniform vec3 uTone; float figGloss = 0.0;';
// Alphakanal des Kopfbilds: 0.5 keine Haut, 1 Haut. Die Farbe je Ecke gleicht den Hals an den Körper an (halbiert abgelegt). Augen und Zähne glänzen
const F_HEAD = `{ float m = clamp((diffuseColor.a - .5) * 2., 0., 1.); diffuseColor.a = 1.0; diffuseColor.rgb *= vZone.rgb * 2. * mix(vec3(1.), uTone, m); figGloss = (1. - m) * step(vMapUv.x, .36) * step(.62, vMapUv.y); }`;

/** Haut und Kleidung des Körpers. Alle Figuren teilen sich ein Programm, nur die Werte unterscheiden sich */
function clothMat(map: Texture | null, normalMap: Texture | null, u: U) {
  const m = new MeshStandardMaterial({ map, normalMap, roughness: .6, metalness: 0 }); m.normalScale = new Vector2(1, -1);
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vSaum;\n' + V_HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + V_BODY).replace('#include <skinning_vertex>', '#include <skinning_vertex>\n' + V_SAUM);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + F_BODY_HEAD).replace('#include <map_fragment>', '#include <map_fragment>\n' + F_BODY)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .8, figFab);').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(mix(normal, nonPerturbedNormal, figFab));');
  };
  m.customProgramCacheKey = () => 'figur-koerper'; return m;
}
function headMat(map: Texture | null, normalMap: Texture | null, u: U) {
  const m = new MeshStandardMaterial({ map, normalMap, roughness: .58, metalness: 0 }); m.normalScale = new Vector2(1, -1);
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + V_HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + V_BODY);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + F_HEAD_HEAD).replace('#include <map_fragment>', '#include <map_fragment>\n' + F_HEAD).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .12, figGloss);');
  };
  m.customProgramCacheKey = () => 'figur-kopf'; return m;
}
/** Haare sind flache Blätter mit durchsichtigen Rändern. Ihre Normalen zeigen vom Schädel weg, auch auf der Rückseite. Was unter Helm oder Kappe läge, wird nicht gezeichnet */
function hairMat(map: Texture | null, u: U) {
  const m = new MeshStandardMaterial({ map, alphaTest: .42, side: DoubleSide, roughness: .82, metalness: 0 });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest; uniform vec3 uHatAt, uHatSize;').replace('#include <map_fragment>', '#include <map_fragment>\nif (uHatSize.x > 0. && length((vRest - uHatAt) / uHatSize) < 1.) discard;')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal); nonPerturbedNormal = normal;');
  };
  m.customProgramCacheKey = () => 'figur-haar'; return m;
}

/** Gelenk zwischen a und b bei zwei Gliedern der Längen l1 und l2. bend sagt, wohin es knickt */
function joint(a: Vector3, b: Vector3, l1: number, l2: number, bend: Vector3, out: Vector3) {
  ta.subVectors(b, a); const L = Math.max(1e-3, Math.min(ta.length(), l1 + l2 - 1e-3)), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); ta.normalize();
  tb.copy(bend).addScaledVector(ta, -bend.dot(ta)).normalize(); return out.copy(a).addScaledVector(ta, x).addScaledVector(tb, h);
}

const ss = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const mesh = (pos: number[], idx: number[], uv?: number[]) => { const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(pos, 3)); if (uv) g.setAttribute('uv', new Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g; };
/** Höhe des Rands einer Schale in Einheiten ihrer Halbachse: vorn, an der Seite und hinten. Der Winkel 0 ist vorn */
const rimOf = (front: number, side: number, back: number) => { const a = (front + back + 2 * side) / 4, c = a - side, d = (front - back) / 2; return (phi: number) => a + d * Math.cos(phi) + c * Math.cos(2 * phi); };
/** Schale über dem Kopf in Einheitsgröße: oben geschlossen, der Rand folgt rim, long streckt sie nach hinten. Das Bild schaut von oben auf die Schale. k verkleinert sie */
function shell(nu: number, nv: number, rim: (phi: number) => number, long: number, k = 1) {
  const pos = [0, k, 0], uv = [.5, .5], idx: number[] = [], at = (j: number, i: number) => 1 + (j - 1) * nu + i % nu;
  for (let j = 1; j <= nv; j++) for (let i = 0; i < nu; i++) { const phi = i / nu * Math.PI * 2, th = j / nv * Math.acos(rim(phi)), x = Math.sin(th) * Math.sin(phi), z = Math.sin(th) * Math.cos(phi) * (1 + long * Math.max(0, -Math.cos(phi))); pos.push(x * k, Math.cos(th) * k, z * k); uv.push(.5 + x * .5, .5 - z * .5 / (1 + long)); }
  for (let i = 0; i < nu; i++) { idx.push(0, at(1, i), at(1, i + 1)); for (let j = 1; j < nv; j++) idx.push(at(j, i), at(j + 1, i), at(j + 1, i + 1), at(j, i), at(j + 1, i + 1), at(j, i + 1)); }
  return { pos, uv, idx, nu, nv };
}
/** Bild von oben auf den Helm: weiß mit Lüftungsschlitzen. soft zeichnet dasselbe weich als Höhe, damit die Schlitze vertieft wirken */
function vents(soft: boolean) {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!; g.fillStyle = '#ffffff'; g.fillRect(0, 0, 256, 256); if (soft) g.filter = 'blur(2.5px)';
  // u läuft quer über den Kopf, v von vorn (oben im Bild) nach hinten. Zum Rand hin werden die Schlitze im Bild schmaler, weil die Schale dort steil abfällt
  for (const [u, a, b, w] of [[.5, .075, .82, 19], [.385, .085, .8, 18], [.615, .085, .8, 18], [.27, .15, .75, 15], [.73, .15, .75, 15], [.165, .29, .68, 11], [.835, .29, .68, 11], [.075, .41, .62, 6], [.925, .41, .62, 6]]) { g.fillStyle = soft ? '#000000' : '#0b0d11'; g.beginPath(); g.roundRect(u * 256 - w / 2, a * 256, w, (b - a) * 256, w / 2); g.fill(); }
  const t = new CanvasTexture(c); t.flipY = false; t.anisotropy = 8; if (!soft) t.colorSpace = SRGBColorSpace; return t;
}
type Gear = { helm: BufferGeometry; pad: BufferGeometry; cap: BufferGeometry; brim: BufferGeometry; lens: BufferGeometry; map: CanvasTexture; bump: CanvasTexture };
const GEAR = new Map<boolean, Gear>();
/** Helm, Polster darunter, Kappe mit Schirm und Brille, einmal gebaut und von allen Figuren geteilt. Alles in Einheitsgröße, der Kopf bestimmt später die Maße */
function gear(fine: boolean): Gear {
  let G = GEAR.get(fine); if (G) return G;
  const nu = fine ? 36 : 22, hr = rimOf(.06, -.14, -.5), out = shell(nu, fine ? 12 : 8, hr, .1), inn = shell(nu, 5, hr, .1, .79), o0 = 1 + (out.nv - 1) * nu, base = inn.pos.length / 3, i0 = 1 + (inn.nv - 1) * nu;
  // Polster: die kleinere Schale innen und der Rand, der beide verbindet
  for (let i = 0; i < nu; i++) inn.pos.push(out.pos[(o0 + i) * 3], out.pos[(o0 + i) * 3 + 1], out.pos[(o0 + i) * 3 + 2]);
  for (let i = 0; i < nu; i++) { const a = base + i, b = base + (i + 1) % nu, c = i0 + (i + 1) % nu, d = i0 + i; inn.idx.push(a, d, c, a, c, b); }
  // Kappe und Schirm: der Schirm setzt am vorderen Rand der Kappe an und läuft nach vorn leicht abwärts
  const cr = rimOf(.1, -.06, -.3), cap = shell(24, 7, cr, 0), bp: number[] = [], bi: number[] = [], bn = 14;
  for (let i = 0; i <= bn; i++) { const phi = (i / bn * 2 - 1) * 1.15, w = Math.cos(phi / 1.15 * Math.PI / 2) ** .7, y = cr(phi), r = Math.sqrt(1 - y * y), x = r * Math.sin(phi), z = r * Math.cos(phi); bp.push(x, y, z, x * (1 + .12 * w), y - .11 * w, z + .7 * w); if (i) { const a = i * 2 - 2; bi.push(a, a + 1, a + 3, a, a + 3, a + 2); } }
  // Brille: ein Band um die Augen, in der Mitte für die Nase ausgeschnitten, hinten als Bügel zu den Ohren. Breite und Tiefe in Einheiten, Höhe in Metern
  const lp: number[] = [], li: number[] = [], ln = 44, D = Math.PI / 180;
  for (let i = 0; i <= ln; i++) {
    const t = i / ln * 2 - 1, a = Math.abs(t), sg = t < 0 ? -1 : 1; let x: number, z: number, top: number, bot: number;
    if (a <= .6) { const d = a / .6 * 66; x = Math.sin(d * D); z = Math.cos(d * D); top = .019 - .008 * (d / 66) ** 2; bot = -(.003 + .021 * ss(6, 24, d) - .013 * ss(46, 66, d)); }
    else { const w = (a - .6) / .4, k = Math.min(1, w / .3), d = 66 + k * 24; x = Math.sin(d * D) * (1 - .03 * Math.max(0, w - .3)); z = Math.cos(d * D) - Math.max(0, w - .3) / .7 * 1.35; top = .011 - .005 * k; bot = -.011 + .011 * k; }
    lp.push(sg * x, top, z, sg * x, bot, z); if (i) { const b = i * 2 - 2; li.push(b, b + 1, b + 3, b, b + 3, b + 2); }
  }
  GEAR.set(fine, G = { helm: mesh(out.pos, out.idx, out.uv), pad: mesh(inn.pos, inn.idx), cap: mesh(cap.pos, cap.idx), brim: mesh(bp, bi), lens: mesh(lp, li), map: vents(false), bump: vents(true) }); return G;
}

/** Maße eines Kopfes, gemessen am geladenen Netz, alles vom Auge aus: wie weit die Brauen vorstehen, wie breit Schläfen und Schädel sind, wo der Hinterkopf endet und wie hoch der Scheitel liegt */
type Fit = { brow: number; temple: number; wide: number; back: number; top: number };
const FITS = new Map<string, Fit>();
function fitOf(id: string, parts: Part[], eye: Vector3, top: number): Fit {
  let f = FITS.get(id); if (f) return f; let brow = -9, temple = 0, wide = 0, back = 9;
  for (const p of parts) { if (p.mat !== 'head') continue; const a = p.geo.getAttribute('position');
    for (let i = 0; i < a.count; i++) { const x = Math.abs(a.getX(i)), y = a.getY(i) - eye.y, z = a.getZ(i) - eye.z; if (x < .045 && y > -.005 && y < .035 && z > brow) brow = z; if (y > -.01 && y < .02 && z > -.075 && z < -.035 && x > temple) temple = x; if (y > .035 && y < .08 && x > wide) wide = x; if (y > 0 && y < .07 && z < back) back = z; } }
  FITS.set(id, f = { brow: clamp(brow, -.005, .035), temple: clamp(temple, .058, .085), wide: clamp(wide, .066, .09), back: clamp(back, -.24, -.15), top: clamp(top - eye.y, .1, .135) }); return f;
}

/** Um wie viel eine Kappe (Mitte cy, cz, Halbachsen rx, ry, rz) wachsen muss, damit weder Schädel noch Frisur hindurchstoßen */
function platz(parts: Part[], cy: number, cz: number, rx: number, ry: number, rz: number): number {
  let m = 1; for (const p of parts) { if (p.mat !== 'head') continue; const a = p.geo.getAttribute('position'); for (let i = 0; i < a.count; i++) { const y = (a.getY(i) - cy) / ry; /* Ein Dutt am Hinterkopf darf hinausstehen */ if (y > (a.getZ(i) > cz - rz * .5 ? .12 : .55)) m = Math.max(m, 1.02 * Math.hypot(a.getX(i) / rx, y, (a.getZ(i) - cz) / rz)); } } return Math.min(1.16, m);
}

/** Eine Figur. look: das gewählte Aussehen (Text aus dem Profil oder fertig gelesen), sonst die Figur für Unentschlossene in der Farbe des Sportlers.
 *  tier: Grafikstufe aus worldtier.ts. Stufe 0 und 1 laden halb so große Bilder, Stufe 0 verzichtet auf die Feinstruktur der Haut.
 *  Kommt später, weil Netze und Bilder erst geladen werden. Jeder Mensch wird nur geladen, wenn er auch gebraucht wird */
export async function human(sport: 'bike' | 'run', color: string, ghost: boolean, look?: Look | string | null, tier?: Tier): Promise<Body | null> {
  const L = look && typeof look === 'object' ? look : decode(look, color), g = gender(L.person), T = tier ?? autoTier(), sfx = T <= 1 ? '.h.webp' : '.webp', fine = T >= 1 && !ghost;
  const [Bs, ix, headParts] = await Promise.all([base(g), index().catch(() => null), partsFile(L.person + '.glb').catch(() => null)]), who = ix?.people.find(p => p.id === L.person), info = ix?.body[g];
  if (!Bs || !who || !info || !headParts) return null;
  const own: { dispose: () => void }[] = [], pics = ghost ? [] : await Promise.all([bild(`body_${g}_c${sfx}`, true, own), fine ? bild(`body_${g}_n${sfx}`, false, own) : null, bild(`extra_${g}_c${sfx}`, true, own), fine ? bild(`extra_${g}_n.webp`, false, own) : null, bild(`${L.person}_c${sfx}`, true, own), fine && who.nrm ? bild(`${L.person}_n.webp`, false, own) : null, who.hair ? bild(`${L.person}_h${sfx}`, true, own) : null]);
  const root = new Group(), skel = tree(Bs.hips), B = new Map<string, Object3D>(), tint = new Color(color), bike = sport === 'bike'; root.add(skel); skel.traverse(o => { B.set(o.name, o); });

  // Farben und Schnitt. Ärmel (Rot): 0.25 Schulter, 0.5 Ellbogen, 0.75 Handgelenk. Bein (Grün): 0.2 Taille, 0.35 Hüfte, 0.6 Knie, 0.85 Knöchel
  const tone = TONE[clamp(Math.round(L.tone), 0, 4)], C = (c: string) => new Color(c);
  const u: U = {
    uTop: { value: C(L.jersey) }, uLow: { value: C(L.shorts) }, uAccent: { value: C(L.accent) }, uShoe: { value: C(L.shoes) }, uSock: { value: C(bike ? '#f4f6f9' : '#eef0f3') }, uSkin: { value: new Vector3(who.skin[0] / info.skin[0] * tone[0], who.skin[1] / info.skin[1] * tone[1], who.skin[2] / info.skin[2] * tone[2]) },
    uNeck: { value: new Vector3().fromArray(info.neck) }, uUp: { value: new Vector3().fromArray(info.up) }, uBike: { value: bike ? 1 : 0 },
    uCut: { value: new Vector4(bike ? (L.long ? .735 : .405) : L.singlet ? .185 : .375, bike ? .53 : L.tights ? .83 : .49, bike ? .775 : 2, clamp(Math.round(L.pattern), 0, 3)) },
    uFit: { value: new Vector4(bike ? .074 : L.singlet ? .112 : .086, bike ? .008 : L.singlet ? .03 : .016, /* Rad: Schwelle am Bein. Laufen: Höhe des Saums in Metern, negativ */ bike ? .262 : g === 'f' ? -.995 : -.967, (Bs.rest.get('LeftArm')?.wp.y ?? 1.4) - .15) },
  }, uh: U = { uTone: { value: new Vector3().fromArray(tone) } }, uhair: U = { uHatAt: { value: new Vector3() }, uHatSize: { value: new Vector3() } };
  const see = { color: tint, transparent: true, opacity: .4, depthWrite: false }, shade = ghost ? new MeshStandardMaterial(see) : null, veil = ghost ? new MeshBasicMaterial({ colorWrite: false, transparent: true }) : null; if (veil) own.push(veil);
  const mats: Record<string, Material> = ghost ? { body: shade!, extra: shade!, head: shade! } : { body: clothMat(pics[0], pics[1], u), extra: clothMat(pics[2], pics[3], u), head: headMat(pics[4], pics[5], uh), hair: hairMat(pics[6], uhair) };
  own.push(...new Set(Object.values(mats)));
  /** Hängt ein Netz an die Knochen dieser Figur */
  const hang = (p: Part): SkinnedMesh | null => { const mat = mats[p.mat]; if (!mat) return null; const m: SkinnedMesh = new SkinnedMesh(p.geo, mat); m.name = p.mat; m.castShadow = !ghost; m.boundingSphere = RAUM.clone(); root.add(m); const sk = new Skeleton(p.joints.map(n => (B.get(n) ?? B.get('Head')!) as Bone), p.joints.map(n => (Bs.rest.get(n) ?? Bs.rest.get('Head')!).inv)); m.bind(sk, ONE); own.push(sk);
    // Der Geist ist durchscheinend. Damit man nicht in ihn hineinsieht (Zähne, Rückseite), legt ein unsichtbares Abbild vorher fest, was vorn liegt
    if (veil) { const d: SkinnedMesh = new SkinnedMesh(p.geo, veil); d.bind(sk, ONE); d.boundingSphere = RAUM.clone(); d.renderOrder = 1; m.renderOrder = 2; m.add(d); }
    return m; };
  const near = [...Bs.parts, ...headParts].map(hang).filter((m): m is SkinnedMesh => !!m); if (!near.length) { own.forEach(x => x.dispose()); return null; } let farMesh: SkinnedMesh[] = [], far = false, weit = false; const { out, back } = FAR[T]; let asked = false, dead = false;
  // Weit weg reicht das vereinfachte Netz: es wird erst geholt, wenn die Figur zum ersten Mal so weit entfernt ist
  const show = () => { for (const m of near) m.visible = !far; for (const m of farMesh) m.visible = far; };
  const cp = new Vector3(), rp = new Vector3(), watch = (_r: unknown, _s: unknown, cam: Camera) => {
    const d = cp.setFromMatrixPosition(cam.matrixWorld).distanceTo(rp.setFromMatrixPosition(root.matrixWorld));
    weit = d > 58; if (far && d < back) { far = false; show(); }
    else if (!far && d > out) { if (farMesh.length) { far = true; show(); } else if (!asked) { asked = true; Promise.all([partsFile(`body_${g}_far.glb`), partsFile(L.person + '_far.glb')]).then(([a, b]) => { if (dead) return; farMesh = [...a, ...b].map(hang).filter((m): m is SkinnedMesh => !!m); farMesh.forEach(m => { m.visible = false; m.onBeforeRender = watch; }); }).catch(() => { /* dann bleibt das volle Netz */ }); } }
  };
  near[0].onBeforeRender = watch; show();
  const dispose = () => { dead = true; own.forEach(x => x.dispose()); };

  // Helm und Brille oder Kappe sitzen am Kopfknochen und richten sich nach den Maßen dieses Kopfes
  const R = (n: string) => Bs.rest.get(n)!, head = R('Head'), hq = head.mq.clone().invert(), eye = who.eye ? new Vector3().fromArray(who.eye) : head.wp.clone().add(ta.set(0, .1, .086)), F = fitOf(L.person, headParts, eye, who.top), K = gear(T >= 2);
  const wear = (geo: BufferGeometry, mat: MeshStandardMaterial, x: number, y: number, z: number, sx: number, sy: number, sz: number, tilt = 0) => { const m = new Mesh(geo, mat); m.position.set(x, y, z).sub(head.wp).applyQuaternion(hq); m.quaternion.copy(hq).multiply(tq.setFromAxisAngle(X, tilt)); m.scale.set(sx, sy, sz); m.castShadow = !ghost; B.get('Head')!.add(m); if (!own.includes(mat)) own.push(mat); return m; };
  if (bike) {
    // Der Helm steht gut zwei Finger breit vom Schädel ab, vorn endet er über den Brauen, hinten tiefer
    const cy = eye.y + .035, ry = F.top - .035 + .03, rx = F.wide + .027, front = eye.z + F.brow + .022, rear = eye.z + F.back - .03, rz = (front - rear) / 2.1, cz = front - rz;
    wear(K.helm, new MeshStandardMaterial(ghost ? see : { map: K.map, bumpMap: K.bump, bumpScale: 2.4, color: C(L.head), roughness: .34, metalness: 0 }), 0, cy, cz, rx, ry, rz); wear(K.pad, new MeshStandardMaterial(ghost ? see : { color: '#15171c', roughness: .9, metalness: 0, side: DoubleSide }), 0, cy, cz, rx, ry, rz);
    (uhair.uHatAt.value as Vector3).set(0, cy, cz - rz * .05); (uhair.uHatSize.value as Vector3).set(rx * 1.04, ry * 1.04, rz * 1.1);
    if (L.glasses) { const fz = eye.z + F.brow + .009, rz2 = fz - (eye.z - .05); wear(K.lens, new MeshStandardMaterial(ghost ? see : { color: '#1b2029', roughness: .1, metalness: .85, envMapIntensity: 1.6, side: DoubleSide }), 0, eye.y + .003, eye.z - .05, F.temple + .007, 1, rz2, .1); }
  } else if (L.cap) {
    const cy = eye.y + .04, ry0 = F.top - .04 + .008, rx0 = F.wide + .006, front = eye.z + F.brow + .002, rear = eye.z + F.back - .006, rz0 = (front - rear) / 2, cz = front - rz0, gross = platz(headParts, cy, cz, rx0, ry0, rz0), rx = rx0 * gross, ry = ry0 * gross, rz = rz0 * gross, cloth = new MeshStandardMaterial(ghost ? see : { color: C(L.head), roughness: .88, metalness: 0, side: DoubleSide });
    wear(K.cap, cloth, 0, cy, cz, rx, ry, rz); wear(K.brim, cloth, 0, cy, cz, rx, ry, rz); (uhair.uHatAt.value as Vector3).set(0, cy, cz); (uhair.uHatSize.value as Vector3).set(rx * 1.03, ry * 1.03, rz * 1.03);
  }

  let skip = 0, wait = 0;
  /** Weit weg wird nur jedes dritte Bild neu gerechnet */
  const due = (dt: number) => { if (!far || !weit) return dt; wait += dt; if (++skip % 3) return -1; const t = wait; wait = 0; return t; };
  if (!bike) {
    const mixer = new AnimationMixer(root), act = Object.fromEntries(['Idle', 'Walk', 'Run'].map(n => [n, mixer.clipAction(Bs.clips[n])])); let w = [1, 0, 0], rennt = false;
    for (const a of Object.values(act)) a.play();
    // Ein Arm kann eine Leine halten: Er wird nach der Bewegung zum Ziel geführt, die Finger schließen sich. Der andere schwingt weiter
    let griff: Halt | null = null; const inv = new Quaternion(), pw = new Quaternion(), qa = new Quaternion(), qz = new Quaternion(), sh = new Vector3(), el = new Vector3(), zi = new Vector3(), di = new Vector3(), po = new Vector3(), lens = [R('LeftForeArm').p.length(), R('LeftHand').p.length()];
    const raum = (n: string, out: Vector3) => root.worldToLocal(out.setFromMatrixPosition(B.get(n)!.matrixWorld)), faust = (n: string, out: Vector3) => { raum(n + 'Hand', out); const f = B.get(n + 'Finger2'), d = B.get(n + 'Finger3'); if (f && d) { raum(n + 'Finger2', zi).add(raum(n + 'Finger3', di)).multiplyScalar(.5); out.lerp(zi, .8); di.set(0, -1, 0).applyQuaternion(R(n + 'Hand').mq.clone().invert()).applyQuaternion(B.get(n + 'Hand')!.getWorldQuaternion(pw)).applyQuaternion(inv); out.addScaledVector(di, .028); } return out; };
    /** Knochen in eine Richtung (Raum der Figur) drehen, von der Bewegung aus um den Anteil k */
    const richte = (n: string, d: Vector3, k: number) => { const b = B.get(n)!; b.parent!.getWorldQuaternion(pw).premultiply(inv); qz.setFromUnitVectors(R(n).dir, d).multiply(R(n).mq); qa.copy(pw).invert().multiply(qz); b.quaternion.slerp(qa, k); b.updateMatrixWorld(true); };
    /** Achse, um die sich ein Finger schließt: alle vier um die des Mittelfingers, sonst spreizen sich Ring- und kleiner Finger nach außen */
    const achsen = new Map<string, Vector3>(), quer = (n: string, i: number, j: string) => { const m = `${n}Finger${i}${j}`; let a = achsen.get(m); if (!a) { const v = Bs.curl.get(`${n}Finger2`), r2 = Bs.rest.get(`${n}Finger2`), r = Bs.rest.get(m); if (!v || !r2 || !r) return Bs.curl.get(m); a = v.clone().applyQuaternion(r2.mq).applyQuaternion(r.mq.clone().invert()); achsen.set(m, a); } return a; };
    const halten = () => { if (!griff || griff.stark < .002) return; const n = griff.seite > 0 ? 'Left' : 'Right', s = griff.seite, k = Math.min(1, griff.stark); root.updateWorldMatrix(true, false); skel.updateMatrixWorld(true); root.getWorldQuaternion(inv).invert(); raum(n + 'Arm', sh); zi.copy(griff.ziel); zi.addScaledVector(di.subVectors(zi, sh).normalize(), -.075); joint(sh, zi, lens[0], lens[1], po.set(.35 * s, -.45, -1), el); const hx = zi.clone(); richte(n + 'Arm', di.subVectors(el, sh).normalize(), k); raum(n + 'ForeArm', el); richte(n + 'ForeArm', di.subVectors(hx, el).normalize(), k); richte(n + 'Hand', di.set(-.06 * s, -.38, 1).normalize(), k);
      for (let i = 1; i <= 4; i++) for (const [j, a] of [['', 1.2], ['1', 1.6], ['2', 1]] as const) { const m = `${n}Finger${i}${j}`, b = B.get(m), r = Bs.rest.get(m), ax = quer(n, i, j); if (b && r && ax) b.quaternion.slerp(qa.copy(r.q).multiply(qz.setFromAxisAngle(ax, a)), k); } skel.updateMatrixWorld(true);
      // Der Daumen legt sich vorn über Zeige- und Mittelfinger
      const d0 = B.get(n + 'Finger0'), d2 = B.get(n + 'Finger02'); if (d0 && d2 && B.has(n + 'Finger11') && B.has(n + 'Finger21')) { raum(n + 'Finger0', sh); raum(n + 'Finger11', zi).lerp(raum(n + 'Finger21', di), .45); zi.z += .017; zi.sub(sh).normalize(); raum(n + 'Finger02', el).sub(sh).normalize(); d0.parent!.getWorldQuaternion(pw).premultiply(inv); qz.setFromUnitVectors(el, zi); qa.copy(pw).invert().multiply(qz).multiply(pw).multiply(d0.quaternion); d0.quaternion.slerp(qa, k); d0.updateMatrixWorld(true); } };
    return { root, get far() { return far; }, halt: h => { griff = h; }, hand: (s, out) => { root.updateWorldMatrix(true, false); skel.updateMatrixWorld(true); root.getWorldQuaternion(inv).invert(); return faust(s > 0 ? 'Left' : 'Right', out); }, dispose: () => { mixer.stopAllAction(); mixer.uncacheRoot(root); dispose(); }, update(dt0, v) {
      const dt = due(dt0); if (dt < 0) return;
      const go = v > .25 ? 1 : 0, /* Gehen oder Laufen, nie halb und halb: Die Mischung ließ die Füße bei 7 bis 9 km/h bis 5 cm in den Boden sinken. Umgeschaltet wird mit Abstand, damit niemand an der Grenze hin und her wechselt */ run = (rennt = v > (rennt ? 1.75 : 1.95)) ? 1 : 0, want = [1 - go, go * (1 - run), go * run], k = Math.min(1, dt * 5); w = w.map((x, i) => x + (want[i] - x) * k);
      // Schritte so schnell, wie es zum Tempo passt, damit die Füße nicht rutschen
      act.Idle.setEffectiveWeight(w[0]); act.Walk.setEffectiveWeight(w[1]); act.Run.setEffectiveWeight(w[2]); act.Walk.timeScale = clamp(v / (Bs.speed.Walk || 1), .55, 1.95); act.Run.timeScale = clamp(v / (Bs.speed.Run || 2.9), .6, 1.7); mixer.update(dt); halten();
    } };
  }

  // Radfahrer: Becken auf den Sattel, Rücken nach vorn, Hände an die Bremsgriffe, Füße auf die Pedale
  const names = ['Hips', ...TRUNK, ...SIDES.flatMap(s => LIMB.map(n => s + n))];
  if (names.some(n => !B.has(n) || !Bs.rest.has(n)) || !Bs.rest.has('LeftToeBase')) { dispose(); return null; }
  const Q = new Map(names.map(n => [n, new Quaternion()])), P = new Map(names.map(n => [n, new Vector3()]));
  const pq = (n: string) => Q.get(R(n).parent) ?? ID, local = (n: string) => { B.get(n)!.quaternion.copy(pq(n)).invert().multiply(Q.get(n)!); };
  const place = (n: string) => P.get(n)!.copy(R(n).p).applyQuaternion(pq(n)).add(P.get(R(n).parent)!);
  const lean = (n: string, a: number) => { Q.get(n)!.setFromAxisAngle(X, a).multiply(R(n).mq); local(n); };
  const aim = (n: string, dir: Vector3) => { tq.setFromUnitVectors(R(n).dir, dir); Q.get(n)!.copy(tq).multiply(R(n).mq); local(n); };
  const hold = (n: string) => { Q.get(n)!.copy(pq(n)).multiply(R(n).q); B.get(n)!.quaternion.copy(R(n).q); };
  const len = (n: string) => R(n).p.length(), arm1 = len('LeftForeArm'), arm2 = len('LeftHand'), leg1 = len('LeftLeg'), leg2 = len('LeftFoot'), sole = len('LeftToeBase'), flat = Math.asin(clamp(-R('LeftFoot').dir.y, -1, 1));
  // Finger um den Griff gelegt
  for (const s of SIDES) for (let i = 1; i <= 4; i++) for (const [j, a] of [['', .5], ['1', .95], ['2', .6]] as const) { const n = `${s}Finger${i}${j}`, b = B.get(n), r = Bs.rest.get(n), ax = Bs.curl.get(n); if (b && r && ax) b.quaternion.copy(r.q).multiply(tq.setFromAxisAngle(ax, a)); }
  const hand = new Vector3(), el = new Vector3(), knee = new Vector3(), foot = new Vector3(), ball = new Vector3(), dir = new Vector3(), pole = new Vector3(); let sway = 0, bow = 0;
  // Wie hoch das Becken über dem Sattel sitzt: so, dass das Bein unten fast gestreckt ist, aber nie höher als eine gute Handbreit
  const seat = Math.min(.1, Math.max(.06, Math.hypot(FIT.saddleY + .1 - (FIT.bbY - FIT.crank), FIT.saddleZ - FIT.bbZ) > leg1 + leg2 + sole * .6 ? .07 : .1));
  const pose = (turn: number, effort: number) => {
    // Das Becken sitzt gut eine Handbreit über dem Sattel und wiegt beim Treten leicht mit
    P.get('Hips')!.set(Math.sin(turn) * .012 * effort, FIT.saddleY + seat, FIT.saddleZ); B.get('Hips')!.position.copy(P.get('Hips')!); lean('Hips', .5); place('Pelvis'); hold('Pelvis');
    for (const [n, a] of [['Spine', .7 + bow], ['Spine1', .9 + bow], ['Spine2', 1.02 + bow], ['Neck', .44 + bow * .6], ['Head', .02]] as const) { place(n); lean(n, a); }
    for (const side of SIDES) {
      const s = side === 'Left' ? 1 : -1, a = turn + (s > 0 ? 0 : Math.PI);
      place(side + 'Shoulder'); hold(side + 'Shoulder'); const sh = place(side + 'Arm'); hand.set(FIT.hoodX * s, FIT.hoodY + .016, FIT.hoodZ - .05); joint(sh, hand, arm1, arm2, pole.set(.6 * s, -.35, -.5), el);
      aim(side + 'Arm', dir.subVectors(el, sh).normalize()); P.get(side + 'ForeArm')!.copy(el); aim(side + 'ForeArm', dir.subVectors(hand, el).normalize()); P.get(side + 'Hand')!.copy(hand); aim(side + 'Hand', dir.set(.04 * s, -.32, 1).normalize());
      // Der Fußballen steht auf der Pedalachse. Unten und hinten zeigt die Fußspitze stärker nach unten als vorn
      const hip = place(side + 'UpLeg'), th = flat + .2 - .15 * Math.sin(a); ball.set(FIT.pedalX * s, FIT.bbY + FIT.crank * Math.cos(a) + .01, FIT.bbZ + FIT.crank * Math.sin(a)); dir.set(0, -Math.sin(th), Math.cos(th)); foot.copy(ball).addScaledVector(dir, -sole);
      joint(hip, foot, leg1, leg2, pole.set(.1 * s, .25, 1), knee); aim(side + 'UpLeg', ta.subVectors(knee, hip).normalize()); P.get(side + 'Leg')!.copy(knee); aim(side + 'Leg', ta.subVectors(foot, knee).normalize()); P.get(side + 'Foot')!.copy(foot); aim(side + 'Foot', dir);
    }
  };
  // Wer kürzere Arme hat, beugt sich weiter vor, bis die Hände die Griffe erreichen und der Ellbogen leicht gebeugt bleibt. Geprüft auf beiden Seiten des Wiegens
  const greift = () => [Math.PI / 2, -Math.PI / 2].every(a => { pose(a, 1); return SIDES.every((n, i) => P.get(n + 'Arm')!.distanceTo(hand.set(FIT.hoodX * (i ? -1 : 1), FIT.hoodY + .016, FIT.hoodZ - .05)) < (arm1 + arm2) * .985); });
  while (bow < .4 && !greift()) bow += .02;
  pose(0, 0);
  return { root, get far() { return far; }, halt: () => { /* beide Hände bleiben am Lenker, die Leine sitzt an der Sattelstütze */ }, hand: (s, out) => out.set(FIT.hoodX * s, FIT.hoodY, FIT.hoodZ), dispose, update(dt0, v, crank) { const dt = due(dt0); if (dt < 0) return; sway += (Math.min(1, v / 6) - sway) * Math.min(1, dt * 3); pose(crank, sway); } };
}

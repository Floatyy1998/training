// Pflanzen der 3D-Welt: fertige Modelle (Quaternius, CC0), einmal geladen und dann vielfach in die Landschaft gesetzt
import { weltdatei } from './weltquelle.ts';
import { BackSide, Box3, BufferAttribute, BufferGeometry, CanvasTexture, Color, DoubleSide, DynamicDrawUsage, Group, InstancedBufferAttribute, InstancedBufferGeometry, InstancedMesh, Matrix3, Mesh, MeshDepthMaterial, MeshLambertMaterial, MeshStandardMaterial, NoColorSpace, RepeatWrapping, RGBADepthPacking, ShaderChunk, SRGBColorSpace, TextureLoader, Vector2, Vector3, Vector4, type Material, type Object3D, type PerspectiveCamera, type Points, type Texture } from 'three';
import type { Tier } from './worldtier';
import { formFrei } from './worldfrei.ts';
// Die Uhr der Welt (für den Wind) wird erst geholt, wenn wirklich Pflanzen gezeichnet werden: so bleibt die Datei für den Hintergrundrechner leicht, der nur die Tabellen braucht
let CLOCK = { value: 0 };
const clock = () => import('./worldlook').then(w => { CLOCK = w.CLOCK; });
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { hole } from './adresse.ts';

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

export const flora = () => cache ??= clock().then(() => new GLTFLoader().loadAsync(weltdatei('models/natur.glb'))).then(g => {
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
// Pflanzenwelt: ein kleines Paket je Art, in Blender gewachsen (scripts/blender/flora.py und flora_pack.mjs).
// Ein Baum besteht aus Holz (Netz) und rund 1000 Reisern: Aststücken von etwa einem Meter, von denen die Datei nur den Platz kennt.
// nah: jedes Reis wird zu seinen Zweigkarten entfaltet, 25 bis 45 cm groß, Blätter in wahrer Größe. mittel: jedes Reis ist eine Karte mit dem Bild genau dieses Reises. fern: Bild aus acht Richtungen.
// Dazu Wind im Zeichenprogramm, Licht durch die Blätter, Schatten, weiche Übergänge zwischen den Stufen und feste Budgets je Grafikstufe.
// ====================================================================================================================
export type PackId = string;
export type Kind = 'baum' | 'busch' | 'boden';
/** Eine Pflanzenart: Schlüssel wie in den Paketen, übliche Höhe und Kronenradius in Metern (für das Verteilen im Hintergrund) */
export type Art = { key: string; name: string; paket: PackId; art: Kind; h: number; r: number };
const art = (key: string, name: string, paket: PackId, kind: Kind, h: number, r: number): Art => ({ key, name, paket, art: kind, h, r });
/** Alle Arten. Die Nummer einer Art ist ihre Stelle in dieser Liste: nur hinten anfügen, nie umsortieren */
export const ARTEN: readonly Art[] = [
  art('eiche', 'Eiche', 'eiche', 'baum', 17, 9), art('buche', 'Buche', 'buche', 'baum', 19, 7.7), art('linde', 'Linde', 'linde', 'baum', 20, 7), art('platane', 'Platane', 'platane', 'baum', 21, 8.8), art('pappel', 'Säulenpappel', 'pappel', 'baum', 25, 3.2), art('birke', 'Birke', 'birke', 'baum', 18.5, 4.2),
  art('fichte', 'Fichte', 'fichte', 'baum', 22.5, 3.5), art('tanne', 'Tanne', 'tanne', 'baum', 24, 3.6), art('kiefer', 'Waldkiefer', 'kiefer', 'baum', 18, 6), art('latsche', 'Latsche', 'alpin', 'busch', 2.6, 2.3),
  art('pinie', 'Pinie', 'pinie', 'baum', 16, 6.8), art('zypresse', 'Zypresse', 'zypresse', 'baum', 16, 2), art('olive', 'Olivenbaum', 'olive', 'baum', 7, 3.4),
  art('kirsche', 'Kirschblüte', 'kirsche', 'baum', 8.5, 4.3), art('ahorn', 'Fächerahorn', 'ahorn', 'baum', 5.5, 3.2), art('schwarzkiefer', 'Schwarzkiefer', 'schwarzkiefer', 'baum', 8.8, 4), art('bambus', 'Bambus', 'bambus', 'baum', 12, 3.3),
  art('kokospalme', 'Kokospalme', 'kokospalme', 'baum', 17.5, 6), art('tropenbaum', 'Tropenbaum', 'tropenbaum', 'baum', 24, 9.5), art('banane', 'Bananenstaude', 'banane', 'busch', 4, 2.4),
  art('akazie', 'Schirmakazie', 'akazie', 'baum', 8.5, 5.6), art('eukalyptus', 'Eukalyptus', 'eukalyptus', 'baum', 23.5, 7.4), art('dattelpalme', 'Dattelpalme', 'dattelpalme', 'baum', 15, 4), art('kaktus', 'Kaktus', 'wueste', 'busch', 6.1, .9), art('wuestenbusch', 'Wüstenbusch', 'wueste', 'busch', 1.7, 1.45), art('trockengras', 'Trockenes Gras', 'wueste', 'boden', .8, .8),
  art('busch', 'Busch', 'busch', 'busch', 2.7, 1.8), art('hecke', 'Hecke', 'busch', 'busch', 1.6, 1.05), art('farn', 'Farn', 'feucht', 'boden', .6, 1), art('schilf', 'Schilf', 'feucht', 'boden', 2.8, 1.1), art('blume', 'Blumen', 'wiese', 'boden', .6, .5), art('grasbusch', 'Hohes Gras', 'wiese', 'boden', .8, .8),
  art('laerche', 'Lärche', 'laerche', 'baum', 20, 3.6), art('ginkgo', 'Ginkgo', 'ginkgo', 'baum', 17, 4.4), art('polylepis', 'Queñua', 'polylepis', 'baum', 5.7, 3.6), art('gruenerle', 'Grünerle', 'alpin', 'busch', 3.3, 2.2), art('alpenrose', 'Alpenrose', 'alpin', 'busch', 1.15, 1),
  art('kirschgruen', 'Kirschbaum', 'kirschgruen', 'baum', 8.5, 4.3), art('ficus', 'Lorbeerfeige', 'ficus', 'baum', 11.3, 6), art('agave', 'Agave', 'wueste', 'busch', 1.07, 1.3), art('feigenkaktus', 'Feigenkaktus', 'wueste', 'busch', .93, 1), art('pestwurz', 'Pestwurz', 'feucht', 'boden', .42, .9),
  art('baumfarn', 'Baumfarn', 'baumfarn', 'busch', 5.4, 2.2), art('ichu', 'Ichu', 'wueste', 'boden', .76, .9), art('fynbos', 'Fynbos', 'fynbos', 'busch', 1.88, 1.35), art('restio', 'Kapried', 'fynbos', 'boden', 1.26, 1.25),
  art('jacaranda', 'Jacaranda', 'jacaranda', 'baum', 13, 6.6), art('jacblau', 'Jacaranda in Blüte', 'jacblau', 'baum', 13, 6.6), art('tipa', 'Tipa', 'tipa', 'baum', 17.3, 8.4), art('araukarie', 'Araukarie', 'araukarie', 'baum', 18.2, 5.2),
];
/** Wie stark eine Art in trockenen Gegenden vergilbt: gegossene und immergrüne Bäume bleiben grün. Fehlt eine Art, gilt 1 */
const DURST: Record<string, number> = { dattelpalme: .35, kokospalme: .2, banane: .2, ficus: .2, tropenbaum: .3, olive: .4, zypresse: .4, pinie: .4, eukalyptus: .45, akazie: .6, kaktus: .2, agave: .15, feigenkaktus: .15, baumfarn: .2, ichu: .1, trockengras: .3, hecke: .5, fynbos: .2, restio: .1, jacaranda: .5, jacblau: .05, tipa: .5, araukarie: .3 };
/** Nummer einer Art aus ihrem Schlüssel: ART.eiche */
export const ART = Object.fromEntries(ARTEN.map((a, i) => [a.key, i])) as Record<string, number>;

/** Arten, die einander vertreten können, wenn das Gerät nicht alle laden soll: gleiche Gestalt aus der Ferne */
const GESTALT: Record<string, string> = Object.fromEntries(Object.entries({ laub: 'eiche buche linde platane birke ginkgo tropenbaum eukalyptus tipa', klein: 'olive ficus akazie ahorn polylepis kirsche kirschgruen jacaranda', bluete: 'jacblau', kegel: 'fichte tanne laerche', schirm: 'kiefer pinie schwarzkiefer araukarie', saeule: 'pappel zypresse', palme: 'kokospalme dattelpalme', bambus: 'bambus' }).flatMap(([g, l]) => l.split(' ').map(k => [k, g])));

/** Budget je Grafikstufe. Entfernungen in Metern bei 1080 Bildpunkten Höhe und 55 Grad Bildwinkel; sie wachsen mit der Bildhöhe mit.
 *  near: bis hier das volle Netz, mid: bis hier das mittlere, far: bis hier das Bild, small: Sichtweite von Kleinem (Farn, Blumen; Büsche das Dreifache).
 *  max…: Obergrenzen der Stückzahl; wird eine überschritten, rückt die Entfernung näher. half: halb so große Bilder laden. normals: Relief auf Laub, Rinde und Fernbildern, dazu die feinen Netze und weitere Wuchsformen.
 *  wind: 0 aus, 1 einfach (Stamm und Zweige wiegen), 2 voll (dazu flattern die Blätter). shadows: 0 Pflanzen werfen keine, 1 nur die nahen, 2 nahe und mittlere. soft: Blattränder über die Kantenglättung weich (braucht Abtastungen im Zielbild).
 *  arten: so viele Baumarten lädt ein Ort. Sind es mehr, stehen die selteneren als ihre nächste Verwandte da; das hält die Datenmenge je Ort klein */
export type FloraBudget = { near: number; mid: number; far: number; small: number; maxNear: number; maxMid: number; maxFar: number; maxSmall: number; half: boolean; normals: boolean; wind: 0 | 1 | 2; shadows: 0 | 1 | 2; soft: boolean; arten: number };
export const FLORA_TIERS: Record<Tier, FloraBudget> = {
  0: { near: 0, mid: 36, far: 700, small: 16, maxNear: 0, maxMid: 22, maxFar: 1500, maxSmall: 160, half: true, normals: false, wind: 0, shadows: 0, soft: false, arten: 2 },
  1: { near: 9, mid: 50, far: 1000, small: 30, maxNear: 4, maxMid: 70, maxFar: 3200, maxSmall: 600, half: false, normals: false, wind: 1, shadows: 0, soft: false, arten: 4 },
  2: { near: 17, mid: 56, far: 1600, small: 50, maxNear: 10, maxMid: 150, maxFar: 6000, maxSmall: 1800, half: false, normals: true, wind: 2, shadows: 2, soft: true, arten: 5 },
  3: { near: 26, mid: 64, far: 2400, small: 85, maxNear: 24, maxMid: 340, maxFar: 10000, maxSmall: 4500, half: false, normals: true, wind: 2, shadows: 2, soft: true, arten: 5 },
};

/** Eine Pflanze an ihrem Platz sind SPOT Zahlen hintereinander: x, y (Boden), z, Nummer der Art, Größe (1 = wie gewachsen; Straßenbäume aus alleen.ts plus 100, mit Baumscheibe aus Erde plus 200, mit Gitterrost plus 300), Drehung in Bogenmaß, Ton (-1 dunkler bis 1 heller), Dürre (0 frisch bis 1 vergilbt) */
export const SPOT = 8;
/** Straßenbaum? 0 nein, 1 im Grünen, 2 mit Baumscheibe, 3 mit Gitterrost */
const strasse = (gross: number) => gross >= 100 ? Math.floor(gross / 100) : 0;

type Rect = [number, number, number, number];
/** Karte im Laubbild: Ausschnitt und Rahmen in Metern (links, rechts, unten, oben), der Fuß liegt bei 0, 0 */
type Karte = { uv: Rect; r: Rect };
/** Reis: sein Bild für die mittlere Stufe und sein Bauplan aus Zweigkarten: Nummer der Karte, Ort (3), Längsrichtung (3), Oberseite (3), Größe, Licht. stiel: Karte mit den nackten Stielen, -1 ohne */
type Reis = Karte & { name: string; /** Nadelbäume: dasselbe Aststück von der Seite gesehen, damit hängende Zweige auch in der mittleren Stufe hängen */ seite?: Karte; stiel: number; teile: number[][] };
type Far = { uv: Rect; w: number; h: number; cols: number; rows: number };
type PlantInfo = { art: string; name: string; var: number; h: number; r: number; nah: string | null; mittel?: string | null; plaetze?: string; holz?: string; mix?: number; /** Wuchsform: Einzelbaum mit tiefer Krone oder im Wald hochgeschossen. Der Browser wählt nach der Zahl der Nachbarn */ wuchs?: 'frei' | 'stand' | 'stadt'; /** Kiefern: Rinde im oberen Teil des Stamms heller und rötlicher, 0 bis 1 */ oben?: number; /** 0: Stamm ohne Wurzelanläufe */ wurzel?: number; rinde?: string | null; tris: number[]; wind: [number, number, number]; ton: [number, number, number]; fern?: Far | null; /** Kleines ohne Fernbild: Faktor auf die Sichtweite */ weit?: number };
type PackInfo = { paket: string; name: string; laub: string | null; ast: string | null; fern: string | null; rinden: Record<string, { bild: string; kachel: number; ton: [number, number, number] }>; karten: Karte[]; reiser: Reis[]; pflanzen: PlantInfo[]; uvk: number; nah: string | null; bytes: Record<string, number>; /** Schwelle des Deckbilds je Verkleinerungsstufe, damit Laub in der Ferne weder dünner noch dichter wird */ deck?: Record<string, number[]>; /** Laub des Fernbilds mal diese Farbe: gemessen, damit es genau so hell und so grün ist wie das mittlere Netz */ fernton?: [number, number, number]; quellen?: unknown };
type Part = { geo: BufferGeometry; mat: string; tris: number };
/** Plätze der Reiser eines Baums: Ort, Oberseite, Längsrichtung, Lichtrichtung (je 3 Zahlen), dazu Größe, Nummer des Reises, Schwingen und Licht (0 bis 1) */
type Platz = { n: number; p: Float32Array; o: Float32Array; d: Float32Array; a: Float32Array; k: Float32Array };
/** Astwerk als Linienzüge: Ort (3 Zahlen), Halbmesser, Schwingen, Licht und Zeichen (1 neuer Zug, 2 Stamm) */
type Holz = { n: number; p: Float32Array; h: Float32Array };
type Net = { parts: Map<string, Part[]>; spots: Map<string, Platz>; wood: Map<string, Holz> };
type Slot = { meshes: InstancedMesh[]; im: InstancedBufferAttribute; ic: InstancedBufferAttribute; n: number; cap: number };
type Grown = { info: PlantInfo; /** Namen der Materialien, nah, mittel und (nur Büsche) leicht für die Ferne */ stoff: [string[], string[], string[]]; /** 0 nah, 1 mittel, 2 leicht: Bauanleitung und, sobald gebraucht, die fertigen Netze */ make: [(() => Part[]) | null, (() => Part[]) | null, (() => Part[]) | null]; parts: [Part[] | null, Part[] | null, Part[] | null]; slots: [Slot | null, Slot | null, Slot | null]; /** Stelle der Sorte, die das Fernbild liefert */ far: number; small: boolean };
type Pic = { file: string; t: Texture };
type PackRt = { id: PackId; info: PackInfo; plants: Grown[]; byArt: Map<number, number[]>; /** dieselben, nach Wuchs getrennt: frei, im Bestand, an der Straße */ form: Map<number, [number[], number[], number[]]>; tex: Record<string, Pic | undefined>; net: Net[]; mats: Map<string, Material>; depth: Map<string, Material>; /** Ein- und Ausblenden der mittleren Stufe und der Büsche: solange die nahe Stufe eines Pakets fehlt, zeigt die mittlere es auch ganz vorn */ range: Record<number, { value: Vector4 }>; /** Neues Einkleiden wartet, bis das vorige fertig ist */ warte: Promise<void>; /** 0 nur mittel und fern, 2 auch das Laub der nahen Stufe ist da */ near: 0 | 2; laeuft: boolean; had: string; farMesh: Mesh | null; farN: number; farCap: number };

const NEAR = 0, MID = 1, SMALL = 2, FAR = 3, BUSH = 4, BUSHNEAR = 5, BUSHFAR = 6;
const base = () => weltdatei('models/flora/'), clean = (s: string) => s.replace(/[[\].:/]/g, '');
/** Bild laden, wenn möglich gepackt für die Grafikkarte (ein Viertel des Speichers). eigen: Laub, dessen Verkleinerungen stufen() rechnet */
const picture = async (name: string, color: boolean, repeat: number, eigen: boolean): Promise<Texture> => {
  const url = base() + name + '.webp', L = await import('./bildlader'); let t: Texture;
  if (eigen) { const q = await new TextureLoader().loadAsync(url), deck = stufen(q); t = await L.kettenbild(q.mipmaps as unknown as ImageData[]) ?? q; if (t !== q) q.dispose(); t.userData.deck = deck; } else t = await new L.Bildlader().loadAsync(url, { farbe: color });
  t.colorSpace = color ? SRGBColorSpace : NoColorSpace; if (repeat) { t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(repeat, repeat); } t.anisotropy = 4; return t;
};
/** Verkleinerungen eines Laubbilds selbst rechnen: Farbe nur aus dem Laub gemittelt (sonst helle oder dunkle Säume), dazu je Stufe die Schwelle, bei der gleich viel Laub stehen bleibt. Nachschärfen ließ die Kronen in langsamer Fahrt flimmern (gemessen 28.12.), darum nicht */
function stufen(t: Texture): number[] {
  const im = t.image as HTMLImageElement, c = document.createElement('canvas'); let w = c.width = im.width, h = c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(im, 0, 0); const first = g.getImageData(0, 0, w, h), mips = [first], deck: number[] = [];
  const schwelle = (d: Uint8ClampedArray, soll: number) => { const n = new Uint32Array(256); for (let i = 3; i < d.length; i += 4) n[d[i]]++; let s = 0, k = 255; const z = soll * d.length / 4; while (k > 0 && (s += n[k]) < z) k--; deck.push(Math.min(.64, Math.max(.3, k / 255))); };
  let q = new Float32Array(w * h * 4), sum = 0; for (let i = 0; i < q.length; i += 4) { const a = first.data[i + 3] / 255; sum += a; for (let k = 0; k < 3; k++) q[i + k] = (first.data[i + k] / 255) ** 2 * a; q[i + 3] = a; } schwelle(first.data, sum / (w * h));
  while (w > 1 || h > 1) {
    const W = Math.max(1, w >> 1), H = Math.max(1, h >> 1), n = new Float32Array(W * H * 4), out = new Uint8ClampedArray(W * H * 4); sum = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const a = (Math.min(h - 1, y * 2) * w + Math.min(w - 1, x * 2)) * 4, r = w > 1 ? 4 : 0, u = h > 1 ? w * 4 : 0, i = (y * W + x) * 4; for (let k = 0; k < 4; k++) n[i + k] = (q[a + k] + q[a + r + k] + q[a + u + k] + q[a + r + u + k]) / 4; sum += n[i + 3]; }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4, l = (y * W + Math.max(0, x - 1)) * 4, r = (y * W + Math.min(W - 1, x + 1)) * 4, u = (Math.max(0, y - 1) * W + x) * 4, d = (Math.min(H - 1, y + 1) * W + x) * 4, leer = n[i + 3] < .004, a = leer ? n[l + 3] + n[r + 3] + n[u + 3] + n[d + 3] : n[i + 3];
      for (let k = 0; k < 3; k++) out[i + k] = a > .001 ? Math.sqrt((leer ? n[l + k] + n[r + k] + n[u + k] + n[d + k] : n[i + k]) / a) * 255 : 0; out[i + 3] = n[i + 3] * 255;
    }
    schwelle(out, sum / (W * H)); mips.push(new ImageData(out, W, H)); q = n; w = W; h = H;
  }
  t.mipmaps = mips as unknown as Texture['mipmaps']; t.generateMipmaps = false; return deck;
}
let decoder: Promise<GLTFLoader> | null = null;
const loader = () => decoder ??= import('three/examples/jsm/libs/meshopt_decoder.module.js').then(m => new GLTFLoader().setMeshoptDecoder(m.MeshoptDecoder));
/** Ausschlag im Wind wird als kurze Zahl gespeichert: 1 entspricht so vielen Metern */
const SWING = 4, swing = (m: number) => Math.round(Math.min(1, m / SWING) * 32767);
/** Netze eines Pakets: Punkte zurück in Meter, Wind in Meter Ausschlag je Punkt (Stamm, Ast, Blatt) und das eingebrannte Licht der Krone. Dazu die Plätze der Reiser */
async function meshes(file: string, info: PackInfo): Promise<Net> {
  const g = await (await loader()).loadAsync(base() + file + '.glb'), out: Net = { parts: new Map(), spots: new Map(), wood: new Map() }, amp = new Map(info.pflanzen.flatMap(p => [p.nah, p.mittel].filter(Boolean).map(n => [clean(n!), p] as const))), v = new Vector3(), R = new Matrix3();
  for (const o of g.scene.children) {
    o.updateMatrix(); const name = clean(o.name);
    if ((o as Points).isPoints) {
      const q = (o as Points).geometry, P = q.getAttribute('position'), n = P.count, H = q.getAttribute('_holz');
      if (H) { const s: Holz = { n, p: new Float32Array(n * 3), h: new Float32Array(n * 4) }; for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrix).toArray(s.p, i * 3); s.h[i * 4] = (H.getX(i) / 255) ** 2 * .8; s.h[i * 4 + 1] = H.getY(i) / 255; s.h[i * 4 + 2] = H.getZ(i) / 255; s.h[i * 4 + 3] = H.getW(i); } out.wood.set(name, s); q.dispose(); continue; }
      const K = q.getAttribute('_karte'), s: Platz = { n, p: new Float32Array(n * 3), o: new Float32Array(n * 3), d: new Float32Array(n * 3), a: new Float32Array(n * 3), k: new Float32Array(n * 4) };
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrix).toArray(s.p, i * 3); for (const [f, t] of [['normal', s.o], ['_dir', s.d], ['_aus', s.a]] as const) v.fromBufferAttribute(q.getAttribute(f), i).normalize().toArray(t, i * 3); s.k[i * 4] = K.getX(i) / 255 * 4; s.k[i * 4 + 1] = K.getY(i); s.k[i * 4 + 2] = K.getZ(i) / 255; s.k[i * 4 + 3] = K.getW(i) / 255; }
      out.spots.set(name, s); q.dispose(); continue;
    }
    const p = amp.get(name), parts: Part[] = []; if (!p) continue; R.getNormalMatrix(o.matrix);
    for (const m of ((o as Mesh).isMesh ? [o] : o.children) as Mesh[]) {
      if (!m.isMesh) continue; const src = m.geometry, P = src.getAttribute('position'), W = src.getAttribute('_wind'), n = P.count, pos = new Float32Array(n * 3), wind = new Int16Array(n * 4), geo = new BufferGeometry();
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrix).toArray(pos, i * 3); if (W) { wind[i * 4] = swing(W.getX(i) * p.wind[0] * p.h); wind[i * 4 + 1] = swing(W.getY(i) * p.wind[1] * p.h); wind[i * 4 + 2] = swing(W.getZ(i) * p.wind[2]); wind[i * 4 + 3] = W.getW(i) * 32767; } else wind[i * 4 + 3] = 32767; }
      geo.setAttribute('position', new BufferAttribute(pos, 3)); geo.setAttribute('normal', src.getAttribute('normal')); geo.setAttribute('uv', src.getAttribute('uv')); geo.setAttribute('wind', new BufferAttribute(wind, 4, true)); geo.setAttribute('ton', new BufferAttribute(new Uint8Array(n * 4).fill(128), 4, true)); geo.setIndex(src.getIndex());
      parts.push({ geo, mat: (m.material as Material).name || 'laub', tris: (src.getIndex()?.count ?? n) / 3 });
    }
    out.parts.set(name, parts);
  }
  return out;
}

/** Stamm und Äste eines Baums aus seinen Linienzügen: nah fein und mit allen Ästen, sonst grob und nur die dicken (dieselbe Rechnung wie tube() in flora_wuchs.py) */
function timber(S: Holz, I: PackInfo, p: PlantInfo, near: boolean): Part {
  const tile = I.rinden[p.rinde!]?.kachel ?? 1.2, pos: number[] = [], nor: number[] = [], uv: number[] = [], wind: number[] = [], ton: number[] = [], idx: number[] = [], R = rng(p.var * 31 + p.art.length), A = new Vector3(), B = new Vector3(), D = new Vector3(), X = new Vector3(), Y = new Vector3(), N = new Vector3(), a0 = p.wind[0] * p.h, a1 = p.wind[1] * p.h;
  for (let s = 0, e = 0; s < S.n; s = e) {
    e = s + 1; while (e < S.n && !((S.h[e * 4 + 3]) & 1)) e++; const stem = S.h[s * 4 + 3] >= 2, r0 = S.h[(stem ? s : s + 1) * 4], len = e - s; if (len < 2 || !near && !stem && r0 < .03) continue; // am Ansatz sitzt ein Kragen, darum zählt der zweite Ring
    const full = r0 > .2 && stem ? 20 : r0 > .2 ? 12 : r0 > .1 ? 9 : r0 > .05 ? 6 : r0 > .024 ? 4 : 3, sides = near ? full : Math.max(3, (full >> 1) + (stem ? 2 : 0)), step = stem || len < 3 ? 1 : r0 < .016 ? 3 : len > 3 && (!near || r0 < .11) ? 2 : 1, rings: number[] = []; for (let k = s; k < e; k += step) rings.push(k); if (rings[rings.length - 1] !== e - 1) rings.push(e - 1);
    let mean = 0, v = R() * tile * 3; for (let k = s; k < e; k++) mean += S.h[k * 4] / len; const turns = Math.max(1, Math.round(Math.PI * 2 * mean / tile)), base = pos.length / 3; X.set(1, .3, 0).normalize();
    rings.forEach((k, j) => {
      A.fromArray(S.p, rings[Math.max(0, j - 1)] * 3); B.fromArray(S.p, rings[Math.min(rings.length - 1, j + 1)] * 3); D.subVectors(B, A).normalize(); X.addScaledVector(D, -X.dot(D)); if (X.lengthSq() < 1e-6) X.set(1, 0, 0).addScaledVector(D, -D.x); X.normalize(); Y.crossVectors(D, X); B.fromArray(S.p, k * 3); if (j) v += B.distanceTo(A);
      const r = S.h[k * 4], root = stem ? .3 * (p.wurzel ?? 1) * Math.exp(-Math.max(0, B.y) / .34) : 0, up = Math.max(0, B.y / p.h), w0 = swing(Math.min(1, up * up) * a0), w1 = swing(S.h[k * 4 + 1] * a1), lit = S.h[k * 4 + 2] * 32767, warm = (p.oben ?? 0) * Math.min(1, Math.max(0, (up - .32) / .3));
      for (let i = 0; i <= sides; i++) { const a = i / sides * Math.PI * 2, c = Math.cos(a), q = Math.sin(a), rr = r * (1 + root * Math.cos(5 * a + .7)), t = 5 * root * Math.sin(5 * a + .7); N.set(0, 0, 0).addScaledVector(X, c - q * t).addScaledVector(Y, q + c * t).normalize(); pos.push(B.x + (X.x * c + Y.x * q) * rr, B.y + (X.y * c + Y.y * q) * rr, B.z + (X.z * c + Y.z * q) * rr); nor.push(N.x * 127, N.y * 127, N.z * 127, 0); uv.push(i / sides * turns / I.uvk, v / tile / I.uvk); wind.push(w0, w1, 0, lit); ton.push(128 + warm * 110, 128 + warm * 127, 128, 0); }
      if (j) for (let i = 0, b = base + j * (sides + 1), a = b - sides - 1; i < sides; i++) idx.push(a + i, a + i + 1, b + i + 1, a + i, b + i + 1, b + i);
    });
  }
  const n = pos.length / 3, geo = new BufferGeometry(); geo.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); geo.setAttribute('normal', new BufferAttribute(new Int8Array(nor), 4, true)); geo.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2)); geo.setAttribute('wind', new BufferAttribute(new Int16Array(wind), 4, true)); geo.setAttribute('ton', new BufferAttribute(new Uint8Array(ton), 4, true)); geo.setIndex(new BufferAttribute(n > 65535 ? new Uint32Array(idx) : new Uint16Array(idx), 1)); return { geo, mat: 'rinde_' + p.rinde, tris: idx.length / 3 };
}

/** Bis zu dieser Höhe über dem Boden sind Zweigkarten entlang der Mittelrippe geknickt: dort kommt man ihnen nahe */
const TIEF = 4;
const jedes = (S: Platz, q: number, gross: number): Platz => { const n = Math.ceil(S.n / q), t = (a: Float32Array, b: number) => { const r = new Float32Array(n * b); for (let i = 0; i < n; i++) r.set(a.subarray(i * q * b, i * q * b + b), i * b); return r; }, k = t(S.k, 4); for (let i = 0; i < n; i++) k[i * 4] *= gross; return { n, p: t(S.p, 3), o: t(S.o, 3), d: t(S.d, 3), a: t(S.a, 3), k }; };
/** Hängende Strähne: schmal und lang. In der mittleren Stufe steht sie als Kreuz aus zwei Karten, sonst ist sie von der Seite nur ein Strich */
const straehne = (T: Reis) => /^(birke|eukalyptus)h\d$/.test(T.name);
/** Laub eines Baums aus den Plätzen seiner Reiser. near: jedes Reis aus seinen Zweigen, sonst eine Karte je Reis (dieselbe Rechnung wie entfalten() in flora_reis.py) */
function foliage(S0: Platz, I: PackInfo, p: PlantInfo, near: boolean, /** Büsche ab etwa 45 m: jede dritte Karte, dafür größer, ohne Knick und ohne Holz */ leicht = false): Part {
  const S = leicht ? jedes(S0, 3, 1.55) : S0, LOW = leicht ? -1 : TIEF;
  const mix = p.mix ?? .8; let bent = 0, flat = 0;
  for (let i = 0; i < S.n; i++) { const R = I.reiser[S.k[i * 4 + 1]], low = S.p[i * 3 + 1] < LOW; if (near) { if (R.stiel >= 0) flat++; if (low) bent += R.teile.length; else flat += R.teile.length; } else { if (low && R.teile.length > 1 && !R.seite) bent++; else flat++; if (R.seite) flat++; if (straehne(R)) flat++; } }
  const nv = bent * 6 + flat * 4, pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), uv = new Uint16Array(nv * 2), wind = new Int16Array(nv * 4), ton = new Uint8Array(nv * 4).fill(128), idx = nv > 65535 ? new Uint32Array(bent * 12 + flat * 6) : new Uint16Array(bent * 12 + flat * 6), R = rng(p.var * 77 + p.art.length);
  let v = 0, q = 0; const X = new Vector3(), D = new Vector3(), N = new Vector3(), O = new Vector3(), A = new Vector3(), x = new Vector3(), d = new Vector3(), n = new Vector3(), o = new Vector3(), w = new Vector3(), a0 = p.wind[0] * p.h, a1 = p.wind[1] * p.h, a2 = p.wind[2];
  const card = (c: Karte, k: number, two: boolean, fold: number, ao: number, sw: number, h: number, t: number, own: number) => {
    const [x0, x1, y0, y1] = c.r, [u0, v0, u1, v1] = c.uv, um = u0 + (u1 - u0) * -x0 / (x1 - x0), b = v, sg = n.dot(A) < 0 ? -1 : 1;
    for (let j = 0; j < 2; j++) for (const [cx, u] of (two ? [[x0, u0], [0, um], [x1, u1]] : [[x0, u0], [x1, u1]])) {
      const y = j ? y1 : y0, s = two ? fold * (Math.abs(cx) + Math.max(0, y) * .35) : fold * Math.max(0, y) * .35; w.copy(o).addScaledVector(x, cx * k).addScaledVector(d, y * k).addScaledVector(n, -s * k); w.toArray(pos, v * 3); const up = Math.max(0, w.y / p.h);
      // Richtung fürs Licht: halb die der Karte, halb die, aus der das Licht in die Krone fällt; zum Rand der Karte leicht nach außen gebogen
      w.copy(n).multiplyScalar(sg * (1 - mix)).addScaledVector(A, mix).addScaledVector(x, cx / (x1 - x0) * .5).addScaledVector(d, (j - .5) * .3).normalize(); nor[v * 4] = w.x * 127; nor[v * 4 + 1] = w.y * 127; nor[v * 4 + 2] = w.z * 127;
      uv[v * 2] = u * 65535; uv[v * 2 + 1] = (j ? v1 : v0) * 65535; wind[v * 4] = swing(Math.min(1, up * up) * a0); wind[v * 4 + 1] = swing(Math.min(1, sw + (j ? .1 : 0)) * a1); wind[v * 4 + 2] = swing((j * .7 + .3) * a2); wind[v * 4 + 3] = Math.min(1, ao * (j ? 1.1 : .8)) * 32767; ton[v * 4] = 128 + t * 34; ton[v * 4 + 1] = h * 255; ton[v * 4 + 2] = own * 255; v++;
    }
    if (two) { idx[q++] = b; idx[q++] = b + 1; idx[q++] = b + 4; idx[q++] = b; idx[q++] = b + 4; idx[q++] = b + 3; idx[q++] = b + 1; idx[q++] = b + 2; idx[q++] = b + 5; idx[q++] = b + 1; idx[q++] = b + 5; idx[q++] = b + 4; } else { idx[q++] = b; idx[q++] = b + 1; idx[q++] = b + 3; idx[q++] = b; idx[q++] = b + 3; idx[q++] = b + 2; }
  };
  for (let i = 0; i < S.n; i++) {
    O.fromArray(S.p, i * 3); D.fromArray(S.d, i * 3); N.fromArray(S.o, i * 3).addScaledVector(D, -D.dot(N)).normalize(); X.crossVectors(D, N); A.fromArray(S.a, i * 3); const K = S.k[i * 4], T = I.reiser[S.k[i * 4 + 1]], sw = S.k[i * 4 + 2], ao = S.k[i * 4 + 3], low = O.y < LOW, own = rng(i * 7919 + p.var), kipp = rng(i * 131 + p.var)(), eins = T.teile.length === 1, nest = rng(Math.floor(O.x / 2.2) * 73 + Math.floor(O.y / 2.2) * 179 + Math.floor(O.z / 2.2) * 283 + p.var)(), hue = nest * (eins ? .8 : .45) + own() * (eins ? .2 : .55), t = (own() * 2 - 1) * (eins ? .5 : 1), when = own(); // einzelne Zweige haben den Ton ihrer Umgebung, sonst liest man sie als große Blätter
    // Ein Reis ist nah ein dicker Ballen, in der Mitte nur eine Karte. Liegt sie flach, sieht man von der Seite bloß einen Strich; darum stellt sie sich dort nach außen auf
    if (!near && !T.seite && T.teile.length > 1 && Math.abs(N.y) > .55) { const y = (.35 + .3 * kipp) * Math.sign(N.y), h = Math.hypot(A.x, A.z), a = h > .2 ? Math.atan2(A.z, A.x) + (kipp - .5) * .9 : kipp * 97; N.set(Math.cos(a) * Math.sqrt(1 - y * y), y, Math.sin(a) * Math.sqrt(1 - y * y)); D.addScaledVector(N, -D.dot(N)); if (D.lengthSq() < .04) D.set(0, 1, 0).addScaledVector(N, -N.y); D.normalize(); X.crossVectors(D, N); }
    if (!near || T.stiel >= 0) { o.copy(O); x.copy(X); d.copy(D); n.copy(N); if (near) card(I.karten[T.stiel], K, false, 0, ao * .8, sw, .5, 0, when); else { card(T, K, low && T.teile.length > 1 && !T.seite, T.seite ? 0 : .22, ao, sw, hue, t, when); if (T.seite) { x.copy(N).negate(); n.copy(X); card(T.seite, K, false, 0, ao, sw, hue, t, when); } if (straehne(T)) { x.copy(N).negate(); n.copy(X); card(T, K, false, 0, ao * .9, sw, hue, t, when); } } }
    if (near) for (const e of T.teile) {
      o.copy(O).addScaledVector(X, e[1] * K).addScaledVector(D, e[2] * K).addScaledVector(N, e[3] * K); d.set(0, 0, 0).addScaledVector(X, e[4]).addScaledVector(D, e[5]).addScaledVector(N, e[6]); n.set(0, 0, 0).addScaledVector(X, e[7]).addScaledVector(D, e[8]).addScaledVector(N, e[9]); x.crossVectors(d, n);
      card(I.karten[e[0]], K * e[10], low, .16, ao * e[11], sw, hue * .6 + R() * .4, t * .5 + R() - .5, when);
    }
  }
  const geo = new BufferGeometry(); geo.setAttribute('position', new BufferAttribute(pos, 3)); geo.setAttribute('normal', new BufferAttribute(nor, 4, true)); geo.setAttribute('uv', new BufferAttribute(uv, 2, true)); geo.setAttribute('wind', new BufferAttribute(wind, 4, true)); geo.setAttribute('ton', new BufferAttribute(ton, 4, true)); geo.setIndex(new BufferAttribute(idx, 1)); return { geo, mat: near ? 'laub' : 'ast', tris: q / 3 };
}
const rng = (seed: number) => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// Gemeinsame Werte aller Pflanzen: Standort der Kamera, Windstärke und die Entfernungen der Stufen
// Erst beim ersten Gebrauch angelegt: wer aus dieser Datei nur die Tabellen holt (der Hintergrundrechner), zieht so kein three mit
type Shared = { EYE: { value: Vector3 }; GUST: { value: number }; SHADE: { value: number }; RANGE: { value: Vector4 }[]; NORMAL_BEGIN: string; LIGHTS: string };
let shared: Shared | undefined;
const uni = (): Shared => shared ??= { EYE: { value: new Vector3() }, GUST: { value: 1 }, SHADE: { value: .5 }, RANGE: [0, 1, 2, 3, 4, 5, 6].map(() => ({ value: new Vector4(-2, -1, 1e9, 2e9) })),
  NORMAL_BEGIN: ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', ''),
  // Durch Laub fällt auch im Schatten noch etwas Sonne: der Schatten einer Krone ist nie ganz schwarz
  LIGHTS: ShaderChunk.lights_fragment_begin.replace('directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap', 'directLight.color *= ( directLight.visible && receiveShadow ) ? .3 + .7 * getShadow( directionalShadowMap') };
const IGN = 'float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }\n';
const FADE = '#include <clipping_planes_fragment>\n  { float dn = ign(gl_FragCoord.xy); if (vFade.y <= dn && vFade.y < .999 || vFade.x < 1. - dn && vFade.x < .999) discard; }';
/** Deckbild: die Schwelle hängt von der Verkleinerung ab, so bleibt überall gleich viel Laub stehen. Mit Kantenglättung wird der Rand weich statt hart */
const DECK = 'uniform float uDeck[8]; uniform vec2 uPix;\n#ifndef SCHARF\n#define SCHARF 0.\n#endif\nfloat deckL = 0.; float deck(vec2 uv) { vec2 a = dFdx(uv * uPix), b = dFdy(uv * uPix); float A = dot(a, a), B = dot(b, b), l = clamp(.5 * log2(max(min(A, B), max(A, B) / 16.)) + SCHARF, 0., 6.99); deckL = l; int i = int(l); return mix(uDeck[i], uDeck[i + 1], fract(l)); }\n';
const EDGE = 'float kante() { vec3 g = cross(dFdx(vViewPosition), dFdy(vViewPosition)); return smoothstep(.42, .14, abs(dot(normalize(g + 1e-9), normalize(vViewPosition)))) * KANTE; }\n';
/** Lichte Kronen (Birke, Eukalyptus, Nadeln der Latsche): aus der Ferne deckt ein Reis nur so viel, wie wirklich Blätter da sind, sonst werden aus den Strähnen dichte Federn. LUFT 0 bis 1 */
const LUFTIG: Record<string, number> = { birke: .9, eukalyptus: .9, alpin: .55, laerche: .5, akazie: .4 };
/** Schimmer der Wachsschicht je Paket, Vorgabe .09. Trockene Halme und feine Nadeln haben keine: bei ihnen macht er ganze Karten weiß */
const GLANZ: Record<string, number> = { wueste: .012, alpin: .02, fynbos: .04, wiese: .03 };
const CUT = (uv: string, soft: boolean, edge = false) => soft ? `{ float ts = deck(${uv}), fw = max(fwidth(diffuseColor.a) * 1.6, .2);
#ifdef LUFT
  float lu = LUFT * smoothstep(.2, 1.5, deckL); ts = mix(ts, .5, lu); fw = mix(fw, .92, lu);
#endif
  ${edge ? 'ts += kante(); ' : ''}diffuseColor.a = clamp((diffuseColor.a - ts) / fw + .5, 0., 1.); if (diffuseColor.a < .02) discard; }` : `if (diffuseColor.a < deck(${uv})${edge ? ' + kante()' : ''}) discard; diffuseColor.a = 1.;`;
/** Licht auf Laub: weich um die Krone herum, dazu Sonne durch die Blätter (gelbgrün, am stärksten im Gegenlicht). Kein Spiegelbild des Himmels, nur ein matter Schimmer der Wachsschicht */
const LEAF = `uniform float uShade; float leafAo = 1., durch = 1.;
void RE_Direct_Leaf(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight) {
  float nl = dot(geometryNormal, directLight.direction), against = max(dot(-geometryViewDir, directLight.direction), 0.), lit = max(nl * .82 + .2, 0.) * 1.16, thru = max(.34 - nl * .68, 0.) * (.75 + 2.6 * against * against) * (.35 + 1.1 * leafAo) * durch, ao = mix(1., leafAo, uShade);
  reflectedLight.directDiffuse += directLight.color * ao * RECIPROCAL_PI * (material.diffuseColor * lit + material.diffuseColor * vec3(1.6, 1.5, .6) * thru);
#ifdef GLOSS
  float h = max(dot(normalize(directLight.direction + geometryViewDir), geometryNormal), 0.); reflectedLight.directDiffuse += directLight.color * ao * max(nl, 0.) * pow(h, 14.) * GLOSS;
#endif
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`;
/** Laubfarben sind auf Fotos geeicht; in der Welt dämpfen Himmel, Schatten und Nachbearbeitung noch einmal, das gleicht dieser Faktor aus */
const LAUBHELL = '1.3';
/** Umgebungslicht: im Inneren der Krone dunkler, aber grün, weil das Licht dort schon von Blättern kommt */
const LEAF_END = '#include <lights_fragment_end>\n  { vec3 sky = reflectedLight.indirectDiffuse / max(material.diffuseColor, vec3(.004)), own = mix(vec3(dot(material.diffuseColor, vec3(.3, .6, .1))), material.diffuseColor, .35); reflectedLight.indirectDiffuse *= mix(own * 2.6 + .06, vec3(1.), leafAo); reflectedLight.indirectDiffuse = reflectedLight.indirectDiffuse * vec3(.95, 1.02, 1.85) + sky * (.004 + .024 * leafAo); }';
/** Baut Wind, weiche Übergänge und das besondere Licht von Blättern in ein fertiges Material ein. lit: mit Licht (nicht für Schattenkarten), leaf: Blattwerk */
function living<T extends Material>(mat: T, level: number, windy: 0 | 1 | 2, leaf: { deck: number[]; pix: Vector2; luft: number; glanz?: number } | null, lit: boolean, soft = false, range = uni().RANGE[level]): T {
  const { EYE, GUST, SHADE, NORMAL_BEGIN, LIGHTS } = uni();
  mat.defines = { ...mat.defines, WIND: windy, ...(leaf && lit && (level === NEAR || level === BUSHNEAR) ? { GLOSS: (leaf.glanz ?? .09).toFixed(3) } : {}), ...(level === NEAR || level === BUSHNEAR ? { REIS_AUS: '' } : level === MID || level === BUSH ? { REIS_EIN: '' } : {}), ...(leaf && lit ? { KANTE: level === MID ? '.22' : '.5', SCHARF: soft ? '-.4' : '-.5' } : {}), ...(leaf?.luft && lit && soft && (level === MID || level === BUSH) ? { LUFT: leaf.luft.toFixed(2) } : {}) }; if (soft && leaf && lit) mat.alphaToCoverage = true;
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uTime: CLOCK, uEye: EYE, uRange: range, uGust: GUST, uShade: SHADE }, leaf ? { uDeck: { value: level === MID ? leaf.deck.map(x => x * .8) : leaf.deck }, uPix: { value: leaf.pix } } : {}); // eine Karte je Reis liegt oft schräg zum Blick und wirkt dünner als die Zweige der nahen Stufe: das gleicht die Schwelle aus
    sh.vertexShader = 'attribute vec4 wind; attribute vec4 ton; uniform float uTime; uniform float uGust; uniform vec3 uEye; uniform vec4 uRange; varying vec2 vFade; varying float vShade; varying vec3 vTon;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
{
#ifdef USE_INSTANCING
  vec3 org = (modelMatrix * instanceMatrix[3]).xyz; mat3 turn = mat3(instanceMatrix);
#else
  vec3 org = modelMatrix[3].xyz; mat3 turn = mat3(1.);
#endif
  float away = distance(org.xz, uEye.xz); vFade = vec2(smoothstep(uRange.x, uRange.y, away), 1. - smoothstep(uRange.z, uRange.w, away)); vShade = wind.w;
  // Zwischen nah und mittel wechselt jedes Reis für sich, jedes in etwas anderer Entfernung: so sieht man weder ein Umspringen noch ein Raster
  float da = 1.;
#ifdef REIS_AUS
  if (vFade.y <= ton.z) da = 0.; vFade.y = 1.;
#endif
#ifdef REIS_EIN
  if (1. - vFade.x > ton.z) da = 0.; vFade.x = 1.;
#endif
  // Ton je Karte: heller oder dunkler, frischer oder gelblicher
  { float k = 1. + (ton.x * 2. - 1.) * ${leaf ? '.16' : '.52'}, g = ton.y - .5; vTon = k * ${leaf ? 'vec3(1. + g * .2, 1. + g * .06, 1. - g * .25)' : 'vec3(1. + g * .6, 1. - g * .06, 1. - g * .8)'}; }
#if WIND > 0
  // Böen kommen und gehen. Der Stamm wiegt langsam in Windrichtung, Äste nicken, Blätter flattern
  vec3 sway = wind.xyz * ${SWING.toFixed(1)}; float ph = org.x * .37 + org.z * .23, gust = uGust * (.55 + .45 * sin(uTime * .31 + ph * .17)), w1 = sin(uTime * 1.1 + ph) * .65 + sin(uTime * 2.3 + ph * 1.9) * .35;
  vec3 lee = normalize(vec3(.8, 0., .6) * turn); transformed += lee * (w1 * .6 + .4) * sway.x * gust;
  #if WIND > 1
    float bp = dot(position, vec3(1.7, .9, 2.3)), w2 = sin(uTime * 1.7 + bp * .45 + ph * 2.), w3 = sin(uTime * 6.3 + bp * 3.1 + ph * 3.) + .5 * sin(uTime * 9.7 + bp * 5.3);
    transformed += (lee * w2 * .7 + vec3(0., w2 * .5, 0.)) * sway.y * gust + vec3(w3 * .6, w3 * .5, -w3 * .45) * sway.z * gust;
  #else
    transformed += lee * sin(uTime * 2.1 + ph * 2. + position.y * .7) * (sway.y + sway.z) * gust;
  #endif
#endif
  transformed *= da;
}`);
    let f = 'varying vec2 vFade; varying float vShade; varying vec3 vTon;\n' + IGN + (leaf ? DECK : '') + (leaf && lit ? sh.fragmentShader.replace('void main() {', EDGE + 'void main() {') : sh.fragmentShader);
    if (lit) f = f.replace('#include <clipping_planes_fragment>', FADE);
    if (leaf && lit) f = f.replace('#include <map_fragment>', 'diffuseColor *= texture2D(map, vMapUv, SCHARF);'); // ohne Kantenglättung etwas schärfer: sonst verschmelzen die Blätter eines Zweigs schon in 15 m zu einem einzigen gelappten Riesenblatt
    if (leaf) f = f.replace('#include <alphatest_fragment>', CUT('vMapUv', soft && lit, lit) + (lit ? `
#ifdef GEFAESS
  diffuseColor.rgb *= mix(vTon * ${LAUBHELL}, vec3(1.), step(.97, vShade));
#else
  diffuseColor.rgb *= vTon * ${LAUBHELL};
#endif
` : ''));
    else if (lit) f = f.replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n  diffuseColor.rgb *= vTon * (.52 + .48 * vShade);');
    // Blätter: die Richtung ist schon nach außen gebogen und gilt für beide Seiten
    if (leaf && lit) f = f.replace('#include <normal_fragment_begin>', NORMAL_BEGIN).replace('#include <lights_lambert_pars_fragment>', '#include <lights_lambert_pars_fragment>\n' + LEAF).replace('#include <lights_fragment_begin>', 'leafAo = vShade;\n#ifdef GEFAESS\n  if (vShade > .97) durch = 0.;\n#endif\n' + LIGHTS).replace('#include <lights_fragment_end>', LEAF_END);
    sh.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => `flora${windy}${+!!leaf}${+lit}${+soft}`;
  return mat;
}

/** Fernbild: ein Rechteck je Baum, das sich zur Kamera dreht. Vier Ansichten im Abstand von 45 Grad, die vier Gegenseiten sind gespiegelt. Zwischen zwei Ansichten wird weich gewechselt */
function billboard<T extends Material>(mat: T, nor: Texture | null, leaf: { deck: number[]; pix: Vector2 }, soft: boolean, korn: number, ton: [number, number, number]): T {
  const { EYE, SHADE, RANGE, LIGHTS } = uni(); if (soft) mat.alphaToCoverage = true;
  mat.defines = { ...mat.defines, FERN_RELIEF: nor ? 1 : 0, SCHARF: '-.5', KORN: korn.toFixed(2) };
  // Wo das Bild größer gezeigt wird, als es gemalt ist, zerlegt ein feines Muster den Rand und die Fläche in Laubbüschel; sonst sieht man runde Kleckse. In der Verkleinerung ist es aus und kann nicht flimmern
  const RAU = 'uniform vec2 uPix; uniform vec3 uFern;\nfloat rauh(vec2 i) { return fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453); }\nfloat rau(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(rauh(i), rauh(i + vec2(1., 0.)), f.x), mix(rauh(i + vec2(0., 1.)), rauh(i + 1.), f.x), f.y); }\n';
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uEye: EYE, uRange: RANGE[FAR], tNor: { value: nor }, uShade: SHADE, uDeck: { value: leaf.deck }, uPix: { value: leaf.pix }, uFern: { value: new Vector3(...ton) } });
    sh.vertexShader = `attribute vec4 aSpot; attribute vec4 aBox; attribute vec4 aDim; uniform vec3 uEye; uniform vec4 uRange; varying vec4 vImp; varying vec4 vTurn; varying float vView; varying vec2 vQuad; varying vec3 vRightA; varying vec2 vFade; varying vec3 vTint;
vec3 ansicht(float k, vec2 q) { k = mod(k, 8.); float m = step(4., k); q.x = mix(q.x, 1. - q.x, m); return vec3(aBox.xy + (vec2(k - 4. * m, 0.) + clamp(q, .004, .996)) * aBox.zw * vec2(.25, 1.), 1. - 2. * m); }
` + sh.vertexShader
      .replace('#include <beginnormal_vertex>', `vec3 bOrg = (modelMatrix * vec4(aSpot.xyz, 1.)).xyz, bTo = uEye - bOrg; float bAz = atan(bTo.x, bTo.z), bK = (bAz - aSpot.w) / .78539816, bF = floor(bK), bD = length(bTo.xz);
  vRightA = vec3(cos(bAz), 0., -sin(bAz)); vQuad = uv; vTint = vec3(aDim.z * (1. + aDim.w * .38), aDim.z * (1. + aDim.w * .04), aDim.z * (1. - aDim.w * .45)); vView = smoothstep(.44, .56, bK - bF);
  { vec3 a = ansicht(bF, uv), b = ansicht(bF + 1., uv); vImp = vec4(a.xy, b.xy); vTurn = vec4(bF * .78539816 + aSpot.w, a.z, (bF + 1.) * .78539816 + aSpot.w, b.z); }
  vFade = vec2(smoothstep(uRange.x, uRange.y, bD), 1. - smoothstep(uRange.z, uRange.w, bD));
  vec3 objectNormal = normalize(vec3(sin(bAz), .6, cos(bAz)));`)
      .replace('#include <begin_vertex>', 'vec3 transformed = aSpot.xyz + vRightA * (position.x * aDim.x) + vec3(0., position.y * aDim.y, 0.);');
    sh.fragmentShader = 'varying vec4 vImp; varying vec4 vTurn; varying float vView; varying vec2 vQuad; varying vec3 vRightA; varying vec2 vFade; varying vec3 vTint; uniform sampler2D tNor;\n' + RAU + IGN + DECK.replace('uniform vec2 uPix;', '') + sh.fragmentShader
      .replace('#include <clipping_planes_fragment>', FADE + '\n  bool zwei = vView > ign(gl_FragCoord.yx + 17.); vec2 imp = zwei ? vImp.zw : vImp.xy; vec2 turn = zwei ? vTurn.zw : vTurn.xy; vec2 gx = dFdx(vImp.xy) * .7, gy = dFdy(vImp.xy) * .7;')
      .replace('#include <map_fragment>', 'diffuseColor *= textureGrad(map, imp, gx, gy); vec3 cl = diffuseColor.rgb; float laubig = smoothstep(.25, .6, (cl.g - cl.b) / max(cl.g, .002)) * smoothstep(-.16, -.02, (cl.g - cl.r) / max(cl.g, .002)); float viol = smoothstep(0., .2, (cl.b - cl.g) / max(cl.b, .002)) * step(cl.r, cl.b); cl.b = mix(cl.b * 1.8, cl.g * .42, .7); diffuseColor.rgb = mix(diffuseColor.rgb * mix(vec3(1.15), vTint * uFern * 1.15, viol), cl * vTint * vec3(.83, .82, 1.) * uFern * ' + LAUBHELL + ', laubig);\n  { float gross = smoothstep(1.1, .5, length(gx * uPix) / .7) * KORN * laubig, q = rau(imp * uPix * 1.3) - .5, q2 = rau(imp * uPix * .7 + 9.) - .5; diffuseColor.a += gross * (q * .7 + q2 * .5) * smoothstep(0., .25, diffuseColor.a) * smoothstep(1., .75, diffuseColor.a); diffuseColor.rgb *= 1. + gross * (q + q2) * .4; }') // Laub an die Netze angleichen, Rinde behält ihren Ton
      .replace('#include <alphatest_fragment>', CUT('vImp.xy', soft))
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
#if FERN_RELIEF > 0
  { vec3 nm = textureGrad(tNor, imp, gx, gy).xyz * 2. - 1., r = vec3(cos(turn.x), 0., -sin(turn.x)), z = vec3(sin(turn.x), 0., cos(turn.x)); normal = normalize((viewMatrix * vec4(r * nm.x * turn.y + vec3(0., nm.y, 0.) + z * nm.z, 0.)).xyz); }
#else
  { vec2 q = vec2(vQuad.x * 2. - 1., (vQuad.y - .5) * 1.5); vec3 nl = normalize(vec3(q.x, q.y + .3, sqrt(max(.08, 1. - q.x * q.x)))); normal = normalize((viewMatrix * vec4(vRightA * nl.x + vec3(0., nl.y, 0.) + cross(vRightA, vec3(0., 1., 0.)) * nl.z, 0.)).xyz); }
#endif`).replace('#include <lights_lambert_pars_fragment>', '#include <lights_lambert_pars_fragment>\n' + LEAF).replace('#include <lights_fragment_begin>', 'durch = laubig * ' + (nor ? '.6' : '.3') + ';\n' + LIGHTS) // Durchlicht nur im Laub, nicht am Stamm, und so stark wie im Mittel der Netze, die innen dunkel sind
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n  reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(.95, 1.02, 1.6), laubig);');
  };
  mat.customProgramCacheKey = () => 'florafern' + (nor ? 1 : 0) + +soft + korn;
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
  /** Im Betrieb umstellen, ohne neu zu laden. tier: Grafikstufe. gust: Windstärke (1 = üblich). tint: Farbton allen Laubs, etwa für Herbst oder Dürre. sun, sunColour: werden angenommen, aber nicht mehr gebraucht; das Durchlicht kommt aus dem Sonnenlicht der Bühne selbst */
  set(o: { tier?: Tier; sun?: Vector3; sunColour?: Color; gust?: number; tint?: Color }): void;
  /** Pakete dieser Arten (Nummern aus ARTEN) schon vorab laden */
  preload(arten: Iterable<number>): Promise<void>;
  /** Wird gerade noch etwas geladen? */
  readonly busy: boolean;
  /** Stand nach dem letzten Verteilen, ohne Schattenkarten: Stückzahlen je Stufe, Dreiecke, Zeichenaufrufe, geladene Pakete, ihre Größe in Bytes und der Bildspeicher auf der Grafikkarte */
  readonly stats: { near: number; mid: number; far: number; small: number; triangles: number; calls: number; packs: string[]; bytes: number; memory: number };
  dispose(): void;
};

/** Die Bäume stehen 11 cm tief im Gelände, der Gehweg liegt 16 cm darüber: so hoch über dem Fuß des Baums liegt die Baumscheibe */
const HUB = .28;
/** Flache Kiste, 1,2 m im Quadrat: die Oberseite trägt das Bild, die Seiten reichen in den Boden, falls er schräg ist */
const quad0 = () => { const g = new BufferGeometry(), p: number[] = [], n: number[] = [], u: number[] = [], x: number[] = [], h = .6; const flaeche = (e: number[][], N: number[], U: number[][]) => { const b = p.length / 3; e.forEach((q, i) => { p.push(...q); n.push(...N); u.push(...U[i]); }); x.push(b, b + 1, b + 2, b, b + 2, b + 3); };
  flaeche([[-h, 0, h], [h, 0, h], [h, 0, -h], [-h, 0, -h]], [0, 1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]]); for (const [a, b] of [[-1, 1], [1, 1], [1, -1], [-1, -1]].map((q, i, l) => [q, l[(i + 1) % 4]])) flaeche([[a[0] * h, -.12, a[1] * h], [b[0] * h, -.12, b[1] * h], [b[0] * h, 0, b[1] * h], [a[0] * h, 0, a[1] * h]], [(a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2], [[0, 0], [1, 0], [1, .03], [0, .03]]);
  g.setAttribute('position', new BufferAttribute(new Float32Array(p), 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array(n), 3)); g.setAttribute('uv', new BufferAttribute(new Float32Array(u), 2)); g.setIndex(x); return g; };
/** Bild der Baumscheibe, einmal gemalt: festgetretene Erde mit Laubresten im Steinrahmen, oder ein runder Rost mit Schlitzen */
function rost(gitter: boolean): Material {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!, R = rng(gitter ? 5 : 9); g.fillStyle = '#5e5144'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5200; i++) { const k = R(), s = 1 + R() * 2.4; g.fillStyle = k < .5 ? `rgba(40,32,25,${.1 + R() * .3})` : k < .93 ? `rgba(150,132,110,${.08 + R() * .26})` : k < .975 ? 'rgba(120,112,60,.55)' : 'rgba(96,104,58,.6)'; g.fillRect(R() * 256, R() * 256, s, s * (.6 + R() * .8)); }
  if (gitter) { g.fillStyle = '#4a4744'; g.beginPath(); g.rect(0, 0, 256, 256); g.arc(128, 128, 44, 0, 7, true); g.fill('evenodd'); g.strokeStyle = '#1d1a18'; g.lineCap = 'round'; g.lineWidth = 5; for (let k = 0; k < 40; k++) for (const [a, b] of [[54, 80], [90, 116]]) { const w = (k + (a > 60 ? .5 : 0)) / 40 * Math.PI * 2; g.beginPath(); g.moveTo(128 + Math.cos(w) * a, 128 + Math.sin(w) * a); g.lineTo(128 + Math.cos(w) * b, 128 + Math.sin(w) * b); g.stroke(); } g.strokeStyle = '#6a6661'; g.lineWidth = 3; for (const r of [48, 85, 121]) { g.beginPath(); g.arc(128, 128, r, 0, 7); g.stroke(); } }
  g.strokeStyle = gitter ? '#5b5754' : '#9a958c'; g.lineWidth = gitter ? 8 : 20; g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, 256 - g.lineWidth, 256 - g.lineWidth); g.strokeStyle = 'rgba(30,28,26,.5)'; g.lineWidth = 2; g.strokeRect(gitter ? 9 : 21, gitter ? 9 : 21, gitter ? 238 : 214, gitter ? 238 : 214);
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 4; return new MeshLambertMaterial({ map: t });
}
/** Steht ein Baum frei (0) oder dicht unter anderen (1)? Gezählt werden die Bäume im Umkreis von elf Metern */
type Stand = { /** 1: ringsum Nachbarn, also hochgeschossen */ eng: Uint8Array; /** Bäume am Waldrand: Drehung, mit der ihre vollere Seite nach draußen zeigt, sonst NaN */ rand: Float32Array };
const UMKREIS = 12;
function crowded(sp: Float32Array, rund: Float32Array[]): Stand {
  const n = sp.length / SPOT, eng = new Uint8Array(n), rand = new Float32Array(n).fill(NaN), grid = new Map<number, number[]>(), key = (x: number, z: number) => Math.floor(x / UMKREIS) * 65536 + Math.floor(z / UMKREIS);
  for (const q of rund) for (let i = 0; i < q.length; i += SPOT) if (ARTEN[q[i + 3]]?.art === 'baum') { const k = key(q[i], q[i + 2]), c = grid.get(k); if (c) c.push(q[i], q[i + 2]); else grid.set(k, [q[i], q[i + 2]]); }
  for (let i = 0; i < n; i++) if (ARTEN[sp[i * SPOT + 3]]?.art === 'baum') {
    const x = sp[i * SPOT], z = sp[i * SPOT + 2]; let c = 0, sx = 0, sz = 0;
    for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const l = grid.get(key(x + a * UMKREIS, z + b * UMKREIS)); if (l) for (let j = 0; j < l.length; j += 2) { const dx = l[j] - x, dz = l[j + 1] - z, d = Math.hypot(dx, dz); if (d > .05 && d < UMKREIS) { c++; sx += dx / d; sz += dz / d; } } }
    // Liegen die Nachbarn fast alle auf einer Seite, steht der Baum am Rand
    if (c >= 5) { if (Math.hypot(sx, sz) / c < .5) eng[i] = 1; else rand[i] = Math.atan2(sz, -sx); }
  }
  return { eng, rand };
}
const hash2 = (x: number, z: number) => ((Math.imul(Math.round(x * 4), 73856093) ^ Math.imul(Math.round(z * 4), 19349663)) >>> 0);
/** Der Wald: nimmt Plätze entgegen, lädt Pakete nach Bedarf und zeichnet jede Pflanze in der Stufe, die zu Entfernung und Grafikstufe passt.
 *  half: Bilder in halber Größe laden (Vorgabe: was die Stufe sagt). Es darf nur einen Wald je Seite geben: Kamera, Sonne und Entfernungen teilen sich alle Pflanzen */
type Wunsch = { tier: Tier; half?: boolean; /** Übersetzt die Programme aller Materialien einer Gruppe im Hintergrund und meldet, wenn sie fertig sind. Neue Pakete und feinere Stufen erscheinen erst dann, so stockt kein Bild. Ohne diese Angabe übersetzt die Grafikkarte beim ersten Zeichnen. schatten: was nur in die Schattenkarte kommt, dort zeichnet three immer ohne Nebel, also auch so übersetzen */ bereit?: (g: Object3D, schatten?: Object3D) => Promise<unknown>; /** nur für die Werkstatt: alles in dieser Stufe zeigen (0 nah, 1 mittel, 3 fern) */ only?: 0 | 1 | 3 };
/** Immer leer: alle Pakete sind umgestellt. Steht nur noch da, weil world.worker.ts danach fragt */
export const OFFEN: ReadonlySet<string> = new Set<string>();
export function forest(o: Wunsch): Forest {
  let tier = o.tier, B = FLORA_TIERS[tier], dirty = true, dead = false, scale = 1, loading = 0;
  const { EYE, GUST, SHADE, RANGE } = uni(); const light = () => { SHADE.value = B.shadows ? .6 : .9; }; light();
  const group = new Group(), packs = new Map<PackId, PackRt>(), pending = new Map<PackId, Promise<void>>(), pics = new Map<string, Promise<Texture>>(), chunks = new Map<string, Float32Array>(), crowd = new Map<string, Stand>(), stale = new Set<string>(), feld = new Map<string, [number, number, number, number]>(), last = new Vector3(1e9, 0, 0), eye = new Vector3(), blick = new Vector3(), sonne = new Vector3(-.58, .62, .5), tint = new Color(1, 1, 1);
  const stats = { near: 0, mid: 0, far: 0, small: 0, triangles: 0, calls: 0, packs: [] as string[], bytes: 0, memory: 0 };
  const quad = (() => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]), 3)); g.setAttribute('uv', new BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; })();

  const cut = (P: PackRt, k: string) => { const d = [...((P.tex[k]?.t.userData.deck as number[] | undefined) ?? P.info.deck?.[k] ?? [.5])]; while (d.length < 8) d.push(d[d.length - 1]); const i = P.tex[k]?.t.image as { width: number; height: number } | undefined; return { deck: d, pix: new Vector2(i?.width ?? 1024, i?.height ?? 1024), luft: LUFTIG[P.info.paket] ?? 0, glanz: GLANZ[P.info.paket] ?? .09 }; };
  // Materialien eines Pakets für die jetzige Stufe. Laub rechnet überall einfach (Lambert) mit eigenem Durchlicht, Rinde auf starken Geräten mit Relief
  const material = (P: PackRt, name: string, level: number, mats = P.mats): Material => {
    const key = name + level; let m = mats.get(key); if (m) return m; const leaf = !name.startsWith('rinde');
    if (leaf) { m = new MeshLambertMaterial({ map: P.tex[name]?.t, normalMap: B.normals ? P.tex[name + '_n']?.t ?? null : null, alphaTest: .5, side: DoubleSide, color: tint }); m.shadowSide = DoubleSide; (m as MeshLambertMaterial).normalScale.set(1.7, 1.7); }
    else { const r = P.info.rinden[name.slice(6)], map = P.tex[name]?.t, c = new Color(...(r?.ton ?? [1, 1, 1])); if (!map) c.multiply(new Color('#6b5a4a')); m = B.normals ? new MeshStandardMaterial({ map: map ?? null, normalMap: P.tex[name + '_n']?.t ?? null, roughness: .95, metalness: 0, color: c }) : new MeshLambertMaterial({ map: map ?? null, color: c }); }
    mats.set(key, living(m, level, B.wind, leaf ? cut(P, name) : null, true, B.soft, P.range[level])); return m;
  };
  const depth = (P: PackRt, name: string, level: number, tief = P.depth): Material => {
    const key = name + level; let m = tief.get(key); if (m) return m; const leaf = !name.startsWith('rinde');
    // Seite, Bild und Schwelle genau so, wie three sie für die Schattenkarte ohnehin setzt: sonst übersetzt es das Programm dort ein zweites Mal
    m = living(new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map: P.tex[name]?.t ?? null, ...(leaf ? { alphaTest: .5, side: DoubleSide } : { side: BackSide }) }), level, B.wind, leaf ? cut(P, name) : null, false, false, P.range[level]); tief.set(key, m); return m;
  };
  const casts = (level: number, high: boolean) => level === NEAR || level === BUSHNEAR ? B.shadows >= 1 : level === MID ? B.shadows >= 2 : level === BUSH || level === BUSHFAR ? B.shadows >= 2 && high : false;
  const farMat = (P: PackRt, mats = P.mats) => { let m = mats.get('fern'); if (!m) { m = billboard(new MeshLambertMaterial({ map: P.tex.fern?.t, alphaTest: .5, color: tint }), B.normals ? P.tex.fern_n?.t ?? null : null, cut(P, 'fern'), B.soft, P.info.pflanzen.some(p => p.plaetze) ? 1 : .15, P.info.fernton ?? [1, 1, 1]); mats.set('fern', m); } return m; };
  const weit = (g: Grown) => g.small && (g.info.weit ?? 1) > 1;
  const stufe = (g: Grown, lv: number) => lv === 2 ? BUSHFAR : lv ? g.small ? (g.info.weit ?? 1) > 1 ? BUSH : SMALL : MID : g.small ? BUSHNEAR : NEAR;
  /** Ein winziges Netz je Material, mit denselben Eigenschaften wie die echten: daran übersetzt die Bühne die Programme vorab */
  const probe = (m: Material, viele: boolean, farbe: boolean) => { const q = viele ? new InstancedMesh(quad, m, 1) : new Mesh(quad, m); if (farbe) (q as InstancedMesh).instanceColor = new InstancedBufferAttribute(new Float32Array(3), 3); q.receiveShadow = viele && B.shadows > 0; q.frustumCulled = false; return q; };
  /** Ein Paket neu einkleiden: erst alle Materialien anlegen und übersetzen lassen, dann auf einen Schlag wechseln. Bis dahin bleibt zu sehen, was schon da war */
  const dress = (P: PackRt, nah = P.near === 2, dann?: () => void): Promise<void> => P.warte = P.warte.then(async () => {
    if (dead) return; const mats = new Map<string, Material>(), tief = new Map<string, Material>();
    if (o.bereit) {
      const g = new Group(), schatten = new Group(); for (const [name, level] of new Map(P.plants.flatMap(p => [...(nah ? [0] : []), 1, ...(weit(p) ? [2] : [])].flatMap(lv => p.stoff[lv].map(n => [n + stufe(p, lv), [n, stufe(p, lv)]] as const)))).values()) { const leaf = !name.startsWith('rinde'); g.add(probe(material(P, name, level, mats), true, leaf)); if (casts(level, true)) schatten.add(probe(depth(P, name, level, tief), true, leaf)); }
      if (P.info.fern) g.add(probe(farMat(P, mats), false, false)); try { await o.bereit(g, schatten); } catch (e) { console.warn(e); } for (const q of [...g.children, ...schatten.children]) if ((q as InstancedMesh).isInstancedMesh) (q as InstancedMesh).dispose(); if (dead) { for (const m of [...mats.values(), ...tief.values()]) m.dispose(); return; }
    }
    const alt = [...P.mats.values(), ...P.depth.values()]; P.mats = mats; P.depth = tief; dann?.(); kleide(P); for (const m of alt) m.dispose(); dirty = true;
  });
  const kleide = (P: PackRt) => {
    for (const g of P.plants) for (const s of g.slots) for (const m of s?.meshes ?? []) { const u = m.userData as { mat: string; level: number; high: boolean }; m.material = material(P, u.mat, u.level); m.customDepthMaterial = depth(P, u.mat, u.level); m.castShadow = casts(u.level, u.high); m.receiveShadow = B.shadows > 0; }
    if (P.farMesh) P.farMesh.material = farMat(P);
  };

  const pic = (file: string, color: boolean, repeat = 0, eigen = false) => { const n = file + (eigen ? '*' : ''); let p = pics.get(n); if (!p) pics.set(n, p = picture(file, color, repeat, eigen)); return p; };
  /** Bilder, die ein Paket auf der jetzigen Stufe braucht. Was schon in voller Größe da ist, bleibt */
  const dressUp = async (P: PackRt, fine: boolean) => {
    const I = P.info, k = (o.half ?? B.half) ? '_k' : '', jobs: Promise<void>[] = [], get = (key: string, file: string | null | undefined, color: boolean, repeat = 0) => { const old = P.tex[key]; if (!file || old && (old.file === file || !old.file.endsWith('_k'))) return; jobs.push(pic(file, color, repeat, B.soft && (key === 'laub' || key === 'ast')).then(t => { P.tex[key] = { file, t }; })); };
    if (!fine) { get('ast', I.ast && I.ast + k, true); get('fern', I.fern && I.fern + k, true); /* mit dem Relief zusammen: ohne es stünde fernes Laub beim Laden gelb im Gegenlicht */ if (B.normals) get('fern_n', I.fern && I.fern + '_n', false); for (const [n, r] of Object.entries(I.rinden)) get('rinde_' + n, r.bild + k, true, I.uvk); }
    else { get('laub', I.laub, true); if (B.normals) { get('laub_n', I.laub && I.laub + '_n', false); get('ast_n', I.ast && I.ast + '_n', false); for (const [n, r] of Object.entries(I.rinden)) get('rinde_' + n + '_n', r.bild + '_n', false, I.uvk); } }
    await Promise.all(jobs); return jobs.length > 0;
  };
  /** Welche Art für welche steht. Die häufigsten Baumarten bekommen ihr eigenes Paket, bis die Zahl der Stufe erreicht ist; jede weitere nimmt die ähnlichste, die schon da ist. Einmal entschieden, bleibt es dabei */
  const steht = new Map<number, number>();
  const waehle = (spots: Float32Array) => {
    const zahl = new Map<number, number>(); for (let i = 3; i < spots.length; i += SPOT) if (!steht.has(spots[i]) && ARTEN[spots[i]]) zahl.set(spots[i], (zahl.get(spots[i]) ?? 0) + 1);
    for (const [a] of [...zahl].sort((p, q) => q[1] - p[1])) { const A = ARTEN[a]; let b = a;
      if (A.art === 'baum' && o.only === undefined) { const eigen = [...steht].filter(([p, q]) => p === q && ARTEN[p].art === 'baum').map(([p]) => p), g = GESTALT[A.key], nah = eigen.filter(e => GESTALT[ARTEN[e].key] === g).sort((p, q) => Math.abs(ARTEN[p].h - A.h) - Math.abs(ARTEN[q].h - A.h)); if (eigen.length >= B.arten && nah.length) b = nah[0]; }
      steht.set(a, b); void load(ARTEN[b].paket); }
  };
  /** Bauanleitungen je Wuchsform aus den Netzen, die schon da sind */
  const plan = (P: PackRt, nah = P.near === 2) => {
    const tree = (n?: string) => { if (n) for (const N of P.net) { const h = N.wood.get(clean(n)); if (h) return h; } return null; }, part = (n?: string | null) => { if (n) for (const N of P.net) { const p = N.parts.get(clean(n)); if (p) return p; } return null; }, spot = (n?: string) => { if (n) for (const N of P.net) { const s = N.spots.get(clean(n)); if (s) return s; } return null; };
    for (const g of P.plants) { const i = g.info, S = spot(i.plaetze), H = tree(i.holz), wn = part(i.nah), wm = part(i.mittel);
      if (H && S) { if (!g.parts[1]) g.make[1] = () => [timber(H, P.info, i, false), foliage(S, P.info, i, false)]; if (nah) g.make[0] = () => [timber(H, P.info, i, true), foliage(S, P.info, i, true)]; g.stoff = [['rinde_' + i.rinde, 'laub'], ['rinde_' + i.rinde, 'ast'], ['ast']]; if (!g.parts[2]) g.make[2] = S.n > 60 ? () => [foliage(S, P.info, i, false, true)] : g.make[1]; if (S.n <= 60) g.stoff[2] = g.stoff[1]; continue; }
      if (!g.parts[1] && (wm || (S && !i.mittel) || (!i.mittel && wn))) g.make[1] = () => [...(wm ?? (i.mittel ? [] : wn ?? [])), ...(S ? [foliage(S, P.info, i, false)] : [])];
      const namen = (p: Part[] | null | undefined) => (p ?? []).map(q => q.mat); g.stoff = [[...namen(wn ?? wm), ...(S ? ['laub'] : [])], [...namen(wm ?? (i.mittel ? null : wn)), ...(S ? ['ast'] : [])], []]; g.stoff[2] = g.stoff[1]; if (!g.parts[2]) g.make[2] = g.make[1];
      g.make[0] = nah && P.info.laub && (S || i.mittel) && (wn || wm) ? () => [...(wn ?? wm ?? []), ...(S ? [foliage(S, P.info, i, true)] : [])] : g.make[0]; }
  };
  const load = (id: PackId) => { let p = pending.get(id); if (!p) { loading++; pending.set(id, p = (async () => {
    await clock(); const info = await hole(base() + id + '.json').then(r => r.ok ? r.json() as Promise<PackInfo> : Promise.reject(new Error('Pflanzenpaket ' + id + ' fehlt')));
    const plants: Grown[] = info.pflanzen.map(p => ({ info: p, stoff: [[], [], []], make: [null, null, null], parts: [null, null, null], slots: [null, null, null], far: -1, small: !p.fern })), byArt = new Map<number, number[]>(), P: PackRt = { id, info, plants, byArt, form: new Map(), tex: {}, net: [], mats: new Map(), depth: new Map(), range: { [MID]: { value: new Vector4() }, [BUSH]: { value: new Vector4() } }, warte: Promise.resolve(), near: 0, laeuft: false, had: '', farMesh: null, farN: 0, farCap: 0 };
    const [net] = await Promise.all([meshes(id, info), dressUp(P, false)]); if (dead) return; P.net.push(net); plan(P);
    plants.forEach((g, i) => { g.far = g.info.fern ? i : plants.findIndex(q => q.info.art === g.info.art && q.info.fern); g.small = g.far < 0; }); shapes(P); await dress(P); if (dead) return;
    packs.set(id, P); dirty = true; strengthen();
  })().catch(e => { console.warn(e); }).finally(() => { loading--; })); } return p; };
  /** Welche Wuchsformen einer Art schon ein Netz haben */
  const shapes = (P: PackRt) => { P.byArt.clear(); P.plants.forEach((g, i) => { const a = ART[g.info.art]; if (a !== undefined && (g.make[1] || g.parts[1])) P.byArt.set(a, [...(P.byArt.get(a) ?? []), i]); });
    P.form.clear(); for (const [a, v] of P.byArt) { const by = (w: string) => { const l = v.filter(i => (P.plants[i].info.wuchs ?? w) === w); return l.length ? l : v; }; const stadt = v.filter(i => P.plants[i].info.wuchs === 'stadt'), frei = by('frei'); P.form.set(a, [frei, by('stand'), stadt.length ? stadt : frei]); } };
  /** Bessere Geräte holen nach: Zweige der nahen Stufe, dann auch feine Netze, weitere Wuchsformen und Relief. Bis alles da ist, zeigt die mittlere Stufe den Baum */
  const strengthen = () => { for (const P of packs.values()) { const want = B.normals ? 'n' : B.near ? 'l' : ''; if (P.laeuft || P.had === want) continue; P.had = want; P.laeuft = true; loading++; const I = P.info;
    Promise.all([B.normals && I.nah && P.net.length < 2 ? meshes(I.nah, I) : null, dressUp(P, false), B.near ? dressUp(P, true) : false]).then(async ([net]) => { if (dead) return; if (net) P.net.push(net); const nah = !!P.tex.laub; plan(P, nah); await dress(P, nah, () => { P.near = nah ? 2 : 0; shapes(P); }); }).catch(e => { console.warn(e); }).finally(() => { loading--; P.laeuft = false; if (!dead) strengthen(); }); } };

  const slot = (P: PackRt, g: Grown, lv: 0 | 1 | 2, level: number, need: number): Slot => {
    const s = g.slots[lv]; if (s && s.cap >= need) return s;
    const cap = Math.max(4, 2 ** Math.ceil(Math.log2(need * 1.25))), im = new InstancedBufferAttribute(new Float32Array(cap * 16), 16), ic = new InstancedBufferAttribute(new Float32Array(cap * 3), 3); im.setUsage(DynamicDrawUsage); ic.setUsage(DynamicDrawUsage);
    if (s) for (const m of s.meshes) { group.remove(m); m.dispose(); }
    const high = g.info.h > 1, meshes = (g.parts[lv] ??= g.make[lv]!().map(p => { formFrei(p.geo); return p; })).map(part => { const m = new InstancedMesh(part.geo, material(P, part.mat, level), cap); m.instanceMatrix = im; if (!part.mat.startsWith('rinde')) m.instanceColor = ic; m.frustumCulled = false; m.userData = { mat: part.mat, level, high, tris: part.tris }; m.customDepthMaterial = depth(P, part.mat, level); m.castShadow = casts(level, high); m.receiveShadow = B.shadows > 0; group.add(m); return m; });
    return g.slots[lv] = { meshes, im, ic, n: 0, cap };
  };
  const farRoom = (P: PackRt, need: number) => {
    if (P.farMesh && P.farCap >= need) return; const cap = Math.max(64, 2 ** Math.ceil(Math.log2(need * 1.25))), g = new InstancedBufferGeometry(); g.setAttribute('position', quad.getAttribute('position')); g.setAttribute('normal', quad.getAttribute('normal')); g.setAttribute('uv', quad.getAttribute('uv')); g.setIndex(quad.getIndex());
    for (const [n, k] of [['aSpot', 4], ['aBox', 4], ['aDim', 4]] as const) { const a = new InstancedBufferAttribute(new Float32Array(cap * k), k); a.setUsage(DynamicDrawUsage); g.setAttribute(n, a); }
    if (P.farMesh) { group.remove(P.farMesh); P.farMesh.geometry.dispose(); } const m = new Mesh(g, farMat(P)); m.frustumCulled = false; m.receiveShadow = false; m.castShadow = false; group.add(m); P.farMesh = m; P.farCap = cap;
  };

  /** Blickrichtung in der Ebene und halber Blickwinkel mit Rand, beim letzten Verteilen und jetzt. Ab einem Viertelkreis gilt: alles zeigen (Blick steil nach unten, Werkstatt) */
  let vor = 0, halb = 9, vor0 = 0, halb0 = 9, sv = 0, cv = 1, sh = 0, ch = 1;
  /** Ist die Pflanze oder ihr Schatten im Bild? Hinter der Kamera steht der größte Teil eines Waldes. r: Rand in Metern für die Breite der Krone, h: Höhe, für die Länge des Schattens */
  const sicht = (x: number, z: number, r: number, h: number) => { if (halb0 > 1.45) return true; const l = B.shadows ? h / Math.max(.25, sonne.y) : 0; for (let k = 0; k < (l ? 3 : 1); k++) { const dx = x - sonne.x * l * k / 2 - eye.x, dz = z - sonne.z * l * k / 2 - eye.z; if (Math.abs(dx * cv - dz * sv) * ch - (dx * sv + dz * cv) * sh < r) return true; } return false; };

  // Entfernungen: was die Stufe erlaubt, und enger, wenn mehr Pflanzen dastehen als das Budget trägt
  const limit = (sorted: number[], from: number, reach: number, cap: number) => { let n = from; while (n < sorted.length && sorted[n] < reach) n++; return n - from > cap ? sorted[from + cap] : reach; };
  /** Nachbarn neu zählen, wo Kacheln dazugekommen sind; auch in den angrenzenden, sonst hielte sich jeder Baum an der Kachelgrenze für einen Waldrand */
  const nahe = (k: string) => { const f = feld.get(k)!; return [...feld].filter(([, g]) => g[0] < f[2] + UMKREIS && g[2] > f[0] - UMKREIS && g[1] < f[3] + UMKREIS && g[3] > f[1] - UMKREIS).map(([n]) => n); };
  const ordnen = () => { for (const k of stale) { const sp = chunks.get(k); if (sp) crowd.set(k, crowded(sp, nahe(k).map(n => chunks.get(n)!))); } stale.clear(); };
  function sort() {
    const N = B.near * scale, M = B.mid * scale, F = B.far * Math.max(1, scale), S = B.small * scale, trees: number[] = [], smalls: number[] = [], bushes: number[] = [], kind = new Map<number, [PackRt, [number[], number[], number[]], boolean, boolean, number] | null>();
    const who = (a: number) => { let k = kind.get(a); if (k === undefined) { const e = steht.get(a) ?? a, A = ARTEN[e], P = A ? packs.get(A.paket) : undefined, v = P?.byArt.get(e); k = P && v?.length ? [P, P.form.get(e)!, P.plants[v[0]].small, (P.plants[v[0]].info.weit ?? 1) > 1, e === a ? 1 : Math.min(1.3, Math.max(.6, ARTEN[a].h / A.h))] : null; kind.set(a, k); } return k; };
    for (const sp of chunks.values()) for (let i = 0; i < sp.length; i += SPOT) { const k = who(sp[i + 3]); if (!k) continue; const d = Math.hypot(sp[i] - eye.x, sp[i + 2] - eye.z); if (k[2]) { const e = k[3] ? d / 3 : d; if (e < S) smalls.push(e); if (k[3] && d < N) bushes.push(d); } else if (d < F) trees.push(d); }
    ordnen(); trees.sort((a, b) => a - b); smalls.sort((a, b) => a - b); bushes.sort((a, b) => a - b);
    const nearOk = N > 0 && [...packs.values()].some(P => P.near === 2);
    const tN = o.only !== undefined ? (o.only === 0 && nearOk ? 1e7 : 0) : nearOk ? limit(trees, 0, N, B.maxNear) : 0; let i0 = 0; while (i0 < trees.length && trees[i0] < tN) i0++;
    const tM = o.only !== undefined ? (o.only === 3 ? 0 : 2e7) : Math.max(tN, limit(trees, i0, M, B.maxMid)); let i1 = i0; while (i1 < trees.length && trees[i1] < tM) i1++;
    const tF = o.only !== undefined ? 4e7 : Math.max(tM, limit(trees, i1, F, B.maxFar)), tS = limit(smalls, 0, S, B.maxSmall), tB = o.only !== undefined ? tN : nearOk ? limit(bushes, 0, N * .7, B.maxNear * 2) : 0, bN = Math.max(2, tN * .12), bM = Math.max(4, tM * .08), bB = Math.max(1.5, tB * .15), tL = Math.min(tS * 3, Math.max(tB + 6, 47 * Math.min(1.3, scale))), bL = 5;
    RANGE[NEAR].value.set(-2, -1, tN - bN, tN); RANGE[MID].value.set(tN > 0 ? tN - bN : -2, tN > 0 ? tN : -1, tM - bM, tM); RANGE[FAR].value.set(tM - bM, tM, tF * .9, tF); RANGE[SMALL].value.set(-2, -1, tS * .6, tS); RANGE[BUSHNEAR].value.set(-2, -1, tB - bB, tB); RANGE[BUSH].value.set(tB > 0 ? tB - bB : -2, tB > 0 ? tB : -1, tL - bL, tL); RANGE[BUSHFAR].value.set(tL - bL, tL, tS * 3 * .75, tS * 3);
    for (const P of packs.values()) for (const l of [MID, BUSH]) { P.range[l].value.copy(RANGE[l].value); if (P.near !== 2) { P.range[l].value.x = -2; P.range[l].value.y = -1; } }
    // 1. zählen, 2. Platz schaffen, 3. füllen
    for (const P of packs.values()) { P.farN = 0; for (const g of P.plants) for (const s of g.slots) if (s) s.n = 0; }
    const count = new Map<Grown, [PackRt, number, number, number]>(), farNeed = new Map<PackRt, number>();
    const each = (fn: (P: PackRt, g: Grown, sp: Float32Array, i: number, near: boolean, mid: boolean, far: boolean, gross: number, key: string, leicht: boolean) => void) => {
      for (const [key, sp] of chunks) for (let i = 0, eng = crowd.get(key)?.eng; i < sp.length; i += SPOT) {
        const k = who(sp[i + 3]); if (!k) continue; const [P, forms, small, bush, gross] = k, v = forms[strasse(sp[i + 4]) ? 2 : eng?.[i / SPOT] ?? 0], x = sp[i], z = sp[i + 2], d = Math.hypot(x - eye.x, z - eye.z), g = P.plants[v[hash2(x, z) % v.length]], fine = P.near === 2 && !!(g.parts[0] || g.make[0]);
        if (small) { const e = bush ? d / 3 : d; if (e >= tS || !sicht(x, z, bush ? 4 : 2, (sp[i + 4] % 100 || 1) * gross * g.info.h)) continue; if (bush) { const n = fine && d < tB; fn(P, g, sp, i, n, (!n || d > tB - bB) && d < tL, false, gross, key, d > tL - bL); continue; }
          // Kleines wird ab 46 m lichter: jede Pflanze hat ihre eigene Grenze und schrumpft auf den letzten sechs Metern in den Boden
          const h = (hash2(z, x + 3) & 1023) / 1023, k = Math.min(1, ((tS > 46 ? 46 + (tS - 46) * h * h : tS + 6) - d) / 6); if (k > 0) fn(P, g, sp, i, false, true, false, gross * k, key, false); continue; }
        if (d >= tF || !sicht(x, z, 7, (sp[i + 4] % 100 || 1) * gross * g.info.h)) continue; const near = d < tN && fine, mid = d < tM && (!near || d > tN - bN), far = d > tM - bM && g.far >= 0;
        fn(P, g, sp, i, near, mid && !!(g.parts[1] || g.make[1]), far, gross, key, false);
      }
    };
    each((P, g, _sp, _i, near, mid, far, _gross, _key, leicht) => { let c = count.get(g); if (!c) count.set(g, c = [P, 0, 0, 0]); if (near) c[1]++; if (mid) c[2]++; if (leicht) c[3]++; if (far) farNeed.set(P, (farNeed.get(P) ?? 0) + 1); });
    for (const [g, [P, n, m, l]] of count) { if (n) slot(P, g, 0, stufe(g, 0), n); if (m) slot(P, g, 1, stufe(g, 1), m); if (l) slot(P, g, 2, stufe(g, 2), l); }
    for (const [P, n] of farNeed) farRoom(P, n);
    stats.near = stats.mid = stats.far = stats.small = stats.triangles = stats.calls = 0;
    const wohin = (key: string, i: number) => { const r = crowd.get(key)?.rand[i / SPOT]; return r === undefined || Number.isNaN(r) ? undefined : r; };
    each((P, g, sp, i, near, mid, far, gross, key, leicht) => {
      // Kein Baum gleicht dem anderen: Breite, Helligkeit und Farbton schwanken mit dem Ort
      const x = sp[i], y = sp[i + 1], z = sp[i + 2], q0 = hash2(z + 7, x), hue = (q0 & 255) / 255 - .5, wide = 1 + ((q0 >> 8 & 255) / 255 - .5) * .16, s = (sp[i + 4] % 100 || 1) * gross, yaw = (strasse(sp[i + 4]) ? undefined : wohin(key, i)) ?? sp[i + 5], tone = 1 + sp[i + 6] * .11, dry = Math.max(0, sp[i + 7]) * (DURST[g.info.art] ?? 1), T = g.info.ton, r = T[0] * tone * (1 + dry * .38 + hue * .17), gr = T[1] * tone * (1 + dry * .04 + hue * .03), b = T[2] * tone * (1 - dry * .45 - hue * .2), c = Math.cos(yaw) * s * wide, n = Math.sin(yaw) * s * wide;
      for (const lv of [0, 1, 2] as const) { if (!(lv === 2 ? leicht : lv ? mid : near)) continue; const S = g.slots[lv]!, a = S.im.array as Float32Array, q = S.n * 16, col = S.ic.array as Float32Array; a[q] = c; a[q + 1] = 0; a[q + 2] = -n; a[q + 3] = 0; a[q + 4] = 0; a[q + 5] = s; a[q + 6] = 0; a[q + 7] = 0; a[q + 8] = n; a[q + 9] = 0; a[q + 10] = c; a[q + 11] = 0; a[q + 12] = x; a[q + 13] = y; a[q + 14] = z; a[q + 15] = 1; col[S.n * 3] = r; col[S.n * 3 + 1] = gr; col[S.n * 3 + 2] = b; S.n++; }
      if (far) { const f = P.plants[g.far].info, fb = f.fern!, k = s * g.info.h / f.h, ge = P.farMesh!.geometry, q = P.farN * 4, A = ge.getAttribute('aSpot').array as Float32Array, X = ge.getAttribute('aBox').array as Float32Array, D = ge.getAttribute('aDim').array as Float32Array;
        A[q] = x; A[q + 1] = y; A[q + 2] = z; A[q + 3] = yaw; X[q] = fb.uv[0]; X[q + 1] = fb.uv[1]; X[q + 2] = fb.uv[2] - fb.uv[0]; X[q + 3] = fb.uv[3] - fb.uv[1]; D[q] = fb.w * k * wide; D[q + 1] = fb.h * k; D[q + 2] = tone * (1 + hue * .04); D[q + 3] = dry + hue * .42; P.farN++; }
    });
    scheiben(); stats.memory = 0; const seen = new Set<Texture>();
    for (const P of packs.values()) {
      for (const g of P.plants) g.slots.forEach((s, lv) => { if (!s) return; for (const m of s.meshes) { m.count = s.n; m.visible = s.n > 0; if (s.n) { stats.calls++; stats.triangles += s.n * (m.userData as { tris: number }).tris; } } if (s.n) { s.im.needsUpdate = true; s.ic.needsUpdate = true; s.im.clearUpdateRanges(); s.im.addUpdateRange(0, s.n * 16); s.ic.clearUpdateRanges(); s.ic.addUpdateRange(0, s.n * 3); if (g.small) stats.small += s.n; else if (lv === 0) stats.near += s.n; else stats.mid += s.n; } });
      if (P.farMesh) { const ge = P.farMesh.geometry as InstancedBufferGeometry; ge.instanceCount = P.farN; P.farMesh.visible = P.farN > 0; if (P.farN) { for (const n of ['aSpot', 'aBox', 'aDim']) { const a = ge.getAttribute(n) as InstancedBufferAttribute; a.needsUpdate = true; a.clearUpdateRanges(); a.addUpdateRange(0, P.farN * 4); } stats.calls++; stats.triangles += P.farN * 2; stats.far += P.farN; } }
      for (const q of Object.values(P.tex)) if (q && !seen.has(q.t)) { seen.add(q.t); const i = q.t.image as { width: number; height: number }; stats.memory += i.width * i.height * ((q.t as { isCompressedTexture?: boolean }).isCompressedTexture ? 1 : 4) * 4 / 3; }
    }
    stats.packs = [...packs.keys()]; const files = new Map<string, number>(); for (const P of packs.values()) { const b = P.info.bytes ?? {}; files.set(P.id, (b.glb ?? 0) + (P.net.length > 1 ? b.nah ?? 0 : 0)); for (const q of Object.values(P.tex)) if (q) files.set(q.file, b[q.file] ?? 0); } stats.bytes = [...files.values()].reduce((s, v) => s + v, 0);
  }

  /** Baumscheiben der Straßenbäume in der Nähe: ein Rahmen aus Stein mit Erde darin oder ein Rost aus Gusseisen */
  const kreise: (InstancedMesh | null)[] = [null, null], kreisDa = [!o.bereit, !o.bereit];
  function scheiben() {
    const R = tier ? 60 : 0, n = [0, 0]; for (const q of [0, 1]) {
      const l: number[] = []; if (R) for (const sp of chunks.values()) for (let i = 0; i < sp.length; i += SPOT) if (strasse(sp[i + 4]) === q + 2 && Math.hypot(sp[i] - eye.x, sp[i + 2] - eye.z) < R) l.push(sp[i], sp[i + 1], sp[i + 2]);
      let m = kreise[q]; if (l.length && (!m || m.instanceMatrix.count * 3 < l.length)) { const alt = m; if (alt) { group.remove(alt); alt.dispose(); } m = kreise[q] = new InstancedMesh(alt?.geometry ?? quad0(), alt?.material ?? rost(q === 1), Math.max(32, l.length / 3 * 2)); m.frustumCulled = false; m.receiveShadow = true; m.instanceMatrix.setUsage(DynamicDrawUsage); group.add(m); if (o.bereit && !kreisDa[q]) { const g = new Group(); g.add(probe(m.material as Material, true, false)); void o.bereit(g).catch(() => { }).then(() => { kreisDa[q] = dirty = true; }); } }
      if (!m) continue; const a = m.instanceMatrix.array as Float32Array; for (let i = 0; i < l.length; i += 3) { const o = i / 3 * 16; a.fill(0, o, o + 16); a[o] = a[o + 5] = a[o + 10] = a[o + 15] = 1; a[o + 12] = l[i]; a[o + 13] = l[i + 1] + HUB; a[o + 14] = l[i + 2]; } m.count = l.length / 3; m.visible = m.count > 0 && kreisDa[q]; m.instanceMatrix.needsUpdate = true; n[q] = m.count;
    }
    for (const c of n) if (c) { stats.calls++; stats.triangles += c * 10; }
  }

  return {
    group, stats, get busy() { return loading > 0; },
    put(key, spots) {
      chunks.set(key, spots); let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let i = 0; i < spots.length; i += SPOT) { a = Math.min(a, spots[i]); b = Math.min(b, spots[i + 2]); c = Math.max(c, spots[i]); d = Math.max(d, spots[i + 2]); }
      feld.set(key, [a, b, c, d]); for (const n of nahe(key)) stale.add(n); stale.add(key); dirty = true; waehle(spots);
    },
    drop(key) { crowd.delete(key); feld.delete(key); stale.delete(key); if (chunks.delete(key)) dirty = true; },
    update(cam, viewHeight) {
      cam.getWorldPosition(EYE.value); eye.copy(EYE.value); group.worldToLocal(eye);
      cam.getWorldDirection(blick); const flach = Math.hypot(blick.x, blick.z); vor = Math.atan2(blick.x, blick.z); halb = o.only !== undefined || flach < .8 ? 9 : Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect / flach) + .2; const dreh = Math.abs(vor - vor0); if (Math.min(dreh, Math.PI * 2 - dreh) > .1 && halb0 < 2 || Math.abs(halb - halb0) > .05) dirty = true;
      const k = Math.min(1.35, Math.max(.55, viewHeight / 1080 * Math.tan(27.5 * Math.PI / 180) / Math.tan(cam.fov * Math.PI / 360))); if (Math.abs(k - scale) > .04) { scale = k; dirty = true; }
      if (!dirty && eye.distanceToSquared(last) < Math.max(1, B.mid * .02) ** 2) return; dirty = false; last.copy(eye); vor0 = vor; halb0 = halb; sv = Math.sin(vor); cv = Math.cos(vor); sh = Math.sin(halb); ch = Math.cos(halb); sort();
    },
    set(s) {
      if (s.gust !== undefined) GUST.value = s.gust; if (s.sun && s.sun.y > 0) sonne.copy(s.sun).normalize();
      if (s.tint) { tint.copy(s.tint); for (const P of packs.values()) for (const [k, m] of P.mats) if (!k.startsWith('rinde')) (m as MeshLambertMaterial).color.copy(tint); }
      if (s.tier !== undefined && s.tier !== tier) { tier = s.tier; B = FLORA_TIERS[tier]; light(); for (const P of packs.values()) void dress(P); strengthen(); dirty = true; }
    },
    preload(arten) { const need = new Set<PackId>(); for (const a of arten) if (ARTEN[a]) need.add(ARTEN[a].paket); return Promise.all([...need].map(load)).then(() => undefined); },
    dispose() { dead = true; for (const m of kreise) if (m) { (m.material as MeshLambertMaterial).map?.dispose(); (m.material as Material).dispose(); m.geometry.dispose(); m.dispose(); } for (const P of packs.values()) { for (const m of [...P.mats.values(), ...P.depth.values()]) m.dispose(); for (const g of P.plants) { for (const s of g.slots) for (const m of s?.meshes ?? []) m.dispose(); for (const ps of g.parts) for (const p of ps ?? []) p.geo.dispose(); } P.farMesh?.geometry.dispose(); } for (const p of pics.values()) void p.then(t => t.dispose()).catch(() => { }); group.clear(); quad.dispose(); packs.clear(); chunks.clear(); pics.clear(); crowd.clear(); },
  };
}

// ---------- Was wo wächst: Daten für das Verteilen im Hintergrund (ohne three, nur Zahlen) ----------
/** [Nummer der Art, Gewicht] */
/** Kleines Paket mit einem einzigen Laubbild (Pflanzen an Häusern, hauspflanzenbild.ts): Netze je Art, nah und weit, dazu die Materialien der Stufe. Topf und Korb stecken im selben Bild: Verschattung 1 heißt dort Gefäß. weiter: Entfernungen, in denen nah aus- und weit eingeblendet wird */
export async function kleinpaket(id: string, stufe: Tier, weiter: [Vector4, Vector4]) {
  await clock(); const B = FLORA_TIERS[stufe], I = await hole(base() + id + '.json').then(r => r.json()) as PackInfo, k = B.half ? '_k' : '', U = uni(), netze: Net[] = [await meshes(I.paket, I)];
  const [t, n, nah] = await Promise.all([picture(I.ast + k, true, 0, B.soft), B.normals ? picture(I.ast + '_n', false, 0, false) : null, B.near && I.nah ? meshes(I.nah, I) : null]); if (nah) netze.push(nah);
  const deck = [...((t.userData.deck as number[] | undefined) ?? I.deck?.ast ?? [.5])]; while (deck.length < 8) deck.push(deck[deck.length - 1]); const im = t.image as { width: number; height: number }, leaf = { deck, pix: new Vector2(im?.width ?? 1024, im?.height ?? 1024), luft: 0 };
  const stoff = weiter.map(v => { const m = new MeshLambertMaterial({ map: t, normalMap: n, alphaTest: .5, side: DoubleSide }); m.shadowSide = DoubleSide; m.normalScale.set(1.7, 1.7); m.defines = { GEFAESS: '' }; return living(m, SMALL, B.wind, leaf, true, B.soft, { value: v }); });
  const tief = living(new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map: t, alphaTest: .5, side: DoubleSide }), SMALL, B.wind, leaf, false, false, { value: weiter[0] });
  const geo = (name?: string | null) => { if (name) for (const N of netze) { const p = N.parts.get(clean(name))?.[0]; if (p) return p; } return null; };
  return { arten: new Map(I.pflanzen.map(p => [p.art, { nah: geo(p.nah), weit: geo(p.mittel ?? p.nah) }] as const)), stoff, tief, auge: U.EYE, dispose() { for (const m of [...stoff, tief]) m.dispose(); t.dispose(); n?.dispose(); for (const N of netze) for (const p of N.parts.values()) for (const q of p) q.geo.dispose(); } };
}
export type Share = [art: number, weight: number];
export type FloraMix = {
  /** Bäume in Wald und freier Landschaft */ wood: Share[]; /** Bäume an Straßen, in Parks und Gärten */ town: Share[]; /** Büsche */ shrubs: Share[]; /** Kleines am Boden */ ground: Share[]; /** am ruhigen Ufer: See, Teich, träger Fluss */ shore: Share[]; /** am Wildbach und in der Klamm: kein Schilf, dafür Pestwurz, Weidenbüsche und Farn */ brook: Share[];
  /** Bäume je Hektar: im Wald, auf offenem Land (Wiese, Feld, Ödland), in Parks, in bebautem Gebiet */ trees: [wood: number, open: number, park: number, town: number];
  /** Grasbüschel je 100 m² auf offenem Land weit neben der Strecke (bis 150 m): Hochland der Anden, Steppe. 0: keine */ tufts: number; /** Art dieser Büschel */ tuft: number; /** Büsche je Hektar: im Wald, auf offenem Land. Kleines je 100 m²: im Wald, auf offenem Land */ bushes: [number, number]; small: [number, number];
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
const TEMPERATE_GROUND = 'grasbusch 2, blume 2, farn 1', SHORE = 'schilf 7, busch 1, grasbusch 1', BACH = 'pestwurz 3, busch 2, farn 2, grasbusch 1.5';
const BASE: Base[] = [
  /* 0 Mitteleuropa */ { wood: 'buche 4, eiche 3, fichte 3, kiefer 1.5, birke 1.5, tanne 1, linde .5', town: 'linde 3, platane 2.5, eiche 1, birke 1, pappel .7, buche .5', shrubs: 'busch 3, hecke 1', ground: TEMPERATE_GROUND, trees: [320, 6, 60, 26] },
  /* 1 Mittelmeer */ { wood: 'pinie 3, olive 2, zypresse 1.5, eiche 1.5', town: 'platane 2, pinie 2, zypresse 2, olive 1.5, dattelpalme .6', shrubs: 'busch 2, wuestenbusch 1, feigenkaktus .3, agave .2', ground: 'trockengras 2, blume 1, grasbusch 1', trees: [170, 5, 45, 20], dry: .25 },
  /* 2 Venedig */ { wood: 'pinie 2, pappel 1.5, eiche 1, zypresse 1', town: 'platane 2, pinie 1.5, linde 1, zypresse 1', shrubs: 'busch 2, hecke 1', ground: 'grasbusch 2, blume 1', trees: [140, 4, 40, 9], dry: .1 },
  /* 3 Kykladen */ { wood: 'olive 3, pinie 1, zypresse 1', town: 'olive 2, zypresse 1, dattelpalme .5, eukalyptus .3', shrubs: 'wuestenbusch 3, busch 1, feigenkaktus .7, agave .4', ground: 'trockengras 3, blume .5', trees: [60, 2, 25, 7], dry: .5 },
  /* 4 Alpen */ { wood: 'fichte 6, laerche 2, tanne 1.5, buche 1, kiefer .7', town: 'linde 1, birke 1, fichte 1.5, laerche .5', shrubs: 'busch 1.5, gruenerle .8, alpenrose .6', ground: 'blume 3, grasbusch 2, farn 1', trees: [380, 8, 50, 18] },
  /* 5 Nordwesteuropa */ { wood: 'eiche 4, buche 3, birke 2, kiefer 1.5, fichte 1', town: 'platane 3, linde 2.5, eiche 1.5, birke 1', shrubs: 'hecke 2.5, busch 2', ground: 'farn 2, grasbusch 2, blume 1.5', trees: [300, 7, 60, 24] },
  /* 6 Norden */ { wood: 'fichte 4.5, kiefer 4, birke 3', town: 'birke 3, linde 1.5, kiefer 1, fichte 1', shrubs: 'busch 1.5', ground: 'farn 1.5, grasbusch 2, blume 1', trees: [420, 10, 60, 22] },
  /* 7 Japan */ { wood: 'tanne 2.5, bambus 2, ahorn 2, schwarzkiefer 1.5, fichte 1, buche 1, kirsche 1', town: 'kirsche 3, ginkgo 1.7, ahorn 1.5, schwarzkiefer 1.5, bambus .7', shrubs: 'busch 2, hecke 2', ground: 'farn 2.5, grasbusch 1, blume .7', trees: [450, 8, 70, 22] },
  /* 8 Nordamerika */ { wood: 'eiche 2.5, kiefer 2.5, fichte 2, tanne 1.5, birke 1.5, buche 1, linde .5', town: 'platane 2, eiche 2, linde 2, birke .7, kiefer .7, dattelpalme .5', shrubs: 'busch 2.5', ground: 'grasbusch 2.5, blume 1.5, farn 1', trees: [330, 7, 55, 26] },
  /* 9 Tropen */ { wood: 'tropenbaum 5, kokospalme 2, banane 1.5', town: 'kokospalme 3, tropenbaum 2, banane 1.5, dattelpalme .5', shrubs: 'busch 2, banane 1.5', ground: 'farn 3, grasbusch 2, blume 1', trees: [520, 12, 80, 26] },
  /* 10 Wüste */ { wood: 'akazie 1', town: 'dattelpalme 4, ficus 2.5, akazie .3', shrubs: 'wuestenbusch 4, kaktus 1, feigenkaktus .4, agave .2', ground: 'trockengras 1', trees: [0, .25, 14, 4], dry: .7 },
  /* 11 Welt */ { wood: 'eiche 2, kiefer 2, eukalyptus 1.5, pappel 1, birke 1, zypresse .5', town: 'platane 2, linde 1.5, eukalyptus 1, pappel 1, kiefer .7', shrubs: 'busch 2', ground: 'grasbusch 2, blume 1, trockengras 1', trees: [240, 5, 45, 20], dry: .15 },
  /* 12 Ostasien */ { wood: 'kiefer 2.5, bambus 2.5, tanne 1.5, eiche 1.5, birke 1.5, buche 1, ahorn 1, tropenbaum 1', town: 'platane 3, ginkgo 1.8, pappel 1.2, kirsche 1, schwarzkiefer 1, tropenbaum 2, bambus .8', shrubs: 'busch 2, hecke 2', ground: 'farn 2, grasbusch 1.5, blume 1', trees: [380, 7, 65, 24] },
  /* 13 Lateinamerika */ { wood: 'tropenbaum 4, eukalyptus 2, kokospalme 2, banane 1.5, kiefer 1, pappel 1', town: 'ficus 2, tropenbaum 1, platane 2, dattelpalme 1.5, kokospalme 1.5, eukalyptus 1, banane .7', shrubs: 'busch 2, banane 1, agave .3, feigenkaktus .2', ground: 'grasbusch 2, farn 2, blume 1', trees: [420, 8, 60, 22], dry: .1 },
  /* 14 Japan, alte Viertel */ { wood: 'tanne 2.5, bambus 2.5, ahorn 2.5, schwarzkiefer 1.5, kirsche 1, buche 1', town: 'kirsche 3, schwarzkiefer 2.5, ahorn 2.5, bambus 1.2, ginkgo .6', shrubs: 'hecke 2, busch 2', ground: 'farn 2.5, grasbusch 1, blume .7', trees: [450, 8, 80, 16] },
  /* 15 Paris */ { wood: 'eiche 3, buche 2.5, birke 1, kiefer .5', town: 'platane 5, linde 2.5, buche 1, pappel .5', shrubs: 'hecke 2.5, busch 1.5', ground: TEMPERATE_GROUND, trees: [300, 5, 70, 26] },
  /* 16 Osteuropa */ { wood: 'kiefer 3.5, birke 3.5, fichte 3, eiche 1.5, linde 1, pappel 1', town: 'linde 3, pappel 2.5, birke 2, platane .5, fichte .5', shrubs: 'busch 2.5', ground: TEMPERATE_GROUND, trees: [380, 6, 60, 24] },
  /* 17 Südostasien */ { wood: 'tropenbaum 5, kokospalme 2.5, banane 2', town: 'kokospalme 3, tropenbaum 2.5, banane 1.5', shrubs: 'busch 2, banane 1', ground: 'farn 3, grasbusch 2', trees: [550, 14, 85, 28] },
  /* 18 Südasien */ { wood: 'tropenbaum 3, kokospalme 2, akazie 1.5, eukalyptus 1.5, bambus 1, dattelpalme .7', town: 'ficus 3, tropenbaum 1, kokospalme 1.5, eukalyptus .7, akazie 1, dattelpalme .5', shrubs: 'busch 2, wuestenbusch .7', ground: 'grasbusch 2, trockengras 1.5', trees: [220, 8, 55, 20], dry: .25 },
  /* 19 Afrika */ { wood: 'akazie 5, eukalyptus 1, tropenbaum 1, dattelpalme .3', town: 'akazie 2, eukalyptus 2, tropenbaum 1.5, kokospalme 1, banane 1, zypresse .5', shrubs: 'busch 1.5, wuestenbusch 1.5', ground: 'trockengras 3, grasbusch 1.5', trees: [70, 5, 35, 14], dry: .4 },
  /* 20 Anden */ { wood: 'eukalyptus 3, polylepis 2, kiefer .6', town: 'eukalyptus 2.5, polylepis 1, kiefer .5, zypresse .6', shrubs: 'busch 1.4, wuestenbusch 1, agave .8, feigenkaktus .6, kaktus .2', ground: 'trockengras 4, grasbusch 1', trees: [55, 2, 25, 8], dry: .45 },
  /* 21 Himalaya */ { wood: 'kiefer 3, tanne 2.5, fichte 1.5, eiche 1.5, birke 1, laerche .7, bambus .5', town: 'pappel 2, kiefer 1.5, birke .5', shrubs: 'busch 1.5, alpenrose 1.2', ground: 'grasbusch 2, blume 1.5, farn .7', trees: [280, 4, 30, 10], dry: .1 },
];
const shares = (s: string): Share[] => s.split(',').map(p => p.trim().split(' ')).filter(p => ART[p[0]] !== undefined).map(p => [ART[p[0]], +p[1]]);
/** Darf diese Art hier wachsen? Nach Breite, Länge, Höhe über dem Meer und Trockenheit. Tropisches endet spätestens bei 2500 m, Palmen und Bananen viel tiefer; in den Anden stehen Eukalyptus, Queñua, Agaven, flache Feigenkakteen und Ichu-Gras.
 *  Säulenkakteen gibt es nur in der Sonora, im trockenen Mexiko und im trockenen Süden der Anden. Gilt für die Landschaft und für Straßenbäume, geprüft an einer Liste von Orten in tests/flora.test.ts */
export function darf(key: string, o: { lat: number; lon?: number; high: number; arid?: boolean }): boolean {
  const a = Math.abs(o.lat), lon = o.lon ?? 0, h = o.high, west = lon < -30;
  switch (key) {
    case 'kokospalme': return a < 26 && h < 500;
    case 'banane': return a < 30 && h < 1800;
    case 'tropenbaum': return h < (a < 14 ? west ? 2500 : 2000 : a < 24 ? 1800 : a < 31 ? 800 : 0);
    case 'ficus': return a < 38 && h < (a < 24 ? 2300 : 1900);
    case 'dattelpalme': return west && o.lat > 0 ? h < 1300 && (o.lat < 31 || o.lat < 35 && lon < -111 || o.lat < 38.2 && lon < -121.5 && h < 150) : a < 44 && (h < (a > 38 ? 200 : 1300) || /* auf den Plätzen von Quito und Cusco stehen Kanarenpalmen, in den feuchten Tälern darunter keine */ lon > -82 && lon < -64 && a < 18 && h > 2500 && h < 3450);
    case 'akazie': return a < 36 && h < 2600;
    case 'bambus': return a < 42 && h < 2500;
    case 'eukalyptus': return a < 45 && h < (a < 28 ? west ? 3950 : 3000 : 1400);
    case 'zypresse': return a < 48 && h < (a < 32 ? west || lon > 60 ? 3700 : 3100 : a < 38 ? 2400 : 1000);
    case 'polylepis': return west && a < 30 && h > 2700;
    case 'kaktus': return west && (o.lat > 22 && o.lat < 35 && lon < -105 && lon > -120 && h < 1500 || o.lat > 15 && o.lat < 26 && lon < -96 && lon > -115 && h < 2300 && !!o.arid || o.lat < -18 && o.lat > -29 && lon > -70 && lon < -63 && h > 1200 && h < 4000);
    case 'agave': case 'feigenkaktus': return (west || lon > -20 && lon < 48) && a < 44 && h < (a > 30 ? o.arid ? 1500 : 600 : west ? 3900 : 2600) && !(a < 14 && h < 1500 && !o.arid);
    case 'olive': case 'pinie': return a < 46 && h < 1100;
    case 'baumfarn': return a < 24 && h < 2500 && !o.arid;
    case 'blume': return a > 24 && !(lon > 100 && lon < 150 && o.lat < 40 && o.lat > 0);
    case 'ichu': return west && o.lat < 12 && h > 2500;
    case 'fynbos': case 'restio': return o.lat < -32 && o.lat > -35 && lon > 17.8 && lon < 26 && h < 2000;
    case 'laerche': return a > 25;
    case 'buche': return h < 1500;
    case 'eiche': return h < (a < 30 ? 3000 : 1900);
    case 'linde': case 'platane': return h < (a < 30 ? 2300 : 1900);
    case 'ginkgo': case 'kirsche': case 'kirschgruen': case 'ahorn': return h < 1900;
    case 'schwarzkiefer': return h < 1500;
    case 'jacaranda': case 'jacblau': return a > 10 && a < 41 && h < (a < 24 ? 2900 : a < 30 ? 1800 : 700); /* beide vertragen keinen strengen Frost */ case 'tipa': return a > 14 && a < 40 && h < (a < 24 ? 2700 : a < 30 ? 1700 : 700);
    case 'araukarie': return west && o.lat < -10 && a < 43 && h < 3500;
    default: return true;
  }
}
/** Blüht die Jacaranda hier gerade? Sie blüht rund sechs Wochen: auf der Südhalbkugel Mitte Oktober bis Anfang Dezember, in Mexiko Februar bis April, am Mittelmeer und in Kalifornien Mitte Mai bis Ende Juni. Das ist überall Sommer oder Trockenzeit und passt zur übrigen Welt, die Sommer zeigt */
export function jacarandaBlueht(lat: number, wann = new Date()): boolean { const t = wann.getMonth() + wann.getDate() / 31; return lat < 0 ? t > 9.4 && t < 11.25 : lat < 25 ? t > 1.3 && t < 3.7 : t > 4.4 && t < 6; }
/** Dieselbe Art in Blüte, wenn es die Zeit dafür ist */
export const bluete = (n: number, lat: number) => n === ART.jacaranda && jacarandaBlueht(lat) ? ART.jacblau : n;
const CONIFER = new Set(['fichte', 'tanne', 'laerche', 'kiefer', 'birke', 'latsche', 'schwarzkiefer', 'polylepis', 'araukarie']);
/** Sträucher, die auch über der Baumgrenze wachsen */
const ALPIN = new Set(['alpenrose']);
/** So hoch über der Baumgrenze stehen noch einzelne kleine Fichten */
const KAMPF = 180;
/** Größe eines Nadelbaums oder einer Birke gegenüber dem ausgewachsenen: zur Baumgrenze hin immer kleiner, dort noch 2 bis 3 m, darüber 1,5 m. Alle anderen Arten 1 */
export function baumgroesse(key: string, lat: number, high: number): number {
  if (Math.abs(lat) <= 30 || key === 'polylepis' || key === 'araukarie' || !CONIFER.has(key)) return 1; const d = high - treeLine(lat); return d < -350 ? 1 : d < 0 ? .115 ** ((d + 350) / 350) : .115 - .04 * Math.min(1, d / KAMPF);
}
/** Welche Pflanzen an einem Ort wachsen. style: Nummer aus worldstyle.ts (styleOf). high: Höhe über dem Meer. arid: der Boden ist laut Luftbild trocken.
 *  Regeln obendrauf: keine Bäume über der Baumgrenze (kurz darunter nur noch Nadelbäume, Birken und Latschen), keine Bäume in echter Wüste außer Palmen und Akazien bei Häusern,
 *  dazu für jede Art die Grenzen aus darf() und eigene Mischungen für Hochländer (Anden, Tibet, Äthiopien, Südwesten der USA) */
/** Jahreszeit je Gegend. Ein Ort zeigt nur eine: Wiese, Büsche und Licht der Welt sind heute überall die des Sommers, darum stehen Kirschen und Fächerahorne grün. Kirschblüte gibt es nur, wo hier 'fruehling' steht, und das nur zusammen mit hellem Frühlingsgras in dieser Gegend. Rotes Herbstlaub gibt es gar nicht */
export const JAHRESZEIT: Record<number, 'fruehling'> = {};
/** Bergregenwald der Anden (Machu Picchu): geschlossen bis zum Boden, viele Höhen. Büsche und Baumfarne stehen zwischen den Bäumen, damit am Hang kein nackter Stamm zu sehen ist */
const BERGWALD = 'tropenbaum 4, ficus 1.6, bambus .45, baumfarn 1.6, busch 2.6, eukalyptus .25';
export function floraMix(style: number, o: { lat: number; lon?: number; high: number; arid?: boolean }): FloraMix {
  const b = BASE[style] ?? BASE[11], a = Math.abs(o.lat), line = treeLine(o.lat), near = o.high > line - 350, above = o.high > line, lon = o.lon ?? 0;
  const ort = { lat: o.lat, lon, high: o.high, arid: o.arid || style === 10 }, west = lon < -30, unten = ['banane', 'kaktus', 'hecke', 'schilf', 'farn', 'pestwurz', 'agave', 'feigenkaktus'];
  const ok = ([n]: Share) => { const k = ARTEN[n].key; if (!darf(k, ort)) return false; if (k === 'polylepis') return o.high < line + 900; if (k === 'gruenerle') return o.high > line - 900 && !above; if (k === 'alpenrose') return o.high > line - 900 && o.high < line + 350;
    const zaeh = (k === 'eukalyptus' && west || k === 'pappel' && style === 21) && o.high < line + 300; // in den Anden und in Tibet pflanzt man diese beiden bis an die Baumgrenze
    if (above && !ALPIN.has(k) && !zaeh) return ARTEN[n].art !== 'baum' && !unten.includes(k); if (near && ARTEN[n].art === 'baum' && !CONIFER.has(k) && !zaeh) return false; return k !== 'latsche' || o.high > line - 700; };
  const pick = (s: string) => shares(s).filter(ok).map(([n, w]) => [n === ART.kirsche && JAHRESZEIT[style] !== 'fruehling' ? ART.kirschgruen : bluete(n, o.lat), w] as Share);
  let wood = pick(b.wood), town = pick(b.town), shrubs = pick(b.shrubs), ground = pick(b.ground), trees = [...b.trees] as FloraMix['trees'], dry = b.dry ?? 0, bushes: [number, number] = [70, 8], small: [number, number] = [3, 6];
  // Bergwald in gemäßigten Breiten: je höher, desto mehr Nadelbäume
  if (!above && o.high > 900 && a > 30 && wood.some(([n]) => ARTEN[n].key === 'fichte')) wood = wood.map(([n, w]) => [n, w * (ARTEN[n].key === 'fichte' || ARTEN[n].key === 'laerche' ? 1 + (o.high - 900) / 300 : 1)] as Share);
  // Hochland von Äthiopien, Eritrea und Jemen: Eukalyptus, Wacholder (steht als Zypresse da), Schirmakazien, Feigenkakteen
  const aethiopien = o.lat > 3 && o.lat < 17 && lon > 34 && lon < 46 && o.high > 1700, hawaii = style === 8 && a < 24 && lon < -150;
  // Afrika: am Äquator Regenwald statt Savanne; im Hochland Eukalyptus und Bananen
  if (style === 19 && a < 7 && o.high < 1300 && !o.arid) { wood = pick('tropenbaum 5, banane 2, kokospalme 1, akazie .5'); trees = [480, 10, 70, 22]; dry = .05; ground = pick('farn 3, grasbusch 2'); }
  else if (style === 19 && o.high > 1500) { wood = pick('eukalyptus 3, akazie 2, zypresse 1, banane 1.5'); trees = [160, 6, 45, 18]; dry = .2; }
  if (aethiopien) { wood = pick('eukalyptus 3, akazie 1.5, zypresse 1'); town = pick('eukalyptus 3, zypresse 1, ficus 1, akazie 1'); shrubs = pick('busch 1.5, wuestenbusch 1, feigenkaktus .6, agave .3'); ground = pick('trockengras 2, grasbusch 2'); trees = [160, 5, 40, 16]; dry = .3; }
  else if (style === 10 && west && o.high > 1500) { wood = pick('kiefer 3, zypresse 1'); town = pick('pappel 2, kiefer 2, platane 1'); trees = [60, 1.2, 22, 10]; } // Hochebenen im Südwesten der USA
  else if (style === 10 && a > 27 && a < 30 && lon < -13 && !west) { shrubs = pick('feigenkaktus 2, wuestenbusch 2, agave 1'); town = pick('dattelpalme 4, ficus 1, kiefer .3'); if (o.high > 700) { wood = pick('kiefer 1'); trees = [120, 3, 25, 8]; } } // Kanaren
  else if (style === 10 && a > 27 && o.high > 1300) { wood = pick('zypresse 1'); town = pick('platane 2, pappel 2, zypresse 1'); trees = [0, .2, 14, 5]; } // Atlas und Iran
  // Hawaii: Tropen, oben Eukalyptus und Kiefern, über 2900 m nur noch Lava. Süden Floridas: Palmen und Kiefern
  if (hawaii) { wood = pick(o.high < 1500 ? 'tropenbaum 5, kokospalme 2, banane 1' : 'eukalyptus 2, kiefer 1'); town = pick('kokospalme 3, tropenbaum 3, dattelpalme .5, eukalyptus .5'); shrubs = pick('busch 2, banane .7'); if (o.high > 2900) { wood = []; town = []; trees = [0, 0, 0, 0]; } }
  else if (style === 8 && a < 27.5 && west) { wood = pick('kiefer 2, tropenbaum 2, kokospalme 1, eiche 1'); town = pick('kokospalme 3, tropenbaum 2, ficus 1, dattelpalme 1'); }
  // Südchina, Hongkong und Taiwan: immergrüner Wald, Feigen und Bambus statt Eichen und Birken
  if (style === 12 && a < 25.6 && o.high < 1000) { wood = pick('tropenbaum 4, kiefer 1.5, bambus 1.5, ficus .7'); town = pick('ficus 3, tropenbaum 2, bambus .5, kokospalme .5'); }
  // China südlich des Qinling (Hunan, Guilin, Sichuan): Masson-Kiefer, immergrüne Eichen, Bambus, Ahorn, einige Spießtannen (stehen als Tanne da). Nördlich davon und in Korea: Kiefern, Eichen, Pappeln, erst in der Höhe Birken
  else if (style === 12 && a < 34 && o.high < 2300) { wood = pick('schwarzkiefer 2.5, kiefer 1.5, eiche 2, bambus 2.5, ahorn 1, tropenbaum 1, tanne .5'); town = pick('platane 2.5, ginkgo 1.5, tropenbaum 1.5, bambus .8, schwarzkiefer .7, eiche .7'); }
  else if (style === 12 && a >= 34) { wood = pick('kiefer 3, eiche 2.5, ahorn 1, pappel .8' + (o.high > 800 ? ', birke 1.5, laerche .7' : '')); town = pick('pappel 2, platane 2, ginkgo 2, schwarzkiefer 1, zypresse .5'); }
  // Anden: an der feuchten Ostseite bis 2500 m Bergregenwald (Machu Picchu), nahe am Äquator grün statt gelb
  /* westlich von Ollantaytambo reicht er bis an die Baumgrenze, das Tal davor ist trocken */ if (style === 20 && !o.arid && a < 14) { if (o.high < (o.lat > -13.4 && o.lat < -12.5 && lon > -73.3 && lon < -72.4 ? 3400 : 2500)) { wood = pick(BERGWALD); shrubs = pick('busch 3, baumfarn 1.5'); ground = pick('farn 3, grasbusch 2'); trees = [620, 60, 55, 18]; bushes = [160, 90]; dry = .03; } else if (a < 9) { ground = pick('grasbusch 3, trockengras 1.5, blume .5'); trees = [120, 4, 35, 14]; dry = .12; } }
  // Hochland von Tibet, Ladakh und die trockene Nordseite des Himalaya: kahl, nur gepflanzte Pappeln in den Tälern
  if (style === 21 && o.high > 2700 && o.lat > 28.6 + Math.max(0, 83 - lon) * .55 && (o.high > 3400 || lon < 83)) { wood = pick('pappel 1'); town = pick('pappel 1'); shrubs = pick('wuestenbusch 2, busch .6'); ground = pick('trockengras 3, grasbusch 1'); trees = [12, .1, 16, 6]; dry = .5; }
  // Lateinamerika: im Hochland Eukalyptus und Kiefern, südlich der Tropen Platanen und Pappeln
  if (style === 13 && o.high > 1200 && !(a < 14 && !o.arid && o.high < 2500)) { wood = pick('eukalyptus 3, polylepis 2, kiefer 1.5, tropenbaum 1.5, zypresse .7'); trees = [220, 6, 50, 18]; }
  else if (style === 13 && a < 24 && o.high > 1200) { wood = pick(BERGWALD); shrubs = pick('busch 3, baumfarn 1.5, banane .3'); ground = pick('farn 3, grasbusch 2'); trees = [620, 60, 55, 20]; bushes = [160, 90]; }
  else if (style === 13 && a < 24) { wood = pick('tropenbaum 5, kokospalme 2, banane 1.5, ficus 1, eukalyptus .4'); town = pick('tropenbaum 2.5, ficus 2, kokospalme 2, dattelpalme .7, banane .7'); }
  else if (style === 13 && a > 24) { wood = pick('eukalyptus 2.5, pappel 2, kiefer 1.5, tropenbaum 1'); town = pick('tipa 2.5, jacaranda 2.5, platane 2.5, ficus 1, dattelpalme 1, eukalyptus .6'); trees = [200, 5, 55, 22]; }
  // Hochland im Süden Brasiliens: Araukarien ragen über den Wald. Süden Chiles: Araukarien der Anden, dazwischen Südbuchen (stehen als Buche da)
  if (o.lat < -22.3 && o.lat > -30 && lon > -54 && lon < -48.6 && o.high > 500 && o.high < 1900) { wood = pick('araukarie 3, tropenbaum 2, ficus 2, eukalyptus .8'); town = pick('tipa 2, jacaranda 2, araukarie 1.2, dattelpalme .7'); trees = [260, 8, 55, 22]; ground = pick('grasbusch 3, farn 2'); }
  if (o.lat < -37 && o.lat > -40.2 && lon > -73.4 && lon < -70.4 && o.high > 700 && !above) { wood = pick('araukarie 3, buche 2'); trees = [260, 6, 45, 16]; }
  // Mexiko im Hochland, Lissabon und Andalusien, Pretoria und das Hochland im Süden Afrikas, Sydney und Brisbane: Jacarandas an Straßen und auf Plätzen
  if (style === 13 && o.lat > 14 && o.high > 1200) town = pick('jacaranda 3, ficus 2, eukalyptus 1, dattelpalme .5');
  if (style === 1 && lon < -3 && lon > -9.8 && o.lat < 39.2) town = [...town, ...pick(o.lat > 38.5 && lon < -8.9 ? 'jacaranda 2.5' : 'jacaranda 1')];
  if (style === 19 && o.lat < -14 && o.high > 900) town = pick('jacaranda ' + (o.lat < -24.5 && lon > 27 ? 5 : 2) + ', eukalyptus 1.5, akazie 1');
  // Australien: Eukalyptuswald. Neuseeland: Südbuchen (stehen als Buche da) und gepflanzte Kiefern, keine Fichten und Eichen
  if (style === 8 && o.lat < -10 && lon > 110 && lon < 155 && !o.arid) { wood = pick('eukalyptus 6, akazie .5'); town = pick('eukalyptus 2.5, platane 2, ficus 1.5' + (o.lat < -26 && o.lat > -34.6 && lon > 150 ? ', jacaranda 1.5' : '')); shrubs = pick('busch 2, wuestenbusch .5'); trees = [260, 7, 55, 22]; dry = .15; }
  if (style === 8 && o.lat < -33 && lon > 165) { wood = pick('buche 4, kiefer 1.2'); town = pick('platane 2, eiche 1.5, linde 1'); }
  // Trockener Boden außerhalb der Wüstengegenden: lichter, vergilbt, dazu Akazie und Eukalyptus
  if (o.arid && style !== 10) { wood = [...wood.map(([n, w]) => [n, w * .5] as Share), ...pick('akazie 2, eukalyptus 1.5')]; trees = [trees[0] * .2, trees[1] * .3, trees[2] * .6, trees[3] * .6]; dry = Math.max(dry, .6); shrubs = [...shrubs, ...pick('wuestenbusch 3, kaktus .7, feigenkaktus .4')]; ground = pick('trockengras 3, grasbusch .5'); bushes = [25, 12]; small = [1.5, 3]; }
  // Hochland der Anden ab 3600 m: niedrige, graugrüne Tola-Sträucher (stehen als Wüstenbusch da), keine sattgrünen Büsche
  if (style === 20 && o.high > 3600) shrubs = pick('wuestenbusch 1');
  // Städte im Hochland der Anden: kaum Bäume an der Straße und nie Nadelbäume. Auf den Plätzen Palmen und Queñua, ganz oben nur noch Queñua
  if (style === 20 && o.high > 2500) { town = pick(o.high < 3100 ? 'dattelpalme 2.5, polylepis 1, jacaranda 1.5, araukarie .7, eukalyptus .4' : o.high < 3450 ? 'polylepis 2.5, araukarie .7, dattelpalme .6, eukalyptus .4' : 'polylepis 3, eukalyptus .3'); trees = [trees[0], trees[1], trees[2], Math.min(trees[3], 2)]; }
  // Kapland: Fynbos aus feinlaubigen Sträuchern und Kapried, Bäume nur gepflanzt in der Stadt und vereinzelt am Hang
  const kap = o.lat < -32 && o.lat > -35 && lon > 17.8 && lon < 20.5; if (kap) { shrubs = pick('fynbos 6, wuestenbusch .4'); ground = pick('restio 4, grasbusch .7, trockengras .4'); wood = pick('pinie 2, eukalyptus 1, busch 2'); town = pick('pinie 2, eukalyptus 2, zypresse .5, olive .5'); trees = [90, .8, 45, 18]; bushes = [240, 230]; small = [6, 12]; dry = .1; }
  if (style === 10 && !aethiopien) { bushes = [0, 9]; small = [0, 1.2]; }
  if (near && !above) { const k = Math.max(.15, (line - o.high) / 350); trees = [trees[0] * k, trees[1] * k, trees[2] * k, trees[3] * k]; }
  if (above) { const p = wood.filter(([n]) => ARTEN[n].key === 'polylepis'); wood = p; town = town.filter(([n]) => ARTEN[n].art === 'baum'); trees = p.length ? [14, .4, 5, 2] : town.length ? [0, 0, 8, 0] : [0, 0, 0, 0]; bushes = o.high < line + (style === 20 ? 700 : 250) ? [0, a > 30 ? 220 : 30] : [0, 0]; small = o.high < line + 900 ? [0, 5] : [0, 0];
    // Kampfzone in gemäßigten Breiten: einzelne Fichten von 1,5 bis 3 m, nach oben immer weniger. Darüber nur noch Zwergsträucher in Flecken (der Bauplatz stutzt sie auf 0,4 bis 0,8 m)
    if (a > 30) { shrubs = shrubs.filter(([n]) => ARTEN[n].key === 'busch' || ARTEN[n].key === 'alpenrose'); const k = 1 - (o.high - line) / KAMPF; if (k > 0 && b.wood.includes('fichte') && !p.length && !(style === 21 && dry >= .5)) { wood = shares('fichte 1'); trees = [90 * k, 26 * k, 0, 6 * k]; } } }
  // Dicht an der Baumgrenze passt manchmal keine Art der Gegend mehr: im Norden stehen dort noch Kiefern und Birken, in den Tropen nur Büsche
  if (!wood.length && trees[0]) { if (a > 30) wood = pick('kiefer 2, birke 1'); else trees = town.length ? [0, 0, trees[2], 0] : [0, 0, 0, 0]; }
  // Schilf braucht ruhiges Wasser. Im Gebirge sind Ufer meist Kies und Fels an reißenden Bächen, dort steht es nirgends
  const trocken = style === 10 || !!o.arid, brook = pick(style === 20 && o.high > 3600 ? 'grasbusch 2, wuestenbusch .4' : a > 35 ? BACH : trocken || o.high > 2600 ? 'busch 1, grasbusch 1' : 'busch 2, farn 2, grasbusch 1.5'), wild = style === 4 || style === 21 || /* Bergseen in Norwegen liegen in blankem Fels */ style === 6 && o.high > 120 || /* am Titicacasee steht Totora-Schilf, an den reißenden Flüssen tiefer in den Tälern keines */ style === 20 && (o.high > 3900 || o.high < 3600) || a > 35 && o.high > 650;
  // Ichu-Gras steht im Hochland der Anden, so weit man sieht, erst ab 4950 m wird es kahl. Trockene Steppen anderswo sind lichter bewachsen
  const tufts = kap ? 2.5 : style === 20 && o.high > 2900 && o.high < 4950 ? 5 : style === 21 && dry >= .5 ? 1.2 : o.arid && style !== 10 && o.high < 4950 ? 1 : 0;
  const tuft = kap ? ART.restio : style === 20 && o.high > 2500 ? ART.ichu : ART.trockengras; if (style === 20 && o.high > 2500) ground = ground.map(([n, w]) => [n === ART.trockengras ? tuft : n, w] as Share);
  return { wood, town, shrubs, ground, shore: wild ? brook : pick(b.shore ?? SHORE), brook, trees, bushes, small, tufts, tuft, dry, line };
}

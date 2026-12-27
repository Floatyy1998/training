// 3D-Welt: baut je Kachel Gelände, Bodenbild, Häuser und Bäume aus freien Karten- und Höhendaten. Eigener Faden, damit die Steuerung der Geräte nicht stockt
import { VectorTile, type VectorTileFeature, type VectorTileLayer } from '@mapbox/vector-tile';
import earcut from 'earcut';
import { PbfReader } from 'pbf';
import { satellite } from './imagery';
import { conform, finder, type Finder, type Frame, type Path } from './worldgeo';
import { DRY, STYLES, desert, styleOf } from './worldstyle';
import type { WaterKind } from './worldwater';
import { BRIGHT, MEAN, paintOf, roads, rulesOf, specOf, waysOf, type RoadsOut } from './worldroads';
import type { Tier } from './worldtier';
import { composeAll, plan, tone, type Kit as AirKit, type Tone } from './aerial';
import { builder, SCALE, type Builder, type Flat, type Kit } from './worldmesh';
export type { Flat } from './worldmesh';

export type Job = { type: 'tile'; id: number; kind: 'near' | 'far'; z: number; x: number; y: number; n: number; tex: number; treeCell: number; treeMax: number; houseMax: number; /** Über 0: An der Strecke wächst Gras. Dann kommt die Auskunft dafür mit (cover) und Büsche am Rand */ grass: number; /** Ab dieser Höhe über dem Meer wächst kurzes Almgras, ab der zweiten nur noch Tundra */ alm: number; tundra: number; /** Bis zu diesem Abstand von der Strecke kommen Bäume einzeln zurück, als Modelle. 0 für keine */ hero: number; /** Grafikstufe 0 bis 3: wie viele Fenster echte Tiefe bekommen und wie lang Kaimauern werden dürfen */ tier: number };
export type Init = { type: 'init'; frame: Frame; path: Path; half: number };
/** Die Kachel wurde verworfen: Luftbilder dafür nicht weiter laden */
export type Drop = { type: 'drop'; id: number };
/** Scharfe Luftbilder entlang der Strecke, nachgeliefert zur Kachel mit dieser Nummer. Je Stück das Bild (zum Rand des Streifens hin durchsichtig) und seine Lage in der Kachel von 0 bis 1. used: Dienste für die Quellenangabe (credits in aerial.ts) */
/** Berichtigte Maske einer Kachel: Uferabstand mit den Nachbarn */
export type Mask = { mask: number; hole: ImageBitmap };
export type Sharp = { sharp: number; list: { tex: ImageBitmap; u0: number; v0: number; span: number }[]; used: string[]; /** Boden neben der Strecke laut scharfem Bild, wie edge der Kachel: Nummer, Rot, Grün, Blau. Damit passt der Randstreifen zum scharfen Boden */ edge: Float32Array };
export type Done = { id: number; ok: true; n: number; pos: Float32Array; norm: Float32Array; tex: ImageBitmap | null; hole: ImageBitmap | null; houses: Flat | null; roofs: Flat | null; /** Putzwände aus der Nähe, Rahmen und Läden, Glas, flache Dächer, Ziegelwände, danach die Fotofassaden hoher Häuser, zuletzt Metall */ parts: (Flat | null)[]; /** Ebene Wasserflächen: x, z, Höhe, ungefährer Radius. Radius negativ: Wasser direkt an der Strecke, dessen Höhe gilt für die Spiegelung zuerst */ pools: Float32Array; /** Wie tief die Wasserfläche je Ecke des Geländes unter dem Boden liegt. Nur wenn die Kachel Wasser hat */ drop: Float32Array | null; /** Wasser, Brücken und Belag je Punkt der Strecke in dieser Kachel, je Punkt BANK Werte: Nummer, Merkmale (1 Wasser unter der Mitte, 2 Brücke laut Karte, 8 Wasser auch links und rechts, 16 hier beginnt Wasser, 32 hier endet es), Höhe des Wassers, Höhe des Bodens laut Höhendaten, Abstand zum Wasser links und rechts der Fahrbahn (99: keins), Belag (0 Asphalt mit Linien, 1 Asphalt, 2 Steinplatten, 3 Kies, 4 Erde, 5 Holzbohlen), wie städtisch von 0 bis 1, dann wo das Wasser beginnt und wo es endet, je für Mitte, linken und rechten Rand, in Metern ab diesem Punkt */ banks: Float32Array; trees: [Float32Array, Float32Array]; /** Büsche am Straßenrand: x, y, z, Größe, Drehung, Helligkeit */ bushes: Float32Array; /** Auskunft für die Wiese, 512 mal 512 Felder über die Kachel: Rot, Grün, Blau des Bodenbilds, dann oben vier Bit, wie viel Gras wachsen darf, unten vier Bit die Sorte (0 Wiese, 1 Alm, 2 Rasen, 3 Steppe, 4 Tundra, 5 Schilf, 6 Reis). Nur an der Strecke */ cover: Uint8Array | null; /** Bäume nah an der Strecke: x, y, z, Größe, Drehung, Helligkeit, Art (0 Nadelbaum, 1 Laubbaum, 2 Palme) */ hero: Float32Array; /** Boden neben der Strecke je Punkt: Nummer, Rot, Grün, Blau */ edge: Float32Array; /** Bekannte Bauwerke aus Stein, etwa Pyramiden */ marks: Flat | null; /** Wo Häuser stehen und wie hoch sie sind: 512 mal 512 Felder über die Kachel, Höhe in Metern über dem Boden (höchstens 255). Damit die Kamera nicht in einem Haus landet. Nur an der Strecke */ block: Uint8Array | null; /** Scharfe Luftbilder für diese Kachel sind unterwegs und kommen als eigene Nachricht (Sharp) */ sharp: boolean; /** Straßennetz der Umgebung als fertige Flächen (worldroads.ts), dazu die Stellen der Strecke, an denen eine Straße anschließt */ net: RoadsOut | null; /** Art des Wassers in dieser Kachel, null ohne Wasserfläche. Der Abstand zum Ufer steht dann im roten Kanal von hole: Wurzel(Meter / 200) mal 255, an Land 0 */ water: WaterKind | null; /** Trockene, heiße Gegend: Häuser mit flachem Dach und kleinen Fenstern */ arid: boolean; /** Bauweise der Gegend, Nummer in STYLES */ style: number } | { id: number; ok: false };

const RAD = Math.PI / 180;
let F: Frame, P: Path, find: Finder, HALF = 3.5, pmx: Float64Array, pmy: Float64Array, pll: Float64Array;
const AIR: AirKit = { make: (w, h) => new OffscreenCanvas(w, h) }, live = new Map<number, AbortController>(), FILTER = 'saturate(1.1) brightness(1.02)';
/** Trocken laut Satellitenbild: rötlich-gelb, kaum Grün. Dort zeigt der Satellit Sand und Fels zu grell und zu gelb, der Boden wird deshalb blasser gezeichnet */
const dryPic = (d: Uint8ClampedArray, lat: number) => { let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; } return Math.abs(lat) < 42 && r > b * 1.3 && r > g * 1.04; };
/** Satellitenbild einer trockenen Gegend: blasser, und gelbgrünes Land Richtung Sand gezogen. Sonst hält der Boden Wüste für Wiese. Wirklich Grünes (Felder, Oasen) bleibt grün */
const dryDraw = (sat: ImageBitmap) => { const c = new OffscreenCanvas(sat.width, sat.height), q = c.getContext('2d', { willReadFrequently: true })!; q.drawImage(sat, 0, 0); const im = q.getImageData(0, 0, sat.width, sat.height), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const l = .213 * d[i] + .715 * d[i + 1] + .072 * d[i + 2], r = (l + (d[i] - l) * .72) * .93, b = (l + (d[i + 2] - l) * .72) * .93; let g = (l + (d[i + 1] - l) * .72) * .93; const k = Math.max(0, Math.min(1, (r * 1.03 - g) / 12)); if (g > r * .925) g += (r * .925 - g) * k; d[i] = r; d[i + 1] = g; d[i + 2] = b; }
  q.putImageData(im, 0, 0); return c; };
const latOf = (my: number) => Math.atan(Math.sinh(Math.PI * (1 - 2 * my))) / RAD, lx = (mx: number) => (mx * 360 - 180 - F.lon0) * F.kx, lz = (my: number) => -(latOf(my) - F.lat0) * F.kz;
const rnd0 = (n: number) => { const v = Math.sin(n * 12.9898) * 43758.5453; return v - Math.floor(v); };
const lin = (c: number) => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, rgb = (hex: string): [number, number, number] => [1, 3, 5].map(i => lin(parseInt(hex.slice(i, i + 2), 16) / 255)) as [number, number, number];
const rng = (seed: number) => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// Geladenes merken, aber nicht unbegrenzt
function cache<T>(max: number, load: (k: string) => Promise<T>) { const m = new Map<string, Promise<T>>(); return (k: string) => { let p = m.get(k); if (p) { m.delete(k); m.set(k, p); return p; } p = load(k); m.set(k, p); p.catch(() => m.delete(k)); if (m.size > max) m.delete(m.keys().next().value!); return p; }; }
const get = async (url: string) => { const r = await fetch(url); if (r.status === 404 || r.status === 204) return null; if (!r.ok) throw new Error(url + ' ' + r.status); return r; };
let source: Promise<string> | null = null;
const template = () => source ??= fetch('https://tiles.openfreemap.org/planet').then(r => r.json()).then(j => j.tiles[0] as string).catch(e => { source = null; throw e; });
const vector = cache(30, async k => { const r = await get((await template()).replace('{z}/{x}/{y}', k)); if (!r) return null; const b = await r.arrayBuffer(); return b.byteLength ? new VectorTile(new PbfReader(b)) : null; });
const photo = cache(16, async k => { const [z, x, y] = k.split('/').map(Number), r = await get(satellite(z, x, y)); return r ? createImageBitmap(await r.blob()) : null; });
const dem = cache(48, async k => {
  const r = await get(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${k}.png`); if (!r) return null;
  const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!; c.drawImage(b, 0, 0); b.close();
  const d = c.getImageData(0, 0, 256, 256).data, out = new Float32Array(65536); for (let i = 0; i < 65536; i++) out[i] = Math.max(-1, d[i * 4] * 256 + d[i * 4 + 1] + d[i * 4 + 2] / 256 - 32768); return out;
});
/** Höhen für einen Ausschnitt laden. Liest danach ohne Warten, auch über Kachelgrenzen hinweg */
async function sampler(z: number, mx0: number, my0: number, mx1: number, my1: number) {
  const M = 2 ** z, pad = 1 / (M * 256), x0 = Math.floor((mx0 - pad) * M), x1 = Math.floor((mx1 + pad) * M), y0 = Math.floor((my0 - pad) * M), y1 = Math.floor((my1 + pad) * M), W = x1 - x0 + 1, tiles: (Float32Array | null)[] = [], jobs: Promise<void>[] = [];
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const i = (y - y0) * W + (x - x0); jobs.push(y < 0 || y >= M ? Promise.resolve() : dem(`${z}/${(x % M + M) % M}/${y}`).then(t => { tiles[i] = t; })); }
  await Promise.all(jobs);
  const e = (ax: number, ay: number) => { const tx = Math.floor(ax / 256), ty = Math.floor(ay / 256), t = tx < x0 || tx > x1 || ty < y0 || ty > y1 ? null : tiles[(ty - y0) * W + (tx - x0)]; return t ? t[(ay - ty * 256) * 256 + (ax - tx * 256)] : 0; };
  return (mx: number, my: number) => { const fx = mx * M * 256 - .5, fy = my * M * 256 - .5, ix = Math.floor(fx), iy = Math.floor(fy), u = fx - ix, v = fy - iy; return (e(ix, iy) * (1 - u) + e(ix + 1, iy) * u) * (1 - v) + (e(ix, iy + 1) * (1 - u) + e(ix + 1, iy + 1) * u) * v; };
}

/** Art eines Wegs aus der Karte: 0 Straße, 1 Pfad befestigt, 2 Pfad unbefestigt, 3 Feldweg befestigt, 4 Feldweg unbefestigt, 5 Fußweg und Fußgängerzone, 6 Radweg. -1: zählt nicht, etwa Gleise */
function wayCode(cl: string, sub: string, surface: string) {
  if (/^(motorway|trunk|primary|secondary|tertiary|minor|service|busway|raceway)$/.test(cl)) return 0;
  if (cl === 'track') return surface === 'paved' ? 3 : 4;
  if (cl !== 'path') return -1;
  if (/pedestrian|footway|steps|platform|corridor/.test(sub)) return surface === 'unpaved' ? 2 : 5;
  if (sub === 'cycleway') return surface === 'unpaved' ? 2 : 6;
  return surface === 'paved' ? 1 : 2;
}

/** Abstand jedes Felds zum nächsten Feld mit seed, als Quadrat und in Feldern. n mal n Felder */
function spread(seed: Uint8Array, n: number): Float32Array {
  const INF = 1e12, f = new Float64Array(n), d = new Float64Array(n), v = new Int32Array(n), zz = new Float64Array(n + 1), out = new Float32Array(n * n);
  const line = () => { let k = 0; v[0] = 0; zz[0] = -Infinity; zz[1] = Infinity; for (let q = 1; q < n; q++) { let s = 0; for (;;) { const p = v[k]; s = (f[q] + q * q - f[p] - p * p) / (2 * q - 2 * p); if (s <= zz[k]) k--; else break; } k++; v[k] = q; zz[k] = s; zz[k + 1] = Infinity; } k = 0; for (let q = 0; q < n; q++) { while (zz[k + 1] < q) k++; const p = v[k]; d[q] = (q - p) * (q - p) + f[p]; } };
  for (let a = 0; a < n; a++) { for (let b = 0; b < n; b++) f[b] = seed[b * n + a] ? 0 : INF; line(); for (let b = 0; b < n; b++) out[b * n + a] = d[b]; }
  for (let b = 0; b < n; b++) { for (let a = 0; a < n; a++) f[a] = out[b * n + a]; line(); for (let a = 0; a < n; a++) out[b * n + a] = d[a]; }
  return out;
}

type Ring = [number, number][];
const area = (r: Ring) => { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; } return a / 2; };
/** Flächen einer Kachel: Außenring und Löcher, ohne den doppelten Schlusspunkt */
function polygons(f: VectorTileFeature) {
  const out: { outer: Ring; holes: Ring[] }[] = []; let sign = 0, cur: { outer: Ring; holes: Ring[] } | null = null;
  for (const g of f.loadGeometry()) { const r = g.slice(0, -1).map(p => [p.x, p.y] as [number, number]); if (r.length < 3) continue; const a = area(r); if (!a) continue; sign ||= Math.sign(a); if (Math.sign(a) === sign) out.push(cur = { outer: r, holes: [] }); else cur?.holes.push(r); }
  return out;
}

/** Bauwerke, die jeder kennt und die aus dem Grundriss allein falsch würden. base und high in Metern, cap: Anteil der Spitze mit glatter Verkleidung */
/** Gräberfelder und Ruinen: was die Karte dort als Gebäude führt, ist aus Stein und hat keine Fenster */
const ZONES = [{ lat0: 29.9665, lat1: 29.9835, lon0: 31.1235, lon1: 31.1386 }];
const MARKS = [{ lat: 29.97917, lon: 31.13417, base: 230.3, high: 138.5, cap: 0 }, { lat: 29.97611, lon: 31.13083, base: 215.3, high: 136.4, cap: .2 }, { lat: 29.9725, lon: 31.12833, base: 103.4, high: 61, cap: 0 }];
const GLASS = ['#8fa1b5', '#7d8fa6', '#a3b1c2', '#96a3ad'].map(rgb), TOPS = ['#5a606a', '#6a6f78'].map(rgb), DOORS = ['#5a3a28', '#3b2c24', '#2f3f58', '#6e2f2a', '#4a4f57'].map(rgb), BRICK = rgb('#8c5646'), BRICKS = ['#8c5646', '#9a5f4a', '#7d4a3c', '#a56a52', '#6f4538', '#b39274'].map(rgb), WOOD = ['#5a4030', '#6b4a36', '#4a3628', '#7a5a40'].map(rgb), STONE = rgb('#e6e0d2'), SY = STYLES.map(q => ({ ...q, wallsL: q.walls.map(rgb), roofsL: q.roofs.map(rgb), shuttersL: q.shutters.map(rgb), framesL: q.frames.map(rgb) }));
/** Fassaden hoher Häuser als Foto: Breite und Höhe eines Bildes in Metern und Fensterachsen je Bild. mid: passt auch an Häuser mittlerer Höhe */
const FACADE: { tw: number; th: number; bays: number; mid?: boolean }[] = [{ tw: 24, th: 36, bays: 16 }, { tw: 21, th: 28.8, bays: 14 }, { tw: 19.2, th: 19.8, bays: 6, mid: true }, { tw: 20.4, th: 21, bays: 6, mid: true }, { tw: 19.8, th: 19.8, bays: 6, mid: true }, { tw: 25.6, th: 42, bays: 16 }, { tw: 24, th: 30.4, bays: 16 }, { tw: 27.2, th: 36, bays: 8, mid: true }];
const MID = FACADE.flatMap((f, i) => f.mid ? [i] : []), GLASSY = [0, 1, 5, 6, 0, 1], SILL = rgb('#d6d2c8'), SHORE = '#66714f';
async function near(j: Job): Promise<[Done, Transferable[], (() => Promise<void>)?]> {
  const { z, x, y, n, tex: S } = j, N = 2 ** z, lat = latOf((y + .5) / N), size = 40075016 * Math.cos(lat * RAD) / N, r0 = HALF + 2.5 + 1.45 * size / n, r1 = r0 + 45, mpp = size / S;
  const [H, vt, sat] = await Promise.all([sampler(z - 1, (x - 1 / n) / N, (y - 1 / n) / N, (x + 1 + 1 / n) / N, (y + 1 + 1 / n) / N), vector(`${z}/${x}/${y}`).catch(() => null), photo(`${z}/${x}/${y}`).catch(() => null)]);

  // Bodenbild: echte Farben aus dem Satellitenbild in der Zoomstufe der Kachel, mit demselben leichten Farbzuschlag wie die fernen Kacheln, darüber Wald, Wasser und Straßen aus der Karte
  const c = new OffscreenCanvas(S, S), g = c.getContext('2d')!, small = new OffscreenCanvas(64, 64).getContext('2d', { willReadFrequently: true })!;
  let baseTone: Tone | null = null;
  if (sat) { small.imageSmoothingQuality = 'high'; small.drawImage(sat, 0, 0, sat.width, sat.height, 0, 0, 64, 64); g.imageSmoothingQuality = 'high'; const dry = dryPic(small.getImageData(0, 0, 64, 64).data, lat) || desert(lat, (x + .5) / N * 360 - 180); if (!dry && 'filter' in g) g.filter = FILTER; g.drawImage(dry ? dryDraw(sat) : sat, .5, .5, sat.width - 1, sat.height - 1, 0, 0, S, S); if ('filter' in g) g.filter = 'none'; baseTone = tone(AIR, c, 0, 0, S, S); }
  else { const top = Math.max(600, 4000 - 35 * Math.abs(lat)), h = H((x + .5) / N, (y + .5) / N); small.fillStyle = g.fillStyle = h > top + 600 ? '#e9edf1' : h > top ? '#8d8c86' : '#789a5c'; g.fillRect(0, 0, S, S); small.fillRect(0, 0, 64, 64); }
  const base = small.getImageData(0, 0, 64, 64).data;
  // Trocken und rötlich laut Satellitenbild? Danach und nach der Lage richtet sich die Bauweise
  let sr = 0, sg = 0, sb = 0; for (let i = 0; i < base.length; i += 4) { sr += base[i]; sg += base[i + 1]; sb += base[i + 2]; }
  const lonT = (x + .5) / N * 360 - 180, dryLand = Math.abs(lat) < 42 && sr > sb * 1.3 && sr > sg * 1.04, st = styleOf(lat, lonT, H((x + .5) / N, (y + .5) / N), dryLand), ST = SY[st], arid = st === DRY, [gr, gg, gb] = [1, 3, 5].map(i => parseInt(ST.ground.slice(i, i + 2), 16));
  // Häuser einzeln: die Karte liefert sie in Sammelpaketen je Höhe. Dazu, wie dicht hier gebaut ist, in einem Raster von 16 mal 16 Feldern
  type House = { outer: Ring; holes: Ring[]; e: number; h: number; known: boolean; tint: string; u: number; v: number; near: number; com: boolean; city: number };
  const all: House[] = [], DG = 16, built = new Float32Array(DG * DG);
  { const l = vt?.layers.building; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i), p = f.properties; if (f.type !== 3 || p.hide_3d) continue; const e = l.extent, rh = Number(p.render_height) || 0, tint = /^#[0-9a-f]{6}$/i.test(String(p.colour)) ? String(p.colour) : '';
    for (const poly of polygons(f)) { let u = 0, v = 0; for (const q of poly.outer) { u += q[0]; v += q[1]; } u /= poly.outer.length * e; v /= poly.outer.length * e; if (u < 0 || u >= 1 || v < 0 || v >= 1) continue; built[Math.floor(v * DG) * DG + Math.floor(u * DG)] += Math.abs(area(poly.outer)) / e ** 2 * DG * DG; all.push({ outer: poly.outer, holes: poly.holes, e, h: Math.max(3, rh || 7), known: rh > 0 && Math.abs(rh - 5) > .05, tint, u, v, near: 0, com: false, city: 0 }); } } }
  /** Wie städtisch ist es hier? 0 Dorf und Land, 1 dichte Stadt */
  const cityAt = (u: number, v: number) => { const a = Math.floor(u * DG), b = Math.floor(v * DG); let sum = 0, cnt = 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { const a2 = a + p, b2 = b + q; if (a2 < 0 || b2 < 0 || a2 >= DG || b2 >= DG) continue; sum += built[b2 * DG + a2]; cnt++; } return Math.max(0, Math.min(1, (sum / Math.max(1, cnt) - .13) / .2)); };
  for (const hh of all) hh.city = cityAt(hh.u, hh.v);
  /** Dasselbe weich von Feld zu Feld. Daraus: wie tief das Wasser unter dem Ufer liegt, an Kaimauern in der Stadt gut einen Meter, am Seeufer eine Handbreit */
  const cityCell = new Float32Array(DG * DG); for (let i = 0; i < DG * DG; i++) cityCell[i] = cityAt((i % DG + .5) / DG, (Math.floor(i / DG) + .5) / DG);
  const cityS = (u: number, v: number) => { const fx = Math.max(0, Math.min(DG - 1, u * DG - .5)), fy = Math.max(0, Math.min(DG - 1, v * DG - .5)), a = Math.min(DG - 2, Math.floor(fx)), b = Math.min(DG - 2, Math.floor(fy)), q = fx - a, t = fy - b, i = b * DG + a; return (cityCell[i] * (1 - q) + cityCell[i + 1] * q) * (1 - t) + (cityCell[i + DG] * (1 - q) + cityCell[i + DG + 1] * q) * t; };
  const dropAt = (u: number, v: number) => { const k = Math.max(0, Math.min(1, (cityS(u, v) - .12) / .3)); return .35 + .7 * k * k * (3 - 2 * k); };
  // Klassen für Bäume und Gras: rot Wald, grün Wiese und Park, gelb Acker, blau bebaut, schwarz nichts. Wasser extra, dort wird das Gelände geglättet
  const cls = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!, wet = new OffscreenCanvas(128, 128).getContext('2d', { willReadFrequently: true })!; cls.fillStyle = '#808080'; cls.fillRect(0, 0, 256, 256); wet.fillStyle = '#000'; wet.fillRect(0, 0, 128, 128);
  const layer = (name: string, each: (f: VectorTileFeature, p: Record<string, unknown>, l: VectorTileLayer) => void) => { const l = vt?.layers[name]; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i); each(f, f.properties, l); } };
  const trace = (q: OffscreenCanvasRenderingContext2D, f: VectorTileFeature, k: number) => { q.beginPath(); for (const r of f.loadGeometry()) { r.forEach((p, i) => i ? q.lineTo(p.x * k, p.y * k) : q.moveTo(p.x * k, p.y * k)); if (f.type === 3) q.closePath(); } };
  const fill = (f: VectorTileFeature, l: VectorTileLayer, color: string | null, mark: string | null) => { if (f.type !== 3) return; if (color) { trace(g, f, S / l.extent); g.fillStyle = color; g.fill('evenodd'); } if (mark) { trace(cls, f, 256 / l.extent); cls.fillStyle = mark; cls.fill('evenodd'); } };
  // In trockenen Gegenden sind Wohngebiete, Friedhöfe und Gräberfelder nicht grün: dort bleibt die Farbe des Satellitenbilds
  const bare = arid || dryLand || desert(lat, lonT);
  layer('landuse', (f, p, l) => { const k = String(p.class); fill(f, l, /residential|suburb|neighbourhood|quarter/.test(k) ? bare ? null : 'rgba(138,164,104,.5)' : /commercial|retail|industrial|railway|garages/.test(k) ? 'rgba(168,168,172,.55)' : null, /commercial|retail|industrial/.test(k) ? '#ff00ff' : /residential|suburb|neighbourhood|quarter/.test(k) ? '#0000ff' : null); });
  // In der Stadt ist der Boden zwischen den Häusern befestigt: je dichter gebaut, desto mehr. Parks und Friedhöfe bleiben grün
  { const dc = new OffscreenCanvas(DG, DG), dg = dc.getContext('2d')!, im = dg.createImageData(DG, DG); for (let i = 0; i < DG * DG; i++) { const k = cityAt((i % DG + .5) / DG, (Math.floor(i / DG) + .5) / DG); im.data[i * 4] = gr; im.data[i * 4 + 1] = gg; im.data[i * 4 + 2] = gb; im.data[i * 4 + 3] = Math.round(238 * Math.min(1, k * 1.6) * ST.paved); } dg.putImageData(im, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(dc, 0, 0, S, S); }
  if (!bare) layer('landuse', (f, p, l) => { if (/cemetery|pitch|playground|stadium|track/.test(String(p.class))) fill(f, l, 'rgba(104,156,78,.4)', null); });
  layer('landcover', (f, p, l) => { const k = String(p.class); fill(f, l, bare && k === 'rock' ? null : ({ wood: 'rgba(44,86,48,.66)', grass: 'rgba(98,150,72,.5)', farmland: 'rgba(150,172,92,.3)', sand: 'rgba(214,198,152,.6)', rock: 'rgba(132,130,124,.5)', ice: 'rgba(240,244,248,.85)', wetland: 'rgba(96,130,112,.4)' } as Record<string, string>)[k] ?? null, ({ wood: '#ff0000', grass: '#00ff00', farmland: '#ffff00', sand: '#000000', rock: '#000000', ice: '#000000', wetland: '#000040' } as Record<string, string>)[k] ?? null); });
  layer('water', (f, _p, l) => { fill(f, l, SHORE, '#000000'); if (f.type === 3) { trace(wet, f, 128 / l.extent); wet.fillStyle = '#fff'; wet.fill('nonzero'); } });
  g.lineCap = g.lineJoin = 'round';
  // Rund um Häuser ist der Boden befestigt: in der Stadt Pflaster bis zum Nachbarhaus, im Dorf ein schmaler Streifen
  for (const hh of all) { const k = hh.city * ST.paved, q = S / hh.e; g.beginPath(); hh.outer.forEach((pt, i) => i ? g.lineTo(pt[0] * q, pt[1] * q) : g.moveTo(pt[0] * q, pt[1] * q)); g.closePath(); g.strokeStyle = `rgba(${gr},${gg},${gb},${(.4 + .55 * k).toFixed(2)})`; g.lineWidth = (5 + 15 * k) / mpp; g.stroke(); g.fillStyle = '#8b8984'; g.fill(); }
  /** Bäche und Gräben als Linie: nicht im Tunnel, und in dichter Stadt nur Flüsse und Kanäle, alles andere ist dort verrohrt */
  const stream = (f: VectorTileFeature, p: Record<string, unknown>, l: VectorTileLayer) => { if (f.type !== 2 || p.brunnel === 'tunnel') return false; if (p.class === 'river' || p.class === 'canal') return true; if (bare) return false; /* Trockentäler führen kein Wasser */ const r = f.loadGeometry()[0], q = r?.[r.length >> 1]; return !q || cityS(q.x / l.extent, q.y / l.extent) < .3; };
  layer('waterway', (f, p, l) => { if (!stream(f, p, l)) return; trace(g, f, S / l.extent); g.strokeStyle = SHORE; g.lineWidth = Math.max(1, ({ river: 9, canal: 7 } as Record<string, number>)[String(p.class)] ?? 2.2) / mpp; g.stroke(); });
  layer('aeroway', (f, _p, l) => { if (f.type === 3) fill(f, l, '#7c8088', '#000000'); else if (f.type === 2) { trace(g, f, S / l.extent); g.strokeStyle = '#6a6e76'; g.lineWidth = 30 / mpp; g.lineCap = 'butt'; g.stroke(); g.lineCap = 'round'; } });
  // Farbe des Bodens ohne Wege, für den Rand der Strecke
  const soilC = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!; soilC.imageSmoothingQuality = 'high'; soilC.drawImage(c, 0, 0, 256, 256);
  // Wege: so breit und in der Farbe, wie das Straßennetz sie baut (worldroads.ts), damit Gemaltes in der Ferne und Gebautes in der Nähe zusammenpassen. Erst die Gehwege, dann die Fahrbahnen, Wichtiges zuletzt
  const UU = (wx: number) => (wx / F.kx + F.lon0 + 180) / 360 * N - x, VV = (wz: number) => (1 - Math.asinh(Math.tan((F.lat0 - wz / F.kz) * RAD)) / Math.PI) / 2 * N - y;
  const ways = waysOf(vt?.layers.transportation, u => lx((x + u) / N), v => lz((y + v) / N)), RU = rulesOf(st, lat, lonT), painted = ways.map(w => { const city = cityS(UU(w.pts[0]), VV(w.pts[1])); return { w, p: paintOf(w, RU, city), soft: specOf(w, RU, city)?.kind === 1 }; }).filter(e => e.p).sort((a, b) => a.p!.prio - b.p!.prio);
  const wayPath = (q: OffscreenCanvasRenderingContext2D, w: typeof ways[number], k: number) => { q.beginPath(); const m = w.pts.length / 2, holes = [...w.holes, m]; let h = 0; for (let i = 0; i < m; i++) { const cx = UU(w.pts[i * 2]) * k, cy = VV(w.pts[i * 2 + 1]) * k; if (i === 0 || (w.area && i === holes[h] && ++h)) q.moveTo(cx, cy); else q.lineTo(cx, cy); } };
  for (const pass of [0, 1]) for (const { w, p, soft } of painted) { if (!p) continue; g.globalAlpha = soft ? bare ? .35 : .6 : 1; wayPath(g, w, S); if (w.area) { if (pass) { g.fillStyle = p.color; g.fill('evenodd'); } continue; } if (!pass) { if (!p.walk) continue; g.strokeStyle = p.walkColor; g.lineWidth = (p.wide + 2 * p.walk) / mpp; } else { g.strokeStyle = p.color; g.lineWidth = Math.max(1.3, p.wide / mpp); } g.stroke(); }
  g.globalAlpha = 1;

  // Maske in feiner Auflösung: Grün 0 schneidet das Gelände aus, unter der Fahrbahn und überall, wo Wasser eine eigene, tiefere Fläche bekommt. Blau 0 heißt Wasser. Bäche bleiben aufs Gelände gemalt
  const HS = Math.max(S, 1024), hole = new OffscreenCanvas(HS, HS), hg = hole.getContext('2d', { willReadFrequently: true })!; let hasWater = false;
  hg.fillStyle = '#fff'; hg.fillRect(0, 0, HS, HS); hg.lineCap = hg.lineJoin = 'round';
  layer('waterway', (f, p, l) => { if (!stream(f, p, l)) return; trace(hg, f, HS / l.extent); hg.strokeStyle = '#ffff00'; hg.lineWidth = Math.max(1, ({ river: 9, canal: 7 } as Record<string, number>)[String(p.class)] ?? 2.2) / mpp * HS / S; hg.stroke(); hasWater = true; });
  // Rund um Wasserflächen sind die Linien überflüssig: dort wieder weiß, sonst läge am Ufer gemaltes Wasser auf dem Land
  layer('water', (f, _p, l) => { if (f.type !== 3) return; trace(hg, f, HS / l.extent); hg.fillStyle = hg.strokeStyle = '#fff'; hg.fill('nonzero'); hg.lineWidth = 14; hg.stroke(); });
  layer('water', (f, _p, l) => { if (f.type !== 3) return; trace(hg, f, HS / l.extent); hg.fillStyle = hg.strokeStyle = '#ff0000'; hg.fill('nonzero'); hg.lineWidth = 1.2; hg.stroke(); hasWater = true; });
  hg.globalCompositeOperation = 'multiply';
  const mask = hasWater ? hg.getImageData(0, 0, HS, HS).data : null, mi = (u: number, v: number) => (Math.floor(v * HS) * HS + Math.floor(u * HS)) * 4, inWater = (u: number, v: number) => !!mask && u >= 0 && u < 1 && v >= 0 && v < 1 && mask[mi(u, v) + 2] < 128, cutAt = (u: number, v: number) => !!mask && u >= 0 && u < 1 && v >= 0 && v < 1 && mask[mi(u, v) + 1] < 128;
  // Was laut Karte mitten im Wasser steht, sind Anleger und Pontons, keine Häuser
  if (mask) for (let i = all.length - 1; i >= 0; i--) if (cutAt(all[i].u, all[i].v) && inWater(all[i].u, all[i].v)) all.splice(i, 1);
  // Lange Brücken laut Karte: was dort am Wasser als Hausumriss steht, sind ihre Türme und Pfeiler, keine Häuser
  if (mask) { const lb: number[] = []; layer('transportation', (f, p, l) => { if (f.type !== 2 || p.brunnel !== 'bridge') return; for (const r of f.loadGeometry()) { let len = 0; for (let i = 1; i < r.length; i++) len += Math.hypot(r[i].x - r[i - 1].x, r[i].y - r[i - 1].y) / l.extent * size; if (len > 120) for (let i = 1; i < r.length; i++) lb.push(r[i - 1].x / l.extent, r[i - 1].y / l.extent, r[i].x / l.extent, r[i].y / l.extent); } });
    if (lb.length) for (let i = all.length - 1; i >= 0; i--) { const { u, v } = all[i]; let near = false; for (let k = 0; k < lb.length && !near; k += 4) { const au = lb[k], av = lb[k + 1], eu = lb[k + 2] - au, ev = lb[k + 3] - av, t = Math.max(0, Math.min(1, ((u - au) * eu + (v - av) * ev) / (eu * eu + ev * ev || 1e-12))); near = Math.hypot(u - au - eu * t, v - av - ev * t) * size < 24; } if (!near) continue; let wet = 0; for (let k = 0; k < 8; k++) if (inWater(u + Math.cos(k * .785) * 45 / size, v + Math.sin(k * .785) * 45 / size)) wet++; if (wet >= 2) all.splice(i, 1); } }

  // Gelände mit einem Ring Rand, damit Licht und Höhen an den Kachelgrenzen zusammenpassen. Wasser liegt flach
  const G = n + 3, hs = new Float32Array(G * G), xs = new Float64Array(G), zs = new Float64Array(G), pond = wet.getImageData(0, 0, 128, 128).data, isWet = (a: number, b: number, least = 127) => pond[(Math.max(0, Math.min(127, Math.round((b - 1) / n * 127))) * 128 + Math.max(0, Math.min(127, Math.round((a - 1) / n * 127)))) * 4] > least;
  for (let i = 0; i < G; i++) { xs[i] = lx((x + (i - 1) / n) / N); zs[i] = lz((y + (i - 1) / n) / N); }
  for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) hs[b * G + a] = H((x + (a - 1) / n) / N, (y + (b - 1) / n) / N);
  const pools: number[] = [];
  // wetAt: hier ist Wasser. damp: hier ist wenigstens etwas Wasser in der Nähe, etwa ein schmaler Kanal. lvl: Höhe des Wasserspiegels, auch ein Stück ins Land hinein, damit schmale Kanäle zwischen den Ecken des Geländes eben bleiben
  const wetAt = new Uint8Array(G * G), damp = new Uint8Array(G * G), lvl = new Float32Array(G * G).fill(NaN);
  { const raw = hs.slice(); for (let b = 1; b < G - 1; b++) for (let a = 1; a < G - 1; a++) { wetAt[b * G + a] = isWet(a, b) ? 1 : 0; damp[b * G + a] = isWet(a, b, 24) ? 1 : 0; }
    for (let pass = 0; pass < 60; pass++) { const was = hs.slice(); let moved = false; for (let i = G + 1; i < G * G - G - 1; i++) if (damp[i]) { const m = Math.max(raw[i] - 14, Math.min(was[i], was[i - 1], was[i + 1], was[i - G], was[i + G])); if (m < was[i] - .01) { hs[i] = m; moved = true; } } if (!moved) break; }
    // Seen und Teiche sind eben: jede zusammenhängende Wasserfläche bekommt eine Höhe. Flüsse im Gefälle bleiben, wie sie sind
    const seen = new Uint8Array(G * G); for (let i0 = 0; i0 < G * G; i0++) if (damp[i0] && !seen[i0]) { const comp = [i0]; seen[i0] = 1; for (let k = 0; k < comp.length; k++) { const i = comp[k]; for (const o of [i - 1, i + 1, i - G, i + G, i - G - 1, i - G + 1, i + G - 1, i + G + 1]) if (o >= 0 && o < G * G && damp[o] && !seen[o]) { seen[o] = 1; comp.push(o); } }
      const sorted = comp.map(i => hs[i]).sort((a, b) => a - b), lo = sorted[Math.floor(sorted.length * .1)], hi = sorted[Math.floor(sorted.length * .9)];
      // Die Höhen der Strecke und die des Geländes stammen aus verschiedenen Quellen und weichen oft ein, zwei Meter ab. Nahe der Strecke richtet sich der Wasserspiegel deshalb nach ihr: knapp unter ihrem tiefsten Punkt in der Nähe. Weiter weg gilt wieder das Gelände. Große Unterschiede bleiben, das sind echte Täler unter hohen Brücken
      const shift = (i: number, from: number) => { const f = find(xs[i % G], zs[Math.floor(i / G)], 250); if (!f) return 0; let bank = Infinity; for (let k = Math.max(0, f.i - 10); k <= Math.min(P.n - 1, f.i + 10); k++) bank = Math.min(bank, P.y[k]); const d = bank - .3 - from, sm = (t: number) => { const q = Math.max(0, Math.min(1, t)); return q * q * (3 - 2 * q); }; return d * (d < 0 ? 1 - sm((-d - 12) / 13) : 1 - sm((d - 3) / 3)) * (1 - sm((f.dist - 60) / 190)); }; // Wasser über der Strecke ist fast immer ein Fehler der Höhendaten (Dächer), also weit herunterholen; Wasser tief unter ihr ist eine echte Schlucht
      if (hi - lo < 12) { let px = 0, pz = 0, pu = 0, pv = 0; for (const i of comp) { px += xs[i % G] / comp.length; pz += zs[Math.floor(i / G)] / comp.length; pu += (i % G - 1) / n / comp.length; pv += (Math.floor(i / G) - 1) / n / comp.length; } pools.push(px, pz, lo - dropAt(pu, pv), Math.sqrt(comp.length / Math.PI) * size / n); } if (hi - lo < 12) for (const i of comp) { const t = lo + shift(i, lo); hs[i] = t; for (const o of [i - 1, i + 1, i - G, i + G, i - G - 1, i - G + 1, i + G - 1, i + G + 1]) if (o >= 0 && o < G * G && !damp[o]) hs[o] = t; } else for (const i of comp) hs[i] += shift(i, hs[i]); }
    for (let i = 0; i < G * G; i++) if (damp[i]) lvl[i] = hs[i];
    for (let pass = 0; pass < 6; pass++) { const was = lvl.slice(); for (let i = G + 1; i < G * G - G - 1; i++) if (isNaN(was[i])) { let m = Infinity; for (const o of [i - 1, i + 1, i - G, i + G, i - G - 1, i - G + 1, i + G - 1, i + G + 1]) if (was[o] < m) m = was[o]; if (m < Infinity) { lvl[i] = m; const k = Math.max(0, Math.min(1, (cityS((i % G - 1) / n, (Math.floor(i / G) - 1) / n) - .15) / .25)); hs[i] = m + (hs[i] - m) * (1 - k * [1, .9, .7, .45, .25, .1][pass]); } } } }
  // An die Strecke angepasst wird nur Land. Wasser bleibt auf seiner Höhe, darüber führt eine Brücke
  // Kleine Unterschiede zur Strecke (bis etwa 4 m) sind in flachen Städten meist Dächer in den Höhendaten: die werden weit hinaus geglättet. Echtes Gelände bleibt
  const sm2 = (a: number, b: number, v: number) => { const q = Math.max(0, Math.min(1, (v - a) / (b - a))); return q * q * (3 - 2 * q); }, calm = (wx: number, wz: number, dem: number) => { const q = find(wx, wz, r0 + 245); if (!q) return dem; const road = P.y[q.i] - .3, d = dem - road, tn = sm2(r0, r1, q.dist), tw = sm2(r0, r0 + 245, q.dist); return road + d * (tn + (tw - tn) * (1 - sm2(4, 10, Math.abs(d)))); };
  for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) if (!wetAt[b * G + a]) hs[b * G + a] = calm(xs[a], zs[b], hs[b * G + a]);
  const pos = new Float32Array((n + 1) ** 2 * 3), norm = new Float32Array((n + 1) ** 2 * 3);
  for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) { const k = (b * (n + 1) + a) * 3, i = (b + 1) * G + a + 1, nx = -(hs[i + 1] - hs[i - 1]) / (xs[a + 2] - xs[a]), nz = -(hs[i + G] - hs[i - G]) / (zs[b + 2] - zs[b]), l = Math.hypot(nx, 1, nz); pos[k] = xs[a + 1]; pos[k + 1] = hs[i]; pos[k + 2] = zs[b + 1]; norm[k] = nx / l; norm[k + 1] = 1 / l; norm[k + 2] = nz / l; }
  const drop = hasWater ? new Float32Array((n + 1) ** 2) : null; if (drop) for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) { const i = (b + 1) * G + a + 1; drop[b * (n + 1) + a] = dropAt(a / n, b / n) + (isNaN(lvl[i]) ? 0 : hs[i] - lvl[i]); }
  for (let i = 0; i < G * G; i++) if (isNaN(lvl[i])) lvl[i] = hs[i];
  /** Höhe des Wasserspiegels an einer Stelle der Kachel */
  const level = (u: number, v: number) => { const fx = Math.max(0, Math.min(n - 1e-6, u * n)), fy = Math.max(0, Math.min(n - 1e-6, v * n)), a = Math.floor(fx), b = Math.floor(fy), s = fx - a, t = fy - b, i = (b + 1) * G + a + 1; return (lvl[i] * (1 - s) + lvl[i + 1] * s) * (1 - t) + (lvl[i + G] * (1 - s) + lvl[i + G + 1] * s) * t - dropAt(u, v); };
  /** Höhe an einer Stelle der Kachel, u und v von 0 bis 1 */
  const high = (u: number, v: number) => { const fx = Math.max(0, Math.min(n - 1e-6, u * n)), fy = Math.max(0, Math.min(n - 1e-6, v * n)), a = Math.floor(fx), b = Math.floor(fy), s = fx - a, t = fy - b, i = (b + 1) * G + a + 1; return (hs[i] * (1 - s) + hs[i + 1] * s) * (1 - t) + (hs[i + G] * (1 - s) + hs[i + G + 1] * s) * t; };

  // Wo die eigene Strecke verläuft: Loch im Gelände für die Fahrbahn, Zonen für die Dichte der Bäume
  // In der Maske von oben schneidet Grün 0 nun auch das Gelände unter der Fahrbahn aus. Blau bleibt, wie es ist, damit unter Brücken Wasser zu sehen ist
  const band = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!; let touched = false;
  band.fillStyle = '#000'; band.fillRect(0, 0, 256, 256); band.lineCap = band.lineJoin = 'round';
  hg.beginPath(); band.beginPath();
  for (let i = 0, on = false; i < P.n; i++) { const u = pmx[i] * N - x, v = pmy[i] * N - y, inside = u > -.3 && u < 1.3 && v > -.3 && v < 1.3; if (inside) { touched = true; if (on) { hg.lineTo(u * HS, v * HS); band.lineTo(u * 256, v * 256); } else { hg.moveTo(u * HS, v * HS); band.moveTo(u * 256, v * 256); } } on = inside; }
  if (touched) { hg.strokeStyle = '#ff00ff'; hg.lineWidth = 2 * (HALF + 2.5) / size * HS; hg.stroke(); for (const [w, v] of [[300, 80], [80, 160], [HALF + 3.5, 255]]) { band.strokeStyle = `rgb(${v},0,0)`; band.lineWidth = 2 * w / size * 256; band.stroke(); } }
  // Straßennetz rund um die Strecke: Fahrbahnen, Gehwege und Bordsteine genau auf diesem Gelände. Im Wasser endet es, Bäche sind kein Hindernis
  const deepAt = (u: number, v: number) => { if (!mask || u < 0 || u >= 1 || v < 0 || v >= 1) return false; const i = mi(u, v); return mask[i + 1] < 128 && mask[i + 2] < 128; };
  let net: RoadsOut | null = null; if (touched && j.tier > 0 && ways.length) try { net = roads({ ways, terrain: { n, pos, norm }, path: P, half: HALF, style: st, lat, lon: lonT, tier: j.tier as Tier, built: (wx, wz) => cityS(UU(wx), VV(wz)), wet: (wx, wz) => deepAt(UU(wx), VV(wz)) }); if (!net.sheets.length && !net.mouths.length) net = null; } catch { net = null; }
  // Wege aus Erde und Kies nehmen in trockenen Gegenden die Farbe des Bodens an, sonst liegen orange Bänder im Sand
  if (net && bare) { const sp = soilC.getImageData(0, 0, 256, 256).data; for (const sh of net.sheets) { if (sh.kind !== 1) continue; const m = MEAN[sh.mat], k = BRIGHT[sh.mat]; for (let i = 0; i < sh.col.length; i += 3) { const o = (Math.min(255, Math.max(0, Math.floor(VV(sh.pos[i + 2]) * 256))) * 256 + Math.min(255, Math.max(0, Math.floor(UU(sh.pos[i]) * 256)))) * 4; for (let q = 0; q < 3; q++) sh.col[i + q] += (lin(sp[o + q] / 255) / (m[q] * k) * .88 - sh.col[i + q]) * .7; } } }
  const zone = band.getImageData(0, 0, 256, 256).data;

  // Häuser: stehen auf dem höchsten Punkt ihres Bodens, darunter ein dunkler Sockel. Fenster je Wand gleichmäßig verteilt, eine Tür an der längsten Wand, das Dach je nach Grundriss
  const B = builder(), T = builder(SCALE.roof), K = builder(SCALE.stone), WP = builder(SCALE.plaster), TR = builder(), GL = builder(), FR = builder(SCALE.concrete), BK = builder(SCALE.brick), ME = builder(), FA = FACADE.map(() => builder()), KIT: Kit = { plaster: WP, trim: TR, glass: GL, concrete: FR, brick: BK, stone: K, roof: T, metal: ME }, use = cls.getImageData(0, 0, 256, 256).data, clear = Math.max(1, HALF * .6);
  let fineLeft = [0, 1500, 7000, 9000][j.tier] ?? 7000; // so viele Fenster bekommen je Kachel echte Tiefe
  for (const hh of all) { const k = (Math.floor(hh.v * 256) * 256 + Math.floor(hh.u * 256)) * 4; hh.near = zone[k]; hh.com = use[k] > 200 && use[k + 2] > 200 && use[k + 1] < 90; }
  const list = all; list.sort((a, b) => b.near - a.near || b.h - a.h);
  if (list.length > j.houseMax) { list.sort((a, b) => b.near - a.near || b.h - a.h); list.length = j.houseMax; }
  // Für die Kamera: Grundrisse mit Höhe, die niedrigen zuerst
  let block: Uint8Array | null = null; if (touched && list.length) { const BS = 512, q = new OffscreenCanvas(BS, BS).getContext('2d', { willReadFrequently: true })!; q.fillStyle = '#000'; q.fillRect(0, 0, BS, BS); for (const hh of [...list].sort((a, b) => a.h - b.h)) { if (hh.near < 60) continue; const k = BS / hh.e; q.beginPath(); for (const r of [hh.outer, ...hh.holes]) { r.forEach((pt, i) => i ? q.lineTo(pt[0] * k, pt[1] * k) : q.moveTo(pt[0] * k, pt[1] * k)); q.closePath(); } q.fillStyle = `rgb(${Math.min(255, Math.round(hh.h))},0,0)`; q.fill('evenodd'); } const im = q.getImageData(0, 0, BS, BS).data; block = new Uint8Array(BS * BS); for (let i = 0; i < BS * BS; i++) block[i] = im[i * 4]; }
  type P3 = [number, number, number];
  /** Stufenpyramide aus Stein: Mitte, halbe Seite, Richtung einer Seite, Fuß, Höhe, Anteil der glatten Spitze, Höhe einer Stufe */
  const pyramid = (mx: number, mz: number, half: number, ux: number, uz: number, y0: number, hgt: number, cap: number, stepH: number) => {
    const steps = Math.max(3, Math.round(hgt / stepH)), sq = (r: number, yy: number): P3[] => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [mx + (a * ux - b * uz) * r, yy, mz + (a * uz + b * ux) * r] as P3);
    for (let s = 0; s < steps; s++) { const t0 = s / steps, t1 = (s + 1) / steps, smooth = t0 >= 1 - cap, ra = half * (1 - t0), rb = half * (1 - t1), rm = smooth ? rb : ra - (ra - rb) * .3, ya = y0 + hgt * t0, yb = y0 + hgt * t1, A4 = sq(ra, ya), M4 = sq(rm, yb), B4 = sq(rb, yb), col = smooth ? [1.16, 1.12, 1.04] : [1, 1, 1].map(v => v * (.93 + .14 * rnd0(s * 7 + half)));
      for (let k = 0; k < 4; k++) { const k2 = (k + 1) % 4, ox = (A4[k][0] + A4[k2][0]) / 2 - mx, oz = (A4[k][2] + A4[k2][2]) / 2 - mz; K.face([A4[k], A4[k2], M4[k2], M4[k]], [ox, ra * .5, oz], col, [[-ra / 5, ya / 5], [ra / 5, ya / 5], [rm / 5, yb / 5], [-rm / 5, yb / 5]]); if (!smooth) K.face([M4[k], M4[k2], B4[k2], B4[k]], [0, 1, 0], col.map(v => v * 1.06), [[-rm / 5, 0], [rm / 5, 0], [rb / 5, (rm - rb) / 5], [-rb / 5, (rm - rb) / 5]]); } }
  };
  const marks = MARKS.filter(m => Math.abs(m.lat - lat) < .3).map(m => { const mu = (m.lon + 180) / 360, mv = (1 - Math.asinh(Math.tan(m.lat * RAD)) / Math.PI) / 2; return { ...m, x: lx(mu), z: lz(mv), u: mu * N - x, v: mv * N - y }; });
  for (const poly of list) {
    // Kennt die Karte die Höhe nicht, gilt die übliche der Gegend: auf dem Land niedrig, in der Stadt höher
    const e = poly.e, nearK = poly.near, com = poly.com, city = poly.city, pick = rnd0(poly.u * 9173.3 + poly.v * 3571.7), h0 = poly.known ? poly.h : (ST.h[0] + (ST.h[2] - ST.h[0]) * city + (ST.h[1] - ST.h[0] + (ST.h[3] - ST.h[2] - ST.h[1] + ST.h[0]) * city) * pick) * (com && city > .5 ? 1.35 : 1);
    const to = (r: Ring) => r.map(([px, py]) => [lx((x + px / e) / N), high(px / e, py / e), lz((y + py / e) / N)] as P3), outer = to(poly.outer), holes = poly.holes.map(to);
    if (outer.length < 3 || outer.some((p, i) => { const q = outer[(i + 1) % outer.length]; return find(p[0], p[2], clear) || find((p[0] + q[0]) / 2, (p[2] + q[2]) / 2, clear); })) continue; // steht mitten auf der Strecke
    let lo = Infinity, hi = -Infinity, cx = 0, cz = 0; for (const p of outer) { lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]); cx += p[0] / outer.length; cz += p[2] / outer.length; }
    const plan = outer.map(p => [p[0], p[2]] as [number, number]), A = area(plan), sign = Math.sign(A) || 1;
    const mk = marks.find(m => Math.abs(cx - m.x) < m.base * .55 && Math.abs(cz - m.z) < m.base * .55); if (mk) { if (Math.abs(A) > mk.base ** 2 * .5 && Math.abs(A) < mk.base ** 2 * 1.5) { mk.x = cx; mk.z = cz; mk.base = Math.sqrt(Math.abs(A)); } continue; }
    const seed = rng(Math.round(cx * 7 + cz * 13 + h0 * 31)), tall = h0 > 32, pal = tall ? GLASS : ST.wallsL, wall = poly.tint && !tall ? rgb(poly.tint) : pal[Math.floor(seed() * pal.length)], shade = .9 + seed() * .2, wc = wall.map(v => Math.min(1, v * shade)), tint = .88 + seed() * .22, rc = ST.roofsL[Math.floor(seed() * ST.roofsL.length)].map(v => Math.min(1, v * tint)), top0 = TOPS[Math.floor(seed() * TOPS.length)];
    // Kleinstes Rechteck um den Grundriss, an einer Hauskante ausgerichtet. Daran hängt das Satteldach
    let box: { ar: number; ux: number; uz: number; u0: number; u1: number; v0: number; v1: number } | null = null, longest = -1, longLen = 0;
    for (let i = 0; i < plan.length; i++) {
      const a = plan[i], b = plan[(i + 1) % plan.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l > longLen) { longLen = l; longest = i; } if (l < 1.5) continue;
      const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity; for (const q of plan) { const u = q[0] * ux + q[1] * uz, v = q[1] * ux - q[0] * uz; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
      const ar = (u1 - u0) * (v1 - v0); if (!box || ar < box.ar) box = { ar, ux, uz, u0, u1, v0, v1 };
    }
    if (ZONES.some(q => { const la = F.lat0 - cz / F.kz, lo2 = F.lon0 + cx / F.kx; return la > q.lat0 && la < q.lat1 && lo2 > q.lon0 && lo2 < q.lon1; })) {
      // Gräberfeld: niedrige Bauten aus Steinblöcken mit schrägen Wänden, und kleine Pyramiden, wo der Grundriss quadratisch ist
      const du = box ? box.u1 - box.u0 : 0, dv = box ? box.v1 - box.v0 : 0, side = Math.sqrt(Math.abs(A));
      if (box && side > 28 && side < 75 && Math.abs(A) / box.ar > .85 && Math.max(du, dv) / Math.max(1, Math.min(du, dv)) < 1.2) { const cu = (box.u0 + box.u1) / 2, cv = (box.v0 + box.v1) / 2; pyramid(cu * box.ux - cv * box.uz, cu * box.uz + cv * box.ux, side / 2, box.ux, box.uz, lo - 1, side * .56, 0, 1.8); continue; }
      const top = hi + Math.min(6.5, Math.max(2.2, h0 * .6)), k = Math.max(.72, 1 - 1.6 / Math.max(4, side)), rim = outer.map(p => [cx + (p[0] - cx) * k, top, cz + (p[2] - cz) * k] as P3), tone = [1, 1, 1].map(v => v * (.9 + .16 * seed()));
      for (let i = 0; i < outer.length; i++) { const a = outer[i], b = outer[(i + 1) % outer.length], len = Math.hypot(b[0] - a[0], b[2] - a[2]); if (len < .05) continue; K.face([[a[0], lo - 1.5, a[2]], [b[0], lo - 1.5, b[2]], rim[(i + 1) % outer.length], rim[i]], [(b[2] - a[2]) * sign, len * .2, -(b[0] - a[0]) * sign], tone, [[0, (lo - 1.5) / 5], [len / 5, (lo - 1.5) / 5], [len / 5, top / 5], [0, top / 5]]); }
      const fl = rim.flatMap(p => [p[0], p[2]]), tr = earcut(fl), i0 = K.pos.length / 3; for (const p of rim) { K.pos.push(p[0], top, p[2]); K.norm.push(0, 1, 0); K.col.push(tone[0] * 1.05, tone[1] * 1.05, tone[2] * 1.05); K.uv.push(p[0] / 5, p[2] / 5); }
      for (let i = 0; i < tr.length; i += 3) { const a = tr[i], b = tr[i + 1], d = tr[i + 2], up = (fl[b * 2 + 1] - fl[a * 2 + 1]) * (fl[d * 2] - fl[a * 2]) - (fl[b * 2] - fl[a * 2]) * (fl[d * 2 + 1] - fl[a * 2 + 1]); up >= 0 ? K.idx.push(i0 + a, i0 + b, i0 + d) : K.idx.push(i0 + a, i0 + d, i0 + b); }
      continue;
    }
    // Hohe Häuser und große Geschäftshäuser tragen eine Fotofassade. Kleine Häuser nah an der Strecke bekommen echte Fenster
    const fi = tall ? (h0 > 70 ? GLASSY[Math.floor(seed() * GLASSY.length)] : Math.floor(seed() * FACADE.length)) : h0 > 13 && Math.abs(A) > 220 && seed() < (com ? ST.office[1] : ST.office[0] * city) ? MID[Math.floor(seed() * MID.length)] : -1, fa = fi >= 0 ? FACADE[fi] : null, ft = [1, 1, 1].map(v => v * (.9 + seed() * .16));
    const fine = !fa && fineLeft > 0 && nearK >= 160 && h0 < 30; if (fine) fineLeft -= Math.ceil(plan.reduce((sum, a, i) => sum + Math.hypot(plan[(i + 1) % plan.length][0] - a[0], plan[(i + 1) % plan.length][1] - a[1]), 0) / ST.win[3] * Math.max(1, h0 / 3.1));
    const brickH = !tall && !fa && !poly.tint && seed() < ST.brick * (.7 + .5 * city), brick = fine && brickH, woodC = !tall && !fa && !brickH && seed() < ST.wood ? WOOD[Math.floor(seed() * WOOD.length)] : null; if (brickH && !fine) { const bc = BRICKS[Math.floor(seed() * BRICKS.length)]; for (let i = 0; i < 3; i++) wc[i] = bc[i] * shade; }
    const WB = brick ? BK : WP, wcF = brick ? [1, 1, 1].map(v => v * shade) : wc, baseF = wcF.map(v => v * .68), shut = fine && !brick && seed() < ST.shut ? ST.shuttersL[Math.floor(seed() * ST.shuttersL.length)] : null, fc = ST.framesL[Math.floor(seed() * ST.framesL.length)];
    const span = box ? Math.min(box.u1 - box.u0, box.v1 - box.v0) : 0, small = !tall && !fa && h0 < 24 && !holes.length && span > 3.2 && seed() >= ST.flat[0] + (ST.flat[1] - ST.flat[0]) * city, gable = small && Math.abs(A) / box!.ar > .8 && span < 19, hip = small && !gable && span < 26;
    const rise = gable ? Math.min(5.5, span * ST.rise) : hip ? Math.min(4, span * ST.rise * .62) : 0, floors = Math.max(1, Math.round((h0 - rise * .6) / 3.1)), ground = hi, eave = ground + floors * 3.1, foot = lo - 1.5, base = wc.map(v => v * .7);
    // Wand aus der Nähe: Putz oder Ziegel vom Foto. Jedes Fenster hat Laibung, Glas, Rahmen und Fensterbank, manche Häuser Läden
    const fineWall = (a: P3, ex: number, ez: number, len: number, out: P3, n: number, top: number, door: boolean) => {
      const ol = Math.hypot(out[0], out[2]) || 1, nx = out[0] / ol, nz = out[2] / ol, at = (s: number, yy: number, d = 0): P3 => [a[0] + ex * s + nx * d, yy, a[2] + ez * s + nz * d], pu = (s: number, yy: number): [number, number] => [s / 2.6, yy / 2.6];
      const wallQ = (s0: number, s1: number, y0: number, y1: number, c = wcF) => { if (s1 - s0 > .01 && y1 - y0 > .01) WB.face([at(s0, y0), at(s1, y0), at(s1, y1), at(s0, y1)], out, c, [pu(s0, y0), pu(s1, y0), pu(s1, y1), pu(s0, y1)]); };
      const flatQ = (bd: Builder, s0: number, s1: number, y0: number, y1: number, d: number, c: number[]) => bd.face([at(s0, y0, d), at(s1, y0, d), at(s1, y1, d), at(s0, y1, d)], out, c);
      wallQ(0, len, foot, ground + .3, baseF);
      const cw = n ? len / n : 0, ww = Math.min(ST.win[0], cw - .8), wh = Math.min(ST.win[1], 2.75 - ST.win[2]), D = .15, t = .055;
      if (!n || ww < .55) { wallQ(0, len, ground + .3, top); return; }
      const dk = door ? Math.floor(n / 2) : -1, rv = wcF.map(v => v * .78), sc = SILL.map(v => v * (.9 + shade * .1));
      for (let f = 0; f < floors; f++) {
        const y0 = f ? ground + f * 3.1 : ground + .3, y1 = f === floors - 1 ? top : ground + (f + 1) * 3.1, ys = ground + f * 3.1 + ST.win[2], yt = ys + wh, cf = woodC && floors > 1 && f === floors - 1 ? woodC : wcF; let prev = 0;
        wallQ(0, len, y0, ys, cf); wallQ(0, len, yt, y1, cf);
        for (let k = 0; k < n; k++) {
          if (f === 0 && k === dk) continue; // hier ist die Tür
          const sm = (k + .5) * cw, s0 = sm - ww / 2, s1 = sm + ww / 2; wallQ(prev, s0, ys, yt, cf); prev = s1;
          WB.face([at(s0, ys), at(s0, ys, -D), at(s0, yt, -D), at(s0, yt)], [ex, 0, ez], rv, [pu(0, ys), pu(D, ys), pu(D, yt), pu(0, yt)]);
          WB.face([at(s1, ys), at(s1, ys, -D), at(s1, yt, -D), at(s1, yt)], [-ex, 0, -ez], rv, [pu(0, ys), pu(D, ys), pu(D, yt), pu(0, yt)]);
          WB.face([at(s0, yt), at(s1, yt), at(s1, yt, -D), at(s0, yt, -D)], [0, -1, 0], wcF.map(v => v * .6), [pu(s0, 0), pu(s1, 0), pu(s1, D), pu(s0, D)]);
          const gr = seed(), gv = .62 + gr * .5; flatQ(GL, s0, s1, ys, yt, -D, [gv, gv, gv]);
          if (gr > .7) flatQ(TR, s0 + t, s1 - t, yt - wh * (.25 + (gr - .7)), yt - t, -D + .012, [.82, .8, .74]); // Rollo, unterschiedlich weit unten
          const fd = -D + .03; flatQ(TR, s0, s0 + t, ys, yt, fd, fc); flatQ(TR, s1 - t, s1, ys, yt, fd, fc); flatQ(TR, s0, s1, yt - t, yt, fd, fc); flatQ(TR, s0, s1, ys, ys + t, fd, fc); flatQ(TR, sm - .022, sm + .022, ys, yt, fd, fc); if (wh > 1.3) flatQ(TR, s0, s1, ys + wh * .66, ys + wh * .66 + .04, fd, fc);
          if (ST.surround) { const sw = .13; flatQ(TR, s0 - sw, s0, ys, yt + sw, .02, STONE); flatQ(TR, s1, s1 + sw, ys, yt + sw, .02, STONE); flatQ(TR, s0 - sw, s1 + sw, yt, yt + sw, .02, STONE); }
          flatQ(TR, s0 - .07, s1 + .07, ys - .06, ys, .05, sc.map(v => v * .88)); TR.face([at(s0 - .07, ys, -D), at(s1 + .07, ys, -D), at(s1 + .07, ys, .05), at(s0 - .07, ys, .05)], [0, 1, 0], sc);
          if (shut && cw - ww > ww + .3) { const sw = ww / 2, dark = shut.map(v => v * .72); for (const [u0, u1] of [[s0 - sw - .04, s0 - .04], [s1 + .04, s1 + sw + .04]]) { flatQ(TR, u0, u1, ys - .02, yt + .02, .035, shut); for (const q of [.16, .5, .84]) flatQ(TR, u0 + .03, u1 - .03, ys + wh * q - .03, ys + wh * q + .03, .045, dark); } }
        }
        wallQ(prev, len, ys, yt, cf);
      }
      if (dk >= 0) { const sm = (dk + .5) * cw, dc = DOORS[Math.floor(seed() * DOORS.length)]; flatQ(TR, sm - .62, sm + .62, ground, ground + 2.28, .035, fc); flatQ(TR, sm - .5, sm + .5, ground + .1, ground + 2.16, .05, dc); flatQ(TR, sm - .36, sm + .36, ground + 1.35, ground + 1.95, .056, dc.map(v => v * .55 + .04));
        flatQ(TR, sm - .8, sm + .8, ground - .5, ground + .1, .55, sc.map(v => v * .8)); TR.face([at(sm - .8, ground + .1, 0), at(sm + .8, ground + .1, 0), at(sm + .8, ground + .1, .55), at(sm - .8, ground + .1, .55)], [0, 1, 0], sc); }
    };
    const walls = (r: P3[], top: number, door: number) => {
      for (let i = 0; i < r.length; i++) {
        const a = r[i], b = r[(i + 1) % r.length], dx = b[0] - a[0], dz = b[2] - a[2], len = Math.hypot(dx, dz); if (len < .05) continue;
        const out: P3 = [dz * sign, 0, -dx * sign], n = len < 2.2 ? 0 : Math.max(1, Math.round(len / ST.win[3])), fl = (top - ground) / 3.1;
        if (fa) { const U = Math.max(1, Math.round(len / fa.tw * fa.bays)) / fa.bays, v0 = (foot - ground) / fa.th, v1 = (top - ground) / fa.th; FA[fi].face([[a[0], foot, a[2]], [b[0], foot, b[2]], [b[0], top, b[2]], [a[0], top, a[2]]], out, ft, [[0, v0], [U, v0], [U, v1], [0, v1]]); continue; }
        if (fine) { fineWall(a, dx / len, dz / len, len, out, n, top, i === door); continue; }
        B.face([[a[0], foot, a[2]], [b[0], foot, b[2]], [b[0], ground + .3, b[2]], [a[0], ground + .3, a[2]]], out, base);
        B.face([[a[0], ground + .3, a[2]], [b[0], ground + .3, b[2]], [b[0], top, b[2]], [a[0], top, a[2]]], out, wc, n ? [[0, .3 / 3.1], [n, .3 / 3.1], [n, fl], [0, fl]] : undefined);
        if (i === door && n) { // Tür mit hellem Rahmen, vor dem mittleren Fenster im Erdgeschoss
          const t = (Math.floor(n / 2) + .5) / n, ox = out[0] / len * .05, oz = out[2] / len * .05, at = (s: number, y: number, k: number): P3 => [a[0] + dx * s + ox * k, y, a[2] + dz * s + oz * k], w = .68 / len, fw = .82 / len, dc = DOORS[Math.floor(seed() * DOORS.length)];
          B.face([at(t - fw, ground, 1), at(t + fw, ground, 1), at(t + fw, ground + 2.5, 1), at(t - fw, ground + 2.5, 1)], out, wc.map(v => Math.min(1, v * 1.18 + .05)));
          B.face([at(t - w, ground, 2), at(t + w, ground, 2), at(t + w, ground + 2.36, 2), at(t - w, ground + 2.36, 2)], out, dc);
        }
      }
    };
    if (gable && box) {
      const du = box.u1 - box.u0, dv = box.v1 - box.v0, cu = (box.u0 + box.u1) / 2, cv = (box.v0 + box.v1) / 2, ox = cu * box.ux - cv * box.uz, oz = cu * box.uz + cv * box.ux, along = du >= dv, ax = along ? box.ux : -box.uz, az = along ? box.uz : box.ux, bx = -az, bz = ax, hl = Math.max(du, dv) / 2, hw = Math.min(du, dv) / 2, over = ST.over;
      const pt = (s: number, t: number, yy: number): P3 => [ox + ax * s + bx * t, yy, oz + az * s + bz * t], ridge = eave + rise, drop = rise * over / hw, sl = Math.hypot(hw + over, rise + drop) / 2.4, ul = 2 * (hl + over) / 2.4;
      walls(outer, eave, longest);
      for (const side of [1, -1]) T.face([pt(-hl - over, side * (hw + over), eave - drop), pt(hl + over, side * (hw + over), eave - drop), pt(hl + over, 0, ridge), pt(-hl - over, 0, ridge)], [bx * side, 1.5, bz * side], rc, [[0, 0], [ul, 0], [ul, sl], [0, sl]]);
      for (const end of [1, -1]) fine ? WB.face([pt(end * hl, -hw, eave), pt(end * hl, hw, eave), pt(end * hl, 0, ridge)], [ax * end, 0, az * end], woodC ?? wcF, [[-hw / 2.6, eave / 2.6], [hw / 2.6, eave / 2.6], [0, ridge / 2.6]]) : B.face([pt(end * hl, -hw, eave), pt(end * hl, hw, eave), pt(end * hl, 0, ridge)], [ax * end, 0, az * end], woodC ?? wc);
      if (seed() < ST.chimney) { // Schornstein
        const cs = (seed() - .5) * hl, ct = hw * .42, q = .36, y0 = eave, y1 = ridge + .8, mid = pt(cs, ct, 0), c4 = [pt(cs - q, ct - q, 0), pt(cs + q, ct - q, 0), pt(cs + q, ct + q, 0), pt(cs - q, ct + q, 0)];
        for (let i = 0; i < 4; i++) { const a = c4[i], b = c4[(i + 1) % 4]; B.face([[a[0], y0, a[2]], [b[0], y0, b[2]], [b[0], y1, b[2]], [a[0], y1, a[2]]], [(a[0] + b[0]) / 2 - mid[0], 0, (a[2] + b[2]) / 2 - mid[2]], BRICK); }
        B.face(c4.map(p => [p[0], y1, p[2]] as P3), [0, 1, 0], BRICK.map(v => v * .55));
      }
    } else if (hip) {
      // Walmdach: vom Rand zur verkleinerten Form in der Mitte
      walls(outer, eave, longest); const ridge = eave + rise, k = .32, rim = outer.map(p => [cx + (p[0] - cx) * 1.05, eave - .12, cz + (p[2] - cz) * 1.05] as P3), inner = outer.map(p => [cx + (p[0] - cx) * k, ridge, cz + (p[2] - cz) * k] as P3);
      for (let i = 0; i < rim.length; i++) { const a = rim[i], b = rim[(i + 1) % rim.length], c2 = inner[(i + 1) % rim.length], d = inner[i], len = Math.hypot(b[0] - a[0], b[2] - a[2]); if (len < .05) continue; const sl = Math.hypot(rise, Math.hypot((a[0] + b[0]) / 2 - (c2[0] + d[0]) / 2, (a[2] + b[2]) / 2 - (c2[2] + d[2]) / 2)) / 2.4, u = len / 2.4; T.face([a, b, c2, d], [(b[2] - a[2]) * sign, len * .8, -(b[0] - a[0]) * sign], rc, [[0, 0], [u, 0], [u * (.5 + k / 2), sl], [u * (.5 - k / 2), sl]]); }
      const flat = inner.flatMap(p => [p[0], p[2]]), t = earcut(flat), i0 = T.pos.length / 3; for (const p of inner) { T.pos.push(p[0], ridge, p[2]); T.norm.push(0, 1, 0); T.col.push(rc[0], rc[1], rc[2]); T.uv.push(p[0] / 2.4, p[2] / 2.4); }
      for (let i = 0; i < t.length; i += 3) { const a = t[i], b = t[i + 1], d = t[i + 2], up = (flat[b * 2 + 1] - flat[a * 2 + 1]) * (flat[d * 2] - flat[a * 2]) - (flat[b * 2] - flat[a * 2]) * (flat[d * 2 + 1] - flat[a * 2 + 1]); up >= 0 ? T.idx.push(i0 + a, i0 + b, i0 + d) : T.idx.push(i0 + a, i0 + d, i0 + b); }
    } else {
      // Flachdach mit umlaufender Brüstung
      // Wo Häuser sonst Ziegeldächer tragen, ist auch das große Dach ziegelfarben und ohne Brüstung
      const clayTop = !tall && !fa && ST.flat[1] < .5, RB = clayTop ? T : FR, uk = clayTop ? 2.4 : 4, top = eave + (clayTop ? .15 : .55); walls(outer, top, tall ? -1 : longest); for (const r of holes) walls(r, top, -1);
      const flat: number[] = [], cut: number[] = [], all = [outer, ...holes]; for (const r of all) { if (r !== outer) cut.push(flat.length / 2); for (const p of r) flat.push(p[0], p[2]); }
      const t = earcut(flat, cut), i0 = RB.pos.length / 3, tc = clayTop ? rc : (arid || st === 3) && !tall ? wc.map(v => v * .86) : top0; for (let i = 0; i < flat.length; i += 2) { RB.pos.push(flat[i], eave + .1, flat[i + 1]); RB.norm.push(0, 1, 0); RB.col.push(tc[0], tc[1], tc[2]); RB.uv.push(flat[i] / uk, flat[i + 1] / uk); }
      for (let i = 0; i < t.length; i += 3) { const a = t[i], b = t[i + 1], d = t[i + 2], up = (flat[b * 2 + 1] - flat[a * 2 + 1]) * (flat[d * 2] - flat[a * 2]) - (flat[b * 2] - flat[a * 2]) * (flat[d * 2 + 1] - flat[a * 2 + 1]); up >= 0 ? RB.idx.push(i0 + a, i0 + b, i0 + d) : RB.idx.push(i0 + a, i0 + d, i0 + b); }
      if (fa && box && Math.abs(A) / box.ar > .7 && span > 11) {
        const cu = (box.u0 + box.u1) / 2 + (seed() - .5) * span * .2, cv = (box.v0 + box.v1) / 2 + (seed() - .5) * span * .2, hu = (box.u1 - box.u0) * (.1 + seed() * .08), hv = (box.v1 - box.v0) * (.1 + seed() * .08), y0 = eave + .1, y1 = y0 + 2.4 + seed() * 2.2, bx = box, mx = cu * bx.ux - cv * bx.uz, mz = cu * bx.uz + cv * bx.ux, bc = top0.map(v => v * 1.3);
        const c4 = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q]) => { const u = cu + p * hu, v = cv + q * hv; return [u * bx.ux - v * bx.uz, 0, u * bx.uz + v * bx.ux] as P3; });
        for (let i = 0; i < 4; i++) { const p = c4[i], q = c4[(i + 1) % 4], l = Math.hypot(q[0] - p[0], q[2] - p[2]); FR.face([[p[0], y0, p[2]], [q[0], y0, q[2]], [q[0], y1, q[2]], [p[0], y1, p[2]]], [(p[0] + q[0]) / 2 - mx, 0, (p[2] + q[2]) / 2 - mz], bc, [[0, y0 / 4], [l / 4, y0 / 4], [l / 4, y1 / 4], [0, y1 / 4]]); }
        FR.face(c4.map(p => [p[0], y1, p[2]] as P3), [0, 1, 0], bc.map(v => v * .9), c4.map(p => [p[0] / 4, p[2] / 4] as [number, number]));
      }
    }
  }

  // Große Pyramiden, nach Norden ausgerichtet. Liegt die Strecke laut Karte zu nah, rücken sie ein Stück ab, damit niemand durch den Stein läuft
  for (const m of marks) { if (m.u < 0 || m.u >= 1 || m.v < 0 || m.v >= 1) continue; const half = m.base / 2, nx = find(m.x, m.z, half * 1.6);
    if (nx) { const dx = m.x - P.x[nx.i], dz = m.z - P.z[nx.i], need = half + HALF + 6 - Math.max(Math.abs(dx), Math.abs(dz)); if (need > 0) { if (Math.abs(dx) > Math.abs(dz)) m.x += Math.sign(dx) * need; else m.z += Math.sign(dz) * need; } }
    pyramid(m.x, m.z, half, 1, 0, Math.min(high(m.u, m.v), ...[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => high(m.u + a * half / size, m.v + b * half / size))) - 1.5, m.high, m.cap, 2.7); }

  // Bäume: dicht im Wald und nah an der Strecke, einzeln auf Wiesen und zwischen Häusern
  layer('building', (f, _p, l) => { if (f.type !== 3) return; trace(cls, f, 256 / l.extent); cls.fillStyle = '#000'; cls.fill('evenodd'); });
  const kind = cls.getImageData(0, 0, 256, 256).data, rnd = rng(x * 7919 + y * 104729), cells = Math.ceil(size / j.treeCell), firs: number[] = [], leafy: number[] = [], hero: number[] = [], picks: number[][] = [];
  const warm = Math.abs(lat) < 30, cold = Math.abs(lat) > 55, px = (u: number, v: number, w: number) => (Math.min(w - 1, Math.max(0, Math.floor(v * w))) * w + Math.min(w - 1, Math.max(0, Math.floor(u * w)))) * 4;
  const green = (u: number, v: number) => { const k = px(u, v, 64); return base[k + 1] > base[k] * 1.02 && base[k + 1] > base[k + 2] * 1.04; };
  /** 0 nichts, 1 Wald, 2 Wiese, 3 Acker, 4 bebaut, 5 unbekannt */
  const what = (u: number, v: number) => { const i = px(u, v, 256), R = kind[i], Gn = kind[i + 1], Bl = kind[i + 2]; return R > 200 && Bl > 200 && Gn < 90 ? 4 : R > 200 && Gn < 90 ? 1 : R < 90 && Gn > 200 && Bl < 90 ? 2 : R > 200 && Gn > 200 ? 3 : Bl > 200 && R < 90 ? 4 : Math.abs(R - 128) < 12 && Math.abs(Gn - 128) < 12 ? 5 : 0; };
  for (let b = 0; b < cells; b++) for (let a = 0; a < cells; a++) {
    const u = (a + rnd()) / cells, v = (b + rnd()) / cells, r = rnd(), zo = zone[px(u, v, 256)]; if (zo > 200) continue;
    const k = what(u, v); let p = [0, .9, .05, .004, .05, .03][k]; if (k > 1 && p && !green(u, v)) p = 0; // einzelne Bäume nur, wo es grün ist
    p *= zo > 120 ? 1 : zo > 40 ? .33 : .1; if (r >= p) continue;
    picks.push([u, v, rnd(), rnd(), zo]);
  }
  if (picks.length > j.treeMax) { picks.sort((a, b) => b[4] - a[4]); picks.length = j.treeMax; }
  for (const [u, v, s, t] of picks) { const h = high(u, v), fir = cold || !warm && t < Math.max(.12, Math.min(.9, (h - 500) / 900)); const wx = lx((x + u) / N), wz = lz((y + v) / N), palm = !fir && (arid || dryLand && Math.abs(lat) < 36 && s < .6 || Math.abs(lat) < 27 && h < 700 && s < .5); if (j.hero && find(wx, wz, j.hero)) hero.push(wx, h - .15, wz, .85 + s * .95, t * 6.283, .86 + s * .26, fir ? 0 : palm ? 2 : 1); else (fir ? firs : leafy).push(wx, h - .3, wz, .85 + s * .95, t * 6.283, .8 + s * .34); }

  // Ufer: wo das Wasser eine eigene Fläche unter dem Gelände hat, schließt in der Stadt eine Kaimauer mit Deckstein die Lücke, je nach Gegend aus Stein, Ziegel oder Beton. Auf dem Land fällt eine flache Böschung zum Wasser ab
  const pix = touched || mask ? g.getImageData(0, 0, S, S).data : null, groundAt = (u: number, v: number) => { const k = px(u, v, S); return [lin(pix![k] / 255), lin(pix![k + 1] / 255), lin(pix![k + 2] / 255)]; };
  if (mask) {
    const QB = ST.quay === 'brick' ? BK : ST.quay === 'stone' ? K : FR, wallC = ST.quay === 'brick' ? [.92, .88, .84] : ST.quay === 'stone' ? [.82, .8, .76] : [.62, .62, .62], algae = wallC.map((v, k) => v * [.42, .5, .4][k]), capB = ST.quay === 'stone' ? K : FR, capC = ST.quay === 'stone' ? [1.02, 1, .96] : ST.quay ? [1.5, 1.48, 1.42] : [.8, .8, .8], m = 1 / size; let left = [8000, 11000, 14000, 14000][j.tier] ?? 14000;
    const X = (u: number) => lx((x + u) / N), Z = (v: number) => lz((y + v) / N), hi2 = (u: number, v: number) => high(Math.max(0, Math.min(1, u)), Math.max(0, Math.min(1, v)));
    layer('water', (f, _p, l) => { if (f.type !== 3) return; const e = l.extent;
      for (const ring of f.loadGeometry()) for (let i = 0; i < ring.length - 1 && left > 0; i++) {
        const u0 = ring[i].x / e, v0 = ring[i].y / e, u1 = ring[i + 1].x / e, v1 = ring[i + 1].y / e, um = (u0 + u1) / 2, vm = (v0 + v1) / 2, len = Math.hypot(u1 - u0, v1 - v0) * size;
        if (len < .4 || um < 0 || um >= 1 || vm < 0 || vm >= 1 || Math.max(u0, u1) < .0008 || Math.min(u0, u1) > .9992 || Math.max(v0, v1) < .0008 || Math.min(v0, v1) > .9992) continue;
        // Auf welcher Seite der Kante liegt Wasser? Ist es auf beiden, grenzen hier nur zwei Wasserflächen aneinander
        let nu = -(v1 - v0) * size / len, nv = (u1 - u0) * size / len; const wet = (k: number) => cutAt(um + nu * k * m, vm + nv * k * m);
        if (!(wet(1.2) && !wet(-2.8))) { if (wet(-1.2) && !wet(2.8)) { nu = -nu; nv = -nv; } else continue; }
        const zo = zone[px(um, vm, 256)], D = zo > 150 ? 5 : zo > 70 ? 12 : 28, parts = Math.max(1, Math.ceil(len / D)), hard = Math.max(cityS(um, vm), cityS(um - nu * 70 * m, vm - nv * 70 * m), cityS(um - nu * 160 * m, vm - nv * 160 * m)) > .3, hint: P3 = [nu, 0, nv];
        const pt = (t: number) => { const u = u0 + (u1 - u0) * t, v = v0 + (v1 - v0) * t, lu = u - nu * 2 * m, lv = v - nv * 2 * m, wu = u + nu * (hard ? .12 : .8) * m, wv = v + nv * (hard ? .12 : .8) * m, ku = u - nu * .42 * m, kv = v - nv * .42 * m, top = hi2(u, v) + .07; return { L: [X(lu), hi2(lu, lv) + .07, Z(lv)] as P3, M: [X(ku), top + .04, Z(kv)] as P3, W: [X(wu), top + .04, Z(wv)] as P3, lvl: level(Math.max(0, Math.min(1, wu)), Math.max(0, Math.min(1, wv))), lu, lv }; };
        let A = pt(0);
        for (let k = 0; k < parts; k++, left--) {
          const Bq = pt((k + 1) / parts), dn = (p: typeof A, yy: number): P3 => [p.W[0], yy, p.W[2]];
          if (hard) { const gc = groundAt(A.lu, A.lv).map(v => Math.min(1, v * 1.85)); FR.face([A.L, Bq.L, Bq.M, A.M], [0, 1, 0], gc); capB.face([A.M, Bq.M, Bq.W, A.W], [0, 1, 0], capC); QB.face([A.W, Bq.W, dn(Bq, Bq.lvl + .3), dn(A, A.lvl + .3)], hint, wallC); QB.face([dn(A, A.lvl + .3), dn(Bq, Bq.lvl + .3), dn(Bq, Bq.lvl - 1.3), dn(A, A.lvl - 1.3)], hint, algae); }
          else { const c = groundAt(A.lu, A.lv).map(v => Math.min(1, v * 2.2)), mid = (p: typeof A): P3 => [(p.L[0] + p.W[0]) / 2, (p.L[1] + p.lvl) / 2, (p.L[2] + p.W[2]) / 2]; FR.face([A.L, Bq.L, mid(Bq), mid(A)], [nu * .2, 1, nv * .2], c); FR.face([mid(A), mid(Bq), dn(Bq, Bq.lvl - .25), dn(A, A.lvl - .25)], [nu * .2, 1, nv * .2], c.map(v => v * .55)); }
          A = Bq;
        } } });
  }

  // Was die Strecke über Wasser, Brücken und Belag wissen muss
  const banks: number[] = [];
  if (touched) {
    const bike = HALF > 3, side = HALF + 3, ways: number[] = [], close = (u: number, v: number) => u > -.02 && u < 1.02 && v > -.02 && v < 1.02 && zone[px(u, v, 256)] >= 160;
    layer('transportation', (f, p, l) => { if (f.type !== 2 || p.brunnel === 'tunnel') return; const code = wayCode(String(p.class), String(p.subclass ?? ''), String(p.surface ?? '')); if (code < 0) return; const e = l.extent, br = p.brunnel === 'bridge' ? 1 : 0;
      for (const line of f.loadGeometry()) for (let k = 0; k < line.length - 1; k++) { const au = line[k].x / e, av = line[k].y / e, bu = line[k + 1].x / e, bv = line[k + 1].y / e, parts = Math.max(1, Math.ceil(Math.hypot(bu - au, bv - av) * size / 30));
        for (let q = 0; q < parts; q++) { const u0 = au + (bu - au) * q / parts, v0 = av + (bv - av) * q / parts, u1 = au + (bu - au) * (q + 1) / parts, v1 = av + (bv - av) * (q + 1) / parts; if (close((u0 + u1) / 2, (v0 + v1) / 2)) ways.push(u0, v0, u1, v1, code, br); } } });
    const inTile = (i: number) => { if (i < 0 || i >= P.n) return false; const u = pmx[i] * N - x, v = pmy[i] * N - y; return u >= 0 && u < 1 && v >= 0 && v < 1; };
    /** Ort auf der Strecke bei s Metern, um off Meter zur Seite versetzt (rechts positiv), in Kachelmaß */
    const spot = (s: number, off: number): [number, number] => { const fi = Math.max(0, Math.min(P.n - 1.001, s / P.step)), i = Math.floor(fi), w = fi - i, a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 2), du = pmx[b] - pmx[a], dv = pmy[b] - pmy[a], l = Math.hypot(du, dv) || 1; return [(pmx[i] * (1 - w) + pmx[i + 1] * w) * N - x - dv / l * off * m2, (pmy[i] * (1 - w) + pmy[i + 1] * w) * N - y + du / l * off * m2]; }, m2 = 1 / size;
    const wetAtS = (s: number, off: number) => { const q = spot(s, off); return cutAt(q[0], q[1]); }, wetC = (i: number) => wetAtS(i * P.step, 0), wetMark = (u: number, v: number) => { const k = px(u, v, 256); return kind[k] < 20 && kind[k + 1] < 20 && kind[k + 2] > 40 && kind[k + 2] < 90; };
    for (let i = 0; i < P.n; i++) { if (!inTile(i)) continue; const s = i * P.step, [u, v] = spot(s, 0), c = cutAt(u, v); let flags = c ? 1 : 0;
      // Abstand zum Wasser links und rechts, ab dem Rand der Fahrbahn
      let dl = 99, dr = 99; for (let o = HALF + .2; o <= HALF + 5.6 && (dl > 90 || dr > 90); o += .45) { if (dl > 90 && wetAtS(s, -o)) dl = o; if (dr > 90 && wetAtS(s, o)) dr = o; }
      if (c && wetAtS(s, -HALF - 1) && wetAtS(s, HALF + 1)) flags |= 8;
      // Brücke laut Karte und Belag: die nächste Linie, die etwa in Richtung der Strecke läuft
      const a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 1), hu = pmx[b] - pmx[a], hv = pmy[b] - pmy[a], hl = Math.hypot(hu, hv) || 1; let best = 1e9, code = -1;
      for (let k = 0; k < ways.length; k += 6) { const au = ways[k], av = ways[k + 1], eu = ways[k + 2] - au, ev = ways[k + 3] - av, el2 = eu * eu + ev * ev || 1e-12, t = Math.max(0, Math.min(1, ((u - au) * eu + (v - av) * ev) / el2)), d = Math.hypot(u - au - eu * t, v - av - ev * t) * size; if (d > 9) continue; const cos = Math.abs(hu * eu + hv * ev) / hl / Math.sqrt(el2), score = d + (1 - cos) * 7; if (ways[k + 5] && d < 6 && cos > .8) flags |= 2; if (score < best) { best = score; code = ways[k + 4]; } }
      const city = cityS(u, v), land = what(u, v), town = city > .2;
      const surf = bike ? (code === 0 ? 0 : code === 2 || code === 4 ? 3 : code < 0 && city < .15 && (land === 1 || land === 2) ? 3 : 1)
        : code === 0 || code === 6 || code === 3 ? (ST.stone && town ? 2 : 1) : code === 5 || code === 1 ? (town || code === 5 ? (ST.stone ? 2 : 1) : land === 1 ? 4 : 3) : code === 2 ? (wetMark(u, v) ? 5 : land === 1 || high(u, v) > 1400 ? 4 : city > .35 ? (ST.stone ? 2 : 1) : 3) : code === 4 ? (land === 1 ? 4 : 3) : city > .3 ? (ST.stone ? 2 : 1) : land === 1 ? 4 : land === 2 || land === 3 ? 3 : 1;
      const wq = c ? [u, v] : dl < 90 ? spot(s, -dl - .6) : dr < 90 ? spot(s, dr + .6) : null, water = wq ? level(Math.max(0, Math.min(1, wq[0])), Math.max(0, Math.min(1, wq[1]))) : 0, row = [i, 0, water, H(pmx[i], pmy[i]), dl, dr, surf, city, 0, 0, 0, 0, 0, 0];
      if (c) {
        // Wo genau beginnt und endet das Wasser, in der Mitte und an beiden Rändern? Danach richten sich die Widerlager
        if (inTile(i - 1) && !wetC(i - 1)) { flags |= 16; [0, -side, side].forEach((off, k) => { let e = NaN; for (let t = -P.step - (k ? 7 : 0); t <= (k ? 7 : 0); t += .4) if (wetAtS(s + t, off)) { e = t; break; } row[8 + k] = isNaN(e) ? row[8] : e; }); }
        if (inTile(i + 1) && !wetC(i + 1)) { flags |= 32; [0, -side, side].forEach((off, k) => { let e = NaN; for (let t = P.step + (k ? 7 : 0); t >= -(k ? 7 : 0); t -= .4) if (wetAtS(s + t, off)) { e = t; break; } row[11 + k] = isNaN(e) ? row[11] : e; }); }
      }
      row[1] = flags; banks.push(...row); if (wq && i % 3 === 0) pools.push(P.x[i], P.z[i], water, -24);
    }
  }

  // Farbe des Bodens links und rechts der Strecke, aus dem fertigen Bodenbild. Damit gehen Rand und Fahrbahn weich in die Landschaft über. Liegt auf einer Seite Wasser, zählt die andere
  const edge: number[] = [];
  // Farbe des Bodens neben der Strecke. In dichter Stadt ist der Rand gepflastert, das Bodenbild zeigt dort Dächer
  if (touched && pix) { const paved = [gr, gg, gb].map(v => lin(v / 255)); const sp = soilC.getImageData(0, 0, 256, 256).data, soilAt = (u: number, v: number) => { const k = px(u, v, 256); return [lin(sp[k] / 255), lin(sp[k + 1] / 255), lin(sp[k + 2] / 255)]; };
    for (let i = 0; i < P.n; i++) { const u = pmx[i] * N - x, v = pmy[i] * N - y; if (u < 0 || u >= 1 || v < 0 || v >= 1) continue; const a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 1), du = pmx[b] - pmx[a], dv = pmy[b] - pmy[a], l = Math.hypot(du, dv) || 1, off = (HALF + 5.5) / size, pu = u - dv / l * off, pv = v + du / l * off, qu = u + dv / l * off, qv = v - du / l * off, pw = cutAt(pu, pv), qw = cutAt(qu, qv), p = pw ? null : soilAt(pu, pv), q = qw ? null : soilAt(qu, qv), c = cityS(u, v) > .3 ? paved : p && q ? [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2] : p ?? q ?? paved; edge.push(i, c[0], c[1], c[2]); } }

  // Büsche am Straßenrand. Das Gras selbst wächst im Hauptfaden (worldgrass.ts), von hier kommt nur die Auskunft dafür
  const tufts: number[] = [];
  if (touched && j.grass) for (let i = 1; i < P.n - 1; i++) {
    const u0 = pmx[i] * N - x, v0 = pmy[i] * N - y; if (u0 < 0 || u0 >= 1 || v0 < 0 || v0 >= 1) continue;
    const dx = P.x[i + 1] - P.x[i - 1], dz = P.z[i + 1] - P.z[i - 1], l = Math.hypot(dx, dz) || 1, hx = dx / l, hz = dz / l;
    for (let k = 0; k < 1; k++) {
      if (rnd() > .55) continue; const side = rnd() < .5 ? 1 : -1, off = HALF + 2.6 + rnd() ** 1.6 * 20, along = (rnd() - .5) * P.step * 1.4, tx = P.x[i] + hx * along - hz * side * off, tz = P.z[i] + hz * along + hx * side * off, r1 = rnd(), r2 = rnd(), r3 = rnd();
      const la = F.lat0 - tz / F.kz, lo = F.lon0 + tx / F.kx, u = (lo + 180) / 360 * N - x, v = (1 - Math.asinh(Math.tan(la * RAD)) / Math.PI) / 2 * N - y, k2 = what(u, v);
      if (!k2 || k2 > 3 && !green(u, v) || k2 === 3 && r1 < .5 || inWater(u, v) || find(tx, tz, HALF + .35)) continue;
      tufts.push(tx, off < HALF + 4.3 ? P.y[i] - .14 : high(u, v) - .04, tz, .7 + r1 * .9, r2 * 6.283, .9 + r3 * .3);
    }
  }

  // Auskunft für die Wiese: Farbe des Bodens und wo welches Gras wachsen darf. Häuser, Straßen und Wasser bleiben frei, im Wald wächst wenig
  let cover: Uint8Array | null = null;
  if (touched && j.grass) {
    const CS = 512, cc = new OffscreenCanvas(CS, CS).getContext('2d', { willReadFrequently: true })!, pc = new OffscreenCanvas(CS, CS).getContext('2d', { willReadFrequently: true })!, m = CS / size;
    cc.imageSmoothingQuality = 'high'; cc.drawImage(c, 0, 0, CS, CS); pc.fillStyle = '#fff'; pc.fillRect(0, 0, CS, CS); pc.lineCap = pc.lineJoin = 'round'; pc.fillStyle = pc.strokeStyle = '#000';
    for (const hh of all) { const q = CS / hh.e; pc.beginPath(); hh.outer.forEach((pt, i) => i ? pc.lineTo(pt[0] * q, pt[1] * q) : pc.moveTo(pt[0] * q, pt[1] * q)); pc.closePath(); pc.lineWidth = 2.4 * m; pc.stroke(); pc.fill(); }
    for (const { w, p } of painted) { if (!p) continue; wayPath(pc, w, CS); if (w.area) pc.fill('evenodd'); else { pc.lineWidth = (p.wide + 2 * p.walk + 1.6) * m; pc.stroke(); } }
    layer('water', (f, _p, l) => { if (f.type !== 3) return; trace(pc, f, CS / l.extent); pc.lineWidth = 1.6 * m; pc.fill('nonzero'); pc.stroke(); });
    layer('waterway', (f, p, l) => { if (!stream(f, p, l)) return; trace(pc, f, CS / l.extent); pc.lineWidth = ((({ river: 9, canal: 7 } as Record<string, number>)[String(p.class)] ?? 2.2) + 1.2) * m; pc.stroke(); });
    const col = cc.getImageData(0, 0, CS, CS).data, per = pc.getImageData(0, 0, CS, CS).data, rice = (st === 7 || st === 12 || st === 14 || st === 17) && Math.abs(lat) < 41, base = arid || dryLand ? desert(lat, lonT) ? 7 : 3 : 0; cover = new Uint8Array(CS * CS * 4);
    for (let b = 0; b < CS; b++) for (let a = 0; a < CS; a++) {
      const i = (b * CS + a) * 4, u = (a + .5) / CS, v = (b + .5) / CS, ki = px(u, v, 256), w = what(u, v), marsh = kind[ki + 2] > 40 && kind[ki + 2] < 90 && kind[ki] < 30 && kind[ki + 1] < 30, h = high(u, v), town = cityS(u, v);
      const p = per[i] / 255 * (marsh ? .85 : w === 0 ? 0 : w === 1 ? .4 : town > .55 && w !== 2 ? .5 : 1), kd = marsh ? 5 : h > j.tundra ? 4 : h > j.alm ? 1 : w === 3 && rice && h < 900 ? 6 : (w === 2 || w === 4) && town > .12 ? 2 : base;
      cover[i] = col[i]; cover[i + 1] = col[i + 1]; cover[i + 2] = col[i + 2]; cover[i + 3] = Math.round(p * 15) << 4 | kd;
    }
  }

  // Wasser: Art des Gewässers für das Aussehen, und im roten Kanal der Maske der Abstand zum Ufer. Reicht Wasser bis an den Rand der Kachel, zählt auch das Ufer der Nachbarn, sonst gäbe es dort eine Naht
  let wkind: WaterKind | null = null, shore: ((signal: AbortSignal) => Promise<void>) | null = null;
  if (mask) {
    const seed = new Uint8Array(HS * HS); let any = false, rim = false;
    for (let i = 0, k = 0; i < HS * HS; i++, k += 4) { const w = mask[k + 1] < 128 && mask[k + 2] < 128; seed[i] = w ? 0 : 1; if (w) { any = true; const a = i % HS, b = i / HS | 0; if (!a || !b || a === HS - 1 || b === HS - 1) rim = true; } }
    if (any) {
      const d2 = spread(seed, HS), px = size / HS, im = hg.getImageData(0, 0, HS, HS), own = (i: number) => Math.max(0, (Math.sqrt(d2[i]) - .5) * px), code = (d: number) => Math.min(255, Math.round(Math.sqrt(d / 200) * 255));
      for (let i = 0; i < HS * HS; i++) im.data[i * 4] = seed[i] ? 0 : code(own(i));
      // Reicht das Wasser bis an den Rand, zählt auch das Ufer der Nachbarkacheln. Die zu holen dauert, darum wartet die Kachel nicht darauf: die berichtigte Maske kommt nach
      if (rim) shore = async signal => { const CQ = 192, W3 = CQ * 3, q = new OffscreenCanvas(W3, W3).getContext('2d', { willReadFrequently: true })!; q.fillStyle = '#000'; q.fillRect(0, 0, W3, W3);
        const tiles = await Promise.all([-1, 0, 1].flatMap(b => [-1, 0, 1].map(a => (a || b ? vector(`${z}/${((x + a) % N + N) % N}/${y + b}`).catch(() => null) : Promise.resolve(vt)).then(t => [a, b, t] as const)))); if (signal.aborted) return;
        for (const [a, b, t] of tiles) { if (!t) continue; q.save(); q.translate((a + 1) * CQ, (b + 1) * CQ); q.beginPath(); q.rect(0, 0, CQ, CQ); q.clip(); q.fillStyle = '#fff'; q.fillRect(0, 0, CQ, CQ); q.fillStyle = '#000'; const l = t.layers.water; if (l) for (let i = 0; i < l.length; i++) { const ft = l.feature(i); if (ft.type !== 3) continue; trace(q, ft, CQ / l.extent); q.fill('nonzero'); } q.restore(); }
        const qd = q.getImageData(0, 0, W3, W3).data, land = new Uint8Array(W3 * W3); for (let i = 0; i < W3 * W3; i++) land[i] = qd[i * 4] > 127 ? 1 : 0; const c2 = spread(land, W3), cp = size / CQ, at = (a: number, b: number) => Math.sqrt(c2[Math.max(0, Math.min(W3 - 1, b)) * W3 + Math.max(0, Math.min(W3 - 1, a))]);
        const wide = (u: number, v: number) => { const fx = (u + 1) * CQ - .5, fy = (v + 1) * CQ - .5, a = Math.floor(fx), b = Math.floor(fy), s = fx - a, t = fy - b; return Math.max(0, ((at(a, b) * (1 - s) + at(a + 1, b) * s) * (1 - t) + (at(a, b + 1) * (1 - s) + at(a + 1, b + 1) * s) * t - .5) * cp); };
        let changed = false; for (let i = 0; i < HS * HS; i++) { if (seed[i]) continue; const a = i % HS, b = i / HS | 0, e = (Math.min(a, b, HS - 1 - a, HS - 1 - b) + .5) * px, d = own(i); if (d <= e) continue; const v = code(Math.min(d, Math.max(e, wide((a + .5) / HS, (b + .5) / HS)))); if (v !== im.data[i * 4]) { im.data[i * 4] = v; changed = true; } }
        if (!changed) return; const bmp = await createImageBitmap(im, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); if (signal.aborted) { bmp.close(); return; } self.postMessage({ mask: j.id, hole: bmp } satisfies Mask, { transfer: [bmp] }); };
      hg.putImageData(im, 0, 0);
      // Art: nach der größten Fläche laut Karte. Venedig liegt in der Lagune, die die Karte als Meer führt
      const by: Record<string, number> = {}; let canal = 0, river = 0, town = 0; for (let i = 0; i < DG * DG; i++) town += cityCell[i] / (DG * DG);
      layer('water', (f, p, l) => { if (f.type === 3) for (const poly of polygons(f)) by[String(p.class)] = (by[String(p.class)] ?? 0) + Math.abs(area(poly.outer)) / (l.extent / 4096) ** 2; });
      layer('waterway', (f, p) => { if (f.type !== 2) return; let len = 0; for (const r of f.loadGeometry()) for (let i = 1; i < r.length; i++) len += Math.hypot(r[i].x - r[i - 1].x, r[i].y - r[i - 1].y); if (p.class === 'canal') canal += len; else if (p.class === 'river') river += len; });
      const top = Object.entries(by).sort((a, b) => b[1] - a[1])[0], k = top?.[0] ?? 'river', m2 = (top?.[1] ?? 0) / 4096 ** 2 * size * size;
      // Klares, türkises Wasser nur im Gebirge und im Norden. Seen in der Stadt sind trüb, Venedig hat überall Kanalwasser, auch wo die Karte die Lagune als See führt
      const alpine = H((x + .5) / N, (y + .5) / N) > 600 || st === 4 || st === 6 || st === 20 || st === 21;
      wkind = st === 2 ? 'kanal' : k === 'ocean' ? town > .3 ? 'hafen' : 'meer' : k === 'dock' ? 'hafen' : k === 'river' ? canal > river ? 'kanal' : 'fluss' : k === 'lake' ? alpine ? 'see' : town > .2 ? 'hafen' : m2 < 15000 && !rim ? 'teich' : 'see' : 'teich';
      // Grachten im Nordwesten Europas sind dunkel und braun-grün, nicht jadegrün wie in Venedig
      if (wkind === 'kanal' && st === 5) wkind = 'fluss';
    }
  }
  // Scharfe Luftbilder entlang der Strecke, wo es freie gibt: sie kommen nach, damit die Kachel nicht auf sie wartet. Ihr Farbton wird an das Satellitenbild angeglichen, zum Rand des Streifens laufen sie weich aus
  const pl = touched && baseTone ? plan({ z, x, y }, pll, j.tier as Tier) : null;
  const sharpMore = pl ? async () => { const ac = new AbortController(); live.set(j.id, ac);
    try { const made = await composeAll(pl, AIR, { signal: ac.signal, path: pll, base: baseTone }); if (ac.signal.aborted) return; const list: Sharp['list'] = [], used = new Set<string>(), got: { u0: number; v0: number; span: number; w: number; d: Uint8ClampedArray }[] = [], snowy = !!baseTone && .3 * baseTone.m[0] + .59 * baseTone.m[1] + .11 * baseTone.m[2] > 165;
      for (let i = 0; i < made.length; i++) { const m = made[i]; if (!m) continue; const p = pl.list[i], q = (m.canvas as OffscreenCanvas).getContext('2d') as OffscreenCanvasRenderingContext2D, im = q.getImageData(0, 0, m.canvas.width, m.canvas.height);
        // Heller Kies, Sandbänke und überstrahlte Dächer im Luftbild sind kein Schnee: wo das Satellitenbild keinen zeigt, bleiben sie unter der Helligkeit, ab der der Boden als Schnee gilt
        if (!snowy) { const d = im.data; for (let o = 0; o < d.length; o += 4) { const l = .3 * d[o] + .59 * d[o + 1] + .11 * d[o + 2]; if (l > 176) { const k = 176 / l; d[o] *= k * 1.02; d[o + 1] *= k; d[o + 2] *= k * .95; } } }
        got.push({ u0: p.u0, v0: p.v0, span: p.span, w: m.canvas.width, d: im.data }); const tex = await createImageBitmap(im, { premultiplyAlpha: 'none' }); list.push({ tex, u0: p.u0, v0: p.v0, span: p.span }); m.used.forEach(u => used.add(u)); }
      if (ac.signal.aborted) { list.forEach(l => l.tex.close()); return; }
      // Farbe für den Randstreifen aus dem scharfen Bild, gemittelt über ein paar Meter, nur wo es voll deckt
      const tint: number[] = [], look = (u: number, v: number): number[] | null => { for (const q of got) { const fu = (u - q.u0) / q.span, fv = (v - q.v0) / q.span; if (fu < 0 || fu >= 1 || fv < 0 || fv >= 1) continue; const cx = Math.floor(fu * q.w), cy = Math.floor(fv * q.w); let r = 0, g = 0, b = 0, n = 0; for (let dy = -6; dy <= 6; dy += 3) for (let dx = -6; dx <= 6; dx += 3) { const X = cx + dx, Y = cy + dy; if (X < 0 || Y < 0 || X >= q.w || Y >= q.w) continue; const o = (Y * q.w + X) * 4; if (q.d[o + 3] < 250) continue; r += lin(q.d[o] / 255); g += lin(q.d[o + 1] / 255); b += lin(q.d[o + 2] / 255); n++; } if (n >= 12) return [r / n, g / n, b / n]; } return null; };
      for (let i = 0; i < P.n; i++) { const u = pmx[i] * N - x, v = pmy[i] * N - y; if (u < 0 || u >= 1 || v < 0 || v >= 1 || cityS(u, v) > .3) continue; const a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 1), du = pmx[b] - pmx[a], dv = pmy[b] - pmy[a], l = Math.hypot(du, dv) || 1, off = (HALF + 5.5) / size, pu = u - dv / l * off, pv = v + du / l * off, qu = u + dv / l * off, qv = v - du / l * off, p = cutAt(pu, pv) ? null : look(pu, pv), q = cutAt(qu, qv) ? null : look(qu, qv), c = p && q ? [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2] : p ?? q; if (c) tint.push(i, c[0], c[1], c[2]); }
      if (list.length) self.postMessage({ sharp: j.id, list, used: [...used], edge: Float32Array.from(tint) } satisfies Sharp, { transfer: list.map(l => l.tex) }); }
    catch { /* ohne scharfe Bilder bleibt das Satellitenbild */ } finally { live.delete(j.id); } } : undefined;
  // Was nachkommt: erst die Maske mit dem Ufer der Nachbarn, dann die scharfen Luftbilder
  const more = sharpMore || shore ? async () => { if (shore) { const ac = new AbortController(); live.set(j.id, ac); try { await shore(ac.signal); } catch { /* dann bleibt der Uferabstand aus der eigenen Kachel */ } finally { live.delete(j.id); } if (ac.signal.aborted) return; } await sharpMore?.(); } : undefined;
  const out = c.transferToImageBitmap(), cutout = touched || hasWater ? hole.transferToImageBitmap() : null, houses = B.idx.length ? B.flat() : null, roofs = T.idx.length ? T.flat() : null, parts = [WP, TR, GL, FR, BK, ...FA, ME].map(b => b.idx.length ? b.flat() : null), trees: [Float32Array, Float32Array] = [Float32Array.from(firs), Float32Array.from(leafy)], grass = Float32Array.from(tufts);
  return [{ id: j.id, ok: true, n, pos, norm, tex: out, hole: cutout, houses, roofs, parts, pools: Float32Array.from(pools), drop, banks: Float32Array.from(banks), trees, bushes: grass, cover, hero: Float32Array.from(hero), edge: Float32Array.from(edge), marks: K.idx.length ? K.flat() : null, block, sharp: !!more, net, water: wkind, arid, style: st }, [pos.buffer, norm.buffer, out, ...(cutout ? [cutout] : []), ...(drop ? [drop.buffer] : []), ...[houses, roofs, ...parts].flatMap(h => h ? [h.pos.buffer, h.norm.buffer, h.uv.buffer, h.col.buffer, h.idx.buffer] : []), trees[0].buffer, trees[1].buffer, grass.buffer, ...(cover ? [cover.buffer] : []), ...(block ? [block.buffer] : []), ...(net ? [net.mouths.buffer, ...net.sheets.flatMap(q => [q.pos.buffer, q.norm.buffer, q.uv.buffer, q.road.buffer, q.col.buffer, q.idx.buffer])] : [])], more];
}

/** Ferne Berge: grobes Gelände mit dem Satellitenbild als Farbe */
async function far(j: Job): Promise<[Done, Transferable[]]> {
  const { z, x, y, n } = j, N = 2 ** z, [H, sat] = await Promise.all([sampler(z - 1, (x - 1 / n) / N, (y - 1 / n) / N, (x + 1 + 1 / n) / N, (y + 1 + 1 / n) / N), photo(`${z}/${x}/${y}`).catch(() => null)]);
  const G = n + 3, hs = new Float32Array(G * G), xs = new Float64Array(G), zs = new Float64Array(G);
  for (let i = 0; i < G; i++) { xs[i] = lx((x + (i - 1) / n) / N); zs[i] = lz((y + (i - 1) / n) / N); }
  for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) hs[b * G + a] = H((x + (a - 1) / n) / N, (y + (b - 1) / n) / N);
  const pos = new Float32Array((n + 1) ** 2 * 3), norm = new Float32Array((n + 1) ** 2 * 3);
  for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) { const k = (b * (n + 1) + a) * 3, i = (b + 1) * G + a + 1, nx = -(hs[i + 1] - hs[i - 1]) / (xs[a + 2] - xs[a]), nz = -(hs[i + G] - hs[i - G]) / (zs[b + 2] - zs[b]), l = Math.hypot(nx, 1, nz); pos[k] = xs[a + 1]; pos[k + 1] = hs[i]; pos[k + 2] = zs[b + 1]; norm[k] = nx / l; norm[k + 1] = 1 / l; norm[k + 2] = nz / l; }
  const c = new OffscreenCanvas(256, 256), g = c.getContext('2d')!;
  if (sat) { const q = new OffscreenCanvas(16, 16).getContext('2d', { willReadFrequently: true })!, latF = latOf((y + .5) / N); q.drawImage(sat, 0, 0, sat.width, sat.height, 0, 0, 16, 16); const dry = dryPic(q.getImageData(0, 0, 16, 16).data, latF) || desert(latF, (x + .5) / N * 360 - 180); if (!dry && 'filter' in g) g.filter = FILTER; g.drawImage(dry ? dryDraw(sat) : sat, 0, 0, sat.width, sat.height, 0, 0, 256, 256); } else { g.fillStyle = '#7f9468'; g.fillRect(0, 0, 256, 256); }
  const out = c.transferToImageBitmap();
  return [{ id: j.id, ok: true, n, pos, norm, tex: out, hole: null, houses: null, roofs: null, parts: [], pools: new Float32Array(0), drop: null, banks: new Float32Array(0), trees: [new Float32Array(0), new Float32Array(0)], bushes: new Float32Array(0), cover: null, hero: new Float32Array(0), edge: new Float32Array(0), marks: null, block: null, sharp: false, net: null, water: null, arid: false, style: 0 }, [pos.buffer, norm.buffer, out]];
}

self.onmessage = async (e: MessageEvent<Init | Job | Drop>) => {
  const m = e.data;
  if (m.type === 'init') {
    F = m.frame; P = m.path; HALF = m.half; find = finder(P); pmx = new Float64Array(P.n); pmy = new Float64Array(P.n); pll = new Float64Array(P.n * 2);
    for (let i = 0; i < P.n; i++) { const la = F.lat0 - P.z[i] / F.kz, lo = F.lon0 + P.x[i] / F.kx; pll[i * 2] = la; pll[i * 2 + 1] = lo; pmx[i] = (lo + 180) / 360; pmy[i] = (1 - Math.asinh(Math.tan(la * RAD)) / Math.PI) / 2; }
    return;
  }
  if (m.type === 'drop') { live.get(m.id)?.abort(); return; }
  try { const [d, t, more] = await (m.kind === 'near' ? near(m) : far(m)) as [Done, Transferable[], (() => Promise<void>)?]; self.postMessage(d, { transfer: t }); void more?.(); }
  catch { self.postMessage({ id: m.id, ok: false } satisfies Done); }
};

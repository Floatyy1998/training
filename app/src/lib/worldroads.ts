// Straßennetz der 3D-Welt: aus den Wegen der Karte werden Fahrbahnen, Gehwege, Bordsteine, Feldwege und Gleise, die genau auf dem Gelände liegen.
// Läuft im Hintergrund-Faden: nur Zahlenfelder hinein und hinaus, kein three.js. Die Materialien dazu stehen in worldroadlook.ts.
import earcut from 'earcut';
import type { Tier } from './worldtier';

/** Ein Weg aus der Karte in Metern der Welt (x nach Osten, z nach Süden) */
export type Way = { cls: string; sub: string; service: string; unpaved: boolean; bridge: boolean; oneway: boolean; ramp: boolean; /** Fläche statt Linie: Plätze und Fußgängerzonen */ area: boolean; /** x, z; bei Flächen erst der äußere Ring, dann die Löcher */ pts: Float32Array; /** Flächen: Anfang jedes Lochs als Punktnummer */ holes: number[] };
/** Gelände der Kachel, genau wie es gezeichnet wird: (n+1)² Punkte, je Feld zwei Dreiecke mit der Schräge von oben rechts nach unten links */
export type Terrain = { n: number; pos: Float32Array; norm: Float32Array };
export type RoutePath = { step: number; n: number; x: Float32Array; y: Float32Array; z: Float32Array };
/** Belag: 0 Asphalt, 1 alter Asphalt, 2 Gehwegplatten, 3 Kopfsteinpflaster, 4 große Steinplatten, 5 Kies und Erde, 6 Klinkerpflaster, 7 Bordstein, 8 Schotter, 9 Stahl */
export const MATS = ['asphalt', 'asphalt_alt', 'platten', 'pflaster', 'steinplatten', 'kies', 'klinker', 'bord', 'schotter', 'stahl'] as const;
/** Art der Fläche: 0 liegt auf dem Boden auf (später Gezeichnetes überdeckt Früheres, so wachsen Kreuzungen zusammen), 1 wie 0 mit weichem Rand (Feld- und Fußwege), 2 erhaben und fest (Gehweg, Bordstein, Gleisbett) */
/** Art einer Fläche: 0 liegt auf, 1 liegt auf mit weichem Rand, 2 erhaben, 3 liegt über dem Band der Strecke (Zebrastreifen, Haltelinie) */
export type Kind = 0 | 1 | 2 | 3;
export type Sheet = { mat: number; kind: Kind; pos: Float32Array; norm: Float32Array; /** Lage in Metern ab `origin`, für den Belag */ uv: Float32Array; /** quer 0..1, längs in Metern, Zeile der Markierung (-1 keine), Abnutzung 0..1 */ road: Float32Array; col: Float32Array; idx: Uint32Array };
export type RoadsIn = {
  ways: Way[]; terrain: Terrain; /** Strecke der Fahrt, null in der Werkstatt ohne Strecke */ path: RoutePath | null; /** halbe Breite der Fahrbahn der Strecke */ half: number;
  /** Höhe, um die das Band der Strecke über ihrer Mittellinie liegt (ribbon in worldgeo.ts: 0,06) */ routeLift?: number;
  /** Stil der Gegend aus worldstyle.ts */ style: number; lat: number; lon: number; tier: Tier;
  /** Wie dicht bebaut ist es hier, 0 bis 1 */ built?: (x: number, z: number) => number; /** Liegt hier Wasser? Dort endet die Straße, die Brücke baut jemand anders */ wet?: (x: number, z: number) => boolean;
};
export type RoadsOut = { sheets: Sheet[]; /** Ursprung der uv-Werte */ origin: [number, number]; /** Stellen der Strecke, an denen Straße anschließt: Punktnummer * 2 + Seite (0 links, 1 rechts). Dort darf kein Grasrand liegen */ mouths: Int32Array; km: number; tris: number };

/** Wie weit um die Strecke gebaut wird, je Grafikstufe: Fahrbahnen, Gehwege mit Bordstein, Zebrastreifen, Schienen als Körper */
export const REACH: Record<Tier, { road: number; walk: number; zebra: boolean; rails: boolean }> = { 0: { road: 0, walk: 0, zebra: false, rails: false }, 1: { road: 70, walk: 0, zebra: false, rails: false }, 2: { road: 140, walk: 60, zebra: true, rails: false }, 3: { road: 260, walk: 130, zebra: true, rails: true } };
/** Höhe über dem Gelände, damit nichts flimmert, und Höhe des Bordsteins */
export const LIFT = .03, KERB = .13;
/** Markierungen: Zeilen im Bild aus worldroadlook.ts. 0 Mittellinie gestrichelt und Randlinien, 1 nur Mittellinie, 2 Einbahn zwei Spuren, 3 Einbahn drei Spuren, 4 doppelte Mittellinie und Rand, 5 nur Randlinien, 6 Zebrastreifen, 7 Schwellen und Schienen */
export const ROWS = 8, EDGE_U = .035;

type TileFeature = { type: number; properties: Record<string, unknown>; loadGeometry(): { x: number; y: number }[][] };
type TileLayer = { length: number; extent: number; feature(i: number): TileFeature };
/** Liest die Wege einer Kartenkachel. X und Z rechnen den Anteil 0..1 in der Kachel in Meter um. Tunnel, Fähren, Seilbahnen, Baustellen und alles unter der Erde bleiben weg */
export function waysOf(l: TileLayer | undefined, X: (u: number) => number, Z: (v: number) => number): Way[] {
  const out: Way[] = []; if (!l) return out;
  for (let i = 0; i < l.length; i++) {
    const f = l.feature(i), p = f.properties, cls = String(p.class ?? ''), sub = String(p.subclass ?? '');
    if (p.brunnel === 'tunnel' || p.indoor || Number(p.layer ?? 0) < 0 || Number(p.level ?? 0) < 0 || /_construction$|^(ferry|aerialway|pier|bridge|cable_car|gondola)$/.test(cls) || /^(corridor|platform|subway|funicular|monorail)$/.test(sub)) continue;
    const base = { cls, sub, service: String(p.service ?? ''), unpaved: p.surface === 'unpaved', bridge: p.brunnel === 'bridge', oneway: !!p.oneway, ramp: !!p.ramp }, e = l.extent, rings = f.loadGeometry();
    if (f.type === 2) { for (const r of rings) { if (r.length < 2) continue; const pts = new Float32Array(r.length * 2); r.forEach((q, k) => { pts[k * 2] = X(q.x / e); pts[k * 2 + 1] = Z(q.y / e); }); out.push({ ...base, area: false, pts, holes: [] }); } continue; }
    if (f.type !== 3 || cls !== 'path') continue;
    // Flächen: Ringe mit dem Drehsinn des ersten sind Außenränder, die anderen Löcher darin
    const area = (r: { x: number; y: number }[]) => { let a = 0; for (let k = 0, j = r.length - 1; k < r.length; j = k++) a += (r[j].x - r[k].x) * (r[j].y + r[k].y); return a; };
    let cur: number[] | null = null, holes: number[] = []; const sign = rings.length ? Math.sign(area(rings[0])) : 1, flush = () => { if (cur && cur.length >= 6) out.push({ ...base, area: true, pts: Float32Array.from(cur), holes }); };
    for (const r of rings) { if (r.length < 3) continue; if (Math.sign(area(r)) === sign || !cur) { flush(); cur = []; holes = []; } else holes.push(cur.length / 2); for (const q of r) cur.push(X(q.x / e), Z(q.y / e)); }
    flush();
  }
  return out;
}

/** Was in einer Gegend üblich ist: Linksverkehr, gelbe Mittellinien, Breiten, Beläge */
export type Rules = { left: boolean; yellow: boolean; wide: number; narrow: number; /** Belag der Gehwege */ walk: number; walkTint: Rgb; /** Gehweg auch an Nebenstraßen */ minorWalk: boolean; /** Belag von Fußgängerzonen und Plätzen */ plaza: number; /** Belag enger Altstadtstraßen, -1: Asphalt */ lane: number; /** Nebenstraßen ohne Asphalt, wo wenig gebaut ist */ dirt: boolean; dirtTint: Rgb; /** weiße Seitenlinien an Wohnstraßen (Japan) */ sideLines: boolean; /** Nebenstraßen aus altem, rissigem Asphalt */ old: boolean; /** rote Radwege */ redCycle: boolean };
type Rgb = [number, number, number];
export function drivesLeft(lat: number, lon: number) {
  const b = (a0: number, a1: number, o0: number, o1: number) => lat >= a0 && lat <= a1 && lon >= o0 && lon <= o1;
  if (b(49.9, 61, -11, 1.45) || b(51, 61, -11, 1.8)) return true;                                                             // Großbritannien, Irland
  if (b(24, 46, 122.9, 146) && !(lat > 33.2 && lon < 129.4) && !(lat > 39 && lon < 139.3)) return true;                      // Japan
  if (b(5.5, 35.5, 61, 92.6) && !(lat > 29.5 && lon < 66) && !(lat > 30.5 && lon > 78)) return true;                         // Indien, Pakistan, Nepal, Bangladesch, Sri Lanka
  if (b(5.6, 20.5, 97.3, 102.5) || b(14.3, 18.4, 102.5, 105.6)) return true;                                                 // Thailand
  if (b(-11, 7.5, 95, 141) && !(lat > 4.5 && lon > 119.4)) return true;                                                      // Malaysia, Singapur, Indonesien
  if (b(-48, -9.5, 112, 180) || b(-11.7, -1, 141, 156) || b(22.1, 22.6, 113.5, 114.5)) return true;                          // Australien, Neuseeland, Papua-Neuguinea, Hongkong
  if (b(-35, -17.8, 11, 41) || (b(-17.8, -8, 22, 41) && !(lon < 28.5 && lat > -12)) || (b(-11.8, 5, 29, 42) && !b(-4.5, -1, 28.9, 30.9))) return true; // südliches und östliches Afrika
  return b(34.5, 35.7, 32.2, 34.6) || b(35.8, 36.1, 14.1, 14.6) || b(17.7, 18.6, -78.4, -76.1) || b(10, 11.4, -62, -60.4) || b(1, 8.6, -61.4, -53.9); // Zypern, Malta, Jamaika, Trinidad, Guyana
}
export function rulesOf(style: number, lat: number, lon: number): Rules {
  const americas = lon > -170 && lon < -30 && lat > -57 && lat < 72, norway = lat > 57.9 && lat < 71.4 && lon > 4.4 && (lon < 12.6 || lat > 68.3) && lon < 31.2;
  const r: Rules = { left: drivesLeft(lat, lon), yellow: americas || norway, wide: 1, narrow: 1, walk: 2, walkTint: [1, 1, 1], minorWalk: true, plaza: 2, lane: -1, dirt: false, dirtTint: [1, 1, 1], sideLines: false, old: [9, 10, 13, 16, 17, 18, 19, 20, 21].includes(style), redCycle: false };
  switch (style) {
    case 1: case 3: r.narrow = .85; r.plaza = 4; r.lane = 3; r.walk = 4; r.walkTint = [1.12, 1.1, 1.05]; break;                  // Mittelmeer, Kykladen
    case 2: r.narrow = .8; r.plaza = 4; r.lane = 4; r.walk = 4; break;                                                          // Venedig
    case 0: case 4: case 16: r.plaza = 3; break;                                                                               // Mitteleuropa, Alpen, Osteuropa
    case 5: r.plaza = 6; r.lane = 6; r.walk = 6; r.redCycle = !r.left; break;                                                   // Nordwesteuropa: Klinker, rote Radwege
    case 6: r.plaza = 3; r.redCycle = lon > 7.5 && lon < 15.5 && lat < 58; break;                                               // Norden
    case 15: r.plaza = 3; r.walk = 1; r.walkTint = [1.18, 1.18, 1.2]; break;                                                   // Paris: Gehwege aus Asphalt
    case 7: r.narrow = .78; r.minorWalk = false; r.sideLines = true; break;                                                     // Japan
    case 14: r.narrow = .72; r.minorWalk = false; r.plaza = 4; r.lane = 4; r.sideLines = true; break;                           // Japan, alte Viertel
    case 8: r.wide = 1.15; r.narrow = americas ? 1.45 : 1.2; r.walkTint = [1.35, 1.35, 1.3]; break;                             // Nordamerika, Australien: breite Wohnstraßen, helle Betonplatten
    case 12: r.walkTint = [1.15, 1.13, 1.08]; break;
    case 13: r.walkTint = [1.2, 1.18, 1.12]; r.lane = 3; r.plaza = 3; break;                                                    // Lateinamerika
    case 9: case 17: case 18: r.minorWalk = false; r.dirt = true; r.dirtTint = [1.1, .86, .68]; break;                          // Tropen, Südostasien, Südasien
    case 19: r.minorWalk = false; r.dirt = true; r.dirtTint = [1.22, .74, .5]; break;                                           // Afrika: rote Erde
    case 10: r.minorWalk = false; r.dirt = true; r.dirtTint = [1.25, 1.1, .84]; r.plaza = 4; r.lane = 4; break;                 // Wüste
    case 20: case 21: r.narrow = .85; r.minorWalk = false; r.dirt = true; r.dirtTint = [1.05, .92, .78]; r.plaza = 3; r.lane = 3; break; // Anden, Himalaya
  }
  return r;
}

/** Was aus einem Weg wird. half: halbe Breite, row: Markierung, wear: Abnutzung, walk: Gehwegbreite je Seite, prio: Reihenfolge beim Zeichnen, hard: Fahrbahn, an der Gehwege enden */
export type Spec = { half: number; mat: number; kind: 0 | 1 | 2; row: number; wear: number; walk: number; prio: number; hard: boolean; tint: Rgb; rail: 0 | 1 | 2 };
/** Älterer Asphalt ist heller und eine Spur wärmer als frischer */
const AGED: Rgb = [1.3, 1.29, 1.25];
const MAIN: Record<string, [oneway: number, both: number, walk: number, prio: number]> = { motorway: [5.75, 7.5, 0, 9], trunk: [4.2, 6, 0, 8], primary: [3.6, 5, 3, 7], secondary: [3.3, 4.25, 2.6, 6], tertiary: [2.6, 3.5, 2.2, 5], busway: [3.2, 3.5, 0, 5], raceway: [4.5, 4.5, 0, 5] };
export function specOf(w: Way, R: Rules, city: number): Spec | null {
  const s: Spec = { half: 1, mat: 0, kind: 0, row: -1, wear: 0, walk: 0, prio: 1, hard: false, tint: [1, 1, 1], rail: 0 }, town = city >= .4, dense = city >= .62;
  if (w.area) { if (w.sub !== 'pedestrian' && w.sub !== 'footway') return null; s.mat = R.plaza; s.prio = 0; return s; }
  const m = MAIN[w.cls];
  if (m) {
    s.half = (w.oneway ? m[0] : m[1]) * R.wide * (w.ramp ? .8 : 1); s.walk = town ? m[2] : 0; s.prio = m[3]; s.hard = true; s.wear = 1;
    s.row = w.cls === 'motorway' ? (w.oneway ? 3 : 4) : w.cls === 'trunk' ? (w.oneway ? 2 : 4) : w.cls === 'raceway' ? 5 : w.oneway ? (w.cls === 'tertiary' || w.ramp ? -1 : 2) : town ? 1 : 0;
    return s;
  }
  if (w.cls === 'minor') {
    s.half = (w.oneway ? 2.1 : 2.8) * R.narrow; s.prio = 4; s.hard = true; s.wear = .8; s.mat = R.old ? 1 : 0; if (!R.old) s.tint = AGED; s.walk = town && R.minorWalk ? 1.7 : 0;
    if (dense && R.lane >= 0) { s.mat = R.lane; s.wear = .25; s.tint = [1, 1, 1]; } else if ((w.unpaved || (R.dirt && !town)) && !dense) { s.mat = 5; s.kind = 1; s.wear = 0; s.tint = R.dirtTint; s.walk = 0; } else if (R.sideLines && !w.oneway && s.half >= 2) s.row = 5;
    return s;
  }
  if (w.cls === 'service') { s.half = w.service === 'parking_aisle' ? 2.75 : w.service === 'alley' ? 1.5 : w.service === 'driveway' ? 1.4 : 1.7; s.prio = 3; s.hard = true; s.wear = .5; s.mat = R.old ? 1 : 0; if (!R.old) s.tint = AGED; if (w.unpaved) { s.mat = 5; s.kind = 1; s.wear = 0; s.tint = R.dirtTint; } else if (dense && R.lane >= 0) { s.mat = R.lane; s.wear = .2; s.tint = [1, 1, 1]; } return s; }
  if (w.cls === 'track') { s.half = w.unpaved ? 1.3 : 1.5; s.prio = 2; if (w.unpaved || !town) { s.mat = 5; s.kind = 1; s.tint = R.dirtTint; } else { s.mat = R.old ? 1 : 0; if (!R.old) s.tint = AGED; s.wear = .4; } return s; }
  if (w.cls === 'rail' || w.cls === 'transit') { const tram = w.sub === 'tram'; s.half = tram ? .95 : 1.6; s.mat = tram ? 0 : 8; s.kind = tram ? 0 : 2; s.row = tram ? -1 : 7; s.prio = 10; s.rail = tram ? 2 : 1; return s; }
  if (w.cls !== 'path') return null;
  switch (w.sub) {
    case 'pedestrian': s.half = (dense ? 3 : 2.2) * (R.narrow < .85 ? .6 : 1); s.mat = R.plaza; s.prio = 2; s.hard = true; break;
    case 'cycleway': s.half = 1.2; s.mat = 0; s.wear = .3; s.prio = 2; if (R.redCycle) s.tint = [1.5, .62, .5]; if (w.unpaved) { s.mat = 5; s.kind = 1; s.tint = R.dirtTint; } break;
    case 'steps': s.half = 1; s.mat = 4; s.prio = 1; break;
    case 'footway': s.half = town ? 1.1 : .9; s.prio = 1; if (w.unpaved || !town) { s.mat = 5; s.kind = 1; s.tint = R.dirtTint; } else s.mat = R.lane === 4 ? 4 : R.walk; break;
    default: s.half = w.sub === 'bridleway' ? .8 : .6; s.prio = 1; s.mat = 5; s.kind = 1; s.tint = R.dirtTint; if (!w.unpaved && town) { s.mat = R.walk; s.kind = 0; s.half = .9; s.tint = [1, 1, 1]; }
  }
  return s;
}

// ---------- Vielecke: x, z, quer, längs, Hub, Höhe der Strecke (NaN: Höhe kommt vom Gelände) ----------
const N = 6;
/** Behält den Teil mit nx*x + nz*z >= c */
function cut(p: number[], nx: number, nz: number, c: number): number[] {
  const n = p.length / N, out: number[] = []; if (!n) return out;
  let da = nx * p[(n - 1) * N] + nz * p[(n - 1) * N + 1] - c;
  for (let i = 0; i < n; i++) {
    const o = i * N, bx = p[o], bz = p[o + 1], db = nx * bx + nz * bz - c;
    if ((da >= 0) !== (db >= 0)) { const t = da / (da - db), q = ((i + n - 1) % n) * N; for (let k = 0; k < N; k++) out.push(p[q + k] + (p[o + k] - p[q + k]) * t); }
    if (db >= 0) for (let k = 0; k < N; k++) out.push(p[o + k]);
    da = db;
  }
  return out.length >= 3 * N ? out : [];
}
const hash = (a: number, b: number) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };

class Buf {
  pos: number[] = []; norm: number[] = []; uv: number[] = []; road: number[] = []; col: number[] = []; idx: number[] = [];
  constructor(public mat: number, public kind: Kind) {}
  sheet(): Sheet { return { mat: this.mat, kind: this.kind, pos: Float32Array.from(this.pos), norm: Float32Array.from(this.norm), uv: Float32Array.from(this.uv), road: Float32Array.from(this.road), col: Float32Array.from(this.col), idx: Uint32Array.from(this.idx) }; }
}

/** Beläge mit Verlegerichtung: auf Wegen liegen ihre Reihen quer zum Weg statt nach Norden ausgerichtet */
const LAID = [false, false, true, true, true, false, true, true, false, false];
/** Baut das Straßennetz einer Kachel. Stufe 0 baut nichts. */
export function roads(I: RoadsIn): RoadsOut {
  const reach = REACH[I.tier], T = I.terrain, n = T.n, row = (n + 1) * 3, x0 = T.pos[0], x1 = T.pos[n * 3], z0 = T.pos[2], z1 = T.pos[n * row + 2], dx = (x1 - x0) / n;
  const origin: [number, number] = [Math.floor(x0 / 12) * 12, Math.floor(z0 / 12) * 12], empty: RoadsOut = { sheets: [], origin, mouths: new Int32Array(0), km: 0, tris: 0 };
  if (!reach.road || !I.ways.length) return empty;
  const zs = new Float64Array(n + 1); for (let b = 0; b <= n; b++) zs[b] = T.pos[b * row + 2];
  const colOf = (x: number) => Math.max(0, Math.min(n - 1, Math.floor((x - x0) / dx))), rowOf = (z: number) => { let b = Math.max(0, Math.min(n - 1, Math.floor((z - z0) / (z1 - z0) * n))); while (b > 0 && z < zs[b]) b--; while (b < n - 1 && z > zs[b + 1]) b++; return b; };
  const hgt = (a: number, b: number) => T.pos[b * row + a * 3 + 1];
  /** Höhe genau auf der gezeichneten Fläche */
  const ground = (x: number, z: number) => { const a = colOf(x), b = rowOf(z), s = Math.max(0, Math.min(1, (x - (x0 + a * dx)) / dx)), t = Math.max(0, Math.min(1, (z - zs[b]) / (zs[b + 1] - zs[b]))); return s + t <= 1 ? hgt(a, b) + s * (hgt(a + 1, b) - hgt(a, b)) + t * (hgt(a, b + 1) - hgt(a, b)) : hgt(a + 1, b + 1) + (1 - s) * (hgt(a, b + 1) - hgt(a + 1, b + 1)) + (1 - t) * (hgt(a + 1, b) - hgt(a + 1, b + 1)); };
  const R = rulesOf(I.style, I.lat, I.lon), built = I.built ?? (() => 0), wet = I.wet ?? (() => false);

  // Strecke: schnelles Finden des nächsten Stücks
  const P = I.path, HALF = I.half, TOP = (I.routeLift ?? .06) - .025, RAMP = 9, CELL = 24, pcell = new Map<number, number[]>(), pkey = (cx: number, cz: number) => cx * 73856093 ^ cz * 19349663;
  if (P) for (let i = 0; i < P.n; i++) { if (P.x[i] < x0 - 300 || P.x[i] > x1 + 300 || P.z[i] < z0 - 300 || P.z[i] > z1 + 300) continue; const k = pkey(Math.floor(P.x[i] / CELL), Math.floor(P.z[i] / CELL)); let l = pcell.get(k); if (!l) pcell.set(k, l = []); l.push(i); }
  const hit = { d: Infinity, i: 0, y: 0, tx: 1, tz: 0, side: 1, qx: 0, qz: 0 };
  /** Nächster Punkt der Strecke im Umkreis r (höchstens 24 m genau, darüber nur grob): Abstand, Höhe, Richtung, Seite */
  const near = (x: number, z: number, r: number) => {
    if (!P) return false; const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL), span = Math.ceil(r / CELL); let best = -1, bd = r * r;
    for (let a = -span; a <= span; a++) for (let b = -span; b <= span; b++) { const l = pcell.get(pkey(cx + a, cz + b)); if (l) for (const i of l) { const d = (P.x[i] - x) ** 2 + (P.z[i] - z) ** 2; if (d < bd) { bd = d; best = i; } } }
    if (best < 0) return false; hit.d = Infinity;
    for (const i of [best - 1, best]) { if (i < 0 || i >= P.n - 1) continue; const ax = P.x[i], az = P.z[i], ex = P.x[i + 1] - ax, ez = P.z[i + 1] - az, l2 = ex * ex + ez * ez || 1, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / l2)), qx = ax + ex * t, qz = az + ez * t, d = Math.hypot(x - qx, z - qz);
      if (d < hit.d) { const l = Math.sqrt(l2); hit.d = d; hit.i = i; hit.y = P.y[i] + (P.y[i + 1] - P.y[i]) * t; hit.tx = ex / l; hit.tz = ez / l; hit.qx = qx; hit.qz = qz; hit.side = (x - qx) * -hit.tz + (z - qz) * hit.tx >= 0 ? 1 : -1; } }
    return hit.d < Infinity;
  };
  // Grobe Entfernung zur Strecke in einem 32-m-Raster, als untere Schranke: spart die genaue Suche fast überall
  const GC = 32, gx0 = x0 - 320, gz0 = z0 - 320, gw = Math.ceil((x1 - x0 + 640) / GC), gh = Math.ceil((z1 - z0 + 640) / GC), coarse = new Float32Array(gw * gh).fill(1e9);
  if (P) for (let i = 0; i < P.n; i++) { const ca = Math.floor((P.x[i] - gx0) / GC), cb = Math.floor((P.z[i] - gz0) / GC); if (ca < -10 || cb < -10 || ca >= gw + 10 || cb >= gh + 10) continue; for (let a = Math.max(0, ca - 10); a <= Math.min(gw - 1, ca + 10); a++) for (let b = Math.max(0, cb - 10); b <= Math.min(gh - 1, cb + 10); b++) { const d = Math.hypot(gx0 + (a + .5) * GC - P.x[i], gz0 + (b + .5) * GC - P.z[i]), k = b * gw + a; if (d < coarse[k]) coarse[k] = d; } }
  const rough = (x: number, z: number) => { if (!P) return 0; const a = Math.floor((x - gx0) / GC), b = Math.floor((z - gz0) / GC); return a < 0 || b < 0 || a >= gw || b >= gh ? 1e9 : Math.max(0, coarse[b * gw + a] - 23); };

  // Wege vorbereiten: Art, Breite, Punkte in kurzen Schritten
  type Line = { w: Way; s: Spec; id: number; x: number[]; z: number[]; d: number[]; nx: number[]; nz: number[]; live: boolean[]; onRoute: boolean[]; /** Höhe der Strecke an den Punkten, an denen der Weg auf ihr liegt */ ry: Float32Array };
  const lines: Line[] = [], areas: { w: Way; s: Spec }[] = []; let km = 0;
  I.ways.forEach((w, id) => {
    const mx = w.pts[0], mz = w.pts[1], s = specOf(w, R, built(w.area ? mx : w.pts[(w.pts.length >> 2) * 2], w.area ? mz : w.pts[(w.pts.length >> 2) * 2 + 1])); if (!s) return;
    if (w.area) { areas.push({ w, s }); return; }
    const x: number[] = [], z: number[] = [], d: number[] = []; let run = 0;
    for (let i = 0; i + 3 < w.pts.length; i += 2) { const ax = w.pts[i], az = w.pts[i + 1], bx = w.pts[i + 2], bz = w.pts[i + 3], len = Math.hypot(bx - ax, bz - az); if (len < .05) continue; const fine = P && rough((ax + bx) / 2, (az + bz) / 2) < len / 2 + HALF + RAMP + 4, parts = Math.max(1, Math.ceil(len / (fine ? 2.5 : 9)));
      for (let k = x.length ? 1 : 0; k <= parts; k++) { x.push(ax + (bx - ax) * k / parts); z.push(az + (bz - az) * k / parts); d.push(run + len * k / parts); } run += len; }
    if (x.length < 2) return; const m = x.length;
    // Ist der Weg die Straße, auf der die Strecke fährt? Karte und Aufzeichnung weichen oft um Meter ab, dann lägen zwei Straßen nebeneinander. Also rückt er genau unter die Strecke, mit weichem Übergang, wo er sie verlässt
    if (P) { const tol = HALF * .6 + s.half + 1, wgt = new Float32Array(m), ox = new Float32Array(m), oz = new Float32Array(m); let any = false;
      for (let j = 0; j < m; j++) { if (rough(x[j], z[j]) > tol + 8 || !near(x[j], z[j], 23) || hit.d > tol + 8) continue; const a = Math.max(0, j - 1), b = Math.min(m - 1, j + 1), ux = x[b] - x[a], uz = z[b] - z[a], ul = Math.hypot(ux, uz) || 1; ox[j] = hit.qx - x[j]; oz[j] = hit.qz - z[j]; if (hit.d <= tol && Math.abs((ux * hit.tx + uz * hit.tz) / ul) > .8) { wgt[j] = 1; any = true; } }
      if (any) { let cur = wgt; for (let pass = 0; pass < 3; pass++) { const was = cur; cur = was.map((v, j) => (was[Math.max(0, j - 1)] + v + was[Math.min(m - 1, j + 1)]) / 3); } for (let j = 0; j < m; j++) { x[j] += ox[j] * cur[j]; z[j] += oz[j] * cur[j]; } } }
    const nx = new Array<number>(m), nz = new Array<number>(m), live = new Array<boolean>(m - 1), onRoute = new Array<boolean>(m - 1).fill(false);
    // Senkrechte je Punkt, an Knicken so verlängert, dass die Ränder ohne Lücke weiterlaufen (höchstens 2,2-fach)
    for (let i = 0; i < m; i++) { const a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1); let px = 0, pz = 0, k = 1; { let ux = x[i] - x[a], uz = z[i] - z[a], vx = x[b] - x[i], vz = z[b] - z[i]; const ul = Math.hypot(ux, uz), vl = Math.hypot(vx, vz); if (ul > 0) { ux /= ul; uz /= ul; } if (vl > 0) { vx /= vl; vz /= vl; } if (!ul) { ux = vx; uz = vz; } if (!vl) { vx = ux; vz = uz; } let sx = ux + vx, sz = uz + vz; const sl = Math.hypot(sx, sz); if (sl < 1e-4) { sx = ux; sz = uz; } else { sx /= sl; sz /= sl; } px = -sz; pz = sx; k = Math.min(2.2, 1 / Math.max(.3, sx * ux + sz * uz)); } nx[i] = px * k; nz[i] = pz * k; }
    const lim = s.kind === 1 || !s.hard ? reach.road * .6 : reach.road;
    for (let i = 0; i < m - 1; i++) { const cx = (x[i] + x[i + 1]) / 2, cz = (z[i] + z[i + 1]) / 2; let ok = cx > x0 - 20 && cx < x1 + 20 && cz > z0 - 20 && cz < z1 + 20 && !wet(cx, cz);
      if (ok && P) { ok = rough(cx, cz) <= lim; if (ok && rough(cx, cz) < HALF + s.half + 3 && near(cx, cz, 23) && hit.d < Math.max(HALF, s.half) * .6 + 1.5) { const ux = x[i + 1] - x[i], uz = z[i + 1] - z[i], ul = Math.hypot(ux, uz) || 1; onRoute[i] = Math.abs((ux * hit.tx + uz * hit.tz) / ul) > .85; } }
      live[i] = ok; if (ok && s.hard) km += Math.hypot(x[i + 1] - x[i], z[i + 1] - z[i]) / 1000; }
    // Höhe der Strecke je Punkt, einmal an der Mittellinie abgelesen: am Rand wäre in Kehren oft schon der andere Schenkel näher
    const ry = new Float32Array(m).fill(NaN); if (P && onRoute.some(Boolean)) for (let j = 0; j < m; j++) if ((j > 0 && onRoute[j - 1]) || (j < m - 1 && onRoute[j])) ry[j] = near(x[j], z[j], 23) ? hit.y : NaN;
    if (live.some(Boolean)) lines.push({ w, s, id, x, z, d, nx, nz, live, onRoute, ry });
  });
  if (!lines.length && !areas.length) return empty;

  // Getrennt kartierte Gehwege (Nordamerika fast überall, Europa immer öfter) laufen als eigene Fußwege neben der Straße und verraten, wie breit Fahrbahn und Gehweg wirklich sind. Die Straße übernimmt das; der Fußweg selbst entfällt weiter unten, sonst läge hinter dem gebauten Gehweg ein zweiter
  const sideWalk = new Map<number, [number, number]>(), isFoot = (L: Line) => L.w.cls === 'path' && L.s.kind === 0 && (L.w.sub === 'footway' || L.w.sub === 'path');
  if (reach.walk > 0) {
    const FC = 16, fcell = new Map<number, number[]>(), ft: number[] = [];
    for (const L of lines) if (isFoot(L)) for (let i = 0; i < L.x.length - 1; i++) { const k = ft.length / 4; ft.push(L.x[i], L.z[i], L.x[i + 1], L.z[i + 1]); for (let a = Math.floor(Math.min(L.x[i], L.x[i + 1]) / FC); a <= Math.floor(Math.max(L.x[i], L.x[i + 1]) / FC); a++) for (let b = Math.floor(Math.min(L.z[i], L.z[i + 1]) / FC); b <= Math.floor(Math.max(L.z[i], L.z[i + 1]) / FC); b++) { const key = pkey(a, b); let l = fcell.get(key); if (!l) fcell.set(key, l = []); l.push(k); } }
    if (ft.length) for (const L of lines) { const s = L.s; if (!s.hard || s.walk <= 0) continue; const m = L.x.length, far = s.half + s.walk + 9, span = Math.ceil(far / FC), D: number[][] = [[], []]; let seen = 0;
      for (let j = 0; j < m; j++) { if (rough(L.x[j], L.z[j]) > reach.walk + 12) continue; seen++; const a = Math.max(0, j - 1), b = Math.min(m - 1, j + 1); let tx = L.x[b] - L.x[a], tz = L.z[b] - L.z[a]; const tl = Math.hypot(tx, tz) || 1; tx /= tl; tz /= tl; const best = [Infinity, Infinity], ca = Math.floor(L.x[j] / FC), cb = Math.floor(L.z[j] / FC);
        for (let u = -span; u <= span; u++) for (let v = -span; v <= span; v++) { const l = fcell.get(pkey(ca + u, cb + v)); if (!l) continue;
          for (const k of l) { const o = k * 4, ex = ft[o + 2] - ft[o], ez = ft[o + 3] - ft[o + 1], el = Math.hypot(ex, ez) || 1; if (Math.abs((ex * tx + ez * tz) / el) < .92) continue; const t = Math.max(0, Math.min(1, ((L.x[j] - ft[o]) * ex + (L.z[j] - ft[o + 1]) * ez) / (el * el))), vx = ft[o] + ex * t - L.x[j], vz = ft[o + 1] + ez * t - L.z[j]; if (Math.abs(vx * tx + vz * tz) > 2) continue; const lat = vx * -tz + vz * tx, d = Math.abs(lat), sd = lat > 0 ? 1 : 0; if (d > s.half + .6 && d < far && d < best[sd]) best[sd] = d; } }
        for (const sd of [0, 1]) if (best[sd] < Infinity) D[sd].push(best[sd]); }
      const med = (v: number[]) => v.length >= Math.max(2, seen * .3) ? v.sort((p, q) => p - q)[v.length >> 1] : 0, d0 = med(D[0]), d1 = med(D[1]); if (!d0 && !d1) continue;
      // Auf beiden Seiten ein Gehweg: dann liegt die Bordsteinkante bei etwa drei Vierteln des Abstands
      if (d0 && d1) { const wide = Math.min(s.half * 2.3, Math.min(d0, d1) * .75); if (wide > s.half) { s.half = wide; if (L.w.oneway ? s.row === 2 && wide >= 5.5 : (s.row === 0 || s.row === 1) && wide >= 6.5) s.row = L.w.oneway ? 3 : 4; } }
      const out = (d: number) => d ? Math.max(1.5, Math.min(9, d + Math.max(1.2, Math.min(3.2, d * .25)) - s.half)) : s.walk; sideWalk.set(L.id, [out(d0), out(d1)]); }
  }

  // Fahrbahnstücke zum Abschneiden der Gehwege und weichen Wege
  const SC = 14, scell = new Map<number, number[]>(), seg: number[] = [], SN = 6; // ax, az, bx, bz, halb, Weg
  for (const L of lines) if (L.s.hard) for (let i = 0; i < L.x.length - 1; i++) { if (!L.live[i]) continue; const k = seg.length / SN; seg.push(L.x[i], L.z[i], L.x[i + 1], L.z[i + 1], L.s.half, L.id);
    const pad = L.s.half + 1, a0 = Math.floor((Math.min(L.x[i], L.x[i + 1]) - pad) / SC), a1 = Math.floor((Math.max(L.x[i], L.x[i + 1]) + pad) / SC), b0 = Math.floor((Math.min(L.z[i], L.z[i + 1]) - pad) / SC), b1 = Math.floor((Math.max(L.z[i], L.z[i + 1]) + pad) / SC);
    for (let a = a0; a <= a1; a++) for (let b = b0; b <= b1; b++) { const key = pkey(a, b); let l = scell.get(key); if (!l) scell.set(key, l = []); l.push(k); } }
  // Fußwege im Gehweg einer Straße sind deren Gehweg; Radwege auf ihrer Fahrbahn sind ein Radstreifen: beides nicht noch einmal als eigene Fläche zeichnen
  { const byId = new Map<number, Line>(); for (const L of lines) if (L.s.hard) byId.set(L.id, L);
    for (const F of lines) { const foot = reach.walk > 0 && isFoot(F), bike = F.w.cls === 'path' && F.w.sub === 'cycleway' && F.s.kind === 0 && !R.redCycle; if (!foot && !bike) continue;
      for (let i = 0; i < F.x.length - 1; i++) { if (!F.live[i]) continue; const cx = (F.x[i] + F.x[i + 1]) / 2, cz = (F.z[i] + F.z[i + 1]) / 2, ex = F.x[i + 1] - F.x[i], ez = F.z[i + 1] - F.z[i], el = Math.hypot(ex, ez) || 1, ca = Math.floor(cx / SC), cb = Math.floor(cz / SC);
        find: for (let u = -2; u <= 2; u++) for (let v = -2; v <= 2; v++) { const l = scell.get(pkey(ca + u, cb + v)); if (!l) continue;
          for (const k of l) { const o = k * SN, L = byId.get(seg[o + 5]); if (!L || (foot && L.s.walk <= 0)) continue; const ax = seg[o], az = seg[o + 1], tx0 = seg[o + 2] - ax, tz0 = seg[o + 3] - az, len = Math.hypot(tx0, tz0) || 1, tx = tx0 / len, tz = tz0 / len; if (Math.abs((ex * tx + ez * tz) / el) < .9) continue;
            const t = (cx - ax) * tx + (cz - az) * tz; if (t < -1 || t > len + 1) continue; const lat = (cx - ax) * -tz + (cz - az) * tx, d = Math.abs(lat), W = sideWalk.get(L.id)?.[lat > 0 ? 1 : 0] ?? L.s.walk;
            if (bike ? d < L.s.half - .2 : d > L.s.half - .5 && d < L.s.half + W + 1 && rough((ax + seg[o + 2]) / 2, (az + seg[o + 3]) / 2) <= reach.walk) { F.live[i] = false; break find; } } } } } }
  /** Schneidet aus dem Vieleck alles heraus, was auf einer fremden Fahrbahn liegt */
  const offRoads = (poly: number[], own: number): number[][] => {
    let list = [poly]; let lo0 = Infinity, hi0 = -Infinity, lo1 = Infinity, hi1 = -Infinity; for (let i = 0; i < poly.length; i += N) { lo0 = Math.min(lo0, poly[i]); hi0 = Math.max(hi0, poly[i]); lo1 = Math.min(lo1, poly[i + 1]); hi1 = Math.max(hi1, poly[i + 1]); }
    const seen = new Set<number>();
    for (let a = Math.floor(lo0 / SC); a <= Math.floor(hi0 / SC); a++) for (let b = Math.floor(lo1 / SC); b <= Math.floor(hi1 / SC); b++) { const l = scell.get(pkey(a, b)); if (!l) continue;
      for (const k of l) { if (seen.has(k)) continue; seen.add(k); const o = k * SN; if (seg[o + 5] === own) continue; const ax = seg[o], az = seg[o + 1], ex = seg[o + 2] - ax, ez = seg[o + 3] - az, len = Math.hypot(ex, ez) || 1, tx = ex / len, tz = ez / len, h = seg[o + 4], next: number[][] = [];
        for (const p of list) { let in0 = false, tmin = Infinity, tmax = -Infinity, smin = Infinity, smax = -Infinity; for (let i = 0; i < p.length; i += N) { const t = (p[i] - ax) * tx + (p[i + 1] - az) * tz, s = (p[i] - ax) * -tz + (p[i + 1] - az) * tx; tmin = Math.min(tmin, t); tmax = Math.max(tmax, t); smin = Math.min(smin, s); smax = Math.max(smax, s); }
          in0 = tmax > -.5 && tmin < len + .5 && smax > -h && smin < h; if (!in0) { next.push(p); continue; }
          const cS = -tz * ax + tx * az, cT = tx * ax + tz * az, left = cut(p, -tz, tx, cS + h), right = cut(p, tz, -tx, -cS + h); if (left.length) next.push(left); if (right.length) next.push(right);
          const mid = cut(cut(p, tz, -tx, -cS - h), -tz, tx, cS - h); if (mid.length) { const before = cut(mid, -tx, -tz, -cT + .5), after = cut(mid, tx, tz, cT + len + .5); if (before.length) next.push(before); if (after.length) next.push(after); } }
        list = next; if (!list.length) return list; } }
    return list;
  };

  const bufs = new Map<number, Buf>(), buf = (mat: number, kind: Kind) => { const k = mat * 4 + kind; let b = bufs.get(k); if (!b) bufs.set(k, b = new Buf(mat, kind)); return b; };
  const mouths = new Set<number>(); let tris = 0;
  /** Legt ein Vieleck aufs Gelände und schreibt es. steep: eigene Flächennormale (Bordsteinkante) */
  const emit = (B: Buf, p: number[], rowK: number, wear: number, tint: Rgb, shade: number, steep: boolean, lay: number) => {
    const m = p.length / N; if (m < 3) return; const i0 = B.pos.length / 3, ys: number[] = [];
    for (let i = 0; i < m; i++) { const o = i * N, x = p[o], z = p[o + 1]; let y = ground(x, z) + LIFT;
      // Neben der Strecke auf ihre Höhe hinauf. Die eigene Straße der Strecke bleibt ganz auf ihrer Höhe: in Kehren steht das Gelände daneben oft schon als Wand
      if (p[o + 5] === p[o + 5]) y = p[o + 5] + TOP; else if (P && rough(x, z) < HALF + RAMP + 1 && near(x, z, HALF + RAMP + 1)) { const t = Math.max(0, Math.min(1, (hit.d - HALF) / RAMP)), k = t * t * (3 - 2 * t); y = (hit.y + TOP) * (1 - k) + y * k; }
      ys.push(y + p[o + 4]); }
    // Flächennormale über alle Ecken: nach dem Zuschneiden liegen die ersten drei oft auf einer Linie, das gäbe eine schwarze Fläche
    let gx = 0, gy = 1, gz = 0; if (steep) { gy = 0; for (let i = 0, j = m - 1; i < m; j = i++) { const ax = p[j * N], ay = ys[j], az = p[j * N + 1], bx = p[i * N], by = ys[i], bz = p[i * N + 1]; gx += (ay - by) * (az + bz); gy += (az - bz) * (ax + bx); gz += (ax - bx) * (ay + by); } const l = Math.hypot(gx, gy, gz); if (l < 1e-9) { gx = 0; gy = 1; gz = 0; } else { gx /= l; gy /= l; gz /= l; if (gy < 0) { gx = -gx; gy = -gy; gz = -gz; } } }
    for (let i = 0; i < m; i++) { const o = i * N, x = p[o], z = p[o + 1]; B.pos.push(x, ys[i], z);
      if (steep) B.norm.push(gx, gy, gz); else { const a = colOf(x), b = rowOf(z), s = (x - (x0 + a * dx)) / dx, t = (z - zs[b]) / (zs[b + 1] - zs[b]), q = b * row + a * 3; for (let c = 0; c < 3; c++) B.norm.push((T.norm[q + c] * (1 - s) + T.norm[q + 3 + c] * s) * (1 - t) + (T.norm[q + row + c] * (1 - s) + T.norm[q + row + 3 + c] * s) * t); }
      // Belag nach der Lage in der Welt, damit Überlappungen und Kachelgrenzen nahtlos sind; steile Kanten längs und nach der Höhe
      if (steep) B.uv.push(p[o + 3], p[o + 4] * 2.5); else if (lay) B.uv.push(p[o + 2] * lay, p[o + 3]); else B.uv.push(x - origin[0], z - origin[1]); B.road.push(p[o + 2], p[o + 3], rowK, wear); B.col.push(tint[0] * shade, tint[1] * shade, tint[2] * shade); }
    // Drehsinn so, dass die Vorderseite nach oben zeigt
    let turn = 0; for (let i = 0, j = m - 1; i < m; j = i++) turn += p[j * N] * p[i * N + 1] - p[i * N] * p[j * N + 1];
    for (let i = 1; i < m - 1; i++) { if (turn > 0) B.idx.push(i0, i0 + i + 1, i0 + i); else B.idx.push(i0, i0 + i, i0 + i + 1); tris++; }
  };
  /** Zerlegt ein Vieleck an den Kanten der Geländedreiecke, damit jedes Stück in einer Ebene liegt */
  const drape = (B: Buf, p: number[], rowK: number, wear: number, tint: Rgb, shade: number, steep = false, lay = 0) => {
    let lo0 = Infinity, hi0 = -Infinity, lo1 = Infinity, hi1 = -Infinity; for (let i = 0; i < p.length; i += N) { lo0 = Math.min(lo0, p[i]); hi0 = Math.max(hi0, p[i]); lo1 = Math.min(lo1, p[i + 1]); hi1 = Math.max(hi1, p[i + 1]); }
    if (hi0 <= x0 || lo0 >= x1 || hi1 <= z0 || lo1 >= z1) return; const a0 = colOf(lo0), a1 = colOf(hi0 - 1e-6), b0 = rowOf(lo1), b1 = rowOf(hi1 - 1e-6), one = a0 === a1 && b0 === b1 && lo0 >= x0 && hi0 <= x1 && lo1 >= z0 && hi1 <= z1;
    for (let a = a0; a <= a1; a++) for (let b = b0; b <= b1; b++) { const xa = x0 + a * dx, xb = xa + dx, za = zs[b], zb = zs[b + 1]; let q = p;
      if (!one) { q = cut(q, 1, 0, xa); if (q.length) q = cut(q, -1, 0, -xb); if (q.length) q = cut(q, 0, 1, za); if (q.length) q = cut(q, 0, -1, -zb); if (!q.length) continue; }
      const kx = 1 / dx, kz = 1 / (zb - za), c = 1 + xa * kx + za * kz, t1 = cut(q, -kx, -kz, -c), t2 = cut(q, kx, kz, c); if (t1.length) emit(B, t1, rowK, wear, tint, shade, steep, lay); if (t2.length) emit(B, t2, rowK, wear, tint, shade, steep, lay); }
  };
  /** Schneidet die Fahrbahn der Strecke heraus (dort liegt deren eigenes Band) und merkt sich, wo Straße anschließt */
  const offRoute = (p: number[], mark: boolean): number[][] => {
    if (!P) return [p]; let cx = 0, cz = 0; const m = p.length / N; for (let i = 0; i < p.length; i += N) { cx += p[i] / m; cz += p[i + 1] / m; }
    if (rough(cx, cz) > HALF + 14 || !near(cx, cz, HALF + 14)) return [p]; const qx = hit.qx, qz = hit.qz, tx = hit.tx, tz = hit.tz, i0 = hit.i; let smin = Infinity, smax = -Infinity; for (let i = 0; i < p.length; i += N) { const s = (p[i] - qx) * -tz + (p[i + 1] - qz) * tx; smin = Math.min(smin, s); smax = Math.max(smax, s); }
    const H = HALF - .04; if (smin >= H || smax <= -H) { if (mark && Math.min(Math.abs(smin), Math.abs(smax)) < HALF + 1.2) { const side = smin >= H ? 1 : 0, k = Math.ceil(2 / P.step); for (let j = -k; j <= k; j++) if (i0 + j >= 0 && i0 + j < P.n) mouths.add((i0 + j) * 2 + side); } return [p]; }
    const cS = -tz * qx + tx * qz, out: number[][] = [], a = cut(p, -tz, tx, cS + H), b = cut(p, tz, -tx, -cS + H), k = Math.ceil(2 / P.step);
    if (a.length) { out.push(a); if (mark) for (let j = -k; j <= k; j++) if (i0 + j >= 0 && i0 + j < P.n) mouths.add((i0 + j) * 2 + 1); } if (b.length) { out.push(b); if (mark) for (let j = -k; j <= k; j++) if (i0 + j >= 0 && i0 + j < P.n) mouths.add((i0 + j) * 2); }
    return out;
  };
  /** Ein Stück Band zwischen zwei Punkten eines Wegs: von Abstand a bis b quer, mit Hub an beiden Rändern */
  const quad = (L: Line, i: number, a: number, b: number, ua: number, ub: number, la: number, lb: number, a0 = 0, a1 = 0, b0 = a0, b1 = a1) => { const own = L.onRoute[i] && L.ry[i] === L.ry[i] && L.ry[i + 1] === L.ry[i + 1], h0 = own ? L.ry[i] : NaN, h1 = own ? L.ry[i + 1] : NaN; return [
    L.x[i] + L.nx[i] * (a + a0), L.z[i] + L.nz[i] * (a + a0), ua, L.d[i], la, h0, L.x[i + 1] + L.nx[i + 1] * (a + a1), L.z[i + 1] + L.nz[i + 1] * (a + a1), ua, L.d[i + 1], la, h1,
    L.x[i + 1] + L.nx[i + 1] * (b + b1), L.z[i + 1] + L.nz[i + 1] * (b + b1), ub, L.d[i + 1], lb, h1, L.x[i] + L.nx[i] * (b + b0), L.z[i] + L.nz[i] * (b + b0), ub, L.d[i], lb, h0]; };

  // 1. Plätze und Fußgängerzonen, zuunterst
  for (const { w, s } of areas) { const t = earcut(w.pts, w.holes.length ? w.holes : undefined), B = buf(s.mat, 0), shade = .94 + .1 * hash(w.pts[0], w.pts[1]);
    for (let i = 0; i < t.length; i += 3) { const p: number[] = []; let cx = 0, cz = 0; for (let k = 0; k < 3; k++) { const x = w.pts[t[i + k] * 2], z = w.pts[t[i + k] * 2 + 1]; p.push(x, z, .5, 0, 0, NaN); cx += x / 3; cz += z / 3; }
      if (wet(cx, cz) || rough(cx, cz) > reach.road) continue; for (const q of offRoute(p, true)) drape(B, q, -1, 0, s.tint, shade); } }
  // 2. Wege in der Reihenfolge ihrer Bedeutung: die größere Straße überdeckt an der Kreuzung die kleinere
  lines.sort((a, b) => a.s.prio - b.s.prio || a.id - b.id);
  for (const L of lines) { const s = L.s, B = buf(s.mat, s.kind), shade = .93 + .12 * hash(L.x[0], L.z[0]), m = L.x.length, soft = s.kind === 1;
    // Liegt der Weg auf der Strecke, rücken Fahrbahnrand und Bordstein bis hinter den Rand ihres Bands: sonst bliebe dazwischen ein Spalt
    const push = (j: number, side: number) => { if (!P || !((j > 0 && L.onRoute[j - 1]) || (j < m - 1 && L.onRoute[j]))) return 0; return near(L.x[j] + L.nx[j] * s.half * side, L.z[j] + L.nz[j] * s.half * side, 23) ? Math.max(0, HALF + .12 - hit.d) : 0; };
    for (let i = 0; i < m - 1; i++) { if (!L.live[i]) continue; const rowK = L.onRoute[i] ? -1 : s.row;
      if (s.rail === 1) { // Gleisbett: Böschung, Krone mit Schwellen. Wo eine Straße kreuzt, ist es unterbrochen: meist führt dort eine Brücke drüber oder drunter, die Straße bleibt so frei
        for (const [a, b, ua, ub, la, lb] of [[-s.half - .5, -s.half + .35, 0, .12, 0, .28], [-s.half + .35, s.half - .35, .12, .88, .28, .28], [s.half - .35, s.half + .5, .88, 1, .28, 0]] as const) for (const v of offRoads(quad(L, i, a, b, ua, ub, la, lb), L.id)) for (const q of offRoute(v, false)) drape(B, q, a === -s.half + .35 ? 7 : -1, 0, s.tint, shade, la !== lb);
        if (reach.rails) for (const c of [-.7175, .7175]) for (const [a, b, la, lb] of [[c - .07, c - .035, .28, .43], [c - .035, c + .035, .43, .43], [c + .035, c + .07, .43, .28]] as const) for (const v of offRoads(quad(L, i, a, b, .5, .5, la, lb), L.id)) for (const q of offRoute(v, false)) drape(buf(9, 2), q, -1, 0, la !== lb ? [.62, .4, .3] : [1.1, 1.1, 1.12], 1, la !== lb);
        continue; }
      const curb = s.walk > 0 && reach.walk > 0 && rough((L.x[i] + L.x[i + 1]) / 2, (L.z[i] + L.z[i + 1]) / 2) <= reach.walk, g = curb ? [push(i, -1), push(i + 1, -1), push(i, 1), push(i + 1, 1)] : [0, 0, 0, 0];
      const full = quad(L, i, -s.half, s.half, 0, 1, 0, 0, -g[0], -g[1], g[2], g[3]);
      // Die eigene Straße der Strecke bekommt den Asphalt ihres Bands, egal wie alt der Belag der Gegend sonst ist
      const own = L.onRoute[i] && s.mat <= 1 && !soft;
      for (const q of soft ? offRoads(full, L.id).flatMap(v => offRoute(v, false)) : offRoute(full, s.hard)) drape(own ? buf(0, 0) : B, q, rowK, s.wear, own ? ROUTE_TINT : s.tint, own ? 1 : shade, false, LAID[s.mat] ? s.half * 2 : 0);
      if (s.rail === 2 && reach.zebra) for (const c of [-.7175, .7175]) drape(buf(9, 0), quad(L, i, c - .03, c + .03, .5, .5, .006, .006), -1, 0, [1, 1, 1], 1);
      // Gehweg mit Bordstein auf beiden Seiten, nur nah an der Strecke
      if (curb) for (const side of [-1, 1]) {
        // Bordsteinkante, Bordstein (eine Spur höher als die Platten, damit an Ecken nichts flimmert), Platten, hintere Kante
        const h = s.half * side, e = side, up = (L.id % 5) * .002, K = KERB + .004 + up, flat = KERB + up, W = sideWalk.get(L.id)?.[side < 0 ? 0 : 1] ?? s.walk, g0 = g[side < 0 ? 0 : 2] * e, g1 = g[side < 0 ? 1 : 3] * e, parts: [number, number, number, number, number, Rgb, boolean][] = [[h, h + .05 * e, 0, K, 7, [1.3, 1.3, 1.3], true], [h + .05 * e, h + .2 * e, K, K, 7, [1, 1, 1], false], [h + .2 * e, h + W * e, flat, flat, R.walk, R.walkTint, false], [h + W * e, h + (W + .04) * e, flat, 0, R.walk, R.walkTint, true]];
        for (const [a, b, la, lb, mat, tint, steep] of parts) for (const v of offRoads(side < 0 ? quad(L, i, b, a, 0, 1, lb, la, g0, g1) : quad(L, i, a, b, 0, 1, la, lb, g0, g1), L.id)) for (const q of offRoute(v, false)) drape(buf(mat, 2), q, -1, 0, tint, 1, steep, Math.abs(b - a)); }
    } }
  // 3. Zebrastreifen und Haltelinien an Kreuzungen in der Stadt
  if (reach.zebra) {
    const nodes = new Map<string, { L: Line; i: number }[]>(), key = (x: number, z: number) => x.toFixed(1) + ',' + z.toFixed(1);
    for (const L of lines) if (L.s.hard && L.s.prio >= 4 && L.s.mat <= 1) { const pts = L.w.pts, at = new Map<string, number>(); for (let i = 0; i < L.x.length; i++) at.set(key(L.x[i], L.z[i]), i); for (let k = 0; k < pts.length; k += 2) { const i = at.get(key(pts[k], pts[k + 1])); if (i === undefined) continue; const kk = key(pts[k], pts[k + 1]); let l = nodes.get(kk); if (!l) nodes.set(kk, l = []); l.push({ L, i }); } }
    for (const refs of nodes.values()) { if (refs.length < 2) continue; const arms: { L: Line; i: number; dir: number }[] = []; for (const r of refs) { if (r.i > 0) arms.push({ ...r, dir: -1 }); if (r.i < r.L.x.length - 1) arms.push({ ...r, dir: 1 }); }
      if (arms.length < 3) continue; const x = refs[0].L.x[refs[0].i], z = refs[0].L.z[refs[0].i]; if (built(x, z) < .45 || rough(x, z) > reach.walk) continue; const top = Math.max(...arms.map(a => a.L.s.prio));
      for (const A of arms) { const L = A.L, s = L.s, j = A.i + A.dir; let ux = L.x[j] - x, uz = L.z[j] - z; const ul = Math.hypot(ux, uz); if (ul < .5) continue; ux /= ul; uz /= ul; const others = arms.filter(o => o.L !== L); if (!others.length) continue; const cross = Math.max(...others.map(o => o.L.s.half)), wx = -uz, wz = ux;
        // Führt der Arm über die Strecke, liegt der Streifen 1,5 cm über deren Band (das Band muss dafür vor diesen Flächen gezeichnet sein) und trägt dessen Asphalt
        const band = (from: number, deep: number, s0: number, s1: number, rowK: number, uFix: number | null) => { const mx = x + ux * (from + deep / 2), mz = z + uz * (from + deep / 2), over = !!P && rough(mx, mz) < HALF + s.half + 1 && near(mx, mz, HALF + s.half + 1), lift = over ? .04 : .004, p: number[] = []; for (const [f, sd] of [[from, s0], [from + deep, s0], [from + deep, s1], [from, s1]]) p.push(x + ux * f + wx * sd, z + uz * f + wz * sd, uFix ?? (f - from) / deep, sd, lift, NaN); for (const q of over ? [p] : offRoute(p, false)) drape(buf(over ? 0 : s.mat, over ? 3 : 0), q, rowK, 0, over ? ROUTE_TINT : s.tint, 1); };
        if (s.prio >= 5 && hash(x + A.dir, z + s.half) < .7 && L.d[L.d.length - 1] > 14) band(cross + 1.4, 3.6, -s.half + .15, s.half - .15, 6, null);
        // Haltelinie auf der Seite, auf der man ankommt: bei Einbahn nur, wenn sie zur Kreuzung führt
        else if (s.prio < top && s.prio >= 4) { const arrive = A.dir < 0; if (L.w.oneway) { if (arrive) band(cross + .5, .4, -s.half + .2, s.half - .2, 5, EDGE_U); } else { const sd = R.left ? 1 : -1; band(cross + .5, .4, sd > 0 ? .1 : -s.half + .2, sd > 0 ? s.half - .2 : -.1, 5, EDGE_U); } }
      } }
  }
  const order = [4, 3, 6, 2, 5, 1, 0, 7, 8, 9];
  const sheets = [...bufs.values()].filter(b => b.idx.length).sort((a, b) => a.kind - b.kind || order.indexOf(a.mat) - order.indexOf(b.mat)).map(b => b.sheet());
  return { sheets, origin, mouths: Int32Array.from(mouths), km, tris };
}

/** Mittlere Farbe der Fotos je Belag (linear) und die Helligkeit, mit der worldroadlook.ts sie zeichnet. Beides zusammen ergibt die Farbe fürs gemalte Bodenbild */
export const MEAN: Rgb[] = [[.057, .062, .06], [.116, .119, .106], [.208, .216, .191], [.296, .274, .225], [.236, .219, .176], [.294, .221, .148], [.373, .197, .141], [.464, .457, .422], [.222, .211, .168], [.3, .31, .33]];
export const BRIGHT = [1.35, 1.12, 1.45, .9, 1.4, 1.15, .95, .8, .95, 1];
/** Farbe der Fahrbahn neben dem Band der Strecke (Asphalt 0), damit beides wie eine Straße aussieht */
export const ROUTE_TINT: Rgb = [1.2, 1.185, 1.225];
const hex = (c: Rgb) => '#' + c.map(v => { const s = v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055; return Math.round(Math.max(0, Math.min(1, s)) * 255).toString(16).padStart(2, '0'); }).join('');
/** Fürs gemalte Bodenbild in der Ferne: Breite in Metern und Farbe, mit denen ein Weg gemalt werden muss, damit er zu den gebauten Flächen passt und nicht darunter hervorschaut. walk: Gehweg je Seite (zuerst und breiter malen). Flächen: wide 0, Farbe zum Füllen */
export function paintOf(w: Way, R: Rules, city: number): { wide: number; color: string; walk: number; walkColor: string; prio: number } | null {
  const s = specOf(w, R, city); if (!s) return null; const c = (mat: number, tint: Rgb): Rgb => [MEAN[mat][0] * BRIGHT[mat] * tint[0], MEAN[mat][1] * BRIGHT[mat] * tint[1], MEAN[mat][2] * BRIGHT[mat] * tint[2]];
  return { wide: w.area ? 0 : (s.rail === 1 ? s.half + .5 : s.half) * 2, color: hex(c(s.mat, s.tint)), walk: s.walk, walkColor: hex(c(R.walk, R.walkTint)), prio: s.prio };
}

/** Für Gras und Bäume: Abstand zum nächsten Rand einer Fahrbahn oder eines Gehwegs, negativ heißt darauf */
export function paved(ways: Way[], style: number, lat: number, lon: number, built: (x: number, z: number) => number = () => 0) {
  const R = rulesOf(style, lat, lon), C = 16, cells = new Map<number, number[]>(), seg: number[] = [], key = (a: number, b: number) => a * 73856093 ^ b * 19349663;
  for (const w of ways) { if (w.area) continue; const s = specOf(w, R, built(w.pts[0], w.pts[1])); if (!s) continue; const h = s.half + s.walk;
    for (let i = 0; i + 3 < w.pts.length; i += 2) { const k = seg.length / 5, ax = w.pts[i], az = w.pts[i + 1], bx = w.pts[i + 2], bz = w.pts[i + 3]; seg.push(ax, az, bx, bz, h); for (let a = Math.floor((Math.min(ax, bx) - h - 4) / C); a <= Math.floor((Math.max(ax, bx) + h + 4) / C); a++) for (let b = Math.floor((Math.min(az, bz) - h - 4) / C); b <= Math.floor((Math.max(az, bz) + h + 4) / C); b++) { let l = cells.get(key(a, b)); if (!l) cells.set(key(a, b), l = []); l.push(k); } } }
  return (x: number, z: number) => { const l = cells.get(key(Math.floor(x / C), Math.floor(z / C))); let best = 4; if (l) for (const k of l) { const o = k * 5, ax = seg[o], az = seg[o + 1], ex = seg[o + 2] - ax, ez = seg[o + 3] - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); best = Math.min(best, Math.hypot(x - ax - ex * t, z - az - ez * t) - seg[o + 4]); } return best; };
}

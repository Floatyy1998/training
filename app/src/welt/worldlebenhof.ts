// Höfe der Wahrzeichen und überdachte Ladenstraßen als Orte, an denen Menschen gehen. Läuft im Worker, ohne three.js.
// Ein Wahrzeichen sperrt sonst seinen ganzen Umriss. Hier steht aus scripts/welt/leben-hoefe.mjs, was darin zwischen Knie und Kopf wirklich im Weg ist
import type { Frame } from './worldgeo.ts';
import type { Flaeche } from './worldgrund.ts';
import type { Linie } from './worldleben.ts';

/** zu: Rechtecke in Zellen, je vier Zahlen Spalte, Zeile, Breite, Tiefe in den Achsen des Modells. frei: freie Fläche in m² */
export type Hofbuch = { zelle: number; hoefe: { id: string; lat: number; lon: number; nord: number; grund: [number, number][]; frei: number; zu: number[] }[] };
/** fest: Umrisse, in die niemand hinein darf. plaetze: Höfe, auf denen viele Menschen sind. innen: liegt die Stelle in einem Hof? */
export type Hoefe = { fest: number[][]; plaetze: number[][]; innen(x: number, z: number): boolean };

export function hoefeIn(buch: Hofbuch | null, F: Pick<Frame, 'lat0' | 'lon0' | 'kx' | 'kz'>, aus: readonly Pick<Flaeche, 'r' | 'b'>[]): Hoefe {
  const fest: number[][] = [], plaetze: number[][] = [], da: (typeof aus)[number][] = []; for (const q of aus) {
    const e = buch?.hoefe.find(h => h.grund.length === q.r.length && Math.hypot((h.grund[0][0] - F.lon0) * F.kx - q.r[0][0], -(h.grund[0][1] - F.lat0) * F.kz - q.r[0][1]) < .2 && Math.hypot((h.grund[1][0] - F.lon0) * F.kx - q.r[1][0], -(h.grund[1][1] - F.lat0) * F.kz - q.r[1][1]) < .2); if (!e) { fest.push(q.r.flat()); continue; }
    const X = (e.lon - F.lon0) * F.kx, Z = -(e.lat - F.lat0) * F.kz, a = -e.nord * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), g = buch!.zelle; for (let i = 0; i < e.zu.length; i += 4) { const x0 = e.zu[i] * g, z0 = e.zu[i + 1] * g, x1 = x0 + e.zu[i + 2] * g, z1 = z0 + e.zu[i + 3] * g; fest.push([[x0, z0], [x1, z0], [x1, z1], [x0, z1]].flatMap(([x, z]) => [X + x * c + z * s, Z - x * s + z * c])); }
    da.push(q); if (e.frei >= 150) plaetze.push(q.r.flat()); }
  return { fest, plaetze, innen: (x, z) => da.some(({ r, b }) => { if (x < b[0] || x > b[1] || z < b[2] || z > b[3]) return false; let d = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > z !== r[j][1] > z && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) d = !d; return d; }) };
}

/** Stamm eines Baums in Metern. groesse wie in flora.ts: Straßenbäume tragen dort 100, 200 oder 300 obendrauf, das ist kein Maß */
export const stammradius = (groesse: number) => .28 * (groesse % 100);

/** Was von einem Bau aus models/typ am Boden im Weg steht, je Teil x, z der Mitte und halbe Breite und Tiefe in seinen Achsen. Unter dem Dach einer Ladenstraße sind das nur die Stützen */
export function standflaechen(typ: string, w: number, d: number): [number, number, number, number][] {
  if (typ === 'torii') return []; if (!typ.startsWith('arkade_')) return [[0, 0, w / 2, d / 2]];
  const enden = d > 1 ? [-d / 2, d / 2] : [0]; return typ.startsWith('arkade_gehweg') ? enden.map(z => [w * .44, z, .18, .18]) : enden.flatMap(z => [-1, 1].map(s => [s * (w / 2 + .25), z, .34, .34] as [number, number, number, number]));
}

/** Hallen über Ladenstraßen: Mittellinie und lichte Breite, aus den aufgestellten Jochen von worldarkade.ts */
export type Halle = { pts: number[]; b: number };
export function hallen(bauten: readonly { typ: string; x: number; z: number; yaw: number; w?: number; d?: number }[]): Halle[] {
  const out: Halle[] = []; let l: typeof bauten[number][] = []; const zu = () => { if (l.length > 1) { const ende = (i: number, j: number) => { const a = l[i], b = l[j], s = Math.hypot(a.x - b.x, a.z - b.z) || 1, h = (a.d ?? 5) / 2; return [a.x + (a.x - b.x) / s * h, a.z + (a.z - b.z) / s * h]; }; out.push({ pts: [...ende(0, 1), ...l.flatMap(q => [q.x, q.z]), ...ende(l.length - 1, l.length - 2)], b: Math.min(...l.map(q => q.w ?? 7)) }); } l = []; };
  for (const q of bauten) { if (!/^arkade_(japan|korea)(_laterne)?$/.test(q.typ)) { if (q.typ.startsWith('arkade_gehweg')) zu(); continue; } const v = l[l.length - 1]; if (v && Math.hypot(v.x - q.x, v.z - q.z) > (q.d ?? 5) * 1.6) zu(); l.push(q); } zu(); return out;
}
/** Abstand zur Mittellinie einer Halle */
const ab = (p: number[], x: number, z: number) => { let b = 1e18; for (let i = 0; i + 3 < p.length; i += 2) { const ex = p[i + 2] - p[i], ez = p[i + 3] - p[i + 1], t = Math.max(0, Math.min(1, ((x - p[i]) * ex + (z - p[i + 1]) * ez) / (ex * ex + ez * ez || 1))); b = Math.min(b, (p[i] + ex * t - x) ** 2 + (p[i + 1] + ez * t - z) ** 2); } return Math.sqrt(b); };
/** Unter dem Dach fährt niemand, auch wenn die Karte dort eine Straße kennt: Die Halle wird zur Fußgängerstraße, was ganz darin liegt, fällt weg */
export function ladenstrassen(H: Halle[], linien: Linie[], belegt: (x: number, z: number) => number): { linien: Linie[]; belegt: (x: number, z: number) => number } {
  if (!H.length) return { linien, belegt }; const drin = (x: number, z: number, r = 0) => H.some(h => ab(h.pts, x, z) < h.b / 2 + r);
  const neu = H.map(h => { const v: Linie['v'] = []; let d = 0; for (let i = 0; i < h.pts.length; i += 2) { if (i) d += Math.hypot(h.pts[i] - h.pts[i - 2], h.pts[i + 1] - h.pts[i - 1]); v.push({ x: h.pts[i], z: h.pts[i + 1], d, h: h.b / 2, l: 0, r: 0 }); } return { w: { cls: 'path', sub: 'pedestrian', service: '', unpaved: false, paved: true, town: true, bridge: false, area: false, pts: h.pts, holes: [] }, s: { half: h.b / 2, kind: 0, walk: 0, rail: 0 }, car: false, foot: true, skip: false, near: true, v, halle: true } as Linie; });
  /* Wege, die nur ein Stück unter dem Dach liegen, setzen dort aus, sonst wären zwei Straßen übereinander */ const kurz = (L: Linie): Linie => { const V = L.v, ende = V[V.length - 1].d, aus: [number, number][] = []; let von = -1; for (let i = 0, d = V[0].d; d <= ende + .9; d += 1) { while (i < V.length - 2 && V[i + 1].d < d) i++; const a = V[i], b = V[i + 1], t = Math.max(0, Math.min(1, (d - a.d) / (b.d - a.d || 1))), in_ = d <= ende && drin(a.x + (b.x - a.x) * t, a.z + (b.z - a.z) * t, .3); if (in_ && von < 0) von = d - .5; if (!in_ && von >= 0) { if (d - von > 6) aus.push([von, d - .5]); von = -1; } } return aus.length ? { ...L, weg: [...L.weg ?? [], ...aus] } : L; };
  return { linien: [...linien.filter(L => L.v.length < 2 || !L.v.every(q => drin(q.x, q.z, .5))).map(L => L.v.length < 2 ? L : kurz(L)), ...neu], belegt: (x, z) => { const k = belegt(x, z); return k >= 3 && drin(x, z) ? 1 : k; } };
}

type Ebenenleser = (name: string, je: (f: { type: number; loadGeometry(): { x: number; y: number }[][] }, p: Record<string, unknown>, l: { extent: number }) => void) => void;
/** Bahnsteige von Tram und Bus aus der Karte als Umrisse. Sie liegen wie eine Insel zwischen den Spuren: Wagen fahren daran vorbei, und niemand läuft quer hindurch.
 *  Nur schmale auf Straßenhöhe, ganze Bahnhofshallen nicht. Wo die Strecke selbst darüber führt, sperrt keiner */
export function bahnsteige(ebene: Ebenenleser, welt: (u: number, v: number) => [number, number], strecke: (x: number, z: number, r: number) => number | null, band = 3): number[][] {
  const aus: number[][] = []; ebene('transportation', (f, p, l) => { if (p.subclass !== 'platform' && p.class !== 'platform' || p.brunnel || p.indoor || Number(p.layer ?? 0) || Number(p.level ?? 0)) return; for (const g of f.loadGeometry()) {
    const q = g.map(e => welt(e.x / l.extent, e.y / l.extent)); if (q.length > 1 && Math.hypot(q[0][0] - q[q.length - 1][0], q[0][1] - q[q.length - 1][1]) < .05) q.pop(); let ring: number[] = [];
    if (f.type === 2) { /* nur eine Linie: 2,4 m breit */ if (q.length < 2) continue; const seite = (s: number) => q.map((a, i) => { const b = q[Math.min(q.length - 1, i + 1)], c = q[Math.max(0, i - 1)], w = Math.hypot(b[0] - c[0], b[1] - c[1]) || 1; return [a[0] - (b[1] - c[1]) / w * s, a[1] + (b[0] - c[0]) / w * s]; }); ring = [...seite(1.2), ...seite(-1.2).reverse()].flat(); }
    else if (f.type === 3) { if (q.length < 3) continue; let flaeche = 0, um = 0; q.forEach((a, i) => { const b = q[(i + 1) % q.length]; flaeche += a[0] * b[1] - b[0] * a[1]; um += Math.hypot(b[0] - a[0], b[1] - a[1]); }); flaeche = Math.abs(flaeche) / 2; if (flaeche < 3 || flaeche / (um / 2) > 7) continue; ring = q.flat(); } else continue;
    let frei = true; for (let i = 0; i < ring.length && frei; i += 2) { const x = ring[(i + 2) % ring.length] - ring[i], z = ring[(i + 3) % ring.length] - ring[i + 1], n = Math.ceil(Math.hypot(x, z) / 1.5) || 1; for (let k = 0; k < n; k++) if (strecke(ring[i] + x * k / n, ring[i + 1] + z * k / n, band) !== null) { frei = false; break; } } if (frei) aus.push(ring); } }); return aus; }

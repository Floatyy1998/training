// Straßenbilder entlang einer Strecke finden. Läuft im Browser (eigene Strecken) und beim Vorbereiten der mitgelieferten
import type { VectorTile } from '@mapbox/vector-tile';
import { at, length, type Track } from './geo.ts';

/** Bild neben dem Weg: Nummer, Stelle auf der Strecke, Abstand zum Weg, Blickrichtung, 360 Grad, Aufnahmefahrt, Tag, Richtung des Wegs, Bildqualität laut Mapillary von 0 bis 1 */
export type Found = { id: string; d: number; off: number; dir: number; pano: boolean; seq: string; day: number; way: number; q: number };
export type Shot = { id: string; d: number };
const Z = 14, N = 2 ** Z, KY = 111195;
const tx = (lon: number) => (lon + 180) / 360 * N, ty = (lat: number) => (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * N;
/** Winkel zwischen zwei Himmelsrichtungen, 0 bis 180 Grad */
export const apart = (a: number, b: number) => Math.abs((((a - b) % 360) + 540) % 360 - 180);

/** Alle Bilder bis 25 m neben der Strecke. tile liefert eine Kachel oder null, wenn es dort nichts gibt */
export async function gather(t: Track, tile: (x: number, y: number) => Promise<VectorTile | null>): Promise<Found[]> {
  const kx = KY * Math.cos(t.lat[0] * Math.PI / 180), px = t.lon.map(l => l * kx), py = t.lat.map(a => a * KY), tiles = new Set<string>(), grid = new Map<string, Set<number>>(), out: Found[] = [];
  for (let i = 1; i < px.length; i++) {
    const n = Math.max(1, Math.ceil((t.d[i] - t.d[i - 1]) / 20));
    for (let k = 0; k <= n; k++) {
      const x = px[i - 1] + (px[i] - px[i - 1]) * k / n, y = py[i - 1] + (py[i] - py[i - 1]) * k / n, gx = Math.floor(x / 50), gy = Math.floor(y / 50);
      for (const [a, b] of [[0, 0], [30, 0], [-30, 0], [0, 30], [0, -30]]) tiles.add(Math.floor(tx((x + a) / kx)) + '/' + Math.floor(ty((y + b) / KY)));
      for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const key = (gx + a) + ',' + (gy + b); let s = grid.get(key); if (!s) grid.set(key, s = new Set()); s.add(i); }
    }
  }
  for (const key of tiles) {
    const [x, y] = key.split('/').map(Number), layer = (await tile(x, y))?.layers.image; if (!layer) continue;
    for (let i = 0; i < layer.length; i++) {
      const f = layer.feature(i), g = f.loadGeometry()[0][0], mx = ((x + g.x / layer.extent) / N * 360 - 180) * kx, my = Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + g.y / layer.extent) / N))) * 180 / Math.PI * KY;
      const near = grid.get(Math.floor(mx / 50) + ',' + Math.floor(my / 50)); if (!near) continue;
      const p = f.properties;
      for (const s of near) {
        const vx = px[s] - px[s - 1], vy = py[s] - py[s - 1], q = vx * vx + vy * vy, u = q ? Math.max(0, Math.min(1, ((mx - px[s - 1]) * vx + (my - py[s - 1]) * vy) / q)) : 0, off = Math.hypot(mx - px[s - 1] - u * vx, my - py[s - 1] - u * vy);
        if (off <= 25) out.push({ id: String(p.id), d: t.d[s - 1] + u * (t.d[s] - t.d[s - 1]), off, dir: Number(p.compass_angle ?? -1), pano: !!p.is_pano, seq: String(p.sequence_id), day: Number(p.captured_at) / 864e5, way: (Math.atan2(vx, vy) * 180 / Math.PI + 360) % 360, q: Number(p.quality_score ?? .5) });
      }
    }
  }
  return out;
}

/** Blick auf den Weg gleich voraus, damit die Kamera vor einer Ecke eindreht statt auf die Wand zu schauen */
export function headingAt(t: Track, d: number) { const L = length(t), a = at(t, Math.max(0, Math.min(d, L) - 2)), b = at(t, Math.min(L, d + 16)); return Math.atan2((b.lon - a.lon) * Math.cos(a.lat * Math.PI / 180), b.lat - a.lat) * 180 / Math.PI; }

type Step = { p: Found; up: Step | null };
type Way = { sum: number; node: Step | null };
/** Verwackelte und dunkle Bilder darunter gar nicht zeigen, dann lieber die Karte */
const BLUR = .35;
/** Ist eine ganze Aufnahmefahrt im Schnitt schlechter, sind auch ihre besten Bilder noch unscharf */
const SHAKY = .5;
/** Etwa alle 8 m ein Bild. Bevorzugt scharfe Bilder, lange Stücke derselben Aufnahmefahrt, neue Bilder, nah am Weg und mit Blick nach vorn */
export function choose(found: Found[], total: number, today = Date.now() / 864e5, step = 8): Found[] {
  const slots = Array.from({ length: Math.ceil(total / step) + 1 }, () => new Map<string, { p: Found; cost: number }>()), GAP = 8, SWITCH = 9;
  const rides = new Map<string, [number, number]>(); for (const p of found) { const r = rides.get(p.seq); if (r) { r[0] += p.q; r[1]++; } else rides.set(p.seq, [p.q, 1]); }
  for (const p of found) {
    const [sum, n] = rides.get(p.seq)!; if (sum / n < SHAKY) continue;
    const turn = p.dir < 0 ? 180 : apart(p.dir, p.way); if (!p.pano && turn > 40 || p.q < BLUR) continue;
    const cost = p.off / 10 + (p.pano ? .9 : turn / 40) + Math.max(0, Math.min(1.5, (today - p.day) / 2190)) + Math.max(0, .8 - p.q) * 8, s = slots[Math.floor(p.d / step)], old = s.get(p.seq);
    if (!old || cost < old.cost) s.set(p.seq, { p, cost });
  }
  const least = (m: Map<string, Way>) => { let b: Way | null = null; for (const v of m.values()) if (!b || v.sum < b.sum) b = v; return b!; };
  let prev = new Map<string, Way>([['', { sum: 0, node: null }]]);
  for (const s of slots) {
    const best = least(prev), next = new Map<string, Way>([['', { sum: best.sum + GAP, node: best.node }]]);
    for (const [seq, x] of s) { const same = prev.get(seq), from = same && same.sum <= best.sum + SWITCH ? same : { sum: best.sum + (best.node ? SWITCH : 0), node: best.node }; next.set(seq, { sum: from.sum + x.cost, node: { p: x.p, up: from.node } }); }
    for (const [seq, v] of prev) if (seq && !next.has(seq) && v.sum < best.sum + SWITCH) next.set(seq, { sum: v.sum + GAP, node: v.node });
    prev = next;
  }
  const out: Found[] = []; for (let n = least(prev).node; n; n = n.up) out.push(n.p);
  return out.reverse();
}

/** So weit trägt ein Bild, bevor es zur Karte wechselt */
export const REACH = 40;
/** Letztes Bild, an dem man vorbei ist, sonst eins kurz voraus. -1, wenn hier keines ist */
export function shotAt(s: Shot[], d: number) {
  let lo = 0, hi = s.length; while (lo < hi) { const m = (lo + hi) >> 1; if (s[m].d <= d) lo = m + 1; else hi = m; }
  if (lo > 0 && d - s[lo - 1].d <= REACH) return lo - 1;
  return lo < s.length && s[lo].d - d <= 12 ? lo : -1;
}
/** Anteil der Strecke mit Bildern, 0 bis 1 */
export function coverage(s: Shot[], total: number) {
  let sum = 0, last = 0;
  for (const p of s) { sum += Math.min(p.d - last, REACH); last = p.d; }
  return total > 0 && s.length ? (sum + Math.min(REACH, Math.max(0, total - last))) / total : 0;
}

/** Angaben zu vielen Bildern auf einmal. Ein gelöschtes Bild lässt Mapillary den ganzen Stapel ablehnen, dann wird geteilt */
export async function lookup<T>(ids: string[], fields: string, token: string): Promise<Record<string, T>> {
  if (!ids.length) return {};
  const r = await fetch(`https://graph.mapillary.com/?ids=${ids.join()}&fields=${fields}&access_token=${encodeURIComponent(token)}`, { signal: AbortSignal.timeout(20000) });
  if (r.ok) return r.json();
  if (r.status !== 400) throw new Error('Mapillary ' + r.status);
  if (ids.length === 1) return {};
  const h = ids.length >> 1, [a, b] = await Promise.all([lookup<T>(ids.slice(0, h), fields, token), lookup<T>(ids.slice(h), fields, token)]); return { ...a, ...b };
}

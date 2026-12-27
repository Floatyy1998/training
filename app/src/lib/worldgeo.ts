// 3D-Welt: Strecke als glatte Straße in Metern, Abstand zur Straße, Gelände an die Straße anpassen, Spuren beim Überholen
import { interp, length, type Track } from './geo.ts';

/** Ebene in Metern rund um die Strecke: x nach Osten, z nach Süden, y nach oben */
export type Frame = { lat0: number; lon0: number; kx: number; kz: number };
export function frameOf(t: Track): Frame {
  const lat0 = (Math.min(...t.lat) + Math.max(...t.lat)) / 2, lon0 = (Math.min(...t.lon) + Math.max(...t.lon)) / 2;
  return { lat0, lon0, kx: 111320 * Math.cos(lat0 * Math.PI / 180), kz: 110540 };
}
export const toLocal = (f: Frame, lat: number, lon: number): [number, number] => [(lon - f.lon0) * f.kx, -(lat - f.lat0) * f.kz];
export const toGeo = (f: Frame, x: number, z: number): [number, number] => [f.lat0 - z / f.kz, f.lon0 + x / f.kx];

/** Mittellinie der Straße: alle step Meter ein Punkt, Ecken gerundet */
export type Path = { step: number; n: number; total: number; x: Float32Array; y: Float32Array; z: Float32Array };
export function pathOf(t: Track, f: Frame, step = 3): Path {
  const total = length(t), n = Math.max(2, Math.ceil(total / step) + 1), x = new Float32Array(n), y = new Float32Array(n), z = new Float32Array(n);
  for (let i = 0; i < n; i++) { const d = Math.min(total, i * step), p = toLocal(f, interp(t.d, t.lat, d), interp(t.d, t.lon, d)); x[i] = p[0]; z[i] = p[1]; y[i] = interp(t.d, t.ele, d); }
  const round = (v: Float32Array) => { const o = new Float32Array(n); for (let i = 0; i < n; i++) { const r = Math.min(2, i, n - 1 - i); let s = 0; for (let k = i - r; k <= i + r; k++) s += v[k]; o[i] = s / (2 * r + 1); } return o; };
  return { step, n, total, x: round(round(x)), y, z: round(round(z)) };
}
export type Pose = { x: number; y: number; z: number; hx: number; hz: number; slope: number };
/** Ort, Richtung und Steigung an der Stelle d in Metern */
export function pose(p: Path, d: number): Pose {
  const u = Math.max(0, Math.min(p.n - 1.0001, d / p.step)), i = Math.floor(u), w = u - i, at = (v: Float32Array, k: number) => v[Math.max(0, Math.min(p.n - 1, k))];
  const mix = (v: Float32Array) => v[i] * (1 - w) + v[i + 1] * w;
  // Richtung über zwei Abschnitte gemittelt, sonst zuckt die Figur
  const dx = (at(p.x, i + 1) - at(p.x, i - 1)) * (1 - w) + (at(p.x, i + 2) - at(p.x, i)) * w, dz = (at(p.z, i + 1) - at(p.z, i - 1)) * (1 - w) + (at(p.z, i + 2) - at(p.z, i)) * w, l = Math.hypot(dx, dz) || 1;
  return { x: mix(p.x), y: mix(p.y), z: mix(p.z), hx: dx / l, hz: dz / l, slope: (p.y[i + 1] - p.y[i]) / p.step };
}

/** Schnelle Suche: welcher Punkt der Straße liegt am nächsten? */
export type Finder = (x: number, z: number, r: number) => { dist: number; i: number } | null;
export function finder(p: Path, cell = 48): Finder {
  const grid = new Map<number, number[]>(), key = (a: number, b: number) => (a + 32768) * 65536 + (b + 32768);
  for (let i = 0; i < p.n; i++) { const k = key(Math.floor(p.x[i] / cell), Math.floor(p.z[i] / cell)); let l = grid.get(k); if (!l) grid.set(k, l = []); l.push(i); }
  return (x, z, r) => {
    const a0 = Math.floor((x - r) / cell), a1 = Math.floor((x + r) / cell), b0 = Math.floor((z - r) / cell), b1 = Math.floor((z + r) / cell); let best = r * r, at = -1;
    for (let a = a0; a <= a1; a++) for (let b = b0; b <= b1; b++) { const l = grid.get(key(a, b)); if (!l) continue; for (const i of l) { const q = (p.x[i] - x) ** 2 + (p.z[i] - z) ** 2; if (q < best) { best = q; at = i; } } }
    return at < 0 ? null : { dist: Math.sqrt(best), i: at };
  };
}
const smooth = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Geländehöhe so, dass die Straße aufliegt: bis r0 auf Straßenhöhe, bis r1 zurück zum echten Gelände */
export function conform(p: Path, find: Finder, x: number, z: number, dem: number, r0: number, r1: number) {
  const n = find(x, z, r1); if (!n) return dem;
  const t = smooth(r0, r1, n.dist), road = p.y[n.i] - .3; return road + (dem - road) * t;
}

/** Breite der Fahrbahn und des Randstreifens je Sportart */
export const roadOf = (sport: 'bike' | 'run') => sport === 'bike' ? { half: 3.5, lane: 1.45, right: 1.7 } : { half: 2, lane: .95, right: .9 };
/** Wer fährt in welcher Spur? 0 ist rechts. Wer schneller ist und aufläuft, zieht nach links vorbei; gleich Schnelle fahren nebeneinander */
export function lanes(rs: { id: string; d: number; v: number }[], gap = 7) {
  const out = new Map<string, number>();
  for (const a of rs) { let n = 0; for (const b of rs) if (b !== a && Math.abs(a.d - b.d) < gap && (b.v < a.v - .05 || Math.abs(b.v - a.v) <= .05 && b.id < a.id)) n++; out.set(a.id, n); }
  return out;
}
/** Seitlicher Platz in Metern, rechts positiv */
export const sideOf = (lane: number, sport: 'bike' | 'run') => { const r = roadOf(sport); return Math.max(-(r.half - .6), r.right - lane * r.lane); };

export type Mesh = { pos: Float32Array; norm: Float32Array; uv: Float32Array; col: Float32Array; idx: Uint32Array };
/** Fahrbahn zwischen zwei Punkten der Mittellinie. u quer von 0 bis 1, v in Metern entlang */
export function ribbon(p: Path, from: number, to: number, half: number): Mesh {
  const n = to - from + 1, pos = new Float32Array(n * 6), norm = new Float32Array(n * 6), uv = new Float32Array(n * 4), idx = new Uint32Array((n - 1) * 6);
  for (let k = 0; k < n; k++) {
    const i = from + k, q = pose(p, i * p.step), w = inner(p, i, half), s = Math.hypot(1, q.slope);
    // rechts ist (-hz, hx)
    pos.set([q.x + q.hz * w[0], q.y + .06, q.z - q.hx * w[0], q.x - q.hz * w[1], q.y + .06, q.z + q.hx * w[1]], k * 6);
    norm.set([-q.hx * q.slope / s, 1 / s, -q.hz * q.slope / s, -q.hx * q.slope / s, 1 / s, -q.hz * q.slope / s], k * 6); uv.set([0, i * p.step, 1, i * p.step], k * 4);
    if (k < n - 1) idx.set([k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 1, k * 2 + 3, k * 2 + 2], k * 6);
  }
  return { pos, norm, uv, col: new Float32Array(0), idx };
}
/** Wie weit darf der Rand nach links und rechts, ohne sich in engen Kehren zu überschlagen? */
function inner(p: Path, i: number, off: number): [number, number] {
  const a = pose(p, (i - 1) * p.step), b = pose(p, (i + 1) * p.step), turn = (a.hx * b.hz - a.hz * b.hx) / (2 * p.step); // > 0: Rechtskurve
  const r = Math.abs(turn) > 1e-4 ? .85 / Math.abs(turn) : Infinity;
  return [turn < 0 ? Math.min(off, r) : off, turn > 0 ? Math.min(off, r) : off];
}
/** Randstreifen und Stützmauer zu beiden Seiten. skip lässt ihn an Einmündungen weg. Farben als lineare RGB-Werte. lim: so breit darf der Streifen an Punkt i höchstens sein (Seite 0 links, 1 rechts), etwa bis zum Wasser. y: Höhe des Streifens an Punkt i, null lässt ihn dort weg (über Wasser) */
export function verge(p: Path, from: number, to: number, half: number, wide: number, deep: number, grass: [number, number, number], wall: [number, number, number], opt: { lim?: (i: number, side: number) => number; y?: (i: number) => number | null; /** Gepflasterter Rand in der Stadt: fast bündig mit dem Boden, ohne sichtbare Böschung */ flat?: (i: number) => boolean; /** Hier schließt eine Straße an: an Punkt i auf dieser Seite kein Randstreifen */ skip?: (i: number, side: number) => boolean } = {}): Mesh {
  const n = to - from + 1, V = 8, pos = new Float32Array(n * V * 3), norm = new Float32Array(n * V * 3), col = new Float32Array(n * V * 3), idx: number[] = [], off = new Uint8Array(n);
  for (let k = 0; k < n; k++) { const yy = opt.y ? opt.y(from + k) : 0; if (yy === null) off[k] = 1; }
  for (let k = 0; k < n; k++) {
    const i = from + k, q = pose(p, i * p.step), a = inner(p, i, half), yy = opt.y?.(i) ?? q.y, wl = opt.lim ? [Math.max(.15, Math.min(wide, opt.lim(i, 0))), Math.max(.15, Math.min(wide, opt.lim(i, 1)))] : [wide, wide], b = [inner(p, i, half + wl[0])[0], inner(p, i, half + wl[1])[1]];
    for (let side = 0; side < 2; side++) {
      const s = side ? 1 : -1, rx = -q.hz * s, rz = q.hx * s, o = k * V + side * 4; // side 1: rechts
      // Bis ans Wasser gekürzt endet der Streifen als senkrechte Kaimauer
      const cut = wl[side] < wide - .01, flat = !cut && !!opt.flat?.(i), pts = cut ? [[a[side], -.02], [b[side], -.05], [b[side], -.05], [b[side] + .05, -deep]] : flat ? [[a[side], -.02], [b[side], -.25], [b[side], -.25], [b[side] + .4, -deep]] : [[a[side], -.02], [b[side], -.18], [b[side], -.18], [b[side] + .4, -deep]];
      pts.forEach(([w, dy], j) => { pos.set([q.x + rx * w, yy + dy, q.z + rz * w], (o + j) * 3); norm.set(j < 2 || flat ? [0, 1, 0] : [rx, .15, rz], (o + j) * 3); col.set(j < 2 ? grass : wall, (o + j) * 3); });
      if (k < n - 1 && !off[k] && !off[k + 1] && !(opt.skip && (opt.skip(i, side) || opt.skip(i + 1, side)))) for (const j of [0, 2]) { const c = o + j, d = c + V; if (side) idx.push(c, c + 1, d, c + 1, d + 1, d); else idx.push(c, d, c + 1, c + 1, d, d + 1); }
    }
  }
  return { pos, norm, uv: new Float32Array(0), col, idx: Uint32Array.from(idx) };
}

/** Kacheln einer Zoomstufe, die näher als r Meter an einem Ort liegen. Antwort: [x, y, Abstand] */
export function tilesNear(lat: number, lon: number, z: number, r: number): [number, number, number][] {
  const n = 2 ** z, mx = (lon + 180) / 360, my = (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2, m = 40075016 * Math.cos(lat * Math.PI / 180), k = r / m * n, out: [number, number, number][] = [];
  for (let x = Math.floor(mx * n - k); x <= Math.floor(mx * n + k); x++) for (let y = Math.floor(my * n - k); y <= Math.floor(my * n + k); y++) {
    const dx = Math.max(x / n - mx, 0, mx - (x + 1) / n), dy = Math.max(y / n - my, 0, my - (y + 1) / n), d = Math.hypot(dx, dy) * m;
    if (d <= r && y >= 0 && y < n) out.push([(x % n + n) % n, y, d]);
  }
  return out.sort((a, b) => a[2] - b[2]);
}

/** Was auf den nächsten Metern kommt. bend: nächste Kurve, m Meter bis dahin, sharp für eine Kehre. climb: nächster Anstieg, in Meter bis dahin (0: man ist drin), m seine restliche Länge, pct seine Steigung */
export type Ahead = { bend: { left: boolean; sharp: boolean; m: number } | null; climb: { in: number; m: number; pct: number } | null };
export function aheadOf(p: Path, d: number): Ahead {
  const i0 = Math.max(1, Math.min(p.n - 2, Math.round(d / p.step))), span = Math.max(1, Math.round(45 / p.step)), win = Math.max(1, Math.round(60 / p.step));
  const dir = (i: number) => { const a = Math.max(0, i - 1), b = Math.min(p.n - 1, i + 1), x = p.x[b] - p.x[a], z = p.z[b] - p.z[a], l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
  let bend: Ahead['bend'] = null, climb: Ahead['climb'] = null;
  for (let i = i0, end = Math.min(p.n - span - 1, i0 + Math.round(1500 / p.step)); i < end; i++) { const [ax, az] = dir(i), [bx, bz] = dir(i + span), turn = Math.atan2(ax * bz - az * bx, ax * bx + az * bz); if (Math.abs(turn) > .5) { let far = turn; for (let k = 1; k <= 2 && i + span * (k + 1) < p.n; k++) { const [cx, cz] = dir(i + span * (k + 1)); const t2 = Math.atan2(ax * cz - az * cx, ax * cx + az * cz); if (Math.abs(t2) > Math.abs(far) && Math.sign(t2) === Math.sign(turn)) far = t2; } bend = { left: turn < 0, sharp: Math.abs(far) > 2.1, m: (i - i0) * p.step }; break; } }
  const g = (i: number) => (p.y[Math.min(p.n - 1, i + win)] - p.y[i]) / (win * p.step);
  for (let i = i0, end = Math.min(p.n - win - 1, i0 + Math.round(3000 / p.step)); i < end; i++) { if (g(i) < .03) continue; let e = i; while (e < p.n - win - 1 && g(e) >= .012) e++; const len = (e - i) * p.step + win * p.step / 2; if (len >= 150) { const top = Math.min(p.n - 1, e + Math.round(win / 2)); climb = { in: (i - i0) * p.step, m: len, pct: (p.y[top] - p.y[i]) / ((top - i) * p.step) * 100 }; break; } i = e; }
  return { bend, climb };
}

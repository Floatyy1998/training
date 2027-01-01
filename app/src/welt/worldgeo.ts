// 3D-Welt: Strecke als glatte Straße in Metern, Abstand zur Straße, Gelände an die Straße anpassen, Spuren beim Überholen
import { interp, length, type Track } from '../lib/geo.ts';
import { umTuerme } from './worldfestbruecke.ts'; // USA:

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
  const p = { step, n, total, x: round(round(x)), y, z: round(round(z)) }; /* USA: um die Türme von Golden Gate und Brooklyn Bridge herum */ umTuerme((a, b) => toGeo(f, a, b), p.x, p.z); gleichHoch(p); return p;
}
/** Führt die Strecke zweimal über denselben Weg (Hin und Zurück, Start und Ziel), liegen beide Durchgänge in den Höhendaten oft verschieden hoch, in der Welt stünde dort eine Stufe. Beide bekommen die Mitte, daneben läuft der Unterschied sanft aus.
 *  Wo sich die Strecke selbst überquert und 3 m oder mehr dazwischenliegen, ist eine Brücke: die bleibt. Betrifft nur das Bild, die Steigung fürs Training kommt weiter aus der Strecke */
export function gleichHoch(p: Path) {
  const { n, step, x, y, z } = p, cell = 6, grid = new Map<number, number[]>(), key = (a: number, b: number) => (a + 32768) * 65536 + (b + 32768), weit = Math.ceil(42 / step);
  for (let i = 0; i < n; i++) { const k = key(Math.floor(x[i] / cell), Math.floor(z[i] / cell)); let l = grid.get(k); if (!l) grid.set(k, l = []); l.push(i); }
  const ri = (i: number) => { const a = Math.max(0, i - 2), b = Math.min(n - 1, i + 2), dx = x[b] - x[a], dz = z[b] - z[a], l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; };
  /** Je Punkt die Gegenstellen: [Punkt, Abstand, gleiche Richtung] und je Durchgang nur die nächste */
  const paare = new Map<number, [number, number, boolean][]>();
  for (let i = 0; i < n; i++) {
    const a = Math.floor(x[i] / cell), b = Math.floor(z[i] / cell), nah: [number, number][] = [];
    for (let u = a - 1; u <= a + 1; u++) for (let v = b - 1; v <= b + 1; v++) for (const j of grid.get(key(u, v)) ?? []) if (Math.abs(j - i) >= weit) { const q = Math.hypot(x[j] - x[i], z[j] - z[i]); if (q < 5.5) nah.push([j, q]); }
    if (!nah.length) continue; nah.sort((g, h) => g[0] - h[0]); const di = ri(i), l: [number, number, boolean][] = [];
    for (let k = 0; k < nah.length;) { let best = nah[k], e = k + 1; while (e < nah.length && nah[e][0] - nah[e - 1][0] < weit) { if (nah[e][1] < best[1]) best = nah[e]; e++; } k = e; const dj = ri(best[0]); l.push([best[0], best[1], Math.abs(di[0] * dj[0] + di[1] * dj[1]) >= .75]); }
    paare.set(i, l);
  }
  if (!paare.size) return;
  // Brücke: kreuzt mit 3 m oder mehr Abstand, und die beiden Durchgänge teilen sich auch ringsum keinen Weg
  const bruecke = (i: number, j: number) => { if (Math.abs(y[j] - y[i]) < 3) return false; for (let k = Math.max(0, i - 14); k <= Math.min(n - 1, i + 14); k++) for (const [m, q, gleich] of paare.get(k) ?? []) if (gleich && q < 2.6 && Math.abs(m - j) <= 14) return false; return true; };
  // Gesucht ist zu jedem Punkt eine Verschiebung c: an gemeinsamen Stellen gleich hoch, sonst klein und mit sanftem Verlauf (kleinste Quadrate, gelöst mit konjugierten Gradienten)
  const I: number[] = [], J: number[] = [], W: number[] = []; let groesste = 0;
  for (const [i, l] of paare) for (const [j, q, gleich] of l) { const g = 1 - smooth(2.6, 5.5, q); if (g < .02 || !gleich && bruecke(i, j)) continue; I.push(i); J.push(j); W.push(1000 * g); groesste = Math.max(groesste, Math.abs(y[i] - y[j]) * g); }
  if (groesste < .15) return;
  const lang = Math.max(130, groesste * 14) / step, glatt = lang * lang, wirkt = new Uint8Array(n); for (const l of [I, J]) for (const i of l) for (let k = Math.max(0, i - Math.ceil(lang * 5)), e = Math.min(n - 1, i + Math.ceil(lang * 5)); k <= e; k++) { if (wirkt[k] && k < i) { k = i; continue; } wirkt[k] = 1; }
  const c = new Float64Array(n), r = new Float64Array(n), d = new Float64Array(n), q = new Float64Array(n), m = new Float64Array(n).fill(1);
  for (let i = 0; i < n; i++) m[i] += (i > 0 ? glatt : 0) + (i < n - 1 ? glatt : 0); for (let k = 0; k < I.length; k++) { const v = W[k] * (y[I[k]] - y[J[k]]); r[I[k]] -= v; r[J[k]] += v; m[I[k]] += W[k]; m[J[k]] += W[k]; }
  let rz = 0; for (let i = 0; i < n; i++) { d[i] = r[i] / m[i]; rz += r[i] * d[i]; } const rz0 = rz;
  for (let lauf = 0; lauf < 1500 && rz > rz0 * 1e-9; lauf++) {
    for (let i = 0; i < n; i++) q[i] = wirkt[i] ? d[i] + (i > 0 ? glatt * (d[i] - d[i - 1]) : 0) + (i < n - 1 ? glatt * (d[i] - d[i + 1]) : 0) : 0;
    for (let k = 0; k < I.length; k++) { const v = W[k] * (d[I[k]] - d[J[k]]); q[I[k]] += v; q[J[k]] -= v; }
    let dq = 0; for (let i = 0; i < n; i++) dq += d[i] * q[i]; const al = rz / dq; let neu = 0; for (let i = 0; i < n; i++) if (wirkt[i]) { c[i] += al * d[i]; r[i] -= al * q[i]; neu += r[i] * r[i] / m[i]; } const be = neu / rz; rz = neu; for (let i = 0; i < n; i++) d[i] = wirkt[i] ? r[i] / m[i] + be * d[i] : 0;
  }
  for (let i = 0; i < n; i++) y[i] += c[i];
}
/** Mittelt v über breit Punkte nach jeder Seite, zweimal. An den Enden durch eine Gerade gelegt, sonst zöge es Anfang und Ziel zur Mitte hin */
function gemittelt(v: ArrayLike<number>, breit: number): Float64Array {
  let a = Float64Array.from(v); const n = a.length, r = Math.max(1, Math.round(breit)); for (let q = 0; q < 2; q++) { const sum = new Float64Array(n + 1), mal = new Float64Array(n + 1), o = new Float64Array(n); for (let i = 0; i < n; i++) { sum[i + 1] = sum[i] + a[i]; mal[i + 1] = mal[i] + a[i] * i; } for (let i = 0; i < n; i++) { const lo = Math.max(0, i - r), hi = Math.min(n - 1, i + r), k = hi - lo + 1, S = sum[hi + 1] - sum[lo], mitte = (lo + hi) / 2; o[i] = S / k + (k > 2 ? (mal[hi + 1] - mal[lo] - mitte * S) / (k * (k * k - 1) / 12) * (i - mitte) : 0); } a = o; } return a;
}
/** Größter (oder kleinster) Wert im Umkreis von r Punkten */
function grenze(v: ArrayLike<number>, r: number, groesster: boolean): Float64Array {
  const n = v.length, o = new Float64Array(n), q = new Int32Array(n), k = groesster ? 1 : -1; let h = 0, t = 0; for (let i = 0, j = 0; i < n; i++) { for (; j < n && j <= i + r; j++) { while (t > h && v[q[t - 1]] * k <= v[j] * k) t--; q[t++] = j; } while (q[h] < i - r) h++; o[i] = v[q[h]]; } return o;
}
/** Die Höhen einer Strecke und die Höhendaten der Welt stammen aus verschiedenen Quellen und liegen oft viele Meter auseinander. Damit der Weg nicht über oder unter dem Gelände läuft, folgt er ihm im Großen (über etwa 300 m gemittelt),
 *  das Feine bleibt aus der Strecke. boden: Geländehöhe je Punkt. Wo das Gelände unter der Strecke wegtaucht und sie das nicht mitmacht, ist eine Brücke, wo es sich über ihr aufwölbt, ein Tunnel oder Einschnitt: dort zählt die Gerade zwischen den beiden Enden.
 *  Betrifft nur das Bild, die Steigung fürs Training kommt weiter aus der Strecke */
export function folgeBoden(p: Path, boden: ArrayLike<number>, /** Radstrecke: steiler als etwa 20 % wird sie nur, wenn ihre eigenen Höhen das zeigen */ rad = false, breit = 300) {
  const { n, step, y } = p, g = Float64Array.from(boden); if (n < 8) return; let da = -1; for (let i = 0; i < n; i++) if (isFinite(g[i])) { if (da < 0) g.fill(g[i], 0, i); else for (let k = da + 1; k < i; k++) g[k] = g[da] + (g[i] - g[da]) * (k - da) / (i - da); da = i; } if (da < 0) return; g.fill(g[da], da);
  const roh = g.slice(), ab = (i: number) => y[i] - roh[i], M = (l: number[]) => l.length ? l.sort((a, b) => a - b)[l.length >> 1] : NaN, nah = Math.round(90 / step), bereich = (von: number, bis: number, v: (i: number) => number) => { const o: number[] = []; for (let i = Math.max(0, von); i <= Math.min(n - 1, bis); i++) o.push(v(i)); return o; };
  const laeufe = (ist: (i: number) => boolean, tu: (a: number, b: number) => void) => { for (let a = 0; a < n; a++) { if (!ist(a)) continue; let b = a; while (b + 1 < n && ist(b + 1)) b++; tu(a, b); a = b; } };
  /** Ruhiger Grund ist Wasser: die Mitte des Stücks ist fast eben */
  const ruhig = (a: number, b: number) => { const r = Math.round((b - a) * .15), l = bereich(a + r, b - r, i => roh[i]); let m = 0, q = 0; for (const v of l) m += v / l.length; for (const v of l) q += (v - m) ** 2 / l.length; return Math.sqrt(q) < 1.1; };
  // Mulde oder Buckel, den die Strecke nicht mitmacht. Beide Seiten müssen das für sich zeigen, sonst wird ein Dach neben dem Weg zum Brückenkopf. Lange Brücken gibt es nur über Wasser
  const pruefe = (ist: (i: number) => boolean, k: 1 | -1, least: number, land: number, wasser: number) => laeufe(ist, (a, b) => {
    const a0 = Math.max(0, a - 1), b0 = Math.min(n - 1, b + 1), gerade = (i: number) => roh[a0] + (roh[b0] - roh[a0]) * (i - a0) / (b0 - a0), li = bereich(a - nah, a - 1, ab), re = bereich(b + 1, b + nah, ab), lang = (b - a) * step;
    if (Math.min(li.length, re.length) < nah / 2 || lang > (lang > land && ruhig(a, b) ? wasser : land)) return; let tief = 0; for (let i = a; i <= b; i++) tief = Math.max(tief, Math.abs(gerade(i) - roh[i]));
    const l = M(li), r = M(re), m = M(bereich(a, b, ab)), d = Math.min((m - l) * k, (m - r) * k); const um = Math.round(1200 / step), typ = M([...bereich(a - um, a - 1, ab), ...bereich(b + 1, b + um, ab)]); // An Klippen springen die Daten neben der Strecke um Dutzende Meter: Ausreißer muss das Stück selbst sein, nicht seine Umgebung
    if (d > Math.max(least, tief * .45) && Math.max(Math.abs(l - typ), Math.abs(r - typ)) < Math.abs(m - typ) * .5) for (let i = a; i <= b; i++) g[i] = gerade(i); });
  const w = Math.round(350 / step), zu = grenze(grenze(roh, w, true), w, false), auf = grenze(grenze(roh, w, false), w, true); pruefe(i => zu[i] - roh[i] > 2.5, 1, 2.5, 420, 1300); pruefe(i => roh[i] - auf[i] > 6, -1, 5, 1200, 1200);
  // Über dem Meer: nie auf den Wasserspiegel. Das Deck hat die Höhe der Strecke, auch auf den Rampen am Ufer, höchstens 900 m weit; kennt die Strecke die Brücke nicht, gilt die Gerade von Ufer zu Ufer
  const nass = new Uint8Array(n); laeufe(i => roh[i] <= .6, (a, b) => { if ((b - a) * step < 12 || !ruhig(a, b)) return; const weit = Math.round(1500 / step), land = [...bereich(a - weit, a - 1, i => roh[i] > .6 ? ab(i) : NaN), ...bereich(b + 1, b + weit, i => roh[i] > .6 ? ab(i) : NaN)].filter(isFinite).sort((p, q) => p - q);
    if (land.length < 10) return; const /* üblicher Unterschied am Ufer, ohne die Rampen */ ufer = land[Math.floor(land.length * .15)], rampe = Math.round(900 / step), hoch = (i: number) => ab(i) > ufer + 3; let u = a, v = b; for (let c = 0; u > 0 && c < rampe && hoch(u - 1); u--) if (roh[u - 1] > .6) c++; for (let c = 0; v < n - 1 && c < rampe && hoch(v + 1); v++) if (roh[v + 1] > .6) c++;
    const a0 = Math.max(0, u - 1), b0 = Math.min(n - 1, v + 1), da = u > 0 && !hoch(a0) ? ab(a0) : v < n - 1 && !hoch(b0) ? ab(b0) : ufer, db = v < n - 1 && !hoch(b0) ? ab(b0) : da, ha = y[a0] - da, hb = y[b0] - db, sanft = 150 / step; for (let i = u; i <= v; i++) { const t = b0 > a0 ? (i - a0) / (b0 - a0) : 0, mitte = Math.max(-1, Math.min(2.5, ufer)), weg = mitte + (da - mitte) * Math.max(0, 1 - (i - a0) / sanft) + (db - mitte) * Math.max(0, 1 - (b0 - i) / sanft); g[i] = Math.max(ha + (hb - ha) * t, y[i] - weg); if (i >= a && i <= b) { g[i] = Math.max(g[i], roh[i] + 1.2); nass[i] = 1; } } });
  const w1 = (lang: number) => breit * lang / 4 / step, d = g.map((h, i) => y[i] - h), T = gemittelt(g, w1(.4)), K = Math.max(1, Math.round(15 / step)), hang = (v: (i: number) => number, i: number) => { const a = Math.max(0, i - K), b = Math.min(n - 1, i + K); return Math.abs(v(b) - v(a)) / ((b - a) * step); };
  const darf = grenze(Float64Array.from(g, (_, i) => { const s = hang(k => y[k], i); return Math.max(s, Math.min(hang(k => T[k], i), rad ? Math.max(.2, .12 + s * 1.2) : 1)) + .025; }), K, false); let c = gemittelt(d, w1(1));
  // Liegt die Strecke Dutzende Meter daneben, taugt auch ihr Feines nichts: dort gilt das Gelände selbst, über gut 100 m geglättet
  { const eigen = gemittelt(d.map((_, i) => y[i] - T[i]), 1), k = gemittelt(c.map(v => smooth(10, 26, Math.abs(v))), w1(.6)); c = c.map((v, i) => v + (eigen[i] - v) * Math.max(0, Math.min(1, k[i]))); }
  // Steiler als Strecke oder Gelände (plus 3 %) darf es dadurch nirgends werden. Die Mitte zwischen der tiefsten Linie, die das einhält und überall darüber liegt, und der höchsten darunter weicht am wenigsten vom Ziel ab
  const ob = Float64Array.from(c, (v, i) => y[i] - v), un = ob.slice(), stuf = (i: number) => Math.min(darf[i], darf[i + 1]) * step; for (let i = 1; i < n; i++) { ob[i] = Math.max(ob[i], ob[i - 1] - stuf(i - 1)); un[i] = Math.min(un[i], un[i - 1] + stuf(i - 1)); } for (let i = n - 2; i >= 0; i--) { ob[i] = Math.max(ob[i], ob[i + 1] - stuf(i)); un[i] = Math.min(un[i], un[i + 1] + stuf(i)); }
  const neu = ob.map((v, i) => (v + un[i]) / 2), ecke = Float64Array.from(neu, (v, i) => Math.abs(ob[i] - un[i]) > .02 ? 1 : 0), rund = gemittelt(neu, 24 / step), k = gemittelt(ecke, 12 / step); for (let i = 0; i < n; i++) y[i] = neu[i] + (rund[i] - neu[i]) * Math.max(0, Math.min(1, k[i]));
  // Geglättet wird auch über das Ufer hinweg. Über Wasser darf der Weg dadurch nicht einsinken
  if (nass.includes(1)) { const fehlt = gemittelt(grenze(Float64Array.from(g, (h, i) => nass[i] ? Math.max(0, h - y[i] - .2) : 0), Math.round(45 / step), true), 24 / step); for (let i = 0; i < n; i++) y[i] += Math.max(0, fehlt[i]); }
  gleichHoch(p); return g;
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
export function ribbon(p: Path, from: number, to: number, halb: number | ArrayLike<number> /* Berg: auch je Punkt */): Mesh {
  const n = to - from + 1, pos = new Float32Array(n * 6), norm = new Float32Array(n * 6), uv = new Float32Array(n * 4), idx = new Uint32Array((n - 1) * 6);
  for (let k = 0; k < n; k++) {
    const i = from + k, half = typeof halb === 'number' ? halb : halb[i], q = pose(p, i * p.step), w = inner(p, i, half), s = Math.hypot(1, q.slope);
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
/** Ecken je Punkt des Randstreifens: links vier, rechts vier, dazu zwei für den Boden unter dem Weg */
export const RAND = 10;
export function verge(p: Path, from: number, to: number, halb: number | ArrayLike<number> /* Berg: auch je Punkt */, wide: number, deep: number, grass: [number, number, number], wall: [number, number, number], opt: { lim?: (i: number, side: number) => number; y?: (i: number) => number | null; /** Gepflasterter Rand in der Stadt: fast bündig mit dem Boden, ohne sichtbare Böschung */ flat?: (i: number) => boolean; /** Hier schließt eine Straße an: an Punkt i liegt der Randstreifen auf dieser Seite tiefer, unter ihr */ skip?: (i: number, side: number) => boolean } = {}): Mesh {
  const n = to - from + 1, V = RAND, pos = new Float32Array(n * V * 3), norm = new Float32Array(n * V * 3), col = new Float32Array(n * V * 3), idx: number[] = [], off = new Uint8Array(n);
  for (let k = 0; k < n; k++) { const yy = opt.y ? opt.y(from + k) : 0; if (yy === null) off[k] = 1; }
  for (let k = 0; k < n; k++) {
    const i = from + k, half = typeof halb === 'number' ? halb : halb[i], q = pose(p, i * p.step), a = inner(p, i, half), yy = opt.y?.(i) ?? q.y, wl = opt.lim ? [Math.max(.15, Math.min(wide, opt.lim(i, 0))), Math.max(.15, Math.min(wide, opt.lim(i, 1)))] : [wide, wide], b = [inner(p, i, half + wl[0])[0], inner(p, i, half + wl[1])[1]];
    for (let side = 0; side < 2; side++) {
      const s = side ? 1 : -1, rx = -q.hz * s, rz = q.hx * s, o = k * V + side * 4; // side 1: rechts
      // Bis ans Wasser gekürzt endet der Streifen als senkrechte Kaimauer
      const tief = opt.skip?.(i, side) ? .14 : 0, cut = wl[side] < wide - .01, flat = !cut && !!opt.flat?.(i), pts = cut ? [[a[side], -.02], [b[side], -.05], [b[side], -.05], [b[side] + .05, -deep]] : flat ? [[a[side], -.02], [b[side], -.25], [b[side], -.25], [b[side] + .4, -deep]] : [[a[side], -.02], [b[side], -.18], [b[side], -.18], [b[side] + .4, -deep]];
      pts.forEach(([w, dy], j) => { pos.set([q.x + rx * w, yy + dy - (j < 3 ? tief : 0), q.z + rz * w], (o + j) * 3); norm.set(j < 2 || flat ? [0, 1, 0] : [rx, .15, rz], (o + j) * 3); col.set(j < 2 ? grass : wall, (o + j) * 3); });
      if (k < n - 1 && !off[k] && !off[k + 1] && /* Berg: lim unter 0 heißt, hier liegt schon die Fahrbahn des anderen Asts */ !(opt.lim && (opt.lim(i, side) < 0 || opt.lim(i + 1, side) < 0))) for (const j of [0, 2]) { const c = o + j, d = c + V; if (side) idx.push(c, c + 1, d, c + 1, d + 1, d); else idx.push(c, d, c + 1, c + 1, d, d + 1); }
    }
    // Boden unter dem Weg, ein Stück breiter als er
    { const o = k * V + 8, w = [0, 1].map(s => wl[s] < .2 ? a[s] - .1 /* Berg: innen in der Kehre nicht unter die Fahrbahn des anderen Asts hinaus */ : Math.min(b[s], half + 2.7)); pos.set([q.x + q.hz * w[0], yy - .2, q.z - q.hx * w[0], q.x - q.hz * w[1], yy - .2, q.z + q.hx * w[1]], o * 3); norm.set([0, 1, 0, 0, 1, 0], o * 3); col.set([...grass, ...grass], o * 3); if (k < n - 1 && !off[k] && !off[k + 1] && /* Berg: in der Kehre stünde sie über dem anderen Ast */ !(opt.lim && [i, i + 1].some(e => opt.lim!(e, 0) < 0 || opt.lim!(e, 1) < 0))) idx.push(o, o + 1, o + V, o + 1, o + V + 1, o + V); }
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

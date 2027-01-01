// 3D-Welt: Brücken der Karte. Alle Brückenwege, die hinter- und nebeneinander liegen, ergeben zusammen EIN Bauwerk mit einer Achse und einer linken und rechten Kante.
// Wo die Karte den Umriss der Brücke kennt, kommen Breite, Pfeiler und Widerlager von dort. Nur Zahlen, ohne three: läuft im Faden der Kacheln und genauso in der Prüfung.
// Alles hängt nur von der Karte ab, nicht davon, welche Kachel gerade rechnet. Darum treffen sich die Stücke zweier Kacheln am Rand
import type { Way } from './worldroads.ts';

/** Ein Brückenweg, an den Rändern seiner Kachel abgeschnitten */
export type Teil = { pts: number[]; cls: string; sub: string; /** halbe Fahrbahn, Gehweg je Seite */ half: number; walk: number; rail: 0 | 1 | 2; ebene: number; name: string; /** Nummer in der Wegliste der Kachel, die gerade rechnet, sonst -1 */ nr: number; L: number; /** Weg, der am Anfang (0) und am Ende (1) auf dem Land weitergeht: ab der Brücke, mit seiner Nummer. drauf: so viele Meter davon liegen noch auf dem Bauwerk, sie sind in pts schon enthalten */ an?: ({ pts: number[]; nr: number; ende: 0 | 1; drauf: number } | null)[] };
/** Was eine Kachel über ihre Brücken weiß. kasten: x0, z0, x1, z1 */
export type Blatt = { id: string; kasten: [number, number, number, number]; teile: Teil[]; /** Umrisse von Brücken, je Fläche ihre Ringe */ flaechen: number[][][]; /** Wasserflächen nahe den Brücken, je Fläche ihre Ringe */ wasser?: number[][][] };

type Merkmal = { type: number; properties: Record<string, unknown>; loadGeometry(): { x: number; y: number }[][] };
type Schicht = { length: number; extent: number; feature(i: number): Merkmal };
/** Schneidet einen Linienzug am Kasten ab. Antwort: die Stücke darin */
function kappe(p: ArrayLike<number>, [x0, z0, x1, z1]: readonly number[]): number[][] {
  const out: number[][] = []; let cur: number[] = [];
  for (let i = 0; i + 3 < p.length; i += 2) {
    const ax = p[i], az = p[i + 1], ex = p[i + 2] - ax, ez = p[i + 3] - az; let t0 = 0, t1 = 1;
    for (const [d, q] of [[-ex, ax - x0], [ex, x1 - ax], [-ez, az - z0], [ez, z1 - az]]) { if (Math.abs(d) < 1e-12) { if (q < 0) t0 = 2; } else if (d < 0) t0 = Math.max(t0, q / d); else t1 = Math.min(t1, q / d); }
    if (t0 >= t1) { if (cur.length > 2) out.push(cur); cur = []; continue; }
    if (!cur.length || t0 > 0) { if (cur.length > 2) out.push(cur); cur = [ax + ex * t0, az + ez * t0]; } cur.push(ax + ex * t1, az + ez * t1); if (t1 < 1) { out.push(cur); cur = []; }
  }
  if (cur.length > 2) out.push(cur); return out;
}
const laenge = (p: ArrayLike<number>) => { let l = 0; for (let i = 0; i + 3 < p.length; i += 2) l += Math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]); return l; };

/** Liest die Brücken einer Kartenkachel. ways: dieselbe Wegliste, die das Straßennetz bekommt. breite: halbe Fahrbahn, Gehweg und Art des Gleises eines Wegs, null: kein Weg */
export function blattVon(id: string, l: Schicht | undefined, ways: Way[], X: (u: number) => number, Z: (v: number) => number, breite: (w: Way) => { half: number; walk: number; rail: 0 | 1 | 2 } | null, eigen: boolean, wasser?: Schicht): Blatt {
  const B: Blatt = { id, kasten: [X(0), Math.min(Z(0), Z(1)), X(1), Math.max(Z(0), Z(1))], teile: [], flaechen: [] }; if (!l) return B; const ebene = new Map<string, number>();
  for (let i = 0; i < l.length; i++) { const f = l.feature(i), p = f.properties; if (p.brunnel !== 'bridge' || Number(p.layer ?? 0) < 0) continue; const e = l.extent, g = f.loadGeometry();
    if (f.type === 3 && p.class === 'bridge') B.flaechen.push(g.filter(r => r.length > 3).map(r => r.flatMap(q => [X(q.x / e), Z(q.y / e)])));
    else if (f.type === 2) for (const r of g) if (r.length > 1) ebene.set(Math.fround(X(r[0].x / e)) + ',' + Math.fround(Z(r[0].y / e)), Number(p.layer ?? 0)); }
  // Wege auf dem Land nach ihren Enden, um die Straße hinter der Brücke zu finden
  const ort = (p: ArrayLike<number>, e: 0 | 1) => { const i = e ? p.length - 2 : 0; return Math.round(p[i] * 10) + ',' + Math.round(p[i + 1] * 10); }, land = new Map<string, [nr: number, ende: 0 | 1][]>(); ways.forEach((w, nr) => { if (w.bridge || w.area || w.pts.length < 4 || !breite(w)) return; for (const e of [0, 1] as const) { const k = ort(w.pts, e), q = land.get(k); if (q) q.push([nr, e]); else land.set(k, [[nr, e]]); } });
  const weiterAn = (w: Way, s: { rail: number }, e: 0 | 1): NonNullable<Teil['an']>[number] => { const p = w.pts, i = e ? p.length - 2 : 0, j = e ? i - 2 : 2, hx = p[i] - p[j], hz = p[i + 1] - p[j + 1]; let best: [number, 0 | 1] | null = null, c = .6; for (const [nr, a] of land.get(ort(p, e)) ?? []) { const q = ways[nr], r = q.pts, u = a ? r.length - 2 : 0, v = a ? u - 2 : 2; if ((q.cls === 'path') !== (w.cls === 'path') || breite(q)!.rail !== s.rail) continue; const g = winkel(hx, hz, r[v] - r[u], r[v + 1] - r[u + 1]); if (g > c) { c = g; best = [nr, a]; } } if (!best) return null;
    const r = ways[best[0]].pts, pts: number[] = []; for (let k = 0; k < r.length; k += 2) { const o = best[1] ? r.length - 2 - k : k; pts.push(r[o], r[o + 1]); if (laenge(pts) > 80) break; } return { pts, nr: eigen ? best[0] : -1, ende: best[1], drauf: 0 }; };
  ways.forEach((w, nr) => { if (!w.bridge || w.area) return; const s = breite(w); if (!s) return; for (const pts of kappe(w.pts, B.kasten)) { const L = laenge(pts); if (L <= .8) continue; const e = w.pts.length, m = pts.length, an = [Math.hypot(pts[0] - w.pts[0], pts[1] - w.pts[1]) < .05 ? weiterAn(w, s, 0) : null, Math.hypot(pts[m - 2] - w.pts[e - 2], pts[m - 1] - w.pts[e - 1]) < .05 ? weiterAn(w, s, 1) : null]; B.teile.push({ pts, cls: w.cls, sub: w.sub, ...s, ebene: ebene.get(w.pts[0] + ',' + w.pts[1]) ?? 0, name: '', nr: eigen ? nr : -1, L, an }); } });
  if (wasser) { B.wasser = []; if (B.teile.length) { let ax = Infinity, az = Infinity, bx = -Infinity, bz = -Infinity; for (const q of B.teile) for (let i = 0; i < q.pts.length; i += 2) { ax = Math.min(ax, q.pts[i] - 40); bx = Math.max(bx, q.pts[i] + 40); az = Math.min(az, q.pts[i + 1] - 40); bz = Math.max(bz, q.pts[i + 1] + 40); }
    for (let i = 0; i < wasser.length; i++) { const q = wasser.feature(i); if (q.type !== 3) continue; const e = wasser.extent, ringe = q.loadGeometry().filter(r => r.length > 3).map(r => r.flatMap(p => [X(p.x / e), Z(p.y / e)])); if (ringe.some(r => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (let k = 0; k < r.length; k += 2) { a = Math.min(a, r[k]); c = Math.max(c, r[k]); b = Math.min(b, r[k + 1]); d = Math.max(d, r[k + 1]); } return a < bx && c > ax && b < bz && d > az; })) B.wasser.push(ringe); } } }
  return B;
}
/** Diese Nachbarkacheln werden noch gebraucht: dort geht eine Brücke weiter. Antwort: [dx, dz] ab der Kachel des Blatts */
export function weiter(B: Blatt): [number, number][] {
  const [x0, z0, x1, z1] = B.kasten, out = new Map<string, [number, number]>(), rand = (x: number, z: number, d: number) => { const a = x < x0 + d ? -1 : x > x1 - d ? 1 : 0, b = z < z0 + d ? -1 : z > z1 - d ? 1 : 0; if (a) out.set(a + ',0', [a, 0]); if (b) out.set('0,' + b, [0, b]); if (a && b) out.set(a + ',' + b, [a, b]); };
  for (const t of B.teile) for (const i of [0, t.pts.length - 2]) rand(t.pts[i], t.pts[i + 1], .5); return [...out.values()];
}

/** Meter je Schritt der Achse */
export const SCHRITT = 1;
export type Pfeiler = { /** Meter auf der Achse */ s: number; dick: number; /** Vorsprung vor die Kante, links und rechts */ vl: number; vr: number; form: 'spitz' | 'rund' | 'eckig' };
export type Bau = {
  key: string; teile: Teil[]; /** Achse: x, z je SCHRITT */ x: Float64Array; z: Float64Array; /** Richtung der Achse */ hx: Float64Array; hz: Float64Array; n: number; L: number;
  /** Kante links (negativ) und rechts von der Achse, ohne Vorsprünge */ li: Float32Array; re: Float32Array; /** Kante samt Vorsprüngen, wie der Umriss sie zeigt */ rl: Float32Array; rr: Float32Array;
  /** 1: hier liegt ein Brückenweg, 0: der Umriss reicht weiter, der Weg ist hier schon Straße */ weg: Uint8Array; /** Von der Karte: Pfeiler aus dem Umriss */ pfeiler: Pfeiler[]; umriss: boolean;
};

const winkel = (ax: number, az: number, bx: number, bz: number) => (ax * bx + az * bz) / (Math.hypot(ax, az) * Math.hypot(bx, bz) || 1);
/** Vereinigen-und-Finden */
const gruppen = (n: number) => { const p = Array.from({ length: n }, (_, i) => i), find = (i: number): number => p[i] === i ? i : p[i] = find(p[i]); return { find, eins: (a: number, b: number) => { a = find(a); b = find(b); if (a !== b) p[Math.max(a, b)] = Math.min(a, b); } }; };
/** Liegt der Punkt in der Fläche (gerade-ungerade)? */
export const inFlaeche = (ringe: number[][], x: number, z: number) => { let d = false; for (const r of ringe) for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if ((r[i + 1] > z) !== (r[j + 1] > z) && x < (r[j] - r[i]) * (z - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) d = !d; return d; };
const kiste = (r: number[][]) => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (const q of r) for (let i = 0; i < q.length; i += 2) { a = Math.min(a, q[i]); c = Math.max(c, q[i]); b = Math.min(b, q[i + 1]); d = Math.max(d, q[i + 1]); } return [a, b, c, d]; };
/** Punkt und Richtung bei d Metern auf einem Linienzug */
function auf(p: number[], d: number): [number, number, number, number] { for (let i = 0; i + 3 < p.length; i += 2) { const ex = p[i + 2] - p[i], ez = p[i + 3] - p[i + 1], l = Math.hypot(ex, ez); if (d <= l || i + 5 >= p.length) { const t = l ? d / l : 0; return [p[i] + ex * t, p[i + 1] + ez * t, ex / (l || 1), ez / (l || 1)]; } d -= l; } return [p[0], p[1], 1, 0]; }
/** Nächster Punkt auf einem Linienzug: Abstand, Richtung dort, Meter */
function naechst(p: number[], x: number, z: number): [d: number, hx: number, hz: number, s: number] { let best = Infinity, hx = 1, hz = 0, bs = 0, s = 0; for (let i = 0; i + 3 < p.length; i += 2) { const ex = p[i + 2] - p[i], ez = p[i + 3] - p[i + 1], l2 = ex * ex + ez * ez || 1e-9, l = Math.sqrt(l2), t = Math.max(0, Math.min(1, ((x - p[i]) * ex + (z - p[i + 1]) * ez) / l2)), d = Math.hypot(x - p[i] - ex * t, z - p[i + 1] - ez * t); if (d < best) { best = d; hx = ex / l; hz = ez / l; bs = s + t * l; } s += l; } return [best, hx, hz, bs]; }

/** Manche Stege stehen in der Karte als ein Weg, der drüben umkehrt und zurückläuft (Paris, Passerelle Senghor). Für das Bauwerk zählt der Hinweg */
function ohneRing(t: Teil): Teil { const p = t.pts, e = p.length; if (e < 8 || t.L < 60 || Math.hypot(p[e - 2] - p[0], p[e - 1] - p[1]) > 1.2) return t; let k = 0, w = 0; for (let i = 2; i < e; i += 2) { const d = Math.hypot(p[i] - p[0], p[i + 1] - p[1]); if (d > w) { w = d; k = i; } } if (w < t.L * .4) return t; const pts = p.slice(0, k + 2); return { ...t, pts, L: laenge(pts) }; }
/** Alle Bauwerke aus den Blättern mehrerer Kacheln */
export function bauwerke(blaetter: Blatt[]): Bau[] {
  const B = blaetter.slice().sort((a, b) => a.id < b.id ? -1 : 1), T = B.flatMap(b => b.teile).map(ohneRing), F = B.flatMap(b => b.flaechen).filter(r => r.length), FK = F.map(kiste), n = T.length; if (!n) return [];
  // Umrisse, die über den Kachelrand gehen, gehören zusammen
  const fg = gruppen(F.length); for (let i = 0; i < F.length; i++) for (let j = i + 1; j < F.length; j++) { const a = FK[i], b = FK[j]; if (a[0] > b[2] || b[0] > a[2] || a[1] > b[3] || b[1] > a[3]) continue; let innen = 0; for (const [p, q] of [[F[i], F[j]], [F[j], F[i]]]) { const r = p[0]; for (let k = 0; k < r.length; k += 2) if (inFlaeche(q, r[k], r[k + 1])) innen++; } if (innen > 1) fg.eins(i, j); }
  /** In welchem Umriss liegt der Weg zum größeren Teil? */
  const inF = T.map(t => { const m = Math.max(3, Math.ceil(t.L / 3)), zahl = new Map<number, number>(); for (let k = 0; k < m; k++) { const [x, z] = auf(t.pts, t.L * (k + .5) / m); for (let f = 0; f < F.length; f++) { const q = FK[f]; if (x < q[0] || x > q[2] || z < q[1] || z > q[3] || !inFlaeche(F[f], x, z)) continue; const g = fg.find(f); zahl.set(g, (zahl.get(g) ?? 0) + 1); break; } } let best = -1, c = m * .55; for (const [g, k] of zahl) if (k > c) { c = k; best = g; } return best; });
  const g = gruppen(n), enden = (t: Teil): [number, number, number, number][] => { const p = t.pts, e = p.length; return [[p[0], p[1], p[2] - p[0], p[3] - p[1]], [p[e - 2], p[e - 1], p[e - 4] - p[e - 2], p[e - 3] - p[e - 1]]]; };
  // Nur Wege vergleichen, deren Kästen sich mit etwas Luft berühren: der Reihe nach von Westen
  const TK = T.map(t => { const k = kiste([t.pts]), r = t.half + t.walk + 3; return [k[0] - r, k[1] - r, k[2] + r, k[3] + r]; }), reihe = T.map((_, i) => i).sort((a, b) => TK[a][0] - TK[b][0] || a - b);
  for (let u = 0; u < n; u++) for (let v = u + 1; v < n && TK[reihe[v]][0] <= TK[reihe[u]][2]; v++) { const i = Math.min(reihe[u], reihe[v]), j = Math.max(reihe[u], reihe[v]), a = T[i], b = T[j]; if (TK[i][1] > TK[j][3] || TK[j][1] > TK[i][3] || g.find(i) === g.find(j)) continue;
    if (inF[i] >= 0 && inF[i] === inF[j]) { g.eins(i, j); continue; }
    // Hintereinander: Ende an Ende, etwa gleiche Richtung
    if (enden(a).some(p => enden(b).some(q => Math.hypot(p[0] - q[0], p[1] - q[1]) < 1.2 && winkel(p[2], p[3], q[2], q[3]) < -.72))) { g.eins(i, j); continue; }
    if (inF[i] >= 0 && inF[j] >= 0) continue;
    // Nebeneinander: höchstens 6 m Luft zwischen den Rändern. Eine Eisenbahn hat ihr eigenes Bauwerk, außer sie liegt dicht an dicht
    const [k, q] = a.L < b.L ? [a, b] : [b, a], luft = (k.rail === 1) !== (q.rail === 1) ? .8 : 6, m = Math.max(3, Math.ceil(k.L / 6)); let nah = 0; for (let u = 0; u < m; u++) { const [x, z, hx, hz] = auf(k.pts, k.L * (u + .5) / m), [d, ex, ez, s] = naechst(q.pts, x, z); if (s > .01 && s < q.L - .01 && Math.abs(hx * ex + hz * ez) > .95 && d < k.half + k.walk + q.half + q.walk + luft) nah++; } if (nah >= m * .5 && nah * k.L / m > Math.min(8, k.L * .6)) g.eins(i, j); }
  const je = new Map<number, number[]>(); for (let i = 0; i < n; i++) { const k = g.find(i), l = je.get(k); if (l) l.push(i); else je.set(k, [i]); }
  const out: Bau[] = []; for (const l of je.values()) { const fl = new Set(l.map(i => inF[i]).filter(q => q >= 0)), b = eins(l.map(i => T[i]), F.filter((_, i) => fl.has(fg.find(i)))); if (b) out.push(b); } return out;
}

/** Reiht Wege Ende an Ende auf und nimmt die längste Kette */
function kette(T: Teil[]): number[] {
  const frei = T.map((_, i) => i).sort((a, b) => T[b].L - T[a].L), weg = new Set<number>(); let best: number[] = [], bl = 0; /** Die längste Kette aus Straßen. Läuft der längste Gehweg um einen Turm herum, gibt die Straße die Achse vor */ let auto: number[] = [], al = 0;
  for (const i0 of frei) { if (weg.has(i0)) continue; weg.add(i0); let p = T[i0].pts.slice();
    for (const _ of [0, 1]) { for (;;) { const e = p.length, x = p[e - 2], z = p[e - 1], hx = x - p[e - 4], hz = z - p[e - 3]; let nimm = -1, um = false, c = .72; for (const j of frei) { if (weg.has(j)) continue; const q = T[j].pts, m = q.length; /* Ein Weg, der die Kette zum Ring schließt (Paris, Passerelle Senghor: oberer und unterer Weg treffen sich an beiden Ufern), gibt keine Achse */ if (T[j].L > 12 && [0, m - 2].some(k => Math.hypot(q[k] - p[0], q[k + 1] - p[1]) < 1.2)) continue; if (Math.hypot(q[0] - x, q[1] - z) < 1.2) { const w = winkel(hx, hz, q[2] - q[0], q[3] - q[1]); if (w > c) { c = w; nimm = j; um = false; } } if (Math.hypot(q[m - 2] - x, q[m - 1] - z) < 1.2) { const w = winkel(hx, hz, q[m - 4] - q[m - 2], q[m - 3] - q[m - 1]); if (w > c) { c = w; nimm = j; um = true; } } }
        if (nimm < 0) break; weg.add(nimm); const q = T[nimm].pts; if (um) for (let k = q.length - 4; k >= 0; k -= 2) p.push(q[k], q[k + 1]); else p.push(...q.slice(2)); }
      const r: number[] = []; for (let k = p.length - 2; k >= 0; k -= 2) r.push(p[k], p[k + 1]); p = r; }
    const L = laenge(p); if (L > bl + .5) { bl = L; best = p; } if (T[i0].cls !== 'path' && L > al + .5) { al = L; auto = p; } }
  const krumm = (p: number[], l: number) => l / (Math.hypot(p[p.length - 2] - p[0], p[p.length - 1] - p[1]) || 1); return auto !== best && al > bl * .85 && krumm(auto, al) < krumm(best, bl) - .02 ? auto : best;
}
/** Gleitender Median über r Werte nach jeder Seite, an den Enden nur, was da ist */
const median = (v: ArrayLike<number>, r: number) => Float32Array.from({ length: v.length }, (_, i) => { const l: number[] = []; for (let k = Math.max(0, i - r); k <= Math.min(v.length - 1, i + r); k++) if (isFinite(v[k])) l.push(v[k]); return l.length ? l.sort((a, b) => a - b)[l.length >> 1] : NaN; });
const mittel = (v: ArrayLike<number>, r: number) => Float32Array.from({ length: v.length }, (_, i) => { const q = Math.min(r, i, v.length - 1 - i); let s = 0; for (let k = i - q; k <= i + q; k++) s += v[k]; return s / (2 * q + 1); });

function eins(T: Teil[], F: number[][][]): Bau | null {
  let p = kette(T); if (p.length < 4 || laenge(p) < 2) return null;
  // Immer dieselbe Laufrichtung, egal welche Kachel rechnet
  if (p[0] > p[p.length - 2] + .01 || Math.abs(p[0] - p[p.length - 2]) <= .01 && p[1] > p[p.length - 1]) { const r: number[] = []; for (let k = p.length - 2; k >= 0; k -= 2) r.push(p[k], p[k + 1]); p = r; }
  // Der Umriss reicht oft weiter als der Weg: dort geradeaus verlängern, höchstens 60 m
  // Enden parallele Wege weiter draußen als die Kette, reicht das Bauwerk bis zu ihnen
  { const e = p.length, L0 = laenge(p), A = auf(p, Math.min(8, L0 / 2)), C = auf(p, Math.max(L0 - 8, L0 / 2)), ende = (x: number, z: number, vx: number, vz: number) => { const l = Math.hypot(x - vx, z - vz) || 1, hx = (x - vx) / l, hz = (z - vz) / l; let weit = 0; for (const t of T) for (const k of [0, t.pts.length - 2]) { const dx = t.pts[k] - x, dz = t.pts[k + 1] - z, v = dx * hx + dz * hz; if (v > weit && v < 14 && Math.abs(dx * hz - dz * hx) < 40) weit = v; } return weit > .3 ? [x + hx * weit, z + hz * weit] : null; }, a = ende(p[0], p[1], A[0], A[1]), c = ende(p[e - 2], p[e - 1], C[0], C[1]); if (a) p = [...a, ...p]; if (c) p = [...p, ...c]; }
  const kern = laenge(p); let vor = 0, nach = 0; if (F.length) { const e = p.length, ri = (ax: number, az: number, bx: number, bz: number) => { const l = Math.hypot(bx - ax, bz - az) || 1; return [(bx - ax) / l, (bz - az) / l]; }, A = auf(p, Math.min(8, kern / 2)), C = auf(p, Math.max(kern - 8, kern / 2)), [ax, az] = ri(A[0], A[1], p[0], p[1]), [bx, bz] = ri(C[0], C[1], p[e - 2], p[e - 1]), da = (x: number, z: number) => F.some(f => inFlaeche(f, x, z));
    while (vor < 60 && da(p[0] + ax * (vor + 1), p[1] + az * (vor + 1))) vor++; while (nach < 60 && da(p[e - 2] + bx * (nach + 1), p[e - 1] + bz * (nach + 1))) nach++; if (vor) p = [p[0] + ax * vor, p[1] + az * vor, ...p]; if (nach) p = [...p, p[p.length - 2] + bx * nach, p[p.length - 1] + bz * nach]; }
  const L = laenge(p), n = Math.max(3, Math.round(L / SCHRITT) + 1), rx = new Float64Array(n), rz = new Float64Array(n); for (let i = 0; i < n; i++) { const q = auf(p, L * i / (n - 1)); rx[i] = q[0]; rz[i] = q[1]; }
  const glatt = (v: Float64Array) => Float64Array.from(v, (_, i) => { const r = Math.min(4, i, n - 1 - i); let s = 0; for (let k = i - r; k <= i + r; k++) s += v[k]; return s / (2 * r + 1); }), x = glatt(glatt(rx)), z = glatt(glatt(rz)), hx = new Float64Array(n), hz = new Float64Array(n);
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 2), b = Math.min(n - 1, i + 2), l = Math.hypot(x[b] - x[a], z[b] - z[a]) || 1; hx[i] = (x[b] - x[a]) / l; hz[i] = (z[b] - z[a]) / l; }
  const li = new Float32Array(n), re = new Float32Array(n), weg = new Uint8Array(n), wl = new Float32Array(n).fill(NaN), wr = new Float32Array(n).fill(NaN);
  /** Schnitt der Querlinie an Punkt i mit einer Strecke a-b: Abstand von der Achse, rechts positiv */
  const quer = (i: number, ax: number, az: number, bx: number, bz: number) => { const da = (ax - x[i]) * hx[i] + (az - z[i]) * hz[i], db = (bx - x[i]) * hx[i] + (bz - z[i]) * hz[i]; if ((da > 0) === (db > 0)) return NaN; const t = da / (da - db), px = ax + (bx - ax) * t - x[i], pz = az + (bz - az) * t - z[i]; return -px * hz[i] + pz * hx[i]; };
  for (let i = 0; i < n; i++) { let a = Infinity, b = -Infinity; for (const t of T) for (let k = 0; k + 3 < t.pts.length; k += 2) { if (Math.abs((t.pts[k] + t.pts[k + 2]) / 2 - x[i]) + Math.abs((t.pts[k + 1] + t.pts[k + 3]) / 2 - z[i]) > 90 + t.L) continue; const q = quer(i, t.pts[k], t.pts[k + 1], t.pts[k + 2], t.pts[k + 3]); if (isNaN(q) || Math.abs(q) > 60 || Math.abs(winkel(t.pts[k + 2] - t.pts[k], t.pts[k + 3] - t.pts[k + 1], hx[i], hz[i])) < .8) continue; const w = t.half + t.walk; a = Math.min(a, q - w); b = Math.max(b, q + w); } if (a < b) { wl[i] = a; wr[i] = b; weg[i] = 1; } }
  if (!weg.includes(1)) return null;
  // Lücken in den Wegen (Enden schräg abgeschnitten) übernehmen den Nachbarn
  const fuelle = (v: Float32Array) => { let k = v.findIndex(q => !isNaN(q)); if (k < 0) return; v.fill(v[k], 0, k); for (let i = k + 1; i < n; i++) if (isNaN(v[i])) v[i] = v[i - 1]; }; fuelle(wl); fuelle(wr);
  // An den Enden sind parallele Wege oft verschieden lang: dort gilt die Breite weiter innen
  { const r = Math.min(6, n >> 3); for (let i = 0; i < r; i++) { wl[i] = Math.min(wl[i], wl[r]); wr[i] = Math.max(wr[i], wr[r]); wl[n - 1 - i] = Math.min(wl[n - 1 - i], wl[n - 1 - r]); wr[n - 1 - i] = Math.max(wr[n - 1 - i], wr[n - 1 - r]); } }
  const rl = new Float32Array(n).fill(NaN), rr = new Float32Array(n).fill(NaN); let bekannt = 0;
  if (F.length) for (let i = 0; i < n; i++) { const iv: [number, number][] = []; for (const f of F) { const xs: number[] = []; for (const r of f) for (let k = 0, j = r.length - 2; k < r.length; j = k, k += 2) { const q = quer(i, r[j], r[j + 1], r[k], r[k + 1]); if (!isNaN(q) && Math.abs(q) < 90) xs.push(q); } xs.sort((a, b) => a - b); for (let k = 0; k + 1 < xs.length; k += 2) iv.push([xs[k], xs[k + 1]]); }
    let a = Infinity, b = -Infinity; const m = (wl[i] + wr[i]) / 2; for (const q of iv) if (q[0] < Math.max(m, wr[i] - 1) && q[1] > Math.min(m, wl[i] + 1)) { a = Math.min(a, q[0]); b = Math.max(b, q[1]); } if (a < b - 1) { rl[i] = a; rr[i] = b; bekannt++; } }
  const umriss = bekannt > n * .6; if (umriss) { fuelle(rl); fuelle(rr); } else { rl.set(wl); rr.set(wr); }
  // Kante ohne Pfeilervorsprünge: im Umriss sind die Vorsprünge kurz, die gerade Kante dazwischen ist lang. Der Median über gut ein Joch lässt sie weg
  const r = umriss ? Math.min(14, Math.max(3, Math.floor(n / 5))) : 3, kl = umriss ? median(rl, r) : rl, kr = umriss ? median(rr, r) : rr; for (let i = 0; i < n; i++) { li[i] = umriss ? kl[i] : Math.min(kl[i], -.9); re[i] = umriss ? kr[i] : Math.max(kr[i], .9); }
  li.set(mittel(mittel(li, 5), 5)); re.set(mittel(mittel(re, 5), 5));
  const pf: Pfeiler[] = []; if (umriss) { const vl = Float32Array.from(rl, (v, i) => li[i] - v), vr = Float32Array.from(rr, (v, i) => v - re[i]), stellen: { s: number; d: number; v: number; voll: number; seite: number }[] = [];
    for (const [v, seite] of [[vl, 0], [vr, 1]] as const) for (let i = 0; i < n; i++) { if (v[i] < .55) continue; let j = i, m = 0, sum = 0; while (j < n && v[j] >= .55) { m = Math.max(m, v[j]); sum += v[j]; j++; } const d = j - i; if (d >= 2 && d <= 26) stellen.push({ s: (i + j - 1) / 2 * SCHRITT, d: d * SCHRITT, v: m, voll: sum / d / m, seite }); i = j; }
    // Links und rechts gehören zusammen, auch wenn die Brücke schräg zum Fluss steht
    const L0 = stellen.filter(q => !q.seite), R0 = stellen.filter(q => q.seite), nimm = new Set<typeof stellen[number]>(); for (const a of L0) { let b: typeof a | null = null; for (const q of R0) if (!nimm.has(q) && Math.abs(q.s - a.s) < Math.max(7, (a.d + q.d) * .7) && (!b || Math.abs(q.s - a.s) < Math.abs(b.s - a.s))) b = q; if (b) nimm.add(b); const voll = b ? (a.voll + b.voll) / 2 : a.voll; pf.push({ s: b ? (a.s + b.s) / 2 : a.s, dick: b ? Math.min(a.d, b.d) : a.d, vl: a.v, vr: b ? b.v : 0, form: voll < .66 ? 'spitz' : voll < .86 ? 'rund' : 'eckig' }); }
    for (const q of R0) if (!nimm.has(q)) pf.push({ s: q.s, dick: q.d, vl: 0, vr: q.v, form: q.voll < .66 ? 'spitz' : q.voll < .86 ? 'rund' : 'eckig' }); pf.sort((a, b) => a.s - b.s); }
  // Reicht das Bauwerk weiter als der Brückenweg, gehört das Stück Straße davor noch darauf
  const b: Bau = { key: '', teile: [], x, z, hx, hz, n, L, li, re, rl, rr, weg, pfeiler: pf, umriss }; T = T.map(t => { if (!t.an?.some(q => q)) return t; let pts = t.pts; const an = t.an.map((a, e) => { if (!a) return null; const l = laenge(a.pts); let d = 0; while (d + .5 < l) { const q = auf(a.pts, d + .5), o = lage(b, q[0], q[1], 0); if (!o || o.s <= 0 || o.s >= L) break; d += .5; } if (d < .4) return a; const dazu: number[] = [], [ex, ez] = auf(a.pts, d); let s = 0; for (let k = 2; k < a.pts.length; k += 2) { s += Math.hypot(a.pts[k] - a.pts[k - 2], a.pts[k + 1] - a.pts[k - 1]); if (s >= d - .01) break; dazu.push(a.pts[k], a.pts[k + 1]); } dazu.push(ex, ez); if (e) pts = [...pts, ...dazu]; else { const r: number[] = []; for (let k = dazu.length - 2; k >= 0; k -= 2) r.push(dazu[k], dazu[k + 1]); pts = [...r, ...pts]; } return { ...a, drauf: d }; }); return { ...t, pts, an, L: laenge(pts) }; });
  const m = n >> 1, rund = (v: number) => Math.round(v); return { key: `${rund(x[m])},${rund(z[m])},${rund(L)}`, teile: T, x, z, hx, hz, n, L, li, re, rl, rr, weg, pfeiler: pf, umriss };
}

/** Lage eines Punktes zur Brücke: Meter auf der Achse und Abstand nach rechts. null: weiter als rand Meter daneben */
export function lage(b: Bau, px: number, pz: number, rand = 2): { s: number; q: number; i: number } | null {
  let best = Infinity, bi = 0; for (let i = 0; i < b.n; i += 4) { const d = (b.x[i] - px) ** 2 + (b.z[i] - pz) ** 2; if (d < best) { best = d; bi = i; } } for (let i = Math.max(0, bi - 4); i <= Math.min(b.n - 1, bi + 4); i++) { const d = (b.x[i] - px) ** 2 + (b.z[i] - pz) ** 2; if (d < best) { best = d; bi = i; } }
  const dx = px - b.x[bi], dz = pz - b.z[bi], l = dx * b.hx[bi] + dz * b.hz[bi], q = -dx * b.hz[bi] + dz * b.hx[bi], e = b.L / (b.n - 1), s = bi * e + l; if (s < -rand || s > b.L + rand || q < b.li[bi] - rand || q > b.re[bi] + rand) return null; return { s: Math.max(0, Math.min(b.L, s)), q, i: bi };
}

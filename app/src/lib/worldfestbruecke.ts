// 3D-Welt: Brücken mit festen Maßen (Golden Gate, Brooklyn). Die Karte kennt nur ihre Wege, nicht Lage der Kanten und Höhe der Fahrbahn. Zahlen in festbruecken.json, das auch mark_usa_bruecken.py liest: Türme, Seile und Geländer kommen als Wahrzeichen
import LISTE from './festbruecken.json' with { type: 'json' };
import type { Bau, Blatt, Teil } from './worldbridgeplan.ts';
import { PLATTE, type Typ } from './worldbridgetyp.ts';
import { rgb } from './worldmesh.ts';

/** y: Meter auf der Achse nach nord, x: Meter nach rechts */
export type Fest = { id: string; lat: number; lon: number; nord: number; /** Gehwege: Mitte, wie weit daneben die Strecke noch dazugehört, Versatz nach links (der Läufer läuft rechts neben der Linie der Strecke, ohne Versatz im Geländer) */ gang: number[][]; /** nur ein Fußweg */ steg: boolean; achse: number[][]; /** y, halbe Breite */ rand: number[][]; /** y, Höhe der Fahrbahn über dem Meer */ hoch: number[][]; /** So viele Meter am Anfang und Ende laufen auf das Gelände aus */ auslauf: number[]; /** Mitte, halbe Breite, Lage im Bild der Markierung */ bahnen: number[][]; /** von y bis y steht das Geländer am Wahrzeichen */ schranke: number[][]; /** Um diese Pfeiler führt der Weg herum. seite 0: auf seiner Seite, ab: nur wer so weit von der Mitte läuft */ turm: { y: number; seite: number; ab: number }[]; /** Meter vom Pfeiler, Meter von der Mitte */ um: number[][] };
export const FEST = LISTE as Fest[];
type Geo = (x: number, z: number) => [number, number];

const ROT = rgb('#8c3425'), BRAUN = rgb('#8d8271'), HOLZ = rgb('#9a8f80');
const TYP: Record<string, Typ> = {
  goldengate: { ...PLATTE, id: 'goldengate', scheitel: [1, 0], traeger: ROT, hell: ROT, sims: [.06, .3], dick: .2, fest: [], buckel: 0, belag: { mat: 0, ton: [1.15, 1.13, 1.1], geh: 0, gehTon: [1.75, 1.72, 1.66] } },
  brooklyn: { ...PLATTE, id: 'brooklyn', scheitel: [.9, 0], traeger: BRAUN, hell: BRAUN, sims: [.06, .3], dick: .2, fest: [], buckel: 0, belag: { mat: 0, ton: [1.1, 1.09, 1.07], geh: 0, gehTon: [1.2, 1.18, 1.15] } },
  brooklynsteg: { ...PLATTE, id: 'brooklynsteg', scheitel: [.4, 0], traeger: BRAUN, hell: HOLZ, sims: [.04, .2], dick: .1, fest: [], buckel: 0, belag: { mat: 30, ton: [1, 1, 1], geh: 30, gehTon: [1, 1, 1] } },
};
export const typFest = (f: Fest): Typ => TYP[f.id];

const lin = (l: number[][], y: number) => { let k = 1; while (k < l.length - 1 && l[k][0] < y) k++; const [a, p] = l[k - 1], [c, q] = l[k]; return p + (q - p) * Math.max(0, Math.min(1, (y - a) / (c - a || 1))); };
export const hochFest = (f: Fest, y: number) => lin(f.hoch, y);
export const randFest = (f: Fest, y: number) => lin(f.rand, y);

/** Ort und Meter der Welt ineinander umrechnen */
function rahmen(f: Fest, geo: Geo) {
  const [la, lo] = geo(0, 0), kz = 1000 / (geo(0, 1000)[0] - la), kx = 1000 / (geo(1000, 0)[1] - lo), ox = (f.lon - lo) * kx, oz = (f.lat - la) * kz, w = f.nord * Math.PI / 180, c = Math.cos(w), s = Math.sin(w), m = Math.abs(kx) / (111320 * Math.cos(f.lat * Math.PI / 180));
  return { welt: (x: number, y: number): [number, number] => [ox + (x * c + y * s) * m, oz + (x * s - y * c) * m], hier: (a: number, b: number): [x: number, y: number] => { const e = (a - ox) / m, n = -(b - oz) / m; return [e * c - n * s, e * s + n * c]; } };
}
const LAGE = new WeakMap<Bau, { f: Fest; y0: number; y1: number }>();
/** Meter y im Rahmen der Brücke zu Metern auf der Achse */
function stationen(f: Fest) { const p: number[][] = [[...f.achse[0]].reverse()], y0 = f.achse[0][0], y1 = f.achse[f.achse.length - 1][0]; for (let y = Math.ceil(y0); y <= y1; y++) if (y > y0) p.push([lin(f.achse, y), y]); if (y1 > p[p.length - 1][1]) p.push([lin(f.achse, y1), y1]); /* Ecken der Achse ausrunden */ const o = p.map((q, i) => { const r = Math.min(8, i, p.length - 1 - i); let v = 0; for (let k = i - r; k <= i + r; k++) v += p[k][0]; return [v / (2 * r + 1), q[1]]; }); const l = [0]; for (let i = 1; i < o.length; i++) l.push(l[i - 1] + Math.hypot(o[i][0] - o[i - 1][0], o[i][1] - o[i - 1][1])); return { o, l }; }

/** Das Bauwerk, wie worldbridgebau.ts es braucht: in jeder Kachel dasselbe */
export function bauFest(f: Fest, geo: Geo): Bau {
  const { o, l } = stationen(f), R = rahmen(f, geo), L = l[l.length - 1], n = Math.round(L) + 1, x = new Float64Array(n), z = new Float64Array(n), hx = new Float64Array(n), hz = new Float64Array(n), li = new Float32Array(n), re = new Float32Array(n), ys = new Float64Array(n); let k = 0;
  for (let i = 0; i < n; i++) { const s = L * i / (n - 1); while (k < l.length - 2 && l[k + 1] < s) k++; const t = Math.max(0, Math.min(1, (s - l[k]) / (l[k + 1] - l[k]))), a = o[k], b = o[k + 1], y = a[1] + (b[1] - a[1]) * t; [x[i], z[i]] = R.welt(a[0] + (b[0] - a[0]) * t, y); ys[i] = y; re[i] = randFest(f, y); li[i] = -re[i]; }
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), d = Math.hypot(x[b] - x[a], z[b] - z[a]) || 1; hx[i] = (x[b] - x[a]) / d; hz[i] = (z[b] - z[a]) / d; }
  const b: Bau = { key: 'fest/' + f.id, teile: [], x, z, hx, hz, n, L: 0, li, re, rl: li, rr: re, weg: new Uint8Array(n).fill(1), pfeiler: [], umriss: false }; for (let i = 1; i < n; i++) b.L += Math.hypot(x[i] - x[i - 1], z[i] - z[i - 1]); LAGE.set(b, { f, y0: ys[0], y1: ys[n - 1] }); HOCH.set(b, Float64Array.from(ys, y => hochFest(f, y))); return b;
}
const HOCH = new WeakMap<Bau, Float64Array>();
/** Fahrspuren, ohne Markierung zu einer Fläche je Richtung zusammengefasst */
export const bahnenFest = (b: Bau, bild: boolean) => { const l = LAGE.get(b)?.f.bahnen; if (!l || bild) return l; const o: number[][] = []; for (const [q, h] of l) { const v = o[o.length - 1]; if (v && q - h - v[0] - v[1] < .05) { const a = v[0] - v[1], e = q + h; v[0] = (a + e) / 2; v[1] = (e - a) / 2; } else o.push([q, h, 0, 1]); } return o; };
export const festVon = (b: Bau) => LAGE.get(b)?.f;
const WEICH = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Feste Höhen über das legen, was Strecke oder Ufer ergeben haben. An den Enden bleibt deren Höhe */
export function hebeFest(b: Bau, y: Float64Array, hub: number) { const h = HOCH.get(b), f = LAGE.get(b)?.f; if (!h || !f) return; for (let i = 0; i < b.n; i++) { const s = i * b.L / (b.n - 1), k = (f.auslauf[0] ? WEICH(0, f.auslauf[0], s) : 1) * (f.auslauf[1] ? WEICH(0, f.auslauf[1], b.L - s) : 1); y[i] += (h[i] + hub - y[i]) * k; } }
/** Straßen auf Stelzen, die unter einer dieser Brücken durchführen (FDR Drive unter der Brooklyn Bridge): Die Höhendaten legten sie auf deren Fahrbahn. Senkt sie dort auf 6 m darunter, weich über 160 m */
export function unterFest(F: Fest[], geo: Geo, b: Bau, y: Float64Array) {
  if (!F.length || LAGE.has(b)) return; const e = b.L / (b.n - 1); let ab: Float64Array | null = null;
  for (const f of F) { const R = rahmen(f, geo), y0 = f.achse[0][0], y1 = f.achse[f.achse.length - 1][0]; for (let i = 0; i < b.n; i++) { const [a, q] = R.hier(b.x[i], b.z[i]); if (q < y0 || q > y1 || Math.abs(a - lin(f.achse, q)) > randFest(f, q) + 14) continue; const zuviel = y[i] - (hochFest(f, q) - 6); if (zuviel > 0) { ab ??= new Float64Array(b.n); ab[i] = Math.max(ab[i], zuviel); } } }
  if (!ab) return; const v = ab, tief = new Float64Array(b.n), r = Math.ceil(160 / e); for (let i = 0; i < b.n; i++) if (v[i]) for (let k = Math.max(0, i - r); k <= Math.min(b.n - 1, i + r); k++) tief[k] = Math.max(tief[k], v[i] * (1 - WEICH(0, r, Math.abs(k - i)))); for (let i = 0; i < b.n; i++) y[i] -= tief[i];
}
/** Abschnitte ohne eigene Brüstung: Mitte und halbe Länge in Metern auf der Achse */
export function schrankeFest(b: Bau): [number, number][] { const f = LAGE.get(b)?.f; if (!f) return []; const { o, l } = stationen(f), an = (y: number) => { let i = 0; while (i < o.length - 1 && o[i][1] < y) i++; return l[i] / l[l.length - 1] * b.L; }; return f.schranke.map(([a, c]) => { const p = an(a), q = an(c); return [(p + q) / 2, (q - p) / 2 + .6]; }); }

const nahKasten = (f: Fest, geo: Geo, k: number[], r: number) => { const R = rahmen(f, geo), a = f.achse[0], b = f.achse[f.achse.length - 1], p = [[a[1], a[0]], [0, (a[0] + b[0]) / 2], [b[1], b[0]]].map(q => R.welt(q[0], q[1])), x = p.map(q => q[0]), z = p.map(q => q[1]); return Math.max(...x) + r > k[0] && Math.min(...x) - r < k[2] && Math.max(...z) + r > k[1] && Math.min(...z) - r < k[3]; };
/** Brücken mit festen Maßen, die diese Kachel berühren */
export const festIn = (geo: Geo, kasten: number[]): Fest[] => { const [la, lo] = geo((kasten[0] + kasten[2]) / 2, (kasten[1] + kasten[3]) / 2); return FEST.filter(f => Math.abs(f.lat - la) < .06 && Math.abs(f.lon - lo) < .08 && nahKasten(f, geo, kasten, 60)); };

/** Liegt dieses Stück eines Wegs auf der Brücke und läuft mit ihr? Querende Straßen darunter bleiben */
const drauf = (f: Fest, R: ReturnType<typeof rahmen>, x0: number, z0: number, x1: number, z1: number, bruecke: boolean) => { const a = R.hier(x0, z0), b = R.hier(x1, z1), y = (a[1] + b[1]) / 2, x = (a[0] + b[0]) / 2; if (y < f.achse[0][0] || y > f.achse[f.achse.length - 1][0]) return false; const d = 3, m = lin(f.achse, y), sx = lin(f.achse, y + d) - lin(f.achse, y - d), l = Math.hypot(sx, 2 * d), q = Math.abs(x - m) * 2 * d / l, wx = b[0] - a[0], wy = b[1] - a[1], w = Math.abs(wx * sx + wy * 2 * d) / (l * Math.hypot(wx, wy) || 1); return q < randFest(f, y) + (bruecke ? 2.5 : 0) && w > (bruecke ? .55 : .94); };
/** Ein Linienzug ohne die Stücke auf den Brücken, null: nichts liegt darauf */
export function ohneFest(F: Fest[], geo: Geo, p: ArrayLike<number>, bruecke: boolean): number[][] | null {
  const RS = F.map(f => rahmen(f, geo)), out: number[][] = []; let cur: number[] = [], weg = false; const zu = () => { if (cur.length > 3) out.push(cur); cur = []; };
  for (let i = 0; i + 3 < p.length; i += 2) { const ex = p[i + 2] - p[i], ez = p[i + 3] - p[i + 1], n = Math.max(1, Math.ceil(Math.hypot(ex, ez) / 2)); let ab = -1; for (let j = 0; j < n; j++) { const a = [p[i] + ex * j / n, p[i + 1] + ez * j / n], b = [p[i] + ex * (j + 1) / n, p[i + 1] + ez * (j + 1) / n], da = F.some((f, k) => drauf(f, RS[k], a[0], a[1], b[0], b[1], bruecke)); if (da) { weg = true; if (ab >= 0 && j > ab) cur.push(a[0], a[1]); zu(); ab = -1; } else if (ab < 0) { ab = j; if (!cur.length) cur.push(a[0], a[1]); } } if (ab >= 0) cur.push(p[i + 2], p[i + 3]); }
  zu(); return weg ? out : null;
}
/** Die Blätter der Karte ohne die Wege, die auf den festen Brücken liegen */
export const blaetterOhne = (F: Fest[], geo: Geo, blaetter: Blatt[]): Blatt[] => blaetter.map(B => ({ ...B, teile: B.teile.flatMap((t): Teil[] => { const r = ohneFest(F, geo, t.pts, true); if (!r) return [t]; return r.filter(q => laenge(q) > 12).map(pts => ({ ...t, pts, L: laenge(pts), an: undefined })); }) }));
const laenge = (p: number[]) => { let l = 0; for (let i = 2; i < p.length; i += 2) l += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); return l; };

/** Die Strecke läuft auf dem Gehweg und nicht im Geländer daneben. Geglättet liefe sie auch durch die Pfeiler der Türme, hier weicht sie ihnen aus, wie der Gehweg es tut. x, z: Punkte der Strecke */
export function umTuerme(geo: Geo, x: Float32Array, z: Float32Array) {
  if (!x.length) return; for (const f of FEST) { if (!f.turm.length) continue; const [la, lo] = geo(x[0], z[0]); if (Math.abs(la - f.lat) > .4 || Math.abs(lo - f.lon) > .5) continue; const R = rahmen(f, geo), weit = f.um[f.um.length - 1][0];
    const y0 = f.achse[0][0], y1 = f.achse[f.achse.length - 1][0]; let ri = 1, vor = NaN;
    for (let i = 0; i < x.length; i++) { const roh = R.hier(x[i], z[i]), b = roh[1]; let a = roh[0]; if (Math.abs(a - (b > y0 && b < y1 ? lin(f.achse, b) : 0)) > 40) { vor = NaN; continue; } if (vor === vor && b !== vor) ri = Math.sign(b - vor); else if (vor !== vor && i + 1 < x.length) ri = Math.sign(R.hier(x[i + 1], z[i + 1])[1] - b) || 1; vor = b;
      if (b > y0 && b < y1) { const m = lin(f.achse, b), g = f.gang.find(q => Math.abs(a - m - q[0]) < q[1]); if (g) { a += (m + g[0] - ri * g[2] - a) * WEICH(0, 40, Math.min(b - y0, y1 - b)); [x[i], z[i]] = R.welt(a, b); } }
      for (const t of f.turm) { const d = Math.abs(b - t.y); if (d > weit || Math.abs(a) < t.ab || Math.abs(a) > f.um[0][1]) continue; const u = WEICH(0, 1, (weit - d) / (weit - f.um[0][0])), soll = f.um[f.um.length - 1][1] + (f.um[0][1] - f.um[f.um.length - 1][1]) * u, v = t.seite || Math.sign(a) || 1, q = t.seite ? (a * v < soll ? a + (soll * v - a) * u : a) : Math.max(Math.abs(a), soll) * v; [x[i], z[i]] = R.welt(q, b); } } }
}

// 3D-Welt, Passstraßen: echte Breite, Linien und Belag je Straßenstück, Kehren aus der Form der Strecke, und wann eine Strecke überhaupt eine Bergstrecke ist. Reine Rechnung ohne three, läuft im Faden der Kacheln und auf der Seite.
// Die freien Kacheln kennen keine Breite, nur eine Klasse: Danach war jede Passstraße 8,5 bis 10 m breit mit Mittellinie. bergstrassen.json: Verlauf, Belag und Markierung aus OpenStreetMap (© OpenStreetMap-Mitwirkende, ODbL), Breiten an amtlichen Luftbildern gemessen (IGN, swisstopo, basemap.at, PNOA, Südtirol);
// Zoncolan und Mortirolo sind mangels Luftbild nach Fotos angenommen.
import daten from './bergstrassen.json' with { type: 'json' };
import type { Frame } from './worldgeo.ts';
import type { Way } from './worldroads.ts';

/** Was von einer Passstraße bekannt ist. half: halbe Fahrbahn in Metern. row: Markierung wie in worldroads.ts (-1 keine, 0 Mitte und Rand, 1 nur Mitte, 5 nur Rand). mat: Belag, 0 bleibt, was die Gegend vorgibt. grob: nur nach der Klasse geschätzt, gilt nicht im Ort */
export type Mass = { half: number; row: number; mat: number; grob?: boolean };
export type Pass = { segs: [half: number, row: number, mat: number, pts: number[]][]; /** Breite und Länge mal 1e5, Name, Höhe */ kehren?: [number, number, string, number][]; /** Breite und Länge mal 1e5, Kilometer bis zum Pass, Höhe, Prozent, Straße */ steine?: [number, number, number, number, number, string][] };
export const PAESSE = daten as unknown as Record<string, Pass>;
export type Punkte = { n: number; step: number; x: ArrayLike<number>; y: ArrayLike<number>; z: ArrayLike<number> };

/** Ist das eine Bergstrecke in Europa? Nur dort gelten die geschätzten Breiten: wenigstens 400 m zwischen tiefstem und höchstem Punkt und bis über 700 m hinauf */
export function bergig(f: Frame, P: Punkte): boolean { if (f.lat0 < 36 || f.lat0 > 62 || f.lon0 < -10 || f.lon0 > 17) return false; let lo = Infinity, hi = -Infinity; for (let i = 0; i < P.n; i++) { lo = Math.min(lo, P.y[i]); hi = Math.max(hi, P.y[i]); } return hi - lo > 400 && hi > 700; }

/** Nähe: So weit darf die Kachel neben der Linie aus OpenStreetMap liegen */
const NAH = 13, ZELLE = 64;
export type Berg = { /** Maß der Passstraße an diesem Ort, null wo keine bekannte läuft. tx, tz: Richtung des Wegs, damit eine Querstraße nicht mitzählt */ an: (x: number, z: number, tx?: number, tz?: number) => Mass | null; /** Welcher Pass, '' wenn keiner */ name: string };
/** Pässe ohne gemessene Breite: Lage des Streckenursprungs und Maß je Höhe (ab so vielen Metern). GESCHÄTZT nach dem Ausbau, nicht am Luftbild nachgemessen: Gavia oberhalb von Santa Apollonia einspurig und ohne Linien, die anderen zweispurig */
const GESCHAETZT: Record<string, { ort: [number, number]; ab: [hoehe: number, half: number, row: number][] }> = {
  croixdefer: { ort: [45.235, 6.274], ab: [[-1e3, 2.9, 0]] }, gavia: { ort: [46.301, 10.502], ab: [[-1e3, 3, 0], [1600, 1.95, -1]] }, timmelsjoch: { ort: [46.926, 11.052], ab: [[-1e3, 3.2, 0]] }, pordoi: { ort: [46.485, 11.792], ab: [[-1e3, 3.1, 0]] },
  /* Beide ohne Markierung laut OpenStreetMap (lane_markings=no), die Straße zur Auronzohütte dort mit 5,6 m, das Kitzbüheler Horn geschätzt */ dreizinnen: { ort: [46.598, 12.275], ab: [[-1e3, 2.8, -1]] }, kitzhorn: { ort: [47.465, 12.411], ab: [[-1e3, 2.2, -1]] } };

/** Sucht die Passstraßen in der Nähe der Strecke heraus. null: hier gibt es nichts zu tun */
export function berg(f: Frame, P: Punkte): Berg | null {
  if (!bergig(f, P)) return null; const seg: number[] = [], mass: Mass[] = [], wem: string[] = [], feld = new Map<number, number[]>(), id = (a: number, b: number) => (a + 4000) * 8192 + b + 4000; let name = '';
  for (const k in PAESSE) { const s = PAESSE[k].segs, a = s[0][3]; if (Math.abs(a[0] / 1e5 - f.lat0) > .4 || Math.abs(a[1] / 1e5 - f.lon0) > .5) continue;
    for (const [h, row, mat, c] of s) { mass.push({ half: h / 100, row, mat }); wem.push(k); let la = 0, lo = 0, px = NaN, pz = NaN; for (let i = 0; i < c.length; i += 2) { la += c[i]; lo += c[i + 1]; const x = (lo / 1e5 - f.lon0) * f.kx, z = -(la / 1e5 - f.lat0) * f.kz; if (px === px) { const nr = seg.length; seg.push(px, pz, x, z, mass.length - 1); for (let b = Math.floor((Math.min(pz, z) - NAH) / ZELLE); b <= Math.floor((Math.max(pz, z) + NAH) / ZELLE); b++) for (let a = Math.floor((Math.min(px, x) - NAH) / ZELLE); a <= Math.floor((Math.max(px, x) + NAH) / ZELLE); a++) { const q = id(a, b), l = feld.get(q); if (l) l.push(nr); else feld.set(q, [nr]); } } px = x; pz = z; } } }
  const an = (x: number, z: number, tx = 0, tz = 0): Mass | null => { let d = NAH, m = -1; for (const o of feld.get(id(Math.floor(x / ZELLE), Math.floor(z / ZELLE))) ?? []) { const ex = seg[o + 2] - seg[o], ez = seg[o + 3] - seg[o + 1], l2 = ex * ex + ez * ez || 1, u = Math.max(0, Math.min(1, ((x - seg[o]) * ex + (z - seg[o + 1]) * ez) / l2)); if ((tx || tz) && Math.abs(ex * tx + ez * tz) < .8 * Math.sqrt(l2) * Math.hypot(tx, tz)) continue; const q = Math.hypot(x - seg[o] - ex * u, z - seg[o + 1] - ez * u); if (q < d) { d = q; m = seg[o + 4]; } } return m < 0 ? null : mass[m]; };
  /* Der Pass, auf dem der größte Teil der Strecke liegt, nicht bloß einer in der Nähe */ const zahl: Record<string, number> = {}, st = Math.max(1, Math.round(60 / P.step)); let best = P.n / st * .15; for (let i = 0; i < P.n; i += st) { const m = an(P.x[i], P.z[i]); if (m) { const w = wem[mass.indexOf(m)], c = zahl[w] = (zahl[w] ?? 0) + 1; if (c > best) { best = c; name = w; } } }
  if (!name) for (const k in GESCHAETZT) { const g = GESCHAETZT[k]; if (Math.abs(g.ort[0] - f.lat0) > .02 || Math.abs(g.ort[1] - f.lon0) > .02) continue; name = k; const m0 = mass.length; for (const [, half, row] of g.ab) mass.push({ half, row, mat: 0 });
    /* Die Linie ist hier die Strecke selbst, in Stücken von etwa 12 m */ const st2 = Math.max(1, Math.round(12 / P.step)); for (let i = 0; i + st2 < P.n; i += st2) { let m = 0; while (m + 1 < g.ab.length && P.y[i] >= g.ab[m + 1][0]) m++; const px = P.x[i], pz = P.z[i], x = P.x[i + st2], z = P.z[i + st2], nr = seg.length; seg.push(px, pz, x, z, m0 + m); for (let b = Math.floor((Math.min(pz, z) - NAH) / ZELLE); b <= Math.floor((Math.max(pz, z) + NAH) / ZELLE); b++) for (let a = Math.floor((Math.min(px, x) - NAH) / ZELLE); a <= Math.floor((Math.max(px, x) + NAH) / ZELLE); a++) { const q = id(a, b), l = feld.get(q); if (l) l.push(nr); else feld.set(q, [nr]); } } }
  return { name, an };
}
/** Andere Straßen im Gebirge, von denen niemand die Breite kennt: üblich sind dort 7 m auf Hauptstraßen, 6 m auf Landstraßen, 5 m und 3,8 m auf kleinen. Im Ort bleibt die Breite der Gegend */
const KLASSE: Record<string, Mass> = { primary: { half: 3.6, row: 0, mat: 0, grob: true }, secondary: { half: 3, row: 0, mat: 0, grob: true }, tertiary: { half: 2.5, row: -1, mat: 0, grob: true }, minor: { half: 1.9, row: -1, mat: 0, grob: true } };

/** Gibt den Fahrwegen ihr echtes Maß. Wechselt es unterwegs, wird der Weg dort geteilt, frühestens nach 60 m. Ändert die Liste selbst: jeder Weg bleibt an seinem Platz, weitere Stücke kommen ans Ende */
export function bergWege(ways: Way[], B: Berg): void {
  for (let k = 0, n = ways.length; k < n; k++) { const w = ways[k], p = w.pts; if (w.area || w.unpaved || !/^(trunk|primary|secondary|tertiary|minor|service)$/.test(w.cls)) continue;
    const at = [0]; for (let i = 2; i < p.length; i += 2) at.push(at[at.length - 1] + Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1])); const len = at[at.length - 1], m = Math.max(1, Math.round(len / 12)); if (!(len > .5)) continue;
    const ort = (d: number): [number, number, number, number, number] => { let i = 0; while (i < at.length - 2 && at[i + 1] < d) i++; const ex = p[i * 2 + 2] - p[i * 2], ez = p[i * 2 + 3] - p[i * 2 + 1], t = (d - at[i]) / (at[i + 1] - at[i] || 1); return [p[i * 2] + ex * t, p[i * 2 + 1] + ez * t, ex, ez, i]; };
    const roh = Array.from({ length: m }, (_, j) => { const q = ort(len * (j + .5) / m); return B.an(q[0], q[1], q[2], q[3]); }); if (!roh.some(q => q)) { if (KLASSE[w.cls] && !w.bridge) w.berg = KLASSE[w.cls]; continue; }
    /* Service-Wege sind Parkplätze und Zufahrten neben der Straße: nur ganz auf ihr */ if (w.cls === 'service' && roh.filter(q => q).length < m * .8) continue;
    const mind = Math.max(1, Math.ceil(60 / (len / m))), l = roh.slice(); for (let j = 0; j < m;) { let e = j; while (e + 1 < m && l[e + 1] === l[j]) e++; if (e - j + 1 < mind && (j > 0 || e < m - 1)) l.fill(j > 0 ? l[j - 1] : l[e + 1], j, e + 1); j = e + 1; }
    const teile: Way[] = []; for (let j = 0; j < m;) { let e = j; while (e + 1 < m && l[e + 1] === l[j]) e++; const a = len * j / m, b = len * (e + 1) / m, A = ort(a), Z = ort(b), q = [A[0], A[1]]; for (let i = 1; i < at.length - 1; i++) if (at[i] > a + .3 && at[i] < b - .3) q.push(p[i * 2], p[i * 2 + 1]); q.push(Z[0], Z[1]); teile.push({ ...w, pts: j === 0 && e === m - 1 ? p : Float32Array.from(q), berg: l[j] ?? KLASSE[w.cls] }); j = e + 1; }
    ways[k] = teile[0]; ways.push(...teile.slice(1)); }
}
/** Breite, Linien und Belag in das eintragen, was worldroads.ts aus der Klasse gemacht hat. ort: Hier stehen Häuser, der Gehweg bleibt */
export function bergSpec<S extends { half: number; row: number; mat: number; kind: number; wear: number; walk: number; tint: [number, number, number] }>(s: S, m: Mass, ort: boolean): S {
  if (m.grob) return ort || m.half >= s.half ? s : { ...s, half: m.half, row: s.row === 0 || s.row === 1 ? m.row : s.row };
  const sett = m.mat > 1; return { ...s, half: m.half, row: m.row, walk: ort ? Math.min(s.walk, 1.6) : 0, ...(sett ? { mat: m.mat, kind: 0, wear: .25, tint: m.mat === 11 ? [1, 1, 1] : [.86, .87, .9] } : {}) };
}

/** Halbe Breite des Bandes je Punkt der Strecke, dort wo kein Straßennetz liegt (Stufe 0 und weiter weg), dazu die Linien: 0 keine, 1 Mitte und Rand, 2 nur Rand, 3 nur Mitte. 12 m weicher Übergang. null: überall die übliche Breite */
export function bergBand(P: Punkte, B: Berg | null, sonst: number): { half: Float32Array; linie: Uint8Array; mat: Uint8Array } | null {
  if (!B?.name) return null; const n = P.n, roh = new Float32Array(n).fill(NaN), linie = new Uint8Array(n).fill(1), mat = new Uint8Array(n); let da = 0;
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), m = B.an(P.x[i], P.z[i], P.x[b] - P.x[a], P.z[b] - P.z[a]); if (!m) continue; roh[i] = m.half; mat[i] = m.mat; linie[i] = m.row < 0 ? 0 : m.row === 5 ? 2 : m.row === 1 ? 3 : 1; da++; } if (!da) return null;
  /* Lücken (enge Kehre, Tunnel) übernehmen den Nachbarn, längere als 200 m die übliche Breite */ for (let i = 0; i < n;) { if (roh[i] === roh[i]) { i++; continue; } let e = i; while (e + 1 < n && roh[e + 1] !== roh[e + 1]) e++; const q = i > 0 ? i - 1 : e + 1, gut = (e - i) * P.step < 200 && q < n; for (let k = i; k <= e; k++) { roh[k] = gut ? roh[q] : sonst; if (gut) { linie[k] = linie[q]; mat[k] = mat[q]; } } i = e + 1; }
  const half = new Float32Array(n), r = Math.max(1, Math.round(6 / P.step)); for (let i = 0; i < n; i++) { let s = 0, c = 0; for (let k = Math.max(0, i - r); k <= Math.min(n - 1, i + r); k++) { s += roh[k]; c++; } half[i] = s / c; } return { half, linie, mat };
}

/** Eine Kehre: von, bis, Mitte als Punkt der Strecke, links herum, Radius außen in Metern */
export type Kehre = { von: number; bis: number; i: number; links: boolean; r: number };
/** Kehren der Strecke: gleicher Drehsinn über wenigstens 125 Grad, enger als 45 m. Zwei Bögen derselben Richtung mit höchstens 30 m dazwischen sind eine Kehre */
export function kehren(P: Punkte): Kehre[] {
  const n = P.n, dreh = new Float32Array(n), W = Math.max(1, Math.round(6 / P.step)); for (let i = W; i < n - W; i++) { const ax = P.x[i] - P.x[i - W], az = P.z[i] - P.z[i - W], bx = P.x[i + W] - P.x[i], bz = P.z[i + W] - P.z[i]; dreh[i] = Math.atan2(ax * bz - az * bx, ax * bx + az * bz) / W; } // > 0: rechts
  const eng = P.step / 45, lauf: { a: number; b: number; w: number }[] = []; for (let i = 0; i < n; i++) { if (Math.abs(dreh[i]) < eng) continue; const s = Math.sign(dreh[i]); let e = i, w = dreh[i]; while (e + 1 < n && dreh[e + 1] * s >= eng) w += dreh[++e]; const v = lauf[lauf.length - 1]; if (v && Math.sign(v.w) === s && (i - v.b) * P.step <= 30) { v.b = e; v.w += w; } else lauf.push({ a: i, b: e, w }); i = e; }
  const out: Kehre[] = []; for (const q of lauf) { if (Math.abs(q.w) < 125 * Math.PI / 180 || (q.b - q.a) * P.step > 190) continue; let s = 0, m = 0; for (let i = q.a; i <= q.b; i++) { const g = Math.abs(dreh[i]); s += g; m += g * i; } out.push({ von: q.a, bis: q.b, i: Math.round(m / s), links: q.w < 0, r: (q.b - q.a + 1) * P.step / Math.abs(q.w) }); } return out;
}

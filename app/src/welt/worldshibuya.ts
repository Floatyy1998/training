// Shibuya: was an der großen Kreuzung von Hand gesetzt ist. Tafeln und Bildschirme an den Wahrzeichen (scripts/blender/mark_shibuya.py), Bäume auf dem Platz, Lage der Überwege.
// Reine Rechnung ohne three, läuft im Faden. Alle Maße in Metern ab der Kreuzungsmitte: x nach Osten, y nach Norden. Bilder und Namen sind erfunden
import type { Frame } from './worldgeo';
import { REKLAME, streifen } from './worldreklame.ts';

export const KREUZUNG: readonly [number, number] = [35.65952, 139.70052];
/** Überwege: Mitte am einen und am andern Bordstein, Breite. Wie ZEBRA in mark_shibuya.py */
export const UEBERWEGE: readonly (readonly [[number, number], [number, number], number])[] = [[[-25, 9.2], [-32.6, -12], 6], [[6.9, 27.2], [20, 26], 6], [[31.5, 5], [30, -14.9], 6], [[7.6, -32.5], [-28, -29], 6], [[14.6, -18.6], [-11.5, 8.8], 9]];
/** Höhe der Kreuzung in den Höhendaten, wie HOCH in mark_shibuya.py */ const HOCH = 36.75;
/** x, y, Kompassrichtung der Schauseite, Mitte über dem Boden, Breite, Höhe, Feld, und ob der Boden dort aus dem Gelände kommt */
type Tafel = [x: number, y: number, k: number, z: number, b: number, h: number, feld: number, gelaende?: boolean];
/** Schauseite der Glasecke: derselbe Bezierbogen wie in mark_shibuya.py */
const A = [-31.5, 39.7], M = [-17, 22.5], B = [.2, 27.8], bogen = (t: number) => [0, 1].map(k => (1 - t) ** 2 * A[k] + 2 * t * (1 - t) * M[k] + t * t * B[k]);
/** So weit liegt die Leuchtfläche vor dem Punkt der Tafel. Die Streifen stoßen dort aneinander, sonst klaffen Fugen */ const VORN = .31;
/** Ein Bild in n senkrechten Streifen auf dem Bogen von t0 bis t1 */
function gewoelbt(t0: number, t1: number, n: number, z: number, h: number, feld: number, vor: number): Tafel[] {
  return Array.from({ length: n }, (_, i) => { const eck = (t: number) => { const a = bogen(t - .01), b = bogen(t + .01), c = bogen(t), l = Math.hypot(b[0] - a[0], b[1] - a[1]), v = vor + VORN; return [c[0] + (b[1] - a[1]) / l * v, c[1] - (b[0] - a[0]) / l * v]; }, p = eck(t0 + (t1 - t0) * i / n), q = eck(t0 + (t1 - t0) * (i + 1) / n), dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy), nx = dy / l, ny = -dx / l; return [(p[0] + q[0]) / 2 - nx * VORN, (p[1] + q[1]) / 2 - ny * VORN, Math.atan2(nx, ny) * 180 / Math.PI, z, l + .012, h, streifen(feld, i, n)]; });
}
function rund(x: number, y: number, r: number, k0: number, k1: number, n: number, z: number, h: number, feld: number): Tafel[] {
  const d = (k1 - k0) / n; return Array.from({ length: n }, (_, i) => { /* von außen gesehen läuft das Bild gegen die Kompassrichtung */ const k = k1 - d * (i + .5), a = k * Math.PI / 180; return [x + Math.sin(a) * r, y + Math.cos(a) * r, k, z, 2 * (r + VORN) * Math.tan(d / 2 * Math.PI / 180) + .012, h, streifen(feld, i, n), true]; });
}
const TAFELN: Tafel[] = [
  // Glasecke: großer gewölbter Bildschirm, darüber eine Tafel, unten ein Schriftband
  ...gewoelbt(.2, .8, 10, 26.5, 12.4, 0, .62), ...gewoelbt(.34, .7, 6, 38.3, 7.4, 10, .62), ...gewoelbt(.3, .7, 6, 10.4, 2, 23, 1.75), [2.35, 40.6, 98, 25, 4.4, 17.6, 14], [1.6, 33.4, 98, 22, 5.6, 3.5, 12], [1.6, 33.4, 98, 26, 5.6, 3.5, 9],
  // Rundturm: Schriftband rings um die Krone, darunter eine hohe Tafel zur Kreuzung hin
  ...rund(-136.4, 4.8, 7.42, 30, 160, 10, 45.6, 2.7, 24), ...rund(-136.4, 4.8, 6.98, 72, 118, 4, 25, 21, 16), [-149, -9.6, 163, 12.5, 11, 6.2, 3, true], [-162, -13.8, 163, 21, 9.6, 6, 8, true],
  // Bahnhof: Bildschirm und Tafeln zum Platz, auf dem Dach eine Tafelreihe
  [45.2, -28, 263.3, 11.4, 9, 5.1, 4], [48, -54, 263.3, 11.4, 9, 5.65, 7], [56, -20.5, 0, 11.6, 9.4, 5.9, 11], [46.6, -34, 263.3, 19.4, 11, 6.9, 13], [47.9, -47, 263.3, 19.4, 11, 6.9, 6],
  // Dachtafeln der Häuser rings um den Platz hängt worldreklame.ts
];
/** Bäume auf dem Platz (Zelkoven, hier Linden) und am Gehweg, wie BAEUME in mark_shibuya.py: x, y, Größe */
const BAEUME: readonly (readonly [number, number, number])[] = [[15.5, -31, .52], [21, -40, .6], [12.6, -43, .55], [30, -25.5, .46], [37.5, -31, .5], [18.5, -58, .62], [28, -61, .58], [39.5, -60, .55], [-49, 15.4, .4], [-59, 15.2, .42]];
/** Ampeln am Bordstein hinter den Haltlinien: x, y und die Richtung des Arms von der Kreuzung weg (Ost, Nord), Takt */
const AMPELN: readonly (readonly [number, number, number, number, 2 | 3])[] /* Leben: Takt mit gemeinsamem Rot */ = [[21.9, 31, .2, .98, 2], [35.6, -15.6, 1, -.05, 3], [-30.6, -37.6, -.2, -.98, 2], [-31, 12.2, -1, .05, 3]];
type Kasten = readonly [x0: number, z0: number, x1: number, z1: number];
const nahe = (F: Frame) => Math.hypot((F.lat0 - KREUZUNG[0]) * F.kz, (F.lon0 - KREUZUNG[1]) * F.kx) < 9000;
const mitte = (F: Frame) => [(KREUZUNG[1] - F.lon0) * F.kx, (F.lat0 - KREUZUNG[0]) * F.kz];
/** Die festen Tafeln, deren Mitte in dieser Kachel liegt, in der Form von worldreklame.ts */
export function festeTafeln(F: Frame, K: Kasten, boden: (x: number, z: number) => number): number[] {
  const aus: number[] = []; if (!nahe(F)) return aus; const [X, Z] = mitte(F);
  for (const [x, y, k, z, b, h, feld, gelaende] of TAFELN) { const wx = X + x, wz = Z - y; if (wx < K[0] || wx >= K[2] || wz < K[1] || wz >= K[3]) continue; const a = k * Math.PI / 180, nx = Math.sin(a), nz = -Math.cos(a), y0 = gelaende ? boden(X - 136.4, Z - 4.8) : HOCH; aus.push(wx + nx * .16, y0 + z, wz + nz * .16, nx, nz, b, h, .3, feld, y0); }
  return aus.length % REKLAME ? [] : aus;
}
/** Bäume in dieser Kachel: x, z, Größe */
export function festeBaeume(F: Frame, K: Kasten): [number, number, number][] { if (!nahe(F)) return []; const [X, Z] = mitte(F); return BAEUME.map(([x, y, g]): [number, number, number] => [X + x, Z - y, g]).filter(q => q[0] >= K[0] && q[0] < K[2] && q[1] >= K[1] && q[1] < K[3]); }
/** Tauscht die Ampeln, die auf dem eigenen Boden der Kreuzung stehen, gegen die von Hand gesetzten */
export function festeAmpeln(l: Float32Array, F: Frame, K: Kasten, eigen: (x: number, z: number) => boolean, boden: (x: number, z: number) => number): Float32Array {
  if (!nahe(F)) return l; const [X, Z] = mitte(F), aus: number[] = [];
  for (let i = 0; i + 5 < l.length; i += 6) if (!(Math.hypot(l[i] - X, l[i + 2] - Z) < 90 && eigen(l[i], l[i + 2]))) aus.push(...l.subarray(i, i + 6));
  for (const [x, y, ax, ay, takt] of AMPELN) { const wx = X + x, wz = Z - y; if (wx >= K[0] && wx < K[2] && wz >= K[1] && wz < K[3]) aus.push(wx, boden(wx, wz) + .1, wz, Math.atan2(ax, -ay), takt, .2); }
  return Float32Array.from(aus);
}
/** Leben: die gemalten Überwege in Weltmetern für worldverkehr.ts: x, z an beiden Bordsteinen, Breite, wie voll (gewöhnliche Überwege 1) */
export function festeUeberwege(F: Frame): [number, number, number, number, number, number][] { if (!nahe(F)) return []; const [X, Z] = mitte(F); return UEBERWEGE.map(([a, b, breit]) => [X + a[0], Z - a[1], X + b[0], Z - b[1], breit, 7]); } // Leben:

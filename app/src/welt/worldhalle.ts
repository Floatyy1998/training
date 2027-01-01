// 3D-Welt: Tempel- und Schreinhallen Ostasiens (scripts/blender/typ_tempel_*.py). Anders als bei Kirchen liegt der Eingang an der langen Seite, und statt eines gestreckten Modells gibt es mehrere
// mit verschieden vielen Feldern: Gewählt wird das, dessen Türen und Konsolen am wenigsten verzogen werden. Reine Rechnung, ohne three
import type { Flaeche, Place } from './worldgrund.ts';
type P2 = [number, number]; type Mass = { b: number; t: number; h: number };
type Kasten = { x: number; z: number; ux: number; uz: number; l: number; b: number };
type Suche = (x: number, z: number, r: number) => { dist: number; i: number } | null;

/** Größen je Bautyp, der gewöhnliche Name zuerst: Er steht auch dann, wenn die anderen fehlen */
const REIHE: Record<string, string[]> = {
  tempel_japan: ['tempel_japan', 'tempel_japan_klein', 'tempel_japan_breit', 'tempel_japan_gross'], schrein: ['schrein', 'schrein_rot', 'schrein_gross'],
  tempel_china: ['tempel_china', 'tempel_china_klein', 'tempel_china_gross'], tempel_korea: ['tempel_korea', 'tempel_korea_klein'],
  palast_china: ['palast_china', 'palast_china_klein', 'palast_china_breit', 'palast_china_lang', 'palast_china_reihe'],
};
/** So viele Meter ragen Vordach und Treppe vorn über die Traufe hinaus */
const VOR: Record<string, number> = { tempel_japan: 2.4, tempel_japan_klein: 2.1, tempel_japan_breit: 2.4, tempel_japan_gross: 3.5, schrein: 3, schrein_gross: 3.2, tempel_china: 2.8, tempel_china_klein: 1.7, tempel_china_gross: 6.5, tempel_korea: .8, tempel_korea_klein: .8, palast_china: 1.9, palast_china_klein: 1.6, palast_china_breit: 2.1, palast_china_lang: 1.9, palast_china_reihe: 1.9 };
const LN = (a: number) => Math.abs(Math.log(a)), lim = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v)), VERZUG = 1.22;
/** Liegt der Ort in der Verbotenen Stadt? Dort bekommen alle Häuser ohne eigenes Modell den Typ palast_china (gelbe Dächer, rote Mauern) statt Bausatzhäusern. Innenkante der Palastmauer, die Achse ist um 1,66 Grad gedreht */
export function imPalast(lat: number, lon: number): boolean { const x = (lon - 116.3908139) * 85382, y = (lat - 39.9158956) * 110950, q = x * .99958 + y * .02897, r = y * .99958 - x * .02897; return Math.abs(q) < 372 && r > -398 && r < 548; }
/** Ist das ein Bautyp, den diese Datei aufstellt? */
export const istHalle = (typ: string) => typ in REIHE;
/** Bestes Modell für eine Traufe von l mal b Metern. zufall (0 bis 1): bei kleinen Schreinen rot oder unbemalt */
export function halleFuer(typ: string, l: number, b: number, masse: Map<string, Mass>, zufall = .9): string | null {
  let best: string | null = null, wert = Infinity;
  for (const t of REIHE[typ] ?? []) { const m = masse.get(t); if (!m) continue; const sx = l / m.b, sz = b / m.t, w = LN(sx / sz) + .8 * LN(Math.sqrt(sx * sz)) + (t === 'schrein_rot' && zufall > .55 ? 9 : 0); if (w < wert) { wert = w; best = t; } }
  return best;
}
/** Stellt die Halle auf ihren Umriss, die Schauseite an eine lange Seite: in China nach Süden, sonst zur Strecke. flaeche: Fläche des Umrisses, kleiner als das Rechteck bei verwinkelten Bauten.
    frei: so viele Meter bleiben bis zur Mitte der Strecke, auch vor Treppe und Vordach. null: passt nicht neben den Weg oder kein Modell da */
export function halle(typ: string, k: Kasten, masse: Map<string, Mass>, o: { flaeche?: number; frei: number; find: Suche; weg: (i: number) => P2; hoch: (x: number, z: number) => number }): { place: Place; ring: P2[] } | null {
  const voll = o.flaeche ? lim(o.flaeche / (k.l * k.b), .3, 1) : 1, eng = voll < .75 ? Math.sqrt(voll / .9) : 1, zufall = Math.abs(Math.sin(k.x * 12.9898 + k.z * 78.233) * 43758.5453) % 1; let { x, z } = k, l = k.l * eng, b = k.b * eng;
  // Die vier Seiten: nach außen (nx, nz). Fast quadratische Bauten dürfen den Eingang auch an der kürzeren Seite haben
  const f0 = o.find(x, z, 400), hin: P2 | null = f0 ? (([a, c]) => { const s = Math.hypot(a - x, c - z) || 1; return [(a - x) / s, (c - z) / s] as P2; })(o.weg(f0.i)) : null, sued = typ === 'tempel_china';
  let nx = -k.uz, nz = k.ux, quer = false, wert = -Infinity;
  for (const [a, c, q] of [[-k.uz, k.ux, 0], [k.uz, -k.ux, 0], [k.ux, k.uz, 1], [-k.ux, -k.uz, 1]] as [number, number, number][]) { if (q && b / l < .84) continue; const w = (sued ? c * 1.5 : 0) + (hin ? a * hin[0] + c * hin[1] : c) * (sued ? .4 : 1) - q * .3; if (w > wert) { wert = w; nx = a; nz = c; quer = !!q; } }
  if (quer) [l, b] = [b, l];
  const t = halleFuer(typ, l, b, masse, zufall), m = t ? masse.get(t) : null; if (!t || !m) return null;
  let sx = l / m.b, sz = b / m.t; const g = lim(Math.sqrt(sx * sz), .62, 1.45), v = lim(Math.sqrt(sx / sz), 1 / Math.sqrt(VERZUG), Math.sqrt(VERZUG)); sx = lim(Math.min(g * v, sx * 1.12), .55, 1.45); sz = lim(Math.min(g / v, sz * 1.12), .55, 1.45); sx = Math.min(sx, sz * VERZUG); sz = Math.min(sz, sx * VERZUG);
  const rx = nz, rz = -nx, punkt = (a: number, c: number): P2 => [x + rx * a + nx * c, z + rz * a + nz * c]; let nah = Infinity;
  for (let q = 0; q < 14; q++) { nah = Infinity; let i = -1; const W = m.b * sx / 2, T = m.t * sz / 2, V = VOR[t] ? VOR[t] * sz : 0; for (let a = -4; a <= 4; a++) for (const c of [-T, -T / 2, 0, T / 2, T, ...(Math.abs(a) < 2 ? [T + V] : [])]) { const p = punkt(a / 4 * W, c), f = o.find(p[0], p[1], 40); if (f && f.dist < nah) { nah = f.dist; i = f.i; } }
    if (nah >= o.frei) break; const [wx, wz] = o.weg(i), dx = x - wx, dz = z - wz, s = Math.hypot(dx, dz) || 1, r = Math.min(1.2, o.frei - nah + .1); x += dx / s * r; z += dz / s * r; sx *= .965; sz *= .965; }
  if (nah < o.frei || Math.hypot(x - k.x, z - k.z) > Math.max(6, k.b * .45)) return null;
  const W = m.b * sx / 2, T = m.t * sz / 2, ring = ([[-W, T], [W, T], [W, -T], [-W, -T]] as P2[]).map(q => punkt(q[0], q[1])); let lo = Infinity, hi = -Infinity; for (const a of [-1, 0, 1]) for (const c of [-1, 0, 1]) { const p = punkt(a * W * .9, c * T * .9), y = o.hoch(p[0], p[1]); lo = Math.min(lo, y); hi = Math.max(hi, y); }
  return { place: { typ: t, x, y: Math.min(hi, lo + 1.4), z, yaw: Math.atan2(nx, nz), w: W * 2, d: T * 2, h: m.h * Math.sqrt(sx * sz) }, ring };
}

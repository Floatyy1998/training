// Strecken, die oben auf einem Wahrzeichen laufen (Chinesische Mauer): Das Register gibt im Feld bahn die Mittellinie mit der Höhe des Belags vor. Hier steht, welche Punkte der Strecke
// darauf liegen, wie hoch sie sind und wie es an freien Enden aufs Gelände hinuntergeht. Läuft auch im Faden der Kacheln, ohne three.
import type { Frame } from './worldgeo';

/** linie: [Länge, Breite, Höhe über dem Meer]. breite: halbe Breite, in der ein Punkt der Strecke dazugehört. anlauf: Meter Rampe an freien Enden */
export type Bahn = { linie: [lon: number, lat: number, y: number][]; breite: number; anlauf?: number };
type Zug = { x: number[]; z: number[]; y: number[]; breite: number; anlauf: number; /** x0, x1, z0, z1 samt breite */ b: [number, number, number, number] };
export type Bahnen = Zug[];
type Punkte = { n: number; step?: number; x: ArrayLike<number>; y: ArrayLike<number>; z: ArrayLike<number> };

const NAHT = 2.5, /** steiler heißt Stufen */ STEIL = .2, weich = (t: number) => t * t * (3 - 2 * t);
/** Rechnet die Linien in Weltmeter um. Stücke, deren Enden aneinanderstoßen, werden zu einem Zug: dazwischen gibt es keine Rampe */
export function bahnen(l: Bahn[], F: Frame): Bahnen {
  const r: Omit<Zug, 'b'>[] = l.filter(q => Array.isArray(q?.linie) && q.linie.length > 1).map(q => ({ x: q.linie.map(p => (p[0] - F.lon0) * F.kx), z: q.linie.map(p => -(p[1] - F.lat0) * F.kz), y: q.linie.map(p => p[2]), breite: q.breite, anlauf: q.anlauf ?? 40 }));
  const um = (a: Omit<Zug, 'b'>) => ({ ...a, x: [...a.x].reverse(), z: [...a.z].reverse(), y: [...a.y].reverse() }), nah = (a: Omit<Zug, 'b'>, i: number, c: Omit<Zug, 'b'>, j: number) => Math.hypot(a.x[i] - c.x[j], a.z[i] - c.z[j]) < NAHT && Math.abs(a.y[i] - c.y[j]) < 1;
  for (let neu = true; neu;) { neu = false; suche: for (let i = 0; i < r.length; i++) for (let j = 0; j < r.length; j++) { if (i === j) continue; for (const a of [r[i], um(r[i])]) for (const c of [r[j], um(r[j])]) if (nah(a, a.x.length - 1, c, 0)) { r[i] = { x: [...a.x, ...c.x.slice(1)], z: [...a.z, ...c.z.slice(1)], y: [...a.y, ...c.y.slice(1)], breite: Math.max(a.breite, c.breite), anlauf: Math.max(a.anlauf, c.anlauf) }; r.splice(j, 1); neu = true; break suche; } } }
  return r.map(q => ({ ...q, b: [Math.min(...q.x) - q.breite, Math.max(...q.x) + q.breite, Math.min(...q.z) - q.breite, Math.max(...q.z) + q.breite] }));
}
/** Nächste Stelle auf einem Zug: Abstand, Höhe, Richtung und Steigung dort */
function stelle(B: Bahnen, x: number, z: number) {
  let o: { d: number; y: number; dx: number; dz: number; steigt: number; zug: Zug } | null = null;
  for (const q of B) { if (x < q.b[0] || x > q.b[1] || z < q.b[2] || z > q.b[3]) continue; for (let i = 1; i < q.x.length; i++) { const ax = q.x[i - 1], az = q.z[i - 1], ex = q.x[i] - ax, ez = q.z[i] - az, l = ex * ex + ez * ez || 1e-9, roh = ((x - ax) * ex + (z - az) * ez) / l; if (/* vor dem Anfang, hinter dem Ende */ roh < 0 && i === 1 || roh > 1 && i === q.x.length - 1) continue; const t = Math.max(0, Math.min(1, roh)), d = Math.hypot(ax + ex * t - x, az + ez * t - z); if (d <= q.breite && (!o || d < o.d)) { const w = Math.sqrt(l); o = { d, y: q.y[i - 1] + (q.y[i] - q.y[i - 1]) * t, dx: ex / w, dz: ez / w, steigt: (q.y[i] - q.y[i - 1]) / w, zug: q }; } } }
  return o;
}
/** Höhe des Belags an dieser Stelle, null daneben */
export const aufBahn = (B: Bahnen, x: number, z: number): number | null => stelle(B, x, z)?.y ?? null;
/** Je Punkt der Strecke: auf = 1 liegt auf dem Bau, rampe = 1 liegt im Anlauf davor oder danach, also auf dem Gelände, y = Höhe dort. Anderswo ist y die Höhe der Strecke.
 *  stufen: [von m, bis m, …], wo der Belag Treppenstufen hat. Wer die Mauer nur kreuzt, läuft nicht darauf */
export function bahnWeg(B: Bahnen, P: Punkte): { auf: Uint8Array; rampe: Uint8Array; y: Float32Array; stufen: number[] } {
  const { n } = P, auf = new Uint8Array(n), rampe = new Uint8Array(n), y = Float32Array.from({ length: n }, (_, i) => P.y[i]), stufen: number[] = [], M = new Float64Array(n); for (let i = 1; i < n; i++) M[i] = P.step ? i * P.step : M[i - 1] + Math.hypot(P.x[i] - P.x[i - 1], P.z[i] - P.z[i - 1]);
  if (!B.length) return { auf, rampe, y, stufen };
  const steil = new Uint8Array(n), zug: (Zug | null)[] = new Array(n).fill(null);
  for (let i = 0; i < n; i++) { const s = stelle(B, P.x[i], P.z[i]); if (!s) continue; const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = P.x[b] - P.x[a], dz = P.z[b] - P.z[a], l = Math.hypot(dx, dz) || 1; if (Math.abs(dx * s.dx + dz * s.dz) / l < .7) continue; auf[i] = 1; y[i] = s.y; zug[i] = s.zug; steil[i] = Math.abs(s.steigt) > STEIL ? 1 : 0; }
  // Einzelne Treffer beim Kreuzen zählen nicht, kurze Lücken (ein schiefer Punkt am Knick) schließen sich
  for (let i = 0; i < n;) { if (auf[i]) { i++; continue; } let j = i; while (j < n && !auf[j]) j++; if (i > 0 && j < n && M[j] - M[i - 1] < 8 && zug[i - 1] === zug[j]) for (let k = i; k < j; k++) { const t = (M[k] - M[i - 1]) / (M[j] - M[i - 1]); auf[k] = 1; zug[k] = zug[j]; y[k] = y[i - 1] + (y[j] - y[i - 1]) * t; } i = j; }
  for (let i = 0; i < n;) { if (!auf[i]) { i++; continue; } let j = i; while (j < n && auf[j]) j++; if (M[j - 1] - M[i] < 10) for (let k = i; k < j; k++) { auf[k] = steil[k] = 0; y[k] = P.y[k]; } i = j; }
  // Anlauf: der Höhenunterschied am freien Ende klingt weich ab. Treffen sich zwei Anläufe, zählen beide nach Nähe
  const w = new Float64Array(n), sum = new Float64Array(n), geh = (von: number, k: 1 | -1) => { const v = von - k, h = y[v] - P.y[v], L = zug[v]!.anlauf; for (let i = von; i >= 0 && i < n && !auf[i]; i += k) { const t = Math.abs(M[i] - M[v]) / (L || 1e-9); if (t >= 1) break; const g = 1 - t; w[i] += g; sum[i] += g * h * (1 - weich(t)); rampe[i] = 1; } };
  for (let i = 0; i < n; i++) if (auf[i]) { if (i && !auf[i - 1]) geh(i - 1, -1); if (i < n - 1 && !auf[i + 1]) geh(i + 1, 1); }
  for (let i = 0; i < n; i++) if (rampe[i]) y[i] = P.y[i] + sum[i] / w[i];
  for (let i = 0; i < n;) { if (!steil[i]) { i++; continue; } let j = i; while (j < n && steil[j]) j++; stufen.push(M[i], M[Math.min(n - 1, j)]); i = j; }
  return { auf, rampe, y, stufen };
}
/** Umrisse der Wehrgänge samt rand Metern, je Zug x, z, x, z …: dort kein Gras, kein Baum, kein Möbel, kein Fels */
export function bahnFlaechen(B: Bahnen, rand: number): number[][] {
  return B.map(q => { const h = q.breite + rand, n = q.x.length, l: number[] = [], r: number[] = []; for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = q.x[b] - q.x[a], dz = q.z[b] - q.z[a], w = Math.hypot(dx, dz) || 1, e = i === 0 ? -rand : i === n - 1 ? rand : 0, x = q.x[i] + dx / w * e, z = q.z[i] + dz / w * e; l.push(x - dz / w * h, z + dx / w * h); r.unshift(x + dz / w * h, z - dx / w * h); } return [...l, ...r]; });
}

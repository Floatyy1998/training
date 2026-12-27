// Auswertung eines gespeicherten Trainings. Alle Reihen haben gleiche Länge, t in Sekunden, d in Metern
import { ZONES } from './metrics.ts';

/** FTP, mit der das Training damals berechnet wurde, aus Belastung und gewichteter Leistung zurückgerechnet */
export const ftpThen = (dur: number, np: number, tss: number) => tss > 0 && np > 0 ? Math.round(np * Math.sqrt(dur / (36 * tss))) : null;
const gaps = (t: number[], dur: number) => t.map((x, i) => Math.max(0, (t[i + 1] ?? dur) - x));

/** Sekunden in jeder Leistungszone */
export function powerZones(t: number[], w: number[], dur: number, ftp: number) {
  const dt = gaps(t, dur); return ZONES.map(([top, color, name], i) => ({ n: i + 1, name, color, from: i ? Math.round(ZONES[i - 1][0] * ftp) + 1 : 0, to: Number.isFinite(top) ? Math.round(top * ftp) : null, sec: w.reduce((s, x, k) => s + (x / ftp <= top && (i === 0 || x / ftp > ZONES[i - 1][0]) ? dt[k] : 0), 0) }));
}
/** Beste Durchschnittsleistung für verschiedene Dauern. exact: genaue Werte aus dem Training, sie gehen vor */
export function curve(t: number[], w: number[], exact: Record<string, number> = {}) {
  const step = t.length > 1 ? (t[t.length - 1] - t[0]) / (t.length - 1) : 1, out: { sec: number; w: number }[] = [];
  for (const sec of [5, 15, 30, 60, 120, 300, 600, 1200, 1800, 3600]) {
    if (exact[sec]) { out.push({ sec, w: exact[sec] }); continue; }
    const n = Math.round(sec / step); if (n < 1 || n > w.length || sec < step * 2) continue;
    let sum = 0, best = 0; for (let i = 0; i < w.length; i++) { sum += w[i]; if (i >= n) sum -= w[i - n]; if (i >= n - 1) best = Math.max(best, sum / n); } out.push({ sec, w: Math.round(best) });
  }
  return out.filter((x, i) => i === 0 || x.w <= out[i - 1].w * 1.001 || true);
}
/** Puls-Drift: um wie viel Prozent der Puls in der zweiten Hälfte bei gleicher Leistung oder gleichem Tempo höher liegt. Erst ab 20 Minuten aussagekräftig */
export function drift(t: number[], out: number[], hr: number[]) {
  const ok = t.map((_, i) => i).filter(i => hr[i] > 40 && out[i] > 0); if (ok.length < 20 || t[ok[ok.length - 1]] - t[ok[0]] < 1200) return null;
  const half = Math.floor(ok.length / 2), ratio = (ix: number[]) => ix.reduce((s, i) => s + hr[i], 0) / ix.reduce((s, i) => s + out[i], 0), a = ratio(ok.slice(0, half)), b = ratio(ok.slice(half));
  return (b / a - 1) * 100;
}
export type Climb = { from: number; len: number; up: number; pct: number; sec: number; w: number; vam: number };
/** Anstiege: mindestens 300 m lang mit im Schnitt mindestens 3 Prozent */
export function climbs(t: number[], d: number[], g: number[], w: number[]): Climb[] {
  const out: Climb[] = [], n = t.length, sm = g.map((_, i) => { let s = 0, c = 0; for (let k = Math.max(0, i - 2); k <= Math.min(n - 1, i + 2); k++) { s += g[k]; c++; } return s / c; });
  for (let i = 0; i < n - 1; i++) {
    if (sm[i] < 2.5) continue; let e = i; while (e < n - 1 && sm[e] >= 1.5) e++;
    const len = d[e] - d[i]; let up = 0, ws = 0; for (let k = i; k < e; k++) { up += Math.max(0, g[k]) / 100 * (d[k + 1] - d[k]); ws += w[k] ?? 0; }
    const sec = t[e] - t[i]; if (len >= 300 && up / len >= .03 && sec > 0) out.push({ from: d[i], len, up, pct: up / len * 100, sec, w: Math.round(ws / Math.max(1, e - i)), vam: Math.round(up / sec * 3600) });
    i = e;
  }
  return out;
}
/** Kilometer mit Zeit, Steigung, Puls und Leistung. best markiert den schnellsten */
export function splits(t: number[], d: number[], g: number[], w: number[], hr: number[] | null, dist: number) {
  const at = (m: number) => { let i = d.findIndex(x => x >= m); if (i <= 0) return i < 0 ? t[t.length - 1] : t[0]; const f = (m - d[i - 1]) / Math.max(1e-6, d[i] - d[i - 1]); return t[i - 1] + (t[i] - t[i - 1]) * f; };
  const rows = Array.from({ length: Math.min(200, Math.floor(dist / 1000)) }, (_, i) => { const t0 = at(i * 1000), t1 = at((i + 1) * 1000), ix = t.map((x, k) => x >= t0 && x < t1 ? k : -1).filter(k => k >= 0), m = (v: number[] | null) => v && ix.length ? ix.reduce((s, k) => s + v[k], 0) / ix.length : 0; return { n: i + 1, sec: t1 - t0, g: m(g), w: m(w), hr: m(hr), best: false }; });
  const fast = rows.reduce((b, r) => r.sec > 0 && (b < 0 || r.sec < rows[b].sec) ? r.n - 1 : b, -1); if (fast >= 0 && rows.length > 1) rows[fast].best = true; return rows;
}

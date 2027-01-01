// Geländehöhen entlang der Strecke, bevor die 3D-Welt gebaut wird. Damit liegt der Weg im Bild auf dem Gelände (folgeBoden in worldgeo.ts)
import { ohneDaecher } from './worldhoehe.ts';
import type { Frame, Path } from './worldgeo';

const HOLEN = 5000, RAD = Math.PI / 180;
/** So weit neben der Strecke zählen Höhendaten mit, um Dächer zu erkennen */
const NEBEN = 260, meter = (lat: number, N: number) => 40075016 * Math.cos(lat * RAD) / N / 256;
async function kachel(k: string, aus: AbortSignal): Promise<Float32Array | null> {
  const r = await fetch(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${k}.png`, { signal: aus }); if (!r.ok) return null;
  const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0); b.close();
  const d = g.getImageData(0, 0, 256, 256).data, out = new Float32Array(65536); for (let i = 0; i < 65536; i++) out[i] = Math.max(-1, d[i * 4] * 256 + d[i * 4 + 1] + d[i * 4 + 2] / 256 - 32768); return out;
}
/** Welche Kacheln braucht die Strecke? Kurze Strecken nehmen dieselben wie das Gelände selbst, lange gröbere, damit es wenige bleiben */
export function kachelnAn(p: Path, f: Frame): { z: number; mx: Float64Array; my: Float64Array; soll: string[] } {
  const z = p.total <= 9000 ? 13 : p.total <= 32000 ? 12 : 11, N = 2 ** z, mx = new Float64Array(p.n), my = new Float64Array(p.n), soll = new Set<string>(), r = Math.round(NEBEN / meter(f.lat0, N));
  for (let i = 0; i < p.n; i++) { const la = f.lat0 - p.z[i] / f.kz, lo = f.lon0 + p.x[i] / f.kx; mx[i] = (lo + 180) / 360 * N * 256 - .5; my[i] = (1 - Math.asinh(Math.tan(la * RAD)) / Math.PI) / 2 * N * 256 - .5; for (const a of i % 20 ? [0, 1] : [-r, 0, 1, r]) for (const b of i % 20 ? [0, 1] : [-r, 0, 1, r]) soll.add(Math.floor((mx[i] + a) / 256) + '/' + Math.floor((my[i] + b) / 256)); }
  return { z, mx, my, soll: [...soll] };
}
/** Geländehöhe an jedem Punkt der Strecke, NaN wo nichts zu holen war. Dauert es zu lange, geht es ohne weiter: dann bleibt es bei den Höhen der Strecke */
export async function bodenAn(p: Path, f: Frame, holen: (k: string, aus: AbortSignal) => Promise<Float32Array | null> = kachel, /** Meter Haus in den Höhen (lastAn in worldvolumen.ts), gefragt in Weltkoordinaten von 0 bis 1 */ last: Promise<((mx: number, my: number) => number) | null> | null = null): Promise<Float64Array | null> {
  const { z, mx, my, soll } = kachelnAn(p, f), N = 2 ** z, stop = new AbortController(), zeit = setTimeout(() => stop.abort(), HOLEN), T = new Map<string, Float32Array>();
  try { await Promise.all(soll.map(async k => { const [x, y] = k.split('/').map(Number), t = y < 0 || y >= N ? null : await holen(`${z}/${(x % N + N) % N}/${y}`, stop.signal).catch(() => null); if (t) T.set(k, t); })); } finally { clearTimeout(zeit); }
  if (T.size < soll.length) return null;
  const haus = await last?.catch(() => null), e = (i: number, j: number) => (T.get((i >> 8) + '/' + (j >> 8))?.[(j & 255) * 256 + (i & 255)] ?? NaN) - (haus?.((i + .5) / 256 / N, (j + .5) / 256 / N) ?? 0);
  // In der Stadt messen die Daten Dächer mit. Sie kommen hier genauso heraus wie später im Gelände, sonst stiege der Weg auf ein Hochhaus
  const cell = meter(f.lat0, N), r = Math.round(NEBEN / cell), teile = new Map<string, number[]>(), out = new Float64Array(p.n).fill(NaN); for (let k = 0; k < p.n; k++) { const s = Math.floor(mx[k]) + 1 >> 7, t = Math.floor(my[k]) + 1 >> 7, q = s + '/' + t, l = teile.get(q); if (l) l.push(k); else teile.set(q, [k]); }
  for (const l of teile.values()) { let i0 = Infinity, j0 = Infinity, i1 = -Infinity, j1 = -Infinity; for (const k of l) { i0 = Math.min(i0, Math.floor(mx[k])); i1 = Math.max(i1, Math.floor(mx[k]) + 1); j0 = Math.min(j0, Math.floor(my[k])); j1 = Math.max(j1, Math.floor(my[k]) + 1); }
    const g = Math.max(i1 - i0, j1 - j0) + 1 + 2 * r, A = new Float32Array(g * g), halt = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v)); for (let b = 0; b < g; b++) for (let a = 0; a < g; a++) { const i = i0 - r + a, j = j0 - r + b, h = e(i, j); A[b * g + a] = h === h ? h : e(halt(i, i0, i1), halt(j, j0, j1)); }
    const { B, rau } = ohneDaecher(A, g, cell), h = (i: number, j: number) => { const o = (j - j0 + r) * g + i - i0 + r; return A[o] + (B[o] - A[o]) * rau(o); };
    for (const k of l) { const i = Math.floor(mx[k]), j = Math.floor(my[k]), a = mx[k] - i, b = my[k] - j; out[k] = (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b; } }
  return out;
}

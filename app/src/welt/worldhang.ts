// Böschungen neben der Strecke: Straßen am Hang sind quer eben und liegen dort höher als das Gelände. Was auf dem Boden steht (Pflanzen, Gras, Haustüren, Kamera), fragt hier die Höhe der Böschung ab

/** Dreiecke in einem Raster aus Zellen zu 4 m. tri je Dreieck neun Zahlen: drei Ecken x, y, z */
export type Hang = { box: Float64Array; at: Uint32Array; list: Uint32Array; tri: Float32Array; /** Ab diesem Dreieck ersetzt die Böschung das Gelände, auch wo sie tiefer liegt: der angeschnittene Boden am Weg (wegboden in worldfels.ts) */ fest?: number };
const ZELLE = 4;

export function hang(pos: ArrayLike<number>, idx: ArrayLike<number>): Hang | null {
  const n = Math.floor(idx.length / 3); if (!n) return null;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (let i = 0; i < n * 3; i++) { const k = idx[i] * 3; x0 = Math.min(x0, pos[k]); x1 = Math.max(x1, pos[k]); z0 = Math.min(z0, pos[k + 2]); z1 = Math.max(z1, pos[k + 2]); }
  const w = Math.floor((x1 - x0) / ZELLE) + 1, h = Math.floor((z1 - z0) / ZELLE) + 1, tri = new Float32Array(n * 9), at = new Uint32Array(w * h + 1), paare: number[] = [];
  for (let t = 0; t < n; t++) { let a0 = Infinity, b0 = Infinity, a1 = -Infinity, b1 = -Infinity;
    for (let c = 0; c < 3; c++) { const k = idx[t * 3 + c] * 3; for (let o = 0; o < 3; o++) tri[t * 9 + c * 3 + o] = pos[k + o]; a0 = Math.min(a0, pos[k]); a1 = Math.max(a1, pos[k]); b0 = Math.min(b0, pos[k + 2]); b1 = Math.max(b1, pos[k + 2]); }
    for (let b = Math.floor((b0 - z0) / ZELLE); b <= Math.floor((b1 - z0) / ZELLE); b++) for (let a = Math.floor((a0 - x0) / ZELLE); a <= Math.floor((a1 - x0) / ZELLE); a++) { paare.push(b * w + a, t); at[b * w + a + 1]++; } }
  for (let i = 0; i < w * h; i++) at[i + 1] += at[i]; const list = new Uint32Array(paare.length / 2), frei = at.slice(0, w * h); for (let i = 0; i < paare.length; i += 2) list[frei[paare[i]]++] = paare[i + 1];
  return { box: Float64Array.of(x0, z0, w, h), at, list, tri };
}

/** Höchste Fläche an dieser Stelle zwischen zwei Höhen, NaN wo keine liegt: der Belag unter den Füßen, nicht die Brücke darüber */
export function hangNahe(H: Hang, x: number, z: number, y0: number, y1: number): number {
  const [x0, z0, w, h] = H.box, a = Math.floor((x - x0) / ZELLE), b = Math.floor((z - z0) / ZELLE); if (!(a >= 0 && b >= 0 && a < w && b < h)) return NaN; let best = NaN; const g = H.tri;
  for (let q = H.at[b * w + a], e = H.at[b * w + a + 1]; q < e; q++) { const o = H.list[q] * 9, ux = g[o + 3] - g[o], uz = g[o + 5] - g[o + 2], vx = g[o + 6] - g[o], vz = g[o + 8] - g[o + 2], d = ux * vz - vx * uz; if (Math.abs(d) < 1e-6) continue;
    const px = x - g[o], pz = z - g[o + 2], s = (px * vz - vx * pz) / d, t = (ux * pz - px * uz) / d; if (s < -.001 || t < -.001 || s + t > 1.001) continue;
    const y = g[o + 1] + s * (g[o + 4] - g[o + 1]) + t * (g[o + 7] - g[o + 1]); if (y >= y0 && y <= y1 && !(y <= best)) best = y; }
  return best;
}

/** Höhe der obersten Böschung an dieser Stelle, NaN wo keine liegt. aus bekommt die Neigung (x, y, z der Senkrechten) und an vierter Stelle 1, wo sie das Gelände ersetzt */
export function hangHoehe(H: Hang, x: number, z: number, aus?: number[]): number {
  if (aus) aus[3] = 0;
  const [x0, z0, w, h] = H.box, a = Math.floor((x - x0) / ZELLE), b = Math.floor((z - z0) / ZELLE); if (!(a >= 0 && b >= 0 && a < w && b < h)) return NaN; let best = NaN, T = -1; const g = H.tri;
  for (let q = H.at[b * w + a], e = H.at[b * w + a + 1]; q < e; q++) { const o = H.list[q] * 9, ux = g[o + 3] - g[o], uz = g[o + 5] - g[o + 2], vx = g[o + 6] - g[o], vz = g[o + 8] - g[o + 2], d = ux * vz - vx * uz; if (Math.abs(d) < 1e-6) continue;
    const px = x - g[o], pz = z - g[o + 2], s = (px * vz - vx * pz) / d, t = (ux * pz - px * uz) / d; if (s < -.001 || t < -.001 || s + t > 1.001) continue;
    const y = g[o + 1] + s * (g[o + 4] - g[o + 1]) + t * (g[o + 7] - g[o + 1]); if (!(y <= best)) { best = y; T = o; } }
  if (aus && T >= 0) { if (H.fest !== undefined && T >= H.fest * 9) aus[3] = 1; const ux = g[T + 3] - g[T], uy = g[T + 4] - g[T + 1], uz = g[T + 5] - g[T + 2], vx = g[T + 6] - g[T], vy = g[T + 7] - g[T + 1], vz = g[T + 8] - g[T + 2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = (Math.hypot(nx, ny, nz) || 1) * (ny < 0 ? -1 : 1); nx /= l; ny /= l; nz /= l; aus[0] = nx; aus[1] = ny; aus[2] = nz; }
  return best;
}

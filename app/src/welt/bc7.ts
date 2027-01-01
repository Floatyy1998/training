// Packt Bilder im Browser in das Format BC7, das die Grafikkarte direkt lesen kann: ein Viertel des Speichers, kaum sichtbarer Unterschied.
// Nur Modus 6 (ein Farbverlauf je 4 × 4 Punkte, 16 Stufen, mit Deckkraft). Das ist für Putz, Stein, Dächer und Luftbilder genau genug und schnell. Läuft im Faden, ohne DOM

const W4 = [0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64];
/** Lage zwischen den Endfarben in 1/256 zur nächsten der 16 Stufen */
const STUFE = Uint8Array.from({ length: 257 }, (_, i) => { let b = 0; for (let k = 1; k < 16; k++) if (Math.abs(W4[k] * 4 - i) < Math.abs(W4[b] * 4 - i)) b = k; return b; });

/** Ein Bild ohne Verkleinerungen. px: RGBA, Breite und Höhe Vielfache von 4 */
export function packe(px: Uint8Array | Uint8ClampedArray, w: number, h: number, out = new Uint8Array(w * h), ab = 0): Uint8Array {
  const o = new DataView(out.buffer, out.byteOffset), c = new Float32Array(64), ix = new Uint8Array(16), e = new Float32Array(8), q = new Uint8Array(8);
  for (let by = 0; by < h; by += 4) for (let bx = 0; bx < w; bx += 4, ab += 16) {
    let r = 0, g = 0, b = 0, a = 0, amin = 255;
    for (let y = 0, k = 0; y < 4; y++) { let i = ((by + y) * w + bx) * 4; for (let x = 0; x < 4; x++, i += 4, k += 4) { r += c[k] = px[i]; g += c[k + 1] = px[i + 1]; b += c[k + 2] = px[i + 2]; const v = px[i + 3]; a += c[k + 3] = v; if (v < amin) amin = v; } }
    r /= 16; g /= 16; b /= 16; a /= 16; const dicht = amin === 255;
    // Hauptrichtung der Farben im Block
    let rr = 0, rg = 0, rb = 0, ra = 0, gg = 0, gb = 0, ga = 0, bb = 0, ba = 0, aa = 0;
    for (let k = 0; k < 64; k += 4) { const x = c[k] - r, y = c[k + 1] - g, z = c[k + 2] - b, v = c[k + 3] - a; rr += x * x; rg += x * y; rb += x * z; gg += y * y; gb += y * z; bb += z * z; if (!dicht) { ra += x * v; ga += y * v; ba += z * v; aa += v * v; } }
    let vr = rr >= gg && rr >= bb ? rr : gg >= bb ? rg : rb, vg = rr >= gg && rr >= bb ? rg : gg >= bb ? gg : gb, vb = rr >= gg && rr >= bb ? rb : gg >= bb ? gb : bb, va = dicht ? 0 : aa > rr + gg + bb ? aa : 0; if (va) { vr = ra; vg = ga; vb = ba; }
    for (let n = 0; n < 4; n++) { const x = vr * rr + vg * rg + vb * rb + va * ra, y = vr * rg + vg * gg + vb * gb + va * ga, z = vr * rb + vg * gb + vb * bb + va * ba, v = vr * ra + vg * ga + vb * ba + va * aa, m = Math.max(Math.abs(x), Math.abs(y), Math.abs(z), Math.abs(v)); if (m < 1e-6) break; vr = x / m; vg = y / m; vb = z / m; va = v / m; }
    const l = Math.sqrt(vr * vr + vg * vg + vb * vb + va * va) || 1; vr /= l; vg /= l; vb /= l; va /= l;
    let lo = 1e9, hi = -1e9; for (let k = 0; k < 64; k += 4) { const t = (c[k] - r) * vr + (c[k + 1] - g) * vg + (c[k + 2] - b) * vb + (c[k + 3] - a) * va; if (t < lo) lo = t; if (t > hi) hi = t; }
    e[0] = r + vr * lo; e[1] = g + vg * lo; e[2] = b + vb * lo; e[3] = a + va * lo; e[4] = r + vr * hi; e[5] = g + vg * hi; e[6] = b + vb * hi; e[7] = a + va * hi;
    let p0 = 1, p1 = 1;
    for (let lauf = 0; ; lauf++) {
      // Endfarben haben 7 Bit und je ein gemeinsames letztes Bit. Volle Deckkraft braucht es gesetzt
      p0 = dicht ? 1 : gerade(e, 0) ? 0 : 1; p1 = dicht ? 1 : gerade(e, 4) ? 0 : 1;
      for (let k = 0; k < 8; k++) { const p = k < 4 ? p0 : p1, v = Math.round((e[k] - p) / 2); q[k] = v < 0 ? 0 : v > 127 ? 127 : v; } if (dicht) q[3] = q[7] = 127;
      const r0 = q[0] * 2 + p0, g0 = q[1] * 2 + p0, b0 = q[2] * 2 + p0, a0 = q[3] * 2 + p0, dr = q[4] * 2 + p1 - r0, dg = q[5] * 2 + p1 - g0, db = q[6] * 2 + p1 - b0, da = q[7] * 2 + p1 - a0, dd = dr * dr + dg * dg + db * db + da * da, f = dd ? 256 / dd : 0;
      for (let k = 0, i = 0; k < 64; k += 4, i++) { const t = ((c[k] - r0) * dr + (c[k + 1] - g0) * dg + (c[k + 2] - b0) * db + (c[k + 3] - a0) * da) * f; ix[i] = STUFE[t <= 0 ? 0 : t >= 256 ? 256 : t + .5 | 0]; }
      if (lauf || !dd) break;
      // Einmal nachbessern: zu diesen Stufen die besten Endfarben (kleinste Quadrate)
      let s00 = 0, s01 = 0, s11 = 0; const u = e; let u0 = 0, u1 = 0, u2 = 0, u3 = 0, w0 = 0, w1 = 0, w2 = 0, w3 = 0;
      for (let i = 0, k = 0; i < 16; i++, k += 4) { const t = W4[ix[i]] / 64, s = 1 - t; s00 += s * s; s01 += s * t; s11 += t * t; u0 += s * c[k]; u1 += s * c[k + 1]; u2 += s * c[k + 2]; u3 += s * c[k + 3]; w0 += t * c[k]; w1 += t * c[k + 1]; w2 += t * c[k + 2]; w3 += t * c[k + 3]; }
      const det = s00 * s11 - s01 * s01; if (det < 1e-4) break; const m = 1 / det;
      u[0] = (u0 * s11 - w0 * s01) * m; u[1] = (u1 * s11 - w1 * s01) * m; u[2] = (u2 * s11 - w2 * s01) * m; u[3] = (u3 * s11 - w3 * s01) * m; u[4] = (w0 * s00 - u0 * s01) * m; u[5] = (w1 * s00 - u1 * s01) * m; u[6] = (w2 * s00 - u2 * s01) * m; u[7] = (w3 * s00 - u3 * s01) * m;
      for (let k = 0; k < 8; k++) u[k] = u[k] < 0 ? 0 : u[k] > 255 ? 255 : u[k];
    }
    // Die erste Stufe wird mit drei Bit gespeichert, muss also unter 8 liegen: sonst Enden tauschen
    if (ix[0] > 7) { for (let k = 0; k < 4; k++) { const t = q[k]; q[k] = q[k + 4]; q[k + 4] = t; } const t = p0; p0 = p1; p1 = t; for (let i = 0; i < 16; i++) ix[i] = 15 - ix[i]; }
    // 128 Bit, das niederwertigste zuerst: Modus, R0 R1 G0 G1 B0 B1 A0 A1 zu 7 Bit, P0 P1, Stufen
    o.setUint32(ab, (64 | q[0] << 7 | q[4] << 14 | q[1] << 21 | q[5] << 28) >>> 0, true);
    o.setUint32(ab + 4, (q[5] >>> 4 | q[2] << 3 | q[6] << 10 | q[3] << 17 | q[7] << 24 | p0 << 31) >>> 0, true);
    o.setUint32(ab + 8, (p1 | ix[0] << 1 | ix[1] << 4 | ix[2] << 8 | ix[3] << 12 | ix[4] << 16 | ix[5] << 20 | ix[6] << 24 | ix[7] << 28) >>> 0, true);
    o.setUint32(ab + 12, (ix[8] | ix[9] << 4 | ix[10] << 8 | ix[11] << 12 | ix[12] << 16 | ix[13] << 20 | ix[14] << 24 | ix[15] << 28) >>> 0, true);
  }
  return out;
}
/** Trifft das letzte Bit 0 die vier Werte ab k besser als 1? */
const gerade = (e: Float32Array, k: number) => { let s = 0; for (let i = k; i < k + 4; i++) { const v = e[i], g = v - 2 * Math.round(v / 2), u = v - 1 - 2 * Math.round((v - 1) / 2); s += g * g - u * u; } return s < 0; };

/** Halbe Größe. farbe: Farben werden im linearen Licht gemittelt wie auf der Grafikkarte, sonst einfach */
const LIN = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; }), SRGB = Uint8Array.from({ length: 4097 }, (_, i) => { const c = i / 4096; return Math.round(255 * (c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055)); });
export function halb(px: Uint8Array | Uint8ClampedArray, w: number, h: number, farbe: boolean): Uint8Array {
  const W = w >> 1, H = h >> 1, o = new Uint8Array(W * H * 4);
  for (let y = 0, k = 0; y < H; y++) for (let x = 0; x < W; x++, k += 4) { const i = (y * 2 * w + x * 2) * 4, j = i + w * 4; for (let q = 0; q < 3; q++) o[k + q] = farbe ? SRGB[(LIN[px[i + q]] + LIN[px[i + 4 + q]] + LIN[px[j + q]] + LIN[px[j + 4 + q]]) * 1024 + .5 | 0] : px[i + q] + px[i + 4 + q] + px[j + q] + px[j + 4 + q] + 2 >> 2; o[k + 3] = px[i + 3] + px[i + 7] + px[j + 3] + px[j + 7] + 2 >> 2; }
  return o;
}
export type Stufen = { data: Uint8Array; width: number; height: number }[];
/** Eine Stufe jeder Größe: Angefangene Blöcke (Kante kein Vielfaches von 4) füllt der Rand des Bilds */
export function packeStufe(p: Uint8Array | Uint8ClampedArray, w: number, h: number): Stufen[number] { const W = w + 3 & ~3, H = h + 3 & ~3; if (W === w && H === h) return { data: packe(p, w, h), width: w, height: h }; const v = new Uint8Array(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (Math.min(y, h - 1) * w + Math.min(x, w - 1)) * 4; for (let q = 0; q < 4; q++) v[(y * W + x) * 4 + q] = p[i + q]; } return { data: packe(v, W, H), width: w, height: h }; }
/** Bild samt allen Verkleinerungen. Was in keine ganzen Blöcke aufgeht (3840 → 30, 15, 7 …; am Ende 2 und 1), wird aufgefüllt */
export function packeAlles(px: Uint8Array | Uint8ClampedArray, w: number, h: number, farbe: boolean): Stufen {
  const l: Stufen = []; let p = px;
  for (;;) { l.push(packeStufe(p, w, h));
    if (w === 1 && h === 1) return l; if (w === 1 || h === 1) { const nw = Math.max(1, w >> 1), nh = Math.max(1, h >> 1), v = new Uint8Array(nw * nh * 4); for (let i = 0; i < nw * nh; i++) for (let q = 0; q < 4; q++) v[i * 4 + q] = p[i * 8 + q] + p[i * 8 + 4 + q] + 1 >> 1; p = v; w = nw; h = nh; } else { p = halb(p, w, h, farbe); w >>= 1; h >>= 1; } }
}

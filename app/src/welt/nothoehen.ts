// Kommt das Gelände nicht vom Server, trägt die Strecke ihre eigenen Höhen: Rund um den Weg entsteht daraus ein weicher Boden. Besser ein schlichtes Tal als keine Welt.
/** Höhen je Punkt einer Kachel von 256 mal 256. px, pz: Lage der Streckenpunkte in Bildpunkten dieser Kachel; h: ihre Höhe */
export function nothoehen(px: ArrayLike<number>, py: ArrayLike<number>, h: ArrayLike<number>, n = h.length): Float32Array<ArrayBuffer> {
  const R = 16, G = R + 1, grob = new Float64Array(G * G), schritt = Math.max(1, Math.floor(n / 600));
  for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { const x = a * 256 / R, y = b * 256 / R; let s = 0, w = 0; for (let i = 0; i < n; i += schritt) { const d = (px[i] - x) ** 2 + (py[i] - y) ** 2 + 4, g = 1 / (d * d); s += h[i] * g; w += g; } grob[b * G + a] = w ? s / w : 0; }
  const out = new Float32Array(65536); for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { const u = (x + .5) / 256 * R, v = (y + .5) / 256 * R, a = Math.min(R - 1, Math.floor(u)), b = Math.min(R - 1, Math.floor(v)), s = u - a, t = v - b, i = b * G + a; out[y * 256 + x] = (grob[i] * (1 - s) + grob[i + 1] * s) * (1 - t) + (grob[i + G] * (1 - s) + grob[i + G + 1] * s) * t; }
  return out;
}

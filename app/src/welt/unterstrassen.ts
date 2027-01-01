// Unter dem Straßennetz ist das Gelände ausgeschnitten. Sein Raster ist mit rund 8 m gröber als Gassen und Vorplätze, an Hängen stieße es sonst in Flecken durch Asphalt und Pflaster.
// Am Rand bleibt gut ein Bildpunkt Gelände unter der Fläche stehen, damit am Saum kein Spalt klafft.

/** Welche Bildpunkte ganz unter einer Fläche liegen. deckung: 0 bis 255 je Bildpunkt, b breit und h hoch. Zurück kommt 1, wo auch alle Nachbarn im Umkreis r bedeckt sind */
export function innen(deckung: ArrayLike<number>, b: number, h: number, r = 1): Uint8Array {
  const quer = new Uint8Array(b * h), aus = new Uint8Array(b * h);
  for (let y = 0; y < h; y++) for (let x = r; x < b - r; x++) { let an = 1; for (let o = -r; o <= r && an; o++) if (deckung[y * b + x + o] < 250) an = 0; quer[y * b + x] = an; }
  for (let y = r; y < h - r; y++) for (let x = 0; x < b; x++) { let an = 1; for (let o = -r; o <= r && an; o++) if (!quer[(y + o) * b + x]) an = 0; aus[y * b + x] = an; }
  return aus;
}

type Netz = { pos: ArrayLike<number>; idx: ArrayLike<number> };
/** Schneidet in der Bodenmaske (Grün 0: kein Gelände) alles aus, was unter den Flächen liegt. n: Kantenlänge der Maske, U und V: Meter in Kachelmaß 0 bis 1, land: Höhe des Geländes. Unter Brücken, wo es mehr als einen halben Meter tiefer liegt, bleibt es stehen */
export function schneideStrassen(maske: OffscreenCanvasRenderingContext2D, n: number, netze: Netz[], U: (x: number) => number, V: (z: number) => number, land: (u: number, v: number) => number): number {
  let x0 = n, y0 = n, x1 = 0, y1 = 0; const lagen = netze.map(q => { const m = q.pos.length / 3, p = new Float32Array(m * 2); for (let i = 0; i < m; i++) { const a = p[i * 2] = U(q.pos[i * 3]) * n, b = p[i * 2 + 1] = V(q.pos[i * 3 + 2]) * n; if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b; } return p; });
  x0 = Math.max(0, Math.floor(x0) - 2); y0 = Math.max(0, Math.floor(y0) - 2); x1 = Math.min(n, Math.ceil(x1) + 2); y1 = Math.min(n, Math.ceil(y1) + 2); const b = x1 - x0, h = y1 - y0; if (b < 3 || h < 3) return 0;
  const g = new OffscreenCanvas(b, h).getContext('2d', { willReadFrequently: true })!; g.fillStyle = '#fff';
  // Alle Dreiecke in einem Zug und mit gleichem Umlaufsinn: So entstehen an ihren gemeinsamen Kanten keine halb bedeckten Bildpunkte
  g.beginPath(); netze.forEach((q, k) => { const p = lagen[k]; for (let i = 0; i < q.idx.length; i += 3) { const a = q.idx[i] * 2; let c = q.idx[i + 1] * 2, d = q.idx[i + 2] * 2; const dreh = (p[c] - p[a]) * (p[d + 1] - p[a + 1]) - (p[d] - p[a]) * (p[c + 1] - p[a + 1]); if (!dreh) continue; const y = (q.pos[a / 2 * 3 + 1] + q.pos[c / 2 * 3 + 1] + q.pos[d / 2 * 3 + 1]) / 3, u = (p[a] + p[c] + p[d]) / 3 / n, v = (p[a + 1] + p[c + 1] + p[d + 1]) / 3 / n; if (u < 0 || u > 1 || v < 0 || v > 1 || y - land(u, v) > .5) continue; if (dreh < 0) [c, d] = [d, c]; g.moveTo(p[a] - x0, p[a + 1] - y0); g.lineTo(p[c] - x0, p[c + 1] - y0); g.lineTo(p[d] - x0, p[d + 1] - y0); g.closePath(); } }); g.fill('nonzero');
  const voll = g.getImageData(0, 0, b, h).data, deckung = new Uint8Array(b * h); for (let i = 0; i < deckung.length; i++) deckung[i] = voll[i * 4 + 3];
  const drin = innen(deckung, b, h), im = maske.getImageData(x0, y0, b, h); let zahl = 0; for (let i = 0; i < drin.length; i++) if (drin[i]) { im.data[i * 4 + 1] = 0; zahl++; } if (zahl) maske.putImageData(im, x0, y0); return zahl;
}

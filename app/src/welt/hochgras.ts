// Ichu-Gras auf dem Boden: Das Hochland der Anden ist bis zum Horizont mit blassen Grasbüscheln bewachsen. Nah stehen echte Halme (worldgrass.ts, Sorte ichu), bis 150 m einzelne Büschel (flora.ts, tufts).
// Dahinter übernimmt der Boden: worldground.ts legt Strohfarbe darüber, umso dichter, je flacher man blickt (uSoilT), und diese Datei gibt dem Bodenbild der Kachel einen Hauch davon
type Q = OffscreenCanvasRenderingContext2D;
/** Strohfarbe (sRGB), gemessen an Fotos aus der Puna */
export const STROH: [number, number, number] = [158, 140, 92];
/** Wie dicht das Gras hier steht: unter 2900 m und über 4950 m gar nicht, am steilen Hang nicht. hang: Steigung (1 = 45 Grad) */
export function hochgrasMenge(hoch: number, hang: number): number { const s = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }; return s(2900, 3250, hoch) * (1 - s(4650, 4950, hoch)) * (1 - s(.55, 1, hang)); }
/** Strohfarbe weich auf das kleine Bodenbild g (Kantenlänge N) legen. hoch: Höhe über dem Meer an einem Ort der Kachel (0 bis 1), breit: Kantenlänge der Kachel in Metern */
export function hochgras(g: Q, N: number, breit: number, hoch: (u: number, v: number) => number): void {
  const im = g.createImageData(N, N), h = new Float32Array(N * N); for (let i = 0; i < N * N; i++) h[i] = hoch((i % N + .5) / N, (Math.floor(i / N) + .5) / N);
  for (let i = 0; i < N * N; i++) { const a = i % N, b = Math.floor(i / N), l = b * N + Math.max(0, a - 1), r = b * N + Math.min(N - 1, a + 1), o = Math.max(0, b - 1) * N + a, u = Math.min(N - 1, b + 1) * N + a, hang = Math.hypot((h[r] - h[l]) / (r - l), (h[u] - h[o]) / ((u - o) / N)) * N / breit; im.data.set([...STROH, Math.round(255 * .24 * hochgrasMenge(h[i], hang))], i * 4); }
  g.putImageData(im, 0, 0);
}

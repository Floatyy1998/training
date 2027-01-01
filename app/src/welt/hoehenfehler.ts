// Kaputte Stellen in den groben Höhenkacheln (Zoom 7 bis 11): einzelne Punkte mit Tausenden Metern neben null, wo die feinen Kacheln stimmen. Dort gelten die Höhen aus Zoom 13.
// Rio, Vidigal unter dem Morro Dois Irmãos: 4109 m in 11/778/1159, 2948 m in 10/389/579. In der Ferne stand dort eine Pyramide, dreimal so hoch wie die echten Berge
/** Breite, Länge, Umkreis in Metern */
const STELLEN: readonly (readonly [number, number, number])[] = [[-22.9972, -43.2385, 1300]];
const FEIN = 13;
/** k: Kachel "z/x/y", d: ihre 256 x 256 Höhen (wird geändert), hol: lädt eine Kachel */
export async function heile(k: string, d: Float32Array, hol: (k: string) => Promise<Float32Array | null>): Promise<Float32Array> {
  const [z, x, y] = k.split('/').map(Number); if (z < 7 || z > 11) return d; const N = 2 ** z, n = 2 ** (FEIN - z);
  for (const [la, lo, r] of STELLEN) {
    const u = ((lo + 180) / 360 * N - x) * 256, v = ((1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2 * N - y) * 256, q = r / (40075016 * Math.cos(la * Math.PI / 180) / N / 256); if (u < -q || v < -q || u > 256 + q || v > 256 + q) continue;
    for (let b = Math.max(0, Math.floor(v - q)); b <= Math.min(255, v + q); b++) for (let a = Math.max(0, Math.floor(u - q)); a <= Math.min(255, u + q); a++) { if (Math.hypot(a + .5 - u, b + .5 - v) > q) continue;
      const X = (x + (a + .5) / 256) * n, Y = (y + (b + .5) / 256) * n, t = await hol(`${FEIN}/${Math.floor(X)}/${Math.floor(Y)}`); if (t) d[b * 256 + a] = t[Math.floor(Y % 1 * 256) * 256 + Math.floor(X % 1 * 256)]; }
  }
  return d;
}

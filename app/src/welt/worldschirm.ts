// Was hinter der ersten Häuserreihe liegt, sieht der Läufer nicht. Die Wände am Weg geben rund um die Kamera einen Horizont; ferne Häuser, die ganz darunter bleiben, werden nicht gezeichnet.
// Gerechnet wird mit den gebauten Wandstücken (ganzKurz in worldweit.ts), nie mit Umrissen: Wo ein Haus offen ist, bleibt der Blick frei. Dächer zählen nicht mit, also verdeckt das Bild eher mehr als hier gerechnet
/** Ein Wandstück: x0, z0, x1, z1 und Oberkante */
export const SCHIRM = 5;
/** Richtungen rund um die Kamera; Wände bis zu so vielen Metern Entfernung, je Ring ein eigener Horizont: Verdecken kann nur, was näher steht */
const N = 1440, RINGE = [60, 120, 220], JE = Math.PI * 2 / N, /** So viel höher (Steigung) und so viele Richtungen breiter muss die Wand sein */ LUFT = .012, RAND = 2;
export class Schirm {
  private waende = new Map<object, { w: Float32Array; b: number[] }>(); private h = RINGE.map(() => new Float32Array(N)); private wo = [1e9, 1e9, 1e9]; private neu = true; /** zählt mit, wenn sich der Horizont ändert */ stand = 0;
  dazu(k: object, w: Float32Array) { const b = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < w.length; i += SCHIRM) for (const e of [0, 2]) { b[0] = Math.min(b[0], w[i + e]); b[1] = Math.min(b[1], w[i + e + 1]); b[2] = Math.max(b[2], w[i + e]); b[3] = Math.max(b[3], w[i + e + 1]); } this.waende.set(k, { w, b }); this.neu = true; }
  weg(k: object) { if (this.waende.delete(k)) this.neu = true; }
  /** Horizont für diesen Standort; unter 20 cm Weg bleibt der alte stehen */
  rechne(x: number, y: number, z: number) {
    const W = this.wo; if (!this.neu && Math.hypot(W[0] - x, W[1] - y, W[2] - z) < .2) return; this.wo = [x, y, z]; this.neu = false; this.stand++; for (const h of this.h) h.fill(-1e9); const weit = RINGE[RINGE.length - 1];
    for (const { w, b } of this.waende.values()) { if (Math.hypot(Math.max(b[0] - x, 0, x - b[2]), Math.max(b[1] - z, 0, z - b[3])) > weit) continue;
      for (let i = 0; i < w.length; i += SCHIRM) { const ax = w[i] - x, az = w[i + 1] - z, ex = w[i + 2] - x - ax, ez = w[i + 3] - z - az, l = ex * ex + ez * ez, t = l ? Math.max(0, Math.min(1, -(ax * ex + az * ez) / l)) : 0; if ((ax + ex * t) ** 2 + (az + ez * t) ** 2 > weit * weit) continue;
        const kreuz = ax * ez - az * ex; if (Math.abs(kreuz) < 1e-3) continue; const a = Math.atan2(az, ax), d = Math.atan2(ax * ez - az * ex, ax * (ax + ex) + az * (az + ez)), a0 = d > 0 ? a : a + d, k0 = Math.ceil(a0 / JE - .5), k1 = Math.floor((a0 + Math.abs(d)) / JE - .5), hoch = w[i + 4] - y;
        for (let k = k0; k <= k1; k++) { const r = (k + .5) * JE, s = kreuz / (Math.cos(r) * ez - Math.sin(r) * ex); if (!(s > .05 && s < weit)) continue; const f = (k % N + N) % N, st = hoch / s; for (let q = RINGE.length - 1; q >= 0 && s < RINGE[q]; q--) if (st > this.h[q][f]) this.h[q][f] = st; } } }
  }
  /** Liegt der Kasten (x0, y0, z0, x1, y1, z1) ganz hinter Wänden? */
  verdeckt(b: ArrayLike<number>): boolean {
    const [x, y, z] = this.wo, dx = Math.max(b[0] - x, 0, x - b[3]), dz = Math.max(b[2] - z, 0, z - b[5]), nah = Math.hypot(dx, dz); let q = -1; while (q < RINGE.length - 1 && RINGE[q + 1] <= nah) q++; if (q < 0) return false;
    const mx = (b[0] + b[3]) / 2 - x, mz = (b[2] + b[5]) / 2 - z, m = Math.atan2(mz, mx); let a0 = 0, a1 = 0; for (const u of [b[0], b[3]]) for (const v of [b[2], b[5]]) { let d = Math.atan2(v - z, u - x) - m; if (d > Math.PI) d -= Math.PI * 2; else if (d < -Math.PI) d += Math.PI * 2; if (d < a0) a0 = d; if (d > a1) a1 = d; }
    const hoch = b[4] - y, st = (hoch > 0 ? hoch / nah : hoch / Math.hypot(Math.max(x - b[0], b[3] - x), Math.max(z - b[2], b[5] - z))) + LUFT, h = this.h[q]; for (let k = Math.floor((m + a0) / JE) - RAND, e = Math.ceil((m + a1) / JE) + RAND; k <= e; k++) if (h[(k % N + N) % N] < st) return false; return true;
  }
}

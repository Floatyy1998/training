// Wer von den Menschen und Booten gezeichnet wird: nur wer im Bild ist und nicht hinter einem Haus steht. Alle anderen gehen weiter, kosten aber keine Dreiecke
import { Frustum, Matrix4, Sphere, type Camera } from 'three';

/** haus: Stehen Häuser zwischen zwei Stellen? Hänge verdecken hier niemanden: In den Bergen sind zu wenige Menschen unterwegs, als dass es sich lohnt */
export type Sichtwahl = { haus?(ax: number, az: number, bx: number, bz: number): boolean };
export function sicht(o: Sichtwahl) {
  const F = new Frustum(), M = new Matrix4(), K = new Sphere(), merk = new Map<number, { um: number; zu: boolean }>(); let ex = NaN, ez = NaN, vx = 0, vz = 0;
  /** So viele Sekunden im Voraus wird gerechnet, damit niemand an einer Hausecke aufspringt */ const VORAUS = .4;
  return {
    /** Einmal je Bild, die Kamera muss schon stehen */
    bild(cam: Camera, dt = 0) { F.setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const e = cam.matrixWorld.elements; const s = Math.hypot(e[12] - ex, e[14] - ez); if (dt > 0 && s < 40 * dt) { const w = Math.min(1, dt * 6); vx += ((e[12] - ex) / dt - vx) * w; vz += ((e[14] - ez) / dt - vz) * w; } else vx = vz = 0; ex = e[12]; ez = e[14]; },
    /** Ist eine Kugel um diese Stelle im Bild? */
    imBild(x: number, y: number, z: number, r: number) { K.center.set(x, y, z); K.radius = r; return F.intersectsSphere(K); },
    /** Mensch Nummer nr mit den Füßen bei x, y, z. schatten: Wer dicht neben dem Bild steht, wirft noch seinen Schatten hinein */
    mensch(nr: number, x: number, y: number, z: number, uhr: number, schatten: boolean): boolean {
      const d = Math.hypot(x - ex, z - ez); if (!this.imBild(x, y + .9, z, schatten && d < 24 ? 4 : 1.15)) return false; if (d < 10) return true;
      let m = merk.get(nr); if (!m) merk.set(nr, m = { um: -1, zu: false }); if (uhr >= m.um || uhr < m.um - 1) { m.um = uhr + .12 + nr % 5 * .01; const nx = -(z - ez) / d * .8, nz = (x - ex) / d * .8 /* Schultern und ein Schritt zur Seite */; const ax = ex + vx * VORAUS, az = ez + vz * VORAUS; m.zu = !!o.haus && o.haus(ex, ez, x + nx, z + nz) && o.haus(ex, ez, x - nx, z - nz) && o.haus(ax, az, x + nx, z + nz) && o.haus(ax, az, x - nx, z - nz); } return !m.zu; } };
}

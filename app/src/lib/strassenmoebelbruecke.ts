// Räderstädte: Auf jeder Brücke lehnen Räder am Geländer. Hier entstehen die Stellen dafür, aufgestellt werden sie in strassenmoebel.ts
import { fahrbahn, ort, type Werk } from './worldbridgebau';

/** Zahlen je Stelle: x, y, z an der Innenseite des Geländers, Richtung zur Fahrbahn x, z, Richtung der Brücke x, z, Steigung in dieser Richtung, Nummer der Reihe */
export const RANDSTELLE = 9;
/** Abstand zweier Räder in Metern */ const JE = 1.15;
/** boden: Höhe des Belags, nass: Wasser. Nur wo hinter dem Geländer Wasser ist und die Brücke breit genug für Autos, Räder und Menschen */
export function brueckenrand(werke: Werk[], boden: (x: number, z: number) => number, nass: (x: number, z: number) => unknown): Float32Array {
  const aus: number[] = []; let reihe = 0;
  for (const w of werke) { const b = w.b; if (!w.auto || b.L < 5) continue; const an = (v: ArrayLike<number>, s: number) => v[Math.max(0, Math.min(b.n - 1, Math.round(s / b.L * (b.n - 1))))];
    for (const seite of [-1, 1]) { reihe++; for (let s = 1.4; s < b.L - 1.4; s += JE) { if (an(b.re, s) - an(b.li, s) < 5) continue; const q = (seite < 0 ? an(b.li, s) : an(b.re, s)) - seite * w.t.dick, [x, z, hx, hz] = ort(b, s, q), nx = hz * seite, nz = -hx * seite;
      if (!nass(x - nx * 1.3, z - nz * 1.3)) continue; const f = fahrbahn(w, s), y = boden(x + nx * .35, z + nz * .35); /* Gehweg oder Fahrbahn der Brücke, nie der Grund darunter */ if (!(Math.abs(y - f - .06) < .2)) continue;
      aus.push(x, y, z, nx, nz, hx, hz, (fahrbahn(w, Math.min(b.L, s + .6)) - fahrbahn(w, Math.max(0, s - .6))) / 1.2, reihe); } } }
  return Float32Array.from(aus);
}

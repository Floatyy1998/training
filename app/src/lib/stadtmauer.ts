// Stadtmauern, die die Karte als ein einziges Haus führt (Xi'an: 2,1 km lang, 11 m hoch). Der Hausbau setzte ihnen Fenster und Dach auf und brauchte für das eine Haus bis zu 17 s.
// Hier werden sie, was sie sind: eine glatte Mauer mit flacher Krone. Wo ein Wahrzeichen steht, bleibt sie weg
import earcut from 'earcut';
import { builder, type V3 } from './worldmesh';
import type { Brueckenteile } from './worldbridgebau';

export type Mauerzug = { /** Umriss in Metern der Welt */ ring: [number, number][]; h: number };
/** Über 1 km lang, im Mittel höchstens 25 m breit und 6 bis 15 m hoch: Das ist kein Haus. Lange Wohnblocks und Hallen sind höher, breiter oder kürzer */
export function istMauer(ring: ArrayLike<number>[], m: number, h: number): boolean {
  if (h < 6 || h > 15 || ring.length < 8) return false; let a = 0, um = 0, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < ring.length; i++) { const p = ring[i], q = ring[(i + 1) % ring.length]; a += p[0] * q[1] - q[0] * p[1]; um += Math.hypot(q[0] - p[0], q[1] - p[1]); x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }
  return Math.hypot(x1 - x0, z1 - z0) * m > 1000 && Math.abs(a) / um * m < 25;
}
/** hoch: Gelände in Metern. frei: false, wo ein Wahrzeichen die Mauer schon zeigt */
export function mauerzuege(l: Mauerzug[], hoch: (x: number, z: number) => number, frei: (x: number, z: number) => boolean): Brueckenteile {
  const B = builder(2.1), C: V3 = [.62, .64, .66], K: V3 = [.7, .7, .68], STUECK = 12;
  for (const { ring, h } of l) { let a = 0; ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length]; a += p[0] * q[1] - q[0] * p[1]; }); const s = a > 0 ? 1 : -1, krone = Math.min(...ring.map(p => hoch(p[0], p[1]))) + h;
    ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length], w = Math.hypot(q[0] - p[0], q[1] - p[1]); if (w < .05) return; const n = Math.max(1, Math.ceil(w / STUECK)), hin: V3 = [(q[1] - p[1]) / w * s, 0, -(q[0] - p[0]) / w * s];
      for (let k = 0; k < n; k++) { const at = (t: number): [number, number] => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], [x0, z0] = at(k / n), [x1, z1] = at((k + 1) / n); if (!frei((x0 + x1) / 2, (z0 + z1) / 2)) continue; const y0 = hoch(x0, z0) - .5, y1 = hoch(x1, z1) - .5; if (Math.max(y0, y1) > krone - 1) continue; B.face([[x0, y0, z0], [x1, y1, z1], [x1, krone, z1], [x0, krone, z0]], hin, C); } });
    const f = ring.flat(), t = earcut(f); for (let i = 0; i < t.length; i += 3) B.face([0, 1, 2].map(k => [f[t[i + k] * 2], krone, f[t[i + k] * 2 + 1]] as V3), [0, 1, 0], K); }
  const f = B.flat(); return { teile: f.idx.length ? [{ stoff: 'quader', f }] : [], saetze: [], tris: f.idx.length / 3 };
}

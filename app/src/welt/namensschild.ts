// Namensschilder der anderen in der 3D-Welt: wie deutlich sie zu sehen sind und ob ein Haus oder Hügel davorsteht. Reine Rechnung, ohne three.js

/** Bis nah m voll zu sehen, ab weit m gar nicht mehr */
export const SCHILD = { nah: 90, weit: 260 } as const;
type Punkt = { x: number; y: number; z: number };

/** Deckkraft nach Entfernung in m, dazwischen weich */
export function deutlich(fern: number): number { const t = Math.max(0, Math.min(1, (SCHILD.weit - fern) / (SCHILD.weit - SCHILD.nah))); return t * t * (3 - 2 * t); }

/** Steht zwischen Auge und Kopf ein Haus oder ein Hügel? haus: Höhe des Hauses an einer Stelle, 0 für keins. boden: Höhe des Geländes, null für unbekannt.
 *  Unter 18 m Abstand nie (dort sieht man die Figur, auch im Tunnel unter dem Gelände). Die ersten und letzten Meter zählen nicht, sonst verdeckt die Wand neben der Figur oder der Hang unter ihr das Schild */
export function verdeckt(auge: Punkt, kopf: Punkt, haus: (x: number, z: number) => number, boden: (x: number, z: number) => number | null): boolean {
  const dx = kopf.x - auge.x, dy = kopf.y - auge.y, dz = kopf.z - auge.z, L = Math.hypot(dx, dz), n = Math.min(90, Math.ceil(L / 2.5)); if (L < 18) return false;
  for (let i = 1; i < n; i++) { const f = i / n; if (f * L < 2 || (1 - f) * L < 3) continue; const x = auge.x + dx * f, z = auge.z + dz * f, y = auge.y + dy * f, g = boden(x, z); if (g === null) continue; if (y < g - .5) return true; const h = haus(x, z); if (h > 0 && y < g + h) return true; }
  return false;
}

/** Steht jemand zwischen Kamera und eigener Figur? Dann wird er nicht gezeichnet, sonst sieht man statt sich selbst nur einen Rücken. war: ob er gerade zu sehen ist, damit es an der Grenze nicht flackert */
export function imWeg(auge: Punkt, ich: Punkt, er: Punkt, war = true): boolean {
  const dx = ich.x - auge.x, dz = ich.z - auge.z, L2 = dx * dx + dz * dz; if (L2 < .25) return false; const L = Math.sqrt(L2), t = ((er.x - auge.x) * dx + (er.z - auge.z) * dz) / L2, quer = Math.abs((er.x - auge.x) * dz - (er.z - auge.z) * dx) / L, k = war ? 0 : .15; if (Math.hypot(er.x - auge.x, er.z - auge.z) < 1.7 + k) return true; // füllt sonst das halbe Bild
  return t * L > -.8 - k && (1 - t) * L > .6 - k && quer < .15 + .4 * Math.max(0, Math.min(1, t)) + .15 + k; // zur Kamera hin schmaler, wie der Blick selbst
}

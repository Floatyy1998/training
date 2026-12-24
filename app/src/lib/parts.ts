/** Abschnitt ohne längere Pause: Uhrzeiten in ms und Strecke in m */
export type Part = { von: number; bis: number; m: number };
const PAUSE = 60000;
/** Bewegung eintragen. Erst nach einer Minute Stillstand beginnt ein neuer Abschnitt */
export function moving(parts: Part[], now: number, m: number): Part[] {
  const p = parts.at(-1); if (!p || now - p.bis > PAUSE) return [...parts, { von: now, bis: now, m }];
  p.bis = now; p.m += m; return parts;
}

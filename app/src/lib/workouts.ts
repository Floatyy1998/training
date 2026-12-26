// Block: [Anzahl, Dauer in s, Watt, Erholung in s, Watt in der Erholung]. Gleiches Format wie in der alten KICKR-Seite
export type Block = [number, number, number, number, number];
/** z2: pulsgeregeltes Training mit so vielen Minuten, siehe zone2.ts */
export type Workout = { id: string; name: string; b: Block[]; z2?: number };
export type Step = { s: number; w: number; j: number; part: 1 | 3; name: string };

export const STARTER: Omit<Workout, 'id'>[] = [
  { name: '5 × 3 Minuten', b: [[1, 600, 120, 0, 100], [5, 180, 220, 120, 110], [1, 300, 100, 0, 100]] },
  { name: 'Lockere 45 Minuten', b: [[1, 300, 100, 0, 100], [1, 2100, 140, 0, 100], [1, 300, 100, 0, 100]] },
  { name: '2 × 15 Schwelle', b: [[1, 600, 120, 0, 100], [2, 900, 190, 300, 100], [1, 300, 100, 0, 100]] },
];
export const PARTS: [string, number, number, number, number][] = [['Einfahren', 1, 600, .55, 0], ['Dauerfahrt', 1, 1200, .7, 0], ['Schwelle', 2, 600, .95, 300], ['Intervalle', 5, 180, 1.1, 120], ['Sprints', 8, 30, 1.5, 60], ['Ausfahren', 1, 300, .45, 0]];

export function unfold(b: Block[]): Step[] {
  const r: Step[] = [];
  b.forEach(([n, d, w, p, pw], j) => {
    for (let k = 1; k <= n; k++) {
      r.push({ s: d, w, j, part: 1, name: n > 1 ? `Intervall ${k} von ${n}` : 'Fahren' });
      if (p) r.push({ s: p, w: pw, j, part: 3, name: 'Erholung' });
    }
  });
  return r;
}
export const totalTime = (s: Step[]) => s.reduce((a, z) => a + z.s, 0);
const int = (v: unknown, a: number, b: number) => Number.isInteger(v) && (v as number) >= a && (v as number) <= b;
export const blockOk = (z: unknown): z is Block => Array.isArray(z) && z.length === 5 && int(z[0], 1, 99) && int(z[1], 5, 35999) && int(z[2], 0, 2000) && int(z[3], 0, 35999) && int(z[4], 0, 2000);
export function parseTime(t: string) {
  t = t.trim().replace(',', '.');
  const m = /^(?:(\d):)?(\d{1,3}):([0-5]?\d)$/.exec(t);
  if (m) return +(m[1] || 0) * 3600 + +m[2] * 60 + +m[3];
  return /^\d{1,3}(\.\d+)?$/.test(t) ? Math.round(+t * 60) : null;
}

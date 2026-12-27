import { planSteps, sized, unfold, type Step, type Workout } from './workouts.ts';

/** Zonentraining: Der Puls hält dich in der gewählten Herzfrequenzzone. Rad: Watt aus der FTP. Laufband: Prozent des eingestellten Tempos.
 *  watt: Startwert als Anteil der FTP. warm: Aufwärmen in Abschnitten von 5 Minuten. plans: Gesamtdauer in Minuten, dazu Blöcke, Sekunden je Block und Pause.
 *  Zone 4 und 5 hält niemand lange am Stück, deshalb dort Blöcke */
export const ZONE_PLANS: { watt: number; warm: number[]; plans: Record<number, [number, number, number]> }[] = [
  { watt: .45, warm: [.35], plans: { 20: [1, 600, 0], 30: [1, 1200, 0], 45: [1, 2100, 0], 60: [1, 3000, 0] } },
  { watt: .65, warm: [.45, .55], plans: { 30: [1, 900, 0], 45: [1, 1800, 0], 60: [1, 2700, 0], 90: [1, 4500, 0], 120: [1, 6300, 0] } },
  { watt: .78, warm: [.5, .65], plans: { 30: [1, 900, 0], 45: [1, 1800, 0], 60: [1, 2700, 0], 75: [1, 3600, 0], 90: [1, 4500, 0] } },
  { watt: .92, warm: [.5, .7], plans: { 30: [2, 360, 180], 40: [2, 660, 180], 45: [3, 480, 180], 60: [4, 540, 180] } },
  { watt: 1.1, warm: [.5, .75], plans: { 30: [3, 180, 180], 40: [4, 240, 180], 45: [5, 240, 150] } },
];
export const minutesOf = (zone: number) => Object.keys(ZONE_PLANS[zone - 1].plans).map(Number);
/** Dauer, die es in dieser Zone gibt und die am nächsten liegt */
export const fitMinutes = (zone: number, min: number) => minutesOf(zone).reduce((a, m) => Math.abs(m - min) < Math.abs(a - min) ? m : a);
export const zoneWorkout = (zone: number, min: number): Workout => ({ id: 'zone', name: `Zonentraining Zone ${zone}`, pulse: { zone, min: fitMinutes(zone, min) } });
export function zoneSteps(sport: 'bike' | 'run', ftp: number, zone: number, min: number, scale = 100): Step[] {
  const z = ZONE_PLANS[zone - 1], [n, s, rest] = z.plans[fitMinutes(zone, min)], bike = sport === 'bike', w = (f: number) => Math.round(ftp * f / 5) * 5, out: Step[] = [];
  const add = (s: number, w: number, name: string, x: Partial<Step> = {}) => out.push({ s, w, j: 0, part: 1, name, ...x });
  z.warm.forEach((f, i) => add(300, bike ? w(f) : 85 - 10 * (z.warm.length - 1 - i), 'Aufwärmen'));
  for (let k = 1; k <= n; k++) { add(s, bike ? w(z.watt) : 100, `Zone ${zone}${n > 1 ? `, Block ${k} von ${n}` : ''}`, { hr: true }); if (k < n) add(rest, bike ? w(.45) : 60, 'Erholung', { part: 3 }); }
  add(300, bike ? w(Math.min(.45, z.watt - .1)) : 70, 'Ausklang'); return sized(out, bike ? scale : 100);
}
/** Abschnitte eines Trainings mit den aktuellen Werten des Fahrers */
export const stepsOf = (w: Workout, sport: 'bike' | 'run', ftp: number): Step[] => w.pulse ? zoneSteps(sport, ftp, w.pulse.zone, w.pulse.min, w.scale) : sport === 'run' ? [] : w.plan ? planSteps(w.plan, ftp, w.scale) : sized(unfold(w.b ?? []), w.scale);
/** So weit geht es höchstens herunter: Anteil des Startwerts */
export const floor = (sport: 'bike' | 'run') => sport === 'bike' ? .6 : .5;

/** k: Anteil des Startwerts. mean und slow: Puls über etwa 12 und 50 Sekunden, der Unterschied zeigt, wohin er geht */
export type Guard = { k: number; mean: number; slow: number; wait: number };
export const guard = (k = 1): Guard => ({ k, mean: 0, slow: 0, wait: 30 });
/** Puls beobachten und den Anteil anpassen. Der Puls folgt der Belastung erst nach etwa einer Minute, deshalb kleine Schritte mit Pause dazwischen.
 *  hi: letzter Schlag der gewählten Zone. Nie über den Startwert, ohne Puls bleibt alles, wie es ist */
export function watch(g: Guard, hr: number | null, dt: number, hi: number, low: number, on: boolean): Guard {
  if (!hr) return { ...g, mean: 0, slow: 0, wait: Math.max(g.wait, 20) };
  if (!g.mean) return { ...g, mean: hr, slow: hr, wait: Math.max(g.wait, 20) };
  const mean = g.mean + (hr - g.mean) * (1 - Math.exp(-dt / 12)), slow = g.slow + (hr - g.slow) * (1 - Math.exp(-dt / 50)), wait = Math.max(0, g.wait - dt), n = { ...g, mean, slow, wait };
  if (!on || wait > 0) return n;
  const trend = mean - slow, by = mean > hi + 6 ? -.08 : mean > hi + .5 ? -.05 : mean > hi - 3 && trend > -1 ? -.03 : g.k < 1 && mean < hi - 7 && trend < 1 ? .02 : 0;
  // Schon über der Grenze, aber der Puls fällt deutlich: erst abwarten
  if (!by || by < 0 && trend < -3) return n;
  return { ...n, k: Math.round(Math.min(1, Math.max(low, g.k + by)) * 1000) / 1000, wait: by < 0 ? 45 : 75 };
}

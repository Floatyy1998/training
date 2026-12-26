import { unfold, type Step, type Workout } from './workouts.ts';

/** Pulsgeregeltes Training. Rad: Watt aus der FTP. Laufband: Prozent des eingestellten Tempos */
export const Z2 = 'zone2', Z2_MINUTES = [30, 45, 60, 90, 120];
export function zone2(sport: 'bike' | 'run', ftp: number, minutes: number): Workout {
  const w = (f: number) => sport === 'bike' ? Math.round(ftp * f / 5) * 5 : 0, main = minutes * 60 - 900;
  return { id: Z2, name: 'True Zone 2', z2: minutes, b: sport === 'bike'
    ? [[1, 300, w(.45), 0, 0], [1, 300, w(.55), 0, 0], [1, main, w(.65), 0, 0], [1, 300, w(.45), 0, 0]]
    : [[1, 300, 75, 0, 0], [1, 300, 85, 0, 0], [1, main, 100, 0, 0], [1, 300, 70, 0, 0]] };
}
export const Z2_MAIN = 2, Z2_NAMES = ['Aufwärmen', 'Aufwärmen', 'Zone 2', 'Ausklang'];
/** Schritte eines Trainings, beim pulsgeregelten mit eigenen Namen */
export const stepsOf = (w: Workout): Step[] => unfold(w.b).map((s, i) => w.z2 ? { ...s, name: Z2_NAMES[i] } : s);
/** So weit geht es höchstens herunter: Anteil des Startwerts */
export const floor = (sport: 'bike' | 'run') => sport === 'bike' ? .6 : .5;

/** k: Anteil des Startwerts. mean und slow: Puls über etwa 12 und 50 Sekunden, der Unterschied zeigt, wohin er geht */
export type Guard = { k: number; mean: number; slow: number; wait: number };
export const guard = (k = 1): Guard => ({ k, mean: 0, slow: 0, wait: 30 });
/** Puls beobachten und den Anteil anpassen. Der Puls folgt der Belastung erst nach etwa einer Minute, deshalb kleine Schritte mit Pause dazwischen.
 *  hi: letzter Schlag in Zone 2. Nie über den Startwert, ohne Puls bleibt alles, wie es ist */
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

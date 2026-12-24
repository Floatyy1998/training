/** Angezeigte Position eines anderen Sportlers: läuft zwischen zwei Meldungen weiter und holt Abweichungen sanft auf */
export type Glide = { d: number; v: number; t: number };
/** est: Position nach der letzten Meldung und dem Tempo in m, v in m/s, t in ms */
export function glide(g: Glide | undefined, est: number, v: number, t: number): Glide {
  if (!g || Math.abs(est - g.d) > 150) return { d: est, v, t };
  const dt = (t - g.t) / 1000; if (dt <= 0) return g;
  const free = g.d + v * dt, d = Math.max(g.d, free + (est - free) * (1 - Math.exp(-dt / 1.5))); // nie rückwärts
  return { d, v: (d - g.d) / dt, t };
}

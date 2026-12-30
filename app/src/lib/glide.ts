/** Angezeigte Position eines anderen Sportlers: läuft zwischen zwei Meldungen weiter und holt Abweichungen sanft auf */
export type Glide = { d: number; v: number; t: number };
/** est: Position nach der letzten Meldung und dem Tempo in m, v in m/s, t in ms.
 *  Aufgeholt wird höchstens mit anderthalbfachem Tempo, gewartet mit gut halbem: Niemand rast nach einer Funklücke vorbei, und wer läuft, bleibt nie mitten auf der Straße stehen */
export function glide(g: Glide | undefined, est: number, v: number, t: number): Glide {
  if (!g || Math.abs(est - g.d) > 150) return { d: est, v, t };
  const dt = (t - g.t) / 1000; if (dt <= 0) return g;
  const free = g.d + v * dt, will = (free + (est - free) * (1 - Math.exp(-dt / 1.5)) - g.d) / dt, w = Math.max(v * .55, Math.min(v * 1.5 + 1.5, will)); // nie rückwärts
  return { d: g.d + w * dt, v: w, t };
}

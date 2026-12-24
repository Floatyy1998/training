// Tempo des Laufbands am Berg. Alles in km/h
/** Anteil des eingestellten Tempos bei Steigung g. k: Prozent langsamer je Prozent Steigung, höchstens die Hälfte */
export const easing = (g: number, k: number) => Math.max(.5, 1 - k / 100 * Math.max(0, g));
/** Nächster Schritt auf dem Weg von cur nach goal: schneller nur in kleinen Stufen */
export function paceStep(cur: number, goal: number, quick: boolean) {
  const up = quick ? (cur < 6 ? .5 : 1) : .3, down = quick ? 1 : .5;
  return Math.round(Math.max(cur - down, Math.min(cur + up, goal)) * 100) / 100;
}

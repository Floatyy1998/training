export const GRADE_COLORS: [number, string][] = [[1, '#62b2ff'], [4, '#4fd18a'], [7, '#ffd12e'], [10, '#ff9838'], [Infinity, '#ff6a5e']];
export const ZONES: [number, string, string][] = [[.55, '#b4bec8', 'Erholung'], [.75, '#62b2ff', 'Grundlage'], [.9, '#4fd18a', 'Tempo'], [1.05, '#ffd12e', 'Schwelle'], [1.2, '#ff9838', 'VO₂max'], [Infinity, '#ff6a5e', 'Anaerob']];
/** Fünf Herzfrequenzzonen in Schritten von 10 % der maximalen Herzfrequenz */
const HR_ZONES: [number, string, string, string][] = [
  [50, '#b4bec8', 'Erholung', 'Ganz locker, zum Aufwärmen und Auslaufen.'],
  [60, '#62b2ff', 'Grundlage', 'Für lange, ruhige Trainings. Du kannst dich dabei gut unterhalten.'],
  [70, '#4fd18a', 'Tempo', 'Zügig, aber gleichmäßig. Reden geht nur noch in kurzen Sätzen.'],
  [80, '#ffd12e', 'Schwelle', 'Hart. Für Intervalle von einigen Minuten.'],
  [90, '#ff6a5e', 'Maximal', 'Alles geben. Nur für kurze Intervalle.']];
export type HrZone = { n: number; name: string; color: string; use: string; pct: [number, number]; lo: number; hi: number };
/** Grenzen in ganzen Schlägen, ohne Lücke und ohne Überschneidung */
export function hrZones(max: number): HrZone[] {
  const from = HR_ZONES.map(z => Math.round(max * z[0] / 100));
  return HR_ZONES.map(([p, color, name, use], i) => ({ n: i + 1, name, color, use, pct: [p, p + 10], lo: from[i], hi: i < from.length - 1 ? from[i + 1] - 1 : max }));
}
export const gradeColor = (g: number) => GRADE_COLORS.find(s => g <= s[0])![1];
export const zoneColor = (w: number, ftp: number) => ZONES.find(z => w / ftp <= z[0])![1];

/** Tempoänderung aus Leistung: Rollwiderstand, Luft, Hangabtrieb. Liefert neues Tempo in m/s */
export function rideStep(v: number, watts: number, gradePct: number, mass: number, dt: number) {
  const th = Math.atan(gradePct / 100), G = 9.81, crr = .004, cda = .32, rho = 1.2;
  const n = Math.max(1, Math.ceil(dt / .1)), h = dt / n;
  for (let i = 0; i < n; i++) {
    const res = mass * G * (Math.sin(th) + crr * Math.cos(th)) + .5 * rho * cda * v * v;
    const drive = watts * .976 / Math.max(v, 1.2);
    v = Math.max(0, Math.min(25, v + (drive - res) / mass * h));
  }
  return v;
}

/** Normalized Power aus Sekundenwerten */
export function normalized(w: number[]) {
  if (w.length < 30) return avg(w);
  let s = 0, sum4 = 0, n = 0;
  for (let i = 0; i < w.length; i++) { s += w[i]; if (i >= 30) s -= w[i - 30]; if (i >= 29) { sum4 += (s / 30) ** 4; n++; } }
  return (sum4 / n) ** .25;
}
export const avg = (v: number[]) => v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0;
export function bestAvg(w: number[], sec: number) {
  if (w.length < sec) return 0;
  let s = 0, best = 0;
  for (let i = 0; i < w.length; i++) { s += w[i]; if (i >= sec) s -= w[i - sec]; if (i >= sec - 1 && s > best) best = s; }
  return best / sec;
}
export const tss = (sec: number, np: number, ftp: number) => sec * np * np / (ftp * ftp) / 36;
/** Laufen: Energie nach ACSM-Formel. v in m/s, Ergebnis kcal/min */
export function runKcalMin(v: number, gradePct: number, kg: number) {
  if (v <= .1) return 0;
  const m = v * 60, g = Math.max(0, gradePct) / 100, run = v * 3.6 >= 7.5;
  return (run ? .2 * m + .9 * m * g + 3.5 : .1 * m + 1.8 * m * g + 3.5) * kg / 1000 * 5;
}

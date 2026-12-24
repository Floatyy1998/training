export const GRADE_COLORS: [number, string][] = [[1, '#62b2ff'], [4, '#4fd18a'], [7, '#ffd12e'], [10, '#ff9838'], [Infinity, '#ff6a5e']];
export const ZONES: [number, string, string][] = [[.55, '#b4bec8', 'Erholung'], [.75, '#62b2ff', 'Grundlage'], [.9, '#4fd18a', 'Tempo'], [1.05, '#ffd12e', 'Schwelle'], [1.2, '#ff9838', 'VO₂max'], [Infinity, '#ff6a5e', 'Anaerob']];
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

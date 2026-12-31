/** Flach ist ruhiges Stahlblau, danach wird es mit jeder Stufe dunkler und röter */
export const GRADE_COLORS: [number, string][] = [[1, '#8296b5'], [4, '#e0cc98'], [7, '#d2a04f'], [10, '#c8713a'], [Infinity, '#b8403a']];
export const ZONES: [number, string, string][] = [[.55, '#627089', 'Erholung'], [.75, '#8296b5', 'Grundlage'], [.875, '#e0cc98', 'Tempo'], [.945, '#d9b674', 'Sweetspot'], [1.05, '#d2a04f', 'Schwelle'], [1.2, '#c8713a', 'VO₂max'], [Infinity, '#b8403a', 'Anaerob']];
/** Fünf Herzfrequenzzonen in Schritten von 10 % der maximalen Herzfrequenz */
const HR_ZONES: [number, string, string][] = [
  [50, '#8296b5', 'Zum Aufwärmen, Auslaufen und Erholen.'],
  [60, '#e0cc98', 'Lange, ruhige Trainings für die Grundlagenausdauer. Du kannst dich gut unterhalten.'],
  [70, '#d2a04f', 'Zügig und gleichmäßig. Reden geht nur noch in kurzen Sätzen.'],
  [80, '#c8713a', 'Für Intervalle von einigen Minuten.'],
  [90, '#b8403a', 'Nur für kurze Intervalle.']];
export type HrZone = { n: number; color: string; use: string; pct: [number, number]; lo: number; hi: number };
/** Grenzen in ganzen Schlägen, ohne Lücke und ohne Überschneidung */
export function hrZones(max: number): HrZone[] {
  const from = HR_ZONES.map(z => Math.round(max * z[0] / 100));
  return HR_ZONES.map(([p, color, use], i) => ({ n: i + 1, color, use, pct: [p, p + 10], lo: from[i], hi: i < from.length - 1 ? from[i + 1] - 1 : max }));
}
/** Nummer der Zone, 0 unterhalb der ersten */
export const zoneAt = (hr: number, max: number) => hrZones(max).filter(z => hr >= z.lo).length;
/** Sekunden je Zone, vorn die Zeit unterhalb der ersten. Ohne Puls zählt die Zeit nicht */
export function zoneTimes(t: number[], hr: number[], dur: number, max: number) {
  const s = [0, 0, 0, 0, 0, 0], from = hrZones(max).map(z => z.lo);
  hr.forEach((h, i) => { if (h > 0 && i < t.length) s[from.filter(l => h >= l).length] += Math.max(0, (t[i + 1] ?? dur) - t[i]); }); return s;
}
/** Sekunden in jeder der sieben Leistungszonen, geglättet über 30 Sekunden wie bei der gewichteten Leistung. Ohne Treten zählt die Zeit nicht */
export function powerZones(w: number[], ftp: number) {
  const s = ZONES.map(() => 0); let sum = 0;
  w.forEach((x, i) => { sum += x; if (i >= 30) sum -= w[i - 30]; if (x > 0) s[ZONES.findIndex(z => sum / Math.min(i + 1, 30) / ftp <= z[0])]++; }); return s;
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
/** Kurze Lücken im Puls schließen. Apps, die den Puls der Uhr senden, melden ihn nur alle paar Sekunden, dazwischen stand früher 0. Eine Lücke von höchstens max Werten zwischen zwei Messungen bekommt den Wert davor; längere Lücken (Gurt ab) und der Rand bleiben 0 */
export function fillHr(h: number[], max: number): number[] {
  const out = h.slice(); let last = -1;
  for (let i = 0; i < out.length; i++) if (out[i] > 0) { if (last >= 0 && i - last - 1 <= max) for (let k = last + 1; k < i; k++) out[k] = out[last]; last = i; }
  return out;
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

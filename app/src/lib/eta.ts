import { interp, type Track } from './geo.ts';
import { rideStep } from './metrics.ts';
/** Restliche Strecke in Stücken von mindestens 25 m: fn bekommt Länge in m und Steigung in % */
function rest(t: Track, from: number, fn: (dx: number, g: number) => number) {
  const L = t.d[t.d.length - 1], step = Math.max(25, (L - from) / 3000); let sum = 0;
  for (let x = Math.max(0, from); x < L - .01; x += step) { const dx = Math.min(step, L - x); sum += fn(dx, interp(t.d, t.g, x + dx / 2)); }
  return sum;
}
/** Sekunden bis ins Ziel zu Fuß. speed: Tempo in m/s bei einer Steigung */
export const runTime = (t: Track, from: number, speed: (g: number) => number) => rest(t, from, (dx, g) => dx / Math.max(.2, speed(g)));
/** Sekunden bis ins Ziel auf dem Rad, wenn die Leistung so bleibt */
export function rideTime(t: Track, from: number, v: number, watts: number, mass: number) {
  return rest(t, from, (dx, g) => {
    let left = dx, s = 0;
    // Bis auf 1 cm genau, mit fester Obergrenze: sonst wird der Rest am Berg endlos geteilt
    for (let i = 0; i < 400 && left > .01; i++) {
      const dt = Math.min(1, left / Math.max(v, .5)), n = rideStep(v, watts, g, mass, dt), m = Math.min(left, Math.max(.3, (v + n) / 2) * dt);
      s += dt; left -= m; v = n;
    }
    return s;
  });
}

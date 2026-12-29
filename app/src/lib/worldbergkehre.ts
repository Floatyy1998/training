// 3D-Welt, enge Kehren: Zwei Äste derselben Straße liegen dort dicht nebeneinander und verschieden hoch. Boden und Straßenflächen, die zum oberen Ast gehören, ragten bis zu zwei Meter durch die Fahrbahn des unteren.
// Hier wird jeder Punkt eines Netzes, der eine Fahrbahn der Strecke berührt, höchstens so hoch gelassen wie der tiefste Ast, der ihn berührt.
import type { Punkte } from './worldberg.ts';

const ZELLE = 12;
export type Decke = (x: number, z: number, dazu: number, unter?: boolean) => number;
/** Höchste erlaubte Höhe an einer Stelle, Infinity wo keine Fahrbahn der Strecke liegt. dazu: so viele Meter neben der Fahrbahn zählen mit. unter: für Boden, den man unter der Fahrbahn nicht sieht, zählt dort jeder Punkt des Wegs, nicht nur der nächste */
export function astDecke(P: Punkte, halb: (i: number) => number, x0: number, x1: number, z0: number, z1: number): Decke {
  const F = new Map<number, number[]>(), key = (a: number, b: number) => a * 65536 + b; for (let i = 0; i + 1 < P.n; i++) { const x = P.x[i], z = P.z[i]; if (x < x0 - 20 || x > x1 + 20 || z < z0 - 20 || z > z1 + 20) continue; const k = key(Math.floor(x / ZELLE), Math.floor(z / ZELLE)), l = F.get(k); if (l) l.push(i); else F.set(k, [i]); }
  const nr: number[] = [];
  return (x, z, dazu, unter = false) => {
    const a = Math.floor(x / ZELLE), b = Math.floor(z / ZELLE); nr.length = 0; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) { const l = F.get(key(a + u, b + v)); if (l) nr.push(...l); } if (!nr.length) return Infinity; nr.sort((p, q) => p - q);
    // Je Ast zählt nur sein nächster Punkt: die Straße steigt, ein Stück weiter vorn liegt sie von selbst tiefer
    let decke = Infinity, vi = -9, vd = Infinity, vy = 0, vh = 0, faellt = true; const nimm = () => { if (faellt && vd < vh + dazu) decke = Math.min(decke, vy); };
    for (const i of nr) { const ex = P.x[i + 1] - P.x[i], ez = P.z[i + 1] - P.z[i], t = Math.max(0, Math.min(1, ((x - P.x[i]) * ex + (z - P.z[i]) * ez) / (ex * ex + ez * ez || 1))), d = Math.hypot(x - P.x[i] - ex * t, z - P.z[i] - ez * t), neu = i !== vi + 1;
      if (neu) { nimm(); faellt = true; } else if (d > vd) { nimm(); faellt = false; } else if (d < vd) faellt = true; vi = i; vd = d; vy = P.y[i] + (P.y[i + 1] - P.y[i]) * t; vh = halb(i); if (unter && d < vh) decke = Math.min(decke, vy); }
    nimm(); return decke; };
}
/** Senkt die Punkte eines Netzes. ueber: so viel darf es über der Fahrbahn liegen. Was mehr als `bis` darüber liegt, ist eine Brücke oder ein Berg über einem Tunnel und bleibt */
export function senke(pos: Float32Array, decke: Decke, dazu: number, ueber: number, bis = 3, unter = false): number {
  let n = 0; for (let i = 0; i < pos.length; i += 3) { const d = decke(pos[i], pos[i + 2], dazu, unter) + ueber; if (pos[i + 1] > d && pos[i + 1] < d + bis) { pos[i + 1] = d; n++; } } return n;
}
/** Höhen des Wegs für den Boden: im Scheitel enger Kehren 20 cm tiefer, das Raster von 1,5 m ist dort gröber als die Wendel der Fahrbahn */ const TIEF = new WeakMap<object, Float32Array>();
type Raster = { ox: number; oz: number; m: number; w: number; h: number; y: Float32Array; pos: Float32Array };
/** Alles, was in einer Kachel über die Fahrbahn einer Kehre ragen kann: Straßenflächen und Böschungen des Netzes und der geformte Boden am Weg */
export function kehrenFrei(P: Punkte, half: ArrayLike<number>, g: { x0: number; x1: number; z0: number; z1: number }, net: { sheets: { pos: Float32Array }[]; bank?: { pos: Float32Array } | null } | null, W: Raster | null): void {
  let tief = TIEF.get(half); if (!tief) { const q = astPlatz(P, half); TIEF.set(half, tief = Float32Array.from({ length: P.n }, (_, i) => P.y[i] - (q[i * 2] === 0 || q[i * 2 + 1] === 0 ? .2 : 0))); }
  const decke = astDecke(P, i => half[i], g.x0, g.x1, g.z0, g.z1), boden = astDecke({ ...P, n: P.n, step: P.step, x: P.x, z: P.z, y: tief }, i => half[i], g.x0, g.x1, g.z0, g.z1); if (net) { for (const s of net.sheets) senke(s.pos, decke, .6, .1); if (net.bank) senke(net.bank.pos, boden, 2, -.08, 6, true); }
  if (W) { senke(W.pos, boden, 2.7, -.08, 6, true); for (let b = 0; b < W.h; b++) for (let a = 0; a < W.w; a++) { const k = b * W.w + a, y = W.y[k]; if (y !== y) continue; const d = boden(W.ox + a * W.m, W.oz + b * W.m, 2.7, true) - .08; if (y > d && y < d + 6) W.y[k] = d; } }
}
/** Platz für den Randstreifen je Punkt und Seite (links, rechts), bis die Fahrbahn des anderen Asts beginnt. 99, wo keiner in der Nähe läuft. Ohne diese Grenze lag der Streifen des einen Asts als helle Zacken auf der Straße des anderen */
export function astPlatz(P: Punkte, half: ArrayLike<number>, /** nimmt je Punkt und Seite die Höhe des nächsten anderen Asts auf */ hoehe?: Float32Array): Float32Array {
  const out = new Float32Array(P.n * 2).fill(99), F = new Map<string, number[]>(), Z = 20; for (let i = 0; i < P.n; i++) { const k = Math.floor(P.x[i] / Z) + ',' + Math.floor(P.z[i] / Z), l = F.get(k); if (l) l.push(i); else F.set(k, [i]); }
  for (let i = 0; i < P.n; i++) { const a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 1), hx = P.x[b] - P.x[a], hz = P.z[b] - P.z[a], u = Math.floor(P.x[i] / Z), v = Math.floor(P.z[i] / Z); for (let p = -1; p <= 1; p++) for (let q = -1; q <= 1; q++) for (const j of F.get((u + p) + ',' + (v + q)) ?? []) {
    if (Math.abs(j - i) * P.step < 9) continue; const dx = P.x[j] - P.x[i], dz = P.z[j] - P.z[i], d = Math.hypot(dx, dz); if (d > 18) continue; const quer = (hx * dz - hz * dx) / (Math.hypot(hx, hz) || 1); /* Was vor oder hinter einem liegt, ist dieselbe Straße */ if (Math.abs(quer) < d * .7) continue; const s = quer > 0 ? 1 : 0, w = Math.max(0, d - half[i] - half[j] - .3); if (w <= out[i * 2 + s]) { if (hoehe) hoehe[i * 2 + s] = w < out[i * 2 + s] ? P.y[j] : Math.min(hoehe[i * 2 + s], P.y[j]); out[i * 2 + s] = w; } }
    // Innen im Scheitel ist kein Platz für einen Streifen: alle Querschnitte liefen dort durch denselben Punkt
    const e = Math.max(0, i - 3), f = Math.min(P.n - 1, i + 3), ax = P.x[i] - P.x[e], az = P.z[i] - P.z[e], cx = P.x[f] - P.x[i], cz = P.z[f] - P.z[i], w = Math.atan2(ax * cz - az * cx, ax * cx + az * cz); if (Math.abs(w) > .1 && (f - e) / 2 * P.step / Math.abs(w) < half[i] + 5) out[i * 2 + (w > 0 ? 1 : 0)] = 0; }
  // Zwei Punkte davor und danach laufen die Querschnitte noch auf dieselbe Mitte zu
  const null0 = out.slice(); for (let k = 0; k < out.length; k++) if (null0[k] === 0) for (const v of [-4, -2, 2, 4]) if (k + v >= 0 && k + v < out.length) out[k + v] = 0;
  return out; }

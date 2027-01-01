// Strandpromenade: Ein Fußweg ohne Angabe zum Belag, der am Sand einer Stadt entlangläuft (Haeundae, Bondi), ist breit und gepflastert, kein Kiesweg in einer Wiese.
// Reine Rechnung im Faden der Kacheln, geprüft in tests/welt/strand.test.ts
import type { Way } from './worldroads.ts';

type Ringe = number[][];
/** Abstand eines Punkts zu den Rändern der Sandflächen in Metern, 0 mitten im Sand, höchstens grenze */
export function zumSand(sand: Ringe[], x: number, z: number, grenze: number): number {
  let d2 = grenze * grenze, drin = false;
  for (const ringe of sand) { let in1 = false; for (const r of ringe) for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) {
    const ax = r[j], az = r[j + 1], bx = r[i], bz = r[i + 1]; if (bz > z !== az > z && x < (ax - bx) * (z - bz) / (az - bz) + bx) in1 = !in1;
    if (Math.min(ax, bx) - x > grenze || x - Math.max(ax, bx) > grenze || Math.min(az, bz) - z > grenze || z - Math.max(az, bz) > grenze) continue;
    const ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); d2 = Math.min(d2, (ax + ex * t - x) ** 2 + (az + ez * t - z) ** 2); }
    if (in1) drin = true; }
  return drin ? 0 : Math.sqrt(d2);
}
/** Kennzeichnet die Promenaden unter den Wegen (strand). sand: Sandflächen der Karte in Metern, je Fläche ihre Ringe. ort: Liegt an dieser Stelle eine Stadt? Rückgabe: wie viele */
export function strandwege(ways: Way[], sand: Ringe[], ort: (x: number, z: number) => boolean): number {
  if (!sand.length) return 0; const NAH = 40, WEIT = 200; let n = 0;
  /** Straßen im Ort, alle 60 m ein Punkt */ const stadt: number[] = []; for (const w of ways) { if (!/^(primary|secondary|tertiary|minor)$/.test(w.cls) || w.area) continue; const p = w.pts; let rest = 0; for (let i = 2; i < p.length; i += 2) { const l = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); for (let s = rest; s < l; s += 60) { const x = p[i - 2] + (p[i] - p[i - 2]) * s / l, z = p[i - 1] + (p[i + 1] - p[i - 1]) * s / l; if (w.town || w.reihe || ort(x, z)) stadt.push(x, z); } rest = (rest - l) % 60; if (rest < 0) rest += 60; } }
  if (!stadt.length) return 0;
  for (const w of ways) { if (w.cls !== 'path' || w.area || w.bridge || w.unpaved || w.paved && !w.beside || /^(steps|cycleway|bridleway|pedestrian)$/.test(w.sub)) continue; const p = w.pts; let da = 0, am = 0, imSand = 0, lang = 0;
    for (let i = 2; i < p.length; i += 2) { const l = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]), k = Math.max(1, Math.ceil(l / 15)); lang += l; for (let e = 0; e < k; e++) { const t = (e + .5) / k, d = zumSand(sand, p[i - 2] + (p[i] - p[i - 2]) * t, p[i - 1] + (p[i + 1] - p[i - 1]) * t, NAH); da += l / k; if (d < NAH) am += l / k; if (!d) imSand += l / k; } }
    /* Quer über den Strand zum Wasser führt ein Trampelpfad oder Holzsteg, keine Promenade */ if (lang < 12 || am < da * .6 || imSand > da * .4) continue;
    const m = (p.length >> 2) * 2, x = p[m], z = p[m + 1]; let nah = false; for (let i = 0; i < stadt.length && !nah; i += 2) nah = Math.hypot(stadt[i] - x, stadt[i + 1] - z) < WEIT; if (!nah) continue; w.strand = true; n++; }
  return n;
}

// Fenster, Türen und Gesimse brauchen nur aus der Nähe jede Fase: Jedes Teil bekommt zwei vereinfachte Fassungen, die dieselben Eckpunkte benutzen. Alle drei Listen liegen hintereinander in einem Index, eine Zelle schaltet nur den Ausschnitt um
import type { MeshoptSimplifier } from 'three/examples/jsm/libs/meshopt_simplifier.module.js';

/** Ab welchem Abstand (Meter) die Fassung gilt und wie weit sie höchstens von der vollen abweicht (Meter). Bei 40 m ist ein Bildpunkt rund 3,5 cm groß, bei 70 m rund 6 cm */
export const NAHSTUFEN = [{ ab: 0, fehler: 0 }, { ab: 40, fehler: .035 }, { ab: 70, fehler: .08 }] as const;
export type Teilnetz = { pos: Float32Array; norm: ArrayLike<number>; uv: ArrayLike<number>; /** drei Zahlen je Ecke */ col: ArrayLike<number> | null; idx: Uint16Array | Uint32Array };
/** Index mit allen Fassungen hintereinander und je Fassung Anfang und Länge */
export type Stufen = { idx: Uint16Array | Uint32Array; teile: { ab: number; n: number }[] };

/** Fläche mal Richtung eines Dreiecks nach seinem Umlauf; danach richtet sich auch die Grafikkarte, nicht nach den gespeicherten Normalen */
const richtung = (p: Float32Array, a: number, b: number, c: number) => { const [A, B, C] = [a * 3, b * 3, c * 3], ux = p[B] - p[A], uy = p[B + 1] - p[A + 1], uz = p[B + 2] - p[A + 2], vx = p[C] - p[A], vy = p[C + 1] - p[A + 1], vz = p[C + 2] - p[A + 2]; return [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx]; };
/** So viel sieht man von vorn, von den Seiten, von oben und von unten (doppelte Fläche in m²) */
const ansicht = (p: Float32Array, l: ArrayLike<number>) => { let v = 0, s = 0, o = 0, u = 0; for (let t = 0; t < l.length; t += 3) { const [x, y, z] = richtung(p, l[t], l[t + 1], l[t + 2]); v += Math.max(0, z); s += Math.abs(x); o += Math.max(0, y); u += Math.max(0, -y); } return [v, s, o, u]; };
/** Ohne senkrechte Stäbe (Griffe, Sprossen, Stangen), die höchstens f breit und 2 f tief sind: dort schmaler als ein Bildpunkt. Zusammen hängt, was Ecken an derselben Stelle hat */
const ohneStaebe = (p: Float32Array, V: Uint32Array, f: number) => { const ort = new Map<string, number>(), mutter: number[] = [], finde = (a: number) => { while (mutter[a] !== a) a = mutter[a] = mutter[mutter[a]]; return a; }, ecke = Array.from(V, v => { const k = `${Math.round(p[v * 3] * 1000)},${Math.round(p[v * 3 + 1] * 1000)},${Math.round(p[v * 3 + 2] * 1000)}`; let o = ort.get(k); if (o === undefined) { ort.set(k, o = mutter.length); mutter.push(o); } return o; });
  for (let t = 0; t < V.length; t += 3) for (const e of [1, 2]) mutter[finde(ecke[t + e])] = finde(ecke[t]);
  const k = new Map<number, number[]>(); V.forEach((v, i) => { const w = finde(ecke[i]), x = p[v * 3], z = p[v * 3 + 2], b = k.get(w); if (!b) k.set(w, [x, x, z, z]); else { b[0] = Math.min(b[0], x); b[1] = Math.max(b[1], x); b[2] = Math.min(b[2], z); b[3] = Math.max(b[3], z); } });
  return V.filter((_, i) => { const [x0, x1, z0, z1] = k.get(finde(ecke[i]))!; return x1 - x0 > f || z1 - z0 > 2 * f; }); };
/** Fasst Kanten zusammen, solange das Teil dabei höchstens um das erlaubte Maß wandert. Farbe und Bildausschnitt zählen mit, damit nichts über das Fensterbild rutscht; was der Wand zugekehrt ist, fällt weg.
 *  Aus vielen dünnen Stücken gebaute Teile (Geländer, gestreifte Markisen) verlören so ihre Fläche: Sie werden vorsichtiger vereinfacht oder bleiben, wie sie sind */
export function vereinfache(M: typeof MeshoptSimplifier, g: Teilnetz): Stufen {
  const n = g.pos.length / 3, a = new Float32Array(n * 8); for (let v = 0; v < n; v++) { for (let e = 0; e < 3; e++) { a[v * 8 + e] = g.norm[v * 3 + e]; a[v * 8 + 5 + e] = g.col ? g.col[v * 3 + e] : 1; } a[v * 8 + 3] = g.uv[v * 2]; a[v * 8 + 4] = g.uv[v * 2 + 1]; }
  const l: number[] = Array.from(g.idx), teile = [{ ab: 0, n: l.length }], vorn: number[] = []; for (let t = 0; t < g.idx.length; t += 3) { const r = richtung(g.pos, g.idx[t], g.idx[t + 1], g.idx[t + 2]), L = Math.hypot(...r); if (L > 0 && r[2] > -.7 * L) vorn.push(g.idx[t], g.idx[t + 1], g.idx[t + 2]); }
  const V = Uint32Array.from(vorn), A = ansicht(g.pos, V), S = A[0] + A[1] + A[2] + A[3], gut = (z: Uint32Array, vorher: number) => { if (z.length < 6 || z.length >= vorher * .92) return false; const B = ansicht(g.pos, z); return [.92, .75, .75, .7].every((k, i) => B[i] >= A[i] * k - (i ? S * .03 : 0)); };
  for (const s of NAHSTUFEN.slice(1)) { const vor = teile[teile.length - 1]; let nimm = vor; const W = ohneStaebe(g.pos, V, s.fehler); for (const [f, stutzen, Q] of [[s.fehler, true, W], [s.fehler, false, W], [s.fehler, true, V], [s.fehler, false, V], [s.fehler / 2, true, V], [s.fehler / 2, false, V], [.012, false, V]] as const) { const [z] = M.simplifyWithAttributes(Q, g.pos, 3, a, 8, [.02, .02, .02, .3, .3, .03, .03, .03], null, 0, f, stutzen ? ['ErrorAbsolute', 'Prune', 'Permissive'] : ['ErrorAbsolute', 'Permissive']); if (gut(z, vor.n)) { nimm = { ab: l.length, n: z.length }; for (const i of z) l.push(i); break; } } teile.push(nimm); }
  return { idx: n > 65535 ? Uint32Array.from(l) : Uint16Array.from(l), teile };
}
/** Fassung für einen Abstand; war: die bisherige, sie bleibt bis 3 m über die Grenze stehen, damit nichts hin und her springt */
export const nahstufe = (d: number, war = 0): number => { let s = 0; NAHSTUFEN.forEach((q, i) => { if (i && d > q.ab + (war >= i ? -3 : 0)) s = i; }); return s; };

// Leben 9: Worauf ein Fahrzeug steht. Neben der Strecke sind Straßen gebaute Flächen, weiter weg nur ins Bodenbild gemalt: Dort zeichnet die Grafik das Gelände aus Dreiecken,
// die Höhenabfrage der Kachel rechnet aber mit gewölbten Vierecken. Auf unruhigem Boden hingen Räder deshalb bis 33 cm in der Luft oder steckten im Boden.
import { hang, hangHoehe, type Hang } from './worldhang.ts';

type Netzteil = { kind: number; pos: Float32Array; idx: Uint32Array };
type Kachel = { x0: number; z0: number; x1: number; z1: number; n: number; belag: Hang | null };
export type Fahrgrund = { /** Höhe des gezeichneten Bodens */ hoch(x: number, z: number): number; /** false: Hier ist nicht sicher, wo der gezeichnete Boden liegt. Da fährt und parkt nichts */ sicher(x: number, z: number): boolean };
/** Die zuletzt gebauten Straßennetze, das neueste vorn */ const LETZTE: Kachel[] = [];

/** worldroads.ts meldet hier jedes fertige Netz samt dem Raster des Geländes. Das Verzeichnis entsteht sofort: Das Leben rechnet oft erst, wenn die Flächen schon an die Seite übergeben und hier leer sind. Dann galt keine Fahrbahn als gebaut, und die Wagen sanken bis 15 cm ein */
const belagAus = (netz: Netzteil[]) => { const l = netz.filter(s => s.kind < 3), pos = new Float32Array(l.reduce((s, q) => s + q.pos.length, 0)), idx = new Uint32Array(l.reduce((s, q) => s + q.idx.length, 0)); let a = 0, b = 0; for (const s of l) { const o = a / 3; pos.set(s.pos, a); a += s.pos.length; for (let i = 0; i < s.idx.length; i++) idx[b++] = s.idx[i] + o; } return hang(pos, idx); };
export function merkeGrund(T: { n: number; pos: ArrayLike<number> }, netz: Netzteil[]) { const n = T.n, e = ((n + 1) ** 2 - 1) * 3; LETZTE.unshift({ x0: T.pos[0], z0: T.pos[2], x1: T.pos[e], z1: T.pos[e + 2], n, belag: belagAus(netz) }); LETZTE.length = Math.min(LETZTE.length, 4); }

export function fahrgrund(rand: readonly [number, number, number, number], hoch: (x: number, z: number) => number, deck?: (x: number, z: number) => number): Fahrgrund {
  const K = LETZTE.find(k => Math.abs(k.x0 - rand[0]) < .05 && Math.abs(k.z0 - rand[1]) < .05 && Math.abs(k.x1 - rand[2]) < .05 && Math.abs(k.z1 - rand[3]) < .05); if (!K) return { hoch, sicher: () => true };
  const { n, x0, z0, belag } = K, dx = (K.x1 - x0) / n, dz = (K.z1 - z0) / n, da = (x: number, z: number) => !!belag && !Number.isNaN(hangHoehe(belag, x, z)), ecke = new Map<number, number>();
  /** Höhe einer Ecke des Geländes, NaN unter einer gebauten Fläche: dort ist sie nicht zu erfahren */ const an = (i: number, j: number) => { const k = j * (n + 1) + i; let h = ecke.get(k); if (h === undefined) { const x = x0 + i * dx, z = z0 + j * dz; ecke.set(k, h = da(x, z) ? NaN : hoch(x, z)); } return h; };
  const gelaende = (x: number, z: number) => { const u = (x - x0) / dx, v = (z - z0) / dz, i = Math.max(0, Math.min(n - 1, Math.floor(u))), j = Math.max(0, Math.min(n - 1, Math.floor(v))), s = u - i, t = v - j, b = an(i + 1, j), c = an(i, j + 1); if (s + t <= 1) { const a = an(i, j); return a + (b - a) * s + (c - a) * t; } const d = an(i + 1, j + 1); return d + (c - d) * (1 - s) + (b - d) * (1 - t); };
  const gebaut = (x: number, z: number) => da(x, z) || !!deck && Number.isFinite(deck(x, z));
  return { hoch: (x, z) => { const h = hoch(x, z); if (gebaut(x, z)) return h; const g = gelaende(x, z); return Math.abs(g - h) < .5 ? g : h; }, sicher: (x, z) => gebaut(x, z) || Math.abs(gelaende(x, z) - hoch(x, z)) < .5 };
}

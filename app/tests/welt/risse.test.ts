// Der Wegboden (worldfels.ts) muss das Loch decken, das world.worker.ts für ihn ins Gelände schneidet: sonst sieht man dort den Himmel.
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { lochWeite, wegboden, wegbodenAn, WEGRAND } from '../../src/welt/worldfels.ts';

/** Weg mit Kehren am Hang, 3 m je Punkt */
const weg = (n: number, kruemmung: (i: number) => number) => { const x = new Float32Array(n), y = new Float32Array(n), z = new Float32Array(n); let w = 0; for (let i = 1; i < n; i++) { w += kruemmung(i); x[i] = x[i - 1] + Math.cos(w) * 3; z[i] = z[i - 1] + Math.sin(w) * 3; y[i] = y[i - 1] + .15; } return { n, step: 3, total: n * 3, x, y, z } as never as Parameters<typeof wegboden>[0]['P']; };
const K = { x0: -400, x1: 400, z0: -400, z1: 400 }, land = (x: number, z: number) => .5 * z + .1 * x;
/** Punkte im Loch (Kreise und Bänder mit rand + 1 m) ohne Boden */
const offen = (P: ReturnType<typeof weg>, rand: Float32Array, gut: (i: number) => boolean, da: (x: number, z: number) => number) => { let n = 0, alle = 0; for (let i = 0; i < P.n; i++) { /* Ein einzelner Punkt schneidet kein Loch */ if (!i || !gut(i) || !gut(i - 1)) continue; const r = Math.max(rand[i], rand[i - 1]) + 1; for (const t of [0, .5, 1]) { const x0 = P.x[i - 1] + (P.x[i] - P.x[i - 1]) * t, z0 = P.z[i - 1] + (P.z[i] - P.z[i - 1]) * t; for (let w = 0; w < 40; w++) for (const q of [.3, .7, 1]) { const x = x0 + Math.cos(w * .157) * r * q, z = z0 + Math.sin(w * .157) * r * q; alle++; const y = da(x, z); if (y !== y) n++; } } } return [n, alle]; };
const FAELLE: [string, ReturnType<typeof weg>, (i: number) => number, (i: number) => boolean][] = [
  ['gerade, gleich breit', weg(80, () => 0), () => WEGRAND, () => true],
  ['breit neben schmal', weg(80, i => .03 * Math.sin(i / 9)), i => i > 30 && i < 45 ? 20 : WEGRAND, () => true],
  ['Kehren', weg(120, i => i % 40 > 30 ? .32 * (Math.floor(i / 40) % 2 ? -1 : 1) : 0), i => WEGRAND + 5 * (1 + Math.sin(i / 6)), () => true],
  ['Lücken und einzelne Punkte', weg(90, i => .02), i => i > 50 ? 16 : WEGRAND, i => i % 17 > 3 || i % 17 === 1],
];
for (const [name, P, rand, gut] of FAELLE) test('Wegboden deckt das ganze Loch: ' + name, () => {
  const R = Float32Array.from({ length: P.n }, (_, i) => rand(i)), bis = lochWeite(P, R, gut), o = { P, gut, halb: () => 2, land, rand: (i: number) => R[i], bis: (i: number) => bis[i] };
  const B = wegboden({ ...o, ...K })!; assert.ok(B); const [n, alle] = offen(P, R, gut, (x, z) => wegbodenAn(B, x, z)); assert.equal(n, 0, `${n} von ${alle} Stellen im Loch ohne Boden`);
  // Über eine Kachelgrenze: beide Hälften benutzen dasselbe Raster und lassen zusammen nichts frei
  const m = P.x[P.n >> 1] + .37, l = wegboden({ ...o, ...K, x1: m }), r = wegboden({ ...o, ...K, x0: m }); assert.ok(l && r);
  const liegt = (b: NonNullable<typeof l>, x: number, z: number) => { for (let i = 0; i < b.idx.length; i += 3) { const [p, q, s] = [b.idx[i], b.idx[i + 1], b.idx[i + 2]].map(k => [b.pos[k * 3], b.pos[k * 3 + 2]]), f = (a: number[], c: number[]) => (c[0] - a[0]) * (z - a[1]) - (c[1] - a[1]) * (x - a[0]), u = f(p, q), v = f(q, s), w = f(s, p); if (u >= -1e-4 && v >= -1e-4 && w >= -1e-4 || u <= 1e-4 && v <= 1e-4 && w <= 1e-4) return true; } return false; };
  const i = P.n >> 1; if (gut(i)) for (let q = -R[i]; q <= R[i]; q += 1.1) for (const d of [-.7, -.2, .2, .7]) { const x = m + d, z = P.z[i] + q; if (Math.hypot(x - P.x[i], q) > R[i]) continue; assert.ok(liegt(l!, x, z) || liegt(r!, x, z), `Lücke an der Kachelgrenze bei ${d} / ${q.toFixed(1)}`); }
});

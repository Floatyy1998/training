// Horizont (worldweite.ts): Gezeichnet wird nur der Bogen im Bild, und in diesem Bogen fehlt kein Dreieck
import assert from 'node:assert/strict'; import { test } from 'node:test';
import { bogen, bogenweise } from '../../src/welt/worldweite.ts';
const W = 60, pos: number[] = [], idx: number[] = []; for (const r of [5000, 20000]) for (let a = 0; a < W; a++) pos.push(100 + Math.sin(a / W * 2 * Math.PI) * r, 0, -50 + Math.cos(a / W * 2 * Math.PI) * r); for (let a = 0; a < W; a++) { const b = (a + 1) % W; idx.push(a, b, a + W, b, b + W, a + W); }
const B = bogenweise(pos, idx, 100, -50, 12), schluessel = (l: ArrayLike<number>, ab: number, n: number) => { const s: string[] = []; for (let i = ab; i < ab + n; i += 3) s.push([l[i], l[i + 1], l[i + 2]].join()); return s.sort(); };
test('Sortiert nach Himmelsrichtung liegen dieselben Dreiecke zweimal in der Liste', () => { assert.equal(B.idx.length, idx.length * 2); assert.deepEqual(schluessel(B.idx, 0, idx.length), schluessel(idx, 0, idx.length)); assert.deepEqual(schluessel(B.idx, idx.length, idx.length), schluessel(idx, 0, idx.length)); assert.ok(B.boxen.every(b => !b.isEmpty())); });
test('Der Bogen enthält jede sichtbare Richtung genau einmal, auch über die Naht', () => {
  for (let von = 0; von < 12; von++) for (let n = 0; n <= 12; n++) { const da = Array.from({ length: 12 }, (_, i) => (i - von + 12) % 12 < n), [a, m] = bogen(da, B.ab), hat = schluessel(B.idx, a, m), soll = da.flatMap((q, i) => q ? schluessel(B.idx, B.ab[i], B.ab[i + 1] - B.ab[i]) : []).sort(); assert.deepEqual(hat, soll, `${von} ${n}`); }
  const luecke = Array.from({ length: 12 }, (_, i) => i === 0 || i === 2 || i === 11), [a, m] = bogen(luecke, B.ab); assert.equal(m, [11, 0, 1, 2].reduce((s, i) => s + B.ab[i + 1] - B.ab[i], 0)); assert.equal(a, B.ab[11]);
});

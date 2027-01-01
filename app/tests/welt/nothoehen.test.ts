import test from 'node:test'; import assert from 'node:assert/strict'; import { nothoehen } from '../../src/welt/nothoehen.ts';
test('Der Boden folgt der Höhe der Strecke und bleibt dazwischen in ihrem Bereich', () => {
  const n = 200, px = Array.from({ length: n }, (_, i) => i * 1.28), py = px.map(() => 128), h = px.map(x => 3400 + x / 2), H = nothoehen(px, py, h); let lo = 1e9, hi = -1e9; for (const v of H) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  assert.ok(lo >= 3399 && hi <= 3530, `${lo} ${hi}`); for (const x of [20, 128, 230]) assert.ok(Math.abs(H[128 * 256 + x] - (3400 + x / 2)) < 6, `${x}: ${H[128 * 256 + x]}`);
});
test('Strecke liegt weit neben der Kachel: trotzdem ihre Höhe, nie 0', () => { const H = nothoehen([900, 1000], [900, 1000], [2500, 2510]); assert.ok(H.every(v => v > 2499 && v < 2511)); });

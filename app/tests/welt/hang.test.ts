import assert from 'node:assert/strict'; import { test } from 'node:test'; import { hang, hangHoehe } from '../../src/welt/worldhang.ts';

test('Böschung: Höhe und Neigung zwischen Straßenrand und Gelände', () => {
  // 10 m lang, fällt auf 6 m Breite um 3 m
  const pos = [0, 3, 0, 10, 3, 0, 10, 0, 6, 0, 0, 6], H = hang(pos, [0, 1, 2, 0, 2, 3])!, n = [0, 0, 0];
  assert.ok(Math.abs(hangHoehe(H, 5, 3, n) - 1.5) < 1e-5); assert.ok(Math.abs(n[1] - 2 / Math.sqrt(5)) < 1e-5); assert.ok(n[2] > 0);
  assert.ok(Math.abs(hangHoehe(H, 9.9, .1) - 2.95) < 1e-4); assert.ok(Number.isNaN(hangHoehe(H, 5, 7))); assert.ok(Number.isNaN(hangHoehe(H, -30, 2)));
});
test('Böschung: übereinander gilt die obere, ohne Dreiecke gibt es keine', () => {
  const pos = [0, 1, 0, 8, 1, 0, 0, 1, 8, 0, 2, 0, 8, 2, 0, 0, 2, 8]; assert.ok(Math.abs(hangHoehe(hang(pos, [0, 1, 2, 3, 4, 5])!, 1, 1) - 2) < 1e-6); assert.equal(hang([], []), null);
});

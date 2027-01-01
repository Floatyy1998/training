import test from 'node:test'; import assert from 'node:assert/strict'; import { spitzen, stutze } from '../../src/welt/worldspitzen.ts';
const feld = (h: (x: number, y: number) => number) => Float32Array.from({ length: 65536 }, (_, i) => h(i % 256, i >> 8));
test('Eine Nadel in der Ebene wird gefunden und verschwindet', () => {
  const d = feld((x, y) => 20 + x * .02 + (x === 100 && y === 80 ? 440 : Math.hypot(x - 100, y - 80) < 1.6 ? 150 : 0)), l = spitzen(d, 132); assert.deepEqual(l.map(q => [q.x, q.y]), [[100, 80]]); stutze(d, l[0], 132);
  assert.equal(spitzen(d, 132).length, 0); assert.ok(Math.abs(d[80 * 256 + 100] - 22) < 1, String(d[80 * 256 + 100])); assert.ok(Math.abs(d[80 * 256 + 101] - 22) < 1);
});
test('Breite Berge und Gipfel im Gebirge bleiben', () => {
  assert.equal(spitzen(feld((x, y) => 900 * Math.exp(-((x - 120) ** 2 + (y - 120) ** 2) / 90)), 132).length, 0);
  assert.equal(spitzen(feld((x, y) => 600 * Math.abs(Math.sin(x * .21)) + 500 * Math.abs(Math.cos(y * .17 + x * .05))), 80).length, 0);
});

// Stadtufer an breiten Flüssen (worldufer.ts): wo ein Kai steht, wie hoch er liegt, wie viele Flächen die Mauer braucht
import assert from 'node:assert/strict'; import { test } from 'node:test'; import { aufKai, KANTE, kaifeld, kaihoehe, kaimauer, kaistein, uferLinie } from '../src/lib/worldufer.ts';

const G = 103, zelle = 12, xs = Float64Array.from({ length: G }, (_, i) => i * zelle), zs = xs, innen = (i: number) => { const a = i % G, b = Math.floor(i / G); return a > 0 && b > 0 && a < G - 1 && b < G - 1; };
/** Fluss von Rand zu Rand, 120 m breit (Reihen 45 bis 54), auf Höhe 27 */ const fluss = (von = 45, bis = 55) => Uint8Array.from({ length: G * G }, (_, i) => innen(i) && Math.floor(i / G) >= von && Math.floor(i / G) < bis ? 1 : 0);
const strasse = (z: number, cls = 'secondary') => ({ cls, pts: Float32Array.from([0, z, G * zelle, z]) }), oben = 43 * G + 50, unten = 56 * G + 50;

test('Kai nur dort, wo in der dichten Stadt eine Hauptstraße am Fluss läuft', () => {
  const f = (o: { stadt?: number; ways?: ReturnType<typeof strasse>[]; nass?: Uint8Array }) => kaifeld({ nass: o.nass ?? fluss(), G, zelle, xs, zs, stadt: () => o.stadt ?? 1, ways: o.ways ?? [strasse(42 * zelle)], haeuser: [] });
  const K = f({})!; assert.ok(K[oben] > .9, 'an der Straße'); assert.equal(K[unten], 0, 'gegenüber liegt eine Wiese'); assert.equal(f({ stadt: 0 }), null, 'auf dem Land'); assert.equal(f({ ways: [strasse(42 * zelle, 'path')] }), null, 'ein Uferpfad ist keine Straße'); assert.equal(f({ nass: fluss(45, 48) }), null, 'ein Kanal ist kein Fluss');
});
test('Der Kai liegt auf Straßenhöhe bis an die Mauer', () => {
  const nass = fluss(), land = (i: number) => 27 + Math.min(7, Math.max(0, 45 - Math.floor(i / G)) * zelle / 60 * 7), feld = kaifeld({ nass, G, zelle, xs, zs, stadt: () => 1, ways: [strasse(42 * zelle)], haeuser: [] })!, h = kaihoehe({ feld, land, nass, spiegel: Float32Array.from(nass, v => v ? 27 : NaN), G, zelle, grenzen: [6, 7.5] }), i = 44 * G + 50;
  assert.ok(land(i) < 29, 'vorher ein Hang'); const neu = aufKai(land(i), h.hoch[i], feld[i], h.weit[i]); assert.ok(neu > 32.9 && neu < 34.6, 'Kai ' + neu); assert.equal(aufKai(40, h.hoch[i], 1, 5), 40, 'gesenkt wird nichts');
});
test('Mauer in Paris: Uferweg davor, weniger Flächen auf schwachen Geräten, nichts ist NaN', () => {
  const s = kaistein(48.86, 2.33)!; assert.equal(kaistein(50.94, 6.96), null); const l: number[] = []; for (let k = 0; k < 6; k++) l.push(k * 20, 34, 0, k * 20 + 20, 34, 0, 27, 27, 0, 1, 0, 1, 1, 1); assert.equal(l.length, 6 * KANTE);
  const t = [0, 1, 2].map(q => kaimauer(l, s, q)); assert.ok(t[0].tris < t[2].tris, `${t[0].tris} gegen ${t[2].tris}`); const f = t[2].teile[0].f; assert.ok(f.pos.every(Number.isFinite)); let vorn = 0; for (let i = 2; i < f.pos.length; i += 3) vorn = Math.max(vorn, f.pos[i]); assert.ok(Math.abs(vorn - s.weg) < .05, 'Weg bis ' + vorn);
});
test('Der Umriss verliert nur Punkte, die auf der Linie liegen', () => {
  const r = [[0, 0], [5, .02], [10, 0], [10, 10], [0, 10], [0, 0]].map(([x, y]) => ({ x, y })), k = uferLinie(r, .1, 1); assert.equal(k.length, 5); assert.equal(uferLinie(r, .01, 1).length, 6); assert.equal(uferLinie(r, .1, 1, 5).length, 9); assert.deepEqual(k[0], k[k.length - 1]);
});

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { aufBahn, bahnen, bahnFlaechen, bahnWeg, type Bahn } from '../../src/welt/worldbahn.ts';

const F = { lat0: 40, lon0: 116, kx: 85000, kz: 111000 }, geo = (x: number, z: number, y: number): [number, number, number] => [116 + x / F.kx, 40 - z / F.kz, y];
const weg = (n: number, f: (m: number) => [number, number, number]) => { const p = Array.from({ length: n }, (_, i) => f(i * 3)); return { n, step: 3, x: p.map(q => q[0]), y: p.map(q => q[1]), z: p.map(q => q[2]) }; };
const A: Bahn = { linie: [geo(100, 0, 15), geo(150, 0, 15), geo(200, 0, 35)], breite: 2.4, anlauf: 30 }, C: Bahn = { linie: [geo(200, 0, 35), geo(300, 0, 35)], breite: 2.4, anlauf: 30 };
const gerade = weg(134, m => [m, 10, .5]);

test('auf der Mauer gilt ihre Höhe, daneben keine', () => { const B = bahnen([A], F); assert.ok(Math.abs(aufBahn(B, 125, 1)! - 15) < 1e-6); assert.ok(Math.abs(aufBahn(B, 175, -2)! - 25) < 1e-6); assert.equal(aufBahn(B, 125, 3), null); assert.equal(aufBahn(B, 90, 0), null); });
test('Stücke, auch verdreht angegeben, werden ein Zug ohne Rampe an der Naht', () => {
  for (const l of [[A, C], [C, A], [A, { ...C, linie: [...C.linie].reverse() }]]) { const B = bahnen(l, F), w = bahnWeg(B, gerade); assert.equal(B.length, 1); for (let i = 35; i <= 99; i++) { assert.equal(w.auf[i], 1); assert.equal(w.rampe[i], 0); } assert.ok(Math.abs(w.y[80] - 35) < 1e-4); }
});
test('freie Enden laufen weich aufs Gelände aus, weiter weg bleibt alles', () => {
  const w = bahnWeg(bahnen([A, C], F), gerade); assert.equal(w.rampe[33], 1); assert.equal(w.auf[33], 0); assert.equal(w.rampe[20], 0); assert.equal(w.y[20], 10); assert.equal(w.y[133], 10);
  for (let i = 21; i < 34; i++) assert.ok(w.y[i] >= w.y[i - 1] && w.y[i] - w.y[i - 1] < 1.2, `Sprung bei ${i}`); assert.ok(w.y[33] > 14); assert.ok(w.y[101] > 30);
});
test('steile Stücke melden Stufen', () => { const { stufen } = bahnWeg(bahnen([A, C], F), gerade); assert.equal(stufen.length, 2); assert.ok(Math.abs(stufen[0] - 150) <= 3 && Math.abs(stufen[1] - 200) <= 3); });
test('wer die Mauer nur kreuzt, bleibt unten', () => { const w = bahnWeg(bahnen([A, C], F), weg(60, m => [150, 10, m - 90])); assert.ok(w.auf.every(v => !v) && w.rampe.every(v => !v) && w.y.every(v => v === 10)); });
test('ohne Einträge ändert sich nichts', () => { const w = bahnWeg(bahnen([], F), gerade); assert.ok(w.y.every(v => v === 10)); assert.deepEqual(bahnFlaechen(bahnen([], F), 1), []); });
test('Sperrfläche umschließt den Gang samt Rand', () => { const [r] = bahnFlaechen(bahnen([A, C], F), 1); assert.equal(r.length, 2 * 2 * 4); const x = r.filter((_, i) => i % 2 === 0), z = r.filter((_, i) => i % 2); assert.ok(Math.abs(Math.min(...x) - 99) < 1e-6 && Math.abs(Math.max(...x) - 301) < 1e-6 && Math.abs(Math.max(...z) - 3.4) < 1e-6 && Math.abs(Math.min(...z) + 3.4) < 1e-6); });

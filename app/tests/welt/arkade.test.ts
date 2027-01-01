import test from 'node:test'; import assert from 'node:assert/strict';
import { arkaden, hallenart, ohneHaken } from '../../src/welt/worldarkade.ts'; import type { Ueberdacht } from '../../src/welt/worldueberdacht.ts';
const dach = (linie: [number, number][], mehr: Partial<Ueberdacht> = {}): Ueberdacht => ({ art: 'dach', breite: 8, geschaetzt: false, umriss: false, linie, laenge: 0, ...mehr }), osaka = { x0: 1000, z0: 2000, seite: 2000, lat: 34.667, lon: 135.501, half: 1.5, boden: () => 4 };
test('Halle: Joch an Joch ohne Lücke, Tor an jedem freien Ende', () => {
  const p = arkaden([dach([[100, 100], [100, 200]])], osaka), j = p.filter(q => !q.typ.endsWith('_tor')), t = p.filter(q => q.typ.endsWith('_tor')); assert.equal(j.length, 20); assert.equal(t.length, 2);
  j.slice(1).forEach((q, i) => assert.ok(Math.abs(Math.hypot(q.x - j[i].x, q.z - j[i].z) - 5) < .05)); assert.ok(j.every(q => q.x === 1100 && q.y === 4 && q.w! * 7.9 / 7 <= 8.01)); assert.deepEqual(t.map(q => Math.round(q.z)), [2100, 2200]);
});
test('An der Kachelkante kein Tor, an einer Kreuzung nur ein Dach', () => {
  assert.equal(arkaden([dach([[100, 0], [100, 50]])], osaka).filter(q => q.typ.endsWith('_tor')).length, 1);
  const p = arkaden([dach([[100, 100], [100, 200]]), dach([[70, 150], [130, 150]])], osaka).filter(q => !q.typ.endsWith('_tor')); for (const a of p) for (const b of p) if (a !== b) assert.ok(Math.hypot(a.x - b.x, a.z - b.z) > 4.5);
});
test('Gehwegdächer gegenüber schauen beide zur Straße', () => {
  const p = arkaden([dach([[100, 100], [100, 180]], { art: 'gehweg', breite: 3 }), dach([[117, 180], [117, 100]], { art: 'gehweg', breite: 3 })], osaka); assert.ok(p.every(q => q.typ === 'arkade_gehweg'));
  /* +x des Modells nach der Drehung */ for (const q of p) { const x = Math.cos(q.yaw); assert.ok(q.x < 1108 ? x > .99 : x < -.99, `${q.x} ${x}`); }
});
test('Stützen halten Abstand von der Strecke', () => {
  const p = arkaden([dach([[100, 100], [100, 160]], { breite: 6 })], { ...osaka, strecke: () => 1.8 }).filter(q => !q.typ.endsWith('_tor')); assert.ok(p.every(q => q.w! / 2 >= 1.8 + 1.5 + .3));
});
test('Gehwegdach knapp neben der Strecke kommt über sie, Stützen auf der Straßenseite', () => {
  const p = arkaden([dach([[100, 100], [100, 140]], { art: 'gehweg', breite: 3.5 }), dach([[118, 140], [118, 100]], { art: 'gehweg', breite: 3.5 })], { ...osaka, strecke: (x, z, nx) => (1094 - x) * nx }).filter(q => q.x < 1105); assert.equal(p.length, 8);
  for (const q of p) { assert.ok(Math.abs(q.x - 1094) < .7, String(q.x)); assert.ok(Math.cos(q.yaw) > .99); assert.ok(q.x + q.w! * .44 >= 1094 + 1.5 + .2); }
  const allein = arkaden([dach([[100, 100], [100, 140]], { art: 'gehweg', breite: 3.5 })], { ...osaka, strecke: (x, z, nx) => (1094 - x) * nx }); assert.ok(allein.every(q => Math.cos(q.yaw) > .99), 'ohne Dach gegenüber: Stützen weg von den Häusern');
  /* Weiter weg bleibt es, wo die Karte es zeigt */ assert.ok(arkaden([dach([[100, 100], [100, 140]], { art: 'gehweg', breite: 3.5 })], { ...osaka, strecke: (x, z, nx) => (1089 - x) * nx }).every(q => Math.abs(q.x - 1100) < .01));
});
test('Nur Japan und Korea bekommen eine Halle, Haken an den Enden fallen weg', () => { assert.equal(hallenart(45.44, 12.32), null); assert.equal(hallenart(37.57, 126.98), 'arkade_korea'); assert.equal(hallenart(34.83, 134.69), 'arkade_japan'); assert.equal(hallenart(34.302, 132.322), null); assert.deepEqual(ohneHaken([[0, 0], [2, 3], [2, 60]]), [[2, 3], [2, 60]]); });

import assert from 'node:assert/strict'; import { test } from 'node:test'; import { befestigt, gruenheit, bodenschichten, kartenart, kuestenwasser, pflasteranteil, stadtboden } from '../../src/welt/worldstadtboden.ts';

const bild = (r: number, g: number, b: number, w = 32) => { const d = new Uint8ClampedArray(w * w * 4); for (let i = 0; i < d.length; i += 4) { d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = 255; } return d; };
const BODEN = [143, 141, 136], mitte = (d: Uint8ClampedArray) => { const o = (16 * 32 + 16) * 4; return [d[o], d[o + 1], d[o + 2]]; }, satt = (c: number[]) => (Math.max(...c) - Math.min(...c)) / Math.max(...c);
const stadt = (k: number, art: 0 | 1 | 2 = 0, rasenstadt = false) => ({ stadt: () => k, art: () => art, boden: BODEN, rasenstadt });

test('Stadtboden: Orange, Gelb und Braun vom Luftbild wird in der Stadt neutraler Belag', () => {
  for (const c of [[196, 150, 92], [170, 120, 70], [186, 160, 110], [150, 90, 70]]) for (const rs of [false, true]) { const d = bild(c[0], c[1], c[2]); stadtboden(d, 32, stadt(.8, 0, rs)); assert.ok(satt(mitte(d)) < .09, `${c} -> ${mitte(d)}`); assert.equal(d[3], 255); }
});
test('Stadtboden: Autos und Markisen hinterlassen höchstens einen Hauch', () => {
  const l = (c: number[]) => .3 * c[0] + .59 * c[1] + .11 * c[2], a = bild(235, 235, 235), b = bild(40, 40, 44); stadtboden(a, 32, stadt(1)); stadtboden(b, 32, stadt(1)); const q = l(mitte(a)) / l(mitte(b)); assert.ok(q > 1.02 && q < 1.45, String(q));
});
test('Stadtboden: Wiesen der Karte und grüne Flecken werden Rasen, Wald, Sand und Land draußen bleiben', () => {
  const w = bild(180, 150, 100); stadtboden(w, 32, stadt(.8, 1)); const m = mitte(w); assert.ok(m[1] > m[0] && m[1] > m[2] * 1.3, String(m));
  const g = bild(70, 110, 50); stadtboden(g, 32, stadt(.8)); assert.ok(mitte(g)[1] > mitte(g)[0]);
  const s = bild(214, 198, 152); assert.equal(stadtboden(s, 32, stadt(.9, 2)), 0); assert.deepEqual(mitte(s), [214, 198, 152]);
  const f = bild(180, 140, 90); assert.equal(stadtboden(f, 32, stadt(0)), 0);
});
test('Stadtboden: in Gegenden mit Rasen bleibt lockere Bebauung grün, sonst schließt das Pflaster lückenlos an', () => {
  assert.equal(befestigt(.35, true), 0); assert.ok(befestigt(.6, true) === 1 && befestigt(.3, false) === 1 && befestigt(.05, false) === 0);
  // Ziegelrot verschwindet auch dort, wo sonst Rasen bliebe
  const d = bild(190, 110, 70); stadtboden(d, 32, stadt(.3, 0, true)); assert.ok(satt(mitte(d)) < .15, String(mitte(d)));
  assert.ok(pflasteranteil(1, false, 1) < .3 && pflasteranteil(1, false, 0) === 1); assert.ok(gruenheit(150, 140, 100) < .05);
});
test('Stadtboden: Kartenfarben und Meer', () => {
  assert.deepEqual([kartenart(0, 0, 255), kartenart(255, 0, 255), kartenart(128, 128, 128), kartenart(0, 255, 0), kartenart(255, 0, 0), kartenart(255, 255, 0), kartenart(0, 0, 0)], [0, 0, 0, 1, 2, 2, 2]);
  assert.ok(kuestenwasser('meer', 49.3, -123.1) && kuestenwasser('hafen', 35.45, 139.64)); assert.equal(kuestenwasser('meer', 43.7, 7.26), null); assert.equal(kuestenwasser('meer', -33.9, 151.3), null); assert.equal(kuestenwasser('fluss', 50, 7), null);
});
test('Bodenfotos: Asphalt ist immer dabei und die letzte Schicht, auf die die Grafikkarte klemmt', () => {
  for (const schnee of [false, true]) { const l = bodenschichten(schnee); assert.equal(l[Math.min(7, l.length - 1)], 7); for (let i = 0; i < 6; i++) assert.equal(l[i], i); assert.equal(l.includes(6), schnee); if (schnee) assert.equal(l[6], 6); }
});

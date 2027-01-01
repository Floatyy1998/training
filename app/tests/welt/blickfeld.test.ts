import test from 'node:test'; import assert from 'node:assert/strict';
import { imBild, schattenImBild, setzeBlick } from '../../src/welt/blickfeld.ts';
const G = Math.PI / 180;
test('Vor der Kamera und dicht bei ihr ist sichtbar, dahinter nicht', () => {
  setzeBlick(0, 0, 0, 0, 1, 40 * G, { x: 0, y: 1, z: 0 });
  assert.ok(imBild(0, 100, 5)); assert.ok(imBild(80, 100, 5)); assert.ok(!imBild(0, -100, 5)); assert.ok(!imBild(200, 20, 5)); assert.ok(imBild(0, -14, 5)); assert.ok(imBild(200, 20, 150));
});
test('Ein Bau hinter der Kamera zählt für den Schatten nur, wenn dieser ins Bild fällt', () => {
  setzeBlick(0, 0, 0, 0, 1, 40 * G, { x: 0, y: .3, z: -.95 }); assert.ok(schattenImBild(0, -40, 5, 20));
  setzeBlick(0, 0, 0, 0, 1, 40 * G, { x: 0, y: .3, z: .95 }); assert.ok(!schattenImBild(0, -40, 5, 20)); assert.ok(schattenImBild(0, 40, 5, 20));
});
test('Beim Blick steil nach unten gilt alles als sichtbar', () => { setzeBlick(0, 0, 0, -.9, .4, 40 * G, { x: 0, y: 1, z: 0 }); assert.ok(imBild(0, -300, 5)); });

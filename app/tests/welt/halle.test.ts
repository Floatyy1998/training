import test from 'node:test'; import assert from 'node:assert/strict';
import { halle, halleFuer, imPalast, istHalle } from '../../src/welt/worldhalle.ts';
const M = new Map([['tempel_japan', { b: 18.5, t: 15.4, h: 12.8 }], ['tempel_japan_klein', { b: 10.9, t: 9.5, h: 9.1 }], ['tempel_japan_breit', { b: 25.2, t: 16.2, h: 13.3 }], ['tempel_japan_gross', { b: 39, t: 31.8, h: 22.7 }], ['tempel_china', { b: 22, t: 13, h: 11 }]]);
/** Strecke: Gerade z = 0 */ const o = { frei: 3, find: (x: number, z: number, r: number) => Math.abs(z) < r ? { dist: Math.abs(z), i: Math.round(x) } : null, weg: (i: number): [number, number] => [i, 0], hoch: () => 5 };
test('Größe und Zahl der Felder folgen dem Umriss', () => {
  assert.equal(halleFuer('tempel_japan', 12, 10, M), 'tempel_japan_klein'); assert.equal(halleFuer('tempel_japan', 22, 18, M), 'tempel_japan'); assert.equal(halleFuer('tempel_japan', 30, 18, M), 'tempel_japan_breit'); assert.equal(halleFuer('tempel_japan', 46, 38, M), 'tempel_japan_gross'); assert.equal(halleFuer('schrein', 9, 9, M), null); assert.ok(istHalle('schrein') && !istHalle('kirche_modern'));
});
test('Die Schauseite liegt an der langen Seite und zeigt zur Strecke', () => {
  for (const [z, ux] of [[40, 1], [40, -1], [-40, 1]] as const) { const h = halle('tempel_japan', { x: 100, z, ux, uz: 0, l: 24, b: 18 }, M, o)!; /* vorn im Modell ist +z nach der Drehung */ assert.ok(Math.cos(h.place.yaw) * Math.sign(z) < -.99); assert.ok(Math.abs(h.place.w! - 24) < 2.5 && Math.abs(h.place.d! - 18) < 2.5, `${h.place.w} ${h.place.d}`); }
  const h = halle('tempel_china', { x: 100, z: 60, ux: 1, uz: 0, l: 24, b: 14 }, M, o)!; assert.ok(Math.cos(h.place.yaw) > .99, 'in China nach Süden, auch wenn die Strecke im Norden liegt');
});
test('Nie über 22 % verzogen, bleibt vom Weg weg, sonst gar nicht', () => {
  const h = halle('tempel_japan', { x: 0, z: 60, ux: 1, uz: 0, l: 50, b: 12 }, M, o)!, m = M.get(h.place.typ)!; const v = h.place.w! / m.b / (h.place.d! / m.t); assert.ok(v < 1.23, String(v));
  const n = halle('tempel_japan', { x: 0, z: 12.5, ux: 1, uz: 0, l: 22, b: 17 }, M, o)!; assert.ok(Math.min(...n.ring.map(p => p[1])) >= 3); assert.equal(halle('tempel_japan', { x: 0, z: 2, ux: 1, uz: 0, l: 22, b: 17 }, M, o), null);
});
test('Verwinkelter Umriss: das Modell wird kleiner als sein Rechteck', () => { const a = halle('tempel_japan', { x: 0, z: 60, ux: 1, uz: 0, l: 40, b: 30 }, M, { ...o, flaeche: 500 })!; assert.ok(a.place.w! * a.place.d! < 700, String(a.place.w! * a.place.d!)); });
test('Verbotene Stadt: Höfe liegen innen, Platz und Kohlehügel nicht; lange Reihen bekommen das lange Modell', () => {
  assert.ok(imPalast(39.9158956, 116.3908139) && imPalast(39.9175, 116.3940) && imPalast(39.9130, 116.3875)); assert.ok(!imPalast(39.9075, 116.3913) && !imPalast(39.9235, 116.3905) && !imPalast(39.9160, 116.3970));
  const P = new Map([['palast_china', { b: 19.6, t: 9.7, h: 9.6 }], ['palast_china_klein', { b: 11.6, t: 7.9, h: 7.6 }], ['palast_china_reihe', { b: 56, t: 10.9, h: 10.2 }]]); assert.equal(halleFuer('palast_china', 11, 7, P), 'palast_china_klein'); assert.equal(halleFuer('palast_china', 58, 12, P), 'palast_china_reihe');
});

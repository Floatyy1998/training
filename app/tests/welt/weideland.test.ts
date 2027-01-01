import { test } from 'node:test';
import assert from 'node:assert/strict';
import type { VectorTile } from '@mapbox/vector-tile';
import { bisViertel, dichte, flaeche, istStadt, kachelBreit, kachelX, kachelY, landkarte, peruBolivien, umfeld, weideErlaubt, type Kacheln, type Land } from '../../src/welt/tiere/weideland.ts';
import { weidekarte } from '../../src/welt/tiere/weidekarte.ts';
import { platz, STADT_AB, stadtgruppe, tiereDort } from '../../src/welt/worldtiere.ts';

// Nachgebaute Karte: Flächen und Häuser in Metern rund um einen Ort, verteilt auf die Kacheln in Zoom 14 und 11
type Ding = { layer: string; class?: string; subclass?: string; ring: [number, number][]; linie?: boolean };
const LAT = 51, LON = 13.7, E = 4096, kasten = (x: number, z: number, b: number, h: number): [number, number][] => [[x, z], [x + b, z], [x + b, z + h], [x, z + h]];
function karte(dinge: Ding[], teiler = 1): Kacheln {
  const X = kachelX(LON) / teiler, Y = kachelY(LAT) / teiler, m = kachelBreit(LAT) * teiler, lager = new Map<string, Land>();
  return (tx, ty) => { const k = tx + '/' + ty; let l = lager.get(k); if (!l) { const layers: Record<string, { length: number; feature(i: number): unknown }> = {}; for (const n of new Set(dinge.map(d => d.layer))) { const li = dinge.filter(d => d.layer === n); layers[n] = { length: li.length, feature: i => { const d = li[i]; return { type: d.linie ? 2 : 3, extent: E, properties: { class: d.class, subclass: d.subclass }, loadGeometry: () => [d.ring.map(([x, z]) => ({ x: (X + x / m - tx) * E, y: (Y + z / m - ty) * E }))] }; } }; } lager.set(k, l = landkarte({ layers } as unknown as VectorTile)); } return l; };
}
const ort = (x: number, z: number): [number, number] => [LAT - z / 110540, LON + x / (111320 * Math.cos(LAT * Math.PI / 180))], leer = karte([]);
const haeuser = (x0: number, z0: number, b: number, h: number, abstand: number, gr = 12): Ding[] => { const o: Ding[] = []; for (let x = x0; x < x0 + b; x += abstand) for (let z = z0; z < z0 + h; z += abstand) o.push({ layer: 'building', ring: kasten(x, z, gr, gr) }); return o; };

test('Stadt: keine Kuh, kein Pferd, auch nicht 500 m daneben', () => {
  const k = karte(haeuser(-1200, -1200, 2400, 2400, 34, 20)), u = umfeld(k, leer, ...ort(0, 0))!; assert.ok(istStadt(u)); for (const a of ['kuh', 'pferd', 'ziege', 'lama']) assert.equal(weideErlaubt(u, a), false);
  assert.equal(weideErlaubt(umfeld(k, leer, ...ort(1700, 0))!, 'kuh'), false); assert.equal(weideErlaubt(umfeld(k, leer, ...ort(2300, 0))!, 'kuh'), true);
});
test('Dorf: ringsum dürfen Kühe stehen, im Ort nicht', () => {
  const k = karte([...haeuser(-110, -110, 220, 220, 32), { layer: 'landuse', class: 'residential', ring: kasten(-130, -130, 260, 260) }]);
  assert.equal(weideErlaubt(umfeld(k, leer, ...ort(0, 0))!, 'kuh'), false); assert.equal(weideErlaubt(umfeld(k, leer, ...ort(320, 0))!, 'kuh'), true); assert.equal(bisViertel(k, ...ort(320, 0)), Infinity);
});
test('Schafe auf breiter Flusswiese in der Stadt, sonst nichts', () => {
  const dinge: Ding[] = [...haeuser(-1500, 300, 3000, 1200, 34, 20), ...haeuser(-1500, -1500, 3000, 1100, 34, 20), { layer: 'landcover', class: 'grass', subclass: 'meadow', ring: kasten(-1500, 0, 3000, 290) }, { layer: 'water', class: 'river', ring: kasten(-1500, -130, 3000, 120) }], u = umfeld(karte(dinge), leer, ...ort(0, 145))!;
  assert.ok(istStadt(u) && u.flusswiese); assert.equal(weideErlaubt(u, 'schaf'), true); assert.equal(weideErlaubt(u, 'kuh'), false); assert.equal(weideErlaubt(u, 'pferd'), false);
  const schmal = dinge.map(d => d.class === 'river' ? { ...d, ring: kasten(-1500, -40, 3000, 25) } : d); assert.equal(weideErlaubt(umfeld(karte(schmal), leer, ...ort(0, 145))!, 'schaf'), false, 'ein Kanal ist kein Strom');
});
test('Nie in Parks, auf Sportplätzen, Friedhöfen, Golfplätzen, in Kleingärten, an Flughäfen und im Wasser', () => {
  for (const d of [{ layer: 'landcover', class: 'grass', subclass: 'park' }, { layer: 'landcover', class: 'grass', subclass: 'golf_course' }, { layer: 'landcover', class: 'grass', subclass: 'allotments' }, { layer: 'landuse', class: 'cemetery' }, { layer: 'landuse', class: 'pitch' }, { layer: 'aeroway', class: 'aerodrome' }, { layer: 'water', class: 'lake' }]) {
    const k = karte([{ ...d, ring: kasten(-60, -60, 120, 120) }]); assert.equal(weideErlaubt(umfeld(k, leer, ...ort(0, 0))!, 'schaf'), false, d.subclass ?? d.class); assert.equal(weideErlaubt(umfeld(k, leer, ...ort(150, 0))!, 'schaf'), true); }
  const bahn = karte([{ layer: 'aeroway', class: 'runway', linie: true, ring: [[-800, 0], [800, 0]] }]); assert.equal(flaeche(bahn, ...ort(200, 40)).tabu, true); assert.equal(flaeche(bahn, ...ort(200, 220)).tabu, false);
});
test('Löcher in Flächen bleiben frei', () => {
  const X = kachelX(LON), Y = kachelY(LAT), m = kachelBreit(LAT), r = (g: [number, number][]) => g.map(([x, z]) => ({ x: (X + x / m - Math.floor(X)) * E, y: (Y + z / m - Math.floor(Y)) * E })), l = landkarte({ layers: { landcover: { length: 1, feature: () => ({ type: 3, extent: E, properties: { class: 'grass', subclass: 'park' }, loadGeometry: () => [r(kasten(-200, -200, 400, 400)), r(kasten(-60, -60, 120, 120)).reverse()] }) } } } as unknown as VectorTile), k: Kacheln = () => l;
  assert.equal(flaeche(k, ...ort(0, 0)).tabu, false); assert.equal(flaeche(k, ...ort(120, 0)).tabu, true);
});
test('Wald mitten in der Großstadt bleibt ohne Vieh', () => {
  const g = karte([{ layer: 'landuse', class: 'residential', ring: kasten(-9000, 800, 18000, 9000) }, { layer: 'landuse', class: 'residential', ring: kasten(-9000, -9800, 18000, 9000) }], 8), u = umfeld(leer, g, ...ort(0, 0))!;
  assert.ok(u.gross); assert.equal(weideErlaubt(u, 'kuh'), false); assert.equal(umfeld(leer, leer, ...ort(0, 0))!.gross, false);
});
test('Fehlt die Karte, steht dort nichts, und sie wird später noch einmal geholt', async () => {
  assert.equal(dichte(() => null, leer, LAT, LON), null); assert.equal(dichte(() => undefined, leer, LAT, LON), undefined); assert.equal(weideErlaubt(null, 'schaf'), false);
  let t = 0, geholt = 0, geht = false; const K = weidekarte(LAT, LON, k => { geholt++; const [, x, y] = k.split('/').map(Number); return Promise.resolve(geht ? leer(x, y)! : null); }, () => t), ruhe = () => new Promise(r => setTimeout(r, 5));
  for (let i = 0; i < 6; i++) { K.umfeld(0, 0); await ruhe(); } assert.equal(K.umfeld(0, 0), null); const n = geholt; K.umfeld(0, 0); assert.equal(geholt, n, 'nicht sofort wieder'); geht = true; t = 30000; for (let i = 0; i < 6; i++) { K.umfeld(0, 0); await ruhe(); } assert.ok(K.umfeld(0, 0)); assert.ok(geholt > n);
});
test('Platzwahl hält sich an die Karte', () => {
  const s = { x: 0, z: 0, tx: 1, tz: 0 }, o = { tier: 3 as const, lat: LAT, lon: LON, boden: () => 0, nn: () => 100, frei: () => true }, u = (stadt: boolean, flusswiese: boolean) => ({ haeuser: stadt ? 900 : 5, ueberbaut: 0, siedlung: 0, viertel: stadt, gross: stadt, tabu: false, imOrt: false, wald: false, wasser: false, flusswiese, hochland: true, haus: 60 }); let land = 0, schafe = 0;
  for (let i = 0; i < 400; i++) { if (platz({ ...o, umfeld: () => u(false, false) }, i, s, 2, () => 99)) land++; assert.equal(platz({ ...o, umfeld: () => u(true, false) }, i, s, 2, () => 99), null); assert.equal(platz({ ...o, umfeld: () => null }, i, s, 2, () => 99), null); const p = platz({ ...o, umfeld: () => u(true, true) }, i, s, 2, () => 99); if (p) { schafe++; assert.equal(p.art, 'schaf'); } }
  assert.ok(land > 80 && schafe > 40, `${land} auf dem Land, ${schafe} an der Elbe`);
});
test('Westalpen und Pyrenäen haben Rinder', () => { for (const [la, lo, h] of [[45.09, 6.07, 1800], [42.9, .15, 1500], [43.23, -5.94, 900]]) assert.equal(tiereDort(la, lo, h)[0].art, 'kuh'); assert.equal(tiereDort(44.17, 5.27, 900)[0].art, 'ziege'); });
test('Peru und Bolivien: Lamas auf freiem Land ab 40 m neben dem Haus, auch am Stadtrand, sonst nirgends', () => {
  // Stadt im Süden, nördlich davon ein Ruinenfeld wie Sacsayhuamán
  const k = karte([...haeuser(-1200, 0, 2400, 1200, 34, 20), { layer: 'landuse', class: 'residential', ring: kasten(-1200, 0, 2400, 1200) }, { layer: 'park', class: 'national_park', ring: kasten(-600, -700, 1200, 700) }]), hier = (z: number) => umfeld(k, leer, ...ort(5, z))!;
  assert.ok(istStadt(hier(-60))); for (const a of ['lama', 'alpaka']) { assert.equal(weideErlaubt(hier(-60), a, true), true); assert.equal(weideErlaubt(hier(-20), a, true), false, 'zu nah am Haus'); assert.equal(weideErlaubt(hier(400), a, true), false, 'mitten im Ort'); assert.equal(weideErlaubt(hier(-60), a), false, 'andere Länder'); }
  assert.equal(weideErlaubt(hier(-60), 'kuh', true), false); assert.ok(hier(-20).haus > 10 && hier(-20).haus < 30);
  for (const [la, lo, ja] of [[-13.52, -71.98, true], [-16.5, -68.15, true], [-18.137, -68.975, true], [-18.01, -70.25, true], [-20.46, -66.83, true], [-18.2, -69.27, false], [-18.48, -70.3, false], [-19.28, -68.7, false], [-22.5, -68.2, false], [-23.6, -65.4, false], [-22.5, -65.6, false], [-.2, -78.5, false], [-4, -79.2, false], [51, 13.7, false]] as const) assert.equal(peruBolivien(la, lo), ja, la + ',' + lo);
});
test('Altstadt in den Anden: ein oder zwei Tiere mit ihrem Menschen am Rand, nie auf dem Laufweg, nie in engen Gassen', () => {
  const s = { x: 0, z: 0, tx: 1, tz: 0 }, half = 1.6, u = { haeuser: 1500, ueberbaut: .3, siedlung: .9, viertel: true, gross: true, tabu: false, imOrt: true, wald: false, wasser: false, flusswiese: false, hochland: false, haus: 8 }, opt = (breit: number, nn = 3400, lat = -13.52, lon = -71.98) => ({ tier: 3 as const, lat, lon, boden: () => 0, nn: () => nn, frei: (_x: number, z: number, r: number) => Math.abs(z) + r + .5 <= breit, umfeld: () => u }), abstand = (_x: number, z: number) => Math.abs(z); let da = 0;
  for (let i = 0; i < 200; i++) { assert.equal(platz(opt(12), i, s, half, abstand), null, 'keine Herde im Ort'); const p = stadtgruppe(opt(12), i, s, half, abstand); if (p) { da++; assert.ok(p.tiere.length <= 2 && p.fuehrer); for (const t of p.tiere) { assert.ok(Math.abs(t.z) >= half + 1.5); assert.ok(t.tun === 'Stehen' || t.tun === 'Umsehen'); assert.ok(Math.hypot(t.x - p.fuehrer.x, t.z - p.fuehrer.z) > .6); } assert.ok(Math.abs(p.fuehrer.z) >= half + .5); }
    assert.equal(stadtgruppe(opt(2.5), i, s, half, abstand), null, 'Gasse von 5 m'); assert.equal(stadtgruppe(opt(12, 150), i, s, half, abstand), null, 'Lima'); assert.equal(stadtgruppe(opt(12, 3400, 47, 8), i, s, half, abstand), null, 'Alpen'); }
  assert.ok(da > 150, da + ' von 200'); assert.equal(STADT_AB, 400);
});

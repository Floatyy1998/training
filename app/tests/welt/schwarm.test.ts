// Der Strom der Mopeds: Er fährt in beide Richtungen, hält Abstand zum Nutzer, wartet an Rot, springt nicht und fährt nicht ineinander. Dazu, wo auf Plätzen Menschen stehen
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ampellicht } from '../../src/welt/worldampel.ts';
import type { Linie } from '../../src/welt/worldleben.ts';
import { magnete, platzleute } from '../../src/welt/worldlebenplatz.ts';
import { schwarm, type Schwarmumwelt } from '../../src/welt/worldschwarmfluss.ts';
import { fluss } from '../../src/welt/worldverkehrfluss.ts';
import { schwarmgegend } from '../../src/welt/worldverkehrart.ts';
import { verkehrsnetz, wegnamen, type Verkehrsvorgabe } from '../../src/welt/worldverkehr.ts';

const linie = (pts: number[], half: number, cls = 'minor', oneway = false): Linie => { let d = 0; return { w: { cls, sub: '', service: '', unpaved: false, paved: true, town: true, bridge: false, area: false, oneway, pts, holes: [] }, s: { half, kind: 0, walk: 2.4, rail: 0 }, car: true, foot: false, skip: false, near: true, v: Array.from({ length: pts.length / 2 }, (_, i) => { if (i) d += Math.hypot(pts[i * 2] - pts[i * 2 - 2], pts[i * 2 + 1] - pts[i * 2 - 1]); return { x: pts[i * 2], z: pts[i * 2 + 1], h: half, d }; }) } as unknown as Linie; };
/** Der Nutzer läuft mitten auf der Straße z = 0, eine zweite kreuzt bei x = 40 */
const ort = (mehr: Partial<Verkehrsvorgabe> = {}): Verkehrsvorgabe => ({ linien: [linie([-150, 0, 40, 0], 3.6), linie([40, 0, 150, 0], 3.6), linie([40, -100, 40, 0], 3), linie([40, 0, 40, 100], 3)], rand: [-150, -100, 150, 100], links: false, mopeds: true, band: 2, steht: () => true, nass: () => false, hoch: () => 5, strecke: (_x, z, r) => Math.abs(z) < r ? Math.abs(z) : null, belegt: () => 3, stadt: () => 1, ampel: [], feste: [], ...mehr });
const art = () => ({ name: 'mo_mann1', lang: 1.9, halb: .42, zug: 1.9, eile: 1.02, schmal: true }), mitte = (x: number) => ({ x, z: 0, hx: 1, hz: 0 });
const umwelt = (x: Partial<Schwarmumwelt> = {}): Schwarmumwelt => ({ uhr: 0, max: 60, weit: 120, sichtbar: () => true, laeufer: [], menschen: [], menschenzahl: 0, belegt: () => false, wagen: [], ...x });

test('Der Strom fließt in beide Richtungen am Läufer vorbei, ohne ihn und einander zu berühren', () => {
  const N = verkehrsnetz(ort()), F = schwarm({ dichte: .4, art }); F.dazu({}, N, wegnamen(N)); const alt = new Map<number, [number, number]>(); let hin = 0, her = 0, eng = 0, paare = 0, imLaeufer = 0, bilder = 0, schmitt = 0;
  for (let t = 0; t < 60; t += 1 / 30) { const x = -60 + t * 3, spur: number[] = []; for (let k = -4; k <= 16; k++) spur.push(x + k, .9); F.schritt(1 / 30, mitte(x - 5), umwelt({ uhr: t, laeufer: [{ x, z: .9, v: 3, spur }] })); if (t < 3) { alt.clear(); continue; } bilder++; schmitt += F.da.length;
    for (const m of F.da) { const v = alt.get(m.nr); if (v) assert.ok(Math.hypot(m.x - v[0], m.z - v[1]) < .75, 'Sprung'); alt.set(m.nr, [m.x, m.z]); assert.ok([m.x, m.y, m.z, m.hx, m.hz].every(Number.isFinite)); if (Math.abs(m.z) < 3.6 && m.v > 1) { if (m.hx > .8) hin++; if (m.hx < -.8) her++; assert.ok(Math.abs(m.z) <= 3.61); } if (m.fade > .5 && Math.abs(m.x - x) < 1.1 && Math.abs(m.z - .9) < .55) imLaeufer++;
      for (const g of F.da) if (g.nr > m.nr && g.fade > .5 && m.fade > .5) { paare++; const dx = g.x - m.x, dz = g.z - m.z; if (Math.abs(dx * m.hx + dz * m.hz) < 1.5 && Math.abs(dz * m.hx - dx * m.hz) < .5) eng++; } } }
  assert.ok(schmitt / bilder > 25, 'nur ' + schmitt / bilder); assert.ok(hin > 4000 && her > 4000, `${hin} hin, ${her} her`); assert.ok(eng / bilder < .4, `${eng} Berührungen in ${bilder} Bildern`); assert.ok(imLaeufer < 12, 'im Läufer: ' + imLaeufer);
});
test('An Rot bleibt der Strom stehen, bei Grün fährt er los', () => {
  const N = verkehrsnetz(ort({ strecke: (_x, z, r) => Math.abs(z - 30) < r ? Math.abs(z - 30) : null, ampel: [-4, 5, 4.4, -Math.PI / 2, 0, 0, 4, 5, -4.4, Math.PI / 2, 0, 0] })), F = schwarm({ dichte: .4, art }); F.dazu({}, N, wegnamen(N)); assert.ok(N.shalte.length); let rot = 0, frei = 0; const alt = new Map<number, number>();
  for (let t = 0; t < 140; t += 1 / 30) { F.schritt(1 / 30, { x: 0, z: 30, hx: 0, hz: -1 }, umwelt({ uhr: t })); const zu = ampellicht(t, 0, 0) === 0 && ampellicht(t - 2, 0, 0) === 0; for (const m of F.da) { const v = alt.get(m.nr); if (v !== undefined && Math.abs(m.z) < 3.7 && Math.sign(v) !== Math.sign(m.x) && Math.abs(m.x) < 1) { if (zu) rot++; else frei++; } alt.set(m.nr, m.x); } } assert.ok(frei > 10, 'es fährt keins: ' + frei); assert.ok(rot <= frei * .05, `${rot} bei Rot, ${frei} sonst`);
});
test('Der Strom gehört nach Süd- und Südostasien und Taiwan, auch für hochgeladene Strecken', () => {
  for (const [n, a, o, d] of [['Hanoi', 21.03, 105.85, .35], ['Saigon', 10.77, 106.7, .35], ['Hoi An', 15.88, 108.33, .35], ['Bangkok', 13.75, 100.5, .2], ['Chiang Mai', 18.79, 98.99, .2], ['Mumbai', 18.93, 72.83, .2], ['Taipeh', 25.04, 121.52, .25], ['Bali', -8.5, 115.26, .25], ['Jakarta', -6.2, 106.8, .25], ['Manila', 14.6, 120.98, .2], ['Phnom Penh', 11.56, 104.92, .2], ['Kathmandu', 27.7, 85.32, .2], ['Penang', 5.41, 100.33, .12]] as const) assert.ok((schwarmgegend(a, o)?.dichte ?? 0) >= d, n);
  for (const [n, a, o] of [['Tokio', 35.7, 139.7], ['Seoul', 37.57, 126.98], ['Hongkong', 22.28, 114.16], ['Singapur', 1.29, 103.85]] as const) assert.ok((schwarmgegend(a, o)?.dichte ?? 0) <= .06, n); for (const [a, o] of [[52.5, 13.4], [40.7, -74], [-33.9, 18.4], [31.6, -8], [-33.9, 151.2]]) assert.equal(schwarmgegend(a, o), null);
});
test('Auf Märkten und an Sehenswürdigkeiten stehen mehr Menschen, keiner im Weg und keiner im anderen', () => {
  const platz = { pts: [-60, -50, 60, -50, 60, 50, -60, 50], holes: [] }, zufall = (x: number, z: number, k: number) => { const s = Math.sin(x * 12.9898 + z * 78.233 + k * 3.7) * 43758.5453; return s - Math.floor(s); }, um = { rand: [-100, -100, 100, 100] as const, frei: (_x: number, z: number) => Math.abs(z) > 2.8, strecke: (_x: number, z: number, r: number) => Math.abs(z) < r ? Math.abs(z) : null, zufall }, drin = (_w: unknown, x: number, z: number) => Math.abs(x) < 60 && Math.abs(z) < 50;
  const leer = platzleute([platz], drin, um), M = magnete(); M.dazu({ class: 'attraction', subclass: 'attraction', name: 'Jemaa El-Fna', rank: 2 }, 0, 0); const voll = platzleute([platz], drin, { ...um, magnet: M }); assert.equal(M.markt(0, 0), 1); assert.equal(M.reiz(200, 0), 0);
  assert.ok(leer.length > 40, 'leer: ' + leer.length); assert.ok(voll.length > leer.length * 1.5, `${leer.length} und ${voll.length}`); for (const [i, p] of voll.entries()) { assert.ok(Math.abs(p.z) > 2.8); for (let k = 0; k < i; k++) assert.ok(Math.hypot(voll[k].x - p.x, voll[k].z - p.z) > .6); }
});
test('Auch bei 240 Bildern je Sekunde fahren Mopeds und Autos nach dem Halten wieder an, und vor einem stehenden Läufer staut sich nichts', () => {
  const N = verkehrsnetz(ort({ mopeds: true })), F = schwarm({ dichte: .4, art }), W = fluss({ art: () => ({ name: 'pkw', lang: 4.3, halb: .88, zug: 1.5, eile: 1 }) }); F.dazu({}, N, wegnamen(N)); W.dazu({}, N); let fahren = 0, alle = 0, autos = 0, wagen = 0;
  for (let i = 0; i < 240 * 50; i++) { const t = i / 240, spur = [0, .9, 1, .9], sperre = t < 6, U = umwelt({ uhr: t, max: 40, laeufer: sperre ? [] : [{ x: 0, z: .9, v: 0, spur }], belegt: () => sperre }); F.schritt(1 / 240, mitte(-5), U); W.schritt(1 / 240, mitte(-5), { ...U, max: 12 }); if (i === 240 * 6) { /* alle stehen einmal */ for (const m of F.da) m.v = 0; for (const f of W.da) f.v = 0; } if (t > 20 && i % 60 === 0) { for (const m of F.da) { alle++; if (m.v > .5) fahren++; } for (const f of W.da) { wagen++; if (f.v > .5) autos++; } } }
  assert.ok(alle > 1500 && fahren / alle > .6, `Mopeds: ${fahren} von ${alle}`); assert.ok(wagen > 200 && autos / wagen > .4, `Autos: ${autos} von ${wagen}`);
});

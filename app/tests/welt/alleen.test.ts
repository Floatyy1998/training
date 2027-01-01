// Straßenbäume: stehen hinter dem Bordstein, nie auf Fahrbahn, Strecke oder Kreuzung, und die Mittelstreifen bekommen ihre Reihen
import assert from 'node:assert/strict';
import test from 'node:test';
import { ART } from '../../src/welt/flora.ts';
import { ALLEEN, alleen, ECKE, groesse, strassenart, type AlleeIn, type Strasse } from '../../src/welt/alleen.ts';

const gerade = (z: number, o: Partial<Strasse> = {}, x0 = -300, x1 = 300): Strasse => ({ pts: [x0, z, x1, z], halb: 5, geh: 3, cls: 'primary', sub: '', ein: false, bruecke: false, ...o });
const bahn = (s: Strasse[], x: number, z: number) => Math.min(...s.map(q => { const [ax, az, bx, bz] = q.pts as number[], l = Math.hypot(bx - ax, bz - az), t = Math.max(0, Math.min(l, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / l)); return Math.hypot(x - ax - (bx - ax) / l * t, z - az - (bz - az) / l * t) - q.halb; }));
const welt = (strassen: Strasse[], o: Partial<AlleeIn> = {}): AlleeIn => ({ strassen, style: 0, lat: 51, lon: 7, ort: (la, lo) => [(lo - 7) * 7e4, (51 - la) * 111e3], stadt: () => .9, weg: (x, z, a) => bahn(strassen, x, z) < a ? 3 : bahn(strassen, x, z) < 3 ? 2 : 0, haus: () => false, frei: () => true, ...o });

test('Straßenbäume: Reihen beidseits, dicht hinter dem Bordstein, frei an der Kreuzung', () => {
  const s = [gerade(0), { ...gerade(0), pts: [0, -300, 0, 300] }], b = alleen(welt(s)); assert.ok(b.length > 80, String(b.length));
  for (const q of b) { const d = bahn(s, q.x, q.z); assert.ok(d > .7 && d < 2, `Abstand zum Bordstein ${d}`); assert.ok(Math.hypot(q.x, q.z) >= ECKE); assert.ok(groesse(q) >= 200 && groesse(q) < 400); }
  for (const [i, q] of b.entries()) for (const p of b.slice(i + 1)) assert.ok(Math.hypot(p.x - q.x, p.z - q.z) >= 5.5);
});
test('Straßenbäume: nicht auf dem Land, nicht auf Brücken, nicht vor Häusern mit schmalem Gehweg, nicht wo die Strecke läuft', () => {
  assert.equal(alleen(welt([gerade(0)], { stadt: () => .1 })).length, 0); assert.equal(alleen(welt([gerade(0, { bruecke: true })])).length, 0); assert.equal(alleen(welt([gerade(0)], { gasse: () => true })).length, 0);
  assert.equal(alleen(welt([gerade(0)], { haus: (_x, z) => Math.abs(z) > 8 })).length, 0); assert.ok(alleen(welt([gerade(0)], { haus: (_x, z) => Math.abs(z) > 11 })).length > 40); assert.equal(alleen(welt([gerade(0)], { frei: (_x, z) => Math.abs(z) > 9 })).length, 0);
});
test('Straßenbäume: Mittelstreifen je nach Breite, Unter den Linden vier Reihen', () => {
  const reihen = (z: number, o: Partial<AlleeIn> = {}, x0 = -300, x1 = 300) => new Set(alleen(welt([gerade(0, { ein: true, halb: 4 }, x1, x0), gerade(z, { ein: true, halb: 4 }, x0, x1)], o)).filter(q => q.z > 4 && q.z < z - 4).map(q => Math.round(q.z * 2))).size;
  assert.equal(reihen(14), 1); assert.equal(reihen(21), 2); assert.equal(reihen(36), 4);
  const l = ALLEEN.find(a => a.name === 'Unter den Linden')!, [la, lo] = l.weg[0], [lb, lp] = l.weg[1]; assert.equal(reihen(26, { lat: (la + lb) / 2, lon: (lo + lp) / 2, ort: (a, b) => [(b - (lo + lp) / 2) * 67800, 13] }, -400, 400), 4);
});
test('Straßenbäume: Grachten haben eine Reihe an der Wasserseite, nicht vor der Brücke, nicht am Hafen, nicht anderswo', () => {
  const kanal = (bis: number) => (_x: number, z: number) => z > 5.6 && z < bis, s = [gerade(0, { cls: 'minor', halb: 2.1, geh: 1.7 }), { ...gerade(0, { cls: 'minor', halb: 2.1, bruecke: true }), pts: [50, 0, 50, 40] }], ams = { lat: 52.37, lon: 4.89, wasser: kanal(30), frei: (_x: number, z: number, rand = 2.2) => z < 5.6 && Math.abs(z) > 3.5 + rand }, b = alleen(welt(s, ams));
  assert.ok(b.length > 40 && b.length < 64, String(b.length)); for (const q of b) { assert.ok(q.z >= 4.1 && q.z <= 4.8, String(q.z)); assert.ok(Math.abs(q.x - 50) > 7); assert.ok(groesse(q) >= 200 && groesse(q) < 300); }
  assert.equal(alleen(welt(s, { ...ams, wasser: kanal(400) })).length, 0); assert.equal(alleen(welt(s, { ...ams, lat: 48 })).length, 0); assert.ok(alleen(welt(s, { ...ams, lat: 55.68, lon: 12.59 })).length < b.length * .75);
});
test('Straßenbäume: Palmen am Strand der Tropen, im Sand und locker, nicht in kühlen Gegenden', () => {
  const s = [gerade(0, { cls: 'path', halb: 3, geh: 0 })], o = { style: 13, lat: -22.97, lon: -43.18, sand: (_x: number, z: number) => z > 5 && z < 60 }, b = alleen(welt(s, o)); assert.ok(b.length > 20 && b.length < 46, String(b.length)); for (const q of b) { assert.equal(q.art, ART.kokospalme); assert.ok(q.z > 6 && q.z < 9.5, String(q.z)); assert.ok(groesse(q) < 200); }
  assert.equal(alleen(welt(s, { ...o, lat: 54, lon: 10 })).length, 0); assert.equal(alleen(welt(s, { ...o, lat: -12, lon: -77 }))[0].art, ART.dattelpalme);
});
test('Straßenbäume: Nachbarkacheln setzen dieselben Bäume', () => {
  const s = [gerade(0)], k = (b: { x: number; z: number }[]) => b.map(q => `${q.x.toFixed(1)} ${q.z.toFixed(1)}`), ganz = k(alleen(welt(s))), links = k(alleen(welt([gerade(0, {}, -300, 40)], { frei: x => x < 0 }))), rechts = k(alleen(welt([gerade(0, {}, -55, 300)], { frei: x => x >= 0 }))); assert.deepEqual([...links, ...rechts].sort(), ganz.sort());
});
test('Straßenbäume: Arten sind bekannt, Kirschen stehen immer grün', () => {
  for (let s = 0; s < 22; s++) for (const [lat, lon] of [[52, 13], [34.1, -118.3], [25.8, -80.2], [43.7, 7.3], [-12.1, -77], [40.4, -3.7], [35.7, 139.7]]) for (let r = 0; r < 1; r += .09) { const q = strassenart(s, lat, lon, r); assert.ok(ART[q.art] !== undefined, q.art); assert.notEqual(q.art, 'kirsche'); }
  for (const a of ALLEEN) assert.ok(ART[a.art] !== undefined && a.art !== 'kirsche', a.name);
});

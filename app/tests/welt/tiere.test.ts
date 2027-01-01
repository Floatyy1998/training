import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { decode } from '../../src/lib/geo.ts';
import { inAnden, platz, tiereDort, ALPAKA_AB, LAMA_AB, type WeideOpts } from '../../src/welt/worldtiere.ts';
import { anMauer } from '../../src/welt/tiere/weidemauer.ts';

const hat = (lat: number, lon: number, nn: number, art: string) => tiereDort(lat, lon, nn).some(a => a.art === art);
test('Lamas gibt es im Andenhochland und nur dort', () => {
  for (const [ort, lat, lon, nn] of [['Cusco', -13.517, -71.978, 3400], ['Machu Picchu', -13.163, -72.545, 2430], ['Colca', -15.61, -71.91, 3650], ['Isla del Sol', -16.02, -69.17, 3900], ['Chimborazo', -1.47, -78.82, 4300], ['Putre', -18.2, -69.56, 3530], ['Purmamarca', -23.74, -65.5, 2320]] as [string, number, number, number][]) assert.ok(inAnden(lat, lon) && hat(lat, lon, nn, 'lama'), ort);
  for (const [ort, lat, lon, nn] of [['Lima', -12.12, -77.03, 77], ['Lima, hoher Wert', -12.12, -77.03, 150], ['Iquitos', -3.75, -73.25, 100], ['Allgäu', 47.5, 10.28, 900], ['Zermatt', 46.02, 7.75, 1650], ['Lhasa', 29.65, 91.1, 3650], ['Kyoto', 35.0, 135.77, 50], ['Rio', -22.95, -43.2, 10]] as [string, number, number, number][]) { assert.ok(!hat(lat, lon, nn, 'lama'), ort); assert.ok(!hat(lat, lon, nn, 'alpaka'), ort); }
});
test('Alpakas leben höher als Lamas, unter der Grenze steht kein Tier', () => {
  assert.ok(!hat(-13.163, -72.545, 2430, 'alpaka')); assert.ok(hat(-13.517, -71.978, ALPAKA_AB, 'alpaka')); assert.deepEqual(tiereDort(-13.5, -72, LAMA_AB - 1), []);
});
test('Andere Gegenden bekommen ihre eigenen Tiere', () => {
  assert.ok(hat(46.6, 8.0, 1200, 'kuh')); assert.ok(hat(29.98, 31.13, 60, 'dromedar')); assert.ok(hat(27.9, 86.7, 4200, 'yak')); assert.ok(hat(54.4, -3.0, 200, 'schaf')); assert.deepEqual(tiereDort(35.0, 135.77, 50), []);
});

const stationen = Array.from({ length: 400 }, (_, i) => ({ x: 0, z: 23 + i * 46, tx: 0, tz: 1 })), abstand = (x: number) => Math.abs(x);
const alle = (o: WeideOpts, half = 1.6) => stationen.map((s, i) => platz(o, i, s, half, abstand));
const cusco: WeideOpts = { tier: 3, lat: -13.517, lon: -71.978, seed: 5, boden: () => 3400, frei: () => true };
test('Auf einer Strecke bei Cusco stehen genug Tiere am Weg und auf den Weiden', () => {
  const p = alle(cusco), da = p.filter(x => x !== null), am = da.filter(x => x.rand).length, auf = da.filter(x => !x.rand); assert.ok(am / p.length > .25, `am Weg ${am}`); assert.ok(auf.length / p.length > .2, `Herden ${auf.length}`); for (const h of auf) assert.ok(h.tiere.length >= 4 && h.tiere.length <= 20);
  assert.ok(da.every(x => x.art === 'lama' || x.art === 'alpaka')); assert.ok(da.some(x => x.art === 'lama') && da.some(x => x.art === 'alpaka'));
});
test('Eine hochgeladene Strecke bekommt jedes Mal dieselben Tiere', () => { assert.deepEqual(alle(cusco), alle(cusco)); assert.notDeepEqual(alle(cusco), alle({ ...cusco, seed: 6 })); });
test('Kein Tier steht auf der Strecke, in gesperrten Stellen, zu steil oder in einem anderen', () => {
  const hang = (x: number, z: number) => 3400 + (x > 40 ? (x - 40) * .8 : 0) + Math.sin(z * .01) * 3, frei = (x: number, z: number, r: number) => !(x > 8 - r && x < 22 + r) && !(x < -30 + r); // Haus- und Wasserstreifen
  let n = 0; for (const p of alle({ ...cusco, boden: hang, frei })) for (const t of p?.tiere ?? []) { n++; const halb = p!.art === 'lama' ? .75 : .6; assert.ok(Math.abs(t.x) >= 1.6 + halb, `auf der Strecke ${t.x}`); assert.ok(frei(t.x, t.z, .6), `gesperrt ${t.x}`); assert.ok(t.x < 42.5, `zu steil ${t.x}`); for (const u of p!.tiere) if (u !== t) assert.ok(Math.hypot(u.x - t.x, u.z - t.z) > 1.2); }
  assert.ok(n > 100, `nur ${n} Tiere`);
});
test('In Städten und Wäldern stehen keine Herden, in Lima gar keine Lamas', () => {
  assert.ok(alle({ ...cusco, weide: () => 0 }).every(p => !p || p.rand)); assert.ok(alle({ ...cusco, lat: -12.12, lon: -77.03, boden: () => 80 }).every(p => p === null));
});
test('Wo das Gelände unter die Grenze fällt, hören die Lamas auf', () => {
  const boden = (_x: number, z: number) => 2600 - z * .05; for (const p of alle({ ...cusco, boden })) for (const t of p?.tiere ?? []) assert.ok(boden(t.x, t.z) >= LAMA_AB);
});
test('Echte Strecken: Cusco, Tambomachay, Raqchi und der Aufstieg nach Machu Picchu haben Lamas, Lima und die Alpen nicht', () => {
  const liste = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')) as { id: string; pts: string }[];
  const zahl = (id: string) => { const r = liste.find(x => x.id === id); if (!r) return -1; const t = decode(r.pts), k = Math.cos(t.lat[0] * Math.PI / 180) * 111320, X = t.lon.map(o => (o - t.lon[0]) * k), Z = t.lat.map(a => -(a - t.lat[0]) * 110574); let next = 23, lamas = 0, i = 0;
    const nn = (x: number, z: number) => { let b = 0, bd = 1e9; X.forEach((a, q) => { const d = (a - x) ** 2 + (Z[q] - z) ** 2; if (d < bd) { bd = d; b = q; } }); return t.ele[b]; };
    for (let q = 1; q < X.length; q++) while (next <= t.d[q]) { const l = Math.hypot(X[q] - X[q - 1], Z[q] - Z[q - 1]) || 1, p = platz({ tier: 3, lat: t.lat[0], lon: t.lon[0], seed: 3, boden: () => 0, nn, frei: () => true }, i++, { x: X[q], z: Z[q], tx: (X[q] - X[q - 1]) / l, tz: (Z[q] - Z[q - 1]) / l }, 1.6, (x, z) => Math.hypot(x - X[q], z - Z[q])); if (p?.art === 'lama' || p?.art === 'alpaka') lamas += p.tiere.length; next += 46; } return lamas; };
  for (const id of ['cusco', 'machupicchu', 'tambomachay', 'raqchi']) { const n = zahl(id); assert.ok(n === -1 || n >= 8, `${id}: ${n}`); } for (const id of ['lima', 'dreizinnen', 'dreizinnenrunde', 'stelvio']) assert.ok(zahl(id) <= 0, id);
});
test('Hirtenmauern stehen neben manchen Lamaherden, nie auf der Strecke oder in gesperrten Stellen, und kein Tier steht in einer Mauer', () => {
  const frei = (x: number, _z: number, r: number) => !(x > 60 - r && x < 70 + r), hang = (x: number, z: number) => 3400 + Math.max(0, x - 80) * .9 + Math.sin(z * .02) * 2; let mit = 0, herden = 0, stuecke = 0;
  for (let seed = 1; seed <= 12; seed++) for (const p of alle({ ...cusco, seed, boden: hang, frei })) { if (!p || p.rand) { assert.ok(!p?.mauer.length); continue; } herden++; if (!p.mauer.length) continue; mit++; stuecke += p.mauer.length;
    for (const m of p.mauer) { assert.ok(Math.abs(m.x) > 1.6 + 1.5, `Mauer auf der Strecke ${m.x}`); assert.ok(frei(m.x, m.z, .5), `Mauer in gesperrter Stelle ${m.x}`); assert.ok(m.y <= hang(m.x, m.z) + .05, 'Mauer schwebt'); assert.ok(Math.abs(m.steig) < .45); }
    for (const t of p.tiere) assert.ok(!anMauer(p.mauer, t.x, t.z, .3), 'Tier in der Mauer'); }
  assert.ok(mit / herden > .12 && mit / herden < .6, `${mit} von ${herden}`); assert.ok(stuecke / mit >= 4);
});
test('Mauern gibt es nur in den Anden', () => { for (const [lat, lon, h] of [[47.05, 10.6, 1600], [-12.12, -77.03, 80], [52.5, 13.4, 40]]) for (const p of alle({ ...cusco, lat, lon, boden: () => h })) assert.ok(!p?.mauer.length); });
test('Beinfolge: jeder Gang läuft so, wie es im JSON des Tiers steht', () => {
  const r = spawnSync(process.execPath, ['scripts/checks/tiere-check.ts', 'lama'], { encoding: 'utf8' }), z = r.stdout.split('\n').filter(x => x.includes('Beinfolge'));
  assert.equal(z.length, 3, r.stderr); for (const x of z) assert.match(x, /^\s+ok/, x);
});

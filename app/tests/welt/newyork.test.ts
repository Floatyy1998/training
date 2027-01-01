// New York: feste Tafeln am Times Square und Pflanzen auf der High Line
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { DECK, nyFrei, nyOhneBaum, nyPflanzen, nyTafeln, TAFELN, TIMES_SQUARE, TROCKEN } from '../../src/welt/worldnewyork.ts';
import { westlich } from '../../src/welt/worldwestlich.ts'; import { REKLAME } from '../../src/welt/worldreklame.ts'; import { REKLAMEFELDER } from '../../src/welt/worldreklamefelder.ts'; import linie from '../../src/welt/worldnewyork.json' with { type: 'json' };
const F = { lat0: 40.749, lon0: -73.997, kx: 111320 * Math.cos(40.749 * Math.PI / 180), kz: 110540 }, ALLES: [number, number, number, number] = [-3000, -3000, 3000, 3000];
test('Tafeln: hoch genug über dem Gehweg, unverzerrt, stapeln sich ohne Überschneidung', () => {
  assert.ok(TAFELN.length > 60 && TAFELN.length < 160, String(TAFELN.length));
  for (const [, , , z, b, h, f] of TAFELN) { assert.ok(z - h / 2 >= 4.7); assert.ok(Math.abs(b / h - REKLAMEFELDER[f][3] / REKLAMEFELDER[f][4]) < .01); }
  for (let i = 1; i < TAFELN.length; i++) if (TAFELN[i][0] === TAFELN[i - 1][0] && TAFELN[i][1] === TAFELN[i - 1][1]) assert.ok(TAFELN[i][3] - TAFELN[i][5] / 2 >= TAFELN[i - 1][3] + TAFELN[i - 1][5] / 2);
});
test('Tafeln nur in New York und je Kachel einmal', () => {
  const alle = nyTafeln(F, ALLES, () => 16); assert.equal(alle.length, TAFELN.length * REKLAME); assert.equal(nyTafeln({ ...F, lat0: 52 }, ALLES, () => 0).length, 0);
  const x = (TIMES_SQUARE[1] - F.lon0) * F.kx; assert.equal(nyTafeln(F, [-3000, -3000, x, 3000], () => 16).length + nyTafeln(F, [x, -3000, 3000, 3000], () => 16).length, alle.length);
});
test('Gewürfelte Tafeln hinter festen verschwinden, andere bleiben', () => {
  const fest = nyTafeln(F, ALLES, () => 16).slice(0, REKLAME), weit = [...fest]; weit[0] += 60; const l = Float32Array.from([...fest, ...weit]);
  assert.equal(nyFrei(l, fest).length, REKLAME); assert.equal(nyFrei(l, []).length, l.length);
});
test('Pflanzen stehen auf dem Belag, neben dem Weg und innerhalb der Brüstung', () => {
  const p = nyPflanzen(F, ALLES, 1); assert.ok(p.length % 8 === 0 && p.length / 8 > 3000 && p.length / 8 < 9000, String(p.length / 8)); const A = linie.achse.map(([lo, la, q]) => [(lo - F.lon0) * F.kx, (F.lat0 - la) * F.kz, q]);
  for (let i = 0; i < p.length; i += 8) { assert.ok(p[i + 1] >= DECK - .01 && p[i + 1] < DECK + .5); assert.equal(p[i + 7], TROCKEN); assert.ok(Number.isInteger(p[i + 3])); if (i % 80) continue;
    let d = 1e9, e = 0; for (let k = 0; k + 1 < A.length; k++) { const ux = A[k + 1][0] - A[k][0], uz = A[k + 1][1] - A[k][1], l2 = ux * ux + uz * uz, t = Math.max(0, Math.min(1, ((p[i] - A[k][0]) * ux + (p[i + 2] - A[k][1]) * uz) / l2)), dx = p[i] - A[k][0] - ux * t, dz = p[i + 2] - A[k][1] - uz * t, q = Math.hypot(dx, dz); if (q < d) { d = q; e = (dx * -uz + dz * ux) / Math.sqrt(l2) - (A[k][2] + (A[k + 1][2] - A[k][2]) * t); } }
    assert.ok(d < 5.1, 'über die Brüstung: ' + d); assert.ok(Math.abs(e) > 2.15, 'auf dem Weg: ' + e); }
  assert.ok(nyPflanzen(F, ALLES, 0).length < p.length);
});
test('Westliche Schilder in Amerika und Europa, japanische in Asien', () => { assert.ok(westlich(-74) && westlich(-.13)); assert.ok(!westlich(139.7) && !westlich(100.5)); assert.ok(readFileSync('public/models/moebel/reklame_west.webp').length > 1e5); });
test('Kaputte Höhen am Morro Dois Irmãos kommen aus den feinen Kacheln, alles andere bleibt', async () => {
  const { heile } = await import('../../src/welt/hoehenfehler.ts'), geholt: string[] = [], fein = async (k: string) => { geholt.push(k); return new Float32Array(65536).fill(77); };
  const la = -22.9968, lo = -43.2372, z = 11, X = (lo + 180) / 360 * 2 ** z, Y = (1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2 * 2 ** z, d = new Float32Array(65536).fill(4000), i = Math.floor(Y % 1 * 256) * 256 + Math.floor(X % 1 * 256);
  await heile(`11/${Math.floor(X)}/${Math.floor(Y)}`, d, fein); assert.equal(d[i], 77); const n = d.filter(v => v === 77).length; assert.ok(n > 200 && n < 1500, String(n)); assert.ok(new Set(geholt).size <= 4);
  const e = new Float32Array(65536).fill(5); geholt.length = 0; await heile('11/1000/700', e, fein); await heile('13/3112/4636', e, fein); assert.ok(e.every(v => v === 5)); assert.equal(geholt.length, 0);
});
test('Auf dem Times Square steht kein Baum, daneben bleiben alle', () => {
  const auf = [(-73.9853 - F.lon0) * F.kx, 10, (F.lat0 - 40.7587) * F.kz, 1, 5, 0, 0, 0], fern = [auf[0] + 400, 10, auf[2], 2, 6, 1, .1, .2], s = [...auf, ...fern, ...auf];
  nyOhneBaum(F, s); assert.deepEqual(s, fern); const berlin = [...auf]; nyOhneBaum({ ...F, lat0: 52 }, berlin); assert.equal(berlin.length, 8);
});

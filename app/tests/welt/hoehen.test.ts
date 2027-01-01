// Zwei Durchgänge derselben Strecke liegen in der 3D-Welt gleich hoch, Brücken über die eigene Strecke bleiben
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { decode, interp } from '../../src/lib/geo.ts'; import { frameOf, gleichHoch, pathOf, type Path } from '../../src/welt/worldgeo.ts'; import { stillHoehe, wasserEben } from '../../src/welt/worldhoehe.ts';
const weg = (pts: [number, number, number][], step = 3): Path => { const x: number[] = [], y: number[] = [], z: number[] = []; for (let k = 0; k + 1 < pts.length; k++) { const [a, b] = [pts[k], pts[k + 1]], l = Math.hypot(b[0] - a[0], b[2] - a[2]), m = Math.max(1, Math.round(l / step)); for (let i = 0; i < m; i++) { const t = i / m; x.push(a[0] + (b[0] - a[0]) * t); y.push(a[1] + (b[1] - a[1]) * t); z.push(a[2] + (b[2] - a[2]) * t); } } return { step, n: x.length, total: x.length * step, x: Float32Array.from(x), y: Float32Array.from(y), z: Float32Array.from(z) }; };
test('Hin und zurück auf demselben Weg: beide gleich hoch, ohne Stufe', () => {
  const p = weg([[0, 10, 0], [600, 10, 0], [600, 10, 200], [900, 14, 200], [900, 16, 0], [600, 16, 0], [0, 16, 0]]); gleichHoch(p);
  const bei = (x: number, von: number, bis: number) => { let b = von; for (let i = von; i < bis; i++) if (Math.hypot(p.x[i] - x, p.z[i]) < Math.hypot(p.x[b] - x, p.z[b])) b = i; return p.y[b]; };
  for (const x of [60, 200, 400, 560]) assert.ok(Math.abs(bei(x, 0, 200) - bei(x, p.n - 200, p.n)) < .4, x + ' m: ' + bei(x, 0, 200) + ' und ' + bei(x, p.n - 200, p.n));
  for (let i = 0; i + 4 < p.n; i++) assert.ok(Math.abs(p.y[i + 4] - p.y[i]) / 12 < .08, 'Stufe bei ' + i * 3 + ' m');
});
test('Brücke über die eigene Strecke bleibt', () => { const p = weg([[-300, 0, 0], [300, 0, 0], [300, 6, 300], [0, 8, 300], [0, 8, -300]]), vor = Float32Array.from(p.y); gleichHoch(p); assert.deepEqual(p.y, vor); });
test('Strecke ohne gemeinsame Stellen bleibt unverändert', () => { const p = weg([[0, 0, 0], [500, 20, 0], [500, 40, 500]]), vor = Float32Array.from(p.y); gleichHoch(p); assert.deepEqual(p.y, vor); });
test('mitgelieferte Strecken: kein neuer steiler Knick', () => {
  for (const r of JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')) as { id: string; pts: string }[]) {
    const t = decode(r.pts), p = pathOf(t, frameOf(t)); let vor = 0, nach = 0; const e = (k: number) => interp(t.d, t.ele, Math.min(p.total, k * 3));
    for (let i = 0; i + 4 < p.n; i++) { vor = Math.max(vor, Math.abs(e(i + 4) - e(i)) / 12); nach = Math.max(nach, Math.abs(p.y[i + 4] - p.y[i]) / 12); assert.ok(Number.isFinite(p.y[i]), r.id); }
    assert.ok(nach < vor + .035, `${r.id}: ${(vor * 100).toFixed(0)} auf ${(nach * 100).toFixed(0)} %`);
  }
});
// Gelände 40 × 40 Felder zu 30 m, der Fluss läuft in Richtung b und ist sechs Felder breit
const G = 43, Z = 30, feld = (h: (a: number, b: number) => number, w = (a: number, b: number) => a >= 18 && a < 24) => { const hs = new Float32Array(G * G), nass = new Uint8Array(G * G); for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { hs[b * G + a] = h(a, b); nass[b * G + a] = b && a && b < G - 1 && a < G - 1 && w(a, b) ? 1 : 0; } return { hs, nass }; };
test('Fluss klettert keine Felswand hinauf (Machu Picchu)', () => {
  const { hs, nass } = feld((a, b) => 2000 - b * .6 + (b > 14 && b < 24 && a > 20 ? (a - 20) * 30 : 0)), vor = hs.slice(); assert.ok(wasserEben(hs, nass, G, Z) > 0);
  for (let b = 1; b < G - 1; b++) for (let a = 18; a < 24; a++) assert.ok(hs[b * G + a] < 2000 - b * .6 + 12, a + '/' + b + ': ' + hs[b * G + a]); for (let i = 0; i < G * G; i++) if (!nass[i]) assert.equal(hs[i], vor[i]);
});
test('Auch wenn die Wand bis an den Rand der Kachel reicht', () => { const { hs, nass } = feld((a, b) => 100 + (a > 20 ? (a - 20) * 40 : 0)); wasserEben(hs, nass, G, Z); for (let b = 1; b < G - 1; b++) for (let a = 18; a < 24; a++) assert.ok(hs[b * G + a] < 110, String(hs[b * G + a])); });
test('Wasserfall, Bergfluss und Stausee bleiben', () => {
  for (const h of [(_a: number, b: number) => b < 20 ? 500 : 420, (_a: number, b: number) => 900 - b * 1.8]) { const { hs, nass } = feld(h), vor = hs.slice(); wasserEben(hs, nass, G, Z); for (let i = 0; i < G * G; i++) assert.ok(Math.abs(hs[i] - vor[i]) < .02, String(vor[i] - hs[i])); }
  const see = feld(() => 700, (a, b) => Math.hypot(a - 20, b - 20) < 8), vor = see.hs.slice(); assert.equal(wasserEben(see.hs, see.nass, G, Z), 0); assert.deepEqual(see.hs, vor);
});
test('Zwei Nachbarkacheln senken ihre gemeinsame Kante gleich', () => { const H = (a: number, b: number) => 300 - b * .3 + (a > 20 ? (a - 20) * 25 : 0), eins = feld(H), zwei = feld((a, b) => H(a, b + G - 3)); wasserEben(eins.hs, eins.nass, G, Z); wasserEben(zwei.hs, zwei.nass, G, Z); for (let a = 1; a < G - 1; a++) assert.ok(Math.abs(eins.hs[(G - 2) * G + a] - zwei.hs[G + a]) < 1e-3, String(a)); });
test('Ein Teich behält seine Höhe, auch wenn der Rand am Abfluss tiefer liegt', () => { const teich = [...Array(30)].map((_, i) => 538.5 + (i % 5) * .08).concat([532.1, 533, 534.5, 536, 539.8, 541]); assert.ok(Math.abs(stillHoehe(teich) - 538.66) < .3); });
test('Ein Fluss im Gefälle ist kein Teich', () => { assert.ok(isNaN(stillHoehe([...Array(40)].map((_, i) => 100 - i * .5)))); assert.ok(isNaN(stillHoehe([1, 2]))); });

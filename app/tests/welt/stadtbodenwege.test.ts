import assert from 'node:assert/strict'; import { test } from 'node:test'; import { brunnenloecher, festeWege, mitBelag, ortsbelag, platzstein, platzwege, rossioplatz, sommertrocken, steinmaske, strohig, trockenhang, type Bodenweg } from '../../src/welt/worldstadtbodenwege.ts';
const weg = (p: number[], o: Partial<Bodenweg> = {}): Bodenweg => ({ cls: 'path', sub: 'footway', unpaved: false, paved: false, bridge: false, area: false, pts: Float32Array.from(p), holes: [], ...o });
const platz = (o: Partial<Bodenweg> = {}) => weg([0, 0, 100, 0, 100, 100, 0, 100], { area: true, sub: 'pedestrian', ...o });
const laenge = (w: Bodenweg) => { let l = 0; for (let i = 2; i < w.pts.length; i += 2) l += Math.hypot(w.pts[i] - w.pts[i - 2], w.pts[i + 1] - w.pts[i - 1]); return l; };
test('Gehlinie über einen Platz bekommt dessen Stein, draußen bleibt sie, was sie war', () => {
  const W = [platz(), weg([-50, 50, 150, 50], { paved: true })]; platzwege(W); const L = W.filter(w => !w.area); assert.equal(L.length, 3); assert.deepEqual(L.map(w => w.sub), ['footway', 'pedestrian', 'footway']);
  assert.ok(Math.abs(laenge(L[1]) - 100) <= 5); assert.ok(Math.abs(L.reduce((s, w) => s + laenge(w), 0) - 200) < .01); assert.equal(W[0].unpaved, false);
});
test('Sind die meisten Wege auf dem Platz Kies, ist der ganze Platz Kies', () => {
  const W = [platz(), weg([0, 20, 100, 20], { unpaved: true }), weg([0, 40, 100, 40], { unpaved: true }), weg([0, 60, 100, 60], { paved: true })]; platzwege(W); assert.ok(W.every(w => w.unpaved)); assert.ok(W.every(w => w.sub === 'pedestrian'));
});
test('Ein kurzer Pfad oder eine Angabe der Karte ändern den Platz nicht', () => {
  const W = [platz(), weg([0, 20, 20, 20], { unpaved: true })]; platzwege(W); assert.equal(W[0].unpaved, false); assert.equal(W[1].unpaved, false);
  const V = [platz({ paved: true }), weg([0, 20, 100, 20], { unpaved: true })]; platzwege(V); assert.equal(V[0].unpaved, false); assert.equal(V[1].unpaved, false);
});
test('Loch im Platz, Treppe und Brücke bleiben', () => {
  const loch = platz(); loch.pts = Float32Array.from([...loch.pts, 40, 40, 60, 40, 60, 60, 40, 60]); loch.holes = [4]; const W = [loch, weg([45, 50, 55, 50], { unpaved: true }), weg([0, 10, 90, 10], { sub: 'steps' }), weg([0, 10, 90, 10], { bridge: true })]; const vor = W.map(w => w.sub + w.unpaved); platzwege(W); assert.deepEqual(W.map(w => w.sub + w.unpaved), vor);
});
test('Brunnenloch im Platz wird gepflastert, Beet, Becken und Hof bleiben', () => {
  const R = (x: number, z: number, h: number) => [x - h, z - h, x + h, z - h, x + h, z + h, x - h, z + h], W = weg([...R(0, 0, 100), ...R(0, 0, 10), ...R(50, 0, 10), ...R(-50, 0, 10), ...R(0, 60, 25)], { area: true, sub: 'pedestrian', holes: [4, 8, 12, 16] });
brunnenloecher([W], x => x > 30, [[R(-50, 0, 4)], [R(-300, 0, 90)]]); assert.deepEqual([W.holes, W.pts.length / 2], [[4, 8, 12], 16]); assert.deepEqual([...W.pts.slice(16, 18)], [-54, -4], 'bis an den Beckenrand'); assert.equal(W.pts[8], 40);
});
test('Fußwege im Ort sind fest, in Park und Feld ohne Angabe nicht', () => {
  const F = (o: Partial<Bodenweg>) => weg([0, 0, 50, 0], o), nein = () => false, ja = () => true, W = [F({ paved: true, town: true }), F({ paved: true }), F({ town: true }), F({ paved: true, beside: true, town: true }), F({ unpaved: true, town: true }), F({})];
  festeWege(W, true, () => 0, nein); assert.deepEqual(W.map(w => !!w.reihe), [true, false, true, true, false, false]);
  const G = [F({ town: true }), F({ paved: true, town: true })]; festeWege(G, true, () => 0, ja); assert.deepEqual(G.map(w => !!w.reihe), [false, true], 'im Park ohne Angabe bleibt der Weg lose');
  const M = [F({ paved: true }), weg([0, 20, 50, 20], { cls: 'primary', sub: '' })]; festeWege(M, true, () => 0, nein); assert.equal(M[0].reihe, true, 'Marine Drive: an der Straße');
  const P = [F({ sub: 'path', paved: true, town: true }), F({ sub: 'path', town: true }), F({ sub: 'path', paved: true })]; festeWege(P, false, () => 0, nein); assert.deepEqual(P.map(w => !!w.reihe), [true, false, false], 'Pfad nur mit Angabe und im Ort');
  const V = [F({ paved: true, town: true }), F({ town: true }), F({})]; festeWege(V, false, () => 0, nein); assert.deepEqual(V.map(w => [!!w.reihe, w.paved]), [[false, true], [false, true], [false, false]]);
});
const lat0 = 41.8935, lon0 = 12.4866, ort = (a: number, o: number): [number, number] => [(o - lon0) * 111320 * Math.cos(lat0 * Math.PI / 180), (lat0 - a) * 110574], K: [number, number, number, number] = [-900, -900, 900, 900];
test('Ortsliste: Via dei Fori Imperiali ist Stein, davor Asphalt, anderswo nichts', () => {
  const p = [[41.8916, 12.49005], [41.89228, 12.48888], [41.89371, 12.48636]].flatMap(q => ort(q[0], q[1])), W = [weg(p, { cls: 'service', sub: '' }), weg([0, 500, 100, 500], { cls: 'service', sub: '' })]; ortsbelag(W, ort, K); const b = W.map(w => w.belag); assert.ok(b.includes('asphalt') && b.includes('stein')); assert.equal(W[W.length - 1].belag, undefined);
  const s = { mat: 0, kind: 1, tint: [1, 1, 1] as [number, number, number], half: 1.7, row: 0, wear: 1, rail: 0 }; assert.equal(mitBelag(s, W.find(w => w.belag === 'stein')!, [31, [1, 1, 1]], [1, [1, 1, 1]])!.mat, 31); assert.equal(mitBelag(s, W[W.length - 1], [31, [1, 1, 1]], [1, [1, 1, 1]]), s);
});
test('Rossio nur in Lissabon', () => { const o = (a: number, b: number): [number, number] => [(b + 9.139368) * 86800, (38.713796 - a) * 110574]; assert.equal(rossioplatz(41.9, 12.47, o), null); const r = rossioplatz(38.7138, -9.1394, o)!; assert.equal(r.pts.length, 8); assert.ok(Math.hypot(r.pts[0], r.pts[1]) < 70); });
test('Stufe 0: Stein geht in der Maske vor, der übrige Boden bleibt darunter', () => {
  const m = Uint8Array.from([0, 255, 100]), s = new Uint8ClampedArray(12); s[3] = 255; steinmaske(m, s); assert.deepEqual([...m], [255, 180, 100]); assert.ok(platzstein(29) && platzstein(3) && !platzstein(20) && !platzstein(5) && !platzstein(0));
});
test('Trockene Gegend: der grüne Hang wird gelbbraun, der ebene Park bleibt grün, Grau bleibt grau', () => {
  assert.ok(sommertrocken(-33.42, -70.63) && !sommertrocken(47.8, 13) && !sommertrocken(-34.6, -58.4)); assert.equal(trockenhang(47.8, 13, 2000, u => u * 900), null);
  const h = trockenhang(-33.42, -70.63, 2000, u => u < .5 ? 0 : (u - .5) * 600)!; assert.ok(h(.2, .5) < .05 && h(.8, .5) > .9);
  const w = 64, d = new Uint8ClampedArray(w * w * 4); for (let i = 0; i < w * w; i++) d.set(i % 7 ? [100, 140, 70, 255] : [120, 120, 120, 255], i * 4); strohig(d, w, h, [0, 0, 2000]); const at = (x: number, y: number) => [...d.subarray((y * w + x) * 4, (y * w + x) * 4 + 3)];
  let warm = 0, alle = 0; for (let y = 0; y < w; y++) for (let x = 40; x < w; x++) { const [r, g, b] = at(x, y); if (r === 120 && g === 120) continue; alle++; if (r >= g && g > b) warm++; } assert.ok(warm > alle * .95); const l = at(5, 1); assert.ok(l[1] > l[0]);
});

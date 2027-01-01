import { test } from 'node:test';
import assert from 'node:assert/strict';
import { FAELLE } from '../../src/welt/faelle.ts';
import { freieRinge, netzGischt, netzSturz, netzWand } from '../../src/welt/fallnetz.ts';

const MIT_WAND = FAELLE.filter(e => e.wand && !e.trocken), TROCKEN = FAELLE.filter(e => e.trocken), ort = (e: (typeof FAELLE)[number]) => (la: number, lo: number): [number, number] => [(lo - e.lon) * 111320 * Math.cos(e.lat * Math.PI / 180), -(la - e.lat) * 110950];

test('Lauterbrunnen: Alle fünf Fälle haben ihre senkrechte Wand, und die Schnitte laufen der Reihe nach', () => {
  assert.equal(MIT_WAND.length, 5); for (const e of MIT_WAND) { const P = e.wand!.profil; assert.ok(P.length > 5 && P[0][0] < -100 && P[P.length - 1][0] > 100, e.id); P.forEach((q, i) => { assert.ok(q.length === 5 && q.every(Number.isFinite), e.id); assert.ok(!i || q[0] > P[i - 1][0], e.id); assert.ok(q[4] - q[2] > 200 && q[1] > q[3], `${e.id} bei ${q[0]}: ${q[4] - q[2]} m hoch`); }); }
});

test('Die Wand ist Fels und kein Hang: beim Fall mindestens viermal so hoch wie tief', () => {
  for (const e of MIT_WAND) for (const tier of [0, 1, 2, 3]) { const w = netzWand(e, ort(e), tier).fels, R = [20, 34, 46, 56][tier], Z = R + 3, i = Math.round(-e.wand!.profil[0][0] / (e.wand!.profil[e.wand!.profil.length - 1][0] - e.wand!.profil[0][0]) * (w.pos.length / 3 / Z - 1)), u = i * Z + Math.round(R * .15), o = i * Z + Math.round(R * .94), p = w.pos;
    assert.ok(p.every(Number.isFinite) && w.fall.every(Number.isFinite), e.id); const steil = (p[o * 3 + 1] - p[u * 3 + 1]) / Math.hypot(p[o * 3] - p[u * 3], p[o * 3 + 2] - p[u * 3 + 2]); assert.ok(steil > 4, `${e.id} Stufe ${tier}: ${steil.toFixed(1)}`); assert.ok(w.idx.length / 3 < [3200, 7000, 13000, 19000][tier], `${e.id}: ${w.idx.length / 3} Dreiecke`); }
});

test('Das Wasser fällt vor der Wand, von der Kante bis zum Fuß, und die Gischt steht unten', () => {
  for (const e of MIT_WAND) for (const tier of [0, 1]) { const s = netzSturz(e, ort(e), tier), y = [...s.wasser.pos].filter((_, i) => i % 3 === 1); assert.ok(s.wasser.pos.every(Number.isFinite), e.id); assert.ok(Math.max(...y) - Math.min(...y) > 200, e.id); assert.ok(s.oben[1] - s.unten[1] > 200);
    const l = e.lauf!, o = ort(e), a = o(l[0][0], l[0][1]), b = o(l[l.length - 1][0], l[l.length - 1][1]), d = Math.hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / d, dz = (b[1] - a[1]) / d, quer = (x: number, z: number) => [(x - a[0]) * dx + (z - a[1]) * dz, -(x - a[0]) * dz + (z - a[1]) * dx], w = netzWand(e, o, tier).fels.pos;
    for (let i = 0; i < s.wasser.pos.length; i += 3) { const [u, q] = quer(s.wasser.pos[i], s.wasser.pos[i + 2]), h = s.wasser.pos[i + 1]; if (s.wasser.fall[i / 3 * 4 + 1] < 0 || Math.abs(q) > 4) continue; for (let k = 0; k < w.length; k += 3) { const [wu, wq] = quer(w[k], w[k + 2]); if (Math.abs(wq - q) < 5 && Math.abs(w[k + 1] - h) < 4) assert.ok(u > wu - .6, `${e.id}: Wasser ${(wu - u).toFixed(1)} m im Fels bei ${h.toFixed(0)} m`); } }
    const g = netzGischt(e, s.fuss, tier)!; assert.ok(g.pos.length > 0); }
});

test('Auf dem groben Gelände der Ferne rückt die Wand vor, bis kein Hang vor ihr steht', () => {
  const e = MIT_WAND[0], flach = netzWand(e, ort(e), 1, () => 0), steil = netzWand(e, ort(e), 1, (x) => 1200 - Math.max(0, x + 60) * 1.4); assert.equal(flach.vor, 0); assert.ok(steil.vor > 20 && steil.vor <= 130, String(steil.vor));
});

test('Durch die Wand wächst kein Baum: Streifen ohne Wald auf ihrer ganzen Länge', () => {
  for (const e of MIT_WAND) { const r = freieRinge(e, []); assert.ok(r.length >= e.wand!.profil.length - 1); assert.ok(r.flat().every(p => Math.abs(p[0] - e.lon) < .02 && Math.abs(p[1] - e.lat) < .02), e.id); }
});

test('Talwände ohne Wasser: durchgehend Fels, hoch, im Budget, keine Schneise und kein Baum in der Wand', () => {
  assert.ok(TROCKEN.length >= 8); for (const e of TROCKEN) { const P = e.wand!.profil; P.forEach((q, i) => { assert.ok(q.length === 5 && q.every(Number.isFinite), e.id); assert.ok(!i || q[0] > P[i - 1][0], e.id); assert.ok(q[4] - q[2] > 150 && q[1] > q[3], `${e.id} bei ${q[0]}: ${q[4] - q[2]} m hoch`); });
    assert.equal(freieRinge(e, [[e.lat, e.lon]]).length, P.length - 1, e.id);
    for (const tier of [0, 1, 2, 3]) { const w = netzWand(e, ort(e), tier).fels; assert.ok(w.pos.every(Number.isFinite) && w.fall.every(Number.isFinite), e.id); assert.ok(w.idx.length / 3 < [5000, 12000, 20000, 30000][tier], `${e.id}: ${w.idx.length / 3} Dreiecke`); for (let i = 3; i < w.fall.length; i += 4) assert.equal(w.fall[i], 0); } }
});

import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { decode } from '../../src/lib/geo.ts'; import { tore, STUECK } from '../../src/welt/torweg.ts'; import type { Path } from '../../src/welt/worldgeo.ts';

const M = 111320, C = Math.cos(34.967 * Math.PI / 180), ort = (la: number, lo: number) => ({ x: (lo - 135.7747) * M * C, z: -(la - 34.967) * M });
const weg = (id: string, dreh = false): Path => {
  const c = (JSON.parse(readFileSync('src/lib/classics.json', 'utf8')) as { id: string; pts: string }[]).find(r => r.id === id)!, T = decode(c.pts), k = [...T.d.keys()]; if (dreh) k.reverse();
  const P = k.map(i => ({ ...ort(T.lat[i], T.lon[i]), y: T.ele[i] })), S = [0]; for (let i = 1; i < P.length; i++) S.push(S[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z));
  const total = S[S.length - 1], step = 2, n = Math.floor(total / step) + 1, x = new Float32Array(n), y = new Float32Array(n), z = new Float32Array(n); let j = 0;
  for (let i = 0; i < n; i++) { while (j + 2 < S.length && S[j + 1] < i * step) j++; const w = (i * step - S[j]) / (S[j + 1] - S[j] || 1); x[i] = P[j].x + (P[j + 1].x - P[j].x) * w; y[i] = P[j].y + (P[j + 1].y - P[j].y) * w; z[i] = P[j].z + (P[j + 1].z - P[j].z) * w; }
  return { n, step, total, x, y, z } as unknown as Path;
};
test('Fushimi: lückenlos am Anfang, danach Röhren mit Lücken, keine Tore davor und dahinter', () => {
  const P = weg('fushimi'), l = tore(P, ort, 1.3); console.log(l.length, 'Stücke, erstes bei', l[0].d.toFixed(0), 'm, letztes bei', l[l.length - 1].d.toFixed(0), 'm');
  assert.ok(l.length > 600 && l.length < 1500); assert.ok(l[0].d > 335 && l[0].d < 370); assert.ok(l[l.length - 1].d < 4330);
  const vorn = l.filter(t => t.d < 445); for (let i = 1; i < vorn.length; i++) assert.ok(vorn[i].d - vorn[i - 1].d < STUECK * 1.6, `Lücke bei ${vorn[i].d}`);
  for (let i = 1; i < l.length; i++) for (let k = 0; k < i; k++) if (l[i].d - l[k].d > 8) assert.ok(Math.hypot(l[i].x - l[k].x, l[i].z - l[k].z) > STUECK * .6, `zwei Stücke ineinander: ${l[i].d.toFixed(0)} und ${l[k].d.toFixed(0)}`);
});
test('Rückwärts gelaufen stehen die Tore an denselben Stellen, woanders gar keine', () => {
  const a = tore(weg('fushimi'), ort, 1.3), b = tore(weg('fushimi', true), ort, 1.3); assert.ok(Math.abs(a.length - b.length) < a.length * .06, `${a.length} und ${b.length}`);
  let fern = 0; for (const t of b) if (!a.some(q => Math.hypot(q.x - t.x, q.z - t.z) < 3)) fern++; assert.ok(fern < b.length * .06, `${fern} an anderer Stelle`);
  assert.equal(tore(weg('gion'), ort, 1.3).length, 0);
});
if (process.env.ZEIG) for (const dreh of [false, true]) { const l = tore(weg('fushimi', dreh), ort, 1.3); let a = l[0].d, s = ''; for (let i = 1; i <= l.length; i++) if (i === l.length || l[i].d - l[i - 1].d > 4) { s += `${a.toFixed(0)}+${(l[i - 1].d - a + 2.4).toFixed(0)} `; a = l[i]?.d; } console.log(s); }

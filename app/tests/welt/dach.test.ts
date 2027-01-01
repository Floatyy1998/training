// Dachflächen: jede Ecke kennt ihre Höhe zwischen Traufe und First, und die Rußflächen um Schornsteine liegen auf den Ziegeln, mit demselben Bild und in beiden Hälften des Hauses
import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { baue, plan, sammler, type Haus } from '../../src/welt/worldkitbau.ts';

const lies = (k: string) => plan(JSON.parse(readFileSync(new URL('../../public/models/bau/' + k + '.json', import.meta.url), 'utf8')));
for (const k of ['mitteleuropa', 'alpen', 'fachwerk', 'welt', 'venedig', 'paris', 'mittelmeer']) test(`Dach ${k}: Nähe zum First und Ruß`, () => {
  const p = lies(k); let flecken = 0; for (let i = 0; i < 60; i++) { const H: Haus = { ring: [0, 0, 11, 0, 11, -10, 0, -10], y: 0, h: 9, saat: 100 + i * 37, stufe: 0, vorn: [5, 5], tief: .3 }, o = sammler(p, []), q = sammler(p, [], 'nah'); baue(p, H, o); baue(p, H, q);
    o.daecher.forEach((d, m) => { let oben = -1e9, unten = 1e9; const N = d.immer; for (let e = 0; e < N.pos.length / 3; e++) if (N.aux[e * 4] === 0 && N.norm[e * 3 + 1] > .05 && N.norm[e * 3 + 1] < .995) { oben = Math.max(oben, N.pos[e * 3 + 1]); unten = Math.min(unten, N.pos[e * 3 + 1]); }
      for (const n of [d.immer, d.nah]) for (let e = 0; e < n.pos.length / 3; e++) { const a = n.aux[e * 4 + 1], ny = n.norm[e * 3 + 1]; if (n.aux[e * 4] !== 0 || ny > .995 || ny < .05) continue; assert.ok(a >= 0 && a <= 1, `Wert ${a}`); assert.ok(Math.abs(unten + a * Math.max(.05, oben - unten) - n.pos[e * 3 + 1]) < .06, `Höhe ${n.pos[e * 3 + 1]} statt ${unten + a * (oben - unten)}`); }
      // Rußflächen: schräge Deckung im nahen Netz. Jede Ecke liegt 1 bis 4 cm über einem Dreieck der Dachfläche und zeigt dieselbe Stelle der Kachel
      const R = d.nah; for (let e = 0; e < R.pos.length / 3; e++) { if (R.aux[e * 4] !== 0 || R.norm[e * 3 + 1] > .995 || R.norm[e * 3 + 1] < .05) continue; flecken++; const [x, y, z] = R.pos.slice(e * 3, e * 3 + 3); let gut = false;
        for (let t = 0; t < N.idx.length && !gut; t += 3) { const [a, b, c] = [0, 1, 2].map(v => N.idx[t + v]); if (N.aux[a * 4] !== 0) continue; const X = (v: number) => N.pos[v * 3], Z = (v: number) => N.pos[v * 3 + 2], det = (Z(b) - Z(c)) * (X(a) - X(c)) + (X(c) - X(b)) * (Z(a) - Z(c)); if (Math.abs(det) < 1e-6) continue; const u = ((Z(b) - Z(c)) * (x - X(c)) + (X(c) - X(b)) * (z - Z(c))) / det, v = ((Z(c) - Z(a)) * (x - X(c)) + (X(a) - X(c)) * (z - Z(c))) / det, w = 1 - u - v; if (Math.min(u, v, w) < -.001) continue; const m = (l: number[], g: number, s: number) => l[a * g + s] * u + l[b * g + s] * v + l[c * g + s] * w; gut = Math.abs(y - m(N.pos, 3, 1) - .02) < .015 && Math.abs(R.uv[e * 2] - m(N.uv, 2, 0)) < .02 && Math.abs(R.uv[e * 2 + 1] - m(N.uv, 2, 1)) < .02; }
        assert.ok(gut, `Ruß bei ${x.toFixed(2)}/${y.toFixed(2)}/${z.toFixed(2)} liegt nicht auf dem Dach`); }
      assert.deepEqual(q.daecher[m].nah.pos, d.nah.pos); }); }
  if (['mitteleuropa', 'fachwerk', 'welt'].includes(k)) assert.ok(flecken > 20, `nur ${flecken} Ecken Ruß`); console.log(k, flecken / 16, 'Rußflächen auf 60 Dächern'); });

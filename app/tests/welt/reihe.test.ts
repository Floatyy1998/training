// Freunde nebeneinander in der 3D-Welt: niemand steckt im anderen, Spuren wechseln ruhig, Namensschilder verdecken sich nicht
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ENG, reihen, schilder, type Mitfahrer, type Rang } from '../../src/welt/worldlebenreihe.ts';

const frei = (rs: Mitfahrer[], m: Map<string, Rang>, sport: 'bike' | 'run', wo: string) => { for (const a of rs) for (const b of rs) if (a.id < b.id) { const p = m.get(a.id)!, q = m.get(b.id)!, quer = Math.abs(p.seite - q.seite), lang = Math.abs(a.d - p.zurueck - b.d + q.zurueck); assert.ok(quer >= ENG[sport].quer - .03 || lang >= ENG[sport].reihe - .03, `${wo}: ${a.id} und ${b.id} quer ${quer.toFixed(2)} längs ${lang.toFixed(2)}`); } };
for (const sport of ['run', 'bike'] as const) test(`${sport}: zwei und vier an derselben Stelle, 20 cm bis 5 m, breite und enge Wege`, () => {
  for (const breit of [6, 2, 1.5, 1.1]) for (const n of [2, 3, 4, 6]) for (const ab of [.2, .5, 1, 1.7, 2.5, 5]) { const rs = Array.from({ length: n }, (_, i) => ({ id: 'abcdef'[i], d: 100 + i * ab, v: 3, links: breit, rechts: breit })), m = reihen(rs, sport); frei(rs, m, sport, `Weg ${breit} m, ${n} mit ${ab} m`); for (const r of rs) { const s = m.get(r.id)!.seite; assert.ok(s <= breit && s >= -breit, 'neben dem Weg'); } }
});
test('Allein bleibt man rechts, wer überholt, zieht links vorbei und kommt zurück', () => {
  let vor: Map<string, Rang> | undefined; const spuren: number[] = []; for (let t = 0; t < 40; t += .1) { const rs = [{ id: 'a', d: 100 + t * 3, v: 3, links: 5, rechts: 5 }, { id: 'b', d: 80 + t * 4, v: 4, links: 5, rechts: 5 }]; vor = reihen(rs, 'run', vor); assert.equal(vor.get('a')!.spur, 0); const s = vor.get('b')!.spur; if (spuren[spuren.length - 1] !== s) spuren.push(s); } assert.deepEqual(spuren, [0, 1, 0]);
});
test('Schwankt das Tempo, wechselt niemand die Spur', () => { let vor: Map<string, Rang> | undefined, wechsel = 0; for (let i = 0; i < 300; i++) { const rs = ['a', 'b', 'c', 'd'].map((id, k) => ({ id, d: 100 + i * .3 + k * .6, v: 3 + Math.sin(i * 1.7 + k * 2) * .6, links: 3, rechts: 3 })), n = reihen(rs, 'run', vor); if (vor) for (const [id, r] of n) if (vor.get(id)!.spur !== r.spur) wechsel++; vor = n; } assert.equal(wechsel, 0); });
test('Namensschilder verdecken sich nicht', () => { const l = [0, 1, 2, 3].map(i => ({ x: 500 + i * 20, y: 300 + i * 3, b: 90, h: 22, fern: 5 + i })), h = schilder(l); assert.equal(h[0], 0); for (let i = 0; i < 4; i++) for (let j = 0; j < i; j++) assert.ok(Math.abs(l[i].y - h[i] - l[j].y + h[j]) >= 22 || Math.abs(l[i].x - l[j].x) >= 90); });

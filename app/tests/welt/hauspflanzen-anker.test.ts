// Pflanzen an Häusern: jeder Anker am Teil kommt mit Ort, Größe und Drehung in der nahen Lieferung an, Teile der Bausätze nennen nur bekannte Arten
import assert from 'node:assert/strict';
import test from 'node:test';
import { readdirSync, readFileSync } from 'node:fs';
import { baueNah, plan, type Haus, type Info } from '../../src/welt/worldkitbau.ts';
import { HAUSPFLANZEN, HAUSPFLANZE_ZAHLEN } from '../../src/welt/hauspflanzen.ts';

const D = new URL('../../public/models/bau/', import.meta.url), lies = (k: string): Info => JSON.parse(readFileSync(new URL(k + '.json', D), 'utf8'));
test('Anker wandern mit ihrem Teil in die Welt', () => {
  const i = lies('mitteleuropa'); for (const t of i.teile) if (t.rolle === 'og') t.pflanzen = [['kasten_rot', .5, 1, .1, 1, 0], ['kugel', 0, 0, .3, 1, 90], ['gibt_es_nicht', 0, 0, 0, 1, 0]];
  const p = plan(i), h: Haus = { ring: [0, 0, 11, 0, 11, -10, 0, -10], y: 5, h: 9, saat: 7, stufe: 0, vorn: [5, 5], tief: .3 }, { g, transfer } = baueNah(p, [{ h, n: 0, laeden: [] }], []), F = g!.pflanzen!;
  let k = 0; for (const t of g!.teile) { if (!p.T[t.i].pflanzen) continue; for (let s = 0; s < t.lage.length; s += 16) { const M = t.lage.subarray(s, s + 16); for (const [nr, x, y, z, w] of [[4, .5, 1, .1, 0], [3, 0, 0, .3, Math.PI / 2]]) { const q = F.subarray(k, k += HAUSPFLANZE_ZAHLEN), o = [0, 1, 2].map(r => M[r] * x + M[4 + r] * y + M[8 + r] * z + M[12 + r]), b = Math.hypot(M[0], M[2]); assert.equal(q[0], nr); o.forEach((v, r) => assert.ok(Math.abs(v - q[1 + r]) < 1e-3)); assert.ok(Math.abs(q[4] - (nr === 4 ? b : 1)) < 1e-4);
    /* Drehung: die Schauseite (z) der Pflanze zeigt aus der Wand, bei 90 Grad an ihr entlang */ const aus = [Math.sin(q[5] - w), Math.cos(q[5] - w)], l = Math.hypot(M[8], M[10]); assert.ok(aus[0] * M[8] / l + aus[1] * M[10] / l > .999); } } }
  assert.equal(k, F.length); assert.ok(k > 0 && transfer.includes(F.buffer as ArrayBuffer)); });
test('Bausätze nennen nur bekannte Pflanzen', () => { for (const f of readdirSync(D)) { if (!/^[a-z_0-9]+\.json$/.test(f)) continue; const i = JSON.parse(readFileSync(new URL(f, D), 'utf8')); if (!i.regeln) continue; for (const t of i.teile) for (const q of t.pflanzen ?? []) assert.ok(HAUSPFLANZEN.includes(q[0]), `${f} ${t.name}: ${q[0]}`); } });

// Öffentliche Bauten (wuerde.ts) an allen Bausätzen: keine Läden, nichts Wohnliches, ruhiges Raster, ein Eingang in der Mitte
import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { baue, plan, sammler, zufall, type Haus } from '../../src/welt/worldkitbau.ts';
import { istOeffentlich, wuerde } from '../../src/welt/wuerde.ts';

const D = new URL('../../public/models/bau/', import.meta.url), lies = (k: string) => plan(JSON.parse(readFileSync(new URL(k + '.json', D), 'utf8')));
const KITS = Object.keys(JSON.parse(readFileSync(new URL('index.json', D), 'utf8')) as object).filter(k => !process.env.BAUSATZ || process.env.BAUSATZ.split(',').includes(k)), r = zufall(23);
const HAEUSER = Array.from({ length: 12 }, () => { const w = 9 + r() * 26, d = 9 + r() * 10; return { ring: [0, 0, w, 0, w, -d, 0, -d], y: 0, h: 6 + r() * 12, saat: Math.floor(r() * 1e9), stufe: 0, vorn: [w / 2, 5], frei: 6, laden: 1, art: 'kultur', tief: .3 } as unknown as Haus & { ring: number[] }; });

test('nur öffentliche Nutzungen ändern den Bausatz', () => { const p = lies('mitteleuropa'); for (const a of [undefined, 'handel', 'gewerbe', 'sport'] as const) assert.equal(wuerde(p, a), p); for (const a of ['sakral', 'kultur', 'amt', 'bildung', 'krankenhaus', 'bahn', 'burg'] as const) { assert.ok(istOeffentlich(a)); const q = wuerde(p, a); assert.notEqual(q, p); assert.equal(wuerde(q, a), q); assert.equal(q.T, p.T); } });
for (const k of KITS) test(`öffentlich ${k}`, () => { const p = lies(k), T = p.T, hatTuer = (p.nach.eg ?? []).some(i => T[i].art === 'tuer' && !T[i].wasser); let ohne = 0, mitte = 0, bunt = 0, reihen = 0;
  for (const h of HAEUSER) { const o = sammler(p, [], 'alles'); o.tueren = []; baue(p, h, o); const w = h.ring[2], je = new Map<number, Set<number>>();
    o.teile.forEach((l, i) => { if (!l.length) return; const t = T[i], n = `${k}: ${t.name}`; if (t.rolle === 'eg') assert.ok(!['laden', 'tor', 'automat', 'neben'].includes(t.art ?? ''), n); if (t.rolle === 'anbau') assert.ok(t.platz === 'rand' && t.dehnen, n); if (t.rolle === 'dach') assert.ok(!/tank|klima|antenne|schuessel|solar|leine|luefter|tinaco/.test(t.name), n); assert.ok((t.rolle === 'eg' || !t.balkon) && !['erker', 'arkade'].includes(t.rolle), n); if (t.rolle === 'lauf') assert.ok(!/balkon|vordach|eisen|_gas|schild|stufe/.test(t.name), n);
      if (t.rolle === 'og') for (let q = 0; q < l.length; q += 25) if (l[q + 10] > .99 && Math.abs(l[q + 14]) < .6) { const y = Math.round((l[q + 13] - (t.sitz ?? 0)) * 2); (je.get(y) ?? je.set(y, new Set()).get(y)!).add(i); } });
    for (const s of je.values()) { reihen++; if (s.size > 1) bunt++; }
    const vorn: number[][] = []; o.teile.forEach((l, i) => { if (T[i].rolle === 'eg' && T[i].art === 'tuer') for (let q = 0; q < l.length; q += 25) if (l[q + 10] > .99 && Math.abs(l[q + 14]) < .6) vorn.push([l[q + 12]]); }); assert.ok(vorn.length <= 1, `${vorn.length} Türen an der Schauseite`); if (!vorn.length) ohne++; else if (Math.abs(vorn[0][0] - w / 2) < .3) mitte++; }
  console.log(`${k}: Eingang mittig ${mitte}, ohne ${ohne} von ${HAEUSER.length}, gemischte Geschosse ${bunt}/${reihen}`);
  if (hatTuer) { assert.ok(ohne <= 1, `${ohne} Häuser ohne Eingang`); assert.equal(mitte + ohne, HAEUSER.length); } assert.ok(bunt <= reihen * .1, `gemischt ${bunt}/${reihen}`); });

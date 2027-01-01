import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import type { TierPlan } from '../../src/welt/tiere/tiere.ts';

// Fellzeichnungen von Lama und Alpaka: jede Variante zeigt auf vorhandene Farbbilder, und die Herde ist so gemischt wie echte Herden
const DIR = 'public/models/tiere/', plan = (art: string) => JSON.parse(readFileSync(DIR + art + '.json', 'utf8')) as TierPlan, ARTEN = ['maske', 'blesse', 'vorn', 'hinten', 'wild', 'kappe', 'flecken'];
for (const [art, von, bis] of [['lama', .4, .55], ['alpaka', .1, .25]] as const) test(`${art}: Zeichnungen vollständig, ${von * 100} bis ${bis * 100} % der Herde gezeichnet`, () => {
  const vs = plan(art).varianten, ids = new Set<string>(); let alle = 0, bunt = 0;
  for (const v of vs) { assert.match(v.id, /^[a-z]{3,16}$/, v.id); assert.ok(!ids.has(v.id), 'doppelt: ' + v.id); ids.add(v.id); for (const f of v.muster ? [v.farbe, v.muster.zweit] : [v.farbe]) { assert.ok(existsSync(DIR + f), f); assert.ok(existsSync(DIR + f.replace(/\.webp$/, '.h.webp')), f + ' halb'); }
    if (v.muster) { assert.ok(ARTEN.includes(v.muster.art), v.muster.art); assert.notEqual(v.muster.zweit, v.farbe); assert.ok(v.muster.form === undefined || v.muster.form >= 0 && v.muster.form <= 1, 'form ' + v.id); } alle += v.haeufig ?? 1; if (v.muster || v.gemalt) bunt += v.haeufig ?? 1; }
  assert.ok(bunt / alle >= von && bunt / alle <= bis, `${(bunt / alle * 100).toFixed(0)} % gezeichnet`);
  const g = vs.filter(v => v.gemalt); assert.ok(g.length >= 6, 'nur ' + g.length + ' gemalte Zeichnungen'); assert.ok(!vs.some(v => v.muster), 'Lamas und Alpakas haben gemalte Fellbilder, keine zur Laufzeit gemischten'); assert.ok(plan(art).fell?.fein, 'feine Wolle');
});

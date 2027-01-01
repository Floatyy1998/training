// Wassermaterialien (worldwater.ts): Die Liste der lebenden Materialien wächst nicht mit jeder Kachel, und eine neue Grafikstufe fasst keine gelöschten an
import assert from 'node:assert/strict'; import { test } from 'node:test'; import { Texture, Vector3 } from 'three'; import { water, type WaterMaps } from '../../src/welt/worldwater.ts';

const bilder = (): WaterMaps => Object.fromEntries(['a', 'b', 'gust', 'foam', 'bed'].map(k => [k, new Texture()])) as unknown as WaterMaps;

test('Gelöschte Wasserflächen fallen aus der Liste, set() fasst sie nicht mehr an', () => {
  const w = water({ tier: 2, maps: bilder(), sun: new Vector3(0, 1, 0) }), lebt = w.make();
  for (let i = 0; i < 200; i++) w.make().dispose();
  assert.equal(w.zahl, 1, 'nur das lebende Material bleibt');
  const tot = w.make(), v = [lebt.version, tot.version]; tot.dispose(); w.set({ tier: 1 });
  assert.equal(lebt.defines!.W_TIER, 1, 'das lebende bekommt die neue Stufe'); assert.ok(lebt.version > v[0]); assert.equal(tot.defines!.W_TIER, 2, 'das gelöschte bleibt, wie es war'); assert.equal(tot.version, v[1]);
  let frei = 0; lebt.addEventListener('dispose', () => frei++); w.make(); w.dispose(); assert.equal(frei, 1); assert.equal(w.zahl, 0);
});

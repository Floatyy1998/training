import test from 'node:test'; import assert from 'node:assert/strict'; import { governor, type Tier } from '../../src/welt/worldtier.ts';
/** Spielt Bilder ab: takt und arbeit in ms, abhängig von der Stufe. Gibt die Stufe am Ende zurück */
const lauf = (sek: number, takt: (t: Tier, i: number) => number, arbeit?: (t: Tier) => number, start: Tier = 3) => { const g = governor(start, 3, () => { }); let ms = 0; for (let i = 0; ms < sek * 1000; i++) { const d = takt(g.tier, i); ms += d; g.frame(d, arbeit?.(g.tier)); } return g.tier; };
const zittern = (i: number, s: number) => s * Math.sin(i * 2.399) * Math.cos(i * 1.3);
test('Stromsparmodus oder Bildschirm mit 30 Hz: gleichmäßige 33 ms bei wenig Arbeit ändern nichts', () => { assert.equal(lauf(120, (_, i) => 33.3 + zittern(i, .8), () => 9), 3); assert.equal(lauf(120, () => 33.3, () => 16), 3); });
test('Bremst der Browser auf 20 oder 24 Bilder, bleibt die Stufe ebenso', () => { assert.equal(lauf(120, () => 50, () => 12), 3); assert.equal(lauf(120, () => 41.7, () => 12), 3); });
test('Ist das Gerät wirklich zu langsam, geht es herunter, bis es passt', () => {
  assert.equal(lauf(120, (t, i) => [14, 22, 33, 48][t] + zittern(i, 5), t => [12, 20, 31, 46][t]), 1);
  /* 60 Hz mit Warten auf den Bildschirm: 20 ms Arbeit ergeben saubere 33,3 ms. Der Takt allein sähe aus wie eine Bremse */ assert.equal(lauf(120, t => [16.7, 16.7, 33.3, 33.3][t], t => [6, 12, 20, 28][t]), 1);
});
test('Ist die Arbeit unbekannt, zählt wie bisher nur der Takt', () => assert.equal(lauf(60, () => 33.3), 0));
test('Fällt mitten in der Fahrt echte Last an, wird das trotz früherer Ruhe erkannt', () => { const g = governor(3, 3, () => { }); for (let i = 0; i < 600; i++) g.frame(33.3, 8); assert.equal(g.tier, 3); for (let i = 0; i < 400; i++) g.frame(50, 47); assert.ok(g.tier < 3); });

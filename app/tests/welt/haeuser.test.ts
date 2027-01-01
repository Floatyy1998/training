import { test } from 'node:test'; import assert from 'node:assert/strict';
import { ergaenze, finde, halbe, nummer, rechteck, saeubere, verzeichnis } from '../../src/welt/worldhaeuser.ts';

test('Gebäudekarte: Nummer einer Kachel nach der Beschreibung von PMTiles', () => { assert.equal(nummer(0, 0, 0), 0); assert.deepEqual([nummer(1, 0, 0), nummer(1, 0, 1), nummer(1, 1, 1), nummer(1, 1, 0)], [1, 2, 3, 4]); assert.equal(nummer(2, 0, 0), 5);
  // Alle Kacheln einer Stufe haben verschiedene Nummern, Nachbarn auf der Kurve liegen nebeneinander
  const n = new Map<number, [number, number]>(); for (let x = 0; x < 16; x++) for (let y = 0; y < 16; y++) n.set(nummer(4, x, y), [x, y]); assert.equal(n.size, 256); const l = [...n].sort((a, b) => a[0] - b[0]); assert.equal(l[0][0], 85); assert.equal(l[255][0], 340); for (let i = 1; i < 256; i++) assert.equal(Math.abs(l[i][1][0] - l[i - 1][1][0]) + Math.abs(l[i][1][1] - l[i - 1][1][1]), 1); });
test('Gebäudekarte: Verzeichnis lesen und Einträge finden', () => { // drei Einträge: 5 (2 Kacheln), 10 (Verweis auf ein Blatt), 300
  const v = verzeichnis(Uint8Array.from([3, 5, 5, 162, 2, 2, 0, 1, 100, 50, 7, 1, 0, 201, 1])); assert.deepEqual(v.map(q => [q.id, q.lauf, q.lang, q.ab]), [[5, 2, 100, 0], [10, 0, 50, 100], [300, 1, 7, 200]]);
  assert.equal(finde(v, 4), null); assert.equal(finde(v, 6)?.id, 5); assert.equal(finde(v, 7), null); assert.equal(finde(v, 200)?.id, 10); assert.equal(finde(v, 300)?.id, 300); assert.equal(finde(v, 301), null); });
const F = (r: [number, number][]) => { let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return Math.abs(s / 2); };
test('Ergänzte Häuser: wellige Umrisse werden gerade, die Fläche bleibt', () => { const w: [number, number][] = [[0, 0], [6, .4], [12, 0], [12.3, 4], [12, 8], [6, 7.7], [0, 8], [-.2, 4]], [r] = saeubere(w, true); assert.equal(r.length, 4); assert.ok(Math.abs(F(r) - F(w)) < 3); });
test('Ergänzte Häuser: ein großer Fleck wird in Grundstücke geteilt, ein Betrieb nicht', () => { const g: [number, number][] = [[0, 0], [60, 0], [60, 30], [0, 30]], t = saeubere(g, true); assert.ok(t.length >= 7 && t.length <= 13, String(t.length)); assert.ok(Math.abs(t.reduce((s, q) => s + F(q), 0) - 1800) < 1); for (const q of t) { const k = rechteck(q)!; assert.ok(k.b1 - k.b0 > 6); } assert.equal(saeubere(g, false).length, 1); assert.equal(saeubere([[0, 0], [3, 0], [3, 3], [0, 3]], true).length, 0); });
test('Halbebene schneidet genau', () => { assert.equal(F(halbe([[0, 0], [10, 0], [10, 10], [0, 10]], 1, 0, 4)), 60); assert.equal(halbe([[0, 0], [1, 0], [1, 1]], 1, 0, 5).length, 0); });
// NY2:
test('Ergänzte Häuser: am Strand baut der Rechner keine Häuserblöcke', () => {
  const f = (properties: object, x0: number, y0: number, x1: number, y1: number) => ({ type: 3, properties, loadGeometry: () => [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]].map(([x, y]) => ({ x, y }))] }), schicht = (...l: object[]) => ({ length: l.length, extent: 4096, feature: (i: number) => l[i] });
  const mehr = { layers: { building: schicht(f({}, 1000, 1000, 1060, 1040), f({}, 3000, 1000, 3060, 1040)) } } as never, karte = (subclass: string) => ({ layers: { landcover: schicht(f({ class: 'sand', subclass }, 500, 500, 2000, 2000)) } }) as never, links = (s: string) => ergaenze(karte(s), mehr, 2250).filter(q => q.outer[0][0] < 2000).length;
  assert.equal(links('beach'), 0); assert.ok(links('sand') > 0, 'in der Wüste stehen Häuser auf Sand'); assert.ok(ergaenze(karte('beach'), mehr, 2250).length > 0);
});

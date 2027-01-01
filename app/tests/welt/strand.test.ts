import test from 'node:test'; import assert from 'node:assert/strict';
import { strandwege, zumSand } from '../../src/welt/worldstrand.ts'; import { rulesOf, specOf, type Way } from '../../src/welt/worldroads.ts';
const weg = (cls: string, sub: string, pts: number[], mehr: Partial<Way> = {}): Way => ({ cls, sub, service: '', unpaved: false, paved: false, bridge: false, oneway: false, ramp: false, area: false, pts: Float32Array.from(pts), holes: [], ...mehr });
const SAND = [[[0, 0, 600, 0, 600, 60, 0, 60]]], strasse = () => weg('secondary', '', [0, 130, 600, 130], { town: true });
test('Fußweg am Stadtstrand wird zur Promenade aus Platten', () => {
  const w = weg('path', 'footway', [10, 75, 590, 80]), l = [strasse(), w]; assert.equal(strandwege(l, SAND, () => false), 1); assert.equal(w.strand, true);
  const R = rulesOf(14, 35.16, 129.16), s = specOf(w, R, 0)!; assert.equal(s.mat, R.square); assert.equal(s.kind, 0); assert.ok(s.half >= 3 && s.half <= 4);
  assert.notEqual(specOf({ ...w, strand: undefined }, R, 0)!.mat, R.square); });
test('Kein Ort, quer über den Sand, Kies laut Karte oder weit weg: bleibt, wie es ist', () => {
  const f = (w: Way, ort = true) => strandwege(ort ? [strasse(), w] : [w], SAND, () => false);
  assert.equal(f(weg('path', 'footway', [10, 75, 590, 80]), false), 0); assert.equal(f(weg('path', 'footway', [300, 5, 300, 80])), 0); assert.equal(f(weg('path', 'footway', [10, 75, 590, 80], { unpaved: true })), 0); assert.equal(f(weg('path', 'footway', [10, 125, 590, 125])), 0); });
test('Abstand zum Sand', () => { assert.equal(zumSand(SAND, 300, 30, 40), 0); assert.ok(Math.abs(zumSand(SAND, 300, 75, 40) - 15) < 1e-6); assert.equal(zumSand(SAND, 300, 400, 40), 40); });

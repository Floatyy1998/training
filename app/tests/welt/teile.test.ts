import { test } from 'node:test';
import assert from 'node:assert/strict';
import { gestalt, ordne, type Teil } from '../../src/welt/worldteile.ts';

const E = 4096, SEITE = 4096; // ein Punkt ist ein Meter
const kasten = (x: number, y: number, b: number, t: number, h: number, min = 0): Teil => ({ outer: [[x, y], [x + b, y], [x + b, y + t], [x, y + t]], holes: [], e: E, h, min, known: true });

test('Gestapelte Teile werden ein Haus mit der größten Höhe', () => {
  const r = ordne([kasten(100, 100, 30, 30, 7), kasten(100, 100, 30, 30, 16, 14), kasten(100, 100, 30, 29, 18, 15)], SEITE);
  assert.equal(r.length, 1); assert.equal(r[0].h, 18); assert.equal(r[0].min, 0);
});

test('Was im größeren Haus steckt, fällt weg, ein Turm darüber bleibt', () => {
  const r = ordne([kasten(100, 100, 40, 40, 15), kasten(110, 110, 8, 8, 12), kasten(125, 125, 12, 12, 40, 15)], SEITE);
  assert.deepEqual(r.map(q => q.h).sort(), [15, 40]); assert.ok(r.every(q => q.min === 0));
});

test('Ein Haus im Innenhof bleibt', () => {
  const hof = kasten(100, 100, 60, 60, 20); hof.holes = [[[115, 115], [145, 115], [145, 145], [115, 145]]];
  assert.equal(ordne([hof, kasten(125, 125, 10, 10, 5)], SEITE).length, 2);
});

test('Dächer auf Stützen und Nachbarn mit gemeinsamer Wand', () => {
  assert.equal(ordne([kasten(100, 100, 30, 20, 8, 6)], SEITE).length, 0);
  assert.equal(ordne([kasten(100, 100, 10, 12, 9), kasten(110, 100, 10, 12, 9), kasten(120, 100, 10, 12, 9)], SEITE).length, 3);
});

test('Schmal und hoch ist kein Wohnhaus', () => {
  assert.equal(gestalt(5, 5, 30, .8, false), 'turm'); assert.equal(gestalt(2, 2, 27, .8, false), 'weg');
  assert.equal(gestalt(5, 13, 19, .8, false), 'haus', 'Grachtenhaus'); assert.equal(gestalt(4.5, 11, 30, .9, true), 'haus', 'schmales Haus in Tokio');
  assert.equal(gestalt(8, 9, 12, 0, false), 'haus'); assert.equal(gestalt(5, 6, 6, 0, false), 'haus', 'Gartenhaus');
});

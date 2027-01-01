import test from 'node:test'; import assert from 'node:assert/strict'; import { innen } from '../../src/welt/unterstrassen.ts';
test('Ausgeschnitten wird nur, was samt Nachbarn unter der Straße liegt', () => {
  const b = 9, h = 7, d = new Uint8Array(b * h); for (let y = 1; y < 6; y++) for (let x = 2; x < 7; x++) d[y * b + x] = 255; d[3 * b + 6] = 120; // eine halb bedeckte Kante
  const q = innen(d, b, h), an = (x: number, y: number) => q[y * b + x];
  assert.equal(an(4, 3), 1); assert.equal(an(3, 2), 1); assert.equal(an(2, 3), 0, 'Rand links bleibt Gelände'); assert.equal(an(4, 1), 0, 'Rand oben bleibt Gelände'); assert.equal(an(5, 3), 0, 'neben der halben Kante bleibt Gelände'); assert.equal(an(0, 0), 0);
  let n = 0; for (const v of q) n += v; assert.equal(n, 6);
});
test('Eine schmale Gasse unter drei Bildpunkten wird nicht ausgeschnitten', () => { const d = new Uint8Array(49); for (let y = 0; y < 7; y++) d[y * 7 + 3] = d[y * 7 + 4] = 255; assert.ok(innen(d, 7, 7).every(v => v === 0)); });

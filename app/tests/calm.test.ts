import test from 'node:test'; import assert from 'node:assert/strict';
import { Calm, CALM_S } from '../src/lib/calm.ts';

test('Ruhige Watt-Anzeige: Schwanken um ±5 W verschwindet, ein Wechsel ist nach zwei Sekunden ganz da', () => {
  const c = new Calm(); assert.equal(c.value, null);
  // Viermal je Sekunde, um 150 W pendelnd
  let aus: number[] = []; for (let i = 0; i < 40; i++) { c.add(i / 4, 150 + [5, -4, 3, -5, 4, -3][i % 6]); if (i >= 8) aus.push(c.value!); }
  assert.ok(aus.every(w => Math.abs(w - 150) <= 2), aus.join());
  // Sprung auf 250 W: sofort sichtbar unterwegs, nach CALM_S Sekunden ganz
  const t0 = 10; c.add(t0, 250); assert.ok(c.value! > 155 && c.value! < 250);
  for (let i = 1; i <= 4 * CALM_S + 1; i++) c.add(t0 + i / 4, 250); assert.equal(c.value, 250);
  // Ohne Wert (keine festen Watt) ist die Anzeige sofort leer
  c.add(20, null); assert.equal(c.value, null);
});

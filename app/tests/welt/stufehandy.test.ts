// Handys und Tablets bekommen höchstens „Mittel", auch wenn früher eine höhere Stufe gewählt war (iPhone 17 Pro Max stürzt auf „Hoch" ab)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mobil, tierChoice, topTier } from '../../src/welt/worldtier.ts';

const als = (userAgent: string, maxTouchPoints: number, wahl: string | null, tu: () => void) => {
  const nav = Object.getOwnPropertyDescriptor(globalThis, 'navigator'), ls = Object.getOwnPropertyDescriptor(globalThis, 'localStorage');
  Object.defineProperty(globalThis, 'navigator', { value: { userAgent, maxTouchPoints }, configurable: true });
  Object.defineProperty(globalThis, 'localStorage', { value: { getItem: () => wahl, setItem() { }, removeItem() { } }, configurable: true });
  try { tu(); } finally { if (nav) Object.defineProperty(globalThis, 'navigator', nav); else delete (globalThis as { navigator?: unknown }).navigator; if (ls) Object.defineProperty(globalThis, 'localStorage', ls); else delete (globalThis as { localStorage?: unknown }).localStorage; }
};
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.0 Mobile/15E148 Safari/604.1', IPAD = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.0 Safari/605.1.15', PC = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36';

test('Handy und Tablet höchstens Mittel, Computer bis Ultra', () => { assert.equal(topTier(true), 1); assert.equal(topTier(false), 3); });
test('iPhone mit gespeicherter Wahl Hoch oder Ultra öffnet auf Mittel', () => { for (const w of ['2', '3']) als(IPHONE, 5, w, () => { assert.equal(mobil(), true); assert.equal(tierChoice(), 1); }); });
test('iPhone behält Sparsam, Mittel und Automatisch', () => { als(IPHONE, 5, '0', () => assert.equal(tierChoice(), 0)); als(IPHONE, 5, '1', () => assert.equal(tierChoice(), 1)); als(IPHONE, 5, null, () => assert.equal(tierChoice(), 'auto')); });
test('iPad, das sich als Mac ausgibt, zählt als Tablet', () => als(IPAD, 5, '3', () => { assert.equal(mobil(), true); assert.equal(tierChoice(), 1); }));
test('Computer behält Hoch und Ultra, auch ein Mac ohne Berührung', () => { als(PC, 0, '3', () => { assert.equal(mobil(), false); assert.equal(tierChoice(), 3); }); als(IPAD, 0, '2', () => assert.equal(tierChoice(), 2)); });

test('Puls: kurze Aussetzer zwischen zwei Messungen werden geschlossen, lange und der Rand nicht', async () => {
  const { fillHr } = await import('../../src/lib/metrics.ts');
  assert.deepEqual(fillHr([0, 0, 150, 0, 0, 152, 0, 0, 0, 0, 155, 0], 3), [0, 0, 150, 150, 150, 152, 0, 0, 0, 0, 155, 0]);
  assert.deepEqual(fillHr([150, 0, 151, 0, 152], 1), [150, 150, 151, 151, 152]); assert.deepEqual(fillHr([], 5), []); assert.deepEqual(fillHr([0, 0], 5), [0, 0]);
  const h = [140, 0, 141]; fillHr(h, 5); assert.deepEqual(h, [140, 0, 141]); // Eingabe bleibt unverändert
});

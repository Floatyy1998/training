import { test } from 'node:test';
import assert from 'node:assert/strict';
import { HAENGE, hangwald } from '../../src/welt/hangwald.ts';
import { decode } from '../../src/lib/geo.ts';
import { readFileSync } from 'node:fs';

const bild = () => { let n = 0; return { g: { fillStyle: '', strokeStyle: '', lineWidth: 0, lineJoin: 'round', beginPath() {}, moveTo() {}, lineTo() {}, closePath() {}, fill() { n++; }, stroke() {}, fillRect() {} } as unknown as Parameters<typeof hangwald>[0], zahl: () => n }; };
const kachel = (la: number, lo: number, z: number) => { const N = 2 ** z; return [Math.floor((lo + 180) / 360 * N), Math.floor((1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2 * N), N]; };

test('Der Hang unter dem Heidelberger Schloss wird nah und fern gemalt, anderswo nichts', () => {
  for (const z of [14, 11]) { const b = bild(), [x, y, N] = kachel(49.41, 8.72, z); assert.equal(hangwald(b.g, 256, x, y, N), 1); assert.ok(b.zahl() > 0); const c = bild(), [u, v] = kachel(46.59, 7.9, z); assert.equal(hangwald(c.g, 256, u, v, N), 0); assert.equal(c.zahl(), 0); }
});

test('Gemalter Wald bleibt mindestens 300 m von jeder Strecke weg', () => {
  const R = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')) as { id: string; pts: string }[];
  for (const h of HAENGE) { const [la, lo] = h.ring[0], kx = 111320 * Math.cos(la * Math.PI / 180); let nah = Infinity; for (const r of R) { const t = decode(r.pts); if (Math.abs(t.lat[0] - la) > .2 || Math.abs(t.lon[0] - lo) > .3) continue;
    for (let i = 0; i < t.lat.length; i += 2) h.ring.forEach((a, k) => { const b = h.ring[(k + 1) % h.ring.length], ax = (a[1] - t.lon[i]) * kx, ay = (a[0] - t.lat[i]) * 110950, dx = (b[1] - a[1]) * kx, dy = (b[0] - a[0]) * 110950, s = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy))); nah = Math.min(nah, Math.hypot(ax + dx * s, ay + dy * s)); }); }
    assert.ok(nah > 300 && nah < 5000, `${nah.toFixed(0)} m`); }
});

// Die gebackene Große Mauer bei Mutianyu steht auf dem Gelände, wie es der Dachfilter (ohneDaecher) heute liefert. Ändert sich der Filter, passt die Mauer nicht mehr auf den Kamm: dann mauer3.ts neu rechnen und alle Stücke great-wall-mutianyu-* neu backen
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import { inflateSync } from 'node:zlib';
import { decode } from '../../src/lib/geo.ts'; import { frameOf, toLocal, type Path } from '../../src/welt/worldgeo.ts'; import { bodenAn } from '../../src/welt/worldboden.ts';
const lies = (f: string) => JSON.parse(readFileSync(new URL(f, import.meta.url), 'utf8')), D = lies('../daten/mutianyu-boden.json') as { kachel: string; punkte: { m: number; lat: number; lon: number; boden: number }[]; hoehen: string };

test('Mutianyu: Boden an zehn Mauerpunkten wie beim Backen, höchstens 0,5 m daneben', async () => {
  const b = inflateSync(Buffer.from(D.hoehen, 'base64')), H = Float32Array.from(new Uint16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), v => v / 16 - 100), f = frameOf(decode(lies('../../src/lib/classics.json').find((r: { id: string }) => r.id === 'mutianyu').pts)), l = D.punkte.map(p => toLocal(f, p.lat, p.lon));
  const p: Path = { step: 2, n: l.length, total: 20, x: Float32Array.from(l, q => q[0]), y: new Float32Array(l.length), z: Float32Array.from(l, q => q[1]) }, h = await bodenAn(p, f, async k => k === D.kachel ? H : null); assert.ok(h);
  const ab = D.punkte.map((q, i) => [q.m, +(h[i] - q.boden).toFixed(2)]); assert.ok(ab.every(a => Math.abs(a[1]) <= .5), 'Strecke in m, Abweichung in m: ' + ab.map(a => a.join(': ')).join(' | '));
});

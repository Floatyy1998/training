// Japan: Bambushain von Arashiyama, Kanal am Philosophenpfad, Meguro. Geprüft an den echten Strecken aus classics.json
import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';
import { ART, ARTEN, bluete, kirscheBlueht, SPOT } from '../../src/welt/flora.ts';
import { decode } from '../../src/lib/geo.ts';
import { finder, frameOf, pathOf } from '../../src/welt/worldgeo.ts';
import { darin } from '../../src/welt/worldgrund.ts';
import { bambus, eigenesWasser, hainAn, hainBau, nurBambus, raeume, stuecke, UFER, type Bauplatz } from '../../src/welt/worldhain.ts';

const alle = (l => Array.isArray(l) ? l : Object.values(l).flat())(JSON.parse(fs.readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8'))) as { id: string }[], HALF = 2;
const strecke = (id: string) => { const c = alle.find(q => q.id === id) as unknown as Record<string, unknown>, { lat, lon, ele } = decode(c.pts as string) as unknown as { lat: number[]; lon: number[]; ele: number[] }, d = [0]; for (let i = 1; i < lat.length; i++) d.push(d[i - 1] + Math.hypot((lat[i] - lat[i - 1]) * 110540, (lon[i] - lon[i - 1]) * 111320 * Math.cos(lat[0] * Math.PI / 180))); const t = { lat, lon, ele, d } as unknown as Parameters<typeof frameOf>[0], F = frameOf(t), P = pathOf(t, F); return { F, P, find: finder(P) }; };
const platz = (s: ReturnType<typeof strecke>, o: Partial<Bauplatz> = {}): Bauplatz => ({ kasten: [-1e4, 1e4, -1e4, 1e4], stufe: 1, high: () => 50, boden: () => 50, find: s.find, nass: () => false, weg: () => 0, bruecke: () => false, rasen: () => { }, ufer: [], ...o });

test('Hain: anderswo gibt es ihn nicht', () => { const s = strecke('kyoto'); assert.equal(hainAn(s.P, { ...s.F, lat0: 51 }, s.find, HALF), null); });

test('Arashiyama: dichter Bambus beidseits, der Weg bleibt frei, fremde Bäume weichen', () => {
  const s = strecke('arashiyama'), H = hainAn(s.P, s.F, s.find, HALF)!; assert.ok(H && H.wald.length && !H.rinnen.length); const b = bambus(H, s.P, platz(s)); assert.ok(b.length > 1200 && b.length < 7000, String(b.length)); for (const q of b) { assert.ok(s.find(q[1], q[3], HALF + 1.7) === null || s.find(q[1], q[3], HALF + 1.7)!.dist > HALF + 1.7); assert.equal(q[0], ART.moso); }
  /* An jeder Stelle mitten im Hain stehen auf 12 m Länge mindestens acht Gruppen im Umkreis von 14 m */ let drin = 0, duenn = 0; for (let i = 5; i < s.P.n - 5; i++) { if (![-14, -7, 7, 14].every(d => darin(H.wald, s.P.x[i] + d, s.P.z[i]) && darin(H.wald, s.P.x[i], s.P.z[i] + d))) continue; drin++; if (b.filter(q => Math.hypot(q[1] - s.P.x[i], q[3] - s.P.z[i]) < 14).length < 8) duenn++; } assert.ok(drin > 60, String(drin)); assert.equal(duenn, 0);
  const l = [[ART.tanne, b[0][1], 50, b[0][3], 1, 0, 1], b[0], [ART.tanne, 9e3, 50, 9e3, 1, 0, 1]]; nurBambus(H, l); assert.equal(l.length, 2);
  const z = hainBau(H, s.P, platz(s)); assert.deepEqual(z.teile.map(t => t.stoff), ['zaun']); assert.ok(z.tris > 400 && z.tris < 4000, String(z.tris)); });

for (const [id, art, halb] of [['kyoto', 'kanal', 1.6], ['meguro', 'fluss', 4.5]] as const) test(`${id}: Gerinne neben dem Weg, nie darunter, mit Kirschen an beiden Ufern`, () => {
  const s = strecke(id), H = hainAn(s.P, s.F, s.find, HALF)!, R = H.rinnen[0]; assert.equal(H.rinnen.length, 1); assert.equal(R.art, art); let offen = 0, nah = 0;
  for (let i = 0; i < R.n; i++) { if (R.steg[i]) continue; offen++; const d = s.find(R.x[i], R.z[i], 60)?.dist ?? 99; if (d < 12) nah++; assert.ok(d > HALF + halb + .5, `${i}: ${d}`); } assert.ok(offen > R.n * .5, `${offen} von ${R.n}`); assert.ok(nah * 3 > (id === 'kyoto' ? 700 : 200), String(nah * 3)); assert.ok(UFER[art] > 1);
  /* keine Schleifen: benachbarte Punkte bleiben 1 bis 7 m auseinander */ for (let i = 1; i < R.n; i++) if (!R.steg[i] || !R.steg[i - 1]) { const l = Math.hypot(R.x[i] - R.x[i - 1], R.z[i] - R.z[i - 1]); assert.ok(l > .8 && l < 7, `${i}: ${l}`); }
  assert.ok(eigenesWasser(H, R.x.slice(10, 40).map((x, k) => [x, R.z[10 + k]]))); assert.ok(!eigenesWasser(H, [[9e3, 9e3], [9.1e3, 9e3]])); assert.ok(stuecke(R, [-1e4, 1e4, -1e4, 1e4], () => false).length > 0);
  const b = hainBau(H, s.P, platz(s)), nass = b.teile.find(t => t.stoff === 'wasser')!.f; assert.ok(nass.idx.length); let kirschen = 0, falsch = 0; for (let i = 0; i < b.pflanzen.length; i += SPOT) { const [x, , z, a, g, yaw] = b.pflanzen.slice(i, i + SPOT); assert.ok(!s.find(x, z, HALF + .4) || s.find(x, z, HALF + .4)!.dist >= HALF + .4); if (a !== ART.yoshinob) continue; kirschen++; assert.ok(g > 100); /* die Neigung des Stamms (+x) zeigt zum Wasser */ let k = 0, d = 1e9; for (let q = 0; q < R.n; q++) { const e = Math.hypot(R.x[q] - x, R.z[q] - z); if (e < d) { d = e; k = q; } } if (Math.cos(yaw) * (R.x[k] - x) - Math.sin(yaw) * (R.z[k] - z) < 0) falsch++; }
  assert.ok(kirschen > 80, String(kirschen)); assert.ok(falsch < kirschen * .05, `${falsch} von ${kirschen}`); /* der Fluss ist 5,9 km lang und verteilt sich auf fünf Kacheln, zwei Drittel davon baut die Karte */ assert.ok(b.tris < 90000, String(b.tris)); for (const t of b.teile) for (const v of t.f.pos) assert.ok(Number.isFinite(v)); for (let i = 0; i < nass.idx.length; i += 3) { const p: Float32Array = nass.pos, [q, r, t] = nass.idx.subarray(i, i + 3); assert.ok((p[r * 3 + 2] - p[q * 3 + 2]) * (p[t * 3] - p[q * 3]) - (p[r * 3] - p[q * 3]) * (p[t * 3 + 2] - p[q * 3 + 2]) > -.01, 'Wasser zeigt nach oben'); }
  /* Blütenblätter: am Boden dicht über Weg oder Gelände, auf dem Wasser dicht darüber, nie dazwischen in der Luft. Laternen melden sich für die Nacht */ const T = b.teile.find(t => t.stoff === 'blueten')!.f; assert.ok(T.idx.length > 1000); const wasserhoehen = new Set<number>(); for (let i = 1; i < nass.pos.length; i += 3) wasserhoehen.add(Math.round(nass.pos[i] * 10)); let aufWeg = 0; for (let i = 0; i < T.pos.length; i += 3) { const [x, y, z] = T.pos.subarray(i, i + 3), f = s.find(x, z, HALF); if (f) { aufWeg++; assert.ok(Math.abs(y - s.P.y[f.i]) < .6, `${y} über ${s.P.y[f.i]}`); } } assert.ok(aufWeg > 100, String(aufWeg)); const licht = b.teile.find(t => t.stoff === 'licht')?.f.pos.length ?? 0; assert.equal(licht > 60, art === 'fluss'); assert.equal(licht % 3, 0);
  /* andere Kirschen am Wasser blühen mit, weit weg nicht */ const k2 = raeume(H, [R.x[20] + R.qx[20] * 12, 50, R.z[20] + R.qz[20] * 12, ART.kirschgruen, 1, 0, 0, 0, 9e3, 50, 9e3, ART.kirschgruen, 1, 0, 0, 0]); assert.deepEqual([k2[3], k2[SPOT + 3]], [ART.kirsche, ART.kirschgruen]);
  const rein = raeume(H, [R.x[20], 50, R.z[20], ART.busch, 1, 0, 0, 0, 9e3, 50, 9e3, ART.busch, 1, 0, 0, 0]); assert.equal(rein.length, SPOT); console.log(id, 'Kirschen', kirschen, 'Dreiecke', b.tris, 'offen', offen, 'von', R.n); });

test('Kirschblüte nach dem Datum am Ort', () => { const am = (lat: number, m: number, t: number, high = 0) => kirscheBlueht(lat, high, new Date(2027, m - 1, t));
  /* Kyoto */ assert.deepEqual([am(35, 3, 18), am(35, 3, 21), am(35, 4, 14), am(35, 4, 17), am(35, 7, 1), am(35, 12, 29)], [false, true, true, false, false, false]);
  /* weiter im Norden und höher später */ assert.ok(!am(43, 3, 25) && am(43, 4, 25) && am(52, 5, 5) && !am(52, 4, 1)); assert.ok(!am(35, 3, 28, 1000) && am(35, 5, 1, 1000));
  /* Südhalbkugel ein halbes Jahr versetzt, auch über den Jahreswechsel */ assert.ok(am(-35, 9, 25) && !am(-35, 3, 30) && !am(-35, 1, 2)); for (const lat of [-60, -35, 0, 35, 60]) { let n = 0; for (let i = 0; i < 365; i++) if (kirscheBlueht(lat, 0, new Date(2027, 0, 1 + i))) n++; assert.equal(n, 27, String(lat)); }
  assert.ok([ART.kirsche, ART.kirschgruen].includes(bluete(ART.kirsche, 35))); assert.equal(bluete(ART.eiche, 35), ART.eiche); });

test('Arten: Mōsō und Yoshino haben ein Paket', () => { for (const a of ['moso', 'yoshino', 'yoshinob'] as const) { assert.equal(ARTEN[ART[a]].key, a); assert.ok(fs.existsSync(new URL(`../../public/models/flora/${a}.json`, import.meta.url))); } });

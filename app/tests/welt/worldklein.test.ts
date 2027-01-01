// Kleinbauten (src/welt/worldklein.ts): welches Teil wohin gehört, woraus es ist, und dass jedes Teil auf jedem Umriss steht, ohne auf der Strecke zu liegen
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { baueKleinbau, KLEIDER, kleidFuer, kleinWahl, oeffne, stoffe, vielleicht, type Frage, type Kleidname, type Teilname } from '../../src/welt/worldklein.ts';
import { gegend } from '../../src/welt/worldtypwahl.ts'; import { packe, type Lagen } from '../../src/welt/worldbauteile.ts';
const D = new URL('../../public/models/klein/', import.meta.url), roh = readFileSync(new URL('klein.bin', D)), S = oeffne(JSON.parse(readFileSync(new URL('klein.json', D), 'utf8')), roh.buffer.slice(roh.byteOffset, roh.byteOffset + roh.byteLength) as ArrayBuffer);
const frage = (o: Partial<Frage>): Frage => { const f = o.f ?? 20, kurz = o.kurz ?? Math.sqrt(f / 1.3); return { wald: false, park: false, wohnen: false, sand: false, gegend: 'mitteleuropa', city: .05, lose: true, weg: 30, los: .5, ...o, f, kurz, lang: o.lang ?? f / kurz }; };
const w = (o: Partial<Frage>) => kleinWahl(frage(o));

test('Kleinbau: der Zweck aus der Karte entscheidet', () => {
  for (const [klasse, f, soll] of [['hut', 20, 'huette'], ['hut', 7, 'schuppen'], ['cabin', 36, 'huette'], ['shed', 15, 'schuppen'], ['shed', 120, 'scheune'], ['barn', 85, 'scheune'], ['garage', 18, 'garage'], ['garages', 69, 'garage'], ['carport', 30, 'carport'], ['kiosk', 12, 'kiosk'], ['kiosk', 81, 'huette'], ['toilets', 47, 'klo'], ['service', 12, 'trafo'], ['transformer_tower', 16, 'trafoturm'], ['wayside_shrine', 6, 'kapelle']] as [string, number, Teilname][]) assert.equal(w({ klasse, f }), soll, `${klasse} ${f} m²`);
  assert.equal(w({ klasse: 'service', f: 9, h: 8 }), 'trafoturm'); assert.equal(w({ klasse: 'kiosk', f: 12, gegend: 'nahost', wueste: true }), 'stand');
  for (const [klasse, f] of [['house', 60], ['barn', 1400], ['toilets', 202], ['roof', 400], ['church', 20], ['cabin', 350]] as [string, number][]) assert.equal(w({ klasse, f }), null, `${klasse} ${f} m²`);
});
test('Kleinbau: Unterstände sind offen, am Straßenrand ein Wartehaus', () => {
  assert.equal(w({ klasse: 'shelter', f: 18, kurz: 4, wald: true }), 'pavillon'); assert.equal(w({ klasse: 'shelter', f: 18, kurz: 3, lang: 6, wald: true }), 'unterstand'); assert.equal(w({ klasse: 'shelter', f: 8, kurz: 1.8, weg: 6 }), 'warte'); assert.equal(w({ klasse: 'roof', f: 30, wohnen: true, city: .3 }), 'carport');
});
test('Kleinbau: ohne Angabe zählt die Umgebung', () => {
  assert.equal(w({ f: 15, wald: true }), 'schuppen'); assert.equal(w({ f: 18, wohnen: true, city: .25 }), 'garage'); assert.equal(w({ f: 28, art: 'kiosk', gegend: 'nahost', wueste: true, los: .3 }), 'stand');
  for (const los of [0, .2, .5, .9]) assert.ok(['pavillon', 'schuppen', 'huette'].includes(w({ f: 18, art: 'kiosk', park: true, los })!), 'im Park nie ein Kasten');
  assert.equal(w({ f: 20, art: 'kiosk', park: true, gegend: 'lateinamerika', hoch: 4200 }), 'huette');
  assert.equal(w({ f: 18, art: 'kiosk', park: true, gegend: 'japan' }), 'pavillon');
  assert.equal(w({ f: 30, art: 'kiosk', park: true, wohnen: true, gegend: 'lateinamerika', hoch: 2040 }), null);
  /* In engen Orten sind kleine Umrisse Wohnhäuser */ assert.equal(w({ f: 18, gegend: 'vietnam', wohnen: true, city: .3 }), null); assert.equal(w({ f: 18, city: .8, gegend: 'japan' }), null); assert.equal(w({ f: 60 }), null); assert.equal(w({ f: 18, h: 9 }), null);
  assert.ok(!vielleicht('house', undefined, 90) && !vielleicht(undefined, undefined, 90) && vielleicht('barn', undefined, 300) && vielleicht(undefined, undefined, 12));
});
test('Kleinbau: jede Gegend hat ihre Tracht', () => {
  for (const [name, lat, lon, hoch, soll] of [['Bastei', 50.96, 14.07, 200, 'elbe'], ['Drachenfels', 50.67, 7.21, 200, 'mitte'], ['Partnachklamm', 47.47, 11.12, 750, 'alpen'], ['Stilfser Joch', 46.53, 10.45, 2000, 'alpen'], ['Kawaguchiko', 35.51, 138.75, 830, 'japan'], ['Petra', 30.33, 35.45, 950, 'petra'], ['Sajama', -18.1, -68.9, 4200, 'anden'], ['Cusco', -13.5, -71.98, 3400, 'anden'], ['Rio', -22.95, -43.2, 10, 'latein'], ['Yosemite', 37.74, -119.6, 1200, 'amerika'], ['Ubud', -8.5, 115.26, 200, 'tropen'], ['Santorin', 36.4, 25.43, 200, 'aegaeis'], ['Lofoten', 68.1, 13.5, 10, 'nord'], ['Kathmandu', 27.7, 85.3, 1300, 'himalaya']] as [string, number, number, number, Kleidname][]) assert.equal(kleidFuer(lat, lon, hoch, gegend(lat, lon, hoch)), soll, name);
});
test('Kleinbau: Dreiecke, Farben und Stoffe stimmen', () => {
  for (const [n, t] of Object.entries(S.teile)) { assert.ok(t.stufen[0][4] <= 1500, `${n}: ${t.stufen[0][4]} Dreiecke`); assert.ok(t.stufen[2][4] < 100 && t.stufen[1][4] < 250, n); }
  for (const k of Object.keys(KLEIDER) as Kleidname[]) for (const n of Object.keys(S.teile) as Teilname[]) for (const s of stoffe(n, k, .37, S)) if (s) { assert.ok(s[0] >= 0 && s[0] < 24, `${k} ${n}`); assert.ok(s[2].every(v => v >= 0 && v < 3), `${k} ${n}`); }
});
test('Kleinbau: steht auf dem Boden, zeigt nach außen und nie auf der Strecke', () => {
  const U = { boden: (x: number, z: number) => x * .12 + z * .05, weg: (_x: number, z: number) => Math.abs(z), frei: 3, stufe: 3 };
  for (const teil of Object.keys(S.teile) as Teilname[]) for (const [l, b, gier] of [[4, 3, 0], [9, 5, .7], [16, 7, 2.1], [2, 2, 1.2]]) for (const z0 of [-12, 4.5]) {
    const c = Math.cos(gier), s = Math.sin(gier), ring = [[-l / 2, -b / 2], [l / 2, -b / 2], [l / 2, b / 2], [-l / 2, b / 2]].map(([x, y]) => [x * c - y * s, z0 + x * s + y * c] as [number, number]), G: Lagen = new Map(), e = baueKleinbau(S, { teil, kleid: 'mitte', los: .4 }, ring, U, G), wo = `${teil} ${l}x${b} bei ${z0}`; assert.ok(e, wo);
    if (!e.ringe.length) { assert.equal(G.size, 0, wo); continue; } for (const r of e.ringe) for (const p of r) assert.ok(Math.abs(p[1]) >= 2.99, wo + ' liegt auf der Strecke');
    const [n] = packe(G); let tief = Infinity, hoch = -Infinity, grund = -Infinity; for (const p of e.ringe[0]) grund = Math.max(grund, U.boden(p[0], p[1])); for (let i = 0; i < n.pos.length; i += 3) { assert.ok(Number.isFinite(n.pos[i] + n.pos[i + 1] + n.pos[i + 2]), wo); tief = Math.min(tief, n.pos[i + 1]); hoch = Math.max(hoch, n.pos[i + 1]); }
    assert.ok(tief < Math.min(...e.ringe[0].map(p => U.boden(p[0], p[1]))), wo + ' schwebt'); assert.ok(hoch > grund + 1.6, wo + ' versinkt'); for (let i = 1; i < n.uv.length; i += 2) assert.ok(n.uv[i] >= 0 && n.uv[i] < 24 * 64, wo);
    /* Drehsinn passt zur Normalen */ for (let i = 0; i < n.idx.length; i += 3) { const [a, q, r] = [n.idx[i] * 3, n.idx[i + 1] * 3, n.idx[i + 2] * 3], P = n.pos, u = [P[q] - P[a], P[q + 1] - P[a + 1], P[q + 2] - P[a + 2]], v = [P[r] - P[a], P[r + 1] - P[a + 1], P[r + 2] - P[a + 2]], f = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; assert.ok(f[0] * n.norm[a] + f[1] * n.norm[a + 1] + f[2] * n.norm[a + 2] > -1e-3, wo + ' ist umgestülpt'); }
  }
});

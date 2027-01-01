// Ausgrabungen (src/welt/worldstaetten.ts): kein Wohnhaus in Petra, aber auch kein Loch in der Prager Altstadt. Ohne Netz, mit nachgebauten Kacheln
import assert from 'node:assert/strict';
import test from 'node:test';
import type { VectorTile } from '@mapbox/vector-tile';
import { dienstwand, staetten, VON_HAND } from '../../src/welt/worldstaetten.ts';
import { baueKlein, packe, type Lagen } from '../../src/welt/worldbauteile.ts';
type P = [number, number]; type F = { t: 1 | 2 | 3; r: P[]; p?: Record<string, unknown> }; const S = 2000, E = 4096;
const eck = (x: number, y: number, b: number, t = b): P[] => [[x, y], [x + b, y], [x + b, y + t], [x, y + t]];
const kachel = (l: Record<string, F[]>) => ({ layers: Object.fromEntries(Object.entries(l).map(([n, f]) => [n, { length: f.length, extent: E, feature: (i: number) => ({ type: f[i].t, properties: f[i].p ?? {}, loadGeometry: () => [(f[i].t === 3 ? [...f[i].r, f[i].r[0]] : f[i].r).map(q => ({ x: q[0] * E / S, y: q[1] * E / S }))] }) }])) }) as unknown as VectorTile;
const punkt = (x: number, y: number, k: string, u = k): F => ({ t: 1, r: [[x, y]], p: { class: k, subclass: u } }), haus = (x: number, y: number, b = 12): F => ({ t: 3, r: eck(x, y, b), p: { render_height: 5 } });
const HAEUSER = [100, 140, 180, 220, 260, 300, 340, 380].map(x => haus(x, 200)), GEBIET: F = { t: 3, r: eck(50, 50, 600), p: { class: 'historic' } };

test('Stätte: Mauern und Unbekanntes werden kein Haus, Café und Toiletten ein schlichter Bau', () => {
  const f = staetten(kachel({ park: [GEBIET], building: HAEUSER, poi: [punkt(506, 506, 'cafe'), punkt(406, 306, 'castle', 'ruins'), punkt(306, 406, 'place_of_worship', 'inca'), punkt(206, 406, 'place_of_worship', 'buddhist'), punkt(530, 450, 'museum'), punkt(120, 560, 'toilets')] }), S)!; assert.ok(f, 'Stätte erkannt'); assert.equal(f({ r: eck(510, 430, 55) }), 'dienst', 'Museum in Delphi'); assert.equal(f({ r: eck(70, 520, 60), unter: 'entertainment' }), 'ruine', 'Toiletten machen aus dem Kolosseum kein Dienstgebäude');
  assert.equal(f({ r: eck(100, 200, 12) }), 'ruine'); assert.equal(f({ r: eck(400, 300, 12) }), 'ruine'); assert.equal(f({ r: eck(500, 500, 12) }), 'dienst'); assert.equal(f({ r: eck(100, 500, 12), klasse: 'retail' }), 'dienst'); assert.equal(f({ r: eck(150, 500, 8), klasse: 'toilets' }), 'dienst');
  assert.equal(f({ r: eck(300, 400, 12) }), 'ruine', 'Sonnentempel'); assert.equal(f({ r: eck(500, 100, 30), klasse: 'temple' }), 'ruine'); assert.equal(f({ r: eck(500, 200, 20), klasse: 'house' }), 'ruine', 'Casa dei Vettii');
  assert.equal(f({ r: eck(200, 400, 12) }), null, 'lebende Pagode behält ihre Regeln'); assert.equal(f({ r: eck(550, 300, 12), klasse: 'church' }), null); assert.equal(f({ r: eck(550, 400, 12), klasse: 'roof' }), null, 'Schutzdach auf Stützen'); assert.equal(f({ r: eck(900, 900, 12) }), null, 'draußen bleibt alles');
});
test('Stätte: Eine bewohnte Altstadt mit derselben Marke bleibt, wie sie ist', () => {
  const nummern: F[] = HAEUSER.map(h => ({ t: 1, r: [[h.r[0][0] + 6, h.r[0][1] + 6]] })), prag = staetten(kachel({ park: [GEBIET], building: HAEUSER, housenumber: nummern }), S)!, bogota = staetten(kachel({ park: [GEBIET], building: HAEUSER, landuse: [{ t: 3, r: eck(0, 0, 700), p: { class: 'residential' } }] }), S)!;
  for (const h of HAEUSER) { assert.equal(prag({ r: h.r }), null); assert.equal(bogota({ r: h.r }), null); } assert.equal(prag({ r: eck(500, 500, 12) }), null, 'auch das Haus ohne Nummer');
});
test('Stätte: Schutzgebiet zählt nur mit vielen Fundstellen und nur nah an ihnen oder fern jeder Straße', () => {
  const schutz: F = { t: 3, r: eck(10, 10, 1900), p: { class: 'protected_area' } }, ruinen = [0, 1, 2, 3, 4, 5].map(i => punkt(300 + i * 60, 300, 'castle', 'ruins')), strasse: F = { t: 2, r: [[1000, 20], [1000, 1900]], p: { class: 'minor' } };
  const petra = staetten(kachel({ park: [schutz], building: HAEUSER, poi: ruinen }), S)!, cusco = staetten(kachel({ park: [schutz], building: HAEUSER, poi: ruinen, transportation: [strasse] }), S)!, tower = staetten(kachel({ park: [schutz], building: HAEUSER, poi: ruinen.slice(0, 2) }), S)!;
  assert.equal(petra({ r: eck(1100, 1500, 12), klasse: 'retail' }), 'dienst'); assert.equal(petra({ r: eck(1100, 1500, 12) }), 'ruine'); assert.equal(cusco({ r: eck(1100, 1500, 12) }), null, 'Haus an der Straße'); assert.equal(cusco({ r: eck(420, 330, 12) }), 'ruine'); assert.equal(tower({ r: eck(1100, 1500, 12) }), null);
});
test('Stätte: Ruinenpunkt im Neubau löscht den Neubau nicht, ohne Marken kostet es nichts', () => {
  const f = staetten(kachel({ building: HAEUSER, poi: [punkt(706, 706, 'castle', 'ruins')] }), S)!; assert.equal(f({ r: eck(700, 700, 12) }), 'ruine'); assert.equal(f({ r: eck(700, 700, 12), hoehe: 45 }), null); assert.equal(f({ r: eck(700, 700, 12), klasse: 'office' }), null);
  assert.equal(staetten(kachel({ building: HAEUSER, park: [{ t: 3, r: eck(0, 0, 900), p: { class: 'national_park' } }] }), S), null); assert.equal(staetten(null, S), null);
});
test('Dienstbau: ein Geschoss in Stein der Gegend, höher nur mit bekannter Höhe, nie im Weg', () => {
  const U = { boden: () => 0, weg: (x: number) => 60 - x, frei: 4.7, stufe: 2 as const }, bau = (h?: number, weg = U.weg, b = 14) => { const G: Lagen = new Map(); const e = baueKlein('dienst', eck(0, 0, b, 10), h, { ...U, weg }, G, .4, dienstwand(30.32, 35.45)); return { e, n: packe(G) }; };
  const a = bau(); assert.ok(a.e && a.e.hoch < 3.6 && a.e.ringe.length === 1); assert.ok(a.n.some(q => q.stoff === 'stein'), 'Stein in Petra'); assert.ok(a.n.some(q => q.stoff === 'fenster'), 'einfache Fenster'); assert.ok(bau(7).e!.hoch > 6); assert.ok(bau(40).e!.hoch < 10, 'nie ein Hochhaus');
  // Vor keinem Fenster steht noch Mauer: ein Strahl von der Scheibe nach außen trifft keine Wand
  { const { n } = bau(undefined, U.weg, 30), glas = n.find(q => q.stoff === 'fenster')!, w = n.find(q => q.stoff === dienstwand(30.32, 35.45).stoff)!; let scheiben = 0, zu = 0; for (let i = 0; i < glas.idx.length; i += 3) { const v = [0, 1, 2].map(k => glas.idx[i + k] * 3), c = [0, 1, 2].map(k => (glas.pos[v[0] + k] + glas.pos[v[1] + k] + glas.pos[v[2] + k]) / 3), N = [0, 1, 2].map(k => glas.norm[v[0] + k]); scheiben++; let hit = false;
      for (let j = 0; j < w.idx.length && !hit; j += 3) { const p = [0, 1, 2].map(k => w.idx[j + k] * 3); if (N[0] * w.norm[p[0]] + N[2] * w.norm[p[0] + 2] < .95) continue; const d = N[0] * (w.pos[p[0]] - c[0]) + N[2] * (w.pos[p[0] + 2] - c[2]); if (d < .05 || d > .5) continue; const q = p.map(k => [(w.pos[k] - c[0]) * -N[2] + (w.pos[k + 2] - c[2]) * N[0], w.pos[k + 1] - c[1]]), s = q.map((A, k) => { const B2 = q[(k + 1) % 3]; return Math.sign(A[0] * B2[1] - B2[0] * A[1]); }); hit = s[0] !== 0 && s[0] === s[1] && s[1] === s[2]; } if (hit) zu++; }
    assert.ok(scheiben >= 12, 'es gibt Fenster zu prüfen: ' + scheiben); assert.equal(zu, 0, zu + ' von ' + scheiben + ' Scheiben sind zugemauert'); }
  assert.deepEqual(bau(undefined, () => 1, 40).e, { ringe: [], hoch: 0, teile: 0 }, 'im Weg entsteht nichts, auch kein Stadthaus');
});
test('Stätte: Angkor Wat fehlt in der Karte und steht deshalb in der Liste, Siem Reap nicht', () => {
  const X = (103.867 + 180) / 360 * 16384, Y = (1 - Math.asinh(Math.tan(13.4125 * Math.PI / 180)) / Math.PI) / 2 * 16384, m = 2380, f = staetten(kachel({ building: HAEUSER }), m, [Math.floor(X), Math.floor(Y)])!, u = (X % 1) * m, v = (Y % 1) * m; assert.ok(f); assert.equal(f({ r: eck(u, v, 12) }), 'ruine'); assert.equal(f({ r: eck(u, v, 9), klasse: 'toilets' }), 'dienst'); assert.equal(f({ r: eck(u, v, 9), klasse: 'monastery' }), null);
  assert.equal(staetten(kachel({ building: HAEUSER }), m, [Math.floor(X), Math.floor(Y) + 3]), null, 'drei Kacheln weiter südlich'); for (const [n, s, o, w, e] of VON_HAND) { const la = (o - s) * 111, lo = (e - w) * 111 * Math.cos(s * Math.PI / 180); assert.ok(la > .1 && la < 2 && lo > .1 && lo < 2.6, n + ' ist eng'); }
});

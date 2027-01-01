// Pflanzen nach Klima: Orte aus aller Welt, an denen weder Baustil noch Luftbild verraten, wie trocken oder kalt es ist, und der freie Blick auf Wahrzeichen
import assert from 'node:assert/strict';
import test from 'node:test';
import { ART, ARTEN, blicke, floraMix, sichtfrei, SPOT } from '../../src/welt/flora.ts';
import { klima } from '../../src/welt/klima.ts';
import { styleOf } from '../../src/welt/worldstyle.ts';

/** Ort, Breite, Länge, Höhe, Luftbild trocken, muss da sein, darf nie da sein, höchstens so viele Bäume je Hektar auf offenem Land, Laub mindestens und höchstens so vergilbt */
const NADEL = 'fichte tanne birke buche', TROPEN = 'kokospalme banane tropenbaum';
const ORTE: [string, number, number, number, boolean, string, string, number, number, number][] = [
  ['Santiago, San Cristóbal', -33.42, -70.63, 720, false, 'olive akazie eukalyptus trockengras', NADEL + ' ' + TROPEN + ' farn blume', 30, .4, .6],
  ['Marrakesch', 31.63, -7.99, 460, true, 'dattelpalme', NADEL + ' ' + TROPEN, 1, .5, .8], ['Tunis, Sidi Bou Saïd', 36.87, 10.34, 100, true, 'pinie olive trockengras', NADEL + ' ' + TROPEN, 5, .3, .6],
  ['Kansas, braune Felder', 38.1, -99.5, 650, true, 'pappel trockengras', 'dattelpalme kaktus ficus ' + TROPEN, 3, .4, .8], ['San Francisco', 37.83, -122.48, 50, false, 'eiche kiefer zypresse trockengras', 'fichte tanne birke ' + TROPEN, 5, .3, .5],
  ['Seattle', 47.6, -122.3, 50, false, 'kiefer fichte', TROPEN + ' dattelpalme trockengras', 9, 0, .1], ['Uluru', -25.35, 131.03, 520, true, 'akazie eukalyptus', NADEL + ' dattelpalme kaktus ' + TROPEN, 2, .4, .8], ['Perth', -31.95, 115.86, 20, false, 'eukalyptus trockengras', NADEL + ' ' + TROPEN, 6, .2, .5],
  ['Bondi, Klippenweg', -33.915, 151.27, 30, false, 'fynbos restio eukalyptus', NADEL + ' schwarzkiefer banane kokospalme', 9, 0, .2], ['Taschkent', 41.3, 69.25, 450, false, 'pappel trockengras', NADEL + ' ' + TROPEN, 3, .3, .6], ['Schesqasghan', 47.8, 67.7, 350, false, 'pappel trockengras', 'buche ' + TROPEN, 1, .3, .6],
  ['Jaipur, Thar', 26.9, 72.5, 230, false, 'akazie trockengras', NADEL + ' kokospalme banane tropenbaum', 4, .4, .7], ['Mumbai', 18.94, 72.82, 5, false, 'ficus tropenbaum kokospalme', NADEL + ' kiefer kaktus', 16, 0, .15], ['Sambia, Trockenzeit', -14.5, 28.3, 1100, true, 'akazie', NADEL + ' dattelpalme kokospalme', 6, .2, .7],
  ['Lima', -12.05, -77.04, 100, false, 'ficus', NADEL + ' kokospalme banane', 1, .4, .6], ['Buenos Aires', -34.6, -58.4, 25, false, 'tipa jacaranda', NADEL + ' kokospalme', 9, 0, .2], ['Puerto Montt', -41.47, -72.94, 40, false, 'buche', TROPEN + ' dattelpalme tipa jacaranda', 9, 0, .15], ['Bariloche, Steppe', -41.1, -70.2, 800, false, 'pappel trockengras', TROPEN + ' dattelpalme tipa', 2, .4, .7],
  ['Madrid, Umland', 40.3, -3.9, 660, false, 'pinie eiche trockengras', NADEL + ' ' + TROPEN, 5, .3, .6], ['Ankara', 39.93, 32.86, 900, false, 'kiefer trockengras', 'dattelpalme olive ' + TROPEN, 3, .3, .6], ['Bilbao', 43.26, -2.93, 40, false, 'eiche', 'olive dattelpalme trockengras ' + TROPEN, 9, 0, .15], ['Kabul', 34.53, 69.17, 1800, false, 'pappel trockengras', TROPEN + ' ficus', 3, .3, .6],
  ['Lanzhou', 36.06, 103.83, 1520, false, 'pappel trockengras', 'bambus ahorn ' + TROPEN, 3, .3, .6], ['Hanoi, Hoan Kiem', 21.03, 105.85, 20, false, 'ficus tropenbaum', NADEL + ' kiefer', 20, 0, .1], ['Machu Picchu, Terrassen', -13.163, -72.545, 2425, false, 'tropenbaum busch', 'dattelpalme kokospalme banane pinie zypresse', 3, 0, .1], ['Machu Picchu, darüber', -13.17, -72.54, 2580, false, 'busch', 'dattelpalme kokospalme banane', 3, 0, .1],
];
test('Pflanzen passen zum Klima, auch wo weder Baustil noch Luftbild es verraten', () => {
  for (const [ort, lat, lon, high, arid, muss, nie, offen, d0, d1] of ORTE) { const st = styleOf(lat, lon, high, arid), m = floraMix(st, { lat, lon, high, arid: arid || st === 10 }), da = new Set([...m.wood, ...m.town, ...m.shrubs, ...m.ground].map(([n]) => ARTEN[n].key)); assert.ok(m.wood.length || !m.trees[0], ort);
    for (const k of muss.split(' ')) assert.ok(da.has(k), `${ort}: ${k} fehlt, da sind ${[...da].join(' ')}`); for (const k of nie.split(' ')) assert.ok(!da.has(k), `${ort}: ${k} wächst dort nicht`); assert.ok(m.trees[1] <= offen, `${ort}: ${m.trees[1]} Bäume je Hektar im Freien`); assert.ok(m.dry >= d0 && m.dry <= d1, `${ort}: Dürre ${m.dry}`); }
  // Einzelne Baumfarne auf den Terrassen sehen wie Palmen aus: nur im Wald
  const mp = floraMix(20, { lat: -13.163, lon: -72.545, high: 2425 }), hat = (l: [number, number][]) => l.some(([n]) => n === ART.baumfarn); assert.ok(!hat(mp.shrubs) && !hat(mp.town) && hat(mp.wood));
});
test('Klimafelder: bekannte Orte liegen in der richtigen Gruppe', () => {
  for (const [lat, lon, k] of [[1.3, 103.8, 1], [19, 72.9, 1], [25, 15, 3], [31.6, -8, 4], [38, 23.7, 5], [-33.4, -70.6, 5], [51.5, 0, 0], [-34.6, -58.4, 0], [62, 129.7, 6], [46.5, 8, 6], [35.7, 139.7, 0]] as const) assert.equal(klima(lat, lon), k, `${lat} ${lon}`);
  for (const lat of [-90, -60, 80, 90]) for (const lon of [-180, 0, 179.99, 180, 540]) assert.ok(klima(lat, lon) >= 0 && klima(lat, lon) <= 6);
});
test('Vor einem Wahrzeichen steht kein Baum in der Sichtlinie, daneben schon', () => {
  const n = 101, weg = { n, step: 4, x: Array.from({ length: n }, (_, i) => i * 4), y: new Array(n).fill(0), z: new Array(n).fill(0) }, turm = { x: 600, y: 5, z: 60, h: 24, r: 10 }, B = blicke([turm], weg); assert.equal(B.length % 8, 0); assert.ok(B.length / 8 > 10);
  const s: number[] = [], baum = (x: number, z: number, art: number, g: number, y = 0) => s.push(x, y, z, art, g, 0, 0, 0); baum(500, 48, ART.eiche, 1); baum(500, 90, ART.eiche, 1); /* zu niedrig */ baum(500, 48, ART.eiche, 1, -40); baum(500, 48, ART.busch, 1); /* hinter dem Turm */ baum(640, 64, ART.eiche, 1); /* Straßenbaum weit weg vom Turm */ baum(150, 9, ART.linde, 100.7);
  const r = sichtfrei(new Float32Array(s), B), da = Array.from({ length: r.length / SPOT }, (_, i) => [r[i * SPOT], r[i * SPOT + 2], r[i * SPOT + 3]].join()); assert.equal(da.filter(q => q === [500, 48, ART.eiche].join()).length, 1, da.join(' ')); assert.equal(r.length / SPOT, 5); assert.ok(da.includes([500, 90, ART.eiche].join()) && da.includes([640, 64, ART.eiche].join()) && da.includes([500, 48, ART.busch].join()) && da.includes([150, 9, ART.linde].join()));
  // Wer davon wegläuft, sieht es nicht; ohne Ziel bleibt alles
  assert.equal(blicke([{ ...turm, x: -300 }], weg).length, 0); const alle = new Float32Array(s); assert.equal(sichtfrei(alle, blicke([], weg)), alle);
});

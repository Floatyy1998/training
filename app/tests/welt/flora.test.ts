// Pflanzen: Artenliste, Pakete auf der Platte und die Mischung je Gegend passen zusammen, und die Datenmenge bleibt im Rahmen
import assert from 'node:assert/strict';
import test from 'node:test';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { ART, ARTEN, darf, FLORA_TIERS, floraMix, jacarandaBlueht, SPOT, type FloraMix } from '../../src/welt/flora.ts';
import { strassenart } from '../../src/welt/alleen.ts';
import { styleOf } from '../../src/welt/worldstyle.ts';
import { GRASS, sorten } from '../../src/welt/worldgrass.ts';
import { hochgrasMenge } from '../../src/welt/hochgras.ts';
import { HAUSPFLANZEN, kastenstuecke } from '../../src/welt/hauspflanzen.ts';
import { bodenklasse, imSchatten, mauerhoehe, mauern, mauerNah, platzart, RASENSTADT, sorteAn, stadtrasen, WUCHS, type Ort, type Platz } from '../../src/welt/bewuchs.ts';

const DIR = new URL('../../public/models/flora/', import.meta.url), pfad = (f: string) => new URL(f, DIR);
type Paket = { laub: string | null; ast: string | null; fern: string | null; nah: string | null; bytes: Record<string, number>; rinden: Record<string, { bild: string }>; quellen: { name: string; lizenz: string }[]; pflanzen: { art: string; h: number; r: number; mittel?: string | null; plaetze?: string; holz?: string; fern?: unknown; tris: number[] }[] };
const pakete = [...new Set(ARTEN.map(a => a.paket))], P = Object.fromEntries(pakete.map(p => [p, JSON.parse(readFileSync(pfad(p + '.json'), 'utf8')) as Paket])) as Record<string, Paket>;
const datei = (p: string, k: string) => k === 'glb' ? p + '.glb' : k === 'nah' ? P[p].nah + '.glb' : k + '.webp';
const summe = (p: Paket, klein: boolean) => Object.entries(p.bytes).reduce((s, [k, n]) => s + (k.includes('_k') === klein || (!klein ? !k.includes('_k') : k.endsWith('.glb')) ? n : 0), 0);

test('Pflanzen: jede Art steht in ihrem Paket, alle Dateien sind da, alle Quellen sind frei', () => {
  assert.equal(SPOT, 8); assert.equal(new Set(ARTEN.map(a => a.key)).size, ARTEN.length);
  for (const [i, a] of ARTEN.entries()) { assert.equal(ART[a.key], i); assert.ok(P[a.paket].pflanzen.some(p => p.art === a.key), a.key + ' fehlt im Paket ' + a.paket); }
  for (const p of pakete) { assert.ok(existsSync(pfad(p + '.glb')), p + '.glb'); for (const f of Object.keys(P[p].bytes)) assert.ok(existsSync(pfad(datei(p, f))), f); for (const q of P[p].quellen) assert.match(q.lizenz, /CC0|MIT|selbst erzeugt|gemeinfrei/i, p + ' ' + q.name); }
});
test('Pflanzen: Höhe und Kronenradius in der Artenliste stimmen mit den gebauten Pflanzen überein', () => {
  for (const a of ARTEN) { const l = P[a.paket].pflanzen.filter(p => p.art === a.key), h = l.reduce((s, p) => s + p.h, 0) / l.length, r = Math.max(...l.map(p => p.r)); assert.ok(Math.abs(a.h / h - 1) < .2, `${a.key}: Höhe ${a.h} gegen ${h.toFixed(1)}`); assert.ok(a.r / r > .7 && a.r / r < 1.45, `${a.key}: Radius ${a.r} gegen ${r.toFixed(1)}`); }
});
test('Pflanzen: Dreiecke und Datenmenge bleiben im Rahmen', () => {
  let alles = 0; for (const p of pakete) for (const f of Object.keys(P[p].bytes)) alles += statSync(pfad(datei(p, f))).size; assert.ok(alles < 22 * 1048576, `alle Pakete ${(alles / 1048576).toFixed(1)} MB`);
  for (const a of ARTEN) if (a.art === 'baum') for (const p of P[a.paket].pflanzen) if (p.art === a.key) assert.ok(p.tris[0] < 46000 && p.tris[1] < 6500, `${a.key}: ${p.tris}`);
});
const TROPISCH = ['baumfarn', 'kokospalme', 'dattelpalme', 'banane', 'tropenbaum', 'ficus', 'bambus'], MITTE = ['buche', 'linde', 'fichte', 'tanne', 'laerche', 'ahorn', 'ginkgo', 'kirschgruen'];
/** Einzige Ausnahme von "nichts Tropisches über 2500 m": Kanarenpalmen auf den Plätzen der Andenstädte, bis 3450 m */
const andenpalme = (k: string, lat: number, lon: number, high: number) => k === 'dattelpalme' && Math.abs(lat) < 18 && lon < -64 && lon > -82 && high < 3450;
/** Ort, Breite, Länge, Höhe, trockener Boden laut Luftbild, was dort wachsen muss, was dort nicht wachsen darf */
const ORTE: [ort: string, lat: number, lon: number, high: number, arid: boolean, muss: string, nie: string][] = [
  ['Cusco', -13.52, -71.97, 3400, false, 'eukalyptus polylepis ichu agave feigenkaktus', 'kaktus akazie platane farn'],
  ['Raqchi', -14.17, -71.37, 3480, true, 'eukalyptus polylepis ichu agave feigenkaktus', 'kaktus akazie platane farn'],
  ['La Paz', -16.5, -68.15, 3650, false, 'eukalyptus polylepis ichu', 'kaktus akazie platane farn'],
  ['Titicacasee', -15.84, -70.02, 3830, false, 'eukalyptus polylepis ichu schilf', 'kaktus akazie platane farn'],
  ['Palccoyo', -13.95, -71.35, 4950, true, '', 'eukalyptus polylepis kaktus agave feigenkaktus busch akazie'],
  ['Sajama', -18.13, -68.97, 4300, true, 'polylepis ichu wuestenbusch', 'busch eukalyptus kaktus agave akazie schilf pestwurz kiefer'],
  ['Machu Picchu, Tal', -13.17, -72.53, 2050, false, 'tropenbaum bambus farn baumfarn', 'blume kokospalme dattelpalme kaktus polylepis akazie kiefer platane_'],
  ['Machu Picchu', -13.163, -72.545, 2430, false, 'tropenbaum farn baumfarn', 'blume kokospalme dattelpalme kaktus polylepis akazie'],
  ['Quito', -.18, -78.47, 2850, false, 'eukalyptus grasbusch', 'kaktus akazie platane'],
  ['Bogotá', 4.6, -74.07, 2620, false, 'eukalyptus kiefer', 'kaktus akazie platane'],
  ['Purmamarca', -23.75, -65.5, 2400, true, 'kaktus wuestenbusch', 'kokospalme banane tropenbaum platane'],
  ['Tucson', 32.25, -110.9, 730, true, 'kaktus feigenkaktus', 'polylepis kokospalme tropenbaum agave_ buche'],
  ['Grand Canyon', 36.06, -112.14, 2100, true, 'kiefer', 'kaktus dattelpalme akazie agave feigenkaktus'],
  ['Buenos Aires', -34.6, -58.38, 20, false, 'jacaranda tipa platane', 'kokospalme banane tropenbaum kaktus polylepis akazie buche fichte'],
  ['Pretoria', -25.75, 28.23, 1330, false, 'jacaranda', 'kokospalme polylepis kaktus fichte buche'],
  ['Lissabon', 38.71, -9.14, 60, false, 'jacaranda platane', 'kokospalme tropenbaum fichte'],
  ['Curitiba', -25.43, -49.27, 930, false, 'araukarie ficus', 'fichte buche kaktus polylepis tropenbaum'],
  ['Conguillío, Chile', -38.65, -71.65, 1150, false, 'araukarie buche', 'fichte tropenbaum kokospalme jacaranda'],
  ['Blue Mountains', -33.7, 150.3, 900, false, 'eukalyptus', 'eiche fichte tanne birke buche'],
  ['Mexiko-Stadt', 19.43, -99.13, 2240, false, 'eukalyptus jacaranda', 'kokospalme banane kaktus polylepis'],
  ['Lhasa', 29.65, 91.13, 3650, false, 'pappel trockengras', 'tanne fichte kiefer eiche alpenrose kaktus agave feigenkaktus'],
  ['Leh', 34.16, 77.58, 3500, true, 'pappel trockengras', 'tanne fichte akazie eukalyptus kaktus agave feigenkaktus'],
  ['Shigatse', 29.27, 88.88, 3840, false, 'pappel trockengras', 'tanne fichte kiefer kaktus agave feigenkaktus'],
  ['Namche Bazar', 27.8, 86.71, 3440, false, 'kiefer tanne birke alpenrose', 'pappel_ eukalyptus kaktus agave feigenkaktus akazie'],
  ['Kathmandu', 27.7, 85.32, 1350, false, 'ficus', 'kokospalme dattelpalme_ kaktus polylepis fichte tanne agave feigenkaktus'],
  ['Lijiang', 26.87, 100.23, 2420, false, 'kiefer', 'tropenbaum ficus kaktus agave feigenkaktus'],
  ['Zhangjiajie', 29.33, 110.44, 700, false, 'schwarzkiefer bambus eiche ahorn', 'birke buche fichte kokospalme dattelpalme kaktus'],
  ['Peking', 39.92, 116.4, 50, false, 'pappel ginkgo', 'buche fichte tropenbaum bambus_ kokospalme birke kaktus'],
  ['Addis Abeba', 9.03, 38.74, 2350, false, 'eukalyptus zypresse akazie', 'kokospalme dattelpalme banane tropenbaum kaktus polylepis'],
  ['Lalibela', 12.03, 39.04, 2500, true, 'eukalyptus zypresse feigenkaktus', 'dattelpalme kokospalme banane tropenbaum ficus kaktus'],
  ['Simien', 13.25, 38.2, 3300, false, 'trockengras', 'eukalyptus akazie zypresse dattelpalme ficus agave feigenkaktus kaktus kiefer'],
  ['Kilimandscharo', -3.07, 37.35, 3700, false, 'busch', 'eukalyptus akazie zypresse kiefer birke banane tropenbaum'],
  ['Nairobi', -1.29, 36.82, 1700, false, 'akazie eukalyptus', 'kokospalme polylepis kaktus dattelpalme'],
  ['Tafelberg, Platteklip', -33.95, 18.41, 500, false, 'fynbos restio', 'kokospalme banane tropenbaum akazie kaktus polylepis'],
  ['Marrakesch', 31.63, -7.99, 460, true, 'dattelpalme', 'kaktus polylepis kokospalme eiche'],
  ['Hoher Atlas', 31.2, -7.85, 2600, true, '', 'dattelpalme akazie ficus kaktus agave feigenkaktus'],
  ['Mauna Kea', 19.75, -155.45, 2800, false, '', 'kokospalme tropenbaum banane platane eiche linde fichte'],
  ['Hilo', 19.72, -155.08, 30, false, 'kokospalme tropenbaum', 'platane eiche linde fichte buche'],
  ['New York', 40.78, -73.97, 20, false, 'platane linde', 'dattelpalme kokospalme kaktus agave feigenkaktus'],
  ['Partnachklamm', 47.47, 11.12, 750, false, 'fichte pestwurz farn', 'schilf dattelpalme agave feigenkaktus'],
  ['Rio de Janeiro', -22.97, -43.18, 5, false, 'tropenbaum kokospalme', 'pestwurz polylepis kaktus platane eiche'],
  ['Bodensee', 47.66, 9.18, 396, false, 'schilf linde', 'kokospalme agave feigenkaktus'],
  ['Zermatt', 46.02, 7.75, 1620, false, 'fichte laerche pestwurz', 'schilf dattelpalme agave feigenkaktus pinie olive platane_'],
];
test('Pflanzen: die Jacaranda blüht nur zu ihrer Zeit', () => {
  const z = (lat: number, m: number, t: number) => jacarandaBlueht(lat, new Date(2026, m - 1, t)); // Buenos Aires November, Mexiko-Stadt März, Lissabon Ende Mai
  assert.ok(z(-34.6, 11, 10) && !z(-34.6, 12, 28) && !z(-34.6, 6, 1) && z(19.4, 3, 15) && !z(19.4, 11, 10) && z(38.7, 5, 28) && !z(38.7, 11, 10));
});
test('Pflanzen: an geglätteten Kanten der Bodenkarte gilt die strengere Seite', () => {
  // Zwei Flächen nebeneinander, die Kante liegt mitten in einem Bildpunkt und mischt dort die Farben, wie es der Browser tut
  const F: Record<string, number[]> = { wiese: [0, 255, 0], wald: [255, 0, 0], acker: [255, 255, 0], unbekannt: [128, 128, 128], wohnen: [0, 0, 255], gewerbe: [255, 0, 255], schwarz: [0, 0, 0] }, K: Record<string, number> = { wiese: 2, wald: 1, acker: 3, unbekannt: 5, wohnen: 4, gewerbe: 4, schwarz: 0 }, N = 9;
  const bild = (l: string, r: string, t: number) => { const d = new Uint8ClampedArray(N * N * 4); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) for (let c = 0; c < 3; c++) d[(y * N + x) * 4 + c] = x < 4 ? F[l][c] : x > 4 ? F[r][c] : F[l][c] * (1 - t) + F[r][c] * t; return d; };
  const offen = ['wiese', 'wald', 'acker', 'unbekannt']; let n = 0;
  for (const l of Object.keys(F)) for (const r of Object.keys(F)) if (l !== r) for (let t = 0; t <= 1; t += .05) {
    const d = bild(l, r, t), k = bodenklasse(d, N, 4, 4), wo = `${l}/${r} ${t.toFixed(2)}: ${k}`; n++; assert.equal(bodenklasse(d, N, 2, 4), K[l], wo); assert.equal(bodenklasse(d, N, 6, 4), K[r], wo);
    { const s = bodenklasse(d, N, 4, 4, true); assert.ok(s === k || s === 0, 'in der Stadt nie offener als auf dem Land, ' + wo); if (k !== K[l] && k !== K[r]) assert.equal(s, 0, 'in der Stadt sperrt jede Mischfarbe, ' + wo); assert.equal(bodenklasse(d, N, 2, 4, true), K[l], wo); }
    if (t < .02 || t > .98) assert.equal(k, K[t < .5 ? l : r], wo); /* unvermischt: die Farbe selbst */ else if (offen.includes(l) && offen.includes(r)) assert.ok(k !== 0 && k !== 4, 'offen gegen offen bleibt offen, ' + wo);
    else if (l === 'schwarz' || r === 'schwarz') { if (Math.max(...[0, 1, 2].map(c => Math.abs(d[(4 * N + 4) * 4 + c] - F[l === 'schwarz' ? r : l][c]))) > 55) assert.equal(k, 0, 'Haus, Wasser und Fels sperren die Kante, ' + wo); }
  }
  assert.ok(n > 800);
  // Zwei Farben, die zusammen das Grau von »unbekannt« ergeben, sind trotzdem eine Kante
  for (const [l, r] of [['wiese', 'gewerbe'], ['acker', 'wohnen']]) { const g = bild(l, r, .5); assert.equal(bodenklasse(g, N, 4, 4), 4, l + r); assert.equal(bodenklasse(g, N, 4, 4, true), 0, l + r); }
  // Beet neben Bebauung: auf dem Land bebaut, in der dichten Stadt gesperrt
  const m = bild('wiese', 'wohnen', .5); assert.equal(bodenklasse(m, N, 4, 4), 4); assert.equal(bodenklasse(m, N, 4, 4, true), 0);
  // Eine Hausecke, die nur einen Nachbarn berührt, sperrt auch
  const e = bild('wiese', 'unbekannt', .5); for (let c = 0; c < 3; c++) e[(3 * N + 3) * 4 + c] = 0; assert.equal(bodenklasse(e, N, 4, 4), 0); assert.equal(bodenklasse(e, N, 4, 7), 5);
});
test('Pflanzen: die Wahl passt zu Höhe und Gegend (Anden, Himalaya, Tibet, Äthiopien und andere)', () => {
  assert.ok(ORTE.length >= 20);
  for (const [ort, lat, lon, high, arid, muss, nie] of ORTE) {
    const st = styleOf(lat, lon, high, arid), m = floraMix(st, { lat, lon, high, arid }), da = new Set([...m.wood, ...m.town, ...m.shrubs, ...m.ground, ...m.shore, ...m.brook].map(([n]) => ARTEN[n].key)); if (m.bushes.every(b => !b)) for (const [n] of m.shrubs) da.delete(ARTEN[n].key);
    for (let r = 0; r < 1; r += .04) if (m.trees[2]) da.add(strassenart(st, lat, lon, r, high).art); // auch die Straßenbäume
    for (const k of muss.split(' ').filter(Boolean)) assert.ok(ART[k] !== undefined && da.has(k), `${ort}: ${k} fehlt, da sind ${[...da].join(' ')}`);
    for (const k of [...nie.split(' ').filter(q => q && !q.endsWith('_')), ...(high > 2500 ? TROPISCH.filter(k => !andenpalme(k, lat, lon, high)) : []), ...(Math.abs(lat) < 25 ? MITTE : [])]) assert.ok(ART[k] !== undefined && !da.has(k), `${ort}: ${k} wächst dort nicht, da sind ${[...da].join(' ')}`);
  }
  // Überall auf der Welt: nichts Tropisches über 2500 m, weder in der Landschaft noch an Straßen
  for (let lat = -54; lat <= 66; lat += 8) for (let lon = -180; lon < 180; lon += 15) for (const high of [2520, 3100, 3700, 4400]) for (const arid of [false, true]) {
    const st = styleOf(lat, lon, high, arid), m = floraMix(st, { lat, lon, high, arid }); for (const [n] of [...m.wood, ...m.town, ...m.shrubs, ...m.ground, ...m.shore]) assert.ok(!TROPISCH.includes(ARTEN[n].key) || andenpalme(ARTEN[n].key, lat, lon, high), `${lat} ${lon} ${high}: ${ARTEN[n].key}`);
    for (let r = 0; r < 1; r += .2) assert.ok(!TROPISCH.includes(strassenart(st, lat, lon, r, high).art), `Straße ${lat} ${lon} ${high}`);
  }
  assert.ok(!darf('kaktus', { lat: -13.5, lon: -72, high: 3400 }) && darf('kaktus', { lat: 32.2, lon: -110.9, high: 700, arid: true }));
});
test('Pflanzen: die Mischung passt zur Gegend und nennt nur bekannte Arten', () => {
  const alle = (m: FloraMix) => [...m.wood, ...m.town, ...m.shrubs, ...m.ground, ...m.shore];
  for (let s = 0; s < 32; s++) for (const lat of [-54, -33, -13, 0, 12, 28, 41, 50, 63]) for (const lon of [-72, 10, 105]) for (const high of [0, 900, 2200, 3900, 5200]) for (const arid of [false, true]) {
    const m = floraMix(s, { lat, lon, high, arid }); for (const [n, w] of alle(m)) assert.ok(ARTEN[n] && w > 0 && Number.isFinite(w), `${s} ${lat} ${high}`); assert.equal(m.trees.length, 4); assert.ok(m.trees.every(t => t >= 0 && Number.isFinite(t)));
    if (m.trees[0] > 0) assert.ok(m.wood.length > 0, `kein Baum für Stil ${s}, Breite ${lat}, ${high} m`);
  }
  const hat = (m: FloraMix, k: string) => alle(m).some(([n]) => ARTEN[n].key === k);
  assert.ok(!hat(floraMix(13, { lat: 50, lon: 7, high: 200 }), 'kokospalme')); assert.ok(hat(floraMix(13, { lat: -13, lon: -72, high: 3900 }), 'polylepis'), 'Anden ohne Queñua'); assert.ok(FLORA_TIERS[0].arten < FLORA_TIERS[3].arten);
});
test('Pflanzen: Hochland der Anden trägt Ichu bis 150 m neben der Strecke, der Bergregenwald keine Blumenwiese', () => {
  const da = (lat: number, lon: number, high: number, arid = false) => floraMix(styleOf(lat, lon, high, arid), { lat, lon, high, arid });
  for (const [lat, lon, h] of [[-18.13, -68.97, 4300], [-13.33, -72.2, 3500], [-14.17, -71.37, 3480]] as const) for (const arid of [false, true]) { const m = da(lat, lon, h, arid); assert.ok(m.tufts >= 2 && ARTEN[m.tuft].art === 'boden', `${lat}: ${m.tufts}`); }
  assert.equal(da(-13.95, -71.35, 5050, true).tufts, 0); assert.equal(da(47, 10, 1200).tufts, 0); assert.equal(da(-13.163, -72.545, 2430).tufts, 0);
  const wald = da(-13.163, -72.545, 2430); assert.ok(wald.trees[0] > 500 && wald.wood.some(([n]) => ARTEN[n].art === 'busch'), 'Bergregenwald ohne Unterwuchs');
  assert.equal(sorten(20, -18, 4300)[3], GRASS.ichu); assert.equal(sorten(20, -13.2, 2430)[0], GRASS.nebelwald); assert.equal(sorten(0, 48, 400)[0], GRASS.wiese); assert.equal(sorten(0, 48, 400).length, 9);
  assert.equal(hochgrasMenge(2400, 0), 0); assert.ok(hochgrasMenge(4200, .1) > .95); assert.equal(hochgrasMenge(4200, 1.2), 0); assert.equal(hochgrasMenge(5200, 0), 0);
});
// Welche Pflanze wächst, hängt an der Gegend UND am Platz. Je Zeile: Ort, Breite, Länge, Höhe, trocken, was das offene Land trägt (0 Wiese, 1 Alm, 3 Steppe), Platz laut Karte und Bild, erwartete Platzart, erwartete Grassorte,
// Pflanzen, die am Boden stehen dürfen müssen, und solche, die dort nie stehen
const WALD: Ort = { k: 1, ort: 0, schatten: .9, gruen: true, stein: 0 }, WIESE: Ort = { k: 2, ort: 0, schatten: .05, gruen: true, stein: 0 }, PARK: Ort = { k: 2, ort: .6, schatten: .2, gruen: true, stein: 0 }, HOF: Ort = { k: 4, ort: .7, schatten: 0, gruen: false, stein: 0 }, KIES: Ort = { k: 5, ort: .4, schatten: 0, gruen: true, stein: .8 }, HAIN: Ort = { k: 5, ort: 0, schatten: .8, gruen: true, stein: 0 }, FELD: Ort = { k: 3, ort: 0, schatten: 0, gruen: true, stein: 0 }, WASSER: Ort = { k: 0, ort: 0, schatten: 0, gruen: false, stein: 0 };
const PLAETZE: [string, number, number, number, boolean, number, Ort, Platz, keyof typeof GRASS, string, string][] = [
  ['Kyoto, Fushimi, Zedernwald', 34.97, 135.78, 120, false, 0, WALD, 'wald', 'sasa', 'farn', 'blume grasbusch trockengras ichu'], ['Kyoto, Gion, Gasse', 35, 135.78, 50, false, 0, HOF, 'platz', 'rasen', '', 'blume farn grasbusch'], ['Kyoto, Wiese am Fluss', 35.02, 135.77, 50, false, 0, WIESE, 'wiese', 'gras', 'farn grasbusch', 'blume trockengras'],
  ['Berlin, Tiergarten, Wiese', 52.51, 13.36, 35, false, 0, PARK, 'rasen', 'rasen', '', 'blume farn grasbusch'], ['Berlin, Lustgarten, Kies', 52.52, 13.4, 35, false, 0, KIES, 'platz', 'rasen', '', 'blume farn grasbusch'], ['Berlin, Grunewald', 52.48, 13.24, 50, false, 0, WALD, 'wald', 'waldboden', 'farn', 'blume grasbusch'], ['Berlin, Baumgruppe ohne Kartenfläche', 52.48, 13.24, 50, false, 0, HAIN, 'wald', 'waldboden', 'farn', 'blume grasbusch'],
  ['Lauterbrunnen, Wiese', 46.59, 7.91, 800, false, 0, WIESE, 'wiese', 'wiese', 'blume grasbusch', 'trockengras ichu'], ['Lauterbrunnen, Alm', 46.57, 7.93, 1900, false, 1, WIESE, 'wiese', 'alm', 'blume', 'ichu trockengras'], ['Lauterbrunnen, Bergwald', 46.59, 7.9, 1200, false, 0, WALD, 'wald', 'waldboden', 'farn', 'blume grasbusch'], ['Dorf im Taunus, Acker', 50.2, 8.3, 300, false, 0, FELD, 'acker', 'wiese', '', 'ichu'],
  ['Machu Picchu, Wegrand', -13.163, -72.545, 2430, false, 0, WIESE, 'wiese', 'nebelwald', 'farn', 'blume ichu trockengras'], ['Machu Picchu, Wald', -13.163, -72.545, 2430, false, 0, WALD, 'wald', 'nebelwald', 'farn', 'blume grasbusch ichu'], ['Cusco, Plaza', -13.52, -71.98, 3400, false, 3, KIES, 'platz', 'rasen', '', 'blume ichu farn'], ['Sajama, Hochland', -18.13, -68.97, 4300, true, 3, WIESE, 'wiese', 'ichu', 'ichu', 'blume farn'], ['Titicacasee, Wasser', -15.8, -69.4, 3812, false, 3, WASSER, 'kahl', 'ichu', '', 'blume ichu farn'],
  ['Rio, Wald', -22.95, -43.2, 300, false, 0, WALD, 'wald', 'nebelwald', 'farn', 'blume grasbusch'], ['New York, Central Park', 40.78, -73.97, 30, false, 0, PARK, 'rasen', 'rasen', '', 'blume farn grasbusch'], ['Tafelberg, Hang', -33.95, 18.41, 500, false, 3, WIESE, 'wiese', 'steppe', 'restio', 'blume farn'], ['Marrakesch, Platz', 31.63, -7.99, 460, true, 3, KIES, 'platz', 'rasen', '', 'blume farn trockengras'],
];
test('Pflanzen: was am Boden wächst, passt zu Gegend und Platz (Wald, Wiese, Acker, Park, Platz, Hochland)', () => {
  assert.ok(new Set(PLAETZE.map(p => p[7])).size === 6 && PLAETZE.length >= 18, 'nicht jede Platzart ist dabei');
  for (const [ort, lat, lon, high, arid, grund, o, platz, sorte, muss, nie] of PLAETZE) {
    const st = styleOf(lat, lon, high, arid), m = floraMix(st, { lat, lon, high, arid }), art = platzart(o), da = new Set(WUCHS[art].klein >= .5 ? [...m.ground.map(([n]) => ARTEN[n].key), ...(m.tufts && art !== 'wald' ? [ARTEN[m.tuft].key] : [])].filter(k => art !== 'wald' || imSchatten(k)) : []); assert.equal(art, platz, ort);
    const G = sorten(st, lat, high)[sorteAn(art, grund)]; assert.equal(Object.entries(GRASS).find(([, g]) => g === G)?.[0], sorte, ort); for (const k of muss.split(' ').filter(Boolean)) assert.ok(da.has(k), `${ort}: ${k} fehlt, da sind ${[...da].join(' ')}`); for (const k of nie.split(' ').filter(Boolean)) assert.ok(!da.has(k), `${ort}: ${k} wächst dort nicht`);
    if (art === 'wald') { const p: readonly number[] = G.palette; assert.ok(G.flowers <= .002 && !p.includes(4) && !p.includes(2), ort + ': Wiesenblumen im Schatten'); }
  }
  // Mohn und Kornblume nur in Europa, im Norden (Stil 6) und in Mittelasien (Stil 16)
  for (let lat = -50; lat <= 66; lat += 4) for (let lon = -180; lon < 180; lon += 10) for (const high of [50, 900, 2400]) { const st = styleOf(lat, lon, high), G = sorten(st, lat, high), p: readonly number[] = G[0].palette; if ((lon < -30 || lon > 65) && st !== 16 && st !== 6) assert.ok(!p.includes(4) && !p.includes(6), `Mohn bei ${lat} ${lon}, Stil ${st}`); }
});
test('Neben einer Wehrmauer, auf der die Strecke läuft, wächst nur Niedriges', () => {
  const linie = (x: number[], y: number[], breite: number) => ({ x, z: x.map(() => 0), y, breite, b: [x[0] - breite, x[x.length - 1] + breite, -breite, breite] as [number, number, number, number] });
  const M = mauern([linie([0, 100, 200], [50, 60, 60], 2.45), /* Freitreppe */ linie([0, 60], [5, 12], 11), /* kurzes Tor */ linie([300, 340], [5, 5], 4.6)]); assert.equal(M.length, 1);
  const hoch = (z: number, fuss: number, x = 150) => mauerhoehe(mauerNah(M, x, z), fuss);
  for (const s of [1, -1]) { assert.equal(hoch(s * 5, 56), 3); assert.equal(hoch(s * 17.4, 50), 3); /* am Hang hinunter darf der Baum bis zur Krone reichen, bergauf bleibt es beim Strauch */ assert.equal(hoch(s * 17.6, 50), 11.5); assert.equal(hoch(s * 30, 66), 3); assert.equal(hoch(s * 32.5, 50), Infinity); }
  assert.ok(Math.abs(hoch(20, 50, 50) - 6.5) < 1e-6); assert.equal(hoch(0, 50, 235), Infinity); assert.equal(mauerhoehe(null, 0), Infinity);
});
test('Pflanzen an Häusern: jede Art liegt im Paket, bleibt im Budget, und Kästen füllen genau ihre Länge', () => {
  const I = JSON.parse(readFileSync(pfad('haus.json'), 'utf8')) as { pflanzen: { art: string; tris: [number, number]; nah: string; mittel: string }[] }; assert.deepEqual(I.pflanzen.map(p => p.art).sort(), [...HAUSPFLANZEN].sort()); for (const p of I.pflanzen) { assert.ok(p.nah && p.mittel, p.art + ' ohne Netz'); assert.ok(p.tris[0] <= 290 && p.tris[1] <= 70, `${p.art}: ${p.tris} Dreiecke`); }
  let summe = 0; for (const f of ['haus.json', 'haus.glb', 'haus_nah.glb', 'haus_ast.webp', 'haus_ast_n.webp']) summe += statSync(pfad(f)).size; assert.ok(summe < 400e3, 'Paket haus ' + summe);
  for (let l = .3; l < 4; l += .07) { const [n, s] = kastenstuecke(l); assert.ok(Math.abs(n * s * .5 - l) < 1e-9 && s > .55 && s < 1.51, `Kasten ${l}: ${n} mal ${s}`); }
});
test('Pflanzen: braune Erde im Luftbild einer Stadt wird Rasen, Wege, Dächer und Grün bleiben', () => {
  const eins = (r: number, g: number, b: number, w = 1) => { const d = new Uint8ClampedArray([r, g, b, 255]); stadtrasen(d, 1, () => w); return [...d]; };
  const erde = eins(128, 112, 78); assert.ok(erde[1] > erde[0] * 1.02 && erde[1] > erde[2] * 1.3, 'Erde blieb braun: ' + erde.join(' ')); for (const c of [[150, 148, 146], [168, 96, 72], [84, 108, 56], [230, 226, 214]] as const) assert.deepEqual(eins(c[0], c[1], c[2]).slice(0, 3), [...c]); assert.deepEqual(eins(128, 112, 78, 0).slice(0, 3), [128, 112, 78]); assert.ok(RASENSTADT.has(0) && !RASENSTADT.has(10) && !RASENSTADT.has(20));
});

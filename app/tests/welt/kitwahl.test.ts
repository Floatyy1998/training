import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { auswahl, inTuerkei, medinaHoehe, REGELN, wahl, type Gebaeude, type Verzeichnis } from '../../src/welt/worldkitwahl.ts';
import { kitAt, styleOf } from '../../src/welt/worldstyle.ts';

const da = JSON.parse(readFileSync(new URL('../../public/models/bau/index.json', import.meta.url), 'utf8')) as Verzeichnis;
/** Regel steht schon, der Bausatz wird noch gebaut */
const KOMMT = /^$/; // derzeit fehlt kein Bausatz, auf den eine Regel zeigt
const haus = (lat: number, lon: number, o: Partial<Gebaeude> = {}): Gebaeude => ({ lat, lon, hoch: 50, h: 9, bekannt: true, f: 140, lang: 13, kurz: 10, city: .5, com: false, alt: false, weg: 20, los: .5, hof: false, ufer: 999, ...o });
const erste = (lat: number, lon: number, o: Partial<Gebaeude> = {}) => wahl(haus(lat, lon, o), kitAt(lat, lon, styleOf(lat, lon, o.hoch ?? 50)), da)[0]?.kit;

test('Jede Regel zeigt auf einen Bausatz, den es gibt', () => {
  assert.deepEqual([...new Set(REGELN.map(r => r.kit))].filter(k => !da[k] && !KOMMT.test(k)), []);
});

test('Überall auf der Erde findet jedes Haus einen Bausatz', () => {
  for (let lat = -56; lat <= 78; lat += 3.7) for (let lon = -179; lon < 180; lon += 4.3) for (const h of [2.5, 6, 12, 25, 80]) for (const hoch of [5, 1900, 3600]) assert.ok(erste(lat, lon, { h, hoch }), `${lat} ${lon} ${h}`);
});

test('Bauweise passt zum Ort', () => {
  assert.equal(erste(45.434, 12.338), 'venedig');
  assert.match(erste(34.16, 77.58, { hoch: 3500 })!, /^himalaya/);
  assert.match(erste(36.46, 25.375, { h: 5 })!, /^kykladen/);
  assert.match(erste(25.77, -80.19, { h: 6 })!, /^nordamerika/);
  assert.match(erste(18.466, -66.11)!, /^tropen/);
  assert.match(erste(42.15, 24.75)!, /^osteuropa/);
  assert.equal(erste(40.75, -73.98, { h: 120 }), 'hochhaus');
});

test('Alpen, Venedig, Spanien, Norden: jede Gegend ihre Spielart', () => {
  assert.equal(erste(47.27, 11.39, { h: 12, hoch: 580 }), 'alpen_stadt', 'Innsbruck');
  assert.equal(erste(47.06, 11.5, { h: 7, hoch: 1100 }), 'alpen', 'Dorf in Tirol');
  assert.equal(erste(45.09, 6.07, { h: 7, hoch: 1860 }), 'alpen_fr', "Alpe d'Huez");
  assert.equal(erste(45.165, 6.43, { h: 7, hoch: 1430 }), 'alpen_fr', 'Valloire');
  assert.equal(erste(44.96, 6.88, { h: 7, hoch: 2035 }), 'alpen_west', 'Sestriere bleibt Piemont');
  assert.equal(erste(46.47, 10.37, { h: 12, hoch: 1225 }), 'alpen_stadt_west', 'Bormio');
  { const n = Array.from({ length: 200 }, (_, i) => erste(47.76, 11.56, { h: 10, hoch: 660, los: (i + .5) / 200 })).filter(k => k === 'alpen_markt').length; assert.ok(n > 80 && n < 160, 'Bad Tölz: gut die Hälfte Markthäuser, ' + n); }
  assert.equal(erste(47.49, 11.1, { h: 6.5, hoch: 710, city: .2 }), 'alpen', 'Bauernhaus bei Garmisch');
  assert.equal(erste(48.14, 11.57, { h: 10, hoch: 520 }) === 'alpen_markt', false, 'München bleibt außen vor');
  assert.equal(erste(45.924, 6.87, { h: 12, hoch: 1035 }), 'alpen_fr_stadt', 'Chamonix');
  assert.equal(erste(46.54, 12.135, { h: 7, hoch: 1210 }), 'alpen_west', 'Cortina');
  assert.equal(erste(45.485, 12.417, { h: 6 }), 'venedig_burano', 'Burano');
  assert.equal(erste(45.434, 12.33, { h: 15, f: 300, ufer: 5 }), 'venedig_palazzo', 'am Canal Grande');
  assert.equal(erste(36.74, -5.165, { h: 6, city: .3, hoch: 720 }), 'mittelmeer_pueblo', 'Ronda');
  assert.equal(erste(41.385, 2.17, { h: 14, city: .9, hoch: 12 }), 'mittelmeer_spanien', 'Barcelona');
  assert.equal(erste(38.71, -9.13, { h: 12, city: .8 }), 'mittelmeer_azulejo', 'Lissabon');
  assert.match(erste(50.075, 14.45, { h: 18, city: .9, hoch: 200 })!, /^gruenderzeit_(cz|neu)$/, 'Prag');
  assert.match(erste(52.5, 13.42, { h: 18, city: .9 })!, /^gruenderzeit(_neu)?$/, 'Berlin');
  assert.doesNotMatch(erste(45.05, 6.03, { h: 13, city: .5 })!, /^gruenderzeit/, 'Bourg d’Oisans'); assert.match(erste(48.58, 7.75, { h: 18, city: .9 })!, /^gruenderzeit/, 'Straßburg');
  assert.equal(erste(60.6, 15.6, { h: 6 }), 'norden_schweden', 'Dalarna');
  assert.equal(erste(61.5, 25.7, { h: 6, city: .1 }), 'norden_finnland', 'Finnland');
  assert.equal(erste(60.39, 6.5, { h: 6, city: .2 }), 'norden', 'Norwegen');
});
test('Im Stadtpark steht ohne bekannte Höhe kein vierstöckiges Haus, daneben an der Straße schon', () => {
  for (const [lat, lon] of [[48.8644, 2.3257], [51.507, -.165], [52.514, 13.35], [40.78, -73.965], [35.715, 139.773]]) { const l = (o: Partial<Gebaeude>) => wahl({ ...haus(lat, lon), h: 13, bekannt: false, f: 320, lang: 20, kurz: 16, ...o }, kitAt(lat, lon, styleOf(lat, lon, 50)), da); assert.ok(l({ park: true }).every(o => o.h <= 6), `${lat}`); assert.ok(l({}).some(o => o.h > 6)); assert.ok(l({ park: true, bekannt: true }).some(o => o.h > 6)); }
});
test('Welche Kacheln vorher dran waren und welcher Faden rechnet, ändert kein Haus', () => {
  const art = (kit: string, n: number) => Array.from({ length: n }, () => ({ w: [{ kit, h: 9 }, { kit: 'mitteleuropa', h: 9 }], gewicht: 1 })), kits = (w: ReturnType<typeof auswahl>, l: ReturnType<typeof art>) => w(l, 'mitteleuropa').map(q => q!.kit);
  const w = auswahl(da, 0), wenig = art('japan', 20), erst = kits(w, wenig); assert.equal(erst[0], 'mitteleuropa', '20 Häuser öffnen keinen Bildsatz'); assert.equal(kits(w, art('japan', 200))[0], 'japan');
  assert.deepEqual(kits(w, wenig), erst, 'nach einer anderen Kachel'); assert.deepEqual(kits(auswahl(da, 0), wenig), erst, 'in einem anderen Faden');
  // Gleichstand zweier Bildsätze: Die Reihenfolge der Häuser in der Karte entscheidet nicht
  const a = art('japan', 200), b = art('mittelmeer', 200); assert.deepEqual(kits(w, [...a, ...b]).slice(200), kits(w, [...b, ...a]).slice(0, 200));
  // Passt kein offener Bildsatz, kommt der häufigste der Kachel
  const fremd = [...art('mitteleuropa', 30), { w: [{ kit: 'japan', h: 50 }], gewicht: 1 }]; assert.deepEqual(w(fremd, 'mitteleuropa')[30], { kit: 'mitteleuropa', h: 30 });
});

test('Niederlande, Flandern und Dänemark behalten ihre eigene Bauweise', () => {
  const orte: [string, number, number, RegExp, Partial<Gebaeude>?][] = [
    ['Brügge', 51.209, 3.225, /^amsterdam_bruegge$/], ['Gent', 51.054, 3.72, /^amsterdam_bruegge$/], ['Antwerpen', 51.22, 4.4, /^amsterdam_bruegge$/],
    ['Rotterdam', 51.92, 4.48, /^amsterdam_neu$/], ['Groningen', 53.219, 6.567, /^amsterdam/], ['Enschede', 52.22, 6.895, /^amsterdam/], ['Emmen', 52.785, 6.9, /^amsterdam/],
    ['Lübeck', 53.867, 10.686, /^amsterdam_hanse$/, { f: 200 }], ['Kopenhagen', 55.68, 12.59, /^amsterdam_nord/], ['Malmö', 55.605, 13.0, /^amsterdam_nord|^norden/],
    ['Köln', 50.94, 6.95, /^gruenderzeit/, { h: 15 }], ['Münster', 51.96, 7.63, /^(mitteleuropa|gruenderzeit|fachwerk)/], ['Bocholt', 51.84, 6.62, /^(mitteleuropa|gruenderzeit|fachwerk)/],
  ];
  for (const [name, lat, lon, soll, o] of orte) assert.match(erste(lat, lon, { hoch: 5, ...o })!, soll, name);
  // Ohne Kennzeichen in der Karte wird an der Einkaufsstraße etwa jedes dritte Haus ein Laden
  let n = 0; for (let i = 0; i < 200; i++) if (erste(55.68, 12.58, { hoch: 5, city: .9, weg: 8, los: i / 200 }) === 'amsterdam_nord_laden') n++; assert.ok(n > 45 && n < 75, `${n} von 200 Häusern`);
});

test('Fachwerk: jede Gegend hat ihre eigene Bauweise, zerstörte Großstädte fast keines', () => {
  const anteil = (lat: number, lon: number, soll: RegExp) => { let n = 0; for (let i = 0; i < 300; i++) if (soll.test(erste(lat, lon, { hoch: 4, h: 9, f: 120, lang: 13, alt: true, city: .4, los: i / 300 }) ?? '')) n++; return n / 300; };
  for (const [name, lat, lon, soll] of [['Colmar', 48.079, 7.358, /^fachwerk_elsass$/], ['Straßburg', 48.58, 7.74, /^fachwerk_elsass$/], ['Gengenbach', 48.405, 8.015, /^fachwerk$/], ['Rothenburg', 49.377, 10.179, /^fachwerk$/], ['Schiltach', 48.29, 8.34, /^fachwerk$/],
    ['Boppard', 50.231, 7.59, /^fachwerk_hessen$/], ['Marburg', 50.81, 8.77, /^fachwerk_hessen$/], ['Bernkastel', 49.916, 7.07, /^fachwerk_schiefer$/], ['Freudenberg', 50.899, 7.873, /^fachwerk_schiefer$/], ['Quedlinburg', 51.789, 11.142, /^fachwerk_trauf$/], ['Celle', 52.623, 10.081, /^fachwerk_trauf$/]] as [string, number, number, RegExp][]) {
    const a = anteil(lat, lon, soll), alle = anteil(lat, lon, /^fachwerk/); assert.ok(a > .6 && a < .8, `${name}: ${a}`); assert.ok(alle - a < .02, `${name}: zwei Fachwerkarten gemischt (${alle})`); }
  for (const [name, lat, lon] of [['Köln', 50.938, 6.957], ['Frankfurt', 50.11, 8.68], ['Kassel', 51.315, 9.495], ['Nürnberg', 49.454, 11.077], ['Freiburg', 47.995, 7.85]] as [string, number, number][]) { const a = anteil(lat, lon, /^fachwerk/); assert.ok(a > .04 && a < .22, `${name}: ${a}`); }
});

test('Ostasien: Hongkong, Jiangnan-Altstädte, Taiwan und Hanok-Viertel haben ihre eigene Bauweise', () => {
  const o = (h: number, hoch: number, city = .6) => ({ h, hoch, city, bekannt: true, lang: 12, kurz: 9, f: 108 });
  for (const [name, lat, lon, p, soll] of [
    ['Hongkong Shanghai Street', 22.31, 114.17, o(18, 10, .8), 'ostasien_hongkong'], ['Suzhou Pingjiang', 31.315, 120.63, o(7, 5, .6), 'ostasien_jiangnan'], ['Shanghai Bund Nord', 31.2396, 121.4852, o(32, 4, .9), 'gruenderzeit_int'], ['Shanghai Bund Mitte, zehn Geschosse', 31.2368, 121.4861, o(45, 4, .9), 'gruenderzeit_int'], ['Shanghai Bund Süd', 31.234, 121.4881, o(22, 4, .9), 'gruenderzeit_int'], ['Shanghai, drei Straßen hinter dem Bund', 31.2368, 121.479, o(22, 4, .9), 'ostasien'], ['Sonne-Mond-See', 23.86, 120.91, o(7, 760, .3), 'ostasien_taiwan'], ['Seoul Bukchon', 37.582, 126.985, o(4.5, 60, .6), 'ostasien_hanok'],
  ] as const) assert.equal(erste(lat, lon, p), soll, name);
});

test('Lateinamerika und Anden: Altstädte, Dörfer und Großstädte sehen verschieden aus', () => {
  const o = (h: number, hoch: number, city = .6, bekannt = true) => ({ h, hoch, city, bekannt, lang: 12, kurz: 9, f: 108 });
  for (const [name, lat, lon, p, soll] of [
    ['Cusco San Blas', -13.5148, -71.9745, o(7, 3420), 'anden'], ['Cusco Hatun Rumiyoc', -13.516, -71.976, o(7, 3400), 'anden_inka'], ['Cusco Loreto', -13.5177, -71.9776, o(7, 3400), 'anden_inka'], ['Cusco Außenviertel', -13.54, -71.93, o(9, 3350), 'lateinamerika'], ['Ollantaytambo', -13.258, -72.263, o(5, 2790, .4), 'anden_tal'], ['Maras', -13.335, -72.157, o(4, 3380, .2), 'anden_tal'],
    ['Coporaque', -15.627, -71.647, o(5, 3580, .15), 'anden_dorf'], ['La Paz', -16.5, -68.13, o(12, 3640, .8), 'lateinamerika'], ['La Paz Block', -16.5, -68.13, o(25, 3640, .8), 'lateinamerika_block'],
    ['Bogotá La Candelaria', 4.597, -74.071, o(7, 2640, .7), 'lateinamerika_kolonial'], ['Quito Altstadt', -.22, -78.512, o(8, 2850, .7), 'lateinamerika_quito'], ['Cartagena', 10.4236, -75.5493, o(8, 3), 'lateinamerika_kolonial'],
    ['Buenos Aires', -34.6, -58.39, o(18, 20, .9), 'lateinamerika_stadt'], ['Caminito', -34.6393, -58.3626, o(6, 5), 'lateinamerika_boca'], ['Salvador Pelourinho', -12.9735, -38.51, o(8, 60, .7), 'lateinamerika_brasil'], ['Ouro Preto', -20.3856, -43.5035, o(7, 1150), 'lateinamerika_minas'],
    ['São Paulo', -23.55, -46.63, o(9, 760), 'lateinamerika_br'], ['Rio Copacabana', -22.97, -43.185, o(30, 5, .9), 'lateinamerika_br_block'], ['Oaxaca', 17.0606, -96.7253, o(6, 1550), 'lateinamerika_mexiko'], ['Santiago', -33.44, -70.65, o(9, 550), 'lateinamerika'],
  ] as const) assert.equal(erste(lat, lon, p), soll, name);
  // Steht die Höhe nicht in der Karte, sind Andendörfer eingeschossig
  const dorf = wahl(haus(-15.627, -71.647, o(7, 3580, .15, false)), kitAt(-15.627, -71.647, styleOf(-15.627, -71.647, 3580)), da)[0]; assert.equal(dorf.kit, 'anden_dorf'); assert.ok(dorf.h <= 5, `Dorfhaus ${dorf.h} m`);
});

test('Ab acht Geschossen steht nirgends eine niedrige Bauweise, am warmen Meer der Strandblock', () => {
  const mit = { ...da, hochhaus_strand: da.hochhaus, hochhaus_strand_br: da.hochhaus } as Verzeichnis, orte: [string, number, number][] = [['Copacabana', -22.9715, -43.1853], ['Ipanema', -22.9868, -43.2050], ['Miraflores', -12.1290, -77.0320], ['Waikiki', 21.2768, -157.8270], ['Benidorm', 38.5362, -.1245], ['Tel Aviv', 32.0770, 34.7662], ['Miami Beach', 25.79, -80.1295], ['Durban', -29.8490, 31.0385], ['Cartagena', 10.4000, -75.5550], ['Cusco', -13.5160, -71.9780]];
  for (const [name, lat, lon] of orte) for (const h of [28, 36, 44]) for (const los of [.03, .5, .97]) for (const stoff of [undefined, 'putz', 'beton', 'stein'] as const) for (const bekannt of [true, false]) { const o = { h, los, stoff, bekannt, hoch: name === 'Cusco' ? 3400 : 5, f: 420, lang: 24, kurz: 17 }, b = kitAt(lat, lon, styleOf(lat, lon, o.hoch));
    const fern = wahl(haus(lat, lon, o), b, mit)[0].kit; assert.doesNotMatch(fern, /kolonial|_brasil|_boca|_mexiko|^lateinamerika(_br)?$|_dorf|_kap$|^nordamerika(_aus|_sf)?$|^anden|^gewerbe/, `${name} ${h} m ${stoff}`); if (name !== 'Cusco') assert.equal(wahl(haus(lat, lon, { ...o, ufer: 120 }), b, mit)[0].kit, /Copacabana|Ipanema/.test(name) ? 'hochhaus_strand_br' : 'hochhaus_strand', `${name} am Meer, ${h} m`); }
  // Unter acht Geschossen, am Fluss und im kalten Norden ändert sich nichts
  assert.notEqual(wahl(haus(-22.9715, -43.1853, { h: 14, ufer: 120 }), kitAt(-22.9715, -43.1853), mit)[0].kit, 'hochhaus_strand'); assert.notEqual(wahl(haus(40.71, -74.01, { h: 35, ufer: 50 }), kitAt(40.71, -74.01), mit)[0].kit, 'hochhaus_strand'); assert.notEqual(wahl(haus(53.55, 9.97, { h: 35, ufer: 50 }), kitAt(53.55, 9.97), mit)[0].kit, 'hochhaus_strand');
});

test('In einer Ausgrabung steht nie ein Haus aus dem Bausatz, das gleiche Haus daneben schon', () => {
  const orte: [string, number, number][] = [['Petra', 30.3220, 35.4519], ['Gizeh', 29.9775, 31.1325], ['Machu Picchu', -13.1635, -72.5450], ['Pompeji', 40.7505, 14.4869], ['Angkor', 13.4412, 103.8590]]; let frei = 0;
  for (const [name, lat, lon] of orte) for (const h of [4, 9, 30]) for (const com of [true, false]) { const o = { h, com, f: 138, weg: 20 }, basis = kitAt(lat, lon, styleOf(lat, lon, 50)); assert.deepEqual(wahl(haus(lat, lon, { ...o, staette: true }), basis, da), [], name); frei += wahl(haus(lat, lon, o), basis, da).length; } assert.ok(frei > 0, 'ohne die Angabe wird gebaut');
});
test('Aus Rathaus- und Kirchtürmen wird nie ein Hochhaus, aus schmalen Wohntürmen schon', () => {
  for (const [name, lat, lon, h] of [['Kopenhagen, Rathaus', 55.6756, 12.5705, 106], ['Prag', 50.087, 14.421, 65], ['Rio', -22.9715, -43.1853, 45], ['New York, Trinity Church', 40.7081, -74.0121, 86]] as const) { const o = { h, bekannt: true, f: 100, lang: 10, kurz: 10 }, ohne = wahl(haus(lat, lon, o), kitAt(lat, lon), da), mit = wahl(haus(lat, lon, { ...o, turm: true }), kitAt(lat, lon), da); assert.match(ohne[0].kit, /^hochhaus/, name + ': ohne die Angabe ein Hochhaus, sonst prüft dieser Test nichts'); assert.ok(mit.length > 0, name + ': es bleibt ein Haus'); assert.ok(mit.every(w => !w.kit.startsWith('hochhaus')), name); }
});

test('Museum, Tempelhalle und Amt werden nie Gewerbehalle oder Glasturm, die gleiche Halle ohne Angabe schon', () => {
  // Nara, Nationalmuseum: 2808 m², flach, im Park
  const halle = { f: 2808, lang: 78, kurz: 36, h: 11, city: .2, com: false } as const, orte: [string, number, number][] = [['Nara', 34.6835, 135.8375], ['Peking', 39.916, 116.397], ['Rom', 41.8986, 12.4769], ['Berlin', 52.5186, 13.3976]];
  for (const [name, lat, lon] of orte) {
    const ohne = erste(lat, lon, halle);
    for (const art of ['sakral', 'kultur', 'amt', 'bildung', 'krankenhaus', 'bahn', 'burg'] as const) assert.doesNotMatch(erste(lat, lon, { ...halle, art })!, /^gewerbe|^hochhaus/, `${name} ${art}, ohne Angabe ${ohne}`);
    assert.doesNotMatch(erste(lat, lon, { ...halle, beiStaette: true })!, /^gewerbe|^hochhaus/, name + ' im Tempelgelände');
    assert.equal(erste(lat, lon, { ...halle, art: 'gewerbe', beiStaette: true }), ohne, name + ' Gewerbe im Gelände bleibt, was es ohne Angabe wäre');
  }
  assert.match(erste(34.6835, 135.8375, halle)!, /^gewerbe/, 'ohne Angabe ist die Halle in Nara eine Gewerbehalle: Die Regel hat also etwas zu tun');
  // 45 m hoch: Museum nie Glasturm, Amt darf
  assert.doesNotMatch(erste(52.5186, 13.3976, { h: 45, f: 900, lang: 32, kurz: 28, city: .8, art: 'kultur' })!, /^hochhaus/); assert.match(erste(52.5186, 13.3976, { h: 45, f: 900, lang: 32, kurz: 28, city: .8, art: 'amt' })!, /^hochhaus/);
});

test('Hochhäuser bleiben nahe einer Kirche oder einem Park Hochhäuser; ein hohes Museum in New York steht in Stein', () => {
  const ny: [number, number] = [40.7794, -73.9632], turm = { h: 80, f: 900, lang: 32, kurz: 28, city: .9, com: true };
  assert.match(erste(...ny, { ...turm, beiStaette: true })!, /^hochhaus/); assert.equal(erste(...ny, { ...turm, beiStaette: true }), erste(...ny, turm));
  assert.match(erste(25.034, 121.5645, { ...turm, beiStaette: true })!, /^hochhaus/, 'Taipeh');
  for (const art of ['kultur', 'sakral'] as const) for (const h of [28, 45]) { const k = erste(...ny, { h, f: 2400, lang: 60, kurz: 40, city: .9, art })!; assert.doesNotMatch(k, /^hochhaus|^gewerbe|^lateinamerika/, `New York ${art} ${h} m: ${k}`); }
  assert.doesNotMatch(erste(48.853, 2.3499, { h: 35, f: 4800, lang: 120, kurz: 40, city: .9, art: 'sakral' })!, /^hochhaus|^gewerbe|^lateinamerika/, 'Paris');
});

test('Talorte der französischen Alpen bauen französisch, Grenoble und Genf nicht als Bergdorf', () => {
  assert.equal(erste(45.0556, 6.0303, { hoch: 720, city: .35, h: 7 }), 'alpen_fr'); assert.equal(erste(45.0556, 6.0303, { hoch: 720, city: .35, h: 13 }), 'alpen_fr_stadt');
  assert.equal(erste(45.2767, 6.3456, { hoch: 560, city: .5, h: 7 }), 'alpen_fr', 'Saint-Jean-de-Maurienne');
  for (const [name, lat, lon, hoch, city] of [['Grenoble', 45.1885, 5.7245, 215, .9], ['Genf', 46.204, 6.143, 375, .9], ['Genf Vorort', 46.19, 6.2, 400, .4], ['Annecy', 45.8992, 6.1294, 448, .8]] as const) for (const h of [7, 13]) assert.doesNotMatch(erste(lat, lon, { hoch, city, h })!, /^alpen/, `${name} ${h} m`);
});

test('Schottische Steinmietshäuser stehen nur in Schottland: Stein in London wird Stuck, in Edinburgh das Mietshaus', () => {
  for (const h of [10, 16, 30]) for (const los of [.05, .5, .95]) { const o = { h, los, stoff: 'stein' as const, city: .9, f: 400, lang: 35, kurz: 12 };
    assert.doesNotMatch(erste(51.5155, -.0815, o)!, /schott|dorf|irland/, `Bishopsgate ${h} m`); assert.doesNotMatch(erste(51.507, -.02, o)!, /schott|dorf|irland/, `Docklands ${h} m`); assert.equal(erste(55.9495, -3.19, o), 'london_schott', `Edinburgh ${h} m`); assert.notEqual(erste(51.381, -2.36, o), 'london_schott', `Bath ${h} m`); }
  assert.doesNotMatch(erste(51.507, -.02, { h: 7, stoff: 'stein', city: .9 })!, /schott|dorf|irland/, 'niedriges Steinhaus in London ist kein Dorfhaus');
});

test('In den Einkaufsvierteln Japans stehen Geschäftshäuser, keine Holzhäuser', () => {
  for (const [name, lat, lon] of [['Shibuya', 35.6596, 139.7004], ['Shinjuku', 35.6925, 139.7005], ['Ginza', 35.6717, 139.765], ['Akihabara', 35.6995, 139.7715], ['Dotonbori', 34.6687, 135.5013]] as [string, number, number][]) for (let i = 0; i < 20; i++) for (const o of [{ bekannt: false, h: 5, f: 60, lang: 9, kurz: 7 }, { bekannt: false, h: 14 }, { h: 6, f: 90, lang: 11 }, { h: 34 }, { h: 34, com: true }]) {
    const w = wahl(haus(lat, lon, { city: .9, los: i / 20, ...o }), kitAt(lat, lon, styleOf(lat, lon, 20)), da)[0]; assert.equal(w.kit, 'japan_city', `${name} ${JSON.stringify(o)}`); if (o.bekannt === false) assert.ok(w.h >= 21 && w.h <= 38, `${name}: sechs bis zwölf Geschosse, nicht ${w.h} m`);
  }
  // Außerhalb bleibt es beim Wohnhaus
  assert.ok([...Array(20)].some((_, i) => erste(35.64, 139.66, { h: 6, f: 90, lang: 11, city: .3, los: i / 20 }) === 'japan_haus'));
});

test('Offene Ladenhäuser stehen genau in der Altstadt von Hanoi und an der Yanaka Ginza', () => {
  for (let i = 0; i < 20; i++) for (const o of [{ bekannt: false, h: 11 }, { h: 5, f: 60, lang: 15, kurz: 4 }, { h: 14, f: 300, lang: 24, com: true }]) { const los = i / 20, hoehe = (lat: number, lon: number, von: number, bis: number) => { const w = wahl(haus(lat, lon, { ...o, los, weg: 6 }), kitAt(lat, lon, styleOf(lat, lon, 15)), da)[0]; assert.ok(w.h >= von && w.h <= bis, `${lat} ${lon}: ${w.h} m`); };
    for (const [lat, lon] of [[21.0336, 105.8501], [21.0334, 105.847], [21.0365, 105.8485]]) { assert.equal(erste(lat, lon, { ...o, los }), 'suedostasien_hanoi', `Hanoi ${lat} ${lon}`); hoehe(lat, lon, 7, 17.4); }
    // Französisches Viertel, Westsee, Saigon, Hoi An: wie bisher
    for (const [lat, lon] of [[21.022, 105.85], [21.06, 105.83], [21.0336, 105.84], [10.776, 106.7]]) assert.equal(erste(lat, lon, { ...o, los, city: .9 }), 'suedostasien_vn', `${lat} ${lon}`);
    if (o.h > 13) continue;
    for (const [lat, lon] of [[35.7276, 139.7652], [35.7275, 139.7645]]) { assert.equal(erste(lat, lon, { ...o, los, weg: 6 }), 'japan_ginza', `Yanaka ${lat} ${lon}`); hoehe(lat, lon, 5.4, 6.4); assert.notEqual(erste(lat, lon, { ...o, los, weg: 25 }), 'japan_ginza', 'zweite Reihe'); for (const [weg, soll] of [[6, true], [25, false]] as const) assert.equal(wahl(haus(lat, lon, { ...o, los, weg }), 'japan', da)[0].kit === 'japan_ginza', soll, 'Kachel mit Mitte außerhalb des alten Viertels'); }
    for (const [lat, lon] of [[35.7255, 139.767], [35.7295, 139.7665], [35.7264, 139.7628]]) assert.notEqual(erste(lat, lon, { ...o, los, weg: 6 }), 'japan_ginza', `Wohngasse ${lat} ${lon}`); }
  assert.notEqual(erste(21.0336, 105.8501, { h: 20, f: 2500, lang: 60, kurz: 40 }), 'suedostasien_hanoi', 'Markthalle und Kaufhaus');
});

test('Korea: Villa-Häuser, Schilderläden und weiße Wohnscheiben, Hanok nur in den alten Vierteln', () => {
  const o = (h: number, mehr = {}) => ({ h, hoch: 40, city: .45, bekannt: true, lang: 15, kurz: 12, f: 180, weg: 20, ...mehr });
  for (let i = 0; i < 20; i++) { const los = i / 20;
    for (const [name, lat, lon, p, soll] of [
      ['Mangwon, Wohngasse', 37.556, 126.905, o(12), /^korea_villa$/], ['Jongno, zehn Geschosse', 37.5703, 126.9905, o(30, { city: .4 }), /^korea_(laden|buero)$/], ['Mangwon, Laden', 37.556, 126.905, o(12, { com: true }), /^korea_laden$/], ['Jongno, Gasse mit Läden', 37.5703, 126.9905, o(11, { com: true, city: .95 }), /^korea_laden$/],
      ['Haeundae, Wohnscheibe', 35.163, 129.16, o(60, { f: 900, lang: 60, kurz: 14 }), /^(korea_apt|hochhaus_korea)$/], ['Turm über 110 m', 35.158, 129.16, o(180, { f: 1500, lang: 40 }), /^hochhaus_korea$/], ['Seoul, Altstadt, Büroturm', 37.568, 126.985, o(70, { f: 1500, lang: 45 }), /^(korea_buero|hochhaus_korea)$/],
      ['Dalmaji-Hang', 35.16, 129.18, o(7), /^korea_(hang|villa)$/], ['Bukchon', 37.582, 126.985, o(4, { f: 100 }), /^ostasien_hanok$/], ['Taipeh', 25.04, 121.52, o(14), /^ostasien_taiwan$/], ['Tokio', 35.64, 139.66, o(14), /^japan/],
    ] as const) assert.match(erste(lat, lon, { ...p, los }) ?? '', soll, `${name} ${los}`); }
  // Kein chinesisches Schild in Korea: vor dem allgemeinen Satz steht immer einer aus Korea
  for (const h of [5, 12, 20, 30, 48, 99, 180]) for (const f of [60, 400, 1500, 4000]) for (const [lat, lon] of [[37.5703, 126.9905], [35.158, 129.16]]) { const l = wahl(haus(lat, lon, o(h, { f, lang: Math.sqrt(f) * 1.3 })), kitAt(lat, lon, styleOf(lat, lon, 20)), da).map(w => w.kit), k = l.findIndex(q => q.startsWith('korea_')), c = l.indexOf('ostasien'); assert.ok(k >= 0 && (c < 0 || k < c), `${h} m, ${f} m²: ${l}`); }
  const anteil = (soll: string, lat: number, lon: number, p: object) => [...Array(200)].filter((_, i) => erste(lat, lon, { ...p, los: i / 200 }) === soll).length / 200;
  assert.ok(anteil('korea_apt', 35.163, 129.16, o(60, { f: 900, lang: 60, kurz: 14 })) > .55, 'Wohnscheiben'); /* Korea2: ohne Höhe in der Karte (geschätzt 11 m) */ assert.ok(anteil('ostasien_hanok', 37.5815, 126.985, o(11, { bekannt: false, f: 90 })) > .75, 'Bukchon ohne Höhe'); assert.equal(anteil('korea_apt', 37.5815, 126.985, o(45, { bekannt: false, f: 600 })), 0, 'Bukchon ohne Wohnscheibe'); assert.ok([...Array(50)].every((_, i) => wahl(haus(35.158, 129.128, o(55, { bekannt: false, f: 220, los: i / 50 })), 'ostasien', da)[0].h <= 21), 'keine Nadeln in Suyeong'); assert.ok(anteil('korea_hang', 35.16, 129.18, o(7)) > .6, 'Hang'); assert.equal(anteil('korea_hang', 35.2, 129.08, o(7)), 0, 'Ebene von Busan');
});

test('Sydney: Ziegelblöcke, Ladenzeilen und Strandpavillon, im übrigen Australien wie bisher', () => {
  const o = (h: number, mehr = {}) => ({ h, hoch: 20, city: .5, bekannt: true, lang: 16, kurz: 13, f: 220, weg: 12, ...mehr }), alle = new Set<string>();
  for (let i = 0; i < 20; i++) { const los = i / 20, k = (lat: number, lon: number, p: object) => erste(lat, lon, { ...p, los }) ?? '';
    const b = k(-33.8935, 151.268, o(11)); alle.add(b); assert.match(b, /^australien_(fed|deco)$/); assert.equal(k(-33.8935, 151.268, o(5)), 'australien_haus'); assert.equal(k(-33.8915, 151.275, o(9, { com: true })), 'australien_laden'); assert.equal(k(-33.8915, 151.2765, o(6, { ufer: 90, f: 1500, lang: 90 })), 'australien_pavillon');
    assert.equal(k(-37.81, 144.99, o(6)), 'nordamerika_aus', 'Melbourne'); assert.doesNotMatch(k(40.7, -73.95, o(11)), /australien/, 'New York'); }
  assert.equal(alle.size, 2, 'Federation und Art déco gemischt');
  // Bondi: auch andere Badeorte im Süden, aber nur am Wasser; Hobart und Cairns bleiben beim Holzhaus
  for (const [lat, lon] of [[-32.93, 151.785], [-34.425, 150.9], [-31.995, 115.755], [-34.98, 138.515], [-37.868, 144.976]]) { assert.match(erste(lat, lon, o(11, { ufer: 120 })) ?? '', /^australien_(fed|deco)$/); assert.equal(erste(lat, lon, o(5, { ufer: 120, los: .3 })), 'australien_haus'); assert.equal(erste(lat, lon, o(5)), 'nordamerika_aus'); }
  for (const [lat, lon] of [[-42.89, 147.33], [-16.92, 145.77]]) assert.equal(erste(lat, lon, o(6, { ufer: 120 })), 'nordamerika_aus');
});

// NY2: Manhattan
test('Manhattan: nie ein Holzhaus und keine Halle, auf keiner Grafikstufe; je Viertel Brownstone, Loft, Steinturm oder Glas', () => {
  const HOLZ = /^(nordamerika|nordamerika_aus|nordamerika_sf|gewerbe.*|welt.*|lateinamerika.*)$/, orte: [string, number, number][] = [['Chelsea', 40.7455, -74.0015], ['Meatpacking', 40.7405, -74.0065], ['Times Square', 40.758, -73.9857], ['Garment District', 40.7505, -73.99], ['SoHo', 40.7235, -74], ['Upper West Side', 40.785, -73.975], ['Harlem', 40.81, -73.95], ['Brooklyn Heights', 40.697, -73.993]];
  const liste = (lat: number, lon: number) => { const l: ReturnType<typeof wahl>[] = []; for (let i = 0; i < 40; i++) for (const h of [4, 9, 14, 19, 24, 33, 60, 170]) for (const f of [60, 300, 2500]) for (const weg of [3, 20]) l.push(wahl(haus(lat, lon, { los: (i + .5) / 40, h, f, lang: Math.sqrt(f) * 1.4, kurz: Math.sqrt(f) * .7, weg, city: .8, com: i % 2 > 0, bekannt: i % 3 > 0 }), kitAt(lat, lon, styleOf(lat, lon, 10)), da)); return l; };
  for (const [name, lat, lon] of orte) { const l = liste(lat, lon); for (const w of l) { assert.ok(w.length > 1, name); for (const q of w) assert.doesNotMatch(q.kit, HOLZ, name); }
    for (const tier of [0, 1, 2, 3]) { const k = auswahl(da, tier)(l.map(w => ({ w, gewicht: 1 })), 'nordamerika'); for (const q of k) assert.doesNotMatch(q!.kit, HOLZ, `${name} Stufe ${tier}`); assert.ok(new Set(k.map(q => da[q!.kit].satz)).size <= [2, 3, 3, 4][tier]); } }
  const anteil = (muster: RegExp, lat: number, lon: number, o: Partial<Gebaeude>) => Array.from({ length: 200 }, (_, i) => erste(lat, lon, { city: .9, ...o, los: (i + .5) / 200 })!).filter(k => muster.test(k)).length / 200;
  assert.equal(anteil(/^nordamerika_stadt$/, 40.785, -73.975, { h: 14 }), 1, 'Upper West Side: Brownstone'); assert.ok(anteil(/^nordamerika_loft$/, 40.7235, -74, { h: 20 }) > .6, 'SoHo: Gusseisen');
  assert.ok(anteil(/^hochhaus$/, 40.758, -73.98, { h: 160 }) > .7, 'Midtown: Glas'); assert.ok(anteil(/^hochhaus_ny$/, 40.785, -73.975, { h: 55 }) > .7, 'Central Park West: Stein'); assert.ok(anteil(/^hochhaus/, 40.7585, -73.9862, { h: 24, f: 900 }) === 1, 'Sockel am Times Square'); assert.equal(anteil(/^nordamerika_main$|^nordamerika_loft$/, 40.7405, -74.0065, { h: 14, weg: 4 }), 1, 'an der High Line keine Freitreppe');
  // Rundum bleibt es beim Holzhaus
  assert.equal(erste(40.62, -74.35, { h: 6, city: .2 }), 'nordamerika', 'New Jersey'); assert.equal(erste(41.05, -73.6, { h: 6, city: .2 }), 'nordamerika', 'Connecticut');
});
// Madrid2:
test('Marrakesch: niedrige Häuser aus rotem Lehm, nie ein Turm, auch wenn die Karte eine Höhe nennt oder keine kennt', () => {
  for (const [lat, lon] of [[31.6258, -7.9892], [31.6305, -7.987], [31.6229, -7.9854], [31.641, -7.98]]) for (const h of [3, 9, 16, 21.6, 45]) for (const bekannt of [true, false]) for (const com of [true, false]) for (const los of [.02, .5, .97]) {
    const l = wahl(haus(lat, lon, { h, bekannt, com, los, hoch: 466, city: .9, f: 40, lang: 8, kurz: 5 }), kitAt(lat, lon, styleOf(lat, lon, 466)), da); assert.equal(l[0].kit, 'wueste_medina'); assert.ok(l.every(o => /^wueste/.test(o.kit) && o.h >= 3 && o.h <= 11.5), `${h} ${bekannt}`); }
  for (let p = 0; p <= 1; p += .1) { const h = medinaHoehe(31.63, -7.988, false, p, 21.6); assert.ok(h >= 4 && h <= 9, 'ohne Angabe ein bis zwei Geschosse'); }
  assert.equal(medinaHoehe(31.63, -7.988, true, .5, 71), 71, 'bekannte Höhe bleibt');
  /* Pavillons im Retiro: ohne Angabe höchstens zwei Geschosse, die Häuser an der Calle de Alcalá daneben bleiben */ const hoch = (lat: number, lon: number, bekannt: boolean) => wahl(haus(lat, lon, { h: 19, bekannt, los: .5, hoch: 660, city: .8 }), kitAt(lat, lon, styleOf(lat, lon, 660)), da)[0].h;
  assert.ok(hoch(40.419, -3.6834, false) <= 6.6); assert.equal(hoch(40.419, -3.6834, true), 19); assert.ok(hoch(40.4222, -3.6834, false) > 12); assert.equal(medinaHoehe(30.04, 31.24, false, .5, 21.6), 21.6, 'Kairo bleibt');
});

// Tuerkei: Anfang
test('Türkei: eigene Häuser im ganzen Land, nie Schilder der Nachbarn', () => {
  const orte: [string, number, number][] = [['Istanbul', 41.01, 28.95], ['Edirne', 41.675, 26.56], ['Ankara', 39.92, 32.85], ['Izmir', 38.45, 27.18], ['Antalya', 36.9, 30.69], ['Adana', 37, 35.32], ['Trabzon', 41, 39.72], ['Konya', 37.87, 32.48], ['Van', 38.5, 43.38], ['Erzurum', 39.9, 41.27], ['Gaziantep', 37.06, 37.38], ['Diyarbakır', 37.91, 40.24], ['Çanakkale', 40.15, 26.41], ['Marmaris', 36.85, 28.27], ['Samsun', 41.29, 36.33], ['Kars', 40.6, 43.1], ['Artvin', 41.18, 41.82], ['Antakya', 36.2, 36.16]];
  for (const [n, a, b] of orte) { assert.ok(inTuerkei(a, b), n + ' liegt in der Türkei'); for (const h of [4, 9, 16, 28]) for (const city of [.1, .5, .95]) for (let i = 0; i < 12; i++) for (const bekannt of [true, false]) { const w = wahl(haus(a, b, { h, city, bekannt, los: (i + .5) / 12 }), kitAt(a, b), da); assert.match(w[0].kit, /^tuerkei_|^mittelmeer_dorf_tr$/, `${n} ${h} m`); assert.ok(w.filter(o => o.kit.startsWith('tuerkei')).length >= 2, n + ': Ausweichplatz aus demselben Bildsatz'); } }
  for (const [n, a, b] of [['Lesbos', 39.1, 26.55], ['Chios', 38.37, 26.13], ['Samos', 37.75, 26.97], ['Kos', 36.89, 27.29], ['Rhodos', 36.44, 28.22], ['Kastellorizo', 36.15, 29.59], ['Alexandroupoli', 40.85, 25.87], ['Burgas', 42.5, 27.47], ['Batumi', 41.64, 41.63], ['Gjumri', 40.79, 43.85], ['Aleppo', 36.2, 37.16], ['Latakia', 35.52, 35.79], ['Kyrenia', 35.34, 33.32]] as [string, number, number][]) { assert.equal(inTuerkei(a, b), false, n); assert.equal(erste(a, b)?.startsWith('tuerkei'), false, n); }
});

test('Istanbul: Stein in Beyoğlu, Holz in Sultanahmet, Bögen am Basar, alles aus einem Bildsatz', () => {
  const teil = (a: number, b: number, o: Partial<Gebaeude>) => { const z: Record<string, number> = {}; for (let i = 0; i < 400; i++) { const k = erste(a, b, { ...o, los: (i + .5) / 400 })!; z[k] = (z[k] ?? 0) + 1 / 400; } return (k: string) => z[k] ?? 0; };
  const bey = teil(41.031, 28.977, { h: 17, city: .95 }); assert.ok(bey('tuerkei_stein') > .7 && bey('tuerkei_beton') > .1, 'Beyoğlu');
  const sul = teil(41.004, 28.974, { h: 9, city: .7 }); assert.ok(sul('tuerkei_holz') > .65, 'Sultanahmet'); assert.equal(teil(41.004, 28.974, { h: 18 })('tuerkei_holz'), 0, 'kein Holzhaus mit sechs Geschossen');
  assert.ok(teil(41.032, 28.948, { h: 9, f: 80 })('tuerkei_balat') > .45, 'Balat'); assert.ok(teil(41.01, 28.968, { h: 8, f: 900 })('tuerkei_han') > .7, 'Großer Basar'); assert.ok(teil(41.06, 29.01, { h: 17, city: .7 })('tuerkei_beton') > .9, 'Beşiktaş');
  assert.equal(erste(41.08, 29.01, { h: 120 }), 'hochhaus', 'Levent'); assert.match(erste(37.035, 27.43, { h: 6 })!, /^kykladen/, 'Bodrum bleibt weiß');
  assert.equal(new Set(Object.keys(da).filter(k => k.startsWith('tuerkei')).map(k => da[k].satz)).size, 1, 'ein Bildsatz'); assert.equal(erste(41.031, 28.977, { h: 17, art: 'amt' }), 'tuerkei_stein', 'Amt in Beyoğlu');
});
// Tuerkei: Ende

// Kern N: Bilder eines Nutzers mit Holzhaus und Turmwand galten als Außenalster, waren aber der Stanley Park in Vancouver. Beide Orte bleiben auseinander
test('An der Außenalster steht nie ein nordamerikanisches Haus, in Vancouver schon', () => {
  for (const [lat, lon] of [[53.5628, 10.0037], [53.5735, 9.9965], [53.5862, 10.0005], [53.5758, 10.0165], [53.5605, 10.0145]]) for (const h of [5, 8, 12, 18, 24, 34]) for (const city of [.1, .4, .9]) for (let i = 0; i < 20; i++) { const k = erste(lat, lon, { h, city, los: (i + .5) / 20 })!; assert.doesNotMatch(k, /^nordamerika|^hochhaus/, `${lat} ${lon} ${h}`); }
  assert.match(erste(49.2934, -123.134, { h: 8 })!, /^nordamerika/, 'West End');
});
test('Türme über 50 m bleiben Hochhäuser', () => {
  for (const [ort, lat, lon] of [['Lujiazui', 31.236, 121.505], ['Manhattan', 40.755, -73.98], ['Frankfurt', 50.112, 8.67], ['Shinjuku', 35.69, 139.692], ['Vancouver', 49.2859, -123.1236], ['Berliner Tor', 53.5543, 10.0219]] as const) assert.equal(erste(lat, lon, { h: 90, f: 700, lang: 30, kurz: 23 }), 'hochhaus', ort);
  const haus1 = (kit: string, h: number, n: number) => Array.from({ length: n }, () => ({ w: [{ kit, h }, { kit: 'mitteleuropa', h }], gewicht: 1 })), l = (n: number) => [...haus1('mitteleuropa', 9, 900), ...haus1('hochhaus', 80, n)];
  assert.equal(auswahl(da, 1)(l(6), 'mitteleuropa').at(-1)!.kit, 'hochhaus', 'sechs Türme bekommen ihren Bildsatz'); 
});
// Kern O: Hamburg 53.5519,10.0214: Zwei Türme von 57 und 62 m standen als Giebelhaus aus Klinker
test('Auch ein einzelner Turm bekommt nie ein Giebeldach', () => {
  const haus1 = (kit: string, h: number, n: number) => Array.from({ length: n }, () => ({ w: [{ kit, h }, ...(kit === 'mitteleuropa' ? [] : [{ kit: 'mitteleuropa', h }])], gewicht: 1 })), nur = (h: number) => auswahl(da, 1)([...haus1('mitteleuropa', 9, 900), ...haus1('hochhaus', h, 1)], 'mitteleuropa').at(-1)!;
  assert.deepEqual(nur(57), { kit: 'hochhaus', h: 57 }); assert.equal(nur(45).kit, 'mitteleuropa', 'unter 50 m wie bisher, der Bildsatz lohnt nicht');
  const voll = auswahl(da, 1)([...haus1('mitteleuropa', 9, 900), ...haus1('gruenderzeit', 20, 900), ...haus1('amsterdam', 12, 900), ...haus1('hochhaus', 62, 1)], 'mitteleuropa').at(-1)!; assert.ok(da[voll.kit].flach && !/^gewerbe|^hochhaus/.test(voll.kit), 'kein Platz mehr: ' + voll.kit); assert.equal(voll.h, 62);
});

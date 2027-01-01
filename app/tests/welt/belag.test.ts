import assert from 'node:assert/strict'; import { existsSync, readFileSync } from 'node:fs'; import { test } from 'node:test';
import { BILD, BORD, BRIGHT, MATS, MEAN, ORDER, ROWS, rulesOf, specOf, type Way } from '../../src/welt/worldroads.ts'; import { styleOf } from '../../src/welt/worldstyle.ts';

const regeln = (lat: number, lon: number, high = 0) => rulesOf(styleOf(lat, lon, high), lat, lon), name = (m: number) => MATS[m] as string;
test('Straßenbeläge: jede Stadt hat ihr eigenes Pflaster', () => {
  const orte: [string, number, number, string, string?][] = [ // Ort, Breite, Länge, Gehweg, Bordstein
    ['Berlin', 52.517, 13.389, 'gehbahn'], ['New York', 40.748, -74.004, 'betonfeld', 'bord_stahl'], ['Paris', 48.859, 2.294, 'gussasphalt'], ['London', 51.508, -.128, 'steinplatten'],
    ['Amsterdam', 52.37, 4.89, 'klinker'], ['Lissabon', 38.71, -9.14, 'calcada'], ['Rio', -22.97, -43.185, 'calcada'], ['Madrid', 40.417, -3.703, 'kachel'], ['Prag', 50.087, 14.42, 'mosaik'],
    ['Tokio', 35.66, 139.7, 'verbund'], ['Seoul', 37.57, 126.98, 'verbund'], ['Delhi', 28.65, 77.23, 'zickzack', 'bord_streifen'], ['Venedig', 45.435, 12.335, 'steinplatten'], ['Wien', 48.208, 16.37, 'gussasphalt'], ['Buenos Aires', -34.6, -58.38, 'kachel']];
  for (const [ort, lat, lon, geh, bord] of orte) { const R = regeln(lat, lon); assert.equal(name(R.walk), geh, ort + ': Gehweg'); if (bord) assert.equal(name(R.kerb), bord, ort + ': Bordstein'); }
  assert.ok(new Set(orte.map(o => o[3])).size >= 9);
});
test('Straßenbeläge: Tabellen gleich lang, jedes Bild vorhanden', () => {
  for (const l of [BRIGHT, MEAN, BILD]) assert.equal(l.length, MATS.length); for (const b of BORD) assert.match(name(b), /^bord/); assert.equal(new Set(ORDER).size, ORDER.length);
  BILD.forEach((b, i) => { if (name(i) === 'stahl') return; for (const f of [b.farbe + (b.gross ?? ''), b.farbe + '_k', (b.relief ?? b.farbe) + '_n', ...(b.bahn ? [b.bahn, b.bahn + '_k', b.bahn + '_n'] : [])]) assert.ok(existsSync(`public/world/strasse/${f}.webp`), name(i) + ': ' + f); });
});
test('Straßenbeläge: überall auf der Welt gültige Beläge und Markierungen', () => {
  const weg = (cls: string, sub = ''): Way => ({ cls, sub, service: '', unpaved: false, paved: false, bridge: false, oneway: false, ramp: false, area: false, pts: new Float32Array([0, 0, 10, 0]), holes: [] });
  for (let lat = -54; lat <= 70; lat += 3.1) for (let lon = -178; lon < 180; lon += 4.7) { const R = regeln(lat, lon);
    for (const m of [R.walk, R.kerb, R.plaza, R.square, ...(R.lane < 0 ? [] : [R.lane])]) assert.ok(MATS[m], `${lat}, ${lon}: Belag ${m}`);
    for (const city of [0, .5, .9]) for (const w of [weg('primary'), weg('minor'), weg('service'), weg('path', 'footway'), weg('path', 'steps'), weg('path', 'pedestrian'), weg('track')]) { const s = specOf(w, R, city); assert.ok(s && MATS[s.mat] && s.row < ROWS && s.half > 0, `${lat}, ${lon}: ${w.cls} ${w.sub}`); } }
});
test('Steingrößen: jedes Pflasterbild ergibt Steine im echten Maß, Tabellen des Aussehens vollständig', () => {
  const text = readFileSync('src/welt/worldroadlook.ts', 'utf8'), liste = (n: string) => { const m = text.match(new RegExp('const ' + n + '[^=]*= \\[([^;]*)\\];')); assert.ok(m, n + ' nicht gefunden'); return m![1]; };
  const SIZE = liste('SIZE').split(',').map(Number), ROUGH = liste('ROUGH').split(','), RASTER = liste('RASTER').split('],'); assert.equal(SIZE.length, MATS.length, 'SIZE'); assert.equal(ROUGH.length, MATS.length, 'ROUGH'); assert.equal(RASTER.length, MATS.length, 'RASTER');
  /** Steine quer im Bild (gezählt am Foto), kleinstes und größtes echtes Maß in Metern */ const stein: Record<string, [number, number, number]> = { pflaster: [8, .09, .2], pflaster_gross: [8, .2, .3], steinplatten: [3, .35, .6], klinker: [8.2, .17, .22], mosaik: [15, .04, .1], calcada: [15, .04, .08], platten: [5, .3, .5], /* 18 Reihen im Bild */ bogen: [18, .09, .14] };
  let n = 0; MATS.forEach((m, i) => { const s = stein[m as string]; if (!s) return; n++; const cm = SIZE[i] / s[0]; assert.ok(cm >= s[1] && cm <= s[2], `${m}: ${(cm * 100).toFixed(1)} cm, echt ${s[1] * 100} bis ${s[2] * 100} cm`); }); assert.equal(n, Object.keys(stein).length, 'jeder Belag der Liste geprüft');
});
test('Rinne in der Mitte der Pflastergasse: heller Steinstreifen von 30 bis 40 cm, in Metern gelegt, keine schwarze Kehle', () => {
  const text = readFileSync('src/welt/worldroadlook.ts', 'utf8'), b = text.match(/export const RINNE = ([\d.]+);/); assert.ok(b, 'RINNE fehlt'); assert.ok(+b![1] >= .3 && +b![1] <= .4, 'Breite ' + b![1]);
  assert.ok(text.includes('if (mR == 14.0) mQ = 0.5 + (vRoad.x - 0.5) * 2.0 * halbeBreite(vRoad.x, vOrt.xz) / ${G(RINNE / .13)}'), 'Reihe 14 wird nicht in Metern gelegt');
  const t = text.match(/v = row === 14 \? \(kehle \? (\d+) \+ \d+ \* rnd\([^)]*\) : fuge \|\| rand \? (\d+) : (\d+) \+/); assert.ok(t, 'Töne der Rinne nicht gefunden'); const [kehle, fuge, platte] = [+t![1], +t![2], +t![3]];
  assert.ok(platte >= 140, 'Platten hell: ' + platte); assert.ok(kehle >= platte * .65 && fuge >= platte * .6, `Kehle ${kehle} und Fuge ${fuge} gegen Platte ${platte}: schwarzer Strich`); });
test('Altstadt am Mittelmeer: Gehwege und Fußwege aus dem Stein des Ortes, Gussasphalt erst draußen', () => {
  const weg = (cls: string, sub = ''): Way => ({ cls, sub, service: '', unpaved: false, paved: false, bridge: false, oneway: false, ramp: false, area: false, pts: Float32Array.from([0, 0, 40, 0]), holes: [] });
  let geprueft = 0;
  for (const [ort, lat, lon, stein] of [['Florenz', 43.769, 11.255, 'lastrico'], ['Rom', 41.899, 12.473, 'sampietrini'], ['Nizza', 43.697, 7.276, 'steinplatten'], ['Dubrovnik', 42.641, 18.108, 'steinplatten']] as [string, number, number, string][]) {
    const R = regeln(lat, lon), dicht = Math.max(.9, R.laneFrom), halb = (.4 + R.laneFrom) / 2; assert.equal(R.steinsteig, true, ort); assert.equal(name(R.walk), 'gussasphalt', ort + ': draußen Gussasphalt'); assert.equal(name(R.lane), stein, ort + ': Gasse');
    /* dicht bebaut: Gasse, Hauptstraße und Fußweg */ const gasse = specOf(weg('minor'), R, dicht)!, haupt = specOf(weg('tertiary'), R, dicht)!, fuss = specOf(weg('path', 'footway'), R, dicht)!, pfad = specOf(weg('path', 'path'), R, dicht)!;
    assert.equal(name(gasse.mat), stein, ort); assert.ok(gasse.walk > 0 && haupt.walk > 0, ort + ': Gehwege fehlen'); assert.deepEqual(gasse.geh, [R.lane, R.laneTint], ort + ': Gehweg der Gasse'); assert.deepEqual(haupt.geh, [R.lane, R.laneTint], ort + ': Gehweg der Hauptstraße');
    assert.equal(name(haupt.mat), 'asphalt', ort + ': Fahrbahn der Hauptstraße bleibt Asphalt'); for (const s of [fuss, pfad]) { assert.equal(s.mat, R.square, ort + ': Fußweg ' + name(s.mat)); assert.deepEqual(s.tint, R.squareTint, ort); assert.equal(s.kind, 0, ort); }
    /* Ort, aber nicht Altstadt: wie bisher */ const vor = specOf(weg('minor'), R, halb)!, vorHaupt = specOf(weg('tertiary'), R, halb)!, vorFuss = specOf(weg('path', 'footway'), R, halb)!; assert.equal(vor.geh, undefined, ort); assert.equal(vorHaupt.geh, undefined, ort); assert.ok(vorHaupt.walk > 0, ort); assert.equal(name(vorFuss.mat), 'gussasphalt', ort + ': Fußweg vor der Altstadt');
    assert.equal(specOf(weg('tertiary'), R, 0)!.geh, undefined, ort + ': draußen'); geprueft++; }
  /* Anderswo ändert die Regel nichts: Wien und Paris haben wirklich Gussasphalt, Prag Mosaik, Venedig, Quito und Berlin ihren eigenen Stein */
  for (const [ort, lat, lon, high] of [['Wien', 48.208, 16.37, 0], ['Paris', 48.859, 2.294, 0], ['Prag', 50.087, 14.42, 0], ['Venedig', 45.435, 12.335, 0], ['Quito', -.22, -78.512, 2850], ['Berlin', 52.517, 13.389, 0], ['Athen', 37.975, 23.73, 0], ['Madrid', 40.417, -3.703, 0]] as [string, number, number, number][]) {
    const R = regeln(lat, lon, high); assert.equal(R.steinsteig, false, ort); for (const c of [.5, .7, 1]) { for (const w of [weg('minor'), weg('tertiary'), weg('path', 'footway')]) assert.equal(specOf(w, R, c)?.geh, undefined, `${ort} ${w.cls} bei ${c}`); } geprueft++; }
  assert.equal(geprueft, 12);
});
test('Plätze: jede Gegend hat ihren Stein, alte Fußgängerbrücken auch', () => {
  const flaeche: Way = { cls: 'path', sub: 'pedestrian', service: '', unpaved: false, paved: true, bridge: false, oneway: false, ramp: false, area: true, pts: Float32Array.from([0, 0, 40, 0, 40, 40, 0, 40]), holes: [] }; let n = 0;
  for (const [ort, lat, lon, stein] of [['Florenz', 43.769, 11.255, 'lastrico'], ['Rom', 41.899, 12.473, 'sampietrini'], ['Nizza', 43.697, 7.276, 'quader'], ['Lyon', 45.76, 4.835, 'quader'], ['Madrid', 40.415, -3.707, 'quader'], ['Barcelona', 41.384, 2.176, 'quader'], ['Lissabon', 38.71, -9.14, 'welle'], ['Porto', 41.146, -8.611, 'mosaik_weiss'], ['Salzburg', 47.798, 13.047, 'bogen'], ['Budapest', 47.502, 19.034, 'bogen'], ['Prag', 50.087, 14.42, 'bogen'], ['Heidelberg', 49.412, 8.71, 'bogen'], ['Paris', 48.859, 2.294, 'pflaster'], ['Dresden', 51.052, 13.738, 'mosaik']] as [string, number, number, string][]) {
    const R = regeln(lat, lon), s = specOf(flaeche, R, .9)!; assert.equal(name(s.mat), stein, ort); assert.equal(s.row, -2, ort + ': Fläche ohne Rand'); n++; } assert.equal(n, 14);
  /* So fragt worldbridgebau.ts nach dem Belag einer Fußgängerbrücke: ohne Ort, mit der Dichte .45. Ponte Vecchio lag dadurch in hellem Gussasphalt ohne Fugen */
  const steg: Way = { cls: 'path', sub: 'footway', service: '', unpaved: false, paved: true, bridge: true, oneway: false, ramp: false, area: false, pts: new Float32Array(4), holes: [], town: true };
  for (const [ort, lat, lon, stein] of [['Ponte Vecchio', 43.768, 11.253, 'lastrico'], ['Engelsbrücke', 41.902, 12.466, 'sampietrini'], ['Budapest', 47.5, 19.04, 'gussasphalt'], ['Paris', 48.858, 2.337, 'gussasphalt']] as [string, number, number, string][]) assert.equal(name(specOf(steg, regeln(lat, lon), .45)!.mat), stein, ort);
});
test('Platten aus dem Shader: Raster geht in 240 m auf, Fugen von 6 bis 20 mm, Steine im echten Maß', () => {
  const text = readFileSync('src/welt/worldroadlook.ts', 'utf8'), m = text.match(/export const LEGE[^=]*= (\{.*\});/); assert.ok(m, 'LEGE nicht gefunden'); const L = JSON.parse(m![1].replace(/(\w+):/g, '"$1":').replace(/([:\s])\./g, '$10.')) as Record<string, { l: number; b: number; wild: number; fuge: number; alle: number; band: number }>;
  assert.deepEqual(Object.keys(L).map(k => name(+k)), ['lastrico', 'quader']); const ganz = (v: number) => Math.abs(v - Math.round(v)) < 1e-6; for (const [k, q] of Object.entries(L)) { for (const v of [q.l, q.b, q.alle]) assert.ok(ganz(240 / v), k + ': ' + v); assert.ok(q.fuge * 2 >= .006 && q.fuge * 2 <= .02, k); assert.ok(q.l >= .6 && q.l <= 1.4 && q.b >= .4 && q.b <= .9, k); assert.ok(q.wild < .5, k + ': Nachbarfugen dürfen sich nicht überholen'); }
});

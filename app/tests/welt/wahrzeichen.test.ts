// Wahrzeichen und Bautypen: Baugrund (eben, ausgespart, weicher Rand) und die Wahl des richtigen Bautyps aus Name, Gegend und Maß
import { existsSync, readFileSync } from 'node:fs'; import assert from 'node:assert/strict'; import { test } from 'node:test'; import { darin, ebnen, flaeche } from '../../src/welt/worldgrund.ts'; import { altturm, kirchentyp, turmart, typAusKarte } from '../../src/welt/worldtypwahl.ts'; import { kasten } from '../../src/welt/worldtyp.ts';
import type { Frame } from '../../src/welt/worldgeo.ts';
// Ein Grad sind hier 100 km in beide Richtungen, z läuft nach Süden
const F = { lon0: 10, lat0: 50, kx: 1e5, kz: 1e5 } as unknown as Frame, ring = (r: number): [number, number][] => [[-r, -r], [r, -r], [r, r], [-r, r]].map(([x, y]) => [10 + x / 1e5, 50 + y / 1e5]);
test('Baugrund: innen und bis zum Rand ganz eben, danach weich ins Gelände', () => {
  const f = [flaeche(ring(50), F, 20, 10, 60)]; assert.ok(darin(f, 0, 0) && darin(f, 49, -49) && !darin(f, 51, 0));
  assert.equal(ebnen(f, 0, 0, 3), 20); assert.ok(Math.abs(ebnen(f, 58, 0, 3) - 20) < 1e-9); assert.equal(ebnen(f, 112, 0, 3), 3); assert.equal(ebnen(f, 0, 0, 3, 0), 3);
  let vor = 20; for (let x = 60; x <= 110; x += 5) { const h = ebnen(f, x, 0, 3); assert.ok(h <= vor + 1e-9 && h >= 3, `bei ${x} m: ${h}`); vor = h; }
});
test('Baugrund: eine Höhe je Ecke ergibt eine Schräge', () => {
  const f = [flaeche(ring(50), F, [0, 10, 10, 0], 5, 30)], h = [-45, 0, 45].map(x => ebnen(f, x, 0, 99)); assert.ok(h[0] < 1.5 && Math.abs(h[1] - 5) < .01 && h[2] > 8.5, h.join(' '));
});
test('Prag: der Altstädter Brückenturm wird ein gotischer Turm, nie ein Hochhaus und nie rund', () => {
  assert.equal(turmart('stadttor', 'tschechien', 'Staroměstská mostecká věž', 10.5, 11, 4, 47), 'turm_gotisch');
  assert.equal(altturm('tschechien', 10.5, 11, 47, true, 4), 'turm_gotisch'); assert.equal(altturm('italien', 7, 7, 45, true, 4), 'turm_campanile'); assert.equal(altturm('mitteleuropa', 9, 9, 38, true, 16), 'wehrturm_rund');
});
test('Hochhäuser und breite Häuser sind keine Türme', () => {
  assert.equal(altturm('mitteleuropa', 25, 40, 90, true, 4), null); assert.equal(altturm('mitteleuropa', 10, 11, 47, false, 4), null); assert.equal(altturm('mitteleuropa', 12, 13, 18, true, 4), null); assert.equal(altturm('japan', 8, 8, 40, true, 4), null);
});
test('Kirchen sehen je Gegend anders aus, Dome bekommen ein eigenes Modell', () => {
  assert.equal(kirchentyp('St. Johannes', 'bayern', 500), 'kirche_zwiebel'); assert.equal(kirchentyp('San Marco', 'italien', 500), 'kirche_campanile'); assert.equal(kirchentyp('Άγιος Γεώργιος', 'griechenland', 300), 'kirche_orthodox');
  assert.equal(kirchentyp('Marienkapelle', 'bayern', 90), 'kapelle'); assert.notEqual(kirchentyp('Regensburger Dom', 'bayern', 3500), 'kirche_zwiebel');
});
test('Punkte der Karte ohne Fundstelle', () => {
  assert.equal(typAusKarte('attraction', '', '春日大社 一の鳥居', 'japan', 0), 'torii'); assert.equal(typAusKarte('castle', 'ruins', 'Burg Rheinfels', 'mitteleuropa', 0), 'burgruine'); assert.equal(typAusKarte('attraction', '', 'Berliner Fernsehturm', 'mitteleuropa', 0), '');
  assert.equal(typAusKarte('place_of_worship', 'shinto', 'x', 'japan', 10), 'schrein_klein'); assert.equal(typAusKarte('shop', '', 'Bäckerei am Turm', 'mitteleuropa', 0), '');
});
test('Kleinstes Rechteck um einen schrägen Umriss', () => {
  const c = Math.cos(.4), s = Math.sin(.4), k = kasten([[-10, -4], [10, -4], [10, 4], [2, 4], [2, 3], [-10, 3]].map(([x, z]) => [100 + x * c - z * s, x * s + z * c] as [number, number]));
  assert.ok(k && Math.abs(k.l - 20) < 1e-6 && Math.abs(k.b - 8) < 1e-6 && Math.abs(Math.abs(k.ux * c + k.uz * s) - 1) < 1e-9 && Math.abs(k.x - 100) < 1e-6 && Math.abs(k.z) < 1e-6);
});
test('Register: Höhenangaben meinen den Boden, Bauflächen haben einen Umriss', () => {
  const l = JSON.parse(readFileSync('public/models/mark/index.json', 'utf8')) as { id: string; h: number; hoehe?: number; eben?: unknown }[]; assert.ok(l.length > 10);
  for (const e of l) {
    const b = (e.eben == null ? [] : [e.eben].flat()) as { ring?: unknown[]; hoehe?: unknown }[]; for (const q of b) assert.ok(Array.isArray(q?.ring) && q.ring.length > 2 && q.hoehe != null, `${e.id}: eben braucht ring und hoehe`);
    if (e.hoehe != null && !b.length) assert.ok(Math.abs(e.hoehe - e.h) >= Math.max(2, e.h * .03), `${e.id}: hoehe ${e.hoehe} ist wohl die Bauhöhe`);
  }
});
test('Der Weg liegt im Bau auf dessen Boden und läuft am Rand sanft aus', async () => {
  const { flaeche, wegEbnen, gruendeAn, grundHoehen } = await import('../../src/welt/worldgrund.ts'), F = { lat0: 0, lon0: 0, kx: 1, kz: 1 } as never, step = 3, n = 401;
  const bau = () => ({ step, n, total: (n - 1) * step, x: Float32Array.from({ length: n }, (_, i) => i * step), y: Float32Array.from({ length: n }, (_, i) => 50 + i * .02), z: new Float32Array(n) }) as never as { n: number; x: Float32Array; y: Float32Array; z: Float32Array };
  const ring: [number, number][] = [[500, -40], [700, -40], [700, 40], [500, 40]], p = bau(), l = [flaeche(ring, F, 60, 10, 60)]; wegEbnen(l, p as never, null);
  for (let i = 0; i < n; i++) { const x = i * step; if (x > 502 && x < 698) assert.ok(Math.abs(p.y[i] - 60) < 1e-3, `bei ${x} m ${p.y[i]}`); if (i) assert.ok(Math.abs(p.y[i] - p.y[i - 1]) / step < .095, `zu steil bei ${x} m`); }
  assert.ok(Math.abs(p.y[0] - 50) < 1e-3 && Math.abs(p.y[n - 1] - 58) < 1e-3, 'weit weg bleibt der Weg, wie er war');
  const weit = await gruendeAn(bau() as never, F, async () => [{ eben: { ring: ring.map(([x, z]) => [x, z + 900] as [number, number]), hoehe: 3 } }, { eben: { ring, hoehe: 60 } }, {}]); assert.equal(weit.length, 1);
  const q = bau(); wegEbnen([], q as never, null); assert.deepEqual([...q.y], [...bau().y]); assert.equal(grundHoehen(l, bau() as never, new Float64Array(n).fill(10))[200], 60);
});
test('Register: jedes Modell hat alle Dateien jeder Stufe', () => {
  // Ein Eintrag mit `wie` steht an anderer Stelle, lädt aber die Dateien des genannten Modells (worldmark.ts, L.level(e.wie ?? e.id))
  const fehlt: string[] = [];
  for (const art of ['mark', 'typ']) {
    const d = 'public/models/' + art + '/', l = JSON.parse(readFileSync(d + 'index.json', 'utf8')) as { id: string; wie?: string; stufen: number[] }[], ids = new Set(l.map(e => e.id)); assert.ok(l.length > 10); assert.equal(ids.size, l.length, art + ': Kennungen doppelt');
    for (const e of l) {
      const id = e.wie ?? e.id; if (e.wie && !ids.has(e.wie)) fehlt.push(`${e.id}: Urbild ${e.wie} steht nicht im Register`); if (!existsSync(d + id + '.json')) { fehlt.push(`${e.id}: Beiblatt ${id}.json`); continue; }
      const b = JSON.parse(readFileSync(d + id + '.json', 'utf8')) as { orm?: boolean; stufen: { i: number; glb: string; mats: string[] }[]; mats: Record<string, { kachel?: string }> };
      for (const i of e.stufen) { const L = b.stufen.find(q => q.i === i); if (!L) { fehlt.push(`${e.id}: Stufe ${i} fehlt im Beiblatt`); continue; }
        for (const n of [L.glb, ...['_c', '_c_k', '_n', '_n_k', ...(b.orm ? ['_orm', '_orm_k'] : [])].map(k => L.glb.replace('.glb', k + '.webp'))]) if (!existsSync(d + n)) fehlt.push(`${e.id}: ${n}`);
        for (const m of L.mats) { const k = b.mats[m]?.kachel; if (k) for (const q of ['_c', '_c_k']) if (!existsSync('public/models/mark/kachel/' + k + q + '.webp')) fehlt.push(`${e.id}: Kachel ${k}${q}.webp`); } }
    }
  }
  assert.deepEqual(fehlt, []);
});

test('Kirchen in Stücken: alle Umrisse eines Heiligtums werden EINE Gruppe mit einem Rechteck', async () => {
  const { sakralGruppen, gruppenKasten } = await import('../../src/welt/worldtyp.ts'); type P = [number, number];
  const feld = (x: number, z: number, l: number, b: number): P[] => [[x - l / 2, z - b / 2], [x + l / 2, z - b / 2], [x + l / 2, z + b / 2], [x - l / 2, z + b / 2]];
  // Saint-Sulpice, wie die Karte die Kirche wirklich führt (Kachel 14/8298/5636, auf halbe Meter gerundet, Meter ab 48,8509 N 2,3346 O, x nach Osten, z nach Süden): 14 Stücke (Schiff, Vorhalle, Turmteile übereinander, Anbauten) und die Hülle des ganzen Baus, die die Karte selbst nicht zeichnet
  const sulpice: { teile: P[][]; huelle: P[] } = {"teile":[[[-24.5,8.5],[-32.5,9.5],[-33.5,6],[-38,6],[-38.5,3.5],[-34,3],[-34,-0.5],[-39,0],[-39.5,-2.5],[-34.5,-3],[-35,-7],[-39.5,-6.5],[-40,-9],[-35.5,-9.5],[-36,-13],[-40.5,-12.5],[-41,-15],[-36,-16],[-36.5,-20],[-28.5,-21],[-24.5,8.5]],[[61.5,10],[61.5,6.5],[64,4.5],[67,4.5],[67.5,9],[61.5,10]],[[68,-7],[67,-7.5],[67,-10],[67.5,-10.5],[69,-11],[70.5,-10],[71,-8.5],[70.5,-7],[68,-7]],[[-41.5,-19.5],[-28,-21],[-24,8],[-37.5,10],[-41.5,-19.5]],[[-2,0],[-1,0],[0.5,8],[-1,8.5],[-2,0]],[[69,-10.5],[66,-14.5],[65,-17.5],[65.5,-23.5],[67,-25.5],[69,-27],[71.5,-27.5],[73.5,-27],[76,-26],[77.5,-24.5],[78,-22],[79,-19.5],[78,-14],[76.5,-11.5],[74.5,-10.5],[72,-10],[69,-10.5]],[[11.5,-38.5],[28.5,-41],[28.5,-37],[21,-32.5],[12,-34.5],[11.5,-38.5]],[[-37.5,10],[-24,8],[-22.5,22],[-36,23.5],[-37.5,10]],[[-22.5,22],[-36,23.5],[-41.5,-19.5],[-28,-21],[-22.5,22]],[[-27,-14],[48.5,-23.5],[54,-23],[56,-21],[57.5,-18],[58,-13],[55.5,-8.5],[50.5,-7],[-24.5,2.5],[-27,-14]],[[-37.5,13],[-35,10],[-27,8.5],[-23.5,11],[-23,19],[-25,22.5],[-33,23],[-36,21],[-37.5,13]],[[-35,10],[-27,8.5],[-25,22.5],[-33,23],[-35,10]],[[-27,12],[-26,13.5],[-25,16.5],[-26.5,19],[-29,21],[-30.5,21],[-33.5,19],[-34,18],[-34.5,15.5],[-33.5,13],[-31,11.5],[-29.5,11.5],[-27,12]],[[-30.5,-23],[-34,-20.5],[-37.5,-20.5],[-41,-23.5],[-41.5,-25],[-41,-29],[-38,-31.5],[-34.5,-32.5],[-32.5,-31.5],[-31,-30.5],[-29.5,-27],[-30.5,-23]]],"huelle":[[-30,-33.5],[-29.5,-30.5],[1.5,-34],[1,-35.5],[2,-37.5],[10,-38],[10,-38],[11.5,-38.5],[11.5,-40],[28.5,-41.5],[28.5,-41],[29.5,-41],[30,-40.5],[37.5,-41.5],[37.5,-41],[38.5,-40.5],[52.5,-42],[52.5,-39],[58,-37.5],[61.5,-35.5],[66.5,-31],[69,-27.5],[74.5,-28.5],[74.5,-27],[76.5,-26],[79,-26.5],[79,-22.5],[81.5,-21],[81.5,-19],[81,-17.5],[80,-16],[80.5,5.5],[80,7],[76.5,9],[68,9.5],[68,10],[45,11.5],[45,13],[43,13],[43,12.5],[37,13.5],[37,13.5],[35.5,14],[36,15.5],[19,17.5],[18.5,16.5],[17,16.5],[17,16],[12,16.5],[12,17],[9.5,17.5],[9.5,16.5],[8,16.5],[8,15],[-23,18],[-22.5,22],[-36,23.5],[-43,-32],[-30,-33.5]]};
  assert.equal(sulpice.teile.length, 14); const ohne = sakralGruppen(sulpice.teile); assert.deepEqual(ohne.map(g => g.length), [12, 1, 1], 'ohne die Hülle bleiben zwei kleine Anbauten weiter als 8 m weg');
  const alle = [...sulpice.teile, sulpice.huelle, feld(300, 40, 20, 12), feld(-75, 0, 12, 10)], g = sakralGruppen(alle);
  assert.equal(g.length, 3, 'die Kirche, ein fernes Haus und eines jenseits der Straße'); assert.deepEqual([...g[0]].sort((a, b) => a - b), Array.from({ length: 15 }, (_, i) => i), 'alle 14 Stücke und die Hülle sind ein Bau');
  const k = gruppenKasten(g[0].map(i => alle[i]))!; assert.ok(k.l > 115 && k.l < 126 && k.b > 55 && k.b < 61, `Rechteck um alle Stücke: ${k.l.toFixed(0)} × ${k.b.toFixed(0)} m (die Kirche misst mit Treppe gut 120 × 58 m)`); assert.ok(Math.abs(k.ux) > .98, 'längs wie das Schiff, von West nach Ost');
  assert.equal(sakralGruppen([feld(0, 0, 10, 10), feld(17.9, 0, 10, 10)]).length, 1, '7,9 m Abstand: ein Bau'); assert.equal(sakralGruppen([feld(0, 0, 10, 10), feld(18.2, 0, 10, 10)]).length, 2, '8,2 m Abstand: zwei Bauten');
  assert.equal(sakralGruppen([feld(0, 0, 40, 40), feld(0, 0, 4, 4)]).length, 1, 'ein Turmteil mitten im Schiff gehört dazu'); assert.deepEqual(sakralGruppen([]), []);
  // Gestalt aus den Stücken: Saint-Sulpice hat zwei runde Turmaufsätze an der Westfront (Säulenfront zwischen Türmen); eine Kuppel ist ein rundes Stück um die Mitte der Achse; eckige Türme und eine runde Apsis lösen nichts aus
  const { kirchenform, waehleTyp } = await import('../../src/welt/worldtyp.ts'), kreis = (x: number, z: number, r: number, n = 14): P[] => Array.from({ length: n }, (_, i) => [x + r * Math.cos(2 * Math.PI * i / n), z + r * Math.sin(2 * Math.PI * i / n)] as P);
  assert.equal(kirchenform(sulpice.teile, k), 'klassisch', 'Saint-Sulpice'); const schiff = [feld(0, 0, 60, 24)], sk = gruppenKasten(schiff)!;
  assert.equal(kirchenform([...schiff, kreis(4, 0, 8)], sk), 'kuppel', 'Tambour über der Vierung'); assert.equal(kirchenform([...schiff, feld(-26, 8, 8, 8), feld(-26, -8, 8, 8)], sk), '', 'eckige Doppeltürme: gotisch, keine Säulenfront');
  assert.equal(kirchenform([...schiff, kreis(28, 0, 7)], sk), '', 'runde Apsis am Ende der Achse'); assert.equal(kirchenform([...schiff, kreis(-26, 8, 4), kreis(-26, -8, 4)], sk), 'klassisch', 'zwei runde Türme an einem Ende');
  assert.equal(kirchenform([feld(0, 0, 20, 10), kreis(0, 0, 4)], gruppenKasten([feld(0, 0, 20, 10)])), '', 'kleine Kirche: keine Regel'); assert.equal(kirchenform(schiff, null), '');
  const masse = new Map([['kirche_romanisch', { b: 15, t: 32, h: 31 }], ['kirche_kuppel', { b: 21, t: 42, h: 36 }], ['kirche_klassisch', { b: 23, t: 52, h: 32 }], ['kirche_orthodox', { b: 11, t: 16, h: 15 }]]), fund = (typ: string) => ({ typ, u: 0, v: 0, l: 0, b: 0, r: 0, name: '' });
  assert.equal(waehleTyp(fund('kirche_frankreich'), sk, 'frankreich', masse, 'kuppel'), 'kirche_kuppel'); assert.equal(waehleTyp(fund('kirche_frankreich'), sk, 'frankreich', masse, 'klassisch'), 'kirche_klassisch');
  assert.equal(waehleTyp(fund('kirche_frankreich'), sk, 'frankreich', masse), 'kirche_romanisch', 'ohne Hinweis wie bisher'); assert.equal(waehleTyp(fund('kirche_orthodox'), sk, 'osteuropa', masse, 'kuppel'), 'kirche_orthodox', 'orthodoxe Kirchen haben ihre eigene Kuppel');
  masse.delete('kirche_kuppel'); assert.equal(waehleTyp(fund('kirche_frankreich'), sk, 'frankreich', masse, 'kuppel'), 'kirche_romanisch', 'solange das Modell fehlt, bleibt es beim alten Typ');
  // Namen orthodoxer Kirchen in anderen Schreibweisen (Paris: Cathédrale Saint-Alexandre-Nevsky)
  for (const n of ['Cathédrale Saint-Alexandre-Nevsky', 'Alexander-Newski-Kathedrale', 'Александро-Невский собор', 'Église russe', 'Храм Христа Спасителя', 'Russisch-Orthodoxe Kirche']) assert.equal(kirchentyp(n, 'frankreich', 900), 'kirche_orthodox', n);
  assert.notEqual(kirchentyp('Église Saint-Sulpice', 'frankreich', 900), 'kirche_orthodox');
});

test('Bautypen laden nur, was in Sichtweite steht, und geben es mit Abstand wieder frei', async () => {
  const { bedarf } = await import('../../src/welt/worldtypbedarf.ts'), nichts = { nah: false, fern: false }, alles = { nah: true, fern: true };
  assert.deepEqual(bedarf(Infinity, 180, 4000, alles), nichts, 'kein Bau des Typs steht');
  assert.deepEqual(bedarf(5000, 180, 4000, nichts), nichts, 'weiter weg als sichtbar');
  assert.deepEqual(bedarf(1000, 180, 4000, nichts), { nah: false, fern: true }, 'nur zu sehen: kleine Bilder');
  assert.deepEqual(bedarf(100, 180, 4000, nichts), alles, 'nah: große Bilder');
  assert.equal(bedarf(400, 180, 4000, alles).nah, true, 'Geladenes bleibt noch ein Stück'); assert.equal(bedarf(400, 180, 4000, nichts).nah, false);
});

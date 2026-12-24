// Baut die mitgelieferten Strecken aus BRouter-Antworten: node scripts/routes.ts <Ordner>
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { ascent, buildTrack, climbs, decode, encode, grades, length, sketch } from '../src/lib/geo.ts';
const G = 'Große Pässe', S = 'Extra steil', D = 'Deutschland', K = 'Kurz, flach oder am Meer', A = 'Abenteuer', W = 'Spaziergänge', R = 'Laufstrecken', T = 'Wandern und Trail';
const META: [string, string, string, string, string][] = [
  ['alpe-dhuez', "Alpe d'Huez", 'bike', 'Frankreich, ab Le Bourg-d’Oisans', G],
  ['ventoux', 'Mont Ventoux', 'bike', 'Frankreich, ab Bédoin', G],
  ['stelvio', 'Stilfser Joch', 'bike', 'Italien, ab Prad', G],
  ['galibier', 'Col du Galibier', 'bike', 'Frankreich, ab Valloire', G],
  ['tourmalet', 'Col du Tourmalet', 'bike', 'Frankreich, ab Luz-Saint-Sauveur', G],
  ['croixdefer', 'Col de la Croix de Fer', 'bike', 'Frankreich, ab Saint-Jean-de-Maurienne', G],
  ['grossglockner', 'Großglockner Hochalpenstraße', 'bike', 'Österreich, ab Ferleiten bis Edelweißspitze', G],
  ['timmelsjoch', 'Timmelsjoch', 'bike', 'Österreich, ab Sölden', G],
  ['gavia', 'Passo di Gavia', 'bike', 'Italien, ab Ponte di Legno', G],
  ['pordoi', 'Passo Pordoi', 'bike', 'Italien, ab Canazei', G],
  ['furka', 'Furkapass', 'bike', 'Schweiz, ab Realp', G],
  ['grimsel', 'Grimselpass', 'bike', 'Schweiz, ab Innertkirchen', G],
  ['gotthard', 'Gotthardpass', 'bike', 'Schweiz, ab Airolo', G],
  ['zoncolan', 'Monte Zoncolan', 'bike', 'Italien, ab Ovaro', S],
  ['angliru', 'Alto de l’Angliru', 'bike', 'Spanien, ab Riosa', S],
  ['mortirolo', 'Passo del Mortirolo', 'bike', 'Italien, ab Mazzo', S],
  ['kitzhorn', 'Kitzbüheler Horn', 'bike', 'Österreich, ab Kitzbühel', S],
  ['dreizinnen', 'Drei Zinnen', 'bike', 'Italien, ab Misurina', S],
  ['feldberg', 'Großer Feldberg', 'bike', 'Taunus, ab Oberursel', D],
  ['schauinsland', 'Schauinsland', 'bike', 'Schwarzwald, ab Freiburg', D],
  ['rossfeld', 'Rossfeldstraße', 'bike', 'Berchtesgadener Land', D],
  ['brocken', 'Brocken', 'bike', 'Harz, ab Schierke', D],
  ['mittelrhein', 'Mittelrhein', 'bike', 'Bingen bis Koblenz', D],
  ['formentor', 'Cap de Formentor', 'bike', 'Mallorca, ab Port de Pollença', K],
  ['muur', 'Mauer von Geraardsbergen', 'bike', 'Flandern', K],
  ['sacalobra', 'Sa Calobra', 'bike', 'Mallorca, vom Meer zum Coll dels Reis', A],
  ['trollstigen', 'Trollstigen', 'bike', 'Norwegen', A],
  ['maunakea', 'Mauna Kea', 'bike', 'Hawaii, von Hilo auf 4.100 Meter', A],
  ['berlinmitte', 'Vom Brandenburger Tor zum Alex', 'run', 'Berlin', W],
  ['speicherstadt', 'Landungsbrücken und Speicherstadt', 'run', 'Hamburg', W],
  ['dresden', 'Dresdner Altstadt', 'run', 'Über Elbe und Augustusbrücke', W],
  ['philosophenweg', 'Philosophenweg', 'run', 'Heidelberg', W],
  ['paris', 'Vom Louvre zum Eiffelturm', 'run', 'Paris', W],
  ['rom', 'Vom Kolosseum zum Petersdom', 'run', 'Rom', W],
  ['venedig', 'Vom Bahnhof zum Markusplatz', 'run', 'Venedig', W],
  ['amsterdam', 'Grachtenrunde', 'run', 'Amsterdam', W],
  ['prag', 'Karlsbrücke und Burg', 'run', 'Prag', W],
  ['brooklyn', 'Brooklyn Bridge', 'run', 'New York', W],
  ['kyoto', 'Philosophenpfad', 'run', 'Kyoto', W],
  ['centralpark', 'Central Park', 'run', 'New York', R],
  ['alster', 'Rund um die Außenalster', 'run', 'Hamburg', R],
  ['tiergarten', 'Tiergarten', 'run', 'Berlin, ab Brandenburger Tor', R],
  ['englischergarten', 'Englischer Garten', 'run', 'München', R],
  ['koeln', 'Rheinrunde Köln', 'run', 'Über zwei Brücken', R],
  ['frankfurt', 'Mainufer', 'run', 'Frankfurt', R],
  ['prater', 'Prater', 'run', 'Wien', R],
  ['hydepark', 'Hyde Park', 'run', 'London', R],
  ['goldengate', 'Golden Gate Bridge', 'run', 'San Francisco', R],
  ['marathon', 'Von Marathon nach Athen', 'run', 'Griechenland', R],
  ['phoenixsee', 'Phoenix-See', 'run', 'Dortmund', R],
  ['maschsee', 'Maschsee', 'run', 'Hannover', R],
  ['schlachtensee', 'Schlachtensee', 'run', 'Berlin', R],
  ['tempelhof', 'Tempelhofer Feld', 'run', 'Berlin', R],
  ['isar', 'Isar bis zum Flaucher', 'run', 'München', R],
  ['nymphenburg', 'Schlosspark Nymphenburg', 'run', 'München', R],
  ['stuttgart', 'Schlossgarten und Rosensteinpark', 'run', 'Stuttgart', R],
  ['woehrdersee', 'Wöhrder See', 'run', 'Nürnberg', R],
  ['elbufer', 'Elbufer bis Blankenese', 'run', 'Hamburg', R],
  ['donauinsel', 'Donauinsel', 'run', 'Wien', R],
  ['themse', 'Themse-Runde', 'run', 'London', R],
  ['barcelona', 'Strandpromenade', 'run', 'Barcelona', R],
  ['nizza', 'Promenade des Anglais', 'run', 'Nizza', R],
  ['stanleypark', 'Stanley Park', 'run', 'Vancouver', R],
  ['rio', 'Copacabana und Ipanema', 'run', 'Rio de Janeiro', R],
  ['tokio', 'Runde um den Kaiserpalast', 'run', 'Tokio', R],
  ['eibsee', 'Rund um den Eibsee', 'run', 'Unter der Zugspitze', T],
  ['bastei', 'Basteibrücke', 'run', 'Sächsische Schweiz, ab Rathen', T],
  ['drachenfels', 'Drachenfels', 'run', 'Siebengebirge, ab Königswinter', T],
  ['partnachklamm', 'Partnachklamm', 'run', 'Garmisch-Partenkirchen', T],
  ['lauterbrunnen', 'Tal der Wasserfälle', 'run', 'Schweiz, ab Lauterbrunnen', T],
  ['dreizinnenrunde', 'Rund um die Drei Zinnen', 'run', 'Dolomiten', T],
  ['cinqueterre', 'Von Monterosso nach Vernazza', 'run', 'Cinque Terre', T],
  ['bondi', 'Von Bondi nach Coogee', 'run', 'Sydney', T],
  ['preikestolen', 'Preikestolen', 'run', 'Norwegen', T],
  ['diamondhead', 'Diamond Head', 'run', 'Hawaii', T],
];
const LAND = Object.fromEntries(Object.entries({
  Deutschland: 'feldberg schauinsland rossfeld brocken mittelrhein berlinmitte speicherstadt dresden philosophenweg alster tiergarten englischergarten koeln frankfurt phoenixsee maschsee schlachtensee tempelhof isar nymphenburg stuttgart woehrdersee elbufer eibsee bastei drachenfels partnachklamm',
  Frankreich: 'alpe-dhuez ventoux galibier tourmalet croixdefer paris nizza', Italien: 'stelvio gavia pordoi zoncolan mortirolo dreizinnen rom venedig dreizinnenrunde cinqueterre',
  Österreich: 'grossglockner timmelsjoch kitzhorn prater donauinsel', Schweiz: 'furka grimsel gotthard lauterbrunnen', Spanien: 'angliru formentor sacalobra barcelona', Belgien: 'muur', Niederlande: 'amsterdam', Tschechien: 'prag',
  Norwegen: 'trollstigen preikestolen', Großbritannien: 'hydepark themse', Griechenland: 'marathon', USA: 'maunakea centralpark goldengate brooklyn diamondhead', Kanada: 'stanleypark', Brasilien: 'rio', Japan: 'kyoto tokio', Australien: 'bondi',
}).flatMap(([l, ids]) => ids.split(' ').map(id => [id, l])));
// Steilster glaubhafter Wert. Das Geländemodell kennt keine Tunnel und legt die Straße dort über den Berg: solche Zacken kappen
const CAP: Record<string, number> = { muur: 20, zoncolan: 22, angliru: 23.5, mortirolo: 18, kitzhorn: 22, dreizinnen: 19, maunakea: 20, gavia: 16, goldengate: 7, tokio: 3, rio: 2, partnachklamm: 9, philosophenweg: 18, prag: 13, kyoto: 8, marathon: 13, formentor: 10, feldberg: 10, tourmalet: 13, centralpark: 8 };
function tame(t: ReturnType<typeof buildTrack>, cap: number) {
  const e = t.ele, k = cap / 100;
  for (let i = 1; i < e.length; i++) e[i] = Math.min(e[i], e[i - 1] + k * (t.d[i] - t.d[i - 1]));
  for (let i = e.length - 2; i >= 0; i--) e[i] = Math.min(e[i], e[i + 1] + k * (t.d[i + 1] - t.d[i]));
  t.g = grades(t.d, e); return t;
}
type P = number[];
const gap = (a: P, b: P) => Math.hypot((a[0] - b[0]) * Math.cos(a[1] * Math.PI / 180), a[1] - b[1]) * 111320;
/** Kurze Sackgassen herausschneiden: hin zu einem Wegpunkt und auf demselben Weg zurück. Lange Wendestrecken bleiben */
function despur(c: P[]) {
  for (let i = 1; i < c.length - 1; i++) {
    let a = i, b = i, way = 0; if (gap(c[i], c[i + 1]) < 1) b = i + 1;
    while (a > 0 && b < c.length - 1 && gap(c[a - 1], c[b + 1]) < 4) { way += gap(c[a], c[a - 1]); a--; b++; }
    if (way > 8 && way < 900 && a > 0 && b < c.length - 1) { c = [...c.slice(0, a + 1), ...c.slice(b + 1)]; i = Math.max(0, a - 1); }
  }
  return c;
}
const out = META.map(([id, name, sport, place, group]) => {
  if (!existsSync(`${process.argv[2]}/${id}.json`)) { console.log('FEHLT', id); return null!; }
  if (!LAND[id]) throw new Error('Land fehlt: ' + id);
  const raw: P[] = JSON.parse(readFileSync(`${process.argv[2]}/${id}.json`, 'utf8')).features[0].geometry.coordinates, c = sport === 'run' ? despur(raw) : raw;
  // Tokio: Gräben und Lücken im Geländemodell unter dem Meeresspiegel zählen als fehlend
  const t = tame(buildTrack(c.map((p: number[]) => [p[1], p[0], id === 'tokio' && p[2] < 2 ? null : p[2] ?? null]), 2500, id === 'muur' ? undefined : 60), CAP[id] ?? (group === T ? 32 : sport === 'run' ? 6 : 13));
  // Länge und Höhenmeter so, wie die App sie nach dem Entpacken zählt
  const pts = encode(t), u = decode(pts), r = { id, name, sport, place, land: LAND[id], group, len: Math.round(length(u)), up: Math.round(ascent(u.ele)), top: Math.round(Math.max(...t.ele)), poly: sketch(t), pts };
  console.log(name, r.len, r.up, 'max', Math.max(...t.g).toFixed(1) + '%', climbs(t).map(k => `${(k.from / 1000).toFixed(1)}-${(k.to / 1000).toFixed(1)} ${k.avg.toFixed(1)}%`).join(' | '), r.pts.length);
  return r;
}).filter(Boolean);
writeFileSync(new URL('../src/lib/classics.json', import.meta.url), JSON.stringify(out));

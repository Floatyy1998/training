// Baut die mitgelieferten Strecken aus BRouter-Antworten: node scripts/routes.ts <Ordner>
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { ascent, buildTrack, climbs, decode, encode, grades, interp, length, sketch } from '../src/lib/geo.ts';
const G = 'Große Pässe', S = 'Extra steil', D = 'Deutschland', K = 'Kurz, flach oder am Meer', A = 'Abenteuer', W = 'Spaziergänge', R = 'Laufstrecken', T = 'Wandern und Trail', L = 'Lama-Wanderungen';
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
  ['asakusa', 'Asakusa und Skytree', 'run', 'Tokio', W],
  ['yanaka', 'Altstadt Yanaka', 'run', 'Tokio, ab Ueno', W],
  ['shibuya', 'Shibuya und Harajuku', 'run', 'Tokio', W],
  ['meguro', 'Kirschblütenweg am Meguro', 'run', 'Tokio', W],
  ['gion', 'Kiyomizu-dera und Gion', 'run', 'Kyoto', W],
  ['arashiyama', 'Bambuswald von Arashiyama', 'run', 'Kyoto', W],
  ['nara', 'Bei den Hirschen von Nara', 'run', 'Nara', W],
  ['dotonbori', 'Von Dotonbori nach Shinsekai', 'run', 'Osaka', W],
  ['hiroshima', 'Burg und Friedenspark', 'run', 'Hiroshima', W],
  ['kamakura', 'Großer Buddha von Kamakura', 'run', 'Kamakura', W],
  ['enoshima', 'Insel Enoshima', 'run', 'Fujisawa', W],
  ['yokohama', 'Hafen und Chinatown', 'run', 'Yokohama', W],
  ['kanazawa', 'Teehäuser, Burg und Samuraiviertel', 'run', 'Kanazawa', W],
  ['nikko', 'Schreine von Nikko', 'run', 'Nikko', W],
  ['himeji', 'Rund um die Burg Himeji', 'run', 'Himeji', W],
  ['lissabon', 'Alfama und Chiado', 'run', 'Lissabon', W],
  ['budapest', 'Kettenbrücke und Burgviertel', 'run', 'Budapest', W],
  ['kopenhagen', 'Nyhavn und Kleine Meerjungfrau', 'run', 'Kopenhagen', W],
  ['florenz', 'Ponte Vecchio und Piazzale Michelangelo', 'run', 'Florenz', W],
  ['washington', 'Vom Kapitol zum Lincoln Memorial', 'run', 'Washington', W],
  ['highline', 'High Line und Times Square', 'run', 'New York', W],
  ['salzburg', 'Altstadt und Festung', 'run', 'Salzburg', W],
  ['luzern', 'Kapellbrücke und Seeufer', 'run', 'Luzern', W],
  ['taipeh', 'Tempel und Altstadt', 'run', 'Taipeh', W],
  ['jiufen', 'Berggassen von Jiufen', 'run', 'Jiufen', W],
  ['shanghai', 'Nanjing Road und Bund', 'run', 'Shanghai', W],
  ['peking', 'Verbotene Stadt und Houhai-See', 'run', 'Peking', W],
  ['xian', 'Glockenturm und muslimisches Viertel', 'run', 'Xi’an', W],
  ['seoul', 'Paläste und Bukchon', 'run', 'Seoul', W],
  ['hanoi', 'Altstadt von Hanoi', 'run', 'Hanoi', W],
  ['bangkok', 'Königspalast und Goldener Berg', 'run', 'Bangkok', W],
  ['angkor', 'Tempel von Angkor Thom', 'run', 'Bei Siem Reap', W],
  ['singapur', 'Rund um die Marina Bay', 'run', 'Singapur', W],
  ['ubud', 'Durch Ubud auf Bali', 'run', 'Bali', W],
  ['kathmandu', 'Vom Durbar-Platz zum Affentempel', 'run', 'Kathmandu', W],
  ['istanbul', 'Hagia Sophia, Galata und Taksim', 'run', 'Istanbul', W],
  ['petra', 'Durch die Felsenstadt Petra', 'run', 'Wadi Musa', W],
  ['buenosaires', 'San Telmo und La Boca', 'run', 'Buenos Aires', W],
  ['cusco', 'Inkastadt Cusco', 'run', 'Auf 3.400 Metern', W],
  ['cartagena', 'Altstadt und Festung San Felipe', 'run', 'Cartagena', W],
  ['quito', 'Altstadt von Quito', 'run', 'Auf 2.800 Metern', W],
  ['marrakesch', 'Medina von Marrakesch', 'run', 'Marrakesch', W],
  ['gizeh', 'Pyramiden von Gizeh', 'run', 'Bei Kairo', W],
  ['kairo', 'Basar und Zitadelle', 'run', 'Kairo', W],
  ['luxor', 'Allee der Sphinxe', 'run', 'Von Karnak zum Luxor-Tempel', W],
  ['sansibar', 'Stone Town', 'run', 'Sansibar', W],
  ['sidibousaid', 'Von Karthago nach Sidi Bou Said', 'run', 'Bei Tunis', W],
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
  ['osakaburg', 'Rund um die Burg Osaka', 'run', 'Osaka', R],
  ['kamogawa', 'Am Fluss Kamo', 'run', 'Kyoto', R],
  ['sapporo', 'Odori-Park und Universität', 'run', 'Sapporo', R],
  ['madrid', 'Retiro-Park', 'run', 'Madrid', R],
  ['sonnemondsee', 'Am Sonne-Mond-See', 'run', 'Nantou', R],
  ['westsee', 'Am Westsee', 'run', 'Hangzhou', R],
  ['busan', 'Haeundae und Dongbaek', 'run', 'Busan', R],
  ['mumbai', 'Marine Drive', 'run', 'Mumbai', R],
  ['saopaulo', 'Ibirapuera-Park', 'run', 'São Paulo', R],
  ['lima', 'Klippenweg von Miraflores', 'run', 'Lima', R],
  ['montevideo', 'Uferpromenade Rambla', 'run', 'Montevideo', R],
  ['seapoint', 'Strandpromenade Sea Point', 'run', 'Kapstadt', R],
  ['karura', 'Karura-Wald', 'run', 'Nairobi', R],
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
  ['fushimi', 'Tausend Tore von Fushimi Inari', 'run', 'Kyoto', T],
  ['kawaguchiko', 'Kawaguchi-See mit Blick auf den Fuji', 'run', 'Am Fuji', T],
  ['miyajima', 'Von Miyajima auf den Misen', 'run', 'Bei Hiroshima', T],
  ['nakasendo', 'Alter Postweg ab Magome', 'run', 'Kiso-Tal', T],
  ['edinburgh', 'Von der Burg auf Arthur’s Seat', 'run', 'Edinburgh', T],
  ['elefantenberg', 'Elefantenberg mit Blick auf Taipei 101', 'run', 'Taipeh', T],
  ['mutianyu', 'Chinesische Mauer bei Mutianyu', 'run', 'Bei Peking', T],
  ['peak', 'Rund um den Victoria Peak', 'run', 'Hongkong', T],
  ['dragonsback', 'Dragon’s Back', 'run', 'Hongkong', T],
  ['machupicchu', 'Aufstieg nach Machu Picchu', 'run', 'Ab Aguas Calientes', T],
  ['santiago', 'Cerro San Cristóbal', 'run', 'Santiago', T],
  ['fitzroy', 'Laguna Capri am Fitz Roy', 'run', 'Patagonien, ab El Chaltén', T],
  ['monserrate', 'Pilgerweg auf den Monserrate', 'run', 'Bogotá', T],
  ['lionshead', 'Lion’s Head', 'run', 'Kapstadt', T],
  ['tafelberg', 'Tafelberg durch die Platteklip-Schlucht', 'run', 'Kapstadt', T],
  ['viktoria', 'An den Victoriafällen', 'run', 'Am Sambesi', T],
  // Echte Wanderwege in Gegenden, in denen Lamas weiden oder mitwandern. Die Texte stimmen auch mit einem anderen Tier oder ganz ohne
  ['tambomachay', 'Von Tambomachay nach Sacsayhuamán', 'run', 'Bei Cusco', L],
  ['moray', 'Von Moray nach Maras', 'run', 'Heiliges Tal der Inka', L],
  ['raqchi', 'Raqchi und der Vulkan Quimsachata', 'run', 'Südöstlich von Cusco', L],
  ['palccoyo', 'Regenbogenberge von Palccoyo', 'run', 'Anden, auf fast 5.000 Metern', L],
  ['colca', 'Von Coporaque nach Yanque', 'run', 'Colca-Tal', L],
  ['isladelsol', 'Über die Isla del Sol', 'run', 'Titicacasee', L],
  ['sajama', 'Von Sajama zu den heißen Quellen', 'run', 'Nationalpark Sajama', L],
  ['cochasqui', 'Pyramiden von Cochasquí', 'run', 'Nördlich von Quito', L],
  ['parinacota', 'Rund um Parinacota', 'run', 'Nationalpark Lauca', L],
  ['purmamarca', 'Paseo de los Colorados', 'run', 'Purmamarca', L],
  ['ritten', 'Erdpyramiden am Ritten', 'run', 'Südtirol, ab Oberbozen', L],
  ['oberlienz', 'Über Oberdrum und Grittldorf', 'run', 'Osttirol, ab Oberlienz', L],
  ['fluehli', 'Von Flühli zum Chessiloch', 'run', 'Entlebuch', L],
  ['schoenecken', 'Altburger Bachtal', 'run', 'Eifel, ab Schönecken', L],
  ['amelinghausen', 'Kronsbergheide und Oldendorfer Totenstatt', 'run', 'Lüneburger Heide', L],
  ['noeggenschwiel', 'Rosendorf Nöggenschwiel', 'run', 'Südschwarzwald', L],
];
const LAND = Object.fromEntries(Object.entries({
  Deutschland: 'feldberg schauinsland rossfeld brocken mittelrhein berlinmitte speicherstadt dresden philosophenweg alster tiergarten englischergarten koeln frankfurt phoenixsee maschsee schlachtensee tempelhof isar nymphenburg stuttgart woehrdersee elbufer eibsee bastei drachenfels partnachklamm schoenecken amelinghausen noeggenschwiel',
  Frankreich: 'alpe-dhuez ventoux galibier tourmalet croixdefer paris nizza', Italien: 'stelvio gavia pordoi zoncolan mortirolo dreizinnen rom venedig florenz dreizinnenrunde cinqueterre ritten',
  Österreich: 'grossglockner timmelsjoch kitzhorn prater donauinsel salzburg oberlienz', Schweiz: 'furka grimsel gotthard lauterbrunnen luzern fluehli', Spanien: 'angliru formentor sacalobra barcelona madrid', Belgien: 'muur', Niederlande: 'amsterdam', Tschechien: 'prag',
  Norwegen: 'trollstigen preikestolen', Großbritannien: 'hydepark themse edinburgh', Griechenland: 'marathon', USA: 'maunakea centralpark goldengate brooklyn diamondhead washington highline', Kanada: 'stanleypark', Brasilien: 'rio saopaulo', Japan: 'kyoto tokio asakusa yanaka shibuya meguro gion arashiyama nara dotonbori hiroshima kamakura enoshima yokohama kanazawa nikko himeji osakaburg kamogawa sapporo fushimi kawaguchiko miyajima nakasendo', Portugal: 'lissabon', Ungarn: 'budapest', Dänemark: 'kopenhagen',
  Taiwan: 'taipeh jiufen sonnemondsee elefantenberg', China: 'shanghai peking xian westsee mutianyu peak dragonsback', Südkorea: 'seoul busan', Vietnam: 'hanoi', Thailand: 'bangkok', Kambodscha: 'angkor', Singapur: 'singapur', Nepal: 'kathmandu', Türkei: 'istanbul', Jordanien: 'petra', Argentinien: 'buenosaires fitzroy purmamarca', Peru: 'cusco lima machupicchu tambomachay moray raqchi palccoyo colca', Bolivien: 'isladelsol sajama', Kolumbien: 'cartagena monserrate', Ecuador: 'quito cochasqui', Marokko: 'marrakesch', Ägypten: 'gizeh kairo luxor', Tansania: 'sansibar', Tunesien: 'sidibousaid', Indien: 'mumbai', Uruguay: 'montevideo', Südafrika: 'seapoint lionshead tafelberg', Kenia: 'karura', Indonesien: 'ubud', Chile: 'santiago parinacota', Simbabwe: 'viktoria', Australien: 'bondi',
}).flatMap(([l, ids]) => ids.split(' ').map(id => [id, l])));
// Steilster glaubhafter Wert. Das Geländemodell kennt keine Tunnel und legt die Straße dort über den Berg: solche Zacken kappen
const CAP: Record<string, number> = { edinburgh: 30, jiufen: 18, cusco: 14, kathmandu: 14, istanbul: 10, quito: 10, muur: 20, zoncolan: 22, angliru: 23.5, mortirolo: 18, kitzhorn: 22, dreizinnen: 19, maunakea: 20, gavia: 16, goldengate: 7, tokio: 3, rio: 2, partnachklamm: 9, philosophenweg: 18, prag: 13, kyoto: 8, marathon: 13, formentor: 10, feldberg: 10, tourmalet: 13, centralpark: 8 };
function tame(t: ReturnType<typeof buildTrack>, cap: number) {
  const e = t.ele, k = cap / 100;
  for (let i = 1; i < e.length; i++) e[i] = Math.min(e[i], e[i - 1] + k * (t.d[i] - t.d[i - 1]));
  for (let i = e.length - 2; i >= 0; i--) e[i] = Math.min(e[i], e[i + 1] + k * (t.d[i + 1] - t.d[i]));
  t.g = grades(t.d, e); return t;
}
// Hier liegt BRouter grob daneben: in der Schlucht von Machu Picchu bis 390 m (Gipfel in der Mitte statt am Ziel), am Ufer im Stanley Park auf den Klippen, auf der Brooklyn Bridge auf dem Wasser.
// Stützpunkte [Meter der Strecke, Höhe]: Geländemodell (scripts/hoehen-neu.ts), Uferweg knapp über dem Meer, Gehweg der Brücke rund 5 m über der Fahrbahn (36 m an den Türmen, 41 m in der Mitte)
const EIGEN: Record<string, [number, number][]> = {
  machupicchu: [[0, 2062], [200, 2047], [400, 2035], [610, 2035], [810, 2028], [1020, 2016], [1230, 2004], [1430, 1994], [1640, 1989], [1840, 1995], [2030, 2020], [2240, 2060], [2430, 2110], [2620, 2160], [2790, 2202], [2970, 2243], [3140, 2280], [3340, 2322], [3530, 2360], [3700, 2392], [3880, 2412], [4070, 2422], [4275, 2429]],
  stanleypark: [[0, 4], [1200, 4], [3000, 5], [4300, 6], [5500, 6], [6700, 5], [7900, 5], [8655, 7]],
  brooklyn: [[0, 12], [200, 13], [760, 39], [1003, 43], [1246, 39], [1850, 18], [1920, 14], [2020, 11], [2215, 5]],
};
function eigen(t: ReturnType<typeof buildTrack>, p?: [number, number][]) {
  if (!p) return t; const x = p.map(q => q[0]), y = p.map(q => q[1]), roh = t.d.map(d => interp(x, y, d));
  t.ele = t.d.map(d => { let a = 0, n = 0; for (let k = -40; k <= 40; k += 10) { const u = Math.max(0, Math.min(t.d[t.d.length - 1], d + k)); a += interp(t.d, roh, u); n++; } return a / n; }); t.g = grades(t.d, t.ele); return t;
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
// Hier gehört der Abstecher dazu: Gipfel, Festung, Aussichtspunkt
const KEEP = ['fushimi', 'florenz', 'salzburg', 'dotonbori', 'cartagena'];
const out = META.map(([id, name, sport, place, group]) => {
  if (!existsSync(`${process.argv[2]}/${id}.json`)) { console.log('FEHLT', id); return null!; }
  if (!LAND[id]) throw new Error('Land fehlt: ' + id);
  const raw: P[] = JSON.parse(readFileSync(`${process.argv[2]}/${id}.json`, 'utf8')).features[0].geometry.coordinates, c = sport === 'run' && !KEEP.includes(id) ? despur(raw) : raw;
  // Japan: Gräben und Lücken im Geländemodell unter dem Meeresspiegel zählen als fehlend
  const t = eigen(tame(buildTrack(c.map((p: number[]) => [p[1], p[0], (id === 'tokio' ? p[2] < 2 : LAND[id] === 'Japan' && p[2] < 0) ? null : p[2] ?? null]), 2500, id === 'muur' ? undefined : 60), CAP[id] ?? (group === T || group === L ? 32 : sport === 'run' ? 6 : 13)), EIGEN[id]);
  // Länge und Höhenmeter so, wie die App sie nach dem Entpacken zählt
  const pts = encode(t), u = decode(pts), r = { id, name, sport, place, land: LAND[id], group, len: Math.round(length(u)), up: Math.round(ascent(u.ele)), top: Math.round(Math.max(...t.ele)), poly: sketch(t), pts, ...(group === L ? { begleiter: 'lama' } : {}) };
  console.log(name, r.len, r.up, 'max', Math.max(...t.g).toFixed(1) + '%', climbs(t).map(k => `${(k.from / 1000).toFixed(1)}-${(k.to / 1000).toFixed(1)} ${k.avg.toFixed(1)}%`).join(' | '), r.pts.length);
  return r;
}).filter(Boolean);
writeFileSync(new URL('../src/lib/classics.json', import.meta.url), JSON.stringify(out));

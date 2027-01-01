// Lizenz- und Quellenliste: sammelt die Angaben aus den Blättern und Quellenlisten unter public/, dazu Karten-, Luftbild- und Code-Quellen aus src/.
// node scripts/lizenzen.mjs <Ausgabeordner>   schreibt roh.json, liste.md und fehlt-in-app.md
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { welt } from './welt/welt-dateien.mjs';
import { SATELLITE } from '../src/lib/imagery.ts';
import { SOURCES, UNSURE } from '../src/lib/aerial.ts';

const aus = process.argv[2] ?? '.', P = 'public/', lies = p => readFileSync(p, 'utf8'), json = p => JSON.parse(lies(p));
const roh = new Map(), /** geladene Dateien, die eine Angabe abdeckt */ gedeckt = new Set();
/** Ein Eintrag je Vorlage: gleiche Quelle, Lizenz und Name fallen zusammen, die Fundorte sammeln sich */
function nimm({ pfad, was, quelle = '', url = '', lizenz = '', autor = '', gefunden }) {
  const k = [was, quelle, url, lizenz, autor].join('|'); let e = roh.get(k);
  if (!e) roh.set(k, e = { pfad: [], was, quelle, url, lizenz, autor, gefunden: [] });
  for (const [l, v] of [[e.pfad, pfad], [e.gefunden, gefunden]]) if (v && !l.includes(v)) l.push(v);
}
const anbieter = u => /polyhaven/.test(u) ? 'Poly Haven' : /ambientcg/.test(u) ? 'ambientCG' : /wikimedia/.test(u) ? 'Wikimedia Commons' : /github|rsms|blender\.org/.test(u) ? 'Schriftprojekt' : /sketchfab/.test(u) ? 'Sketchfab' : /^https?:/.test(u) ? new URL(u).host : u ? 'eigene Angabe' : '';
const zerlege = q => ({ quelle: anbieter(q), url: /^https?:/.test(q) ? q : '' });

const { dateien, rest } = welt('.'), alleDateien = [...dateien, ...rest];

// 1. Blätter mit quellen[] (Bausätze, Wahrzeichen, Bautypen, Pflanzen, Tiere)
const ids = new Set(), blaetter = {};
for (const art of ['bau', 'mark', 'typ', 'flora', 'tiere']) {
  const O = `models/${art}/`; blaetter[art] = new Set();
  for (const f of readdirSync(P + O).filter(f => f.endsWith('.json') && f !== 'index.json')) {
    const j = json(P + O + f); if (!j.quellen) continue; const pfad = O + f.slice(0, -5);
    blaetter[art].add(f.slice(0, -5));
    for (const q of j.quellen) {
      if (typeof q === 'string') { // Tiere: freier Text
        const fremd = /CC BY/.test(q); nimm({ pfad, was: `${art}: ${q.slice(0, 160)}`, quelle: fremd ? 'Sketchfab' : 'eigenes Werk', url: q.match(/https:\/\/sketchfab[^\s,]+/)?.[0] ?? '', lizenz: fremd ? 'CC BY 4.0' : 'eigenes Werk', autor: fremd ? 'Yury Misiyuk (Tim0)' : '', gefunden: O + f }); continue;
      }
      const u = q.quelle ?? q.url ?? '', id = q.id ?? q.name; ids.add(id);
      nimm({ pfad, was: id, ...zerlege(u || (q.lizenz === 'selbst erzeugt' ? 'selbst erzeugt' : '')), ...(!/^https?:/.test(u) && u ? { quelle: u } : {}), lizenz: q.lizenz ?? '', autor: q.autor ?? '', gefunden: O + f });
    }
    if (j.quelle_daten) nimm({ pfad, was: 'Geländedaten / Höhen', quelle: j.quelle_daten, lizenz: /dl-de/.test(j.quelle_daten) ? 'dl-de/by-2-0' : 'ODbL 1.0', autor: /GeoSN/.test(j.quelle_daten) ? 'GeoSN' : 'OpenStreetMap-Mitwirkende', gefunden: O + f });
  }
}

// 2. Blätter mit texturen/vorlagen (Möbel, Boote, Schiffe)
for (const f of ['moebel/moebel', 'moebel/kutsche', 'moebel/moped', 'moebel/strasse', 'moebel/verkehr', 'moebel/ware', 'leben/boote', 'leben/vaporetto', 'bruecke/schiffe']) {
  const p = `${P}models/${f}.json`; if (!existsSync(p)) continue; const j = json(p), pfad = 'models/' + f;
  for (const [n, q] of Object.entries(j.texturen ?? {})) if (q?.quelle) nimm({ pfad, was: n, ...zerlege(q.quelle), lizenz: q.lizenz ?? '', gefunden: `models/${f}.json` });
  for (const u of j.vorlagen ?? []) nimm({ pfad, was: u.split('/').pop(), ...zerlege(u), lizenz: j.lizenz?.match(/CC0/) ? 'CC0 1.0' : '', gefunden: `models/${f}.json` });
  if (j.lizenz) nimm({ pfad, was: 'Modelle ' + f, quelle: 'eigenes Werk', lizenz: 'eigenes Werk', gefunden: `models/${f}.json: "${j.lizenz}"` });
}

// 3. Quellenlisten
for (const [n, q] of Object.entries(json(P + 'models/bruecke/quellen.json'))) nimm({ pfad: 'models/bruecke: ' + n, was: n, ...zerlege(q.quelle ?? ''), lizenz: /^eigenes/.test(q.lizenz) ? 'eigenes Werk' : q.lizenz, autor: q.urheber ?? '', gefunden: 'models/bruecke/quellen.json' });
for (const [ordner, feld] of [['boden', 'schichten'], ['fels', 'bilder'], ['hang', 'schichten'], ['hang', 'brocken']]) {
  const j = json(`${P}world/${ordner}/quellen.json`);
  for (const q of j[feld] ?? []) nimm({ pfad: `world/${ordner}/${q.name ?? q.vorlage}`, was: q.vorlage ?? q.name, ...zerlege(q.quelle), lizenz: 'CC0 1.0', gefunden: `world/${ordner}/quellen.json` });
}
for (const f of readdirSync(P + 'world/env').filter(f => f.endsWith('.json'))) { const j = json(P + 'world/env/' + f); nimm({ pfad: 'world/env/' + j.art, was: 'Himmel ' + j.art, ...zerlege(j.quelle), lizenz: j.lizenz, gefunden: 'world/env/' + f }); }
for (const l of lies(P + 'models/klein/quellen.txt').split(/\r?\n/)) { const m = l.match(/^(\w+): (.+)$/); if (m) nimm({ pfad: 'models/klein/klein_c, klein_n', was: m[1], quelle: m[2], lizenz: /gerechnet|Zeichnung/.test(m[2]) ? 'eigenes Werk' : 'CC0 1.0', gefunden: 'models/klein/quellen.txt' }); }
nimm({ pfad: 'models/hain/stein_*', was: 'Japanese Stone Wall', quelle: 'Poly Haven', url: 'https://polyhaven.com/a/japanese_stone_wall', lizenz: 'CC0 1.0', gefunden: 'models/hain/quellen.txt' });
nimm({ pfad: 'models/hain/zaun_*, blueten_*', was: 'Zaun, Blüten', quelle: 'eigenes Werk', lizenz: 'eigenes Werk', gefunden: 'models/hain/quellen.txt' });

// 4. Figuren, Pflanzenmodell, Schriften
for (const pfad of ['models/people/*', 'models/leben/<Passanten>']) nimm({ pfad, was: 'Figuren und Bewegungen', quelle: 'Microsoft Rocketbox', url: 'https://github.com/microsoft/Microsoft-Rocketbox', lizenz: 'MIT', autor: 'Copyright (c) 2020 Microsoft', gefunden: 'models/people/people.json, models/leben/leute.json, models/rocketbox-LICENSE.txt' });
nimm({ pfad: 'models/natur.glb (wird nicht mehr geladen)', was: 'Pflanzenmodelle', quelle: 'Quaternius', url: 'https://quaternius.com', lizenz: 'CC0 1.0', autor: 'Quaternius', gefunden: 'src/welt/flora.ts (Kopfkommentar), World.tsx' });

// 5. Nachgetragen: Angaben, die nur im Code oder im Arbeitsordner stehen
const strasse = { asphalt: 'clean_asphalt', asphalt_alt: 'Asphalt021', betonfeld: 'Concrete034, Concrete036', bogen: 'PavingStones048', bord: 'Granite002B', gehplatten: 'PavingStones029', granitbahn: 'Granite002B, Concrete036, Rock043L', kachel: 'Concrete036', kies: 'rocky_trail', kies_fein: 'Gravel037', klinker: 'PavingStones114', mosaik: 'PavingStones046', pflaster: 'cobblestone_floor_08', platten: 'PavingStones112', schotter: 'Gravel022', steinplatten: 'large_grey_tiles', verbund: 'PavingStones114', zickzack: 'PavingStones071' };
for (const [n, v] of Object.entries(strasse)) nimm({ pfad: `world/strasse/${n}*`, was: v, quelle: /^[a-z]/.test(v) ? 'Poly Haven' : 'ambientCG', lizenz: 'CC0 1.0', gefunden: 'Arbeitsordner: strassen/werk/belag.mjs, strassen/tex.mjs, kernf/kies.cjs (nicht im Projekt!)' });
for (const v of ['Rock050', 'Rock029']) { nimm({ pfad: 'models/tiere/pirca*', was: v, quelle: 'ambientCG', url: 'https://ambientcg.com/a/' + v, lizenz: 'CC0 1.0', gefunden: 'scripts/blender/hirtenmauer.py' }); }
nimm({ pfad: 'models/mark/kachel/asien_bayon* (wird nicht geladen)', was: 'asien_bayon', quelle: 'eigenes Werk', lizenz: 'eigenes Werk', gefunden: 'Arbeitsordner: mark/asien/tex_bayon.mjs' });
nimm({ pfad: 'world/wasser/*', was: 'Wellen, Grund, Schaum', quelle: 'selbst erzeugt, Grund von Poly Haven', lizenz: 'CC0 1.0', gefunden: 'src/welt/worldwater.ts (Kopfkommentar)' });
nimm({ pfad: 'world/*.webp (asphalt, brick, concrete, forest, grass, paved, plaster, rock, roof, sand, snow, stone, wall, sky-*)', was: 'Grundfotos, altes Himmelsbild', quelle: 'Poly Haven oder ambientCG (nur Sammelangabe, Vorlage je Bild nicht notiert)', lizenz: 'CC0 1.0', gefunden: 'src/welt/worldlook.ts (Kopfkommentar)' });
for (const n of ['reklame', 'reklame_west']) nimm({ pfad: `models/moebel/${n}*.webp`, was: 'Leuchtreklamen, selbst gezeichnet', quelle: 'eigenes Werk', lizenz: 'eigenes Werk', gefunden: n === 'reklame' ? 'Arbeitsordner: nacht3/reklame.mjs' : 'Arbeitsordner: nyrio/reklame_west.mjs' });
for (const [was, lizenz] of [['Noto Sans JP/SC/KR, Potta One, Yuji Syuku (Leuchtreklamen, nur als Bild)', 'SIL OFL 1.1'], ['Kosugi Maru (Leuchtreklamen, nur als Bild)', 'Apache License 2.0']]) nimm({ pfad: 'models/moebel/reklame*.webp', was, quelle: 'Schriftprojekt', lizenz, gefunden: 'Arbeitsordner: nacht3/reklame.mjs' });
for (const f of ['Sofia Sans', 'Sofia Sans Condensed']) nimm({ pfad: 'Schrift der App (wird mit ausgeliefert)', was: f, quelle: '@fontsource-variable', lizenz: 'SIL OFL 1.1', autor: 'The Sofia Sans Project Authors', gefunden: 'package.json, node_modules/@fontsource-variable' });
for (const p of Object.keys(json('package.json').dependencies).filter(p => !p.startsWith('@fontsource'))) { const j = json(`node_modules/${p}/package.json`); nimm({ pfad: 'JavaScript im Bau', was: p, quelle: 'npm', url: 'https://www.npmjs.com/package/' + p, lizenz: j.license, autor: typeof j.author === 'string' ? j.author : j.author?.name ?? '', gefunden: `node_modules/${p}/package.json` }); }

// 6. Dienste, die zur Laufzeit geladen werden
const dienst = (was, quelle, url, lizenz, autor, gefunden) => nimm({ pfad: 'Dienst (zur Laufzeit)', was, quelle, url, lizenz, autor, gefunden });
dienst('Kartendaten, Strecken, Fundstellen (classics.json, bergstrassen.json, festbruecken.json, worldhain.json, typ/orte, typ/stellen)', 'OpenStreetMap', 'https://www.openstreetmap.org/copyright', 'ODbL 1.0', '© OpenStreetMap-Mitwirkende', 'src/lib, World.tsx, App.tsx');
dienst('Kartenkacheln und Kartenstile', 'OpenFreeMap / OpenMapTiles', 'https://openfreemap.org', 'ODbL 1.0 (Daten), Namensnennung OpenMapTiles', 'OpenFreeMap © OpenMapTiles', 'World.tsx, MapView.tsx');
dienst('Fehlende Häuser', 'Overture Maps Foundation', 'https://overturemaps.org', 'ODbL 1.0', 'Overture Maps Foundation, OSM, Microsoft, Google Open Buildings, Esri', 'src/welt/worldhaeuser.ts');
dienst('Höhenkacheln (Terrarium)', 'Mapzen Terrain Tiles auf AWS', 'https://github.com/tilezen/joerd/blob/master/docs/attribution.md', 'gemischt, Namensnennung Pflicht', 'siehe fehlt-in-app.md', 'src/components/MapView.tsx');
dienst('Satellitenbild 2016/2017', 'EOxCloudless', 'https://cloudless.eox.at', 'CC BY 4.0', 'EOX IT Services GmbH', 'src/lib/imagery.ts; Lizenz laut WMTSCapabilities.xml (die Lizenzseite nennt CC BY-NC-SA für nicht gewerblich)');
dienst('Straßenfotos', 'Mapillary', 'https://www.mapillary.com', 'CC BY-SA 4.0', 'je Foto', 'src/components/StreetView.tsx');
dienst('Street View', 'Google', 'https://maps.google.com/help/terms_maps/', 'Google-Nutzungsbedingungen (Widget zeigt den Hinweis selbst)', 'Google', 'src/components/StreetView.tsx, Privacy.tsx');
for (const s of SOURCES) dienst('Luftbild ' + (s.land || s.id), s.id, s.link, s.lic, s.credit, 'src/lib/aerial.ts, imagery.ts');
for (const s of UNSURE) nimm({ pfad: 'Luftbild-Dienst, abgeschaltet (UNSURE, wird nicht geladen)', was: s.id, quelle: s.id, url: s.link ?? '', lizenz: 'unklar', autor: s.credit, gefunden: 'src/lib/aerial.ts' });

// 7. Geladene Dateien ohne Angabe: Was weder ein Blatt noch eine Liste abdeckt
const stamm = p => p.split('/').pop().replace(/(\.[a-z]{1,2})?\.(webp|glb|bin|json|txt)$/, '').replace(/(_(c|n|orm|fc|fn|form|far|k))+$/, '');
/* Was ein Blatt mit quellen[] ausdrücklich nennt: Dateinamen, geteilte Teile (glb), Rinden */
const genannt = new Set();
for (const art of ['bau', 'mark', 'typ', 'flora']) for (const n of blaetter[art]) { const j = json(`${P}models/${art}/${n}.json`); if (j.glb) genannt.add(String(j.glb).replace(/\.glb$/, '') + '.glb'); for (const o of [j.tex, ...Object.values(j.kacheln ?? {})]) for (const v of Object.values(o ?? {})) if (typeof v === 'string') genannt.add(v); for (const r of Object.values(j.rinden ?? {})) for (const e of ['.webp', '_k.webp', '_n.webp']) genannt.add(r.bild + e); }
const blatt = (art, p) => { let s = p.split('/').pop().replace(/\.(webp|glb|bin|json)$/, ''); while (s) { if (blaetter[art].has(s)) return true; const t = s.replace(/[-_.][^-_.]*$/, ''); if (t === s) return false; s = t; } return false; };
const ohne = [];
for (const p of alleDateien) {
  if (p.includes('mark/probe/') || /quellen\.(json|txt)$|LIZENZEN|LICENSE/.test(p)) continue;
  const [wurzel, art] = p.split('/'); let da = false;
  if (genannt.has(p.split('/').pop()) && art !== 'tiere') da = true;
  else if (wurzel === 'world') da = !/^world\/f\d/.test(p);
  else if (/^models\/(mark|typ)\/kachel\/|^models\/mark\/kachel\//.test(p) || art === 'bau') da = blatt('bau', p) || ids.has(stamm(p)) || /\/index\.json$/.test(p);
  else if (blaetter[art]) da = blatt(art, p) || /index\.json$|\/(orte|stellen)\//.test(p) || art === 'tiere' && /\/bild\/|hund-locken/.test(p);
  else da = ['moebel', 'klein', 'hain', 'bruecke', 'leben', 'people'].includes(art) || /natur\.glb/.test(p);
  if (/pirca|asien_bayon/.test(p)) da = true;
  if (!da) ohne.push(p);
}
const geladen = new Set(dateien), gruppen = new Map();
for (const p of ohne) { const k = p.replace(/(_(c|n|o|orm|fc|fn|form|k))*(\.h)?\.(webp|glb|json|bin)$/, '').replace(/^world\/f\d$/, 'world/f0..f7') + (geladen.has(p) ? '' : ' (nicht geladen)'); gruppen.set(k, [...(gruppen.get(k) ?? []), p]); }
for (const [k, l] of gruppen) nimm({ pfad: k, was: `${l.length} Datei(en): ${l.slice(0, 3).join(', ')}`, gefunden: 'nirgends' });

const liste = [...roh.values()];
writeFileSync(join(aus, 'roh.json'), JSON.stringify(liste, null, 1));

// ---------- liste.md ----------
const gruppe = e => {
  const l = e.lizenz;
  if (!l || /unklar|\bNC\b|\bND\b|editorial|Mixamo/i.test(l)) return 'UNKLAR';
  if (/CC BY/.test(l) && !/CC BY-SA/.test(l) && !/^Luftbild/.test(e.was)) return 'CC BY';
  if (/SIL|OFL|Open Font/.test(l)) return 'OFL-Schriften';
  if (/eigen|selbst/i.test(l) && !/CC0/.test(l)) return 'Eigenes Werk';
  if (/^(MIT|BSD|ISC|Apache)|Bitstream/.test(l)) return 'MIT / anderer Code und Schriften';
  if (/CC0|gemeinfrei|Public Domain/.test(l)) return 'CC0 / gemeinfrei';
  return 'Datenlizenzen (dl-de, ODbL, amtliche Luftbilder, Dienste)';
};
const nach = Object.groupBy(liste, gruppe), kurz = (l, n = 3) => l.length > n ? `${l.slice(0, n).join(', ')} (+${l.length - n})` : l.join(', '), z = s => String(s ?? '').replaceAll('|', '/').replaceAll('\n', ' ');
const ORDNUNG = [['CC0 / gemeinfrei', 'Keine Namensnennung nötig.'], ['CC BY', 'Namensnennung PFLICHT: Urheber, Titel, Link, Lizenz, Hinweis auf Änderung.'], ['Datenlizenzen (dl-de, ODbL, amtliche Luftbilder, Dienste)', 'Genauer Quellenvermerk Pflicht.'], ['OFL-Schriften', 'Gebackene Schriftbilder brauchen keine Nennung. Ausgelieferte Schriftdateien behalten Lizenz und Urheber (in den Dateien).'], ['MIT / anderer Code und Schriften', 'Lizenztext und Copyright gehören zu jeder ausgelieferten Kopie.'], ['Eigenes Werk', 'Selbst gebaut oder gerechnet.'], ['UNKLAR', 'Keine Quelle oder Lizenz notiert, oder Lizenz verbietet die Nutzung.']];
let md = '# Lizenzen und Quellen (node scripts/lizenzen.mjs)\n\nDetails je Fundort: roh.json.\n\n' + ORDNUNG.map(([g]) => `- ${g}: ${nach[g]?.length ?? 0} Einträge`).join('\n') + '\n';
for (const [g, hinweis] of ORDNUNG) md += `\n## ${g} (${nach[g]?.length ?? 0})\n\n${hinweis}\n\n| Was | Quelle | Link | Lizenz | Urheber | Dateien |\n|---|---|---|---|---|---|\n` + (nach[g] ?? []).sort((a, b) => a.was.localeCompare(b.was)).map(e => `| ${z(e.was)} | ${z(e.quelle)} | ${z(e.url)} | ${z(e.lizenz)} | ${z(e.autor)} | ${z(kurz(e.pfad))} |`).join('\n') + '\n';
writeFileSync(join(aus, 'liste.md'), md);

// ---------- fehlt-in-app.md ----------
const pflicht = SOURCES.filter(s => /CC BY|dl-de\/by|Open Government|Open Data|Datos Abiertos|Licence Ouverte|wie CC BY|Lizenz für offene|Modellicentie|data\.gov\.hk/.test(s.lic));
writeFileSync(join(aus, 'fehlt-in-app.md'), `# Pflichtangaben, die die App nicht (vollständig) zeigt

Geprüft gegen World.tsx (Feld "Leistung und Quellen"), Aerial.tsx (Credits), MapView.tsx (MapLibre-Attribution), App.tsx (Fuß), PetPick.tsx, StreetView.tsx.

## 1. Fehlt ganz: Geländemodell Bastei (dl-de/by-2-0)
Text für das Quellenfeld der Welt:
> Felsen der Bastei aus dem Geländemodell DGM1: © GeoSN, [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0), bearbeitet.

(Der Link auf den Datensatz selbst ist nicht notiert; dl-de/by-2-0 verlangt ihn, wenn er bereitgestellt wird.)

## 2. Unvollständig: Höhenkacheln (Mapzen Terrain Tiles)
Die App zeigt nur "Gelände: Mapzen, SRTM, EU-DEM" (World.tsx, MapView.tsx). Vorlage von https://github.com/tilezen/joerd/blob/master/docs/attribution.md (abgerufen mit WebFetch, vor dem Einbau Wortlaut dort gegenlesen):
> Mapzen. ArcticDEM terrain data DEM(s) were created from DigitalGlobe, Inc., imagery and funded under National Science Foundation awards 1043681, 1559691, and 1542736. Australia terrain data © Commonwealth of Australia (Geoscience Australia) 2017. Austria terrain data © offene Daten Österreichs – Digitales Geländemodell (DGM) Österreich. Canada terrain data contains information licensed under the Open Government Licence – Canada. Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers. Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration. Mexico terrain data source: INEGI, Continental relief, 2016. New Zealand terrain data Copyright 2011 Crown copyright (c) Land Information New Zealand and the New Zealand Government (All rights reserved). Norway terrain data © Kartverket. United Kingdom terrain data © Environment Agency copyright and/or database right 2015. All rights reserved. United States 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey.

## 3. Unvollständig: Satellitenbild
Es fehlen Link, Lizenz und "modified". Text (statt "Sentinel-2 cloudless von EOX (Copernicus-Daten 2016 und 2017)"; in World.tsx, Aerial.tsx, imagery.ts SATELLITE.credit):
> EOxCloudless [https://cloudless.eox.at](https://cloudless.eox.at) by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 & 2017), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

Heute: ${SATELLITE.credit}

## 4. Unvollständig: Luftbilder (Lizenzname und Link fehlen)
Gezeigt wird nur der Name (credits() in aerial.ts). lic und link stehen in SOURCES, die Oberfläche benutzt sie nicht. Je sichtbarer Quelle sollte stehen: "<Vermerk>, <Lizenz mit Link>, bearbeitet".

| Dienst | Text |
|---|---|
${pflicht.map(s => `| ${s.id} | ${s.credit.includes(s.lic) ? s.credit : s.credit + ', ' + s.lic}, bearbeitet (${s.link})${s.id === 'tor' ? ' — Contains information licensed under the Open Government Licence – Toronto.' : ''} |`).join('\n')}

Nicht geprüft: Manche Ämter schreiben einen eigenen Wortlaut vor (Jahr, voller Amtsname). Der wurde nicht bei jedem Anbieter nachgelesen.

## 5. Nur an einer Stelle: Hundemodell (CC BY 4.0)
Die Nennung steht in der Tierauswahl (PetPick.tsx). Wer in der Welt oder beim Zuschauen nur den Hund eines anderen sieht, sieht sie nie. Zusatz für das Quellenfeld der Welt:
> Hund nach ["Dog" von Yury Misiyuk](https://sketchfab.com/3d-models/dog-a89b49b3d9c647a8805d8d5287f47f48), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de), verändert.

## 6. Keine Bildschirmnennung, aber Lizenztext mitliefern
Die App liefert keine Liste der Code-Lizenzen aus (three, React, React Router, Firebase, MapLibre, pbf, vector-tile, earcut; MIT, BSD-3-Clause, ISC, Apache-2.0). Vorschlag: beim Bau eine Datei "lizenzen.txt" aus node_modules/<Paket>/LICENSE erzeugen und unter Datenschutz/Impressum verlinken. Ob der Bau Lizenzkommentare behält, wurde nicht geprüft.

## Zu viel: Quaternius
World.tsx nennt "Pflanzen: Quaternius"; natur.glb wird aber nicht mehr geladen (flora() ohne Aufrufer). Die Pflanzen kommen aus den eigenen Paketen (Poly Haven, ambientCG).
`);
console.log(Object.fromEntries(ORDNUNG.map(([g]) => [g, nach[g]?.length ?? 0])));
for (const e of nach.UNKLAR ?? []) console.log('UNKLAR', e.pfad[0], '|', e.was.slice(0, 120));

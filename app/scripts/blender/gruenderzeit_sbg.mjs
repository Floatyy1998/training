// Salzburg2: Bausatz „gruenderzeit_sbg“, die Bürgerhäuser der Salzburger Altstadt: glatter Putz in blassen Tönen, Fenster mit Faschen, darüber ein niedriges dunkelgraues Dach (in Wirklichkeit Grabendächer hinter der hochgezogenen Mauer).
// Nur neue Regeln über dem Bausatz gruenderzeit_alt (Teile, Atlas und Netze sind dieselben Dateien). Nach jedem Neubau mit gruenderzeit.py noch einmal laufen lassen: node scripts/blender/gruenderzeit_sbg.mjs
import { readFileSync, writeFileSync } from 'node:fs';
const D = new URL('../../public/models/bau/', import.meta.url), lies = n => readFileSync(new URL(n, D), 'utf8'), k = JSON.parse(lies('gruenderzeit_alt.json')), g = JSON.parse(lies('gruenderzeit.json')), r = k.regeln;
k.name = 'gruenderzeit_sbg'; k.kacheln.dach = g.kacheln.dach; delete k.kacheln.ziegel;
r.dach = { form: 'walm', neigung: 24, hochMax: 3.6, ueberstand: .22, blech: 1, dicke: .1, flecken: .15, flechten: 0, kachel: 'dach', farben: ['#6a6866', '#5c5a59', '#746e68', '#585c60', '#6c6560', '#7a6a60'], rinne: 0, brandmauer: .3, kamine: 1.8, gauben: { anteil: .25, abstand: 5, hoch: .15 } };
r.farben = { ...r.farben, wand: ['#efe9da', '#e9dfc4', '#ece2cf', '#e6d6b4', '#e2c6b4', '#dcb9a8', '#d5d6c2', '#cdd3c6', '#dcdcd6', '#eae6de', '#e3cfa6', '#d9c3b8', '#c9cfd0', '#e8dccb'] };
r.arkade = { ...r.arkade, anteil: .04 }; r.balkon = .02; r.haus = { ...r.haus, breite: [10, 18], traufsprung: 1.1 };
writeFileSync(new URL('gruenderzeit_sbg.json', D), JSON.stringify(k));
// Ins Verzeichnis: gleich vor dem Schreiben frisch gelesen, nur die eine Zeile
const zeilen = lies('index.json').split('\n').filter(z => !z.includes('"gruenderzeit_sbg"')), i = zeilen.findIndex(z => z.includes('"gruenderzeit_alt_hu"')), alt = zeilen.find(z => z.includes('"gruenderzeit_alt":'));
zeilen.splice(i + 1, 0, alt.replace('gruenderzeit_alt', 'gruenderzeit_sbg').replace(/,?\s*$/, /,\s*$/.test(zeilen[i]) ? ',' : '')); if (!/,\s*$/.test(zeilen[i])) zeilen[i] += ',';
JSON.parse(zeilen.join('\n')); writeFileSync(new URL('index.json', D), zeilen.join('\n'));

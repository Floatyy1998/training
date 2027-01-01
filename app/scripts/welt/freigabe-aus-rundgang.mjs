// Füllt src/welt/weltfreigabe.json aus den Schlussrundgängen: node scripts/welt/freigabe-aus-rundgang.mjs <Ordner mit final0..3> [schreiben]
// „gut" bekommt eine mitgelieferte Strecke nur, wenn alle ihre Stellen auf allen vier Stufen ohne Abbruch und ohne Befund waren
// und ihr Name nicht auf der Liste bekannter Reste steht. Alles andere bleibt Vorschau (fehlt in der Tafel)
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { befund } from './welt-rundgang-befund.mjs';
const [S, schreiben] = process.argv.slice(2), lies = f => JSON.parse(readFileSync(f, 'utf8'));
const ids = lies(new URL('../../src/lib/classics.json', import.meta.url)).map(r => r.id), REST = /paris|shibuya|alster|amsterdam|rom\b|^rom|hanoi|lauterbrunnen|machupicchu|cusco|peking|drachenfels|bondi|brooklyn/, /* Am 1.1.2027 auf den Bögen angesehen: Die Meldung stimmt nicht, dort steht eine Brücke, ein Torbogen, eine Arkade oder die Mauer */ GESEHEN = new Set(['madrid', 'dotonbori', 'mutianyu', 'hiroshima', 'istanbul', 'goldengate', 'budapest', 'speicherstadt', 'frankfurt', 'venedig']);
const GRENZE = [.4e6, .8e6, 1.6e6, 3e6], schlecht = new Map(), gesehen = new Map();
for (const t of [0, 1, 2, 3]) { const f = `${S}/final${t}/ergebnis.json`; if (!existsSync(f)) throw new Error('fehlt: ' + f);
  for (const x of Object.values(lies(f))) { gesehen.set(x.strecke, (gesehen.get(x.strecke) ?? 0) + 1); const b = x.abgebrochen ? ['abgebrochen'] : [...befund(x).filter(t => !(GESEHEN.has(x.strecke) && /Weg über Wasser|Weg durch ein Haus/.test(String(t)))), ...((x.dreiecke || 0) > GRENZE[t] ? ['über Dreiecksgrenze'] : [])]; if (b.length) schlecht.set(x.strecke, [...(schlecht.get(x.strecke) ?? []), `Stufe ${t}: ${String(b[0]).slice(0, 60)}`]); } }
const tafel = {}, bleibt = [];
for (const id of ids) { const g = gesehen.get(id) ?? 0; if (g >= 12 && !schlecht.has(id) && !REST.test(id)) tafel[id] = 'gut'; else bleibt.push(`${id} (${g < 12 ? 'nur ' + g + ' von 12 Stellen geprüft' : schlecht.get(id)?.[0] ?? 'bekannter Rest'})`); }
console.log(`gut ${Object.keys(tafel).length} von ${ids.length}, Vorschau ${bleibt.length}`); console.log(bleibt.join('\n'));
if (schreiben) { writeFileSync(new URL('../../src/welt/weltfreigabe.json', import.meta.url), JSON.stringify(tafel, null, 1) + '\n'); console.log('geschrieben'); }

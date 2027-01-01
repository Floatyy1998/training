// Letzter Schritt von `npm run build`, tut nur etwas, wenn mit VITE_WELT_BASIS gebaut wurde:
// legt <Ziel>/<Fassung>/models|world mit genau den geladenen Dateien an (so wie der Bau sie gepackt und verkleinert hat) und nimmt models und world aus dist,
// damit Firebase sie nicht bekommt. Den Ordner <Fassung> als Ganzes auf den eigenen Server kopieren, alte Fassungen dort liegen lassen.
// Ziel: Umgebungsvariable WELT_PAKET, sonst welt-paket/ im App-Ordner
import { copyFileSync, existsSync, mkdirSync, readFileSync, renameSync, rmSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';

const dist = resolve('dist'), zettel = join(dist, 'welt-fassung.json');
if (!existsSync(zettel)) process.exit(0);
const { fassung, dateien, fest } = JSON.parse(readFileSync(zettel, 'utf8'));
if (fest) { for (const d of ['models', 'world', 'fest/models', 'fest/world']) rmSync(join(dist, d), { recursive: true, force: true }); rmSync(zettel); console.log(`welt-paket: App für die Dateien der Fassung ${fassung} auf dem Server gebaut, kein neues Paket.`); process.exit(0); }
const basis = resolve(process.env.WELT_PAKET || 'welt-paket'), ziel = join(basis, fassung), halb = ziel + '.halb';
let bytes = 0;
rmSync(halb, { recursive: true, force: true });
for (const p of dateien) { const von = join(dist, p), nach = join(halb, p); if (!existsSync(von)) { console.error('welt-paket: fehlt in dist: ' + p); process.exit(1); } mkdirSync(dirname(nach), { recursive: true }); copyFileSync(von, nach); bytes += statSync(nach).size; }
rmSync(ziel, { recursive: true, force: true }); renameSync(halb, ziel);
for (const d of ['models', 'world', 'fest/models', 'fest/world']) rmSync(join(dist, d), { recursive: true, force: true });
rmSync(zettel);
console.log(`welt-paket: ${dateien.length} Dateien, ${(bytes / 1e6).toFixed(1)} MB in ${ziel}. Aus dist entfernt: models, world. Vor dem firebase deploy diesen Ordner auf den Server kopieren.`);

// Letzter Schritt von `npm run build`: node scripts/bau/bilder-klein.mjs [Ordner, sonst dist]
// 1. Macht Relief- und Glanzbilder der 3D-Welt kleiner, ohne dass man es sieht: _n.webp und _orm.webp mit Güte 80 und feiner Farbabstufung. Spart beim Laden je Bausatz etwa ein Megabyte.
//    Das Ergebnis merkt sich node_modules/.cache/bilder-klein, der nächste Lauf rechnet nur noch neue Bilder. Die Bilder in public bleiben, wie die Werkzeuge sie gemacht haben.
// 2. Prüft, dass jedes Bild da ist, das die Verzeichnisse der Modelle nennen, und zu jedem Wahrzeichen und Bautyp die halbe Größe für schwache Geräte (_k). Fehlt eins, bricht der Build ab.
import { createHash } from 'node:crypto'; import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
const wo = process.argv[2] ?? 'dist', ende = text => { console.error('bilder-klein: ' + text); process.exit(1); }, lager = new URL('../../node_modules/.cache/bilder-klein/', import.meta.url); mkdirSync(lager, { recursive: true });
/* Bau für die 3D-Dateien auf dem Server (welt-live.json): Hier gibt es nichts zu verkleinern, scripts/bau/welt-paket.mjs räumt danach auf */ { const z = join(wo, 'welt-fassung.json'); if (existsSync(z) && JSON.parse(readFileSync(z, 'utf8')).fest) { console.log('bilder-klein: App für die 3D-Dateien auf dem Server gebaut, nichts zu verkleinern.'); process.exit(0); } }
if (!existsSync(join(wo, 'models/bau'))) ende(`In ${wo} liegen keine Modelle. Erst vite build laufen lassen.`);
const sharp = await import('sharp').then(m => m.default, () => ende('Das Paket sharp fehlt. Einmal npm install laufen lassen.'));
const ordner = ['bau', 'mark', 'typ', 'tiere', 'flora'].map(d => ({ d, voll: join(wo, 'models', d) })).filter(o => existsSync(o.voll)).map(o => ({ ...o, namen: readdirSync(o.voll) }));

const dateien = ordner.flatMap(o => o.namen.filter(f => /_(n|orm)(_k)?\.webp$|-normal\.webp$/.test(f)).map(f => join(o.voll, f))); let vor = 0, nach = 0, neu = 0;
const eins = async p => {
  const roh = readFileSync(p), marke = createHash('sha1').update(roh).digest('hex'), ablage = new URL(marke + '.webp', lager); let b;
  if (existsSync(ablage)) b = readFileSync(ablage); else { b = await sharp(roh).webp({ quality: 80, alphaQuality: 90, effort: 5, smartSubsample: true }).toBuffer(); if (b.length >= roh.length * .92) b = Buffer.alloc(0); writeFileSync(ablage, b); neu++; }
  if (b.length) writeFileSync(p, b); vor += roh.length; nach += b.length || roh.length;
};
let i = 0; await Promise.all(Array.from({ length: 4 }, async () => { while (i < dateien.length) await eins(dateien[i++]); }));

const fehlt = [];
for (const o of ordner) {
  const da = new Set(o.namen);
  for (const f of o.namen.filter(f => f.endsWith('.json'))) for (const [, n] of readFileSync(join(o.voll, f), 'utf8').matchAll(/"([\w.-]+\.webp)"/g)) if (!da.has(n)) fehlt.push(`${o.d}/${n} (genannt in ${f})`);
  if (o.d === 'mark' || o.d === 'typ') for (const f of o.namen) if (f.endsWith('.webp') && !f.endsWith('_k.webp') && !da.has(f.replace('.webp', '_k.webp'))) fehlt.push(`${o.d}/${f.replace('.webp', '_k.webp')}`);
}
if (fehlt.length) ende(`${fehlt.length} Bilder fehlen:\n  ${fehlt.slice(0, 20).join('\n  ')}`);
console.log(`${dateien.length} Relief- und Glanzbilder, ${neu} neu gerechnet: ${(vor / 1e6).toFixed(1)} -> ${(nach / 1e6).toFixed(1)} MB. Alle genannten Bilder sind da.`);

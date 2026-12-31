// Kleine Bilder der Straßenmöbel für die beiden sparsamen Stufen: node scripts/moebel-klein.mjs [ordner] [buch …]
// Die Räder (scripts/moebel-raeder.mjs) macht moebel.py schon selbst
// Ausgewogen .m (35 % der vollen Kante, halb so viel Speicher wie .h) und Sparsam .k (25 %), dazu die Werkstoffbilder .wm und .wk.
// Farbe und Alpha werden getrennt verkleinert: Alpha ist hier keine Deckung, sondern sagt, wo ein Stück seine eigene Farbe trägt.
import sharp from 'sharp'; import { existsSync, statSync } from 'node:fs';
const [ort = 'public/models/moebel', ...buecher] = process.argv.slice(2), vier = n => Math.max(4, Math.round(n / 4) * 4);
for (const b of buecher.length ? buecher : ['moebel', 'strasse', 'verkehr', 'moped', 'kutsche']) { if (!existsSync(`${ort}/${b}.webp`)) { console.log(b, 'fehlt'); continue; }
  const farbe = `${ort}/${b}.webp`, { width: B, height: H, channels } = await sharp(farbe).metadata();
  for (const [q, f, w] of [[.35, 'm', 'wm'], [.25, 'k', 'wk']]) { const x = vier(B * q), y = vier(H * q), g = { fit: 'fill', kernel: 'lanczos3' }, rgb = await sharp(farbe).removeAlpha().resize(x, y, g).raw().toBuffer(); let s = sharp(rgb, { raw: { width: x, height: y, channels: 3 } });
    if (channels === 4) s = s.joinChannel(await sharp(farbe).extractChannel(3).resize(x, y, g).raw().toBuffer(), { raw: { width: x, height: y, channels: 1 } }); await s.webp({ quality: 84, alphaQuality: 90, effort: 6, exact: true, smartSubsample: true }).toFile(`${ort}/${b}.${f}.webp`);
    await sharp(`${ort}/${b}.w.webp`).removeAlpha().resize(vier(x / 2), vier(y / 2), g).webp({ quality: 82, effort: 6 }).toFile(`${ort}/${b}.${w}.webp`); console.log(b, f, x, y, Math.round(statSync(`${ort}/${b}.${f}.webp`).size / 1024) + ' kB'); } }

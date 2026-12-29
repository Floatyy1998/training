// Hunde: PNG aus Blender als WebP in voller und halber Größe ablegen, dazu Modell und JSON: node hund_pack.mjs <Ordner von sharp> <Quelle> <Ziel> <Rasse,...>
import { copyFileSync, existsSync, mkdirSync, statSync } from 'node:fs'; import { createRequire } from 'node:module'; import { readdirSync } from 'node:fs';
const [lib, von, nach, ids] = process.argv.slice(2), sharp = createRequire(import.meta.url)(lib); mkdirSync(nach, { recursive: true }); let summe = 0;
for (const f of readdirSync(von)) {
  const id = ids.split(',').find(i => f.startsWith(`hund_${i}`)), locken = f === 'hund-locken.png'; if (!id && !locken) continue;
  if (/\.(glb|json)$/.test(f)) { copyFileSync(`${von}/${f}`, `${nach}/${f}`); summe += statSync(`${nach}/${f}`).size; console.log(f, Math.round(statSync(`${nach}/${f}`).size / 1024), 'KB'); }
  if (!f.endsWith('.png')) continue; const b = f.slice(0, -4), q = /normal|orm/.test(b) ? 90 : 87, w = (await sharp(`${von}/${f}`).metadata()).width;
  for (const [k, s] of [[1, ''], [.5, '.h']]) { const z = `${nach}/${b}${s}.webp`; await sharp(`${von}/${f}`).resize({ width: Math.round(w * k), kernel: 'lanczos3' }).webp({ quality: q, alphaQuality: 100, exact: true, smartSubsample: true }).toFile(z); summe += statSync(z).size; console.log(b + s + '.webp', Math.round(statSync(z).size / 1024), 'KB'); }
}
console.log('zusammen', Math.round(summe / 1024), 'KB');

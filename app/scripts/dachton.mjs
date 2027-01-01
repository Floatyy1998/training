// Dachton, Neigung, Überstand und Form jedes Haus-Bausatzes aus public/models/bau/*.json, für die Klötze der ersten Sekunden (klotz.ts).
// node scripts/dachton.mjs          → schreibt den Abschnitt DACH in src/welt/kacheltoene.ts neu
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs'; import sharp from 'sharp';
const D = 'public/models/bau/', F = 'src/welt/kacheltoene.ts', lin = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, srgb = v => Math.round(255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055));
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), ton = new Map();
const bild = async f => { if (!ton.has(f)) ton.set(f, existsSync(D + f) ? (await sharp(D + f).removeAlpha().stats()).channels.slice(0, 3).map(c => c.mean) : null); return ton.get(f); };
const out = [], fehlt = [];
for (const f of readdirSync(D).filter(f => f.endsWith('.json') && f !== 'index.json').sort()) {
  const j = JSON.parse(readFileSync(D + f, 'utf8')), d = j.regeln?.dach, kit = f.slice(0, -5); if (!d) { fehlt.push(kit); continue; }
  const k = j.kacheln?.[d.kachel]?.c, m = k ? await bild(k) : null, farben = (d.farben?.length ? d.farben : [d.farbe ?? '#ffffff']).map(hex);
  const mittel = [0, 1, 2].map(i => farben.reduce((s, c) => s + lin(c[i]), 0) / farben.length), rgb = [0, 1, 2].map(i => srgb(mittel[i] * (m ? lin(m[i]) : .6)));
  out.push(`${kit} ${rgb.map(v => v.toString(16).padStart(2, '0')).join('')} ${d.form === 'flach' || !d.neigung ? 0 : Math.round(d.neigung)} ${Math.round((d.ueberstand ?? 0) * 100)} ${d.form ?? 'sattel'}`);
}
let s = readFileSync(F, 'utf8'); const a = '\n/** Dach jedes Bausatzes', i = s.indexOf(a); if (i >= 0) s = s.slice(0, i);
s = s.trimEnd() + `\n/** Dach jedes Bausatzes für die Klötze der ersten Sekunden: mittlerer Ton (sRGB), Neigung in Grad (0 flach), Überstand in cm, Form. Erzeugt von scripts/dachton.mjs aus den Bausatz-Dateien, nicht von Hand ändern */\nexport const DACH: Record<string, { ton: string; neigung: number; ueberstand: number; form: string }> = Object.fromEntries(\`${out.join(',')}\`.split(',').map(z => { const [k, ton, n, u, form] = z.split(' '); return [k, { ton, neigung: +n, ueberstand: +u / 100, form }]; }));\n`;
writeFileSync(F, s); console.log(out.length, 'Bausätze, ohne Dachregel:', fehlt.join(' ') || 'keiner'); console.log(out.filter(z => /^(machiya|paris|mitteleuropa|venedig|alpen|kopenhagen|hochhaus|gewerbe|kykladen) /.test(z)).join('\n'));

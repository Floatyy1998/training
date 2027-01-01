// Mittlere Werte jeder Wand- und Dachkachel, für Häuser in der Weite: Ab 120 m ist eine Kachel nur noch ihr Mittelwert, und alle Flächen einer Zelle gehen mit einem einzigen Aufruf auf die Grafikkarte (Art 'ganz' in worldpack.ts).
// Nach jedem neuen oder neu gebackenen Bausatz: node scripts/kachelwerte.mjs   → schreibt src/welt/kachelwerte.ts
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'; import sharp from 'sharp';
const D = 'public/models/bau/', lin = Float64Array.from({ length: 256 }, (_, v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4), werte = new Map(), fehlt = [];
const mittel = async (f, um) => { const { data, info: { channels: c } } = await sharp(D + f).removeAlpha().raw().toBuffer({ resolveWithObject: true }), s = [0, 0, 0]; for (let i = 0; i < data.length; i += c) for (let k = 0; k < 3; k++) s[k] += um(data[i + k]); return s.map(v => v * c / data.length); };
for (const f of readdirSync(D).filter(f => f.endsWith('.json') && f !== 'index.json' && !f.startsWith('probe')).sort()) for (const k of Object.values(JSON.parse(readFileSync(D + f, 'utf8')).kacheln)) {
  if (werte.has(k.c)) continue; const bild = [k.c_k, k.c].find(q => q && existsSync(D + q)); if (!bild) { fehlt.push(k.c); continue; }
  const o = k.orm && existsSync(D + k.orm) ? await mittel(k.orm, v => v / 255) : [1, 1, 1]; werte.set(k.c, [...await mittel(bild, v => lin[v]), o[0], o[1]].map(v => +v.toFixed(4)));
}
writeFileSync('src/welt/kachelwerte.ts', `// Erzeugt von scripts/kachelwerte.mjs, nicht von Hand ändern. Je Kachelbild: mittlere Farbe (linear), Verschattung, Rauheit\nexport const KACHELWERTE: Record<string, number[]> = {\n${[...werte].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([k, v]) => `  '${k}': [${v.join(', ')}]`).join(',\n')}\n};\n`);
console.log(werte.size, 'Kacheln, fehlen:', fehlt.join(' ') || 'keine');

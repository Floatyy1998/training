// Verzeichnis der Fassaden-Bausätze: node scripts/bau-index.mjs. Nach jedem neuen Bausatz einmal laufen lassen, dann kennt ihn die Welt.
// Steht für die Gegend noch keine Regel in src/welt/worldkitwahl.ts, dort eine Zeile ergänzen
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { stoffVon } from '../src/welt/worldangaben.ts';
const D = new URL('../public/models/bau/', import.meta.url), hat = f => !!f && existsSync(new URL(f, D)), kb = l => Math.round([...new Set(l)].filter(hat).reduce((s, f) => s + statSync(new URL(f, D)).size, 0) / 1024);
const kits = {}, fehlt = [];
for (const f of readdirSync(D).filter(f => f.endsWith('.json') && f !== 'index.json' && !f.startsWith('probe')).sort()) {
  const name = f.slice(0, -5); let j; try { j = JSON.parse(readFileSync(new URL(f, D), 'utf8')); } catch { fehlt.push(name + ': JSON unlesbar'); continue; }
  const t = j.tex, R = j.regeln, glb = (j.glb ? j.glb.replace(/\.glb$/, '') : name) + '.glb', K = Object.values(j.kacheln);
  const klein = [f, t.fc_k ?? t.fc, t.form_k ?? t.form, ...K.map(k => k.c_k ?? k.c)], voll = [f, glb, t.fc, t.fn, t.form, ...K.flatMap(k => [k.c, k.n, k.orm])], mittel = [...voll, t.c_k ?? t.c, t.n_k ?? t.n, t.orm_k ?? t.orm], gross = [...voll, t.c, t.n, t.orm];
  const weg = [...new Set([...klein, ...gross])].filter(x => x && !hat(x)); if (weg.length) { fehlt.push(name + ': ' + weg.join(', ')); continue; } // halb fertige Bausätze bleiben draußen
  // satz: Bausätze mit demselben Satz teilen sich die Bilder. flach: das Dach zählt nicht zur Haushöhe. kb: Größe je Grafikstufe 0 bis 3. stoffe: woraus die Wände bestehen können, für Häuser mit bekanntem Wandstoff
  kits[name] = { satz: t.c.replace(/_c\.webp$/, ''), flach: R.dach.form === 'flach', stoffe: [...new Set([R.wand, ...(R.waende ?? [])].filter(w => w.nur !== 'eg').map(w => stoffVon(w.name ?? '', (j.kacheln[w.kachel]?.c ?? '').replace(/_c\.webp$/, ''))))], kb: [kb(klein), kb(mittel), kb(gross), kb(gross)] };
}
writeFileSync(new URL('index.json', D), '{\n' + Object.entries(kits).map(([k, v]) => `  ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n') + '\n}\n');
console.log(Object.keys(kits).length, 'Bausätze', new Set(Object.values(kits).map(k => k.satz)).size, 'Bildsätze'); for (const f of fehlt) console.log('ausgelassen:', f);

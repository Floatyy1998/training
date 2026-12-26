// Welche Strecken scharfe Luftbilder haben, für den Vorschlag auf der Startseite: node scripts/scharf.mjs. Nach neuen Strecken noch einmal laufen lassen
import { chromium } from 'playwright-core'; import { rolldown } from 'rolldown'; import { readFileSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
const root = new URL('../', import.meta.url), entry = 'virtual:scharf', src = p => fileURLToPath(new URL('src/lib/' + p, root)).replaceAll('\\', '/');
const out = await (await rolldown({ input: entry, plugins: [{ name: 'scharf', resolveId: i => i === entry ? i : null, load: i => i === entry ? `export { pick } from '${src('imagery.ts')}'; export { decode } from '${src('geo.ts')}';` : null }] })).generate({ format: 'iife', name: 'L' });
const code = out.output[0].code, all = JSON.parse(readFileSync(new URL('src/lib/classics.json', root), 'utf8'));
const b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage(); await p.goto('https://training.konrad-dinges.de/icon.svg');
const yes = await p.evaluate(async ([code, all]) => {
  const L = (0, eval)(code + ';L'), yes = [], todo = [...all];
  await Promise.all(Array.from({ length: 8 }, async () => { for (let r = todo.shift(); r; r = todo.shift()) if ((await L.pick(L.decode(r.pts)).catch(() => ({ sharp: false }))).sharp) yes.push(r.id); })); return yes;
}, [code, all.map(r => ({ id: r.id, pts: r.pts }))]); await b.close();
if (yes.length < 30) throw new Error('Zu wenige, wahrscheinlich keine Verbindung: ' + yes.length);
writeFileSync(new URL('src/lib/scharf.json', root), JSON.stringify(all.map(r => r.id).filter(id => yes.includes(id)))); console.log(yes.length, 'von', all.length, '| nein:', all.map(r => r.id).filter(id => !yes.includes(id)).join(' '));

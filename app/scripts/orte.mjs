// Welche Orte zeigt die Seite entlang der Strecken an? node scripts/orte.mjs [Strecken]
import { build } from 'vite'; import { readFileSync } from 'node:fs'; import { pathToFileURL } from 'node:url'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const { decode } = await import('../src/lib/geo.ts'), list = JSON.parse(readFileSync('src/lib/classics.json', 'utf8')), dir = join(tmpdir(), 'rampe-orte');
await build({ configFile: false, logLevel: 'error', build: { outDir: dir, emptyOutDir: true, lib: { entry: 'src/lib/place.worker.ts', formats: ['es'], fileName: () => 'w.mjs' } } });
const wait = new Map(); globalThis.self = { postMessage: m => wait.get(m.id)(m.spot) }; await import(pathToFileURL(join(dir, 'w.mjs')).href);
let id = 0; const ask = (key, lat, lon) => new Promise(ok => { wait.set(++id, ok); self.onmessage({ data: { id, key, lat, lon } }); });
for (const r of list.filter(r => process.argv.length < 3 || process.argv.includes(r.id))) {
  const t = decode(r.pts), L = t.d.at(-1); console.log(`== ${r.name} / ${r.place}`);
  for (const f of [0, .25, .5, .75, 1]) { const i = Math.max(0, t.d.findIndex(d => d >= L * f)), t0 = performance.now(), s = await ask(r.id, t.lat[i], t.lon[i]); console.log('  ', s ? `${s.street ?? '–'} | ${s.area ?? '–'}` : 'FEHLER', Math.round(performance.now() - t0) + ' ms'); }
}

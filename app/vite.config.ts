import react from '@vitejs/plugin-react';
import { existsSync, linkSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { gzipSync } from 'node:zlib';
import { defineConfig, loadEnv, type Plugin } from 'vite';
import { fassung as weltFassung, welt } from './scripts/welt/welt-dateien.mjs';

/** Packt die Modelle im fertigen Bau zusammen (Bausätze werden viermal kleiner). Der Webserver packt nur Text von selbst. Die Seite packt sie wieder aus: src/welt/entpacken.ts */
const modellePacken = (): Plugin => { let ziel = ''; return { name: 'modelle-packen', apply: 'build', configResolved: c => { ziel = resolve(c.root, c.build.outDir, 'models'); }, closeBundle: () => {
  if (existsSync(ziel)) for (const f of readdirSync(ziel, { recursive: true, encoding: 'utf8' })) { if (!/\.(glb|bin)$/.test(f)) continue; const p = resolve(ziel, f), roh = readFileSync(p); if (roh[0] === 0x1f && roh[1] === 0x8b) continue; const klein = gzipSync(roh, { level: 9 }); if (klein.length < roh.length * .95) writeFileSync(p, klein); } } }; };

/** Modelle und Bilder der 3D-Welt bekommen Adressen mit Prüfsumme (src/welt/adresse.ts): /fest/models/bau/alpen_c.1a2b3c4d.webp darf der Browser für immer behalten, siehe firebase.json.
 * Im Bauordner sind das zweite Namen derselben Dateien (harte Verknüpfung), scripts/bau/bilder-klein.mjs verkleinert also beide zugleich. FASSUNG hochzählen, wenn sich das Packen oder Verkleinern ändert */
const FASSUNG = '1', festeAdressen = (fern: boolean): Plugin => { let quelle = '', ziel = '', bau = false; const summen = new Map<string, string>(); return { name: 'feste-adressen',
  configResolved: c => { quelle = c.publicDir; ziel = resolve(c.root, c.build.outDir); bau = c.command === 'build'; },
  transform(_, id) { if (!bau || fern /* eigener Server: die Fassung steckt schon im Ordnernamen */ || !/[\\/]festliste\.ts$/.test(id)) return; const zeilen: string[] = [];
    for (const wurzel of ['models', 'world']) { const je = new Map<string, string[]>(); for (const e of readdirSync(resolve(quelle, wurzel), { recursive: true, withFileTypes: true })) { if (!e.isFile() || /^(quellen|klein)\.json$/.test(e.name)) continue; const p = resolve(e.parentPath, e.name), rel = p.slice(quelle.length + 1).replaceAll('\\', '/'), s = createHash('sha1').update(FASSUNG).update(readFileSync(p)).digest('base64url').slice(0, 8), o = rel.slice(0, rel.length - e.name.length); summen.set(rel, s); je.set(o, [...je.get(o) ?? [], e.name + ':' + s]); } for (const [o, l] of je) zeilen.push(o + '|' + l.sort().join(',')); }
    return { code: 'export default ' + JSON.stringify(zeilen.join('\n')), map: null }; },
  closeBundle: { order: 'post', sequential: true, handler() { if (!bau) return; for (const [rel, s] of summen) { const von = resolve(ziel, rel), nach = resolve(ziel, 'fest', rel.replace(/(\.\w+)$/, `.${s}$1`)); if (!existsSync(von) || existsSync(nach)) continue; mkdirSync(dirname(nach), { recursive: true }); linkSync(von, nach); } } },
  configurePreviewServer: s => { s.middlewares.use((q, r, weiter) => { if (/^\/(fest|assets)\//.test(q.url ?? '')) { const w = r.writeHead.bind(r) as (...a: unknown[]) => typeof r; r.writeHead = ((code: number, ...rest: unknown[]) => { const h = rest.pop(); return w(code, ...rest, code < 300 ? { ...h as object, 'Cache-Control': 'public, max-age=31536000, immutable' } : h); }) as typeof r.writeHead; } weiter(); }); } }; };

/** Liegen Modelle und Bilder auf einem eigenen Server (VITE_WELT_BASIS, siehe src/welt/weltquelle.ts), bekommt die App hier die Fassung, und scripts/bau/welt-paket.mjs legt nach dem Bau genau diesen Ordner an */
/** Ohne Angabe nimmt ein Bau die Dateien der Live-Seite (welt-live.json): Ein frischer Git-Stand hat die 3D-Dateien nicht, die App bliebe sonst ohne Welt. WELT_LOKAL=1 baut wie früher mit den Dateien aus public/.
 * Nach jedem neuen Paket auf dem Server die Fassung in welt-live.json nachtragen */
const weltFern = (mode: string, bau: boolean): { fern: boolean; plugin: Plugin | false } => {
  const env = loadEnv(mode, process.cwd(), 'VITE_').VITE_WELT_BASIS, zettel = resolve(process.cwd(), 'welt-live.json'), live = !env && bau && process.env.WELT_LOKAL !== '1' && existsSync(zettel) ? JSON.parse(readFileSync(zettel, 'utf8')) as { basis: string; fassung: string } : null;
  if (!env && !live) return { fern: false, plugin: false };
  if (live) process.env.VITE_WELT_BASIS = live.basis;
  const fest = live?.fassung || process.env.WELT_FASSUNG_FEST /* App neu bauen, ohne die Dateien auf dem Server zu ändern */, { dateien } = fest ? { dateien: [] as string[] } : welt(process.cwd()), f = fest || weltFassung(process.cwd(), dateien, FASSUNG); process.env.VITE_WELT_FASSUNG = f;
  let ziel = ''; return { fern: true, plugin: { name: 'welt-fern', apply: 'build', configResolved: c => { ziel = resolve(c.root, c.build.outDir); }, closeBundle: () => { writeFileSync(resolve(ziel, 'welt-fassung.json'), JSON.stringify(fest ? { fassung: f, fest: true } : { fassung: f, dateien })); } } };
};

export default defineConfig(({ mode, command }) => { const w = weltFern(mode, command === 'build'); return { plugins: [react(), modellePacken(), festeAdressen(w.fern), w.plugin], worker: { format: 'es' }, build: { target: 'es2022', chunkSizeWarningLimit: 1200, rollupOptions: { output: { manualChunks: id => /classics\.json/.test(id) ? 'strecken' : /node_modules.(@firebase|firebase)/.test(id) ? 'firebase' : undefined } } } }; });

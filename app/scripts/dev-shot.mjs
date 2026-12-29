// Bild aus der Werkstatt oder von einer anderen Entwicklungsseite: node scripts/dev-shot.mjs <Adresse> <Bild.png> [Breite] [Höhe] [Wartezeit in ms]
// Wartet auf window.__ready, meldet Fehler der Seite und endet mit Code 1, wenn es welche gab
import { chromium } from 'playwright-core';
import { bildplatz } from './schlange.mjs';
const [url, out, w = '1600', h = '900', wait = '600'] = process.argv.slice(2); if (!url || !out) { console.error('Aufruf: node scripts/dev-shot.mjs <Adresse> <Bild.png> [Breite] [Höhe] [Wartezeit in ms]'); process.exit(2); }
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: +w, height: +h } }), errs = [];
p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); }); p.on('response', r => { if (r.status() >= 400 && !/favicon/.test(r.url())) errs.push(r.status() + ' ' + r.url()); }); p.on('pageerror', e => errs.push(String(e)));
try { await p.goto(url, { waitUntil: 'load', timeout: 30000 }); await p.waitForFunction(() => window.__ready || window.__error, null, { timeout: 45000 }); await p.waitForTimeout(+wait); await p.screenshot({ path: out }); const info = await p.evaluate(() => ({ err: window.__error, text: document.getElementById('info')?.textContent })); if (info.err) errs.push(info.err); console.log(errs.length ? 'FEHLER' : 'ok', out, info.text ?? ''); }
catch (e) { errs.push(String(e)); console.log('FEHLER', out); }
for (const e of errs.slice(0, 8)) console.log('  ', e.slice(0, 300)); await b.close(); process.exit(errs.length ? 1 : 0);

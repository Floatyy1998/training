// Bilder aus den Werkstätten für Figuren und Leben, alle in einem Browser. Aufruf: node scripts/welt/leben-bilder.mjs <Ordner> <Name=Adresse> [<Name=Adresse> …], Adresse ohne Rechner, z. B. a=/dev/figur.html?sport=run
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs';
const [out, ...l] = process.argv.slice(2); await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
try { for (const e of l) { const i = e.indexOf('='), name = e.slice(0, i), p = await b.newPage({ viewport: { width: 1600, height: 900 } }), err = []; p.on('pageerror', q => err.push(q.message)); p.on('console', m => { if (m.type() === 'error') err.push(m.text()); }); await p.routeWebSocket(/localhost:41\d\d/, () => {});
  try { await p.goto('http://localhost:4190' + e.slice(i + 1)); await p.waitForFunction(() => window.__ready || window.__error, null, { timeout: 90000 }); const s = await p.evaluate(() => window.__error ?? document.getElementById('info')?.textContent ?? ''); await p.screenshot({ path: `${out}/${name}.png` }); console.log(name, s.slice(0, 400), err.slice(0, 3).join(' | ')); } catch (q) { console.log(name, 'FEHLER', q.message.slice(0, 200), err.slice(0, 3).join(' | ')); } await p.close(); } } finally { await b.close(); }
process.exit(0);

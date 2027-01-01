// Misst die Kamera an einzelnen Stellen: node scripts/welt/kam-mess.mjs <Ordner> <Adresse> <strecke:prozent,…> [Stufe]
// Nennt je Stelle: Enge, Abstand Kamera–Figur, Kamera über Figur, Boden unter der Kamera und unter der Figur (je gegen die Figur), Haus an Figur/Kamera, Steigung, Blickziel über Figur, Ansicht, Neigung. Nur Entwicklungsserver
import { chromium } from 'playwright-core'; import { mkdirSync, readFileSync } from 'node:fs'; import { bildplatz } from '../schlange.mjs';
const [out, url = 'http://localhost:4190', orte, stufe = '0'] = process.argv.slice(2); mkdirSync(out, { recursive: true }); const alle = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8'));
await bildplatz(3600000); const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const c = await b.newContext({ viewport: { width: 1280, height: 720 } }); await c.routeWebSocket(/localhost:41\d\d/, () => {}); await c.route(/googleapis\.com|firebaseio\.com|firebaseapp\.com|mapillary|google\.com/, r => r.abort()); await c.addInitScript(v => { try { localStorage.setItem('welt.grafik', v); } catch { /* gesperrt */ } }, stufe);
  const p = await c.newPage(); p.setDefaultTimeout(60000);
  for (const ort of orte.split(',')) { const [strecke, pct] = ort.split(':'), r = alle.find(q => q.id === strecke || q.id === 'c.' + strecke), m = Math.round(r.len * pct / 100); try {
    await p.goto(`${url}/fahren?strecke=c.${strecke}`, { waitUntil: 'load' }); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: 'Welt' }).click(); await p.locator('.world[data-ready]').waitFor({ timeout: 150000 }); const box = p.locator('.world .mapbox');
    await box.evaluate((e, m) => { e.dataset.at = String(m); e.dataset.kammess = '1'; e.dataset.zaehle = '1'; }, m); await p.waitForTimeout(4000); await p.waitForFunction(() => { const e = document.querySelector('.world .mapbox'); return e && !e.dataset.wartet && !e.dataset.einfach; }, null, { timeout: 90000 }).catch(() => {}); await p.waitForTimeout(3000);
    const d = await box.evaluate(e => ({ k: e.dataset.kamlage, h: e.dataset.kamhaus, z: e.dataset.schichtzahl, t: e.dataset.tris ?? e.dataset.dreiecke, n: e.dataset.neigung, v: e.dataset.view })); await p.screenshot({ path: `${out}/${strecke}-${pct}.jpg`, type: 'jpeg', quality: 70 });
    console.log(`${strecke}-${pct} (m ${m}): Enge/Abstand/KamHoch/BodenKam/BodenFigur/HausF/HausK/Steig/ZielHoch/Ansicht = ${d.k} | Neigung ${d.n} | Haus frei/Höhen: ${d.h}${process.env.SCHICHT ? " | Dreiecke " + d.t + " | Schichten: " + d.z : ""}`);
  } catch (e) { console.log('FALSCH', ort, String(e).slice(0, 200)); } }
} finally { await Promise.race([b.close(), new Promise(r => setTimeout(r, 8000))]); }

// Passt jede Strecke ganz ins Kartenbild, auch im Gebirge? node scripts/checks/karten-check.mjs <Bilderordner> [Adresse] [Strecken, mit Komma]
import { chromium } from 'playwright-core'; import { readFileSync } from 'node:fs'; import { bildplatz } from '../schlange.mjs';
const [out, url = 'http://localhost:4190', wahl = 'fluehli,stelvio,machupicchu,ritten'] = process.argv.slice(2), alle = JSON.parse(readFileSync('src/lib/classics.json', 'utf8'));
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }); let schlecht = 0;
await Promise.all([[1200, 1000], [390, 844]].flatMap(([w, h]) => wahl.split(',').map(async id => { try {
  if (!alle.find(r => r.id === id)) throw new Error('Strecke unbekannt'); const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto(`${url}/strecken/c.${id}`, { waitUntil: 'load', timeout: 40000 }); await p.waitForSelector('.maplibregl-canvas', { timeout: 30000 }); await p.waitForTimeout(14000);
  await p.locator('.maplibregl-map').first().screenshot({ path: `${out}/karte-${id}-${w}.png` }); console.log('Bild', id, w); await p.close(); } catch (e) { console.log('FALSCH', id, w, String(e).slice(0, 160)); schlecht++; } }))); await b.close(); console.log('ENDE', schlecht ? schlecht + ' Fehler' : 'ohne Fehler'); process.exit(schlecht ? 1 : 0);

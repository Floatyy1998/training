// Bleibt die Neigung dran? node scripts/checks/neigung-fest-check.mjs [Adresse]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { tafel } from '../leiste.mjs';
import { mock } from '../mock.mjs';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const gpx = Buffer.from(`<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><name>Steil</name><trkseg>${Array.from({ length: 101 }, (_, i) => `<trkpt lat="${(47 + i * 10 / 111195).toFixed(6)}" lon="11"><ele>${(500 + i * 1.6).toFixed(1)}</ele></trkpt>`).join('')}</trkseg></trk></gpx>`);
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const inc = p => p.evaluate(() => window.__belt.inc), reach = (p, x, ms = 20000) => p.waitForFunction(x => Math.abs(window.__belt.inc - x) < .1, x, { timeout: ms }).then(() => true, () => false);
const open = async kind => { const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(kind + ' Seitenfehler', false, e.message));
  await p.goto(url + '/strecken'); await p.locator('input[type=file]').setInputFiles({ name: 's.gpx', mimeType: 'application/gpx+xml', buffer: gpx }); await p.locator('.drop').getByRole('button', { name: 'Laufen' }).click(); await p.getByRole('button', { name: 'Gleich fahren' }).click(); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/BAND-TEST/).waitFor(); await p.getByRole('button', { name: 'Loslaufen', exact: true }).click(); await tafel(p).waitFor(); return p; };
await Promise.all([
  (async () => { const p = await open('run'); ok('16 % Strecke: Band geht auf 12', await reach(p, 12), await inc(p) + ' %'); await p.getByRole('button', { name: 'Pause' }).click(); await p.waitForFunction(() => window.__belt.v < .05); await p.evaluate(() => { window.__belt.inc = 0; }); await p.getByRole('button', { name: 'Weiter' }).click(); ok('Nach einer Pause wieder auf 12', await reach(p, 12), await inc(p) + ' %'); })(),
  (async () => { const p = await open('run'); await reach(p, 12); await p.waitForTimeout(3000); await p.evaluate(() => { window.__belt.inc = 6; }); await p.waitForTimeout(14000); ok('Am Gerät verstellt: bleibt so', await inc(p) === 6, await inc(p) + ' %'); })(),
  (async () => { const p = await open('run-traege'); ok('Band fährt die Neigung anfangs nicht: noch einmal schicken', await reach(p, 12, 40000), await inc(p) + ' %'); })(),
  (async () => { const p = await open('run-15'); ok('Band meldet 15 %, nimmt aber nur 12 an', await reach(p, 12, 30000), await inc(p) + ' %'); })(),
  (async () => { const p = await open('run-15-still'); ok('Band meldet 15 %, überhört alles über 12', await reach(p, 12, 45000), await inc(p) + ' %'); })(),
].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

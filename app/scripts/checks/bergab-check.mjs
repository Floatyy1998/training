// Nach dem Berg muss das Band wieder auf das eingestellte Tempo: node scripts/checks/bergab-check.mjs [Adresse] [Fall]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { wert } from '../leiste.mjs'; import { mock } from '../mock.mjs';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome' });
// 18 m flach, 32 m mit 15 %, danach flach
const pts = Array.from({ length: 151 }, (_, i) => [47 + i * 4 / 111195, 11, 500 + Math.max(0, Math.min(32, i * 4 - 18)) * .15]), gpx = Buffer.from(`<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><name>Hügel</name><trkseg>${pts.map(p => `<trkpt lat="${p[0].toFixed(6)}" lon="${p[1]}"><ele>${p[2].toFixed(2)}</ele></trkpt>`).join('')}</trkseg></trk></gpx>`);
const v = p => p.evaluate(() => +window.__belt.v.toFixed(1)), grade = async p => +(await wert(p, 'Steigung').innerText()).replace(/[^\d,−-]/g, '').replace(',', '.').replace('−', '-');
async function ride(name, kind, onHill, slower = false) {
  const c = await b.newContext({ viewport: { width: 390, height: 844 } }); await c.addInitScript(mock, kind); await c.addInitScript(() => { localStorage.settings ??= JSON.stringify({ pace: 10, ease: 4 }); }); const p = await c.newPage(); p.setDefaultTimeout(20000); p.on('pageerror', e => ok('Seitenfehler', false, e.message));
  await p.goto(url + '/strecken'); await p.locator('input[type=file]').setInputFiles({ name: 'x.gpx', mimeType: 'application/gpx+xml', buffer: gpx }); await p.locator('.drop').getByRole('button', { name: 'Laufen' }).click(); await p.getByRole('button', { name: 'Gleich fahren' }).click();
  await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); await p.getByRole('button', { name: 'Loslaufen' }).click();
  await p.waitForFunction(() => window.__belt.inc >= 7, null, { timeout: 40000 }); await p.evaluate(() => { window.__belt.hill = true; }); await onHill?.(p);
  if (slower) { await p.waitForTimeout(16000); const n = await v(p), base = (await p.locator('.manual').first().innerText()).match(/([\d,]+) km\/h/)?.[1]; ok(name, n > 2.7 && n < 3.1 && base === '3,0', `${n} km/h, eingestellt ${base}`); return c.close(); }
  await p.waitForFunction(() => window.__belt.inc <= 1 && window.__belt.since, null, { timeout: 60000 }); const low = await v(p), t = Date.now(), up = await p.waitForFunction(w => window.__belt.v >= w, Math.min(9.8, low + 1.1), { timeout: 32000 }).then(() => true, () => false);
  const base = (await p.locator('.manual').first().innerText()).match(/([\d,]+) km\/h/)?.[1]; ok(name, up && base === '10,0', `am Berg ${low}, danach ${await v(p)} km/h nach ${Math.round((Date.now() - t) / 1000)} s, eingestellt ${base}, Steigung ${await grade(p)} %`); await c.close();
}
const cases = { normal: () => ride('Normaler Hügel: wieder schneller', 'run'), taub: () => ride('Band überhört einen Tempobefehl: trotzdem wieder schneller', 'run-taub'), abriss: () => ride('Verbindung am Berg kurz weg: trotzdem wieder schneller', 'run', p => p.evaluate(() => window.__drop())),
  schneller: () => ride('Am Gerät schneller gedrückt: im Flachen wieder das alte Tempo', 'run', async p => { await p.waitForTimeout(3000); await p.evaluate(() => window.__hand(8)); }), langsamer: () => ride('Am Gerät langsamer gedrückt: bleibt langsam', 'run', async p => { await p.waitForTimeout(3000); await p.evaluate(() => window.__hand(3)); }, true) };
await Promise.all((process.argv[3]?.split(',') ?? Object.keys(cases)).map(k => cases[k]().catch(e => ok(k, false, e.message.slice(0, 250))))); await b.close(); process.exit(bad ? 1 : 0);

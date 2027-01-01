// Kalorien auf Strecken, die steiler sind als das Laufband: node scripts/checks/neigung-check.mjs [Adresse]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { tafel, wert } from '../leiste.mjs';
import { mock } from '../mock.mjs';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const gpx = Buffer.from(`<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><name>Steil</name><trkseg>${Array.from({ length: 101 }, (_, i) => `<trkpt lat="${(47 + i * 10 / 111195).toFixed(6)}" lon="11"><ele>${(500 + i * 2.5).toFixed(1)}</ele></trkpt>`).join('')}</trkseg></trk></gpx>`);
const rate = (g, v) => ((.1 + 1.8 * g / 100) * v * 1000 / 60 + 3.5) * 100 / 200 * 60;
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const go = async (n, kind, maxInc, want) => {
  const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); await c.addInitScript(mock, kind); await c.addInitScript(m => { if (!localStorage.settings) localStorage.settings = JSON.stringify({ weight: 100, ...(m === null ? {} : { maxInc: m }), ease: 0, pace: 5 }); }, maxInc);
  const p = await c.newPage(); p.setDefaultTimeout(20000); p.on('pageerror', e => ok(n + ' Seitenfehler', false, e.message));
  await p.goto(url + '/strecken'); await p.locator('input[type=file]').setInputFiles({ name: 's.gpx', mimeType: 'application/gpx+xml', buffer: gpx }); await p.locator('.drop').getByRole('button', { name: 'Laufen' }).click(); await p.getByRole('button', { name: 'Gleich fahren' }).click();
  await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); await p.getByRole('button', { name: 'Loslaufen', exact: true }).click(); await tafel(p).waitFor(); if (kind === 'run-platt') await p.evaluate(() => window.__hand(5));
  const read = async () => ({ k: +(await wert(p, 'kcal').innerText()).replace(/\./g, ''), v: +(await p.locator(':is(.whud, .wfest) .wmain strong:visible, .lead strong:visible').innerText()).replace(',', '.') });
  await p.locator(':is(.whud, .wfest) .wmain strong:visible, .lead strong:visible').filter({ hasText: /^5,0$/ }).waitFor(); let a = await read(), k = a.k; while (k === a.k) { await p.waitForTimeout(100); k = (await read()).k; } const t = Date.now(); await p.waitForTimeout(24000); let e = await read(), k2 = e.k; while (k2 === e.k) { await p.waitForTimeout(100); k2 = (await read()).k; } const got = (k2 - k) / (Date.now() - t) * 3.6e6, soll = rate(want, 5);
  ok(n, Math.abs(got - soll) / soll < .06, `${got.toFixed(0)} kcal pro Stunde, erwartet ${soll.toFixed(0)} bei ${want} %`); const hint = await p.getByText(/Dein Band schafft höchstens/).count(); ok(n + ': Hinweis', !!hint === want > 0, hint ? await p.getByText(/Dein Band schafft/).innerText() : 'keiner'); await c.close();
};
// Bergauf langsamer, Stufe Leicht: 25 % Strecke zählt nur so weit, wie das Band kann
const slow = async (n, kind, maxInc, want) => {
  const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); await c.addInitScript(mock, kind); await c.addInitScript(m => { localStorage.settings = JSON.stringify({ ease: 2, pace: 5, maxInc: m }); }, maxInc);
  const p = await c.newPage(); p.setDefaultTimeout(20000); p.on('pageerror', e => ok(n + ' Seitenfehler', false, e.message));
  await p.goto(url + '/strecken'); await p.locator('input[type=file]').setInputFiles({ name: 's.gpx', mimeType: 'application/gpx+xml', buffer: gpx }); await p.locator('.drop').getByRole('button', { name: 'Laufen' }).click(); await p.getByRole('button', { name: 'Gleich fahren' }).click();
  await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); console.log('      ', n, '|', await p.locator('.field', { hasText: 'Bergauf langsamer' }).locator('small').innerText()); await p.getByRole('button', { name: 'Loslaufen', exact: true }).click(); await tafel(p).waitFor();
  const big = p.locator(':is(.whud, .wfest) .wmain strong:visible, .lead strong:visible'), v = () => big.innerText(); await big.filter({ hasText: new RegExp('^' + want + '$') }).waitFor({ timeout: 40000 }); const seen = new Set(); for (let i = 0; i < 16; i++) { await p.waitForTimeout(500); seen.add(await v()); } ok(n, [...seen].every(x => Math.abs(+x.replace(',', '.') - +want.replace(',', '.')) < .11), `bleibt bei ${[...seen].join(' ')} km/h`); await c.close();
};
await Promise.all([slow('Leicht, Band meldet 12 %', 'run', 20, '3,8'), slow('Leicht, feste Neigung, eingestellt 12 %', 'run-fest', 12, '3,8'), slow('Leicht, Band bleibt flach', 'run-fest', 0, '5,0'), go('Ohne Meldung, Voreinstellung', 'run-platt', null, 12), go('Ohne Meldung, bleibt flach', 'run-platt', 0, 0)].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

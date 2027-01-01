// Geschätzte Ankunft: node scripts/checks/ziel-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const go = async (kind, route, km, w, h) => {
  const c = await b.newContext({ viewport: { width: w, height: h } }); await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(kind + ' Seitenfehler', false, e.message));
  await p.goto(url + '/fahren?strecke=' + route); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/^(KICKR TEST|BAND-TEST|MRK-TEST)$/).waitFor(); await p.getByRole('button', { name: kind === 'run' ? 'Loslaufen' : 'Losfahren', exact: true }).click();
  const f = p.locator('.bottom .fig', { hasText: 'Fertig ca.' }), left = async () => { const t = (await f.innerText()).replace(/\s+/g, ' '), m = t.match(/(\d\d):(\d\d) Uhr, noch (?:(\d+) Std\. )?(?:(\d+) Min\.)?/); if (!m) throw new Error('Unlesbar: ' + t); const n = new Date(), at = new Date(n); at.setHours(+m[1], +m[2], 0, 0); let d = (at - n) / 60000; if (d < -720) d += 1440; return { t, clock: d, rest: +(m[3] ?? 0) * 60 + +(m[4] ?? 0) }; };
  await f.waitFor({ timeout: 25000 }); await p.waitForTimeout(12000); const x = await left(); ok(kind + ' Uhrzeit und Restzeit passen zusammen', Math.abs(x.clock - x.rest) <= 1.6, x.t);
  const v = km / (x.rest / 60); ok(kind + ' Schätzung ist glaubhaft', kind === 'run' ? v > 1.6 && v < 3.1 : v > 13 && v < 26, `im Schnitt ${v.toFixed(1)} km/h`);
  ok(kind + ' Passt in die Breite', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('.bottom .fig')].every(e => e.getBoundingClientRect().right <= innerWidth))); await f.scrollIntoViewIfNeeded(); await p.screenshot({ path: `${out}/ziel-${kind}.png` });
  await p.getByRole('button', { name: 'Pause' }).click(); await p.waitForTimeout(6000); const y = await left(); ok(kind + ' In der Pause bleibt die Restzeit stehen', Math.abs(y.rest - x.rest) <= 1, y.t); await c.close();
};
await Promise.all([go('run', 'c.bastei', 1.19, 390, 844), go('bike', 'c.alpe-dhuez', 14.6, 1440, 900)].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

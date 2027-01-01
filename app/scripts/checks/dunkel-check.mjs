// Abdunkeln statt Sperren: node scripts/checks/dunkel-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const go = async (kind, w, h) => {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true }); await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(kind + ' Seitenfehler', false, e.message));
  await p.goto(url + '/fahren?strecke=' + (kind === 'run' ? 'c.bastei' : 'c.alpe-dhuez')); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/^(KICKR TEST|BAND-TEST|MRK-TEST)$/).waitFor(); await p.getByRole('button', { name: kind === 'run' ? 'Loslaufen' : 'Losfahren', exact: true }).click(); await p.locator('.map canvas').waitFor(); await p.waitForTimeout(6000);
  const pause = await p.getByRole('button', { name: 'Pause' }).boundingBox(), acts = await p.locator('.acts').evaluate(e => e.scrollWidth <= e.clientWidth && [...e.children].every(c => c.scrollWidth <= c.clientWidth + 1)); ok(kind + ' Knöpfe passen nebeneinander', acts); await p.screenshot({ path: `${out}/dunkel-${kind}-vorher.png` });
  await p.getByRole('button', { name: 'Abdunkeln' }).tap(); await p.locator('.dark').waitFor(); ok(kind + ' Karte ruht', await p.locator('.map canvas').count() === 0); await p.screenshot({ path: `${out}/dunkel-${kind}.png` });
  const read = () => p.locator('.darknums p').first().innerText(), a = await read(); for (const [x, y] of [[pause.x + 20, pause.y + 20], [w / 2, h / 2], [30, 30]]) await p.touchscreen.tap(x, y);
  await p.waitForTimeout(6500); ok(kind + ' Berührungen tun nichts, Training läuft weiter', await p.locator('.dark').isVisible() && await read() !== a && !(await p.locator('.darknums').innerText()).includes('Pause'), a + ' -> ' + await read()); await p.waitForTimeout(700); await p.screenshot({ path: `${out}/dunkel-${kind}-ruhe.png` });
  const btn = await p.locator('.darkfoot button').boundingBox(), hold = async ms => { await p.mouse.move(btn.x + 40, btn.y + 30); await p.mouse.down(); await p.waitForTimeout(ms); await p.mouse.up(); await p.waitForTimeout(200); };
  await hold(500); ok(kind + ' Kurz drücken entsperrt nicht', await p.locator('.dark').count() === 1);
  await p.evaluate(() => window.__drop()); await p.locator('.dark .bad').waitFor(); ok(kind + ' Abriss wird gemeldet', true); await p.locator('.dark .bad').waitFor({ state: 'hidden' }); ok(kind + ' Verbindet im Dunkeln neu', true);
  await hold(1500); ok(kind + ' Lang halten entsperrt', await p.locator('.dark').count() === 0); await p.locator('.map canvas').waitFor(); await p.getByRole('button', { name: 'Pause' }).tap(); await p.getByRole('button', { name: 'Weiter' }).waitFor(); ok(kind + ' Danach normal bedienbar', true); await c.close();
};
await Promise.all([go('run', 390, 844), go('bike', 360, 640)].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

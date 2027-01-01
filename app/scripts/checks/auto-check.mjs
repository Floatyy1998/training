// Neigung fährt von selbst mit und lässt sich dauerhaft abschalten: node scripts/checks/auto-check.mjs [Adresse]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { tafel } from '../leiste.mjs';
import { mock } from '../mock.mjs';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const page = async kind => { const c = await b.newContext({ viewport: { width: 1200, height: 800 } }); await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(kind + ' Seitenfehler', false, e.message)); return p; };
const connect = async p => { await p.goto(url + '/fahren?strecke=c.bastei'); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); return p.getByLabel(/Neigung automatisch/); };
const start = async p => { await p.getByRole('button', { name: 'Loslaufen', exact: true }).click(); await tafel(p).waitFor(); await p.waitForTimeout(13000); return p.evaluate(() => ({ cmd: window.__sent.filter(x => x[0] === 3).map(x => (x[1] | x[2] << 8) / 10), hint: !!document.querySelector('.todo') })); };
await Promise.all([
  (async () => { const p = await page('run'), box = await connect(p); ok('Haken ist von Anfang an gesetzt', await box.isChecked()); const r = await start(p); ok('Band bekommt die Neigung der Strecke', r.cmd.length > 0 && r.cmd.every(x => x >= 0 && x <= 12) && !r.hint, JSON.stringify(r.cmd)); })(),
  (async () => { const p = await page('run'), box = await connect(p); await box.uncheck(); const again = await connect(p); ok('Abschalten bleibt nach dem Neuladen', !(await again.isChecked())); const r = await start(p); ok('Abgeschaltet: Band wird nicht verstellt, Hinweis erscheint', r.cmd.length === 0 && r.hint, JSON.stringify(r)); })(),
  (async () => { const p = await page('run-ohne'), box = await connect(p); ok('Band ohne Steuerung: Haken aus und gesperrt', !(await box.isChecked()) && await box.isDisabled()); const r = await start(p); ok('Band ohne Steuerung: Hinweis zum Selbststellen', r.cmd.length === 0 && r.hint); })(),
].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

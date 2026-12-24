// Bildschirmfotos der öffentlichen Seiten: node scripts/shots.mjs <Zielordner> [Adresse]
import { chromium } from 'playwright-core';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179';
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const job = async (name, path, size, act) => {
  const c = await b.newContext({ viewport: size }), p = await c.newPage(), errs = [];
  p.on('console', m => m.type() === 'error' && errs.push(m.text().slice(0, 200))); p.on('pageerror', e => errs.push('PAGE ' + e.message.slice(0, 300)));
  try { await p.goto(url + path); await p.waitForTimeout(1800); if (act) await act(p); await p.screenshot({ path: `${out}/${name}.png` });
    const over = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); console.log(name, over > 0 ? `ÜBERLAUF ${over}px` : 'ok', errs.join(' | ')); } catch (e) { console.log(name, 'FEHLER', e.message.slice(0, 300), errs.join(' | ')); }
  await c.close();
};
const D = { width: 1440, height: 900 }, M = { width: 390, height: 844 };
const demo = async p => { await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.waitForTimeout(11000); };
await Promise.all([job('landing', '/', D), job('landing-m', '/', M), job('strecken', '/strecken', D), job('strecke', '/strecken/c.stelvio', D, p => p.waitForTimeout(6000)), job('editor', '/trainings', D), job('editor-m', '/trainings', M)]);
await Promise.all([job('setup', '/fahren?strecke=c.alpe-dhuez', D), job('cockpit', '/fahren?strecke=c.alpe-dhuez', D, demo), job('cockpit-m', '/fahren?strecke=c.alpe-dhuez', M, demo), job('erg', '/fahren?training=start0', D, demo), job('lauf', '/fahren?strecke=c.centralpark', D, demo)]);
await b.close();

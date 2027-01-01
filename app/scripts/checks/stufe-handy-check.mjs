// Handys und Tablets: gespeicherte Wahl „Hoch" öffnet auf „Mittel", die Auswahl bietet weder „Hoch" noch „Ultra". Gegenprobe am Computer.
//   node scripts/checks/stufe-handy-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs';
const [dir = '.', url = 'http://localhost:4190'] = process.argv.slice(2);
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.0 Mobile/15E148 Safari/604.1';
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] }); let bad = 0;
const say = (ok, t) => { console.log((ok ? 'ok     ' : 'FALSCH ') + t); if (!ok) bad++; };
try {
  for (const [name, opt, soll, wert] of [['handy', { viewport: { width: 440, height: 956 }, userAgent: IPHONE, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }, 'Automatisch|Sparsam|Mittel', '1'], ['computer', { viewport: { width: 1366, height: 768 } }, 'Automatisch|Sparsam|Mittel|Hoch|Ultra', '2']]) {
    const c = await b.newContext(opt); await c.routeWebSocket(/localhost:41\d\d/, () => { }); await c.addInitScript(() => { try { localStorage.setItem('welt.grafik', '2'); } catch { /* gesperrt */ } });
    const p = await c.newPage(), errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
    await p.goto(`${url}/fahren?strecke=c.alster`); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: 'Welt' }).click();
    const sel = p.locator('label.wgfx', { hasText: 'Grafik' }).locator('select'); await sel.waitFor({ timeout: 60000 });
    const namen = (await sel.locator('option').allTextContents()).map(t => t.replace(/ \(.*/, '')).join('|'), ist = await sel.inputValue();
    say(namen === soll, `${name}: Auswahl bietet ${namen}`); say(ist === wert, `${name}: gespeicherte Wahl „Hoch" öffnet als ${['Sparsam', 'Mittel', 'Hoch', 'Ultra'][+ist] ?? ist}`);
    await p.waitForFunction(() => document.querySelector('.world')?.dataset.ready === '1' || !!document.querySelector('.world canvas'), null, { timeout: 90000 }).catch(() => { }); await p.waitForTimeout(12000);
    await p.screenshot({ path: `${dir}/stufe-${name}.png` }); say(!errs.length, `${name}: ${errs.length ? errs.join(' | ') : 'keine Fehler'}`); await c.close();
  }
} finally { await b.close(); }
process.exit(bad ? 1 : 0);

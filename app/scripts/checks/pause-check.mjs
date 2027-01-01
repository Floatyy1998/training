// Die Zeit läuft nur beim Treten, auch in einem Training mit Plan, und der Pulsgurt zeigt seinen Messwert: node scripts/checks/pause-check.mjs [Adresse]
import { chromium } from 'playwright-core'; import { mock } from '../mock.mjs';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome' });
// Pulsgurt, dessen Wert aus window.__hr kommt. Mit window.__still = true schickt er nichts mehr
const strap = () => { window.__hr = 100; const old = navigator.bluetooth.requestDevice, c = new EventTarget(); c.startNotifications = async () => { setInterval(() => { if (window.__still) return; c.value = new DataView(Uint8Array.from([0, window.__hr]).buffer); c.dispatchEvent(new Event('characteristicvaluechanged')); }, 300); return c; }; const d = new EventTarget(); d.name = 'GURT-TEST'; d.gatt = { connected: false, async connect() { this.connected = true; return this; }, disconnect() { this.connected = false; }, getPrimaryService: async () => ({ getCharacteristic: async () => c }) }; navigator.bluetooth.requestDevice = async o => JSON.stringify(o).toLowerCase().includes('180d') && !JSON.stringify(o).includes('1826') ? d : old(o); };
const c = await b.newContext({ viewport: { width: 1440, height: 900 } }); await c.clock.install(); await c.addInitScript(mock, 'bike'); await c.addInitScript(strap);
const p = await c.newPage(); p.setDefaultTimeout(12000); p.on('pageerror', e => ok('Seitenfehler', false, e.message));
const run = async s => { for (; s > 0; s -= 5) await p.clock.runFor(Math.min(5, s) * 1000); };
const btn = name => p.getByRole('button', { name, exact: true }), bike = x => p.evaluate(x => Object.assign(window.__bike, x), x);
const step = async () => (await p.locator('.step').innerText()).replace(/\s+/g, ' '), beat = () => p.locator('.device', { hasText: 'Pulsgurt' }).locator('.beat').innerText().then(t => t.replace(/\s+/g, ' ').trim());
await p.goto(url + '/datenschutz'); await p.evaluate(() => localStorage.setItem('settings', JSON.stringify({ hrMax: 190, ftp: 200 })));
await p.goto(url + '/trainings'); await p.getByRole('link', { name: /^Zonentraining/ }).click(); await p.getByRole('button', { name: /^Zone 2/ }).click(); await btn('Training fahren').click(); await p.locator('.chosen h3', { hasText: 'Zonentraining Zone 2' }).waitFor();
await btn('Verbinden').first().click(); await run(4); await p.getByText('KICKR TEST').waitFor();
const row = p.locator('.device', { hasText: 'Pulsgurt' }); ok('Vor dem Verbinden keine Pulsanzeige', await row.locator('.beat').count() === 0);
await row.getByRole('button', { name: 'Verbinden', exact: true }).click(); await p.getByText('GURT-TEST').waitFor(); await run(2);
ok('Pulsgurt zeigt gleich den gemessenen Wert', /^100 Schläge\/min$/.test(await beat()), await beat());
await p.evaluate(() => { window.__hr = 143; }); await run(2); ok('Wert folgt dem Puls', /^143 /.test(await beat()), await beat());
await p.evaluate(() => { window.__still = true; }); /* Der letzte Wert gilt 15 s weiter, siehe HR_FRESH */ await run(18); ok('Ohne Signal steht es da', /Kein Signal/.test(await beat()), await beat());
await p.evaluate(() => { window.__still = false; }); await run(2); ok('Mit Signal wieder der Wert', /^143 /.test(await beat()), await beat());
await p.screenshot({ path: process.env.TEMP + '/pulsgurt-anzeige.png' });
// Training mit Plan: tritt man nicht, steht die Zeit
await btn('Losfahren').click(); await bike({ cad: 90, w: 150, v: 25 }); await run(8);
const t0 = await step(); await run(10); const t1 = await step(); ok('Beim Treten läuft der Abschnitt', t0 !== t1, t0 + ' → ' + t1);
await bike({ cad: 0, w: 0, v: 0 }); await run(6); const s0 = await step(); await run(30); const s1 = await step();
ok('Ohne Treten steht die Zeit, auch im Plan', s0 === s1, s0 + ' → ' + s1); ok('Hinweis zum Weitertreten', await p.getByText('Tritt los, dann läuft die Zeit.').count() > 0);
await bike({ cad: 90, w: 150, v: 25 }); await run(2); ok('Treten setzt es von allein fort', await p.getByText('Tritt los, dann läuft die Zeit.').count() === 0); const r0 = await step(); await run(10); ok('Und die Zeit läuft wieder', r0 !== await step());
await b.close(); console.log(bad ? bad + ' Fehler' : 'alles gut'); process.exit(bad ? 1 : 0);

// Pulsgurt und Uhr verbinden: node scripts/puls-check.mjs [Adresse]
import { chromium } from 'playwright-core';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; }, b = await chromium.launch({ channel: 'chrome' });
const page = async sends => { const p = await b.newPage(); p.setDefaultTimeout(9000); await p.addInitScript(sends => {
  const c = new EventTarget(); c.startNotifications = async () => { setInterval(() => { c.value = new DataView(Uint8Array.from([0, 128]).buffer); c.dispatchEvent(new Event('characteristicvaluechanged')); }, 300); return c; };
  const d = new EventTarget(); d.name = 'Apple Watch'; d.gatt = { connected: false, async connect() { this.connected = true; return this; }, disconnect() { this.connected = false; }, async getPrimaryService() { if (!sends) throw new DOMException('kein Dienst', 'NotFoundError'); return { getCharacteristic: async () => c }; } };
  Object.defineProperty(navigator, 'bluetooth', { value: { requestDevice: async o => { window.__asked = o; if (!o.acceptAllDevices) throw new DOMException('User cancelled', 'NotFoundError'); return d; } }, configurable: true });
}, sends); await p.goto(url + '/fahren'); return p; };
const row = p => p.locator('.device').filter({ hasText: 'Pulsgurt' });
await Promise.all([true, false].map(async sends => { const p = await page(sends), r = row(p); await r.getByRole('button', { name: 'Verbinden', exact: true }).click(); if (sends) ok('Kurze Liste zeigt nur Pulsgeräte', await p.evaluate(() => !!window.__asked.filters)); await r.getByRole('button', { name: /Alle Geräte zeigen/ }).click();
  if (sends) { await r.getByText('Apple Watch', { exact: true }).waitFor(); ok('Watch aus der ganzen Liste verbindet', await p.evaluate(() => window.__asked.optionalServices[0].startsWith('0000180d'))); } else { await r.getByRole('alert').filter({ hasText: 'sendet keinen Puls' }).waitFor({ timeout: 4000 }); ok('Klare Meldung ohne Puls-App', true); } })).catch(e => ok('Ablauf', false, e.message.slice(0, 300)));
await b.close(); process.exit(bad ? 1 : 0);

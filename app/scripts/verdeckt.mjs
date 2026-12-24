// Wie oft verdeckt ein Hang die eigene Position? node scripts/verdeckt.mjs [Adresse]
import { chromium } from 'playwright-core';
const url = process.argv[2] ?? 'http://localhost:4179', ids = (process.argv[3] ?? 'pordoi,stelvio,alpe-dhuez,grossglockner,furka,zoncolan').split(',');
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
await Promise.all(ids.map(async id => {
  const p = await b.newPage({ viewport: { width: 1200, height: 800 } });
  try {
    await p.goto(`${url}/fahren?strecke=c.${id}`); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.waitForTimeout(7000); const [hid, n] = await p.evaluate(() => new Promise(r => { let n = 0, hid = 0; const h = setInterval(() => { const e = document.querySelector('.pin.me'); if (e) { n++; if (+(e.style.opacity || 1) < .9) hid++; } }, 100); setTimeout(() => { clearInterval(h); r([hid, n]); }, 35000); }));
    console.log(id, `verdeckt ${(hid / n * 100).toFixed(1)} % von ${n} Messungen`);
  } catch (e) { console.log(id, 'FEHLER', e.message.slice(0, 160)); }
  await p.close();
}));
await b.close();

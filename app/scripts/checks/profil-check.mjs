// Stimmt der Punkt im Höhenprofil mit den Kilometern überein? node scripts/checks/profil-check.mjs <Bilderordner> [Adresse] [Strecke um 4 km]
import { chromium } from 'playwright-core';
import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179', short = process.argv[4]; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const go = async (kind, route, w, h) => {
  const c = await b.newContext({ viewport: { width: w, height: h } }); await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(kind + ' Seitenfehler', false, e.message));
  await p.goto(url + '/fahren?strecke=' + route); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/^(KICKR TEST|BAND-TEST)$/).waitFor(); await p.getByRole('button', { name: kind === 'run-ohne' ? 'Loslaufen' : 'Losfahren', exact: true }).click(); await p.locator('.profends').waitFor();
  if (kind === 'run-ohne') { await p.evaluate(() => window.__hand(300)); await p.waitForTimeout(24000); await p.evaluate(() => window.__hand(0)); } else await p.waitForTimeout(12000);
  const read = () => p.evaluate(() => { const n = s => +s.match(/[\d.]+(?:,\d+)?/)[0].replace('.', '').replace(',', '.'), f = [...document.querySelectorAll('.bottom .fig')].find(x => /Strecke/.test(x.textContent)), e = [...document.querySelectorAll('.profends span')].filter(x => /km/.test(x.textContent)).map(x => n(x.textContent)), dot = parseFloat(document.querySelector('.profile.ride .meDot').style.left) / 100; return { d: n(f.querySelector('dd').textContent), from: e[0], to: e.at(-1), dot }; });
  const test = async (n, all) => { await p.waitForTimeout(400); const r = await read(), at = r.from + r.dot * (r.to - r.from); ok(`${kind} ${n}`, Math.abs(at - r.d) < .12 && (all ? r.from === 0 : Math.abs(r.to - r.from - 3) < .11), `bei ${r.d} km, Punkt im Bild bei ${at.toFixed(2)} km, Bild zeigt ${r.from} bis ${r.to}`); };
  const long = kind === 'bike'; await test('von sich aus', !long); await p.screenshot({ path: `${out}/profil-${kind}.png` });
  await p.getByRole('button', { name: long ? 'Ganze Strecke' : 'Nächste 3 km' }).click(); await test('umgeschaltet', long); await p.screenshot({ path: `${out}/profil-${kind}-um.png` });
  ok(kind + ' passt ins Bild', w < 900 || await p.evaluate(() => document.querySelector('.cockpit').scrollHeight <= innerHeight + 1 && document.querySelector('.map').clientHeight > 200)); await c.close();
};
await Promise.all([go('run-ohne', short, 1400, 800), go('bike', 'c.alpe-dhuez', 1366, 700)].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

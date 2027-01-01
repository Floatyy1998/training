// Stehen Streckenname und Ort im Bild, ohne etwas zu verdecken? node scripts/checks/ort-check.mjs <Bilderordner> [Adresse] [google]
// Mit "google" kostet ein Aufruf 2 Kartenladungen vom Tageslimit, sonst ist Google gesperrt
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179', real = process.argv.includes('google'); let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const go = async (n, route, title, place, w, h, view, google) => {
  const c = await b.newContext({ viewport: { width: w, height: h } }); await c.addInitScript(mock, 'run'); await c.addInitScript(v => localStorage.setItem('ansicht', JSON.stringify(v)), view); if (!google) await c.route(/maps\.googleapis\.com/, r => r.abort());
  const p = await c.newPage(); p.setDefaultTimeout(20000); p.on('pageerror', e => ok(n + ' Seitenfehler', false, e.message));
  await p.goto(url + '/fahren?strecke=' + route); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); await p.getByRole('button', { name: 'Loslaufen', exact: true }).click();
  await p.locator('.where>span').waitFor(); const t = (await p.locator('.where').innerText()).replace(/\n/g, ' / '); ok(n + ' Text', t.includes(title) && place.test(t), t); ok(n + ' nur einmal', await p.locator('.where').count() === 1);
  if (view === 'strasse') await p.locator('.scene.photo').waitFor().catch(() => ok(n + ' Straßenbild', false)); await p.waitForTimeout(3500);
  const hit = await p.evaluate(() => { const r = document.querySelector('.where').getBoundingClientRect(), o = [...document.querySelectorAll('.field-main,.whud,.wfest,.wnext,.wleft,.mapctl,.mini,.viewctl,.maplibregl-ctrl,.credit,.rprof,.profile')].filter(e => { const q = e.getBoundingClientRect(); return q.width && q.left < r.right - 1 && q.right > r.left + 1 && q.top < r.bottom - 1 && q.bottom > r.top + 1; }).map(e => e.className.baseVal ?? e.className); if (r.right > innerWidth + 1 || r.left < 0 || r.width < 60) o.push('ragt heraus ' + Math.round(r.width)); if (document.documentElement.scrollWidth > innerWidth) o.push('Seite zu breit'); return o; });
  ok(n + ' verdeckt nichts', !hit.length, hit.join(' ')); await p.screenshot({ path: `${out}/ort-${n.replace(/ /g, '-')}.png` }); await c.close();
};
// In der schnellen Vorführung muss der Ort mitwandern
const walk = async () => {
  const c = await b.newContext({ viewport: { width: 1366, height: 700 } }); await c.route(/maps\.googleapis\.com/, r => r.abort()); const p = await c.newPage(); p.setDefaultTimeout(15000);
  await p.goto(url + '/fahren?strecke=c.venedig'); await p.getByRole('button', { name: /Vorführung/ }).click(); await p.locator('.where>span').waitFor(); const seen = new Set();
  for (let i = 0; i < 40; i++) { seen.add(await p.locator('.where>span').innerText().catch(() => '')); await p.waitForTimeout(700); } ok('Ort wandert mit', seen.size >= 3, [...seen].join(' > ')); await c.close();
};
const walked = real ? null : walk().catch(e => ok('Vorführung Ablauf', false, e.message.slice(0, 300))).finally(() => {});
await Promise.all((real ? [['Google', 'c.yanaka', 'Altstadt Yanaka', /Ueno, Tokio/, 1600, 853, 'strasse', true]] : [['PC Karte', 'c.eibsee', 'Eibsee', /Seeweg, Eibsee/, 1600, 853, 'karte'], ['PC klein', 'c.berlinmitte', 'Brandenburger Tor', /Berlin/, 1100, 700, 'karte'], ['PC Foto', 'c.venedig', 'Markusplatz', /Venedig/, 1366, 700, 'strasse'], ['Handy', 'c.yanaka', 'Altstadt Yanaka', /Tokio/, 390, 844, 'karte']]).map(x => go(...x).catch(e => ok(x[0] + ' Ablauf', false, e.message.slice(0, 300))))); await walked; await b.close(); process.exit(bad ? 1 : 0);

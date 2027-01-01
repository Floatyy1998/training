// Straßenansicht mit echten Bildern: node scripts/checks/strasse-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { readFileSync } from 'node:fs'; import { mock } from '../mock.mjs'; import { decode } from '../../src/lib/geo.ts';

const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
// Hier geht es um die Bilder von Mapillary. Google prüft google-check.mjs
const open = b.newContext.bind(b); b.newContext = async o => { const c = await open(o); await c.route(/maps\.googleapis\.com/, r => r.abort()); return c; };
/** Vorführung starten, dafür braucht es kein Gerät */
async function run(id, sport, w, h, tag, times) {
  const c = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 600, hasTouch: w < 600 }), p = await c.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/geopf|wmts|maps\.googleapis/i.test(m.location().url)) errs.push((m.text() + ' ' + m.location().url).slice(0, 220)); });
  await p.goto(url + '/fahren?strecke=' + id); await p.getByRole('button', { name: /Vorführung/ }).first().click(); const seg = p.getByRole('group', { name: 'Ansicht' }); await seg.waitFor({ timeout: 20000 });
  ok(tag + ': beginnt mit der Karte', await p.locator('.street.on').count() === 0); await seg.getByRole('button', { name: 'Straße' }).click();
  const t0 = Date.now(); const there = await p.locator('.street.on').waitFor({ timeout: 20000 }).then(() => true, () => false); ok(tag + ': Straßenbild erscheint', there, Date.now() - t0 + ' ms'); if (!there) { await p.screenshot({ path: `${out}/strasse-${tag}-fehlt.png` }); console.log(errs.slice(0, 3)); return; }
  const seen = new Set(); for (let i = 0; i < times; i++) { await p.waitForTimeout(3500); seen.add(await p.locator('.street .credit').getAttribute('href', { timeout: 1500 }).catch(() => 'lücke')); await p.screenshot({ path: `${out}/strasse-${tag}-${i}.png` }); }
  ok(tag + ': Bilder wechseln', seen.size >= Math.min(3, times), seen.size + ' verschiedene');
  await seg.getByRole('button', { name: 'Karte' }).click(); await p.locator('.maplibregl-canvas').waitFor({ timeout: 15000 }); ok(tag + ': zurück zur Karte', await p.locator('.street').count() === 0); ok(tag + ': keine Fehler', !errs.length, errs.slice(0, 2).join(' | ')); await c.close();
}
const page = async (w, h) => { const c = await b.newContext({ viewport: { width: w, height: h } }); await c.addInitScript(() => { if (!localStorage.ansicht) localStorage.ansicht = '"strasse"'; }); const p = await c.newPage(); p.setDefaultTimeout(20000); p.on('pageerror', e => ok('Seitenfehler', false, e.message)); return p; };
/** Echtes Gehtempo mit nachgebautem Band: scharfe Kacheln, Bildrate, Tafel obenauf */
async function gehen() {
  const p = await page(1440, 860); await p.context().addInitScript(mock, 'run'); let sharp = 0, bytes = 0; p.on('response', async r => { if (/tiles\?z=12/.test(r.url())) sharp++; if (/fbcdn/.test(r.url())) bytes += (await r.body().catch(() => [])).length; });
  await p.goto(url + '/fahren?strecke=c.brooklyn'); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); await p.getByRole('button', { name: 'Loslaufen' }).click(); await p.locator('.street.on').waitFor(); await p.waitForFunction(() => window.__belt.v > 2.9);
  const fps = await p.evaluate(() => new Promise(ok => { let n = 0, max = 0, t0 = performance.now(), l = t0; const f = t => { n++; max = Math.max(max, t - l); l = t; t - t0 > 14000 ? ok([Math.round(n / 14), Math.round(max)]) : requestAnimationFrame(f); }; requestAnimationFrame(f); }));
  ok('gehen: scharfe Kacheln', sharp > 0, sharp + ' Bilder, ' + (bytes / 1e6).toFixed(1) + ' MB'); ok('gehen: läuft flüssig', fps[0] > 25, fps[0] + ' Bilder pro Sekunde, längste Pause ' + fps[1] + ' ms'); await p.screenshot({ path: out + '/strasse-gehen.png' });
  ok('gehen: Tafel liegt oben', await p.evaluate(() => { const el = document.querySelector('.whud') ?? document.querySelector('.field-main'), r = el.getBoundingClientRect(); return r.width > 0 && !!document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)?.closest('.whud, .field-main'); }));
}
/** Lücke zwischen 311 und 451 m: Karte springt ein, danach wieder Bilder */
async function luecke() { const p = await page(1000, 700); await p.goto(url + '/fahren?strecke=c.peking'); await p.getByRole('button', { name: /Vorführung/ }).first().click(); await p.locator('.street.on').waitFor(); await p.locator('.street:not(.on)').waitFor({ state: 'attached', timeout: 40000 }); await p.waitForTimeout(700); ok('lücke: Karte springt ein', await p.locator('.maplibregl-canvas').count() === 1, await p.locator('.viewctl p').innerText()); await p.screenshot({ path: out + '/strasse-luecke.png' }); await p.locator('.street.on').waitFor({ timeout: 30000 }); ok('lücke: danach wieder Bilder', true); }
/** Eigene Datei: Bilder werden erst beim Fahren gesucht */
async function eigene() {
  const t = decode(JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url))).find(x => x.id === 'fushimi').pts), gpx = Buffer.from('<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><name>Eigene</name><trkseg>' + t.lat.map((l, i) => `<trkpt lat="${l}" lon="${t.lon[i]}"><ele>${t.ele[i]}</ele></trkpt>`).join('') + '</trkseg></trk></gpx>');
  const p = await page(390, 844); await p.goto(url + '/strecken'); await p.locator('input[type=file]').setInputFiles({ name: 'x.gpx', mimeType: 'application/gpx+xml', buffer: gpx }); await p.locator('.drop').getByRole('button', { name: 'Laufen' }).click(); await p.getByRole('button', { name: 'Gleich fahren' }).click(); await p.getByRole('button', { name: /Vorführung/ }).first().click(); const t0 = Date.now(); await p.locator('.street.on').waitFor({ timeout: 45000 }); ok('eigene: Bilder gefunden', true, Date.now() - t0 + ' ms'); await p.waitForTimeout(4000); await p.screenshot({ path: out + '/strasse-eigene.png' });
}
/** Schlechtes Internet, 3 Mbit/s: im Gehtempo und in der schnellen Vorführung müssen trotzdem Bilder kommen */
async function langsam() {
  await Promise.all([true, false].map(async walk => { const p = await page(390, 844); if (walk) await p.context().addInitScript(mock, 'run'); await p.goto(url + '/fahren?strecke=c.shibuya'); const cdp = await p.context().newCDPSession(p); await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 300, downloadThroughput: 375000, uploadThroughput: 100000 });
    if (walk) { await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('BAND-TEST').waitFor(); await p.getByRole('button', { name: 'Loslaufen' }).click(); } else await p.getByRole('button', { name: /Vorführung/ }).first().click();
    const t0 = Date.now(), n = 'langsam ' + (walk ? 'gehen' : 'Vorführung'); ok(n + ': Bild kommt', await p.locator('.street.on').waitFor({ timeout: 35000 }).then(() => true, () => false), Date.now() - t0 + ' ms'); let on = 0; for (let i = 0; i < 20; i++) { await p.waitForTimeout(700); on += await p.locator('.street.on').count(); } ok(n + ': bleibt meist sichtbar', on >= (walk ? 18 : 10), on + ' von 20'); }));
}
const cases = { pc: () => run('c.venedig', 'run', 1440, 860, 'pc', 4), handy: () => run('c.shibuya', 'run', 390, 844, 'handy', 4), rad: () => run('c.muur', 'bike', 1440, 860, 'rad', 4), gehen, luecke, eigene, langsam }, want = process.argv[4]?.split(',') ?? Object.keys(cases);
await Promise.all(want.map(k => cases[k]()).map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);

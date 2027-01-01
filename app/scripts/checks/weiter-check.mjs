// Training nach dem Neuladen fortsetzen: node scripts/checks/weiter-check.mjs <Bilderordner> [Adresse]. Testkonto wird am Ende gelöscht
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { tafel } from '../leiste.mjs';
import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179', tag = Date.now().toString(36) + Math.random().toString(36).slice(2, 5), pw = 'Test-' + crypto.randomUUID(); let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const open = async (kind, w, h) => { const c = await b.newContext({ viewport: { width: w, height: h } }); if (kind) await c.addInitScript(mock, kind); else await c.addInitScript(() => Object.defineProperty(navigator, 'bluetooth', { value: undefined, configurable: true })); return [c, await tab(c, kind ?? 'PC')]; };
const tab = async (c, n) => { const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok('Seitenfehler ' + n, false, e.message)); return p; };
const big = (p, n) => p.getByRole('button', { name: n, exact: true });
const connect = async (p, name) => { await big(p, 'Verbinden').first().click(); await p.getByText(name).first().waitFor(); };
const fig = async (p, k) => { const t = (await p.locator('dl > div').filter({ hasText: k }).first().innerText()).replace(/\s+/g, ' '); return k === 'Zeit' ? t.match(/[\d:]+/)[0].split(':').reduce((a, x) => a * 60 + +x, 0) : +t.match(/\d+,\d+/)[0].replace(',', '.'); };
const draft = p => p.evaluate(() => JSON.parse(localStorage.getItem('draft')));
const start = async (p, key, name, go) => { await p.goto(url + '/fahren?strecke=' + key); await connect(p, name); await big(p, go).click(); await tafel(p).waitFor(); await p.waitForFunction(() => (JSON.parse(localStorage.getItem('draft'))?.raw.t.length ?? 0) > 21, null, { timeout: 55000, polling: 500 }); };
const end = async p => { await big(p, 'Beenden').click(); await big(p, 'Wirklich beenden?').click(); await p.getByRole('heading', { name: /Training beendet|Geschafft/ }).waitFor(); };

/** Mit Konto, Band läuft beim Neuladen weiter, PC schaut über die Brücke zu */
const account = async () => {
  const [hc, H] = await open('run', 390, 844), [, P] = await open(null, 1300, 800), mail = `e2e-anna-${tag}@example.com`; let made = false;
  try {
    await H.goto(url + '/anmelden'); await big(H, 'Neues Konto anlegen').click(); await H.getByLabel('Name', { exact: true }).fill('Test Anna'); await H.getByLabel('Benutzername').fill('e2e_anna_' + tag); await H.getByLabel('E-Mail').fill(mail); await H.getByLabel('Passwort').fill(pw); await big(H, 'Konto anlegen').click(); await H.locator('.today').waitFor(); made = true;
    await P.goto(url + '/anmelden'); await P.getByLabel('E-Mail').fill(mail); await P.getByLabel('Passwort').fill(pw); await P.locator('main').getByRole('button', { name: 'Anmelden', exact: true }).click(); await P.locator('.today').waitFor(); await P.goto(url + '/bildschirm');
    await start(H, 'c.prag', 'BAND-TEST', 'Loslaufen'); await P.locator('.cockpit.mirror').waitFor();
    const z0 = await fig(H, 'Zeit'), v = await H.evaluate(() => window.__belt.v); await H.reload(); await H.getByRole('heading', { name: 'Weiterlaufen?' }).waitFor(); const d = await draft(H);
    ok('Beim Neuladen geht höchstens eine Sekunde verloren', d.meta.elapsed >= z0 - 1, `${z0} s, gesichert ${d.meta.elapsed.toFixed(1)} s`); ok('Ohne Laufband geht es noch nicht weiter', await big(H, 'Weiterlaufen').isDisabled());
    await H.evaluate(v => window.__hand(v), v); await connect(H, 'BAND-TEST'); await big(H, 'Laufband anhalten').waitFor(); await H.screenshot({ path: out + '/weiter-lauf.png', fullPage: true });
    await H.evaluate(() => { window.__sent.length = 0; }); await big(H, 'Weiterlaufen').click(); await tafel(H).waitFor(); await H.waitForTimeout(9000);
    const z = await fig(H, 'Zeit'), x = await fig(H, 'Strecke'), cmd = await H.evaluate(() => window.__sent.map(x => x[0]));
    ok('Zeit und Strecke zählen weiter', z >= d.meta.elapsed + 6 && z <= d.meta.elapsed + 13 && x * 1000 > d.meta.dist, `${d.meta.elapsed.toFixed(0)} auf ${z} s, ${d.meta.dist.toFixed(0)} auf ${x * 1000} m`); ok('Laufendes Band wird nicht neu gestartet', !cmd.includes(7) && !cmd.includes(8), JSON.stringify(cmd));
    ok('Tempo bleibt', Math.abs(await H.evaluate(() => window.__belt.v) - v) < .4, `vorher ${v.toFixed(1)}`);
    await P.waitForTimeout(3000); const [q, w] = await Promise.all([fig(H, 'Strecke'), fig(P, 'Strecke')]); ok('PC zeigt weiter mit an', await P.locator('.cockpit.mirror').isVisible() && Math.abs(q - w) <= .02, `Handy ${q}, PC ${w} km`);
    await end(H); await big(H, 'Training speichern').click(); await H.waitForURL(/\/sportler\/[^/]+\/[^/]+$/);
    await H.goto(H.url().replace(/\/[^/]+$/, '')); await H.locator('main a[href*="/sportler/"]').first().waitFor(); await H.waitForTimeout(1500);
    const ids = await H.evaluate(() => [...new Set([...document.querySelectorAll('main a')].map(a => a.pathname.match(/^\/sportler\/[^/]+\/([^/]+)$/)?.[1]).filter(Boolean))]); ok('Es ist genau ein Training', ids.length === 1, String(ids.length));
    await H.goto(url + '/fahren'); await H.getByRole('heading', { name: 'Losfahren' }).waitFor(); ok('Danach ist nichts mehr offen', await draft(H) === null);
  } catch (e) { ok('Ablauf mit Konto', false, e.message.slice(0, 400)); await H.screenshot({ path: out + '/weiter-fehler.png' }).catch(() => {}); }
  if (made) { await H.goto(url + '/einstellungen'); await big(H, 'Konto löschen').click(); await H.getByLabel('Passwort zur Bestätigung').fill(pw); await big(H, 'Konto endgültig löschen').click(); await H.locator('text=Melde dich an').waitFor().then(() => ok('Testkonto gelöscht', true), () => ok('Testkonto gelöscht', false)); } await hc.close();
};
/** Alter Zwischenstand ohne die neuen Felder, Band steht; zweiter Tab; danach nur speichern, zu alt und verwerfen */
const old = async () => {
  const [c, p] = await open('run', 1200, 800); await start(p, 'c.bastei', 'BAND-TEST', 'Loslaufen');
  const q = await tab(c, 'zweiter Tab'); await q.goto(url + '/fahren'); await q.waitForTimeout(1500); ok('Zweiter Tab lässt das laufende Training in Ruhe', await q.getByRole('heading', { name: 'Losfahren' }).isVisible() && (await draft(q))?.raw.t.length > 21); await q.close();
  await p.reload(); await p.getByRole('heading', { name: 'Weiterlaufen?' }).waitFor();
  await p.evaluate(() => { const d = JSON.parse(localStorage.getItem('draft')); for (const k of ['at', 'step', 'rest', 'mode', 'manual', 'base']) delete d.meta[k]; localStorage.setItem('draft', JSON.stringify(d)); localStorage.removeItem('draftFix'); });
  await p.reload(); const d = await draft(p); await connect(p, 'BAND-TEST'); await p.screenshot({ path: out + '/weiter-pc.png' }); await big(p, 'Weiterlaufen').click(); await p.waitForFunction(() => window.__sent.some(x => x[0] === 7), null, { timeout: 12000 }); await p.waitForTimeout(9000);
  const n = await draft(p), z = await fig(p, 'Zeit'); ok('Alter Zwischenstand: geht weiter, Band startet, Karte da', z > d.meta.elapsed + 3 && n.meta.start === d.meta.start && await p.locator('.cockpit:not(.nomap)').isVisible(), `${d.meta.elapsed.toFixed(0)} auf ${z} s`);
  await p.reload(); await p.evaluate(() => { const d = JSON.parse(localStorage.getItem('draft')); d.meta.at -= 13 * 3600000; localStorage.setItem('draft', JSON.stringify(d)); }); const keep = await p.evaluate(() => localStorage.getItem('draft')), fix = await p.evaluate(() => localStorage.getItem('draftFix'));
  await p.reload(); await p.getByRole('heading', { name: 'Unterbrochenes Training' }).waitFor(); ok('Nach 13 Stunden nur noch speichern', await big(p, 'Weiterlaufen').count() === 0); await big(p, 'Beenden und speichern').click(); await p.getByRole('heading', { name: 'Training beendet' }).waitFor(); ok('Beenden zeigt das ganze Training', Math.abs(await fig(p, 'Zeit') - JSON.parse(keep).meta.elapsed) <= 1);
  await big(p, 'Verwerfen').click(); await big(p, 'Wirklich verwerfen?').click(); await p.getByRole('heading', { name: 'Losfahren' }).waitFor();
  await p.evaluate(([a, b]) => { localStorage.setItem('draft', a); localStorage.setItem('draftFix', b); }, [keep, fix]); await p.reload(); await big(p, 'Verwerfen').click(); await big(p, 'Wirklich verwerfen?').click(); await p.getByRole('heading', { name: 'Losfahren' }).waitFor(); await p.reload(); await p.getByRole('heading', { name: 'Losfahren' }).waitFor(); ok('Verwerfen räumt auf', await draft(p) === null); await c.close();
};
const bike = async () => {
  const [c, p] = await open('bike', 1200, 800); await start(p, 'c.alpe-dhuez', 'KICKR TEST', 'Losfahren'); await big(p, 'Feste Watt halten').click(); await p.waitForTimeout(1500); await p.reload(); await p.getByRole('heading', { name: 'Weiterfahren?' }).waitFor(); const d = await draft(p);
  await connect(p, 'KICKR TEST'); await big(p, 'Weiterfahren').click(); await p.waitForTimeout(6000); const z = await fig(p, 'Zeit'), n = await draft(p); ok('Rad: geht weiter, feste Watt bleiben', z >= d.meta.elapsed + 4 && d.meta.mode === 'erg' && /Ziel \d+\s*Watt|Watt\s*Ziel \d+/.test(await p.locator(':is(.whud, .wfest) .wmain:visible, .lead:visible').innerText()) && n.meta.start === d.meta.start, `${d.meta.elapsed.toFixed(0)} auf ${z} s`);
  await end(p); ok('Rad: ein Ergebnis über die ganze Zeit', await fig(p, 'Zeit') >= z); await c.close();
};
// Nacheinander: Drei Abläufe mit Karte zugleich sprengen den Speicher des Prüf-Browsers
for (const [n, f] of [['mit Konto', account], ['alt', old], ['Rad', bike]]) await f().catch(e => ok('Ablauf ' + n, false, e.message.slice(0, 400)));
await b.close(); process.exit(bad ? 1 : 0);

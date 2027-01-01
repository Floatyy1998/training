// Strecke von vorn: Ist am Ziel der Strecke der Plan noch nicht fertig, geht es am Start weiter, und das Training endet erst mit dem Plan.
// Ohne Plan endet es wie bisher am Ziel. node scripts/checks/runde-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core'; import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome' });
const open = async () => { const c = await b.newContext({ viewport: { width: 1440, height: 900 } }); await c.clock.install(); await c.addInitScript(mock, 'bike'); const p = await c.newPage(); p.setDefaultTimeout(12000); p.on('pageerror', e => ok('Seitenfehler', false, e.message));
  const run = async s => { for (; s > 0; s -= 5) await p.clock.runFor(Math.min(5, s) * 1000); }, btn = name => p.getByRole('button', { name, exact: true }), meta = () => p.evaluate(() => JSON.parse(localStorage.getItem('draft') ?? 'null')?.meta ?? null), res = () => p.evaluate(() => JSON.parse(localStorage.getItem('result') ?? 'null'));
  await p.goto(url + '/datenschutz'); await p.evaluate(() => localStorage.setItem('settings', JSON.stringify({ hrMax: 190, ftp: 200 }))); return { p, run, btn, meta, res, zu: () => c.close() }; };
const LEN = 1532;
try {
  // 1. Mit Plan: am Ziel geht es am Start weiter
  { const { p, run, btn, meta, res, zu } = await open();
    await p.goto(url + '/fahren?strecke=c.muur'); await run(3); await p.locator('.chosen, select, h2, h3').filter({ hasText: /Muur|Geraardsbergen/ }).first().waitFor({ state: 'attached' }); /* Ohne Neuladen dorthin, damit die gewählte Strecke bleibt */ await p.evaluate(() => { history.pushState({}, '', '/trainings/locker/45'); dispatchEvent(new PopStateEvent('popstate')); }); await run(2); await p.getByRole('heading', { level: 1, name: 'Locker fahren, 45 Minuten', exact: true }).waitFor(); await btn('Training fahren').click(); await p.locator('.chosen h3').first().waitFor();
    ok('Strecke bleibt neben dem Plan gewählt', await p.getByText(/Muur|Geraardsbergen/).count() > 0);
    await btn('Verbinden').first().click(); await run(4); await p.getByText('KICKR TEST').waitFor(); await btn('Losfahren').click(); await p.evaluate(() => Object.assign(window.__bike, { cad: 90, w: 350, v: 25 })); await run(30);
    const m0 = await meta(); ok('Läuft auf der Strecke', !!m0 && m0.dist > 20 && !m0.laps, JSON.stringify(m0 && { dist: m0.dist, laps: m0.laps, up: m0.up }));
    let m = m0, vorher = m0; for (let i = 0; i < 80 && !(m?.laps > 0); i++) { vorher = m; await run(15); m = await meta(); }
    ok('Am Ziel beginnt die Strecke von vorn', m?.laps === 1, JSON.stringify(m && { dist: Math.round(m.dist), laps: m.laps, elapsed: Math.round(m.elapsed) }));
    ok('Das Training läuft weiter', await btn('Beenden').count() > 0 && await p.getByRole('heading', { level: 1, name: 'Geschafft!' }).count() === 0);
    ok('Kilometer zählen weiter', m.dist > LEN && m.dist < LEN + 400, Math.round(m.dist) + ' m');
    ok('Höhenmeter springen am Start nicht', m.up - vorher.up < 40 && m.up >= vorher.up, `${Math.round(vorher.up)} → ${Math.round(m.up)}`);
    const text = (await p.locator('.bottom').innerText()).replace(/\s+/g, ' '); ok('Anzeige nennt die Runde', /Runde 2/.test(text), text.slice(0, 120));
    await p.screenshot({ path: out + '/runde-2.png' });
    await run(40); const m2 = await meta(); ok('Zweite Runde läuft vom Start los', m2.laps === 1 && m2.dist > m.dist, Math.round(m2.dist - LEN) + ' m in Runde 2');
    // Plan zu Ende: Training endet
    for (let i = 0; i < 30 && await btn('Überspringen').count(); i++) { await btn('Überspringen').click(); await run(1); }
    await run(3); ok('Mit dem Plan endet das Training', await p.getByRole('heading', { level: 1, name: 'Geschafft!' }).count() === 1);
    const r = await res(); ok('Auswertung: Strecke geschafft, eine ganze Runde davor, alle Kilometer', !!r && r.done === true && r.laps === 1 && r.dist > LEN, JSON.stringify(r && { done: r.done, laps: r.laps, dist: Math.round(r.dist), up: Math.round(r.up) }));
    await p.screenshot({ path: out + '/runde-ende.png' }); await zu(); }
  // 2. Ohne Plan: am Ziel ist Schluss wie bisher
  { const { p, run, btn, res, zu } = await open();
    await p.goto(url + '/fahren?strecke=c.muur'); await run(3); await p.locator('.chosen, select, h2, h3').filter({ hasText: /Muur|Geraardsbergen/ }).first().waitFor({ state: 'attached' }); await btn('Verbinden').first().click(); await run(4); await p.getByText('KICKR TEST').waitFor(); await btn('Losfahren').click(); await p.evaluate(() => Object.assign(window.__bike, { cad: 90, w: 350, v: 25 }));
    let fertig = false; for (let i = 0; i < 80 && !fertig; i++) { await run(15); fertig = await p.getByRole('heading', { level: 1, name: 'Geschafft!' }).count() === 1; }
    const r = await res(); ok('Ohne Plan endet es am Ziel', fertig && !!r && r.done === true && !r.laps && Math.abs(r.dist - LEN) < 5, JSON.stringify(r && { done: r.done, laps: r.laps, dist: Math.round(r.dist) })); await zu(); }
} catch (e) { ok('Ablauf', false, String(e).slice(0, 300)); }
await b.close(); console.log(bad ? bad + ' Fehler' : 'alles gut'); process.exit(bad ? 1 : 0);

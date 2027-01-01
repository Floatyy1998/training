// Prüft das Verhalten, wenn nach einem Update Programmdateien fehlen: node scripts/checks/update-check.mjs [Adresse]
import { chromium } from 'playwright-core';
const url = process.argv[2] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log(c ? 'ok    ' : 'FALSCH', n, x); };
const b = await chromium.launch({ channel: 'chrome' });
const page = async times => { const p = await b.newPage(); p.setDefaultTimeout(12000); let n = 0, loads = 0; p.on('load', () => loads++); await p.route(/assets\/Workouts-.*\.js/, r => n++ < times ? r.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html>' }) : r.continue()); return { p, loads: () => loads }; };
await Promise.all([
  (async () => { const { p, loads } = await page(1); await p.goto(url + '/strecken'); await p.getByRole('link', { name: 'Trainings' }).click(); await p.getByRole('heading', { name: 'Trainings' }).waitFor(); ok('alter Tab lädt einmal neu und zeigt die Seite', loads() === 2, `${loads()} Ladevorgänge`); })(),
  (async () => { const { p, loads } = await page(99); await p.goto(url + '/strecken'); await p.getByRole('link', { name: 'Trainings' }).click(); await p.getByRole('button', { name: 'Neu laden' }).waitFor(); await p.waitForTimeout(3000); ok('dauerhaft kaputt: Hinweis statt Ladeschleife', loads() === 2, `${loads()} Ladevorgänge`); })(),
  (async () => { const { p, loads } = await page(99); await p.goto(url + '/trainings/../strecken'); await p.getByRole('link', { name: 'Losfahren' }).click(); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('button', { name: 'Pause' }).waitFor();
    await p.evaluate(() => { history.pushState({}, '', '/trainings'); dispatchEvent(new PopStateEvent('popstate', { state: {} })); }); await p.getByRole('button', { name: 'Zurück zum Training' }).click(); await p.getByRole('button', { name: 'Pause' }).waitFor(); ok('laufendes Training wird nicht unterbrochen', loads() === 1, `${loads()} Ladevorgänge`); })(),
].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await Promise.race([b.close(), new Promise(r => setTimeout(r, 3000))]); process.exit(bad ? 1 : 0);

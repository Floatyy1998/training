// Anleitung für die Kurzbefehle: node scripts/guide-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome' }), c = await b.newContext({ viewport: { width: 390, height: 844 }, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148' }), p = await c.newPage(); p.setDefaultTimeout(10000); p.on('pageerror', e => ok('Seitenfehler', false, e.message));
try {
  const wide = () => p.evaluate(() => document.documentElement.scrollWidth <= innerWidth);
  await p.goto(url + '/kurzbefehle'); await p.getByRole('heading', { name: 'Kurzbefehle einrichten' }).waitFor(); ok('Kalorien: eine Aktion', await p.locator('.kb>li').count() === 1); ok('Test ruft Rampe Kalorien', (await p.locator('a.btn.main').getAttribute('href')) === 'shortcuts://run-shortcut?name=Rampe%20Kalorien&input=text&text=1'); ok('nicht zu breit', await wide()); await p.screenshot({ path: out + '/anleitung-kcal.png', fullPage: true });
  await p.getByRole('button', { name: 'Schritte', exact: true }).click(); ok('Schritte: 16 Aktionen', await p.locator('.kb>li').count() === 16, String(await p.locator('.kb>li').count())); ok('nicht zu breit', await wide()); await p.screenshot({ path: out + '/anleitung-schritte.png', fullPage: true });
  const q = JSON.parse(new URL(await p.locator('a.btn.main').getAttribute('href')).searchParams.get('text')); ok('Test schickt einen Schritt', q.Abschnitte.length === 1 && q.Abschnitte[0].Schritte === 1 && Date.parse(q.Abschnitte[0].Bis) > Date.parse(q.Abschnitte[0].Von));
  await p.locator('.kball').screenshot({ path: out + '/anleitung-vergleich.png' }); await p.locator('.kb input').nth(0).check(); await p.locator('.kb input').nth(1).check(); await p.reload(); await p.getByRole('button', { name: 'Schritte', exact: true }).click(); ok('Haken bleiben nach dem Wechsel', await p.locator('.kb>li.ok').count() === 2 && await p.locator('.kb>li').nth(2).evaluate(e => e.classList.contains('next')));
} catch (e) { ok('Ablauf', false, e.message.slice(0, 300)); }
await b.close(); process.exit(bad ? 1 : 0);

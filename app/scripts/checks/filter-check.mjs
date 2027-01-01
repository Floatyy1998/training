// Filter und Stelle bleiben beim Zurückgehen: node scripts/checks/filter-check.mjs [Adresse] [Bildordner]
import { chromium } from 'playwright-core';
const url = process.argv[2] ?? 'http://localhost:4179', out = process.argv[3], b = await chromium.launch({ channel: 'chrome' }); let bad = 0;
const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await Promise.all([[1440, 900], [390, 844]].map(async ([width, height]) => {
  const p = await b.newPage({ viewport: { width, height } }), w = width + ' ', cards = () => p.locator('.rgrid > *').count(); p.on('pageerror', e => ok(w + 'Seitenfehler', false, e.message));
  await p.goto(url + '/strecken'); await p.getByText('Zu Fuß', { exact: true }).click(); await p.getByLabel('Land').selectOption('Deutschland'); await p.getByText('5–12 km', { exact: true }).click(); const n = await cards();
  await p.locator('.rgrid > *').last().scrollIntoViewIfNeeded(); await p.waitForTimeout(400); const y = await p.evaluate(() => scrollY); if (out) await p.screenshot({ path: `${out}/filter-${width}.png` });
  await p.locator('.rgrid a').last().click(); await p.waitForURL('**/strecken/c.*'); await p.waitForTimeout(700); ok(w + 'Strecke öffnet oben', await p.evaluate(() => scrollY) === 0);
  await p.goBack(); await p.waitForTimeout(900); const y2 = await p.evaluate(() => scrollY); ok(w + 'Filter bleiben', await cards() === n && await p.getByLabel('Land').inputValue() === 'Deutschland', `${n} Strecken`); ok(w + 'Stelle bleibt', y > 100 && Math.abs(y - y2) < 5, `${y} zu ${y2}`);
  await p.evaluate(() => scrollTo(0, 0)); await p.getByLabel('Land').selectOption(''); await p.getByText('ab 12 km', { exact: true }).click(); ok(w + 'Länder passen sich an', !(await p.getByLabel('Land').locator('option').allTextContents()).some(t => /\(0\)/.test(t))); ok(w + 'nichts zu breit', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); if (out) await p.screenshot({ path: `${out}/filter-oben-${width}.png` });
}));
await b.close(); process.exit(bad ? 1 : 0);

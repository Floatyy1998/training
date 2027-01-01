// Jede Strecke mit beiden Sportarten: node scripts/checks/sportfrei-check.mjs <Bilderordner> [Adresse] [welt]
//   Ohne "welt" nur die Auswahl (leichter Browser). Mit "welt" dazu zwei Bilder aus der 3D-Welt: Pass zu Fuß, Kyoto mit dem Rad
import { mkdirSync } from 'node:fs'; import { chromium } from 'playwright-core'; import { bildplatz } from '../schlange.mjs';
const [out, url = 'http://localhost:4190', welt] = process.argv.slice(2); mkdirSync(out, { recursive: true });
let fehler = 0; const ok = (n, b, x = '') => { console.log(`${b ? 'ok    ' : 'FALSCH'} ${n} ${x}`); if (!b) fehler++; };
if (welt) await bildplatz();
const b = await chromium.launch({ channel: 'chrome', args: welt ? ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] : [] });
try {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 } }); /* Sparsam: Der Test-Browser braucht auf Hoch rund 10 GB */ await c.addInitScript(() => { try { localStorage.setItem('welt.grafik', '0'); } catch { /* gesperrt */ } }); const p = await c.newPage();
  const an = async name => { const e = p.getByRole('group', { name: 'Sportart' }).getByRole('button', { name }); return /true|on|aktiv|active|sel/.test(await e.evaluate(x => (x.getAttribute('aria-pressed') ?? '') + ' ' + x.className)); };
  const wahl = () => p.getByLabel('Strecke wählen').inputValue(), hinweis = async () => await p.locator('.fremdsport').count() ? (await p.locator('.fremdsport').innerText()) : '';
  await p.goto(url + '/strecken/c.stelvio'); await p.getByRole('link', { name: 'Zu Fuß gehen' }).click(); await p.getByLabel('Strecke wählen').waitFor(); await p.waitForFunction(() => document.querySelector('select')?.value === 'c.stelvio');
  ok('Streckenseite: Pass zu Fuß öffnet mit Laufen', await an('Laufen') && await wahl() === 'c.stelvio', await wahl()); ok('Hinweis: fürs Rad gedacht', /fürs Rad gedacht/.test(await hinweis()));
  await p.getByRole('group', { name: 'Sportart' }).getByRole('button', { name: 'Rad' }).click(); ok('Sportart wechseln behält die Strecke', await an('Rad') && await wahl() === 'c.stelvio' && !(await hinweis()), await wahl());
  await p.getByLabel('Strecke wählen').selectOption('c.kyoto'); ok('Laufstrecke in der Liste wählbar, Rad bleibt', await an('Rad') && await wahl() === 'c.kyoto'); ok('Hinweis: fürs Laufen gedacht', /fürs Laufen gedacht/.test(await hinweis()));
  await p.screenshot({ path: out + '/auswahl.png' });
  await p.goto(url + '/fahren?strecke=c.kyoto'); await p.waitForFunction(() => document.querySelector('select')?.value === 'c.kyoto'); ok('Link ohne Wunsch nimmt die Sportart der Strecke', await an('Laufen') && !(await hinweis()));
  await p.goto(url + '/strecken/c.kyoto'); await p.getByRole('link', { name: 'Strecke laufen' }).waitFor(); ok('Streckenseite: beide Knöpfe', await p.getByRole('link', { name: 'Strecke laufen' }).count() === 1 && await p.getByRole('link', { name: 'Mit dem Rad fahren' }).count() === 1); await p.setViewportSize({ width: 390, height: 844 }); await p.screenshot({ path: out + '/seite-handy.png' }); ok('Handy: nichts ragt heraus', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)); await p.setViewportSize({ width: 1440, height: 900 });
  if (welt) for (const [id, sport, m] of [['stelvio', 'run', 12500], ['kyoto', 'bike', 900]]) {
    await p.goto(`${url}/fahren?strecke=c.${id}&sport=${sport}`); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: 'Welt' }).click();
    await p.locator('.world .mapbox').waitFor({ timeout: 60000 }); await p.evaluate(m => { document.querySelector('.world .mapbox').dataset.at = String(m); }, m); await p.waitForTimeout(30000); await p.screenshot({ path: `${out}/welt-${id}-${sport}.png` }); ok(`3D-Welt ${id} mit ${sport}: Bild gemacht`, true);
  }
} catch (e) { ok('Ablauf', false, String(e).slice(0, 300)); } finally { await b.close(); }
console.log(fehler ? `${fehler} FALSCH` : 'alles ok'); process.exit(fehler ? 1 : 0);

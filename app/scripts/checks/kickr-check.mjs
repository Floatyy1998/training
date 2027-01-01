// Widerstand am KICKR: kommt an der Bremse an, was die Seite will? node scripts/checks/kickr-check.mjs <Bilderordner> [Adresse] [Fälle]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { gang, ziel } from '../leiste.mjs';
import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179', only = process.argv[4]?.split(','); let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const brake = p => p.evaluate(() => ({ ...window.__trainer, erg: [...window.__trainer.erg], ftms: window.__sent.length, wahoo: window.__wahoo.length })), click = (p, d) => p.evaluate(d => window.__click(d), d), fail = p => p.getByText('Der Widerstand wurde nicht übernommen');
const run = async (kind, more) => {
  const c = await b.newContext({ viewport: { width: 1440, height: 900 } }); await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(kind + ': Seitenfehler', false, e.message));
  const t = (n, v, x) => ok(kind + ': ' + n, v, x);
  await p.goto(url + '/fahren?strecke=c.alpe-dhuez'); await p.locator('.device', { hasText: 'Radtrainer' }).getByRole('button', { name: 'Verbinden', exact: true }).click(); await p.getByText('KICKR TEST', { exact: true }).waitFor();
  await p.getByLabel('Virtuell schalten').check(); await p.locator('.device', { hasText: 'Zwift Click' }).getByRole('button', { name: 'Verbinden', exact: true }).click(); await p.getByText('Drück zum Ausprobieren').waitFor();
  await p.getByRole('button', { name: 'Losfahren' }).click(); await gang(p).waitFor(); let seen = 0; const watch = setInterval(async () => { try { seen += await fail(p).count(); } catch { /* Seite zu */ } }, 300);
  await p.waitForTimeout(6000); const a = await brake(p); t('Steigung kommt an der Bremse an', a.art === 'sim' && a.wert !== null, `${a.art} ${a.wert}`);
  for (let i = 0; i < 5; i++) await click(p, 1); await p.waitForTimeout(2500); const h = await brake(p); t('Schwerer Gang bremst mehr', h.wert > a.wert * 1.2, `${a.wert} auf ${h.wert} %`);
  await p.screenshot({ path: `${out}/kickr-${kind}.png` });
  await p.getByRole('button', { name: 'Feste Watt halten' }).click(); await ziel(p, 150).waitFor(); await p.waitForTimeout(2500); const w = await brake(p); t('Feste Watt kommen an', w.art === 'erg' && w.wert === 150, `${w.art} ${w.wert}`);
  await p.waitForTimeout(12000); const z = await brake(p); t('Dieselben Watt nur einmal gesetzt', z.erg.length === 1, `${z.erg.length}-mal in 14 s, Abstände ${z.erg.slice(1).map((x, i) => ((x - z.erg[i]) / 1000).toFixed(1)).join(', ')}`);
  await p.getByRole('button', { name: 'Strecke', exact: true }).click(); await p.waitForTimeout(3000); const s = await brake(p); t('Danach zählt wieder die Steigung', s.art === 'sim' && s.wert > a.wert, `${s.art} ${s.wert}`);
  clearInterval(watch); t('Keine Fehlermeldung während der Fahrt', seen === 0, `${seen}-mal gesehen`); if (more) await more(p, t);
  await p.getByRole('button', { name: 'Beenden', exact: true }).click(); await p.getByRole('button', { name: 'Wirklich beenden?' }).click(); await p.getByRole('heading', { name: 'Training beendet' }).waitFor(); await p.waitForTimeout(3000); const e = await brake(p); t('Am Ende ist der Trainer frei', e.art === 'sim' && e.wert === 0, `${e.art} ${e.wert}`);
};
const cases = {
  'bike': null, 'bike-los': null, 'bike-stumm': null, 'bike-halb': null, 'bike-zaeh': null,
  'bike-wahoo': async (p, t) => { const x = await brake(p); t('Nur ein Kanal in Benutzung', x.ftms === 0 && x.wahoo > 0, `FTMS ${x.ftms}, Wahoo ${x.wahoo}`); t('Gewicht von Fahrer und Rad', x.kg === 84, x.kg + ' kg'); },
  'bike-wahoo-stumm': async (p, t) => { const x = await brake(p); t('Kein Wechsel des Kanals', x.ftms === 0, 'FTMS ' + x.ftms); },
  'bike-wahoo-nein': async (p, t) => { const x = await brake(p); t('Ausweichen auf FTMS', x.ftms > 0); },
};
await Promise.all(Object.entries(cases).filter(([k]) => !only || only.includes(k)).map(([k, f]) => run(k, f).catch(e => ok('Ablauf ' + k, false, e.message.slice(0, 300))))); await Promise.race([b.close(), new Promise(r => setTimeout(r, 3000))]); process.exit(bad ? 1 : 0);

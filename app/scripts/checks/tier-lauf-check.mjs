// Ganzer Ablauf mit Begleittier in der echten Seite: node scripts/checks/tier-lauf-check.mjs <Bilderordner> [Adresse] [gast|rad|konten]
//   gast    ohne Konto: wählen (alle Felle), laufen, Pause, mitten im Training neu laden, weiterlaufen, beenden
//   rad     ohne Konto: Hund, Lama, Giraffe und Elefant am Rad
//   konten  mit zwei Testkonten auf dem echten Projekt: dazu Zuschauer, Freund auf derselben Strecke, zweiter Bildschirm. Nur nach Absprache. Die Konten werden am Ende gelöscht, auch nach einem Fehler; was übrig bleibt, steht am Schluss
// Abgelesen wird data-tiere an .world .mapbox, das World.tsx nur im Entwicklungsserver schreibt: Name/Art/Fell/Name des Tiers/Leine/Zustand/Lage/Sicht. Namen der Knöpfe kommen aus tierwahl.ts, damit sie nie veralten
import { mkdirSync } from 'node:fs';
import { chromium } from 'playwright-core';
import { ART_NAME, BAENDER, LAMAFARBEN, RASSEN } from '../../src/lib/tierwahl.ts';
import { mock } from '../mock.mjs';
import { bildplatz } from '../schlange.mjs';

const [out, url = 'http://localhost:4190', art = 'gast'] = process.argv.slice(2), ARTEN = ['gast', 'rad', 'konten'];
if (!out || !ARTEN.includes(art)) { console.error('Aufruf: node scripts/checks/tier-lauf-check.mjs <Bilderordner> [Adresse] [gast|rad|konten]'); process.exit(2); }
if (art === 'konten') process.env.BILD_LANG ??= '1'; // die Zeitgrenze am Bildplatz würde sonst mitten im Lauf abbrechen und Testkonten stehen lassen
mkdirSync(out, { recursive: true });

let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const tag = Date.now().toString(36) + Math.random().toString(36).slice(2, 5), pw = 'Test-' + crypto.randomUUID(), konten = new Map(), STRECKE = 'c.bastei';
const band = n => BAENDER.find(b => b.name === n).farbe, fellName = (tier, id) => (tier === 'hund' ? RASSEN[0].farben : LAMAFARBEN).find(f => f.id === id).name;
await bildplatz();
const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=4096'] });

// ---------- Handgriffe ----------
const open = async (n, kind, w = 1440, h = 900) => {
  const c = await b.newContext({ viewport: { width: w, height: h } });
  if (kind) await c.addInitScript(mock, kind); else await c.addInitScript(() => Object.defineProperty(navigator, 'bluetooth', { value: undefined, configurable: true }));
  await c.routeWebSocket(/localhost:4190/, () => {}); // andere Helfer ändern Dateien: nicht mitten im Training neu laden
  const p = await c.newPage(); p.setDefaultTimeout(30000);
  p.on('pageerror', e => ok('Seitenfehler ' + n, false, e.message.slice(0, 200)));
  p.on('crash', () => ok('Seite abgestürzt ' + n, false, 'der Prozess der Seite ist weg, meist zu wenig Speicher'));
  p.on('console', m => { if (/permission|insufficient/i.test(m.text())) ok('Datenbank lehnt etwas ab ' + n, false, m.text().slice(0, 200)); if (/CONTEXT_LOST|context lost/i.test(m.text())) ok('Grafikspeicher verloren ' + n, false, m.text().slice(0, 160)); });
  return p;
};
const big = (p, n) => p.getByRole('button', { name: n, exact: true }), bild = (p, n) => p.screenshot({ path: `${out}/${n}.png`, timeout: 60000 });
const ansicht = (p, n) => p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: n, exact: true }).click(), karte = p => ansicht(p, 'Karte');
const welt = async p => { await ansicht(p, 'Welt'); await p.locator('.world[data-ready]').waitFor({ timeout: 170000 }); };
const tiere = p => p.locator('.world .mapbox').first().getAttribute('data-tiere', { timeout: 5000 }).then(x => x ?? '', () => '(keine Welt)');
const warte = (p, re, ms = 60000) => p.waitForFunction(r => new RegExp(r).test(document.querySelector('.world .mapbox')?.dataset.tiere ?? ''), re.source, { timeout: ms, polling: 500 }).then(() => true, () => false);
const sieht = async (p, n, re, ms) => ok(n, await warte(p, re, ms), await tiere(p));
const speicher = p => p.evaluate(() => Math.round((performance.memory?.usedJSHeapSize ?? 0) / 2 ** 20)).catch(() => -1);
const wahl = async (p, tier, fell, leine, name) => {
  await p.getByRole('checkbox', { name: /Mit Tier unterwegs/ }).check(); await p.getByRole('group', { name: 'Tier', exact: true }).getByRole('button', { name: ART_NAME[tier], exact: true }).click();
  if (fell) await p.getByRole('group', { name: 'Fell', exact: true }).getByRole('button', { name: fellName(tier, fell), exact: true }).click();
  await p.getByRole('group', { name: 'Farbe der Leine' }).getByRole('button', { name: leine, exact: true }).click(); if (name) await p.getByLabel(/Name, wenn du magst/).fill(name);
};
const los = async (p, gerät, knopf) => { await big(p, 'Verbinden').first().click(); await p.getByText(gerät).first().waitFor(); await big(p, knopf).click(); await p.locator('.cockpit').waitFor(); };
const ende = async p => { await big(p, 'Beenden').click(); await big(p, 'Wirklich beenden?').click(); await p.getByRole('heading', { name: /Training beendet|Geschafft/ }).waitFor(); };
const teil = async (n, f, p) => { console.log('--', n); try { await f(); } catch (e) { ok(n, false, e.message.split('\n').slice(0, 3).join(' ').slice(0, 400)); if (p) await bild(p, 'fehler-' + n.replace(/\W+/g, '-').toLowerCase()).catch(() => {}); } };

// ---------- Bausteine, die mit und ohne Konto gleich laufen ----------
const HUND = new RegExp(`hund.labrador-schwarz.Bello.${band('Blau')}`), mit = z => new RegExp(HUND.source + '.(' + z + ')');
const laufen = p => teil('Laufen mit Hund', async () => {
  await p.goto(`${url}/fahren?strecke=${STRECKE}`); await wahl(p, 'hund', 'schwarz', 'Blau', 'Bello'); await los(p, 'BAND-TEST', 'Loslaufen'); await welt(p); await p.evaluate(() => window.__hand(5));
  await sieht(p, 'Hund läuft in der Welt mit', mit('Schritt|Trab')); await p.waitForTimeout(5000); await bild(p, '1-laufen');
  await big(p, 'Pause').click(); await sieht(p, 'In der Pause sitzt er', mit('Sitzen'), 25000); await bild(p, '2-pause');
  await big(p, 'Weiter').click(); await p.evaluate(() => window.__hand(5)); await sieht(p, 'Danach geht er weiter', mit('Schritt|Trab'), 25000); console.log('       Speicher', await speicher(p), 'MB');
}, p);
/** Neu laden, während die Welt offen ist und das Band läuft: genau hier stürzte die Seite beim letzten Lauf ab */
const neuLaden = p => teil('Neu laden mittendrin', async () => {
  const strecke = () => p.evaluate(() => +(document.querySelector('.mini')?.dataset.d ?? -1)), vor = await strecke(); await p.waitForTimeout(6000); /* das Zwischenlager schreibt alle paar Sekunden */
  await p.reload({ waitUntil: 'load', timeout: 60000 }); await p.getByRole('heading', { name: 'Weiterlaufen?' }).waitFor(); await p.evaluate(() => window.__hand(5));
  await big(p, 'Verbinden').first().click(); await p.getByText('BAND-TEST').first().waitFor(); await big(p, 'Weiterlaufen').click(); await p.locator('.cockpit').waitFor();
  if (!await p.locator('.world').count()) await ansicht(p, 'Welt'); await p.locator('.world[data-ready]').waitFor({ timeout: 170000 });
  await sieht(p, 'Nach dem Neuladen ist derselbe Hund da', mit('Schritt|Trab|Stehen|Sitzen')); const nach = await strecke(); ok('Die Strecke geht an derselben Stelle weiter', nach >= vor - 25, `${vor} m vorher, ${nach} m nachher`); await p.waitForTimeout(2000); await bild(p, '5-neugeladen'); console.log('       Speicher', await speicher(p), 'MB');
}, p);

if (art === 'gast') {
  const A = await open('Gast', 'run');
  await teil('Auswahl', async () => {
    await A.goto(`${url}/fahren?strecke=${STRECKE}`); await wahl(A, 'lama', 'creme', 'Rot', 'Paco'); const felle = A.getByRole('group', { name: 'Fell', exact: true }).getByRole('button'); ok('Alle Lamafelle stehen zur Wahl', await felle.count() === LAMAFARBEN.length, String(await felle.count()));
    for (const f of LAMAFARBEN) { await felle.getByText(f.name, { exact: true }).click(); if (!await big(A.getByRole('group', { name: 'Fell', exact: true }), f.name).evaluate(e => e.getAttribute('aria-pressed') === 'true' && e.querySelector('img').complete)) await A.waitForTimeout(800); const z = await big(A.getByRole('group', { name: 'Fell', exact: true }), f.name).evaluate(e => [e.getAttribute('aria-pressed'), e.querySelector('img').naturalWidth]); if (z[0] !== 'true' || !z[1]) ok('Fell ' + f.name, false, z.join()); }
    for (const w of [1200, 390]) { await A.setViewportSize({ width: w, height: 900 }); await A.waitForTimeout(500); ok(`Auswahl passt bei ${w} Punkten Breite`, await A.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('.pet button')].every(e => e.scrollWidth <= e.clientWidth + 1))); await A.locator('.pet').screenshot({ path: `${out}/0-auswahl-${w}.png` }); } await A.setViewportSize({ width: 1440, height: 900 });
  }, A);
  await laufen(A); await neuLaden(A); await teil('Beenden', () => ende(A), A); await A.context().close();
}

if (art === 'rad') for (const [tier, fell, nr] of [['hund', 'gelb', 7], ['lama', 'vornweissbraun', 8], ['giraffe', null, 9], ['elefant', null, 10]]) { // je Tier ein frischer Browser: sonst fragt die Seite erst, ob man weiterfahren will
  const R = await open('Rad', 'bike'); await teil('Rad mit ' + ART_NAME[tier], async () => { await R.goto(url + '/fahren?strecke=c.stelvio'); await wahl(R, tier, fell, 'Orange', ''); await los(R, 'KICKR TEST', 'Losfahren'); await R.evaluate(() => { window.__bike.w = 260; window.__bike.v = 14; }); await welt(R); await sieht(R, 'Rad mit ' + ART_NAME[tier], new RegExp(`${tier}.*(Schritt|Trab|Galopp)`)); await R.waitForTimeout(4000); await bild(R, `${nr}-rad-${tier}`); await ende(R); }, R); await R.context().close();
}

if (art === 'konten') {
  const mail = n => `e2e-${n.toLowerCase()}-${tag}@example.com`;
  const anlegen = async (p, n) => { await p.goto(url + '/anmelden'); await big(p, 'Neues Konto anlegen').click(); await p.getByLabel('Name', { exact: true }).fill('Test ' + n); await p.getByLabel('Benutzername').fill(`e2e_${n.toLowerCase()}_${tag}`); await p.getByLabel('E-Mail').fill(mail(n)); await p.getByLabel('Passwort').fill(pw); konten.set(n, p); await big(p, 'Konto anlegen').click(); await p.locator('.today').waitFor(); };
  /** Löscht ein Testkonto. Ist seine Seite abgestürzt oder hängt sie, geht es mit einer frischen Anmeldung */
  const weg = async n => {
    let p = konten.get(n); if (!p) return; const versuch = async frisch => {
      if (frisch) { await p.context().close().catch(() => {}); p = await open(n + ' (Aufräumen)', null); await p.goto(url + '/anmelden'); await p.getByLabel('E-Mail').fill(mail(n)); await p.getByLabel('Passwort').fill(pw); await p.locator('main').getByRole('button', { name: 'Anmelden', exact: true }).click(); await p.locator('.today').waitFor(); }
      await p.goto(url + '/einstellungen'); await big(p, 'Konto löschen').click(); await p.getByLabel('Passwort zur Bestätigung').fill(pw); await big(p, 'Konto endgültig löschen').click(); await p.locator('text=Melde dich an').waitFor(); };
    await versuch(false).catch(() => versuch(true)); konten.delete(n); ok('Testkonto gelöscht: ' + n, true); await p.context().close().catch(() => {});
  };
  let P = null; const A = await open('Anna', 'run'), B = await open('Ben', 'run');
  try {
    await teil('Konten', async () => { await anlegen(A, 'Anna'); await anlegen(B, 'Ben'); await B.goto(url + '/freunde'); await B.getByLabel('Benutzername').fill('e2e_anna_' + tag); await big(B, 'Suchen').click(); await big(B, 'Anfrage senden').click(); await A.goto(url + '/freunde'); await big(A, 'Annehmen').click(); await big(B, 'Freund entfernen').first().waitFor(); }, A);
    await laufen(A); await karte(A).catch(() => {}); // nur eine 3D-Welt zugleich, sonst reicht der Speicher nicht
    await teil('Zuschauer', async () => { await B.goto(url + '/live'); await B.locator('.watch').waitFor({ timeout: 60000 }); await welt(B); await sieht(B, 'Zuschauer sieht den Hund', mit('Schritt|Trab')); await B.waitForTimeout(4000); await bild(B, '3-zuschauer'); await karte(B); }, B);
    await teil('Freund auf derselben Strecke', async () => {
      await B.goto(`${url}/fahren?strecke=${STRECKE}`); await wahl(B, 'lama', 'sattel', 'Rot', ''); await los(B, 'BAND-TEST', 'Loslaufen'); await B.evaluate(() => window.__hand(11)); await welt(B); await sieht(B, 'Ben sieht sein Lama und Annas Hund', new RegExp(`(?=.*lama.sattel)(?=.*${HUND.source})`));
      await B.waitForFunction(() => { const m = document.querySelector('.wgaps')?.innerText.match(/(\d+) m/); return m && +m[1] < 14; }, null, { timeout: 170000, polling: 500 }).catch(() => {}); await B.evaluate(() => window.__hand(5.6)); await B.waitForTimeout(2500); await bild(B, '4-freund'); console.log('       Abstand', (await B.locator('.wgaps').innerText().catch(() => '')).replace(/\s+/g, ' '), await tiere(B)); await karte(B); await ende(B);
    }, B);
    await teil('Konto Ben aufräumen', () => weg('Ben'), B);
    await teil('Welt wieder öffnen', () => welt(A), A); await neuLaden(A); await karte(A).catch(() => {});
    await teil('Zweiter Bildschirm', async () => {
      P = await open('PC', null, 1600, 900); await P.goto(url + '/anmelden'); await P.getByLabel('E-Mail').fill(mail('Anna')); await P.getByLabel('Passwort').fill(pw); await P.locator('main').getByRole('button', { name: 'Anmelden', exact: true }).click(); await P.locator('.today').waitFor();
      await P.goto(url + '/fahren'); await P.locator('.pet').waitFor(); await P.waitForTimeout(2500); ok('Wahl gilt auf jedem Gerät', await P.getByRole('checkbox', { name: /Mit Tier unterwegs/ }).isChecked() && await P.getByLabel(/Name, wenn du magst/).inputValue() === 'Bello');
      await P.goto(url + '/bildschirm'); await P.locator('.cockpit.mirror').waitFor(); await welt(P); await sieht(P, 'PC über die Brücke zeigt den Hund', mit('Schritt|Trab')); await bild(P, '6-bruecke'); await big(A, 'Pause').click(); await sieht(P, 'Pause: auch dort sitzt er', mit('Sitzen'), 30000); await ende(A); await P.getByRole('heading', { name: 'Training beendet' }).waitFor();
    }, P ?? A);
  } finally { await P?.context().close().catch(() => {}); for (const n of [...konten.keys()]) await weg(n).catch(e => ok('Testkonto gelöscht: ' + n, false, `${mail(n)} steht noch: ${e.message.slice(0, 160)}`)); }
}
console.log(bad ? `${bad} Fehler` : 'alles ok'); await Promise.race([b.close(), new Promise(r => setTimeout(r, 15000))]); process.exit(bad ? 1 : 0);

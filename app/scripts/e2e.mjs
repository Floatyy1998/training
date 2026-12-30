// Durchlauf mit zwei echten Konten und nachgebautem Bluetooth-Gerät. Konten werden am Ende gelöscht.
// node scripts/e2e.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { mock } from './mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179', tag = Date.now().toString(36) + Math.random().toString(36).slice(2, 5), pw = 'Test-' + crypto.randomUUID();
let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log(c ? 'ok    ' : 'FALSCH', n, x); };
const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const errs = [], open = async kind => { const c = await b.newContext({ viewport: { width: 1360, height: 860 } }); if (kind) await c.addInitScript(mock, kind); const p = await c.newPage(); p.setDefaultTimeout(12000); p.on('pageerror', e => errs.push(e.message)); p.on('response', r => r.status() >= 400 && errs.push(r.status() + ' ' + r.url().split('?')[0].slice(0, 160))); p.on('console', m => m.type() === 'error' && errs.push(m.text().slice(0, 200))); return p; };
const shot = (p, n, full) => p.screenshot({ path: `${out}/${n}.png`, fullPage: !!full });
const signUp = async (p, n) => { await p.goto(url + '/anmelden'); await p.getByRole('button', { name: 'Neues Konto anlegen' }).click(); await p.getByLabel('Name', { exact: true }).fill('Test ' + n); await p.getByLabel('Benutzername').fill(`e2e_${n}_${tag}`.toLowerCase()); await p.getByLabel('E-Mail').fill(`e2e-${n}-${tag}@example.com`.toLowerCase()); await p.getByLabel('Passwort').fill(pw); await p.getByRole('button', { name: 'Konto anlegen' }).click(); await p.locator('.today').waitFor(); };
const remove = async p => { await p.goto(url + '/einstellungen'); await p.getByRole('button', { name: 'Konto löschen' }).click(); await p.getByLabel('Passwort zur Bestätigung').fill(pw); await p.getByRole('button', { name: 'Konto endgültig löschen' }).click(); await p.locator('text=Melde dich an').waitFor(); };
const run = async () => { // Laufband, ohne Konto
  const p = await open('run'); await p.goto(url + '/fahren?strecke=c.centralpark'); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/^(MRK|BAND)-TEST$/).waitFor();
  await p.getByLabel(/Neigung automatisch/).check(); await p.getByRole('button', { name: 'Loslaufen' }).click(); await p.waitForTimeout(16000);
  const s = await p.evaluate(() => window.__sent); ok('Laufband: ein Start, Tempo nie über 3 km/h', s.filter(x => x[0] === 7).length === 1 && s.some(x => x[0] === 2) && s.every(x => x[0] !== 2 || (x[1] | x[2] << 8) <= 300) && !s.some(x => x[0] === 8), JSON.stringify(s)); await shot(p, 'e2e-lauf');
};
const pair = async () => {
  const [A, B] = await Promise.all([open('bike'), open()]); await Promise.all([signUp(A, 'Anna'), signUp(B, 'Ben')]);
  try {
    await B.goto(url + '/freunde'); await B.getByLabel('Benutzername').fill(`e2e_anna_${tag}`); await B.getByRole('button', { name: 'Suchen' }).click(); await B.getByRole('button', { name: 'Anfrage senden' }).click();
    await A.goto(url + '/freunde'); await A.getByRole('button', { name: 'Annehmen' }).click(); await B.getByRole('button', { name: 'Freund entfernen' }).first().waitFor(); ok('Freundschaft', true);
    // 250 m mit 4 %
    const gpx = `<?xml version="1.0"?><gpx xmlns="http://www.topografix.com/GPX/1/1"><trk><name>Testhang</name><trkseg>${Array.from({ length: 26 }, (_, i) => `<trkpt lat="${47.5 + i * .00009}" lon="11.1"><ele>${800 + i * .4}</ele></trkpt>`).join('')}</trkseg></trk></gpx>`;
    await A.goto(url + '/strecken'); await A.locator('input[type=file]').setInputFiles({ name: 'hang.gpx', mimeType: 'application/gpx+xml', buffer: Buffer.from(gpx) });
    ok('GPX-Name gelesen', await A.getByLabel('Name').inputValue() === 'Testhang'); await A.getByRole('button', { name: 'Freunde', exact: true }).click(); await shot(A, 'e2e-upload'); await A.getByRole('button', { name: 'Strecke speichern' }).click(); await A.getByRole('link', { name: 'Strecke fahren' }).click();
    await A.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await A.getByText('KICKR TEST', { exact: true }).waitFor(); ok('Verbindet nach Fehlversuch', true);
    await A.getByRole('button', { name: 'Losfahren', exact: true }).click(); const t0 = Date.now(); await B.goto(url + '/live'); await B.getByText('Testhang', { exact: true }).first().waitFor({ timeout: 30000 }); console.log('       live sichtbar nach', Date.now() - t0, 'ms'); await B.waitForTimeout(2500); ok('Ben sieht Anna live', await B.locator('.pin').count() === 1); await shot(B, 'e2e-live'); await shot(A, 'e2e-fahrt');
    await A.evaluate(() => window.__drop()); await A.getByText(/Die Zeit steht/).waitFor(); await A.getByText(/Die Zeit steht/).waitFor({ state: 'hidden' }); ok('Verbindet nach Abriss von selbst', true);
    await A.getByRole('heading', { name: 'Geschafft!' }).waitFor({ timeout: 60000 }); const s = await A.evaluate(() => window.__sent), g = s.filter(x => x[0] === 0x11).map(x => (x[3] | x[4] << 8) << 16 >> 16);
    ok('Trainer bekommt 4 %, am Ende 0', g.some(x => x >= 380 && x <= 420) && g.at(-1) === 0, JSON.stringify(g)); await shot(A, 'e2e-geschafft');
    await A.getByRole('button', { name: 'Training speichern' }).click(); await A.getByRole('heading', { name: 'Testhang' }).waitFor(); await A.waitForTimeout(2500); await shot(A, 'e2e-training', true);
    await B.goto(url + '/'); await B.getByRole('button', { name: 'Respekt geben' }).click(); await B.getByText('Testhang').first().click(); await B.getByLabel('Dein Kommentar').fill('Stark gefahren'); await B.getByRole('button', { name: 'Senden' }).click(); await A.locator('.comments').getByText('Stark gefahren').waitFor(); ok('Kommentar kommt an', true);
    await A.goto(url + '/'); await A.locator('.act').waitFor(); await A.waitForTimeout(1500); ok('Respekt gezählt', (await A.locator('.act .kudos b').first().textContent()) === '1'); await shot(A, 'e2e-start', true);
    await A.goto(url + '/sportler/' + (await A.locator('.act a.who').getAttribute('href')).split('/').pop()); await A.getByText('Gipfelsammlung').waitFor(); await A.waitForTimeout(800); await shot(A, 'e2e-profil', true);
    await A.goto(url + '/strecken'); await A.locator('.rcard', { hasText: 'Testhang' }).click(); await A.locator('.rank li').waitFor(); ok('Bestzeit eingetragen', true); await A.getByRole('link', { name: 'Strecke fahren' }).click(); await A.getByLabel('Gegen wen?').selectOption({ index: 1 }); ok('Geist wählbar', true);
    await A.goto(url + '/trainings/eigenes'); await A.getByLabel('Name').fill('Mein Plan'); await A.getByRole('button', { name: 'Sprints' }).click(); await A.waitForTimeout(1600); await A.reload(); await A.locator('.blocks li').first().waitFor(); await A.waitForTimeout(800); ok('Eigenes Training wird nicht gespeichert', await A.locator('.blocks>li').count() === 2, String(await A.locator('.blocks>li').count()));
    // Freie Fahrt ohne Strecke: Ben sieht sie in der Liste, nach dem Beenden verschwindet sie
    await A.goto(url + '/fahren'); await A.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await A.getByText('KICKR TEST', { exact: true }).waitFor(); await A.getByRole('button', { name: 'Losfahren', exact: true }).click();
    const t1 = Date.now(); await B.goto(url + '/live'); await B.getByText(/Freie Fahrt/).waitFor({ timeout: 30000 }); console.log('       freie Fahrt sichtbar nach', Date.now() - t1, 'ms'); await A.waitForTimeout(7000);
    await A.getByRole('button', { name: 'Beenden' }).click(); await A.getByRole('button', { name: 'Wirklich beenden?' }).click(); await B.getByText(/Freie Fahrt/).waitFor({ state: 'hidden' }); ok('Freie Fahrt erscheint und verschwindet', true);
  } catch (e) { ok('Ablauf', false, e.message.slice(0, 500)); await shot(A, 'e2e-fehler-a').catch(() => {}); await shot(B, 'e2e-fehler-b').catch(() => {}); }
  const gone = await Promise.allSettled([remove(A), remove(B)]); ok('Konten samt Daten gelöscht', gone.every(x => x.status === 'fulfilled'), gone.map(x => x.reason?.message?.slice(0, 300) ?? '').join(' '));
};
await Promise.all([run().catch(e => ok('Laufband', false, e.message.slice(0, 300))), pair()]); await b.close();
console.log('Konsole:', [...new Set(errs)].join('\n') || 'keine Fehler'); process.exit(bad ? 1 : 0);

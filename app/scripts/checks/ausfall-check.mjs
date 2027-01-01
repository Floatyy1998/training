// Startet die 3D-Welt auch, wenn etwas fehlt? Sperrt der Reihe nach eigene Dateien und fremde Dienste und prüft, dass trotzdem Boden, Figur und Rad zu sehen sind.
// node scripts/checks/ausfall-check.mjs <Bilderordner> [Adresse] [Fälle, mit Komma] [Grafikstufe]. 404: Datei fehlt. seite: der Server antwortet mit der Startseite (so macht es unser Hosting). stumm: es kommt nie eine Antwort
import { chromium } from 'playwright-core'; import { mock } from '../mock.mjs'; import { bildplatz } from '../schlange.mjs';
const H = '(\\.[\\w-]{8})?', F = {
  bausatz: { sperre: [new RegExp(`/models/bau/venedig${H}\\.json`)], art: '404', kits: k => k.length > 0 && !k.split(' ').includes('venedig') },
  teile: { sperre: [new RegExp(`/models/bau/venedig[a-z_]*${H}\\.glb`)], art: 'seite' },
  fassade: { sperre: [/\/models\/bau\/venedig[\w.-]*\.webp/], art: '404' },
  verzeichnis: { sperre: [new RegExp(`/models/bau/index${H}\\.json`)], art: 'seite' },
  pflanzen: { sperre: [/\/models\/flora\//], art: 'seite' },
  mensch: { sperre: [/\/models\/(people|leute|figur|mensch)[\w/.-]*body_/, /\/body_[mf]/], art: '404' },
  oberflaechen: { sperre: [/\/world\/[\w/.-]+\.webp/], art: 'seite' },
  /* Ohne Karte keine Welt: das Ladebild bleibt mit einer Meldung, und sobald der Dienst wieder antwortet, erscheint die Welt */
  karte: { sperre: [/openfreemap\.org\/.*\.pbf/], art: '404', karte: true },
  kartedienst: { sperre: [/openfreemap\.org/], art: 'stumm', karte: true },
  hoehen: { sperre: [/elevation-tiles-prod/], art: '404' },
  hoehendienst: { sperre: [/elevation-tiles-prod/], art: 'stumm' },
  luftbild: { sperre: [/maps\.eox\.at/], art: 'stumm' },
  einmalkaputt: { sperre: [/openfreemap\.org\/.*\.pbf/], art: '500', mal: 2 },
  /* Alle Fäden der Welt sind taub: Kein einziger liefert Boden. Die Seite legt selbst eine Fläche unter die Strecke, nach höchstens 26 s steht ein Bild mit Figur und Rad */
  faden: { sperre: [/world\.worker[\w.-]*\.(js|ts)/], art: 'taub', bis: 26000 },
};
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179', faelle = (process.argv[4] ?? Object.keys(F).join()).split(','), stufe = process.argv[5] ?? '1'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(5400000); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
try { for (const name of faelle) {
  const f = F[name], c = await b.newContext({ viewport: { width: 1100, height: 700 } }); await c.addInitScript(mock, 'bike'); await c.addInitScript(v => { try { localStorage.setItem('welt.grafik', v); } catch { /* gesperrt */ } }, stufe); await c.routeWebSocket(/localhost:41\d\d/, () => { });
  let zahl = 0, zu = true; await c.route(u => f.sperre.some(r => r.test(u.href)), async r => { if (!zu) return r.continue(); zahl++; if (f.mal && zahl > f.mal) return r.continue(); if (f.art === 'stumm') return; if (f.art === 'taub') return r.fulfill({ status: 200, contentType: 'text/javascript; charset=utf-8', body: 'self.onmessage = () => {};' }); if (f.art === 'seite') return r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: '<!doctype html><title>Rampe</title>' }); return r.fulfill({ status: +f.art, body: '' }); });
  const p = await c.newPage(), errs = [], gemeldet = new Map(); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { const t = m.text(); if (/^Fehlt, es geht ohne weiter/.test(t)) { const k = t.split(' ').slice(5, 8).join(' '); gemeldet.set(k, (gemeldet.get(k) ?? 0) + 1); } if (/GL_INVALID|INVALID_OPERATION|Mismatch between texture/.test(t)) errs.push('Grafikkarte: ' + t.slice(0, 160)); });
  try { await p.goto(`${url}/fahren?strecke=c.venedig`); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: 'Welt' }).click(); const t = Date.now(), box = p.locator('.world .mapbox');
    if (name === 'hoehendienst') { await p.waitForTimeout(6000); await p.screenshot({ path: `${out}/ausfall-ladebild.png` }); }
    if (f.karte) { const text = p.getByText('Der Kartendienst antwortet gerade nicht. Sobald er wieder da ist, erscheint die 3D-Welt.'), sagt = await text.waitFor({ timeout: 45000 }).then(() => true, () => false); await p.waitForTimeout(8000); const punkt = await box.evaluate(e => e.dataset.karte), voll = await p.locator('.world[data-ready]').count(); ok(`${name} (${f.art}): das Ladebild bleibt und sagt, warum`, sagt && !voll && punkt === 'stumm', `Meldung ${sagt}, Welt ${voll ? 'zu früh da' : 'noch nicht da'}`); await p.screenshot({ path: `${out}/ausfall-${name}-wartet.png` }); zu = false; }
    let da = true; await p.locator('.world[data-ready]').waitFor({ timeout: 90000 }).catch(() => { da = false; }); const nach = Date.now() - t; await p.waitForTimeout(2500); const d = await box.evaluate(e => ({ start: e.dataset.start, wartet: e.dataset.wartet, kits: e.dataset.kits ?? '', calls: +e.dataset.calls }));
    ok(`${name} (${f.art}): die Welt startet`, da && zahl > 0, `nach ${(nach / 1000).toFixed(1)} s, ${zahl} Anfragen gesperrt, Bausätze [${d.kits}], ${d.calls} Aufrufe${da ? '' : ', wartet auf ' + d.wartet}`); console.log('       Zeiten', d.start);
    if (f.bis) ok(`${name}: das Bild steht nach höchstens ${f.bis / 1000} s, auf der Fläche der Seite`, da && nach <= f.bis && /Notboden/.test(d.start ?? ''), `nach ${(nach / 1000).toFixed(1)} s`);
    if (f.kits) ok(`${name}: Häuser aus einem anderen Bausatz`, f.kits(d.kits), d.kits); ok(`${name}: keine Fehler`, !errs.length, errs.slice(0, 3).join(' | ')); const oft = [...gemeldet].filter(q => q[1] > 3); ok(`${name}: jede fehlende Datei nur einmal je Faden gemeldet`, !oft.length, oft.map(q => q.join(' ')).join(', '));
    await p.screenshot({ path: `${out}/ausfall-${name}.png` });
  } catch (e) { ok('Ablauf ' + name, false, e.message.slice(0, 300)); await p.screenshot({ path: `${out}/ausfall-fehler-${name}.png` }).catch(() => { }); }
  await c.unrouteAll({ behavior: 'ignoreErrors' }).catch(() => { }); await c.close();
} } finally { await b.close(); }
process.exit(bad ? 1 : 0);

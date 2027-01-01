// Filmstreifen aus der 3D-Welt: fährt ein Stück Strecke ab und hält alle halbe Sekunde ein Bild fest,
// damit man aufpoppende Kacheln, flackernde Schatten, springende Detailstufen und eine ruckelnde Kamera sieht.
//   node scripts/welt/welt-film.mjs <Bilderordner> <Adresse> <Strecke> <Startmeter> <Sekunden> [--tier N] [--kamera Name] [--tempo km/h] [--size BxH] [--ungebremst] [--ganz]
//   Kamera wie beim Rundgang (Hinten, Weit, Seite, Von_vorn, Drohne, Aus_deinen_Augen oder Drehung/Abstand/Höhe). Tempo ohne Angabe: Rad 30, Lauf 11 km/h.
//   Ergebnis: <Bilderordner>/bild/f-000.jpg …, streifen-<n>.jpg (je 8 Bilder), bildzeiten.txt (jedes Bild, langsame über 33 ms markiert), film.json
// Bilder, die langsam waren, während gerade ein Foto gemacht wurde, zählen nicht: das Foto selbst hält die Seite kurz an.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { bogen, flag, frei, lies, oeffne, starte, stelle, zahl } from './welt-rundgang.mjs';

const [out, url, route, start = '0', secs = '12'] = frei(), tier = flag('tier') === null ? null : +flag('tier'), cam = flag('kamera', 'Hinten'), [w, h] = flag('size', '1600x900').split('x').map(Number);
if (!out || !url || !route) { console.log('Aufruf: node scripts/welt/welt-film.mjs <Bilderordner> <Adresse> <Strecke> <Startmeter> <Sekunden> [--tier N] [--kamera Name] [--tempo km/h] [--size BxH] [--ungebremst]'); process.exit(2); }
const sport = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')).find(c => c.id === route)?.sport, kmh = +flag('tempo', sport === 'run' ? 11 : 30), LANGSAM = 33.4, TAKT = 500;
mkdirSync(`${out}/bild`, { recursive: true });
const browser = await starte(); let v = null, bad = 0;
const wache = setTimeout(() => { console.log('ABBRUCH: Gesamtzeit überschritten'); browser.close().finally(() => process.exit(3)); }, (+secs + 90) * 1000);
try {
  v = await oeffne(browser, url, route, { w, h, tier }); const ruhe = await stelle(v, +start, cam); await v.p.waitForTimeout(2500);
  // Die Fahrt: je Bild die Stelle weiterschieben und die Bildzeit festhalten
  const t0 = await v.p.evaluate(({ start, v }) => { const e = document.querySelector('.world .mapbox'), F = window.__film = { t0: performance.now(), frames: [], stop: false }; let last = 0;
    const f = t => { if (F.stop) return; e.dataset.at = String(start + Math.max(0, t - F.t0) / 1000 * v); if (last) F.frames.push([+(t - F.t0).toFixed(1), +(t - last).toFixed(1), Math.round(window.__gl?.last.tris ?? 0), window.__gl?.last.calls ?? 0, +(window.__gl?.last.js ?? 0).toFixed(1)]); last = t; requestAnimationFrame(f); };
    requestAnimationFrame(f); return performance.timeOrigin + F.t0; }, { start: +start, v: kmh / 3.6 });
  const fotos = [], n = Math.floor(+secs * 1000 / TAKT);
  for (let i = 0; i <= n; i++) { const soll = t0 + i * TAKT, warte = soll - Date.now(); if (warte > 0) await v.p.waitForTimeout(warte); const a = Date.now() - t0, datei = `bild/f-${String(i).padStart(3, '0')}.jpg`;
    await v.bild.screenshot({ path: `${out}/${datei}`, type: 'jpeg', quality: 82 }); const d = await lies(v); fotos.push({ datei, a, b: Date.now() - t0, d: d.d, kacheln: d.kacheln, sicht: d.sicht }); }
  const frames = await v.p.evaluate(() => { window.__film.stop = true; return window.__film.frames; }), info = await lies(v), errs = v.errs.splice(0);
  // Auswertung: welches Bild war langsam, und lag es am Foto?
  const beimFoto = (t, dt) => fotos.some(f => t > f.a - 25 && t - dt < f.b + 25), Z = frames.map(([t, dt, tris, calls, js]) => ({ t, dt, tris, calls, js, foto: beimFoto(t, dt), langsam: dt > LANGSAM }));
  const echt = Z.filter(z => !z.foto), sort = echt.map(z => z.dt).sort((a, b) => a - b), mitte = sort[sort.length >> 1] ?? 0, p95 = sort[Math.floor(sort.length * .95)] ?? 0, lahm = echt.filter(z => z.langsam);
  fotos.forEach((f, i) => { const seit = i ? fotos[i - 1].b : 0, st = echt.filter(z => z.t > seit && z.t <= f.a); f.schlimmstes = st.reduce((m, z) => Math.max(m, z.dt), 0); f.langsam = st.filter(z => z.langsam).length; f.dreiecke = st.length ? Math.round(st.reduce((s, z) => s + z.tris, 0) / st.length) : 0; f.sprung = i > 0 && f.kacheln !== fotos[i - 1].kacheln; });
  writeFileSync(`${out}/bildzeiten.txt`, `# ${route} ab ${start} m, ${secs} s bei ${kmh} km/h, Kamera ${cam}, Stufe ${tier ?? 'auto'}. Spalten: Zeit s | Bildzeit ms | Seitencode ms | Dreiecke | Aufrufe | Marke\n` + Z.map(z => `${(z.t / 1000).toFixed(3)}\t${z.dt.toFixed(1)}\t${z.js.toFixed(1)}\t${z.tris}\t${z.calls}\t${z.foto ? '(Foto)' : z.langsam ? '<<< LANGSAM' : ''}`).join('\n') + '\n');
  const blaetter = [];
  for (let i = 0; i < fotos.length; i += 8) blaetter.push(await bogen(browser, out, `streifen-${i / 8 + 1}`, `${route} ab ${start} m · ${kmh} km/h · Kamera ${cam.replace(/_/g, ' ')} · Stufe ${info.stufe || (tier ?? 'automatisch')} · Bildzeit ${zahl(mitte)} ms, schlechtestes Zwanzigstel ${zahl(p95)} ms, ${lahm.length} langsame Bilder von ${echt.length} · ${url}`,
    fotos.slice(i, i + 8).map(f => ({ datei: f.datei, rot: f.langsam > 0, zeile1: `${zahl(f.a / 1000)} s · ${Math.round(f.d)} m · ${f.kacheln} Kacheln${f.sprung ? ' (geändert)' : ''}`, zeile2: `langsamstes Bild seit dem letzten Foto: ${zahl(f.schlimmstes)} ms${f.langsam ? `, ${f.langsam} über 33 ms` : ''} · ${zahl(f.dreiecke / 1e6, 2)} Mio. Dreiecke` })), { spalten: 4, breite: 600 }));
  const weit = fotos.length > 1 ? fotos[fotos.length - 1].d - fotos[0].d : 0, steht = weit < kmh / 3.6 * +secs * .5;
  writeFileSync(`${out}/film.json`, JSON.stringify({ wann: new Date().toISOString(), adresse: url, strecke: route, start: +start, sekunden: +secs, kmh, kamera: cam, stufe: info.stufe || (tier ?? 'auto'), bereit: v.bereit, ruhe: ruhe.ms,
    zusammen: { bilder: echt.length, mitte, p95, langsam: lahm.length, laengstes: Math.max(0, ...echt.map(z => z.dt)), beimFotoAusgelassen: Z.length - echt.length, gefahren: Math.round(weit) }, langsameBilder: lahm.map(z => ({ t: +(z.t / 1000).toFixed(2), ms: z.dt })), fehler: errs, streifen: blaetter, fotos }, null, 1));
  const gut = !errs.length && !steht; if (!gut) bad++;
  console.log(gut ? (lahm.length ? 'LANGSAM' : 'ok     ') : 'FALSCH ', `${route} ab ${start} m: ${fotos.length} Fotos, ${echt.length} Bilder gewertet, Bildzeit ${zahl(mitte)} ms (schlechtestes Zwanzigstel ${zahl(p95)}, längstes ${zahl(Math.max(0, ...echt.map(z => z.dt)))}), ${lahm.length} über 33 ms, ${Math.round(weit)} m gefahren`, steht ? '· DIE FAHRT STEHT (Strecke zu Ende?)' : '', errs.slice(0, 2).join(' | '));
  if (lahm.length) console.log('        langsam bei', lahm.slice(0, 12).map(z => `${(z.t / 1000).toFixed(1)} s (${z.dt.toFixed(0)} ms)`).join(', '), lahm.length > 12 ? '…' : '');
  for (const b of blaetter) console.log('  ' + b); console.log('  ' + `${out}/bildzeiten.txt`);
} catch (e) { bad++; console.log('FALSCH ', route, 'Film scheitert:', String(e.message).slice(0, 240), (e.errs ?? []).slice(0, 2).join(' | ')); await v?.p.screenshot({ path: `${out}/bild/fehler.png` }).catch(() => {}); }
finally { clearTimeout(wache); await v?.zu(); await browser.close().catch(() => {}); }
process.exit(bad ? 1 : 0);

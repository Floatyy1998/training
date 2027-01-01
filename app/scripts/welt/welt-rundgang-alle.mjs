// Prüft die 3D-Welt auf allen Strecken an je drei Stellen (15, 50 und 85 % der Länge) und schreibt je Stelle Zahlen und ein Bild. Grundlage für die Freigabe je Strecke (src/welt/weltfreigabe.json).
//   node scripts/welt/welt-rundgang-alle.mjs [alle | id,id,…] [--stufe 1] [--neu] [--nur-schlechte] [--aus Ordner] [--url http://localhost:4190]
//   Setzt fort: fertige Stellen aus ergebnis.json werden übersprungen. --neu misst sie noch einmal, --nur-schlechte nur die mit Befund. Am Ende eines Laufs kommen Stellen mit Befund von selbst ein zweites Mal dran, denn andere ändern die Welt währenddessen.
//   Ergebnis: <aus>/ergebnis.json, <aus>/bild/<strecke>-<prozent>.jpg (ab Stufe 2 mit -t<Stufe>), <aus>/lauf.log. Danach: node scripts/welt/welt-rundgang-blatt.mjs
// Ein Kindprogramm nimmt sich einen Platz aus der Bilderschlange und schafft darin nacheinander so viele Strecken, wie in deren Zeitgrenze passen (rund 5), dann stellt sich das nächste hinten an. Nie laufen zwei zugleich.
// Gegenprobe, ob das Werkzeug Fehler überhaupt sieht: STOERE='world\.worker' node scripts/welt/welt-rundgang-alle.mjs florenz --aus <anderer Ordner>
// Für wenige, von Hand gewählte Stellen mit fester Kamera ist scripts/welt/welt-rundgang.mjs da.
import { spawn } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { freemem, getPriority } from 'node:os';
import { fileURLToPath } from 'node:url';
import { at, decode, length } from '../../src/lib/geo.ts';
import { befund } from './welt-rundgang-befund.mjs';

const args = process.argv.slice(2), wert = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args[i + 1]; };
const AUS = wert('aus', (process.env.RAMPE_ARBEIT ?? 'rundgang')), STUFE = +wert('stufe', '1'), URL_ = wert('url', 'http://localhost:4190'), kind = wert('kind', ''), stellen = wert('stellen', '15,50,85').split(',').map(Number); // --stellen 5,30,70,95 prüft andere Stellen
const DATEI = AUS + '/ergebnis.json', lies = () => existsSync(DATEI) ? JSON.parse(readFileSync(DATEI, 'utf8')) : {}, name = (r, p) => `${r}-${p}${STUFE === 1 ? '' : '-t' + STUFE}`;
const merke = (k, v) => { const e = lies(); e[k] = v; writeFileSync(DATEI + '.neu', JSON.stringify(e, null, 1)); renameSync(DATEI + '.neu', DATEI); };
const zeit = () => new Date().toLocaleString('sv-SE'), frei = () => +(freemem() / 2 ** 30).toFixed(1), log = t => { const z = `${zeit()} ${t}`; console.log(z); appendFileSync(AUS + '/lauf.log', z + '\n'); }, ruhe = ms => new Promise(r => setTimeout(r, ms));
const classics = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8'));
mkdirSync(AUS + '/bild', { recursive: true }); mkdirSync(AUS + '/kacheln', { recursive: true });

/** Was die Karte an der Stelle zeigt: Wasser unter dem Weg, ein Haus darauf, Häuser bis 40 m neben den 300 m Weg rundum. Unabhängig vom Quelltext der Welt */
async function karte(track, d) {
  const { VectorTile, classifyRings } = await import('@mapbox/vector-tile'), { PbfReader } = await import('pbf'), N = 2 ** 14, p = at(track, d), M = 40075016 * Math.cos(p.lat * Math.PI / 180) / N;
  const xy = q => [(q.lon + 180) / 360 * N, (1 - Math.asinh(Math.tan(q.lat * Math.PI / 180)) / Math.PI) / 2 * N], ort = xy(p), weg = []; for (let s = Math.max(0, d - 150); s <= Math.min(length(track), d + 150); s += 5) weg.push(xy(at(track, s)));
  const xs = weg.map(q => q[0]), ys = weg.map(q => q[1]), r = 40 / M; let vorlage = '', haeuser = 0, wasser = false, haus = false;
  const innen = (ring, x, y) => { let n = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) if (ring[i].y > y !== ring[j].y > y && x < (ring[j].x - ring[i].x) * (y - ring[i].y) / (ring[j].y - ring[i].y) + ring[i].x) n = !n; return n; };
  for (let x = Math.floor(Math.min(...xs) - r); x <= Math.floor(Math.max(...xs) + r); x++) for (let y = Math.floor(Math.min(...ys) - r); y <= Math.floor(Math.max(...ys) + r); y++) {
    const f = `${AUS}/kacheln/14-${x}-${y}.pbf`; if (!existsSync(f)) { vorlage ||= (await (await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0]; const a = await fetch(vorlage.replace('{z}/{x}/{y}', `14/${x}/${y}`)); if (!a.ok && a.status !== 404) throw new Error('Kartenkachel ' + a.status); writeFileSync(f, a.ok ? Buffer.from(await a.arrayBuffer()) : ''); }
    const t = new VectorTile(new PbfReader(readFileSync(f))), W = t.layers.water, B = t.layers.building;
    if (W) for (let i = 0; i < W.length; i++) { const q = W.feature(i); if (q.type !== 3 || q.properties.brunnel === 'tunnel') continue; const e = W.extent, u = (ort[0] - x) * e, v = (ort[1] - y) * e; let n = 0; for (const g of q.loadGeometry()) if (innen(g, u, v)) n++; if (n % 2) wasser = true; }
    if (B) for (let i = 0; i < B.length; i++) for (const g of classifyRings(B.feature(i).loadGeometry())) { const e = B.extent, ring = g[0], grenze = (r * e) ** 2; let nah = false; if (innen(ring, (ort[0] - x) * e, (ort[1] - y) * e) && !g.slice(1).some(l => innen(l, (ort[0] - x) * e, (ort[1] - y) * e))) haus = true;
      for (const w of weg) { const u = (w[0] - x) * e, v = (w[1] - y) * e; for (let k = 1; k < ring.length && !nah; k++) { const a = ring[k - 1], b = ring[k], dx = b.x - a.x, dy = b.y - a.y, s = Math.max(0, Math.min(1, ((u - a.x) * dx + (v - a.y) * dy) / (dx * dx + dy * dy || 1))); if ((a.x + dx * s - u) ** 2 + (a.y + dy * s - v) ** 2 < grenze) nah = true; } if (nah) break; } if (nah) haeuser++; }
  }
  return { haeuser40: haeuser, wasserKarte: wasser, hausKarte: haus };
}

/** Läuft vor der Seite. Bremst die Bildrate nach dem Laden wie scripts/schlange.mjs, lässt sich zum Messen aber lösen (window.__voll), und merkt sich die Kacheln der Welt */
const vorspann = stufe => {
  try { localStorage.setItem('welt.grafik', stufe); localStorage.setItem('welt.zeit', 'tag'); localStorage.setItem('welt.pruefe', '1'); } catch { /* leere Seite */ }
  window.__welt = o => { window.__w = o; }; let n = 0, steht = false; const raf = window.requestAnimationFrame.bind(window), caf = window.cancelAnimationFrame.bind(window), offen = new Map();
  window.requestAnimationFrame = f => { steht ||= ++n % 10 === 0 && !!document.querySelector('.world[data-ready]'); if (!steht || window.__voll) return raf(f); const id = 1e9 + ++n, z = { t: 0, r: 0 }; offen.set(id, z); z.t = setTimeout(() => { z.r = raf(t => { offen.delete(id); f(t); }); }, 26); return id; };
  window.cancelAnimationFrame = id => { const z = offen.get(id); if (!z) return caf(id); clearTimeout(z.t); if (z.r) caf(z.r); offen.delete(id); };
};

async function kindlauf(auftrag) {
  process.env.FREI = '1'; /* Die Bremse der Schlange lässt sich nicht lösen, unsere schon */ const { bildplatz } = await import('../schlange.mjs'), { chromium } = await import('playwright-core'), { mock } = await import('../mock.mjs'), sharp = (await import('sharp')).default;
  const vor = new Map(); for (const [id, liste] of auftrag) { const track = decode(classics.find(q => q.id === id).pts), len = length(track), umfeld = new Map(); for (const p of liste) umfeld.set(p, await karte(track, len * p / 100).catch(e => ({ karteFehler: e.message.slice(0, 80) }))); vor.set(id, { len, umfeld }); }
  await bildplatz(); const seit = Date.now(), melde = m => new Promise(r => process.send(m, () => r())), b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] }); let weg = false; b.on('disconnected', () => { weg = true; });
  for (const [id, liste] of auftrag) { if (weg) break; if (Date.now() - seit > 240000) break; /* Der Rest stellt sich neu an */ const ram = frei(), prio = getPriority(), { len, umfeld } = vor.get(id), t1 = Date.now(); let c = null; await melde({ los: id }); try {
    c = await b.newContext({ viewport: { width: 1600, height: 900 } }); await c.addInitScript(mock, 'bike'); await c.addInitScript(vorspann, String(STUFE)); await c.routeWebSocket(/localhost:41\d\d/, () => { }); /* andere ändern Dateien: nicht mitten im Bild neu laden */
    if (process.env.STOERE) await c.route(new RegExp(process.env.STOERE), r => r.abort()); /* Gegenprobe: sperrt Dateien, der Rundgang muss das melden */
    const p = await c.newPage(); p.setDefaultTimeout(30000); let fehler = [], seite = [], netz = 0, warn = [];
    p.on('pageerror', e => seite.push(e.message.slice(0, 200))); p.on('console', m => { const t = m.text(); if (/GL_INVALID|INVALID_OPERATION|Mismatch between texture/.test(t)) fehler.push('Grafikkarte: ' + t.slice(0, 180)); else if (/^Packbild/.test(t)) warn.push(t.slice(0, 160)); else if (m.type() === 'error') { if (/geopf|wmts|tile|Failed to load resource/i.test(t)) netz++; else fehler.push(t.slice(0, 200)); } });
    p.on('response', a => { if (a.status() >= 400 && a.url().startsWith(URL_)) fehler.push(`fehlt (${a.status()}): ${a.url().slice(URL_.length, URL_.length + 120)}`); });
    await p.goto(`${URL_}/fahren?strecke=c.${id}`); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: 'Welt' }).click();
    // Nur die Welt, über das ganze Fenster. Die Vorführung läuft achtmal so schnell und wäre auf kurzen Strecken vorbei, bevor die dritte Stelle steht: anhalten
    await p.addStyleTag({ content: '.scene{position:fixed!important;inset:0!important;z-index:9999!important} .scene>*:not(.world),.world>*:not(.mapbox):not(canvas){visibility:hidden!important}' }); await p.getByRole('button', { name: 'Pause', exact: true }).evaluate(e => e.click());
    const w = p.locator('.world .mapbox'), stand = () => w.evaluate(e => ({ ...e.dataset, da: !!document.querySelector('.world[data-ready]'), chunks: Object.entries([...(window.__w?.chunks?.values() ?? [])].reduce((s, c) => { const k = c.kind + ' ' + c.state; s[k] = (s[k] ?? 0) + 1; return s; }, {})) }));
    await w.waitFor({ state: 'attached' }); let erste = true;
    for (const proz of liste) {
      const d = Math.round(len * proz / 100), t = Date.now(), bis = t + (erste ? 150000 : 90000); let still = 0, s = null, bereit = null; await w.evaluate((e, v) => { e.dataset.at = v; }, String(d));
      while (Date.now() < bis) { await ruhe(700); if (!await w.count()) break; /* Die Welt hat aufgegeben, die Seite zeigt die Karte */ s = await stand(); if (s.da && Math.abs(+s.d - d) < 3 && +s.tiles > 0) { bereit ??= Date.now() - t; if (++still >= 3) break; } else { still = 0; bereit = null; } }
      const erg = { strecke: id, stelle: proz, meter: d, stufe: STUFE, wann: zeit(), start: erste ? 'neu' : 'sprung', bereitMs: bereit, ...umfeld.get(proz), ram, prio };
      if (s) { await w.evaluate(() => { window.__voll = true; }).catch(() => { }); const f = []; for (let i = 0; i < 3; i++) { await ruhe(1600); f.push(await stand().catch(() => null)); } const g = f.filter(Boolean).sort((x, y) => x.fps - y.fps); s = g[g.length >> 1] ?? s; await w.evaluate(() => { window.__voll = false; }).catch(() => { }); }
      if (s) { const k = Object.fromEntries(s.chunks), summe = (art, st) => Object.entries(k).filter(([q]) => (!art || q.startsWith(art)) && (!st || q.endsWith(st))).reduce((a, q) => a + q[1], 0); let schicht = {}; try { schicht = JSON.parse(s.schichten ?? '{}'); } catch { /* noch keine Zählung */ }
        const bruecken = (s.bridges ?? '').split('; ').map(q => /([\d.]+) m bei ([\d.]+) m/.exec(q)).filter(Boolean).map(q => [+q[1], +q[2]]);
        Object.assign(erg, { weltDa: s.da, stufeIst: +s.tier, kacheln: { gebaut: summe('', ' ok'), nah: summe('near', ' ok'), gescheitert: summe('', ' fail') }, notkachel: s.notkachel ?? '', offen: bereit === null ? (s.offen || s.wartet || '?').slice(0, 200) : '', /* war fertig und lädt beim Messen wieder */ nachgeladen: bereit !== null && !(+s.tiles > 0) ? (s.offen ?? '').slice(0, 120) : '', fps: +s.fps || 0, ms: +s.ms || 0, rechnenMs: +s.busy || 0, dreiecke: +s.tris || 0, aufrufe: +s.calls || 0, hauspaketeWelt: schicht.haeuser ?? null, wahrzeichen: s.marken ?? '', schichten: schicht, aufBruecke: bruecken.some(([l, a]) => d >= a - 5 && d <= a + l + 5) }); }
      Object.assign(erg, { seitenfehler: [...new Set(seite)].slice(0, 5), fehler: [...new Set(fehler)].slice(0, 6), fehlerZahl: fehler.length, netz, warnungen: [...new Set(warn)].slice(0, 3), ramEnde: frei() }); fehler = []; seite = []; netz = 0; warn = [];
      if (weg) throw new Error('Browser geschlossen'); await sharp(await p.screenshot()).resize(960, 540).jpeg({ quality: 70 }).toFile(`${AUS}/bild/${name(id, proz)}.jpg`);
      const alt = lies()[name(id, proz)]; if (alt?.versuch) erg.versuch = alt.versuch + 1; else erg.versuch = 1; merke(name(id, proz), erg); await melde({ fertig: id, stelle: proz }); erste = false; log(`${name(id, proz)} ${befund(erg).join('; ') || 'ohne Befund'} (${bereit === null ? 'nicht zur Ruhe gekommen' : Math.round(bereit / 1000) + ' s'}, ${erg.fps ?? '-'} B/s, ${((erg.dreiecke ?? 0) / 1e6).toFixed(2)} Mio., frei ${erg.ramEnde} GB)`);
    }
    log(`${id}: ${Math.round((Date.now() - t1) / 1000)} s`);
  } catch (e) { log(`${id}: ABBRUCH ${weg ? '(Browser von außen geschlossen, frei ' + frei() + ' GB) ' : ''}${e.message.slice(0, 200).replace(/\s+/g, ' ')}`); } await c?.close().catch(() => { }); }
  await b.close().catch(() => { }); process.exit(weg ? 4 : 0);
}

async function lauf() {
  const sperre = AUS + '/lauf.pid'; if (existsSync(sperre)) { try { process.kill(+readFileSync(sperre, 'utf8'), 0); console.error('Es läuft schon ein Rundgang (Prozess ' + readFileSync(sperre, 'utf8') + ').'); process.exit(2); } catch { /* Rest eines beendeten Laufs */ } } writeFileSync(sperre, String(process.pid)); process.once('exit', () => rmSync(sperre, { force: true })); for (const s of ['SIGINT', 'SIGTERM', 'SIGBREAK']) process.once(s, () => process.exit(1));
  const wahl = args[0] && !args[0].startsWith('--') && args[0] !== 'alle' ? args[0].split(',') : classics.map(r => r.id), falsch = wahl.filter(i => !classics.some(r => r.id === i)); if (falsch.length) { console.error('Unbekannt:', falsch.join(', ')); process.exit(2); }
  const schlecht = k => { const e = lies()[k]; return !!e && (e.abgebrochen || befund(e).length > 0); }, t0 = Date.now(); let n = 0, leer = 0;
  const runde = async (ids, soll) => { let auf = ids.map(id => ({ id, offen: stellen.filter(p => soll(name(id, p))), mal: 0 })).filter(q => q.offen.length); n += auf.length;
    while (auf.length) { const teil = auf[0].mal ? [auf[0]] : auf.filter(q => !q.mal).slice(0, 8), /* Ein zweiter Versuch läuft allein, damit ihm die Zeit nicht ausgeht */ los = new Set(), kindP = spawn(process.execPath, [fileURLToPath(import.meta.url), '--kind', teil.map(q => q.id + ':' + q.offen.join('+')).join(','), '--stufe', String(STUFE), '--aus', AUS, '--url', URL_], { stdio: ['ignore', 'inherit', 'inherit', 'ipc'], windowsHide: true });
      kindP.on('message', m => { if (m.los) los.add(m.los); if (m.fertig) { const q = teil.find(x => x.id === m.fertig); q.offen = q.offen.filter(p => p !== m.stelle); } }); const code = await new Promise(r => kindP.on('close', c => r(c))); let warten = code !== 0 && los.size === 0;
      for (const q of teil) if (los.has(q.id) && q.offen.length) { q.mal++; warten = true; log(`${q.id}: ${q.offen.join(', ')} % nicht geschafft (Kind endete mit ${code}, frei ${frei()} GB). ${q.mal > 1 ? 'Abgebrochen' : 'Kommt noch einmal dran'}`); if (q.mal > 1) for (const p of q.offen.splice(0)) merke(name(q.id, p), { strecke: q.id, stelle: p, stufe: STUFE, wann: zeit(), abgebrochen: true, code, ram: frei() }); }
      leer = los.size ? 0 : leer + 1; if (leer > 5) { log('Fünfmal nacheinander kam kein Browser zustande: Ende'); process.exit(1); } auf = auf.filter(q => q.offen.length).sort((x, y) => x.mal - y.mal); if (warten) await ruhe(60000); } };
  await runde(wahl, k => args.includes('--nur-schlechte') ? schlecht(k) : args.includes('--neu') || !lies()[k] || lies()[k].abgebrochen); log(`Erste Runde fertig: ${n} Strecken in ${Math.round((Date.now() - t0) / 60000)} min. Jetzt noch einmal die Stellen mit Befund`);
  await runde(wahl, k => schlecht(k) && (lies()[k].versuch ?? 1) < 2); log(`Rundgang fertig nach ${Math.round((Date.now() - t0) / 60000)} min`);
}
if (kind) await kindlauf(kind.split(',').map(q => { const [id, l] = q.split(':'); return [id, l.split('+').map(Number)]; })); else await lauf();

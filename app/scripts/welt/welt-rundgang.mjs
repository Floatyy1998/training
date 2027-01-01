// Rundgang durch die 3D-Welt: macht Bilder an vielen Orten der Erde und legt sie als beschriftete Bögen nebeneinander.
//   node scripts/welt/welt-rundgang.mjs <Bilderordner> <Adresse> [Auswahl] [--tier N] [--size BxH] [--warte Sekunden] [--parallel 1|2] [--ungebremst] [--ganz]
//   Auswahl: kurz (Vorgabe, 12 Bilder) | alles | Name einer Region (auch mehrere mit Komma: alpen,venedig) | strecke:<id>[,<id>…]
//   --tier 0..3 erzwingt die Grafikstufe (0 Sparsam … 3 Ultra), ohne Angabe wählt die Welt selbst.
//   Fotografiert wird nur das Weltbild; --ganz nimmt die ganze Seite mit Tafel und Höhenprofil.
//   --ungebremst misst ohne Bildschirmtakt: die Bildzeit ist dann die wahre Rechenzeit je Bild (lastet die Grafikkarte voll aus, nur zum Messen).
//   Zahlen je Bild: Zeit bis die Welt steht, Bildzeit (Mitte und schlechtestes Zwanzigstel), Rechenzeit des Seitencodes, Dreiecke und Zeichenaufrufe über alle Durchgänge (Schatten, Spiegel, Hauptbild).
//   Ergebnis: <Bilderordner>/bild/*.png (Einzelbilder), blatt-<Region>-<n>.jpg (höchstens 6 Bilder je Bogen), bericht.json
// Stellen neu ausrechnen (holt offene Kartenkacheln, Zwischenspeicher im Ordner aus der Umgebungsvariable KACHELN oder im Temp-Ordner): node scripts/welt/welt-rundgang.mjs stellen [id …]
// Die Tabelle REGIONEN unten ist die Stelle zum Anpassen. Eine Stelle ist "<Art> <Meter> [Kamera]":
//   Art ist nur ein Wort für die Beschriftung (zentrum, bruecke, ufer, gipfel, anstieg, mitte, start).
//   Kamera: Name aus der Auswahl in der Welt, Leerzeichen als _ (Hinten, Ganz_nah, Weit, Seite, Von_vorn, Drohne, Aus_deinen_Augen) oder ein fester Blick als Drehung/Abstand/Höhe, etwa -1.3/26/7. Vorgabe: Hinten.
import { chromium } from 'playwright-core';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { mock } from '../mock.mjs';
import { bildplatz } from '../schlange.mjs';

// Stellen stammen aus `node scripts/welt/welt-rundgang.mjs stellen` (dichteste Bebauung, Wasserquerungen, Höhenprofil), von Hand ergänzt.
export const REGIONEN = {
  mitteleuropa: ['Mitteleuropa', [
    ['berlinmitte', 'zentrum 970', 'bruecke 1450 Weit', 'bruecke 1930 Seite'],
    ['dresden', 'bruecke 510 Weit', 'zentrum 2100'],
    ['koeln', 'bruecke 1290 Weit', 'bruecke 5200 Seite', 'zentrum 5530'],
    ['philosophenweg', 'bruecke 120 Weit', 'anstieg 450', 'zentrum 2490'],
    ['mittelrhein', 'bruecke 610 Weit', 'mitte 32400 Weit', 'zentrum 64160'],
    ['prag', 'zentrum 450', 'bruecke 760 Weit', 'anstieg 1950'],
  ]],
  alpen: ['Alpen', [
    ['alpe-dhuez', 'anstieg 7920', 'zentrum 13680', 'gipfel 14390 Weit'],
    ['stelvio', 'zentrum 310', 'anstieg 15570', 'gipfel 24900 Weit'],
    ['dreizinnen', 'ufer 1950 Weit', 'anstieg 5640', 'gipfel 7290 Weit'],
    ['eibsee', 'zentrum 260', 'bruecke 700 Weit', 'anstieg 4530'],
    ['lauterbrunnen', 'zentrum 180', 'mitte 2300 Weit', 'bruecke 4540 Weit'],
    ['grossglockner', 'anstieg 13800', 'gipfel 14710 Weit'],
  ]],
  mittelmeer: ['Mittelmeer', [
    ['rom', 'mitte 2150', 'bruecke 3420 Weit', 'zentrum 3510'],
    ['florenz', 'bruecke 660 Weit', 'anstieg 1950', 'zentrum 3700'],
    ['barcelona', 'zentrum 820', 'mitte 2130 Weit'],
    ['cinqueterre', 'zentrum 180', 'ufer 400 Weit', 'anstieg 960'],
    ['lissabon', 'ufer 2150 Weit', 'anstieg 2430', 'zentrum 3280'],
    ['istanbul', 'zentrum 1330', 'bruecke 2110 Weit', 'anstieg 2670'],
  ]],
  venedig: ['Venedig', [
    ['venedig', 'bruecke 120 Weit', 'bruecke 705 Seite', 'ufer 1450 Weit', 'bruecke 1490 Weit', 'zentrum 1650'],
  ]],
  paris: ['Paris', [
    ['paris', 'start 300', 'mitte 2750 Weit', 'bruecke 4730 Weit', 'zentrum 5340'],
  ]],
  nordwest: ['Nordwesteuropa', [
    ['amsterdam', 'bruecke 110 Weit', 'bruecke 890 Seite', 'zentrum 4200'],
    ['speicherstadt', 'bruecke 920 Weit', 'zentrum 1240', 'bruecke 1250 Seite'],
    ['themse', 'bruecke 4650 Weit', 'bruecke 4760 Seite', 'zentrum 6430'],
    ['edinburgh', 'zentrum 1330', 'anstieg 3090', 'gipfel 3110 Weit'],
    ['hydepark', 'zentrum 200', 'ufer 4100 Weit'],
  ]],
  norden: ['Norden', [
    ['kopenhagen', 'zentrum 970', 'ufer 2200 Weit'],
    ['trollstigen', 'anstieg 5850', 'bruecke 8870 Weit', 'gipfel 8950 Weit'],
    ['preikestolen', 'anstieg 1860', 'ufer 2650 Weit', 'gipfel 3800 Weit'],
  ]],
  japan: ['Japan heute', [
    ['shibuya', 'zentrum 460', 'mitte 1950 Weit'],
    ['asakusa', 'bruecke 1070 Weit', 'zentrum 1920'],
    ['dotonbori', 'zentrum 1210', 'mitte 1510 Weit'],
    ['yokohama', 'zentrum 3620', 'bruecke 4410 Weit'],
    ['sapporo', 'zentrum 1490', 'mitte 1870 Weit'],
  ]],
  altjapan: ['Japan, alte Viertel', [
    ['kyoto', 'zentrum 230', 'anstieg 390', 'mitte 900 Weit'],
    ['gion', 'bruecke 2550 Weit', 'zentrum 3090'],
    ['fushimi', 'ufer 1150 Weit', 'anstieg 1530', 'gipfel 2480 Weit'],
    ['nara', 'zentrum 990', 'ufer 1550 Weit', 'anstieg 1860'],
    ['kanazawa', 'bruecke 2900 Weit', 'zentrum 3480'],
    ['miyajima', 'ufer 400 Weit', 'zentrum 1050', 'gipfel 3820 Weit'],
  ]],
  ostasien: ['Ostasien', [
    ['shanghai', 'zentrum 1170', 'bruecke 3610 Weit'],
    ['peking', 'zentrum 1030', 'bruecke 1710 Weit'],
    ['seoul', 'start 300 Weit', 'zentrum 1580'],
    ['taipeh', 'zentrum 2040', 'ufer 2450 Weit'],
    ['jiufen', 'anstieg 150', 'gipfel 530 Weit', 'zentrum 2040'],
    ['mutianyu', 'anstieg 1140', 'gipfel 2600 Weit'],
  ]],
  suedostasien: ['Südostasien', [
    ['hanoi', 'ufer 600 Weit', 'zentrum 1370'],
    ['bangkok', 'zentrum 2420', 'bruecke 3490 Weit'],
    ['angkor', 'bruecke 570 Weit', 'zentrum 2600'],
    ['singapur', 'zentrum 1570', 'bruecke 3150 Weit'],
    ['ubud', 'mitte 1920 Weit', 'zentrum 3410'],
  ]],
  suedasien: ['Südasien', [
    ['kathmandu', 'zentrum 1130', 'bruecke 1690 Weit', 'anstieg 3090'],
    ['mumbai', 'zentrum 160', 'ufer 850 Weit', 'mitte 2200'],
  ]],
  nordamerika: ['Nordamerika', [
    ['brooklyn', 'bruecke 920 Weit', 'bruecke 1100 Seite', 'zentrum 2050'],
    ['highline', 'start 300', 'zentrum 1960', 'ufer 2050 Weit'],
    ['centralpark', 'zentrum 2880', 'ufer 4750 Weit'],
    ['goldengate', 'anstieg 2100', 'bruecke 3620 Weit', 'bruecke 4280 Weit', 'bruecke 4500 Seite'],
    ['washington', 'ufer 750 Weit', 'zentrum 2170'],
  ]],
  lateinamerika: ['Lateinamerika', [
    ['cartagena', 'zentrum 1080', 'bruecke 2540 Weit'],
    ['rio', 'zentrum 170', 'mitte 3470 Weit'],
    ['cusco', 'zentrum 300', 'anstieg 900', 'gipfel 4410 Weit'],
    ['machupicchu', 'zentrum 160', 'anstieg 1170', 'gipfel 1310 Weit'],
    ['buenosaires', 'zentrum 250', 'mitte 1940 Weit'],
    ['lima', 'mitte 1680 Weit', 'zentrum 3170'],
  ]],
  wueste: ['Wüste und Orient', [
    ['gizeh', 'zentrum 240', 'mitte 1830 Weit', 'ende 3400 Weit'],
    ['petra', 'mitte 1950 Weit', 'zentrum 3500'],
    ['marrakesch', 'zentrum 590', 'mitte 1600 Weit'],
    ['luxor', 'start 300 Weit', 'zentrum 1590'],
    ['sidibousaid', 'ufer 450 Weit', 'zentrum 2350', 'anstieg 3450'],
  ]],
  afrika: ['Afrika', [
    ['sansibar', 'ufer 250 Weit', 'zentrum 890'],
    ['tafelberg', 'anstieg 2100', 'gipfel 2610 Weit'],
    ['lionshead', 'zentrum 280', 'anstieg 2520', 'gipfel 4860 Weit'],
  ]],
  natur: ['Inseln und Natur', [
    ['maunakea', 'zentrum 440', 'anstieg 59430', 'gipfel 66710 Weit'],
    ['diamondhead', 'anstieg 630', 'ende 1150 Weit'],
    ['bondi', 'zentrum 240', 'anstieg 570', 'mitte 2300 Weit'],
    ['fitzroy', 'zentrum 330', 'anstieg 1710', 'gipfel 4040 Weit'],
  ]],
};
// Die zwölf aussagekräftigsten Bilder: Stadt, Brücke, Berg, Wüste, je einmal quer über die Erde
export const KURZ = [
  ['venedig', 'bruecke 120 Weit', 'zentrum 1650'], ['berlinmitte', 'zentrum 970'], ['alpe-dhuez', 'anstieg 7920'], ['stelvio', 'gipfel 24900 Weit'],
  ['kyoto', 'zentrum 230'], ['shibuya', 'zentrum 460'], ['amsterdam', 'bruecke 110 Weit'], ['goldengate', 'bruecke 4280 Weit'],
  ['gizeh', 'mitte 1830 Weit'], ['paris', 'zentrum 5340'], ['rom', 'zentrum 3510'],
];

const WELT = ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'];
/** `ungebremst`: ohne Bildschirmtakt, dann ist die Bildzeit die wahre Rechenzeit je Bild (sonst endet sie beim Takt des Bildschirms). Lastet die Grafikkarte voll aus. */
export const starte = async (ungebremst = process.argv.includes('--ungebremst')) => { await bildplatz(600000); return chromium.launch({ channel: 'chrome', args: ungebremst ? [...WELT, '--disable-frame-rate-limit', '--disable-gpu-vsync'] : WELT }); };
export const flag = (name, vor = null) => { const i = process.argv.indexOf('--' + name); return i > 0 ? process.argv[i + 1] : vor; };
const OHNE_WERT = ['--ungebremst', '--ganz'];
export const frei = () => process.argv.slice(2).filter((a, i, l) => !a.startsWith('--') && !((l[i - 1] ?? '').startsWith('--') && !OHNE_WERT.includes(l[i - 1])));
export const zahl = (v, n = 1) => (+v).toLocaleString('de-DE', { minimumFractionDigits: n, maximumFractionDigits: n });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

/** Zählt in der Seite, was je Bild wirklich gezeichnet wird (alle Durchgänge: Schatten, Spiegel, Hauptbild). Läuft vor dem Seitencode. */
export const zaehler = () => {
  const S = window.__gl = { calls: 0, tris: 0, js: 0, last: { calls: 0, tris: 0, js: 0 } };
  const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = cb => raf(t => { const a = performance.now(); try { cb(t); } finally { S.js += performance.now() - a; } }); // Rechenzeit des Seitencodes je Bild
  const t = (mode, count, inst = 1) => (mode === 4 ? count / 3 : mode === 5 || mode === 6 ? Math.max(0, count - 2) : 0) * inst;
  for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]) { if (!C) continue; const P = C.prototype;
    const wrap = (n, f) => { const o = P[n]; if (o) P[n] = function (...a) { S.calls++; S.tris += f(a); return o.apply(this, a); }; };
    wrap('drawElements', a => t(a[0], a[1])); wrap('drawArrays', a => t(a[0], a[2])); wrap('drawElementsInstanced', a => t(a[0], a[1], a[4])); wrap('drawArraysInstanced', a => t(a[0], a[2], a[3])); wrap('drawRangeElements', a => t(a[0], a[3])); }
  const tick = () => { S.last = { calls: S.calls, tris: S.tris, js: S.js }; S.calls = 0; S.tris = 0; S.js = 0; raf(tick); }; raf(tick);
};
/** Misst in der Seite über `ms` Millisekunden die Bildzeiten und was gezeichnet wurde. */
export const messe = (p, ms = 2000) => p.evaluate(ms => new Promise(done => {
  const dt = [], g = []; let last = 0; const t0 = performance.now();
  const f = t => { if (last) { dt.push(t - last); if (window.__gl) g.push(window.__gl.last); } last = t; if (t - t0 < ms) requestAnimationFrame(f); else {
    const s = [...dt].sort((a, b) => a - b), mid = s[s.length >> 1] ?? 0, avg = k => g.length ? g.reduce((x, y) => x + y[k], 0) / g.length : 0;
    done({ bild: +mid.toFixed(1), schlecht: +(s[Math.floor(s.length * .95)] ?? 0).toFixed(1), bilder: dt.length, dreiecke: Math.round(avg('tris')), aufrufe: Math.round(avg('calls')), js: +avg('js').toFixed(1) }); } };
  requestAnimationFrame(f); }), ms);

// Am Entwicklungsserver lädt jede gespeicherte Datei die Seite neu, mitten in der Aufnahme. Dieser stille Ersatz für dessen Verbindungsstück verhindert das (im fertigen Bau wird er nie angefragt).
const STILL = `const hot = { accept() {}, acceptExports() {}, dispose() {}, prune() {}, invalidate() {}, on() {}, off() {}, send() {}, data: {} };
export const createHotContext = () => hot; export const injectQuery = u => u; export class ErrorOverlay {}
const S = new Map(); export const updateStyle = (id, css) => { let s = S.get(id); if (!s) { s = document.createElement('style'); s.setAttribute('data-vite-dev-id', id); document.head.appendChild(s); S.set(id, s); } s.textContent = css; };
export const removeStyle = id => { S.get(id)?.remove(); S.delete(id); };`;
/** Öffnet die Vorführung einer Strecke in der Welt-Ansicht. Liefert Seite, Fehlerliste und die Zeit bis zum ersten Bild. */
export async function oeffne(browser, url, route, { w = 1600, h = 900, tier = null } = {}) {
  const c = await browser.newContext({ viewport: { width: w, height: h } }); await c.addInitScript(mock, 'bike'); await c.addInitScript(zaehler); await c.route('**/@vite/client', r => r.fulfill({ contentType: 'text/javascript', body: STILL }));
  if (tier !== null) await c.addInitScript(t => { try { localStorage.setItem('welt.grafik', String(t)); } catch { /* egal */ } }, tier);
  const p = await c.newPage(); p.setDefaultTimeout(25000); const errs = [];
  p.on('pageerror', e => errs.push(e.message.slice(0, 200))); p.on('console', m => { if (m.type() === 'error' && !/geopf|wmts|tile|Failed to load resource/i.test(m.text())) errs.push(m.text().slice(0, 200)); });
  const zu = () => c.close().catch(() => {});
  try {
    await p.goto(`${url}/fahren?strecke=c.${route}`); await p.getByRole('button', { name: 'Vorführung starten' }).click(); await p.getByRole('group', { name: 'Ansicht' }).getByRole('button', { name: 'Welt' }).click();
    const t = Date.now(); await p.locator('.world[data-ready]').waitFor(); return { p, errs, zu, bereit: Date.now() - t, box: p.locator('.world .mapbox'), bild: process.argv.includes('--ganz') ? p : p.locator('.world') };
  } catch (e) { await zu(); throw Object.assign(e, { errs }); }
}
/** Stellt Kamera und Stelle ein und wartet, bis die Welt dort steht (Kachelzahl ändert sich nicht mehr). Liefert die Wartezeit, `spaet`, wenn sie nicht zur Ruhe kam. */
export async function stelle(v, at, cam = 'Hinten', hoechstens = 14000) {
  if (cam.includes('/')) await v.box.evaluate((e, c) => { e.dataset.cam = c; }, cam); else { await v.box.evaluate(e => { delete e.dataset.cam; }); await v.p.getByLabel('Kamera').selectOption({ label: cam.replace(/_/g, ' ') }, { force: true }); }
  await v.box.evaluate((e, a) => { e.dataset.at = String(a); }, at);
  const t0 = Date.now(); let was = '', seit = Date.now();
  for (;;) { const n = await v.box.evaluate(e => `${e.dataset.tiles}/${e.dataset.d}`); if (n !== was) { was = n; seit = Date.now(); }
    if (Date.now() - seit > 1500 && +was.split('/')[0] >= 2) return { ms: Date.now() - t0, spaet: false }; if (Date.now() - t0 > hoechstens) return { ms: Date.now() - t0, spaet: true }; await v.p.waitForTimeout(250); }
}
export const lies = v => v.box.evaluate(e => ({ fps: +e.dataset.fps || 0, kacheln: +e.dataset.tiles || 0, d: +e.dataset.d || 0, sicht: e.dataset.view ?? '', bruecken: e.dataset.bridges ?? '', stufe: e.dataset.tier ?? e.dataset.stufe ?? '', dreiecke: +e.dataset.tris || 0, aufrufe: +e.dataset.calls || 0 }));

/** Legt Bilder als beschrifteten Bogen nebeneinander. `bilder`: { datei (relativ zum Ordner), zeile1, zeile2, rot } */
export async function bogen(browser, ordner, name, titel, bilder, { spalten = 3, breite = 800 } = {}) {
  const html = `<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#0d1320;color:#e8ecf4;font:15px/1.35 system-ui,sans-serif}h1{font-size:19px;margin:0;padding:9px 12px}
.g{display:grid;grid-template-columns:repeat(${spalten},${breite}px);gap:6px;padding:0 6px 6px}figure{margin:0;background:#141c2e}img{display:block;width:${breite}px;height:auto;background:#000}
figcaption{padding:5px 8px 7px;min-height:40px}b{font-weight:650}.z{color:#aab4c8;font-size:13.5px}.rot{outline:3px solid #e2503c;outline-offset:-3px}.rot .z{color:#ff9d8f}</style>
<h1>${esc(titel)}</h1><div class="g">${bilder.map(b => `<figure class="${b.rot ? 'rot' : ''}">${b.datei ? `<img src="${esc(b.datei)}">` : `<div style="height:${Math.round(breite * 9 / 16)}px;display:grid;place-items:center;color:#ff9d8f">kein Bild</div>`}<figcaption><b>${esc(b.zeile1)}</b><div class="z">${esc(b.zeile2)}</div></figcaption></figure>`).join('')}</div>`;
  const datei = `${ordner}/${name}.html`; writeFileSync(datei, html);
  const c = await browser.newContext({ viewport: { width: spalten * (breite + 6) + 6, height: 600 } }), p = await c.newPage();
  try { await p.goto(pathToFileURL(datei).href); await p.waitForFunction(() => [...document.images].every(i => i.complete)); await p.screenshot({ path: `${ordner}/${name}.jpg`, type: 'jpeg', quality: 86, fullPage: true }); } finally { await c.close(); }
  return `${ordner}/${name}.jpg`;
}

// ---- Stellen ausrechnen: Ortsmitte (dichteste Bebauung), Brücken (Weg über Wasser), Ufer, Gipfel, steilster Anstieg ----
async function stellen(ids) {
  const { VectorTile } = await import('@mapbox/vector-tile'), { PbfReader } = await import('pbf'), { decode } = await import('../../src/lib/geo.ts');
  const alle = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')), ordner = process.env.KACHELN || `${(await import('node:os')).tmpdir()}/rampe-kacheln`; mkdirSync(ordner, { recursive: true });
  const vorlage = (await (await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0], Z = 14, N = 2 ** Z, lager = new Map();
  const kachel = (x, y) => { const k = `${x}/${y}`; if (!lager.has(k)) lager.set(k, (async () => { const f = `${ordner}/${Z}-${x}-${y}.pbf`; let buf;
    if (existsSync(f)) buf = readFileSync(f); else { const r = await fetch(vorlage.replace('{z}', Z).replace('{x}', x).replace('{y}', y)); if (!r.ok) return { wasser: [], haus: [] }; buf = Buffer.from(await r.arrayBuffer()); writeFileSync(f, buf); }
    const t = new VectorTile(new PbfReader(buf)), ringe = n => { const l = t.layers[n], out = []; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i); if (f.type === 3) out.push(f.loadGeometry().map(r => r.map(q => [q.x * 4096 / l.extent, q.y * 4096 / l.extent]))); } return out; };
    const box = rs => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const r of rs) for (const [x, y] of r) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } return [a, b, c, d]; };
    const haus = []; for (const rs of ringe('building')) for (const r of rs) { let A = 0, cx = 0, cy = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const k = r[j][0] * r[i][1] - r[i][0] * r[j][1]; A += k; cx += (r[j][0] + r[i][0]) * k; cy += (r[j][1] + r[i][1]) * k; } if (Math.abs(A) > 1) haus.push([cx / (3 * A), cy / (3 * A), Math.abs(A) / 2]); }
    return { wasser: ringe('water').map(rs => ({ rs, box: box(rs) })), haus }; })()); return lager.get(k); };
  const drin = (rs, x, y) => { let in_ = false; for (const r of rs) for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > y) !== (r[j][1] > y) && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) in_ = !in_; return in_; };
  for (const id of ids.length ? ids : Object.values(REGIONEN).flatMap(r => r[1].map(f => f[0]))) {
    const r = alle.find(c => c.id === id); if (!r) { console.log(`  // ${id}: unbekannt`); continue; } const t = decode(r.pts), total = t.d[t.d.length - 1], S = [];
    for (let d = 0, i = 0; d <= total; d += 10) { while (i < t.d.length - 2 && t.d[i + 1] < d) i++; const k = Math.min(1, Math.max(0, (d - t.d[i]) / Math.max(.01, t.d[i + 1] - t.d[i]))); S.push({ d, lat: t.lat[i] + (t.lat[i + 1] - t.lat[i]) * k, lon: t.lon[i] + (t.lon[i + 1] - t.lon[i]) * k, ele: t.ele[i] + (t.ele[i + 1] - t.ele[i]) * k }); }
    const ort = (lat, lon) => { const fx = (lon + 180) / 360 * N, s = Math.sin(lat * Math.PI / 180), fy = (.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * N; return [Math.floor(fx), Math.floor(fy), (fx % 1) * 4096, (fy % 1) * 4096]; };
    const mpu = 40075016.686 * Math.cos(S[0].lat * Math.PI / 180) / N / 4096, nass = async (lat, lon) => { const [x, y, u, v] = ort(lat, lon), k = await kachel(x, y); return k.wasser.some(w => u >= w.box[0] && u <= w.box[2] && v >= w.box[1] && v <= w.box[3] && drin(w.rs, u, v)); };
    for (const s of S) { const [x, y, u, v] = ort(s.lat, s.lon), k = await kachel(x, y), R = 90 / mpu; s.nass = k.wasser.some(w => u >= w.box[0] && u <= w.box[2] && v >= w.box[1] && v <= w.box[3] && drin(w.rs, u, v)); s.dicht = 0; for (const [hx, hy, A] of k.haus) if ((hx - u) ** 2 + (hy - v) ** 2 < R * R) s.dicht += A * mpu * mpu; }
    const out = [], lo = 150, hi = total - 150, ok = d => d > lo && d < hi, rund = d => Math.round(d / 10) * 10;
    const dicht = S.filter(s => ok(s.d)).sort((a, b) => b.dicht - a.dicht)[0]; if (dicht && dicht.dicht > 2500) out.push(`zentrum ${rund(dicht.d)}`);
    const laeufe = []; for (let i = 0; i < S.length; i++) if (S[i].nass) { let j = i; while (j + 1 < S.length && S[j + 1].nass) j++; if (i > 3 && j < S.length - 4) laeufe.push([S[i].d, S[j].d + 10]); i = j; }
    const br = laeufe.filter(([a, b]) => b - a >= 10 && b - a < 2500).sort((a, b) => (b[1] - b[0]) - (a[1] - a[0])).slice(0, id === 'venedig' ? 3 : 1); for (const [a, b] of br) out.push(`bruecke ${rund(b - a < 80 ? (a + b) / 2 : a + (b - a) / 3)} Weit`);
    if (!br.length || id === 'venedig') { let best = null; for (let i = 0; i < S.length; i += 5) { const s = S[i]; if (!ok(s.d) || s.nass) continue; let n = 0; for (let a = 0; a < 8; a++) if (await nass(s.lat + Math.cos(a * Math.PI / 4) * 30 / 111320, s.lon + Math.sin(a * Math.PI / 4) * 30 / (111320 * Math.cos(s.lat * Math.PI / 180)))) n++; if (n && (!best || n > best[1])) best = [s.d, n]; } if (best) out.push(`ufer ${rund(best[0])} Weit`); }
    const hoch = S.reduce((a, b) => b.ele > a.ele ? b : a), tief = S.reduce((a, b) => b.ele < a.ele ? b : a); if (hoch.ele - tief.ele > 120 && hoch.d > total * .1) out.push(`gipfel ${rund(Math.max(lo, Math.min(hi, hoch.d - 40)))} Weit`);
    let steil = null; for (let i = 0; i + 30 < S.length; i += 3) { const g = (S[i + 30].ele - S[i].ele) / 300 * 100; if (g > 6 && (!steil || g > steil[1])) steil = [S[i + 15].d, g]; } if (steil) out.push(`anstieg ${rund(steil[0])}`);
    if (out.length < 2) out.push(`mitte ${rund(total / 2)}`);
    console.log(`    ['${id}', ${out.map(o => `'${o}'`).join(', ')}],  // ${zahl(total / 1000)} km, ${Math.round(tief.ele)}–${Math.round(hoch.ele)} m, dichteste Bebauung ${Math.round(dicht?.dicht ?? 0)} m², ${laeufe.length} Wasserquerungen${laeufe.length ? ': ' + laeufe.slice(0, 6).map(([a, b]) => `${a}–${b}`).join(' ') : ''}`);
  }
}

// ---- Der Rundgang ----
async function rundgang() {
  const [out, url = 'http://localhost:4179', wahl = 'kurz'] = frei(), tier = flag('tier') === null ? null : +flag('tier'), [w, h] = (flag('size', '1600x900')).split('x').map(Number), warte = +flag('warte', 5) * 1000, parallel = Math.min(2, Math.max(1, +flag('parallel', 2)));
  if (!out) { console.log('Aufruf: node scripts/welt/welt-rundgang.mjs <Bilderordner> <Adresse> [kurz|alles|Region|strecke:id,…] [--tier N] [--size BxH] [--warte Sekunden] [--parallel 1|2]\nRegionen: ' + Object.keys(REGIONEN).join(', ')); process.exit(2); }
  mkdirSync(`${out}/bild`, { recursive: true });
  // Auswahl in Gruppen (Name der Gruppe → Fälle), je Strecke eine Seite mit allen ihren Stellen
  const gruppen = []; const fall = (region, [route, ...st]) => st.map(s => { const [art, at, cam = 'Hinten'] = s.split(' '); return { region, route, art, at: +at, cam }; });
  if (wahl === 'kurz') gruppen.push(['kurz', 'Kurzrundgang', KURZ.flatMap(f => fall('kurz', f))]);
  else if (wahl.startsWith('strecke:')) { const ids = wahl.slice(8).split(','), alle = Object.values(REGIONEN).flatMap(r => r[1]); gruppen.push(['strecken', 'Strecken ' + ids.join(', '), ids.flatMap(id => { const f = alle.filter(a => a[0] === id); return f.length ? f.flatMap(x => fall('strecken', x)) : fall('strecken', [id, 'start 300', 'mitte 1500 Weit']); })]); }
  else for (const k of wahl === 'alles' ? Object.keys(REGIONEN) : wahl.split(',')) { const r = REGIONEN[k]; if (!r) { console.log('Unbekannte Auswahl:', k, '– möglich: kurz, alles,', Object.keys(REGIONEN).join(', ')); process.exit(2); } gruppen.push([k, r[0], r[1].flatMap(f => fall(k, f))]); }
  const faelle = gruppen.flatMap(g => g[2]), jeStrecke = new Map(); for (const f of faelle) { const k = f.region + '|' + f.route; if (!jeStrecke.has(k)) jeStrecke.set(k, []); jeStrecke.get(k).push(f); }
  const schlange = [...jeStrecke.values()], browser = await starte(); let bad = 0;
  const wache = setTimeout(() => { console.log('ABBRUCH: Gesamtzeit überschritten'); browser.close().finally(() => process.exit(3)); }, faelle.length * 45000 + 90000);
  const eine = async liste => { const route = liste[0].route; let v = null;
    try { v = await oeffne(browser, url, route, { w, h, tier });
      for (const f of liste) { const t0 = Date.now(); try {
        const ruhe = await stelle(v, f.at, f.cam); await v.p.waitForTimeout(warte); const m = await messe(v.p), d = await lies(v); f.datei = `bild/${f.region}-${route}-${f.at}-${f.cam.replace(/[^\w.-]/g, '_')}.png`; await v.bild.screenshot({ path: `${out}/${f.datei}` });
        Object.assign(f, { bereit: v.bereit, ruhe: ruhe.ms, spaet: ruhe.spaet, dauer: Date.now() - t0, ...m, kacheln: d.kacheln, bei: d.d, stufe: d.stufe || (tier === null ? 'auto' : String(tier)), bruecken: d.bruecken, fehler: v.errs.splice(0), dreiecke: d.dreiecke || m.dreiecke, aufrufe: d.aufrufe || m.aufrufe });
        f.ok = !f.fehler.length && f.kacheln >= 2 && !f.spaet && Math.abs(f.bei - f.at) < 30; f.langsam = f.bild > 33 || f.dauer > 25000 + warte;
      } catch (e) { Object.assign(f, { ok: false, fehler: [String(e.message).slice(0, 240), ...v.errs.splice(0)], dauer: Date.now() - t0 }); await v.p.screenshot({ path: `${out}/bild/fehler-${route}-${f.at}.png` }).catch(() => {}); }
        console.log(f.ok ? (f.langsam ? 'LANGSAM' : 'ok     ') : 'FALSCH ', `${route} ${f.art} ${f.at} m ${f.cam}:`, f.bild !== undefined ? `bereit ${zahl(f.bereit / 1000)} s, Bild ${zahl(f.bild)} ms (schlechtestes ${zahl(f.schlecht)}, Seitencode ${zahl(f.js)}), ${zahl(f.dreiecke / 1e6, 2)} Mio. Dreiecke, ${f.aufrufe} Aufrufe, ${f.kacheln} Kacheln` : '', (f.fehler ?? []).slice(0, 2).join(' | ')); if (!f.ok) bad++; }
    } catch (e) { for (const f of liste) if (f.ok === undefined) { Object.assign(f, { ok: false, fehler: ['Strecke lädt nicht: ' + String(e.message).slice(0, 200), ...(e.errs ?? []).slice(0, 2)] }); bad++; } console.log('FALSCH ', route, 'lädt nicht:', String(e.message).slice(0, 160)); }
    finally { await v?.zu(); } };
  try {
    await Promise.all(Array.from({ length: parallel }, async () => { for (let l; (l = schlange.shift());) await eine(l); }));
    const blaetter = [];
    for (const [key, name, fs] of gruppen) for (let i = 0; i < fs.length; i += 6) { const teil = fs.slice(i, i + 6), n = Math.floor(i / 6) + 1;
      blaetter.push(await bogen(browser, out, `blatt-${key}-${n}`, `${name} (${n}/${Math.ceil(fs.length / 6)}) · ${url} · ${w}×${h} · Stufe ${tier === null ? 'automatisch' : tier} · ${new Date().toLocaleString('de-DE')}`, teil.map(f => ({ datei: f.datei, rot: !f.ok || f.langsam,
        zeile1: `${f.route} · ${f.art} ${f.at} m · Kamera ${f.cam.replace(/_/g, ' ')}`, zeile2: f.bild !== undefined ? `bereit ${zahl(f.bereit / 1000)} s · Bild ${zahl(f.bild)} ms (schlechtestes ${zahl(f.schlecht)}, Seitencode ${zahl(f.js)}) · ${zahl(f.dreiecke / 1e6, 2)} Mio. Dreiecke · ${f.aufrufe} Aufrufe · ${f.kacheln} Kacheln · Stufe ${f.stufe}${f.spaet ? ' · KAM NICHT ZUR RUHE' : ''}${f.fehler.length ? ' · FEHLER: ' + f.fehler[0] : ''}` : 'FEHLER: ' + (f.fehler ?? ['unbekannt'])[0] })))); }
    writeFileSync(`${out}/bericht.json`, JSON.stringify({ wann: new Date().toISOString(), adresse: url, auswahl: wahl, stufe: tier ?? 'auto', groesse: `${w}x${h}`, zusammen: { faelle: faelle.length, ok: faelle.filter(f => f.ok).length, falsch: bad, langsam: faelle.filter(f => f.langsam).length }, blaetter, faelle }, null, 1));
    console.log(`${faelle.length} Bilder, ${bad} falsch, ${faelle.filter(f => f.langsam).length} langsam. Bögen:`); for (const b of blaetter) console.log('  ' + b);
  } finally { clearTimeout(wache); await browser.close().catch(() => {}); }
  process.exit(bad ? 1 : 0);
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) { if (process.argv[2] === 'stellen') await stellen(process.argv.slice(3)); else await rundgang(); }

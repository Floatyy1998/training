// Scharfe Luftbilder für die 3D-Welt prüfen (src/lib/aerial.ts), mit echten Anfragen aus einem echten Browser.
// Aufruf vom App-Ordner aus, der Entwicklungsserver muss laufen (npx vite --port 4190 --strictPort):
//   node scripts/checks/luftbild-check.mjs mathe                         Kachelrechnung und Auswahl, ohne Netz
//   node scripts/checks/luftbild-check.mjs orte <Bilderordner> [Adresse]  zehn Orte: heutiger Boden neben scharfem Streifen
//   node scripts/checks/luftbild-check.mjs strecken [Adresse] [unsicher]  wie viele der mitgelieferten Strecken scharfen Boden bekommen
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
import { decode, at, length } from '../../src/lib/geo.ts';
import * as A from '../../src/lib/aerial.ts';
import { tileAt } from '../../src/lib/imagery.ts';

const [mode = 'mathe', ...rest] = process.argv.slice(2);
const routes = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8'));
const flat = (id, step = 20) => { const t = decode(routes.find(r => r.id === id).pts), L = length(t), out = []; for (let d = 0; d <= L; d += step) { const p = at(t, d); out.push(p.lat, p.lon); } return out; };
/** Gerade Übungsstrecke durch einen Ort: len Meter lang, Richtung in Grad, leicht gebogen */
const line = (lat, lon, len = 700, deg = 60) => { const out = [], k = Math.cos(lat * Math.PI / 180); for (let i = 0; i <= 40; i++) { const s = (i / 40 - .5) * len, bend = Math.sin(i / 40 * Math.PI) * 40, a = deg * Math.PI / 180; out.push(lat + (s * Math.cos(a) - bend * Math.sin(a)) / 111320, lon + (s * Math.sin(a) + bend * Math.cos(a)) / (111320 * k)); } return out; };

if (mode === 'mathe') {
  // Kachel und Auflösung an bekannten Stellen
  assert.deepEqual(A.frac(0, 0, 10), [512, 512]); for (const [la, lo, z] of [[45.0553, 6.0312, 18], [35.6595, 139.7005, 17], [-33.9, 151.27, 19], [37.806, -122.472, 16]]) assert.deepEqual(A.frac(la, lo, z).map(Math.floor), tileAt(la, lo, z));
  const [tx, ty] = tileAt(45.0553, 6.0312, 18);
  assert.ok(Math.abs(A.metres(0, 18) - .5972) < .001 && Math.abs(A.metres(48, 18) - .3996) < .001, 'Meter je Bildpunkt');
  const [la, lo] = A.centre(18, tx, ty); assert.ok(Math.abs(la - 45.0553) < .001 && Math.abs(lo - 6.0312) < .001, 'Kachelmitte');
  // Streifen: jede Kachel liegt näher als reach + halbe Diagonale an der Strecke, und nichts in der Nähe fehlt
  const path = line(47.3769, 8.5417, 900, 30), z = 18, set = A.cover(path, z, 150), tile = 256 * A.metres(47.3769, z);
  const dist = (x, y) => { let best = 1e9; for (let i = 0; i < path.length; i += 2) { const [px, py] = A.frac(path[i], path[i + 1], z); best = Math.min(best, Math.hypot(Math.max(x - px, 0, px - x - 1), Math.max(y - py, 0, py - y - 1))); } return best * tile; };
  for (const k of set) { const [x, y] = k.split('/').map(Number); assert.ok(dist(x, y) <= 151, 'Kachel zu weit weg: ' + k); }
  const [cx, cy] = A.frac(47.3769, 8.5417, z).map(Math.floor); for (let x = cx - 6; x <= cx + 6; x++) for (let y = cy - 6; y <= cy + 6; y++) if (dist(x, y) < 140) assert.ok(set.has(x + '/' + y), 'Kachel fehlt: ' + x + '/' + y);
  // Stücke: decken genau die Kacheln der Weltkachel, je Stück 4 × 4 Kacheln bei Zoom 18 unter Zoom 14
  const world = { z: 14, x: cx >> 4, y: cy >> 4 }, list = A.patches(world, path, { zoom: 18 }), inWorld = [...set].filter(k => { const [x, y] = k.split('/').map(Number); return x >> 4 === world.x && y >> 4 === world.y; });
  assert.equal(list.reduce((n, p) => n + p.tiles.length, 0), inWorld.length); assert.ok(list.every(p => p.size === 1024 && p.z === 16 && p.span === .25 && p.u0 >= 0 && p.u0 < 1 && p.tiles.every(([x, y]) => x >> 2 === p.x && y >> 2 === p.y)));
  // Auswahl: schärfster Dienst zuerst, unsichere nur auf Wunsch, Gedächtnis überspringt und vergisst wieder
  assert.equal(A.aerialFor(47.3769, 8.5417)[0].id, 'ch'); assert.equal(A.aerialFor(37.806, -122.472).map(s => s.id).join(), 'sf,naip,us'); assert.equal(A.aerialFor(59.9075, 10.753).length, 0);
  assert.equal(A.aerialFor(45.4396, 12.3319).length, 0); assert.equal(A.aerialFor(45.4396, 12.3319, { unsure: true })[0].id, 'ven');
  const ch = A.aerialFor(47.3769, 8.5417)[0]; A.fail(ch, 47.3769, 8.5417, 'blank', 1000); assert.equal(A.aerialFor(47.3769, 8.5417, { now: 1001 })[0].id, 'ch'); A.fail(ch, 47.3769, 8.5417, 'blank', 1000);
  assert.notEqual(A.aerialFor(47.3769, 8.5417, { now: 1001 })[0]?.id, 'ch'); assert.equal(A.aerialFor(47.05, 8.31, { now: 1001 })[0].id, 'ch'); assert.equal(A.aerialFor(47.3769, 8.5417, { now: 1000 + 21 * 60e3 })[0].id, 'ch');
  for (let i = 0; i < 3; i++) A.fail(ch, 46, 7, 'error', 5000); assert.ok(!A.aerialFor(47.05, 8.31, { now: 5001 }).some(s => s.id === 'ch')); assert.equal(A.aerialFor(47.05, 8.31, { now: 5000 + 31e3 })[0].id, 'ch'); A.forget();
  assert.equal(A.zoomFor(A.SOURCES.find(s => s.id === 'us'), 40), 16); assert.equal(A.zoomFor(A.SOURCES.find(s => s.id === 'nl'), 52), 18); assert.equal(A.zoomFor(A.SOURCES.find(s => s.id === 'naip'), 40), 18); assert.equal(A.plan(world, path, 0), null); { const p1 = A.plan(world, path, 1), p2 = A.plan(world, path, 2), p3 = A.plan(world, path, 3); assert.deepEqual([p1.zoom, p1.reach, p1.list[0].size], [17, 80, 512]); assert.deepEqual([p2.zoom, p2.reach, p2.list[0].size], [18, 150, 1024]); assert.deepEqual([p3.zoom, p3.reach, p3.list[0].size, p3.list[0].z], [19, 200, 1024, 17]); assert.ok(p1.list.length <= p2.list.length && p2.list.length <= p3.list.length, 'höhere Stufe, mehr Stücke'); }
  // Leer-Erkennung
  const px = (r, g, b, a = 255) => { const d = new Uint8Array(1024); for (let i = 0; i < 1024; i += 4) { d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = a; } return d; };
  assert.equal(A.blank(px(255, 255, 255)), 'blank'); assert.equal(A.blank(px(0, 0, 0, 0)), 'blank'); assert.equal(A.blank(px(204, 204, 204)), 'blank'); assert.equal(A.blank(px(118, 110, 75)), 'blank', 'einfarbige Füllung in Oliv gilt als leer'); { const fill = px(118, 110, 75); for (let i = 0; i < 1024; i += 8) fill[i] += 2; assert.equal(A.blank(fill), 'blank', 'leichtes Rauschen der Füllung'); }
  const photo = px(90, 110, 70); for (let i = 0; i < 1024; i += 4) photo[i] = 60 + i % 97; assert.equal(A.blank(photo), 'ok'); for (let i = 0; i < 400; i += 4) photo[i] = photo[i + 1] = photo[i + 2] = 255; assert.equal(A.blank(photo), 'part');
  assert.deepEqual(A.credits(['ch', 'ch', 'fr', 'gibtsnicht']), ['© swisstopo', '© IGN France']);
  // Aufwand: Anfragen je Kilometer über alle mitgelieferten Strecken
  for (const zz of [17, 18, 19]) { let tiles = 0, km = 0; for (const r of routes.filter((_, i) => i % 6 === 0)) { const p = flat(r.id, 30); tiles += A.cover(p, zz, 150).size; km += r.len / 1000; } console.log(`Zoom ${zz}: ${(tiles / km).toFixed(0)} Kacheln je Kilometer Strecke (Streifen 150 m beidseits)`); }
  // Aufwand je Grafikstufe: Anfragen, Download (im Schnitt 22 kB je Kachel, gemessen) und Texturspeicher mit Mipmaps je Kilometer
  for (const t of [0, 1, 2, 3]) { const q = A.GROUND[t]; if (!q) { console.log('Stufe 0: kein scharfer Streifen, 0 Anfragen'); continue; } let tiles = 0, km = 0, cells = new Set();
    for (const r of routes.filter((_, i) => i % 6 === 0)) { const p = flat(r.id, 30), up = q.cap - 14 - Math.log2(q.px / 256); for (const k of A.cover(p, q.cap, q.reach)) { tiles++; const [x, y] = k.split('/').map(Number); cells.add(r.id + '/' + (x >> (q.cap - 14 - up)) + '/' + (y >> (q.cap - 14 - up))); } km += r.len / 1000; }
    console.log(`Stufe ${t}: Zoom ${q.cap}, ${q.reach} m beidseits | ${(tiles / km).toFixed(0)} Anfragen, ${(tiles * 22 / 1024 / km).toFixed(2)} MB Download, ${(cells.size / km).toFixed(1)} Stücke zu ${q.px} px = ${(cells.size * q.px * q.px * 4 * 4 / 3 / 2 ** 20 / km).toFixed(1)} MB Textur je Kilometer`); }
  console.log('mathe ok,', A.SOURCES.length, 'freigegebene Dienste,', A.UNSURE.length, 'unsichere'); process.exit(0);
}

const base = rest.find(a => /^https?:/.test(a)) ?? 'http://localhost:4190';
const browser = await chromium.launch({ channel: 'chrome' }), page = await browser.newPage({ viewport: { width: 900, height: 600 } });
const errors = []; page.on('pageerror', e => errors.push(String(e)));
await page.route(base + '/__luftbild', r => r.fulfill({ contentType: 'text/html', body: `<!doctype html><meta charset="utf-8"><script type="module">import * as A from '/src/lib/aerial.ts'; import { satellite } from '/src/lib/imagery.ts'; window.A = A; window.satellite = satellite; window.__ready = true;</script>` }));
await page.goto(base + '/__luftbild'); await page.waitForFunction('window.__ready', null, { timeout: 20000 });

if (mode === 'orte') {
  const out = rest.find(a => !/^https?:/.test(a) && !/^stufe\d$/.test(a)); if (!out) throw new Error('Bilderordner fehlt'); mkdirSync(out, { recursive: true });
  const TIER = +(rest.find(a => /^stufe\d$/.test(a)) ?? 'stufe2').slice(5), only = rest.filter(a => /^nur=/.test(a)).flatMap(a => a.slice(4).toLowerCase().split(','));
  const alpe = flat('alpe-dhuez'), k = Math.floor(alpe.length * .55 / 2) * 2;
  const places = [['Alpe d’Huez', alpe.slice(k - 60, k + 60)], ['Amsterdam', line(52.3676, 4.9041)], ['Zürich', line(47.3667, 8.545)], ['Wien', line(48.2064, 16.366)], ['Köln', line(50.9413, 6.9583)], ['Tokio', line(35.6595, 139.7005)],
    ['San Francisco', line(37.806, -122.472, 700, 100)], ['Barcelona', line(41.4036, 2.1744)], ['Oslo', line(59.9075, 10.753)], ['Prag', line(50.0865, 14.4114)], ...rest.filter(a => /^-?\d+(\.\d+)?,-?\d+(\.\d+)?$/.test(a)).map(a => [a, line(...a.split(',').map(Number))])];
  for (const [name, path] of places.filter(([n]) => !only.length || only.some(o => n.toLowerCase().includes(o)))) {
    const t0 = Date.now(), res = await page.evaluate(async ({ name, path, tier }) => {
      const A = window.A, TIER = tier, kit = { make: (w, h) => new OffscreenCanvas(w, h) }, mid = path.length >> 2 << 1, lat = path[mid], lon = path[mid + 1], VIEW = 420, PX = 800;
      // Heutiger Boden wie im Worker: Satellitenbild zwei Stufen gröber als die Weltkachel, vergrößert und kräftiger gemacht
      const draw = async (g, zoomRef) => { const [fx, fy] = A.frac(lat, lon, 12), sx = Math.floor(fx), sy = Math.floor(fy), half = VIEW / 2 / (256 * A.metres(lat, 12));
        const bmp = await createImageBitmap(await (await fetch(window.satellite(12, sx, sy))).blob()); g.imageSmoothingQuality = 'high'; g.filter = 'saturate(1.55) brightness(1.06)';
        g.drawImage(bmp, (fx - sx - half) * 256, (fy - sy - half) * 256, half * 512, half * 512, 0, 0, PX, PX); g.filter = 'none'; return bmp; };
      const c = new OffscreenCanvas(PX * 2 + 20, PX + 46), g = c.getContext('2d'); g.fillStyle = '#0d1524'; g.fillRect(0, 0, c.width, c.height);
      const left = new OffscreenCanvas(PX, PX), lg = left.getContext('2d'); await draw(lg); g.drawImage(left, 0, 46);
      const right = new OffscreenCanvas(PX, PX), rg = right.getContext('2d'); rg.drawImage(left, 0, 0);
      // Weltkacheln (Zoom 14) im Ausschnitt, je Kachel Plan und Stücke
      const [wx, wy] = A.frac(lat, lon, 14), halfW = VIEW / 2 / (256 * A.metres(lat, 14)); let got = 0, miss = 0, n = 0, zoom = 0; const used = new Set(), t = performance.now();
      for (let x = Math.floor(wx - halfW); x <= Math.floor(wx + halfW); x++) for (let y = Math.floor(wy - halfW); y <= Math.floor(wy + halfW); y++) {
        const pl = A.plan({ z: 14, x, y }, path, TIER); if (!pl) continue; zoom = pl.zoom;
        // wie im Worker: alle Stücke der Weltkachel mit einem gemeinsamen Farbangleich
        const all = await A.composeAll(pl, kit, { path, base: A.tone(kit, left, 0, 0, PX, PX), match: .6 });
        pl.list.forEach((p, i) => { const s = 2 ** (p.z - 14), u = (p.x / s - (wx - halfW)) / (2 * halfW) * PX, v = (p.y / s - (wy - halfW)) / (2 * halfW) * PX, w = PX / (2 * halfW) / s, made = all[i]; n++;
          if (made) { got += made.got; miss += made.miss; made.used.forEach(i => used.add(i)); rg.imageSmoothingQuality = 'high'; rg.drawImage(made.canvas, u, v, w, w); } else miss += p.tiles.length; }); }
      const ms = Math.round(performance.now() - t);
      // Strecke einzeichnen
      const [cx, cy] = A.frac(lat, lon, 18), halfT = VIEW / 2 / (256 * A.metres(lat, 18)); for (const ctx of [lg, rg]) { ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 2; ctx.setLineDash([6, 6]); ctx.beginPath(); for (let i = 0; i < path.length; i += 2) { const [px, py] = A.frac(path[i], path[i + 1], 18); ctx[i ? 'lineTo' : 'moveTo']((px - cx + halfT) / (2 * halfT) * PX, (py - cy + halfT) / (2 * halfT) * PX); } ctx.stroke(); }
      g.drawImage(left, 0, 46); g.drawImage(right, PX + 20, 46); g.fillStyle = '#dfe6f2'; g.font = '600 20px system-ui'; g.fillText(`${name}: Boden heute (Satellit, Ausschnitt ${VIEW} m)`, 12, 30);
      const cred = A.credits(used).join(', '); g.fillText(used.size ? `scharfer Streifen: ${[...used].join('+')} Zoom ${zoom}, ${got} Kacheln in ${ms} ms${miss ? ', ' + miss + ' fehlen' : ''}  ${cred}` : 'kein offener Dienst: es bleibt beim Satellitenbild', PX + 32, 30);
      const blob = await c.convertToBlob({ type: 'image/png' }), buf = new Uint8Array(await blob.arrayBuffer()); let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode(...buf.subarray(i, i + 0x8000));
      return { png: btoa(bin), got, miss, ms, zoom, used: [...used], patches: n };
    }, { name, path, tier: TIER });
    const file = `${out}/luft-${name.toLowerCase().replace(/ü/g, 'ue').replace(/ö/g, 'oe').replace(/[^a-z0-9]+/g, '-')}${TIER === 2 ? '' : '-stufe' + TIER}.png`; writeFileSync(file, Buffer.from(res.png, 'base64'));
    console.log(`${res.used.length ? 'ok  ' : 'ohne'} ${name.padEnd(14)} ${res.used.join('+').padEnd(8)} Zoom ${res.zoom} | ${res.patches} Stücke, ${res.got} Kacheln, ${res.miss} fehlen | ${res.ms} ms | ${file} (${Date.now() - t0} ms)`);
  }
}

if (mode === 'strecken') {
  const unsure = rest.includes('unsicher'), jobs = routes.map(r => { const t = decode(r.pts), L = length(t); return { id: r.id, land: r.land, pts: [.02, .25, .5, .75, .98].map(f => { const p = at(t, L * f); return [p.lat, p.lon]; }) }; });
  const t0 = Date.now(), res = await page.evaluate(async ({ jobs, unsure }) => {
    const A = window.A, kit = { make: (w, h) => new OffscreenCanvas(w, h) };
    return Promise.all(jobs.map(async j => ({ id: j.id, land: j.land, hits: await Promise.all(j.pts.map(async ([lat, lon]) => { const chain = A.aerialFor(lat, lon, { unsure }); if (!chain.length) return '';
      const zoom = A.zoomFor(chain[0], lat, 17), [fx, fy] = A.frac(lat, lon, zoom), x = Math.floor(fx), y = Math.floor(fy), made = await A.compose({ z: zoom, x, y, zoom, size: 256, tiles: [[x, y]], u0: 0, v0: 0, span: 1 }, chain, kit, { timeout: 12000 }); return made ? made.used[0] : ''; })) })));
  }, { jobs, unsure });
  const sharp = res.filter(r => r.hits.filter(Boolean).length >= 3), by = new Map(), lands = new Map();
  for (const r of sharp) { const top = r.hits.filter(Boolean).sort((a, b) => r.hits.filter(h => h === b).length - r.hits.filter(h => h === a).length)[0]; by.set(top, (by.get(top) ?? 0) + 1); }
  for (const r of res) { const l = lands.get(r.land) ?? [0, 0]; l[1]++; if (sharp.includes(r)) l[0]++; lands.set(r.land, l); }
  console.log(`${sharp.length} von ${res.length} Strecken bekommen scharfen Boden${unsure ? ' (mit unsicheren Diensten)' : ''}, geprüft in ${Math.round((Date.now() - t0) / 1000)} s`);
  console.log('je Dienst:', [...by].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} ${n}`).join(', '));
  console.log('je Land:', [...lands].sort((a, b) => b[1][1] - a[1][1]).map(([l, [a, b]]) => `${l} ${a}/${b}`).join(', '));
  console.log('teilweise:', res.filter(r => !sharp.includes(r) && r.hits.some(Boolean)).map(r => `${r.id} ${r.hits.filter(Boolean).length}/5`).join(', ') || 'keine');
  console.log('ohne:', res.filter(r => !r.hits.some(Boolean)).map(r => r.id).join(' '));
}
if (errors.length) console.log('FEHLER auf der Seite:', errors.slice(0, 5).join(' | '));
await browser.close();

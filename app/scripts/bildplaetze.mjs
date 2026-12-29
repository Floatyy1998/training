// Prüft, dass kein Material der 3D-Welt zu viele Bilder zugleich braucht: node scripts/bildplaetze.mjs [Adresse] [Bausätze mit Komma]. Ein Shader hat 16 Bildplätze, wir bleiben bei höchstens 14.
// Zeigt je Art und Grafikstufe den größten Wert und endet mit Code 1, wenn einer über der Grenze liegt oder ein Shader nicht übersetzt. ALLES=1 davor listet jedes Material
import { chromium } from 'playwright-core';
import { bildplatz } from './schlange.mjs';
const GRENZE = 14, url = process.argv[2] ?? 'http://localhost:4190', kits = process.argv[3]; let schlecht = 0, z = [];
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
try { const p = await b.newPage({ viewport: { width: 640, height: 400 } }); await p.goto(`${url}/dev/bildplaetze.html${kits ? '?k=' + kits : ''}`, { waitUntil: 'load', timeout: 60000 }); await p.waitForFunction(() => window.__ready || window.__error, null, { timeout: 240000 }); const r = await p.evaluate(() => ({ z: window.__plaetze ?? [], e: window.__error })); z = r.z; if (r.e) { schlecht++; console.log('FEHLER der Seite:', r.e.slice(0, 600)); } } catch (e) { schlecht++; console.log('FEHLER', e.message.slice(0, 400)); } finally { await b.close(); }
const arten = [...new Set(z.map(q => q.art))]; console.log('Art'.padEnd(34), 'Stufe 0  1  2  3');
for (const a of arten) console.log(a.padEnd(34), '     ', [0, 1, 2, 3].map(t => String(Math.max(0, ...z.filter(q => q.art === a && q.stufe === t).map(q => q.plaetze)) || '-').padStart(2)).join(' '));
if (process.env.ALLES) for (const q of z) console.log(q.stufe, q.art, q.name || '(ohne Namen)', q.plaetze, q.liste);
for (const q of z) if (q.plaetze > GRENZE || q.fehler) { schlecht++; console.log('FALSCH Stufe', q.stufe, q.art, q.name || '(ohne Namen)', q.plaetze, 'Plätze:', q.liste, q.fehler); }
// Was geprüft sein muss. Fehlt etwas davon, ist die Prüfung selbst lückenhaft und darf nicht "ok" melden: Art, Name, ab Stufe
const MUSS = [['Boden', /^boden-nah$/, 0], ['Boden mit Fels', /^boden-nah-fels$/, 0], ['Luftbild scharf mit Fels', /-scharf-fels$/, 0], ['Ferne mit Fels', /-fels$/, 0], ['Fahrbahn', /^fahrbahn$/, 0], ['Straßennetz', /./, 0], ['Bauteile', /^wand-verwittert$/, 1], ['Wasser kanal', /./, 0], ['Wasser meer', /./, 0], ...(kits ?? 'mitteleuropa,hochhaus,amsterdam,japan').split(',').flatMap(k => [['Bausatz ' + k, /\bkit-wand/, 0], ['Bausatz ' + k, /\bkit-flach/, 0], ['Bausatz ' + k, /\bkit-dach/, 0], ['Bausatz ' + k, /\bkit-teile/, 1]])];
for (const [art, name, ab] of MUSS) for (let t = ab; t < 4; t++) if (!z.some(q => q.stufe === t && q.art === art && name.test(q.name))) { schlecht++; console.log('FEHLT Stufe', t, art, String(name)); }
console.log(schlecht ? `FALSCH: ${schlecht} Befunde (Grenze ${GRENZE})` : `ok, höchstens ${Math.max(0, ...z.map(q => q.plaetze))} von 16 Bildplätzen (Grenze ${GRENZE}), ${z.length} Materialien`); process.exit(schlecht ? 1 : 0);

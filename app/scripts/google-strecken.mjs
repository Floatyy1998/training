// Auf welchen mitgelieferten Strecken gibt es Google Street View? Gespeichert wird nur ja, keine Bilder, Nummern oder Orte von Google.
// node scripts/google-strecken.mjs   Braucht VITE_GOOGLE in .env.local. Die Suche ist kostenlos, es öffnet sich kein Betrachter
import { chromium } from 'playwright-core'; import { readFileSync, writeFileSync } from 'node:fs'; import { at, decode, length } from '../src/lib/geo.ts';
const key = readFileSync('.env.local', 'utf8').match(/^VITE_GOOGLE=(.+)$/m)[1].trim(), all = JSON.parse(readFileSync('src/lib/classics.json', 'utf8')), N = 16;
const list = all.map(r => { const t = decode(r.pts), L = length(t); return [r.id, Array.from({ length: N }, (_, i) => { const q = at(t, L * (i + .5) / N); return [q.lat, q.lon]; })]; });
const b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage(); await p.route('http://localhost:4179/suche', r => r.fulfill({ contentType: 'text/html', body: '<p>Suche' })); await p.goto('http://localhost:4179/suche');
const res = await p.evaluate(async ({ key, list }) => {
  await new Promise((ok, no) => { window.cb = ok; const s = document.createElement('script'); s.src = `https://maps.googleapis.com/maps/api/js?key=${key}&loading=async&callback=cb`; s.onerror = no; document.head.append(s); }); const { StreetViewService } = await google.maps.importLibrary('streetView'), svc = new StreetViewService(), out = {}, jobs = list.flatMap(([id, v]) => v.map(q => [id, q])); let bad = 0;
  await Promise.all(Array.from({ length: 8 }, async () => { while (jobs.length) { const [id, [lat, lng]] = jobs.shift(); out[id] ??= 0; for (let n = 0; ; n++) try { await svc.getPanorama({ location: { lat, lng }, radius: 20, preference: 'nearest', sources: ['google', 'outdoor'] }); out[id]++; break; } catch (e) { if (e.code === 'ZERO_RESULTS' || /ZERO_RESULTS/.test(String(e))) break; if (n > 2) { bad++; break; } await new Promise(z => setTimeout(z, 1500)); } } })); return { out, bad };
}, { key, list }); await b.close();
if (res.bad) { console.log('Fehler bei', res.bad, 'Abfragen, nichts gespeichert'); process.exit(1); }
const yes = all.map(r => r.id).filter(id => res.out[id] >= N * .4); writeFileSync('src/lib/street-google.json', JSON.stringify(yes) + '\n'); console.log('Google ja:', yes.length, 'von', all.length, '| nein:', all.map(r => r.id).filter(id => !yes.includes(id)).join(' '));

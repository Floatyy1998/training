// Bilder der Begleittiere für die Auswahl vor dem Start, aus den echten Modellen: node scripts/welt/tier-bilder.mjs [Teil des Namens]. Schreibt public/models/tiere/bild/<modell>-<farbe>.webp (640 x 480)
// Nach jeder Änderung an einem Modell neu laufen lassen. Ein Browser, eine Seite, wartet auf einen freien Bildplatz
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs';

const ZIEL = new URL('../../public/models/tiere/bild/', import.meta.url), nur = process.argv[2] ?? '', STEHT = 'z=Stehen&t=2.4&a=38';
const BILDER = [...['gelb', 'schoko', 'schwarz'].map(f => [`hund_labrador-${f}`, `ids=hund_labrador:${f}&${STEHT}`]), ...JSON.parse(readFileSync(new URL('../../public/models/tiere/lama.json', import.meta.url), 'utf8')).varianten.map(v => v.id).map(f => [`lama-${f}`, `ids=lama:${f}&${STEHT}`]), ['giraffe', `ids=giraffe&${STEHT}`], ['elefant', `ids=elefant&${STEHT}`]].filter(x => x[0].includes(nur));
await bildplatz(3600000); mkdirSync(ZIEL, { recursive: true }); const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }); let schlecht = 0;
try {
  const p = await b.newPage({ viewport: { width: 640, height: 480 } }); await p.goto('http://localhost:4190/dev/tierschau.html', { waitUntil: 'load', timeout: 60000 }); await p.waitForFunction(() => window.__ready || window.__error, null, { timeout: 90000 });
  for (const [name, q] of BILDER) try { const zeig = () => p.evaluate(x => window.__zeig(x), q), t = await zeig().catch(async () => { await p.waitForFunction(() => window.__ready, null, { timeout: 90000 }); return zeig(); }), png = (await p.screenshot()).toString('base64'); const w = await p.evaluate(async s => { const i = new Image(); i.src = 'data:image/png;base64,' + s; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', .84).split(',')[1]; }, png); const d = Buffer.from(w, 'base64'); writeFileSync(new URL(name + '.webp', ZIEL), d); console.log('ok', name, Math.round(d.length / 1024) + ' KB', String(t).slice(0, 90)); } catch (e) { console.log('FEHLER', name, String(e).slice(0, 300)); schlecht++; }
  await p.close();
} finally { await Promise.race([b.close(), new Promise(r => setTimeout(r, 20000))]); process.exit(schlecht ? 1 : 0); }

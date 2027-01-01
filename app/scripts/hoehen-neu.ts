// Höhen der mitgelieferten Strecken aus dem Geländemodell neu berechnen: node scripts/hoehen-neu.ts <Ausgabe.json> [id,id]
// Die Höhen von BRouter liegen in Schluchten und Städten oft Dutzende Meter daneben. Hier gilt dieselbe Rechnung wie im Bild (folgeBoden): Dächer heraus, Brücken und Tunnel gerade
import { readFileSync, writeFileSync } from 'node:fs';
import { bodenVon } from './strassen-daten.ts';
import { ascent, decode, interp, length, type Track } from '../src/lib/geo.ts';
import { folgeBoden, frameOf, pathOf } from '../src/welt/worldgeo.ts';
const [, , aus, nur] = process.argv, alle = JSON.parse(readFileSync(new URL('../src/lib/classics.json', import.meta.url), 'utf8')).filter((r: { id: string }) => !nur || nur.split(',').includes(r.id));
const out: Record<string, number[]> = {}, zeile: string[] = [];
for (const r of alle) {
  const t: Track = decode(r.pts), f = frameOf(t), P = pathOf(t, f), g = await bodenVon(P, f); if (!g) { console.log('KEINE DATEN', r.id); continue; }
  folgeBoden(P, g, r.sport === 'bike'); const xs = Array.from({ length: P.n }, (_, i) => i * P.step), k = length(t) / P.total, neu = t.d.map(d => interp(xs, Array.from(P.y), d / k));
  out[r.id] = neu.map(v => Math.round(v * 10) / 10); const m = (e: number[]) => { let s = 0; for (let i = 0; i < t.d.length; i++) { const a = interp(t.d, e, Math.max(0, t.d[i] - 25)), b = interp(t.d, e, Math.min(length(t), t.d[i] + 25)); s = Math.max(s, Math.abs(b - a) / 50 * 100); } return s; }, S = (e: number[]) => `${e[0].toFixed(0)}→${e[e.length - 1].toFixed(0)} min ${Math.min(...e).toFixed(0)} max ${Math.max(...e).toFixed(0)} rauf ${ascent(e).toFixed(0)} steil ${m(e).toFixed(0)}%`;
  zeile.push(`${r.id.padEnd(16)} ${(length(t) / 1000).toFixed(1).padStart(5)} km | alt ${S(t.ele).padEnd(56)} | neu ${S(neu)}`);
}
writeFileSync(aus, JSON.stringify(out)); console.log(zeile.join('\n'));

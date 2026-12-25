// Straßenbilder der mitgelieferten Strecken vorbereiten: node scripts/strassen.ts <Zwischenspeicher> [Sekunden] [Strecken …]
// Braucht VITE_MAPILLARY in .env.local. Schreibt public/strasse/*.json und src/lib/street.json, macht beim nächsten Aufruf weiter
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { VectorTile } from '@mapbox/vector-tile'; import { PbfReader } from 'pbf';
import { decode } from '../src/lib/geo.ts'; import { apart, choose, coverage, gather, lookup, type Found } from '../src/lib/streetpick.ts';
const [dir, secs = '80', ...only] = process.argv.slice(2), end = Date.now() + +secs * 1000, token = readFileSync('.env.local', 'utf8').match(/^VITE_MAPILLARY=(.+)$/m)![1].trim();
const all: { id: string; len: number; pts: string }[] = JSON.parse(readFileSync('src/lib/classics.json', 'utf8')), out = 'public/strasse', done = `${dir}/fertig`; mkdirSync(out, { recursive: true }); mkdirSync(done, { recursive: true });
const get = async (u: string) => { for (let n = 0; ; n++) try { const r = await fetch(u, { signal: AbortSignal.timeout(40000) }); if (r.status === 404 || r.status === 204) return null; if (!r.ok) throw new Error('HTTP ' + r.status); return r; } catch (e) { if (n > 2) throw e; await new Promise(z => setTimeout(z, 1500 * (n + 1))); } };
type Row = [string, number, number, number, number, string, number, number, number];
type Raw = { computed_compass_angle?: number; compass_angle?: number; thumb_1024_url?: string };
const detail = async (p: string[]) => { for (let n = 0; ; n++) try { return await lookup<Raw>(p, 'id,computed_compass_angle,compass_angle,thumb_1024_url', token); } catch (e) { if (n > 3) throw e; await new Promise(z => setTimeout(z, 8000 * (n + 1))); } };
const list = all.filter(r => (!only.length || only.includes(r.id)) && (only.length || !existsSync(`${done}/${r.id}.json`)));
const one = async (r: typeof all[number]) => {
  const t = decode(r.pts), total = t.d[t.d.length - 1], file = `${dir}/${r.id}.json`;
  if (!existsSync(file)) { const f = await gather(t, async (x, y) => { const q = await get(`https://tiles.mapillary.com/maps/vtp/mly1_public/2/14/${x}/${y}?access_token=${encodeURIComponent(token)}`), b = q && await q.arrayBuffer(); return b?.byteLength ? new VectorTile(new PbfReader(b)) : null; }); writeFileSync(file, JSON.stringify(f.map(p => [p.id, +p.d.toFixed(1), +p.off.toFixed(1), Math.round(p.dir), p.pano ? 1 : 0, p.seq, Math.round(p.day), Math.round(p.way), +p.q.toFixed(2)]))); }
  let found: Found[] = (JSON.parse(readFileSync(file, 'utf8')) as Row[]).map(([id, d, off, dir, pano, seq, day, way, q]) => ({ id, d, off, dir, pano: !!pano, seq, day, way, q })), best = choose(found, total);
  // Die berechnete Blickrichtung stimmt oft besser als der Kompass der Kamera. Falsche Bilder raus, neu wählen
  const seen = new Set<string>();
  for (let n = 0; n < 4 && coverage(best, total) >= .3; n++) {
    const ids = best.map(p => p.id).filter(x => !seen.has(x)), bad = new Set<string>(), real = new Map<string, number>(); if (!ids.length) break;
    const parts: string[][] = []; for (let i = 0; i < ids.length; i += 50) parts.push(ids.slice(i, i + 50));
    for (let i = 0; i < parts.length; i += 3) for (const [k, q] of (await Promise.all(parts.slice(i, i + 3).map(p => detail(p)))).entries()) { for (const id of parts[i + k]) { seen.add(id); const x = q[id]; if (!x?.thumb_1024_url) bad.add(id); else real.set(id, x.computed_compass_angle ?? x.compass_angle ?? -1); } }
    found = found.filter(p => !bad.has(p.id) && !(!p.pano && real.has(p.id) && apart(real.get(p.id)!, p.way) > 45)); best = choose(found, total);
  }
  const share = Math.round(coverage(best, total) * 100); let last = 0; const target = `${out}/${r.id}.json`;
  if (share >= 30) writeFileSync(target, JSON.stringify(best.map(p => { const d = Math.max(last, Math.round(p.d)), row = [p.id, d - last]; last = d; return row; }))); else rmSync(target, { force: true });
  writeFileSync(`${done}/${r.id}.json`, String(share)); console.log(String(share).padStart(3) + ' %', r.id.padEnd(18), best.length, 'Bilder');
};
await Promise.all([0, 1].map(async () => { while (list.length && Date.now() < end) { const r = list.shift()!; try { await one(r); } catch (e) { console.log('FEHLER', r.id, (e as Error).message); } } }));
const index = Object.fromEntries(all.filter(r => existsSync(`${done}/${r.id}.json`)).map(r => [r.id, +readFileSync(`${done}/${r.id}.json`, 'utf8')] as const).filter(x => x[1] >= 30)); writeFileSync('src/lib/street.json', JSON.stringify(index) + '\n');
console.log('offen', list.length, '| mit Straßenansicht', Object.keys(index).length, '| ab 80 %', Object.values(index).filter(v => v >= 80).length);

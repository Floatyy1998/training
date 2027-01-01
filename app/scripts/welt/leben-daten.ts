// Das Lebensnetz an echten Orten ohne Browser: Straßennetz bauen wie die Welt und daraus die Streifen, auf denen Menschen gehen
import { existsSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { VectorTile } from '@mapbox/vector-tile';
import { PbfReader } from 'pbf';
import { site, type Place, type Site } from '../strassen-daten.ts';
import { belegt, drivesLeft, roads, type RoadsOut } from '../../src/welt/worldroads.ts';
import { hang, hangHoehe } from '../../src/welt/worldhang.ts';
import { finder } from '../../src/welt/worldgeo.ts';
import { ABSTAND, hindernisse, lebensnetz, type Lebensnetz, type Linie, type Vorgabe } from '../../src/welt/worldleben.ts';
import { moebelkreise, moebliere, type Moebelsatz } from '../../src/welt/strassenmoebel.ts';
import { liegeplaetze } from '../../src/welt/worldlebenboote.ts';
import { schutzgebiete, type Ebene } from '../../src/welt/strassenmoebelschutz.ts';

// Eine hängende Verbindung zum Kartendienst hielt die Prüfung sonst für immer an. Nach 20 s bricht sie ab, der Lader versucht es dann noch einmal
{ const holen = globalThis.fetch; globalThis.fetch = async (u, o) => { const t = Date.now(); try { return await holen(u, { ...o, signal: o?.signal ?? AbortSignal.timeout(20000) }); } finally { if (Date.now() - t > 5000 || process.env.NETZ) console.warn("  Netz", Math.round((Date.now() - t) / 100) / 10, "s", String(u).slice(0, 90)); } }; }

export type Lebensort = { /** festgemachte Boote und die Zeit dafür */ boote: Float32Array; msBoote: number; S: Site; out: RoadsOut; N: Lebensnetz; ms: number; M: Moebelsatz; msMoebel: number; linien: Linie[]; belegt(x: number, z: number): number; /** Höhe, auf der man steht */ hoch(x: number, z: number): number; /** steht hier im Umkreis kein Haus? */ frei(x: number, z: number, r: number): boolean; strecke(x: number, z: number): number };
/** Kanäle und Flüsse der Karte wie im Worker, aus der schon geladenen Kachel */
function wasserwege(S: Site): NonNullable<Vorgabe['wasser']> { const f = join(tmpdir(), 'rampe-strassen', `14-${S.tile[0]}-${S.tile[1]}.pbf`), aus: NonNullable<Vorgabe['wasser']> = []; if (!existsSync(f)) return aus; const l = new VectorTile(new PbfReader(readFileSync(f))).layers.waterway; for (let i = 0; i < (l?.length ?? 0); i++) { const q = l.feature(i), p = q.properties; if (q.type !== 2 || p.brunnel === 'tunnel' || p.class !== 'canal' && p.class !== 'river') continue; for (const g of q.loadGeometry()) aus.push({ art: p.class === 'river' ? 'fluss' : 'kanal', pts: g.flatMap(e => [S.X(e.x / l.extent), S.Z(e.y / l.extent)]) }); } return aus; }
/** Ebenen der schon geladenen Kachel, wie layer() im Worker */ const ebene = (S: Site): Ebene => { const f = join(tmpdir(), 'rampe-strassen', `14-${S.tile[0]}-${S.tile[1]}.pbf`), v = existsSync(f) ? new VectorTile(new PbfReader(readFileSync(f))) : null; return (n, je) => { const l = v?.layers[n]; for (let i = 0; i < (l?.length ?? 0); i++) { const q = l!.feature(i); je(q, q.properties, l!); } }; };
export async function lebensort(p: Place): Promise<Lebensort> {
  const S = await site(p, 3), I = S.in; let linien: Linie[] = []; const out = roads({ ...I, probe: l => { linien = l as Linie[]; } }), T = I.terrain, n = T.n, x0 = T.pos[0], x1 = T.pos[n * 3], z0 = T.pos[2], z1 = T.pos[n * (n + 1) * 3 + 2];
  const l = out.sheets.filter(s => s.kind < 3), pos = new Float32Array(l.reduce((s, q) => s + q.pos.length, 0)), idx = new Uint32Array(l.reduce((s, q) => s + q.idx.length, 0)); { let a = 0, b = 0; for (const s of l) { const o = a / 3; pos.set(s.pos, a); a += s.pos.length; for (let i = 0; i < s.idx.length; i++) idx[b++] = s.idx[i] + o; } } const belag = hang(pos, idx), berg = out.bank ? hang(out.bank.pos, out.bank.idx) : null;
  const zz = (q: number) => T.pos[q * (n + 1) * 3 + 2], boden = (x: number, z: number) => { const a = Math.max(0, Math.min(n - 1, Math.floor((x - x0) / (x1 - x0) * n))); let b = Math.max(0, Math.min(n - 1, Math.floor((z - z0) / (z1 - z0) * n))); while (b > 0 && z < zz(b)) b--; while (b < n - 1 && z > zz(b + 1)) b++; const s = (x - T.pos[a * 3]) / (T.pos[a * 3 + 3] - T.pos[a * 3]), t = (z - zz(b)) / (zz(b + 1) - zz(b)), h = (i: number, j: number) => T.pos[(j * (n + 1) + i) * 3 + 1]; const g = (h(a, b) * (1 - s) + h(a + 1, b) * s) * (1 - t) + (h(a, b + 1) * (1 - s) + h(a + 1, b + 1) * s) * t, q = berg ? hangHoehe(berg, x, z) : NaN; return q > g ? q : g; };
  const hoch = (x: number, z: number) => { const y = boden(x, z), s = belag ? hangHoehe(belag, x, z) : NaN; return s > y && s < y + .6 ? s : y; }, find = I.path ? finder(I.path) : null, t0 = process.threadCpuUsage().user / 1000;
  const V: Vorgabe = { schutz: schutzgebiete(ebene(S), (u, v) => [S.X(u), S.Z(v)]), linien, flaechen: S.ways.filter(w => w.area), rand: [x0, z0, x1, z1], haeuser: I.haus as number[][], staemme: [], nass: I.wet!, belegt: (x, z) => belegt(out.taken, x, z), hoch, strecke: (x, z, r) => find?.(x, z, r)?.dist ?? null, stadt: I.built!, wasser: wasserwege(S), spiegel: () => 0 }, stil = I.style!; { const kx = 111320 * Math.cos(I.lat! * Math.PI / 180), n = 2 ** 14, lon0 = S.tile[0] / n * 360 - 180, lat0 = Math.atan(Math.sinh(Math.PI * (1 - 2 * S.tile[1] / n))) * 180 / Math.PI; V.boote = liegeplaetze({ ...V, ufer: I.water ?? [], stil, lat: I.lat!, lon: I.lon!, ort: (a, b) => [x0 + (b - lon0) * kx, z0 + (lat0 - a) * 110574] }); } const tb = process.threadCpuUsage().user / 1000, M = moebliere({ ...V, stil, halb: I.half, links: drivesLeft(I.lat, I.lon), lat: (() => { const n = 2 ** 14, b = (y: number) => Math.atan(Math.sinh(Math.PI * (1 - 2 * y / n))) * 180 / Math.PI; return (b(S.tile[1]) + b(S.tile[1] + 1)) / 2; })(), lon: (S.tile[0] + .5) / 2 ** 14 * 360 - 180 /* Mitte der Kachel wie im Worker */ }), t1 = process.threadCpuUsage().user / 1000;
  const N = lebensnetz({ ...V, staemme: moebelkreise(M), band: I.half! + ABSTAND });
  return { boote: V.boote!, msBoote: tb - t0, S, out, N, M, linien, belegt: V.belegt, msMoebel: t1 - tb, ms: process.threadCpuUsage().user / 1000 - t1, hoch, frei: hindernisse(I.haus as number[][]), strecke: (x, z) => find?.(x, z, 9)?.dist ?? 99 };
}

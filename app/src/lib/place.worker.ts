// Straßen und Orte aus denselben Kacheln wie die Karte. Eigener Faden, damit die Steuerung des Laufbands nicht stockt
import { VectorTile } from '@mapbox/vector-tile';
import { PbfReader } from 'pbf';
import { label, pick, type Named } from './placepick';
type Raw = { kind: Named['kind']; cls: string; rank: number; name: string; lines: [number, number][][] };
const SIGHT = ['attraction', 'castle', 'monument', 'park', 'garden', 'zoo', 'stadium', 'museum'];
let source: Promise<string> | null = null; const tiles = new Map<string, Promise<Raw[]>>(); let last: string | null = null, lastKey = '';

async function json(url: string) { const r = await fetch(url); if (!r.ok) throw new Error('Karte ' + r.status); return r; }
const template = () => source ??= json('https://tiles.openfreemap.org/planet').then(r => r.json()).then(j => j.tiles[0] as string).catch(e => { source = null; throw e; });
/** Namen einer Kachel, Koordinaten als Anteil der Weltkarte */
function tile(z: number, x: number, y: number) {
  const k = `${z}/${x}/${y}`; let t = tiles.get(k); if (t) return t;
  t = (async () => {
    const r = await fetch((await template()).replace('{z}/{x}/{y}', k)); if (r.status === 404) return []; if (!r.ok) throw new Error('Karte ' + r.status);
    const b = await r.arrayBuffer(); if (!b.byteLength) return [];
    const v = new VectorTile(new PbfReader(b)), out: Raw[] = [], n = 2 ** z;
    for (const [layer, kind] of (z === 14 ? [['transportation_name', 'street'], ['poi', 'sight'], ['place', 'place']] : [['place', 'place']]) as [string, Named['kind']][]) {
      const l = v.layers[layer]; if (!l) continue;
      for (let i = 0; i < l.length; i++) {
        const f = l.feature(i), p = f.properties, cls = String(p.class); // Sehenswürdigkeiten nur, wenn sie bekannt genug für einen deutschen Namen sind, sonst steht dort jeder Aussichtspunkt
        if (kind === 'sight' && (!SIGHT.includes(cls) || cls !== 'park' && cls !== 'garden' && !p['name:de']) || kind === 'street' && /rail|transit|ferry|aerialway/.test(cls)) continue;
        const name = label(p, kind); if (name) out.push({ kind, cls, rank: Number(p.rank ?? 99), name, lines: f.loadGeometry().map(g => g.map(q => [(x + q.x / l.extent) / n, (y + q.y / l.extent) / n] as [number, number])) });
      }
    }
    return out;
  })();
  tiles.set(k, t); t.catch(() => tiles.delete(k)); if (tiles.size > 24) tiles.delete(tiles.keys().next().value!); return t;
}

self.onmessage = async (e: MessageEvent<{ id: number; key: string; lat: number; lon: number }>) => {
  const { id, key, lat, lon } = e.data;
  try {
    const s = Math.sin(lat * Math.PI / 180), X = (lon + 180) / 360, Y = .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI), mpp = 40075016 * Math.cos(lat * Math.PI / 180), all: Named[] = [];
    const want = new Set<string>(); for (const [z, edge] of [[14, .35], [11, .5]]) for (const a of [-edge, edge]) for (const b of [-edge, edge]) want.add([z, Math.floor(X * 2 ** z + a), Math.floor(Y * 2 ** z + b)].join());
    for (const l of await Promise.all([...want].map(k => { const [z, x, y] = k.split(',').map(Number); return tile(z, x, y); }))) for (const f of l) {
      const lines = f.lines.map(g => g.map(([x, y]) => [(x - X) * mpp, (y - Y) * mpp] as [number, number])), reach = f.kind === 'place' ? 15000 : 200;
      if (lines.some(g => g.some(([x, y]) => Math.hypot(x, y) < reach + (f.kind === 'street' ? 2000 : 0)))) all.push({ ...f, lines });
    }
    if (key !== lastKey) { last = null; lastKey = key; } const spot = pick(all, last); last = spot.street; self.postMessage({ id, spot });
  } catch { self.postMessage({ id, spot: null }); }
};

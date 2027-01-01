// Rechnet ohne Browser aus, was ein einzelnes Begleittier je Grafikstufe kostet: Dreiecke, die gezeichnet werden, und Grafikspeicher.
// Aufruf: node scripts/welt/tier-last.ts [art …]. Gleiche Regeln wie src/welt/tiere/tiere.ts (Netzwahl, Schalen, halbe Bilder). Grenzen: Stufe 3 höchstens 60 MB und 40.000 Dreiecke, Stufe 0 höchstens 6 MB und 4.000
import { existsSync, readFileSync, readdirSync } from 'node:fs';
const DIR = new URL('../../public/models/tiere/', import.meta.url), lies = (f: string) => readFileSync(new URL(f, DIR));
/** Breite und Höhe eines WebP-Bilds aus dem Dateikopf */
function groesse(f: string): [number, number] { const b = lies(f), k = b.toString('latin1', 12, 16); return k === 'VP8X' ? [1 + b.readUIntLE(24, 3), 1 + b.readUIntLE(27, 3)] : k === 'VP8L' ? [1 + (b.readUInt32LE(21) & 16383), 1 + (b.readUInt32LE(21) >> 14 & 16383)] : [b.readUInt16LE(26) & 16383, b.readUInt16LE(28) & 16383]; }
const MB = 1024 * 1024, karte = (f: string) => { const [w, h] = groesse(f); return w * h * 4 * 4 / 3 / MB; };
const GRENZE = [[4000, 6], [12000, 12], [30000, 60], [40000, 60]], arten = process.argv.slice(2).length ? process.argv.slice(2) : readdirSync(DIR).filter(f => f.endsWith('.json')).map(f => f.slice(0, -5)); let schlecht = 0;
for (const art of arten) {
  if (!existsSync(new URL(art + '.json', DIR))) { console.log(art, 'fehlt'); continue; } const plan = JSON.parse(lies(art + '.json').toString()); if (!plan.glb || !plan.varianten) continue;
  const g = lies(plan.glb), jl = g.readUInt32LE(12), js = JSON.parse(g.toString('utf8', 20, 20 + jl)), bin = g.subarray(28 + jl), acc = (i: number) => js.accessors[i], netz: Record<string, { tris: number; bytes: number; fell: number }> = {};
  for (const n of js.nodes) { if (n.mesh === undefined) continue; const p = js.meshes[n.mesh].primitives[0], ix = acc(p.indices), tris = ix.count / 3, ecken = acc(p.attributes.POSITION).count, col = p.attributes.COLOR_0; let fell = tris;
    if (col !== undefined) { const c = acc(col), v = js.bufferViews[c.bufferView], w = ({ 5121: 1, 5123: 2, 5126: 4 } as Record<number, number>)[c.componentType], s = v.byteStride ?? 4 * w, o = (v.byteOffset ?? 0) + (c.byteOffset ?? 0), rot = (i: number) => w === 1 ? bin[o + i * s] / 255 : w === 2 ? bin.readUInt16LE(o + i * s) / 65535 : bin.readFloatLE(o + i * s), iv = js.bufferViews[ix.bufferView], io = (iv.byteOffset ?? 0) + (ix.byteOffset ?? 0), at = (i: number) => ix.componentType === 5123 ? bin.readUInt16LE(io + i * 2) : bin.readUInt32LE(io + i * 4); fell = 0; for (let k = 0; k < ix.count; k += 3) if (Math.max(rot(at(k)), rot(at(k + 1)), rot(at(k + 2))) > .025) fell++; }
    netz[n.name] = { tris, bytes: ecken * (12 + 12 + 8 + 4 + 4 + 4) + ix.count * 2, fell }; }
  const zub = Object.keys(plan.zubehoer ?? {}).slice(0, 1);
  for (const st of [0, 1, 2, 3]) { const halb = st < 2 && plan.halb, name = (f?: string) => f && (halb ? f.replace(/\.webp$/, '.h.webp') : f), lod = st > 1 ? 'nah' : st ? 'mittel' : 'fern', schalen = plan.fell && st > 1 ? plan.fell.schichten?.[st - 2] ?? [12, 22][st - 2] : 0;
    let tris = netz[lod].tris, geo = netz[lod].bytes; if (schalen) { tris += schalen * netz.nah.fell; geo += netz.nah.bytes; } if (st > 0 && netz.locken) { tris += netz.locken.tris; geo += netz.locken.bytes; } for (const z of zub) if (netz['zub_' + z]) { tris += netz['zub_' + z].tris; geo += netz['zub_' + z].bytes; }
    const bilder = [plan.varianten[0].farbe, plan.texturen.normal, plan.texturen.orm, plan.texturen.locken].map(name).filter(Boolean) as string[], mb = bilder.reduce((s, f) => s + karte(f), 0) + 512 * 512 * 4 * 4 / 3 / MB + geo / MB, ok = tris <= GRENZE[st][0] && mb <= GRENZE[st][1]; if (!ok) schlecht++;
    console.log(`${ok ? 'ok    ' : 'ZUVIEL'} ${art.padEnd(16)} Stufe ${st}  ${String(Math.round(tris)).padStart(7)} Dreiecke  ${mb.toFixed(1).padStart(5)} MB  ${schalen ? `${schalen} Schalen x ${netz.nah.fell}` : 'ohne Schalen'}`); }
}
process.exitCode = schlecht ? 1 : 0;

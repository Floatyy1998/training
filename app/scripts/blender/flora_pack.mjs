// Pflanzen der 3D-Welt: macht aus den Rohdaten von flora.py das fertige Paket.
// Netze werden gerundet (KHR_mesh_quantization) und gestaucht (EXT_meshopt_compression), in zwei Dateien: <Paket>.glb (mittlere Stufe und Kleines) und <Paket>_nah.glb (nahe Stufe, nur starke Geräte).
// Bilder werden WebP, je in voller und halber Größe (_k) für schwache Geräte.
// Aufruf: node scripts/blender/flora_pack.mjs <Paket> <Rohordner> <Zielordner> <Ordner mit node_modules für meshoptimizer> <Ordner mit node_modules für sharp>
import { readFileSync, writeFileSync, existsSync, statSync } from 'node:fs';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const [pack, src, out, modsA, modsB] = process.argv.slice(2);
const need = (dir, name) => createRequire(pathToFileURL(dir.replace(/\\/g, '/') + '/x.js'))(name);
const { MeshoptEncoder } = need(modsA, 'meshoptimizer'), sharp = need(modsB, 'sharp'); await MeshoptEncoder.ready;
const UVK = 32; // Rindenkoordinaten laufen über viele Kacheln: geteilt durch UVK gespeichert, die Seite stellt die Kachelung wieder her

const raw = readFileSync(`${src}/${pack}.roh.glb`), jl = raw.readUInt32LE(12), G = JSON.parse(raw.subarray(20, 20 + jl).toString()), bin = raw.subarray(20 + jl + 8), info = JSON.parse(readFileSync(`${src}/${pack}.json`, 'utf8'));
const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const read = i => { const a = G.accessors[i], v = G.bufferViews[a.bufferView], T = CT[a.componentType], n = a.count * NC[a.type], b = bin.buffer.slice(bin.byteOffset + v.byteOffset, bin.byteOffset + v.byteOffset + n * T.BYTES_PER_ELEMENT); return new T(b); };

function build(names) {
  const chunks = [], views = [], accs = [], meshes = [], nodes = []; let off = 0, plain = 0, tris = 0;
  const push = (data, count, stride, mode) => { const enc = mode === 'TRIANGLES' ? MeshoptEncoder.encodeIndexBuffer(data, count, stride) : MeshoptEncoder.encodeVertexBuffer(data, count, stride); while (off % 4) { chunks.push(new Uint8Array(1)); off++; }
    views.push({ buffer: 1, byteOffset: plain, byteLength: count * stride, ...(mode === 'TRIANGLES' ? {} : { byteStride: stride }), extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: off, byteLength: enc.byteLength, byteStride: stride, count, mode } } }); chunks.push(enc); off += enc.byteLength; plain += count * stride; plain += (4 - plain % 4) % 4; return views.length - 1; };
  for (const nd of G.nodes) {
    if (!names.includes(nd.name)) continue; const m = G.meshes[nd.mesh], prims = m.primitives.map(p => ({ p, pos: read(p.attributes.POSITION), nor: read(p.attributes.NORMAL), uv: read(p.attributes.TEXCOORD_0), wind: read(p.attributes._WIND), idx: read(p.indices) }));
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const q of prims) for (let i = 0; i < q.pos.length; i++) { lo[i % 3] = Math.min(lo[i % 3], q.pos[i]); hi[i % 3] = Math.max(hi[i % 3], q.pos[i]); }
    const c = lo.map((v, i) => (v + hi[i]) / 2), e = Math.max(...hi.map((v, i) => (v - lo[i]) / 2)) || 1, outP = [];
    for (const q of prims) {
      const n = q.pos.length / 3, bark = (G.materials[q.p.material].name || '').startsWith('rinde'), [remap, unique] = MeshoptEncoder.reorderMesh(q.idx, true, true), big = unique > 65535;
      const P = new Int16Array(unique * 4), N = new Int8Array(unique * 4), U = new Uint16Array(unique * 2), W = new Uint8Array(unique * 4), I = big ? new Uint32Array(q.idx.length) : new Uint16Array(q.idx.length);
      for (let i = 0; i < n; i++) { const j = remap[i]; if (j === 0xffffffff) continue; for (let k = 0; k < 3; k++) { P[j * 4 + k] = Math.round((q.pos[i * 3 + k] - c[k]) / e * 32767); N[j * 4 + k] = Math.round(Math.max(-1, Math.min(1, q.nor[i * 3 + k])) * 127); }
        for (let k = 0; k < 2; k++) U[j * 2 + k] = Math.round(Math.max(0, Math.min(1, q.uv[i * 2 + k] / (bark ? UVK : 1))) * 65535); for (let k = 0; k < 4; k++) W[j * 4 + k] = q.wind[i * 4 + k]; }
      for (let i = 0; i < q.idx.length; i++) I[i] = q.idx[i]; // reorderMesh hat die Indizes schon umgeschrieben
      const acc = (view, comp, type, count, extra = {}) => { accs.push({ bufferView: view, componentType: comp, count, type, ...extra }); return accs.length - 1; }; tris += I.length / 3;
      outP.push({ attributes: { POSITION: acc(push(new Uint8Array(P.buffer), unique, 8, 'ATTRIBUTES'), 5122, 'VEC3', unique, { normalized: true, min: [-1, -1, -1], max: [1, 1, 1] }), NORMAL: acc(push(new Uint8Array(N.buffer), unique, 4, 'ATTRIBUTES'), 5120, 'VEC3', unique, { normalized: true }), TEXCOORD_0: acc(push(new Uint8Array(U.buffer), unique, 4, 'ATTRIBUTES'), 5123, 'VEC2', unique, { normalized: true }), _WIND: acc(push(W, unique, 4, 'ATTRIBUTES'), 5121, 'VEC4', unique, { normalized: true }) },
        indices: acc(push(new Uint8Array(I.buffer), I.length, big ? 4 : 2, 'TRIANGLES'), big ? 5125 : 5123, 'SCALAR', I.length), material: q.p.material });
    }
    meshes.push({ name: nd.name, primitives: outP }); nodes.push({ name: nd.name, mesh: meshes.length - 1, translation: c, scale: [e, e, e] });
  }
  while (off % 4) { chunks.push(new Uint8Array(1)); off++; }
  const json = { asset: { version: '2.0', generator: 'Rampe Flora' }, extensionsUsed: ['EXT_meshopt_compression', 'KHR_mesh_quantization'], extensionsRequired: ['EXT_meshopt_compression', 'KHR_mesh_quantization'], scene: 0, scenes: [{ nodes: nodes.map((_, i) => i) }], nodes, meshes, materials: G.materials, accessors: accs, bufferViews: views,
    buffers: [{ byteLength: off }, { byteLength: plain, extensions: { EXT_meshopt_compression: { fallback: true } } }] };
  let jb = Buffer.from(JSON.stringify(json)); while (jb.length % 4) jb = Buffer.concat([jb, Buffer.from(' ')]); const body = Buffer.concat(chunks.map(c => Buffer.from(c.buffer, c.byteOffset, c.byteLength))), head = Buffer.alloc(12); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + jb.length + 8 + body.length, 8);
  const h1 = Buffer.alloc(8); h1.writeUInt32LE(jb.length, 0); h1.writeUInt32LE(0x4e4f534a, 4); const h2 = Buffer.alloc(8); h2.writeUInt32LE(body.length, 0); h2.writeUInt32LE(0x004e4942, 4); return { glb: Buffer.concat([head, h1, jb, h2, body]), tris, count: nodes.length };
}

// Welche Netze wohin: die nahe Stufe von allem, was auch eine mittlere hat, kommt in die Datei für starke Geräte
const near = info.pflanzen.filter(p => p.mittel).map(p => p.nah), base = G.nodes.map(n => n.name).filter(n => !near.includes(n)), size = {};
const a = build(base); writeFileSync(`${out}/${pack}.glb`, a.glb); size.glb = a.glb.length;
if (near.length) { const b = build(near); writeFileSync(`${out}/${pack}_nah.glb`, b.glb); size.nah = b.glb.length; }

// Bilder
async function pic(name, normal, alpha, half = true) {
  const f = `${src}/${name}.png`; if (!existsSync(f)) return; const m = await sharp(f).metadata(), o = normal ? { quality: 90, effort: 5 } : { quality: 84, alphaQuality: 92, effort: 5 };
  const img = () => alpha ? sharp(f) : sharp(f).removeAlpha(); await img().webp(o).toFile(`${out}/${name}.webp`); size[name] = statSync(`${out}/${name}.webp`).size;
  if (half) { await img().resize(Math.round(m.width / 2), Math.round(m.height / 2), { kernel: 'lanczos3' }).webp(o).toFile(`${out}/${name}_k.webp`); size[name + '_k'] = statSync(`${out}/${name}_k.webp`).size; }
}
await pic(`${pack}_laub`, false, true); await pic(`${pack}_laub_n`, true, false); await pic(`${pack}_fern`, false, true); await pic(`${pack}_fern_n`, true, false);
for (const r of Object.values(info.rinden)) { await pic(r.bild, false, false); await pic(r.bild + '_n', true, false); }
info.uvk = UVK; info.bytes = size; info.nah = near.length ? `${pack}_nah` : null; writeFileSync(`${out}/${pack}.json`, JSON.stringify(info));
const sum = k => Object.entries(size).filter(([n]) => k(n)).reduce((s, [, v]) => s + v, 0), kb = v => Math.round(v / 1024) + ' KB';
console.log(`PAKET ${pack}: Netze ${kb(size.glb)} + nah ${kb(size.nah || 0)}, Bilder voll ${kb(sum(n => n !== 'glb' && n !== 'nah' && !n.endsWith('_k')))}, halb ${kb(sum(n => n.endsWith('_k')))}; stark ${kb(size.glb + (size.nah || 0) + sum(n => n !== 'glb' && n !== 'nah' && !n.endsWith('_k')))}, schwach ${kb(size.glb + sum(n => n.endsWith('_k') && !/_n_k$/.test(n)))}`);

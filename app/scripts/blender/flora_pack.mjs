// Pflanzen der 3D-Welt: macht aus den Rohdaten von flora.py das fertige Paket.
// Netze werden gerundet (KHR_mesh_quantization) und gestaucht (EXT_meshopt_compression), in zwei Dateien: <Paket>.glb (für alle Geräte: von jeder Art die erste Wuchsform, Holz der mittleren Stufe und die Plätze der Reiser)
// und <Paket>_nah.glb (starke Geräte: Holz der nahen Stufe und die weiteren Wuchsformen). Das Laub selbst steckt nur in den Plätzen, der Browser entfaltet es.
// Bilder werden WebP, je in voller und halber Größe (_k) für schwache Geräte, die Zweigkarten nur in voller, denn schwache Geräte zeichnen sie nie. Zu jedem Laubbild wird gemessen, wie sein Deckbild beim Verkleinern dünner wird: deck = Schwelle je Verkleinerungsstufe, bei der gleich viel stehen bleibt.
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
const box = list => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of list) for (let i = 0; i < p.length; i++) { lo[i % 3] = Math.min(lo[i % 3], p[i]); hi[i % 3] = Math.max(hi[i % 3], p[i]); } return { c: lo.map((v, i) => (v + hi[i]) / 2), e: Math.max(...hi.map((v, i) => (v - lo[i]) / 2)) || 1 }; };
const s8 = x => Math.round(Math.max(-1, Math.min(1, x)) * 127), u8 = x => Math.round(Math.max(0, Math.min(1, x)) * 255);

function build(names) {
  const chunks = [], views = [], accs = [], meshes = [], nodes = []; let off = 0, plain = 0, tris = 0;
  const push = (data, count, stride, mode) => { const enc = mode === 'TRIANGLES' ? MeshoptEncoder.encodeIndexBuffer(data, count, stride) : MeshoptEncoder.encodeVertexBuffer(data, count, stride); while (off % 4) { chunks.push(new Uint8Array(1)); off++; }
    views.push({ buffer: 1, byteOffset: plain, byteLength: count * stride, ...(mode === 'TRIANGLES' ? {} : { byteStride: stride }), extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: off, byteLength: enc.byteLength, byteStride: stride, count, mode } } }); chunks.push(enc); off += enc.byteLength; plain += count * stride; plain += (4 - plain % 4) % 4; return views.length - 1; };
  const acc = (view, comp, type, count, extra = {}) => { accs.push({ bufferView: view, componentType: comp, count, type, ...extra }); return accs.length - 1; };
  for (const nd of G.nodes) {
    if (!names.includes(nd.name)) continue; const m = G.meshes[nd.mesh], outP = [];
    if (m.primitives[0].mode === 0) { // Plätze der Reiser: Ort, Oberseite, Längsrichtung, Lichtrichtung und vier Zahlen (Größe, Nummer des Reises, Schwingen, Licht)
      const A = m.primitives[0].attributes, b = T => new Uint8Array(T.buffer);
      if (A._HOLZ !== undefined) { // Astwerk als Linienzüge: Ort und vier Zahlen (Wurzel aus Halbmesser / 0,8 m, Schwingen, Licht, Zeichen: 1 neuer Zug, 2 Stamm)
        const pos = read(A.POSITION), h = read(A._HOLZ), n = pos.length / 3, { c, e } = box([pos]), P = new Int16Array(n * 4), K = new Uint8Array(n * 4);
        for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) P[i * 4 + k] = Math.round((pos[i * 3 + k] - c[k]) / e * 32767); K[i * 4] = u8(Math.sqrt(h[i * 4] / .8)); K[i * 4 + 1] = u8(h[i * 4 + 1]); K[i * 4 + 2] = u8(h[i * 4 + 2]); K[i * 4 + 3] = h[i * 4 + 3]; }
        meshes.push({ name: nd.name, primitives: [{ mode: 0, attributes: { POSITION: acc(push(b(P), n, 8, 'ATTRIBUTES'), 5122, 'VEC3', n, { normalized: true, min: [-1, -1, -1], max: [1, 1, 1] }), _HOLZ: acc(push(K, n, 4, 'ATTRIBUTES'), 5121, 'VEC4', n) } }] }); nodes.push({ name: nd.name, mesh: meshes.length - 1, translation: c, scale: [e, e, e] }); continue;
      }
      const pos = read(A.POSITION), nor = read(A.NORMAL), dir = read(A._DIR), aus = read(A._AUS), kar = read(A._KARTE), n = pos.length / 3, { c, e } = box([pos]), order = MeshoptEncoder.reorderPoints(pos, 3);
      const P = new Int16Array(n * 4), N = new Int8Array(n * 4), D = new Int8Array(n * 4), L = new Int8Array(n * 4), K = new Uint8Array(n * 4);
      for (let i = 0; i < n; i++) { const j = order[i]; for (let k = 0; k < 3; k++) { P[j * 4 + k] = Math.round((pos[i * 3 + k] - c[k]) / e * 32767); N[j * 4 + k] = s8(nor[i * 3 + k]); D[j * 4 + k] = s8(dir[i * 3 + k]); L[j * 4 + k] = s8(aus[i * 3 + k]); } K[j * 4] = u8(kar[i * 4] / 4); K[j * 4 + 1] = kar[i * 4 + 1]; K[j * 4 + 2] = u8(kar[i * 4 + 2]); K[j * 4 + 3] = u8(kar[i * 4 + 3]); }
      outP.push({ mode: 0, attributes: { POSITION: acc(push(b(P), n, 8, 'ATTRIBUTES'), 5122, 'VEC3', n, { normalized: true, min: [-1, -1, -1], max: [1, 1, 1] }), NORMAL: acc(push(b(N), n, 4, 'ATTRIBUTES'), 5120, 'VEC3', n, { normalized: true }), _DIR: acc(push(b(D), n, 4, 'ATTRIBUTES'), 5120, 'VEC3', n, { normalized: true }), _AUS: acc(push(b(L), n, 4, 'ATTRIBUTES'), 5120, 'VEC3', n, { normalized: true }), _KARTE: acc(push(K, n, 4, 'ATTRIBUTES'), 5121, 'VEC4', n) } });
      meshes.push({ name: nd.name, primitives: outP }); nodes.push({ name: nd.name, mesh: meshes.length - 1, translation: c, scale: [e, e, e] }); continue;
    }
    const prims = m.primitives.map(p => ({ p, pos: read(p.attributes.POSITION), nor: read(p.attributes.NORMAL), uv: read(p.attributes.TEXCOORD_0), wind: read(p.attributes._WIND), idx: read(p.indices) })), { c, e } = box(prims.map(q => q.pos));
    for (const q of prims) {
      const n = q.pos.length / 3, bark = (G.materials[q.p.material].name || '').startsWith('rinde'), [remap, unique] = MeshoptEncoder.reorderMesh(q.idx, true, true), big = unique > 65535;
      const P = new Int16Array(unique * 4), N = new Int8Array(unique * 4), U = new Uint16Array(unique * 2), W = new Uint8Array(unique * 4), I = big ? new Uint32Array(q.idx.length) : new Uint16Array(q.idx.length);
      for (let i = 0; i < n; i++) { const j = remap[i]; if (j === 0xffffffff) continue; for (let k = 0; k < 3; k++) { P[j * 4 + k] = Math.round((q.pos[i * 3 + k] - c[k]) / e * 32767); N[j * 4 + k] = s8(q.nor[i * 3 + k]); }
        for (let k = 0; k < 2; k++) U[j * 2 + k] = Math.round(Math.max(0, Math.min(1, q.uv[i * 2 + k] / (bark ? UVK : 1))) * 65535); for (let k = 0; k < 4; k++) W[j * 4 + k] = q.wind[i * 4 + k]; }
      for (let i = 0; i < q.idx.length; i++) I[i] = q.idx[i]; // reorderMesh hat die Indizes schon umgeschrieben
      tris += I.length / 3;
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

// Welche Netze wohin: was schwache Geräte brauchen, in die erste Datei; nahe Stufe und weitere Wuchsformen in die zweite
const leicht = info.pflanzen.filter(p => p.fern || p.weit || !p.mittel && !p.holz || info.pflanzen.every(q => q.art !== p.art || !q.fern)).flatMap(p => [p.plaetze, p.holz, p.mittel ?? p.nah]).filter(Boolean), alle = G.nodes.map(n => n.name), size = {};
const a = build(alle.filter(n => leicht.includes(n))), rest = alle.filter(n => !leicht.includes(n)); writeFileSync(`${out}/${pack}.glb`, a.glb); size.glb = a.glb.length;
if (rest.length) { const b = build(rest); writeFileSync(`${out}/${pack}_nah.glb`, b.glb); size.nah = b.glb.length; }

// Bilder
// Dünne Zweige sind in den Vorlagen leicht violett. In Paketen ohne Blüten gibt es kein Violett: Blau nie über Grün, wo auch Rot darüber liegt
const OHNE_BLUETEN = new Set(['ahorn', 'linde', 'pappel', 'platane', 'polylepis']), holz = async f => { const { data: d, info: i } = await sharp(f).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); for (let q = 0; q < d.length; q += 4) if (d[q] > d[q + 1] && d[q + 2] > d[q + 1] * .9) d[q + 2] = Math.round(d[q + 1] * .9); return sharp(d, { raw: { width: i.width, height: i.height, channels: 4 } }).png().toBuffer(); };
async function pic(name, normal, alpha, scale = 1, q = 76, klein = .5) {
  let f = `${src}/${name}.png`; if (!existsSync(f)) return; const m = await sharp(f).metadata(); if (!normal && name.startsWith(pack) && OHNE_BLUETEN.has(pack)) f = await holz(f); const o = normal ? { quality: Math.min(q, 74), effort: 6 } : { quality: q, alphaQuality: 70, effort: 6, smartSubsample: true };
  const img = k => { const s = alpha ? sharp(f) : sharp(f).removeAlpha(); return k === 1 ? s : s.resize(Math.round(m.width * k), Math.round(m.height * k), { kernel: 'lanczos3' }); };
  await img(scale).webp(o).toFile(`${out}/${name}.webp`); size[name] = statSync(`${out}/${name}.webp`).size;
  if (!normal && !name.endsWith('_laub')) { await img(scale * klein).webp(o).toFile(`${out}/${name}_k.webp`); size[name + '_k'] = statSync(`${out}/${name}_k.webp`).size; }
  if (alpha) { // Deckbild Stufe um Stufe halbieren und die Schwelle suchen, bei der so viel stehen bleibt wie im vollen Bild
    let w = m.width, h = m.height, v = Float32Array.from(await sharp(f).extractChannel(3).raw().toBuffer(), x => x / 255); const share = v.reduce((s, x) => s + x, 0) / v.length, oben = Float32Array.from(v).sort(), deck = [+Math.min(.6, Math.max(.3, oben[Math.min(oben.length - 1, Math.floor((1 - share) * oben.length))])).toFixed(3)]; // so viel Fläche, wie das Laub wirklich deckt: Lücken bleiben Lücken
    for (let l = 1; l < 8 && w > 8 && h > 8; l++) { const W = w >> 1, H = h >> 1, n = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) n[y * W + x] = (v[2 * y * w + 2 * x] + v[2 * y * w + 2 * x + 1] + v[(2 * y + 1) * w + 2 * x] + v[(2 * y + 1) * w + 2 * x + 1]) / 4; v = n; w = W; h = H; const s = Float32Array.from(v).sort(); deck.push(+Math.max(.08, s[Math.min(s.length - 1, Math.floor((1 - share) * s.length))]).toFixed(3)); }
    (info.deck ??= {})[name.slice(pack.length + 1)] = deck;
  }
}
await pic(`${pack}_laub`, false, true); await pic(`${pack}_laub_n`, true, false, .5); await pic(`${pack}_ast`, false, true, 1, 72); await pic(`${pack}_ast_n`, true, false, .5); await pic(`${pack}_fern`, false, true, 1, 66, .75); await pic(`${pack}_fern_n`, true, false, .5);
for (const r of Object.values(info.rinden)) { await pic(r.bild, false, false, 1, 60, .5); await pic(r.bild + '_n', true, false, 1, 58); }
info.uvk = UVK; info.bytes = size; info.nah = rest.length ? `${pack}_nah` : null; writeFileSync(`${out}/${pack}.json`, JSON.stringify(info)); const js = statSync(`${out}/${pack}.json`).size;
const kb = v => Math.round(v / 1024) + ' KB', s = (...n) => n.reduce((x, k) => x + (size[k] ?? 0), 0), R = Object.values(info.rinden).map(r => r.bild), p = pack + '_';
console.log(`PAKET ${pack}: ${kb(js)} Text, Netze ${kb(size.glb)} + ${kb(size.nah || 0)}; Laub ${kb(s(p + 'laub'))} + ${kb(s(p + 'laub_n'))}, Ast ${kb(s(p + 'ast'))} + ${kb(s(p + 'ast_n'))}, Fern ${kb(s(p + 'fern'))} + ${kb(s(p + 'fern_n'))}, Rinden ${kb(s(...R, ...R.map(r => r + '_n')))}`);
console.log(`  Stufe 3: ${kb(js + s('glb', 'nah', p + 'laub', p + 'laub_n', p + 'ast', p + 'ast_n', p + 'fern', p + 'fern_n', ...R, ...R.map(r => r + '_n')))}, Stufe 0: ${kb(js + s('glb', p + 'ast_k', p + 'fern_k', ...R.map(r => r + '_k')))}; deck ${JSON.stringify(info.deck)}`);

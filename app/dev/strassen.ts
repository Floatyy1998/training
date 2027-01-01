// Werkstatt Straßennetz: echte Kartenkacheln und echte Höhen im Raster der Welt, graue Kästen als Häuser, Himmel und Licht der Welt. Nur zum Entwickeln, gehört nicht zur fertigen Seite
// Aufruf: /dev/strassen.html?n=<berlin|shibuya|toskana|alpen|venedig|amsterdam|manhattan>&t=<Stufe 0..3>&v=<rad|kreis>&s=<Meter auf der Strecke>&j=<n-te Kreuzung ab dort>&a=<Richtung>&e=<Höhenwinkel>&d=<Abstand>&h=<Blickhöhe>
//         &w=<Art oder Unterart eines Wegs, z. B. minor, rail, footway>&wi=<n-ter solcher Weg ab dem Punkt der Strecke>&v=weg (auf diesem Weg stehen und ihn entlang schauen)&dx=&dz= (Ziel verschieben)
//         &o=<Versatz quer bei v=rad>&r=0 (ohne Strecke)&alt=1 (Bodenbild mit den bisherigen Breiten und Farben der Welt)&g=flach (schiefe Ebene statt echter Höhen)&sport=run&mean=1 (mittlere Farben der Beläge ausgeben)
import { BackSide, BufferAttribute, BufferGeometry, CanvasTexture, DefaultLoadingManager, DirectionalLight, FogExp2, HemisphereLight, LinearMipmapLinearFilter, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Vector2, Vector3, WebGLRenderer } from 'three';
import { VectorTile } from '@mapbox/vector-tile';
import earcut from 'earcut';
import { PbfReader } from 'pbf';
import { look, tarmac } from '../src/welt/worldlook';
import { conform, finder, roadOf, type Path } from '../src/welt/worldgeo';
import { styleOf } from '../src/welt/worldstyle';
import { BILD, MATS, paintOf, REACH, roads, rulesOf, specOf, waysOf, type Way } from '../src/welt/worldroads';
import { roadLook } from '../src/welt/worldroadlook';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __tris?: number; __stats?: unknown };
/** Kachel in Zoom 14, Startpunkt der Teststrecke (Breite, Länge; null: Mitte), Art der Straße für die Strecke */
const PLACES: Record<string, { t: [number, number]; at: [number, number] | null; cls: RegExp; len: number; /** Blickpunkt (Breite, Länge) ohne Strecke, mit r=0 */ ziel?: [number, number] }> = {
  kreisel: { t: [8118, 5746], at: null, cls: /^secondary$/, len: 0, ziel: [47.2443, -1.6105] }, autobahn: { t: [8583, 5552], at: null, cls: /^motorway$/, len: 0, ziel: [50.0523, 8.5965] },
  berlin: { t: [8802, 5373], at: null, cls: /^(primary|secondary|tertiary)$/, len: 1100 }, shibuya: { t: [14549, 6452], at: null, cls: /^(primary|secondary|tertiary)$/, len: 1000 },
  toskana: { t: [8694, 5991], at: [43.4677, 11.0432], cls: /^(secondary|tertiary)$/, len: 1300 }, alpen: { t: [8668, 5793], at: [46.533, 10.474], cls: /^secondary$/, len: 1700 }, huez: { t: [8467, 5888], at: [45.0837, 6.0600], cls: /^secondary$/, len: 1700 },
  venedig: { t: [8753, 5865], at: null, cls: /^(path|minor)$/, len: 700 }, amsterdam: { t: [8414, 5384], at: null, cls: /^(secondary|tertiary|minor)$/, len: 1000 }, manhattan: { t: [4824, 6157], at: null, cls: /^(primary|secondary|tertiary)$/, len: 1200 } };
/** Die Tabelle, mit der die Welt Wege bisher ins Bodenbild malt (aus world.worker.ts), zum Vergleich */
const OLD: Record<string, [number, string]> = { motorway: [15, '#5b5f66'], trunk: [12, '#5b5f66'], primary: [10, '#60646b'], secondary: [8.5, '#60646b'], tertiary: [7.5, '#666a71'], minor: [6, '#6b6f76'], service: [4, '#70747a'], track: [2.8, '#a59a82'], path: [1.9, '#b5aa93'], rail: [1.8, '#4f4b49'], transit: [1.8, '#4f4b49'], busway: [6, '#666a71'], raceway: [8, '#60646b'] };

async function mean() {
  const out: string[] = [];
  for (const m of MATS) { if (m === 'stahl') continue; const im = new Image(); im.src = '/world/strasse/' + BILD[MATS.indexOf(m)].farbe + '_k.webp'; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d')!; g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data, s = [0, 0, 0];
    for (let i = 0; i < d.length; i += 4) for (let k = 0; k < 3; k++) { const v = d[i + k] / 255; s[k] += v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; } out.push(`${m}: [${s.map(v => (v / (d.length / 4)).toFixed(3)).join(', ')}]`); }
  info.textContent = out.join('\n'); W.__ready = true;
}

async function main() {
  if (q.get('mean')) return mean();
  const name = q.get('n') ?? 'berlin', PL = PLACES[name]; if (!PL) throw new Error('Kein Ort ' + name + '. Vorhanden: ' + Object.keys(PLACES).join(', '));
  const tier = Math.max(0, Math.min(3, num('t', 3))) as Tier, [tx, ty] = PL.t, N = 2 ** 14, latOf = (my: number) => Math.atan(Math.sinh(Math.PI * (1 - 2 * my))) * 180 / Math.PI;
  const lat0 = latOf((ty + .5) / N), lon0 = (tx + .5) / N * 360 - 180, kx = 111320 * Math.cos(lat0 * Math.PI / 180), kz = 110540, lx = (mx: number) => (mx * 360 - 180 - lon0) * kx, lz = (my: number) => -(latOf(my) - lat0) * kz, X = (u: number) => lx((tx + u) / N), Z = (v: number) => lz((ty + v) / N);
  // Karte und Höhen laden, genau wie die Welt
  const tpl = (await (await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0] as string, vt = new VectorTile(new PbfReader(await (await fetch(tpl.replace('{z}/{x}/{y}', `14/${tx}/${ty}`))).arrayBuffer()));
  let dem: Float32Array | null = null;
  if (q.get('g') !== 'flach') { const b = await createImageBitmap(await (await fetch(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/${tx >> 1}/${ty >> 1}.png`)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0); const d = g.getImageData(0, 0, 256, 256).data; dem = new Float32Array(65536); for (let i = 0; i < 65536; i++) dem[i] = d[i * 4] * 256 + d[i * 4 + 1] + d[i * 4 + 2] / 256 - 32768; }
  const px = (v: number) => Math.max(0, Math.min(255, v)), demAt = (u: number, v: number) => { if (!dem) return 40 + X(u) * num('gx', .06) + Z(v) * num('gz', .03); const fx = ((tx + u) / 2 - (tx >> 1)) * 256 - .5, fy = ((ty + v) / 2 - (ty >> 1)) * 256 - .5, ix = Math.floor(fx), iy = Math.floor(fy), a = fx - ix, b = fy - iy, e = (i: number, j: number) => dem![px(j) * 256 + px(i)]; return (e(ix, iy) * (1 - a) + e(ix + 1, iy) * a) * (1 - b) + (e(ix, iy + 1) * (1 - a) + e(ix + 1, iy + 1) * a) * b; };
  const n = 128, soft = (u: number, v: number) => { const e = 1 / n; return (demAt(u, v) * 4 + demAt(u - e, v) + demAt(u + e, v) + demAt(u, v - e) + demAt(u, v + e) + (demAt(u - e, v - e) + demAt(u + e, v - e) + demAt(u - e, v + e) + demAt(u + e, v + e)) * .5) / 10; };
  const x0 = X(0), x1 = X(1), z0 = Z(0), z1 = Z(1), size = x1 - x0, U = (x: number) => (x - x0) / size, V = (z: number) => (z - z0) / (z1 - z0);
  const ways = waysOf(vt.layers.transportation, X, Z), high = demAt(.5, .5), style = styleOf(lat0, lon0, high), rules = rulesOf(style, lat0, lon0);

  // Häuser der Karte: Grundrisse, daraus die Dichte der Bebauung wie in der Welt
  type House = { ring: number[]; holes: number[]; h: number }; const houses: House[] = [], DG = 24, cover = new Float32Array(DG * DG);
  { const l = vt.layers.building; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i); if (f.type !== 3 || f.properties.hide_3d) continue; const e = l.extent, rings = f.loadGeometry(), area = (r: { x: number; y: number }[]) => { let a = 0; for (let k = 0, j = r.length - 1; k < r.length; j = k++) a += (r[j].x - r[k].x) * (r[j].y + r[k].y); return a / 2; };
      let cur: House | null = null; const sign = rings.length ? Math.sign(area(rings[0])) : 1;
      for (const r of rings) { if (r.length < 4) continue; const a = area(r); if (Math.sign(a) === sign || !cur) { cur = { ring: [], holes: [], h: Number(f.properties.render_height) || 7 + (i * 37 % 5) }; houses.push(cur); const cu = r.reduce((s, p) => s + p.x, 0) / r.length / e, cv = r.reduce((s, p) => s + p.y, 0) / r.length / e, ci = Math.floor(cv * DG) * DG + Math.floor(cu * DG); if (cu >= 0 && cu < 1 && cv >= 0 && cv < 1) cover[ci] += Math.abs(a) / (e * e) * DG * DG; } else cur.holes.push(cur.ring.length / 2); for (const p of r) cur.ring.push(X(p.x / e), Z(p.y / e)); } } }
  const cityAt = (u: number, v: number) => { const a = Math.floor(u * DG), b = Math.floor(v * DG); let sum = 0, cnt = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const a2 = a + i, b2 = b + j; if (a2 < 0 || b2 < 0 || a2 >= DG || b2 >= DG) continue; sum += cover[b2 * DG + a2]; cnt++; } return Math.max(0, Math.min(1, (sum / Math.max(1, cnt) - .13) / .2)); }, built = (x: number, z: number) => cityAt(U(x), V(z));
  // Wasser als Maske
  const WS = 512, wc = document.createElement('canvas'); wc.width = wc.height = WS; const wg = wc.getContext('2d', { willReadFrequently: true })!; wg.fillStyle = '#000'; wg.fillRect(0, 0, WS, WS); wg.fillStyle = '#fff';
  { const l = vt.layers.water; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i); if (f.type !== 3) continue; wg.beginPath(); for (const r of f.loadGeometry()) { r.forEach((p, k) => k ? wg.lineTo(p.x / l.extent * WS, p.y / l.extent * WS) : wg.moveTo(p.x / l.extent * WS, p.y / l.extent * WS)); wg.closePath(); } wg.fill('evenodd'); } }
  const wd = wg.getImageData(0, 0, WS, WS).data, wet = (x: number, z: number) => { const a = Math.floor(U(x) * WS), b = Math.floor(V(z) * WS); return a >= 0 && b >= 0 && a < WS && b < WS && wd[(b * WS + a) * 4] > 127; };

  // Teststrecke: einer Straße folgen, an ihrem Ende geradeaus in die nächste
  const sport = q.get('sport') === 'run' ? 'run' : 'bike', HALF = roadOf(sport).half; let path: Path | null = null;
  if (q.get('r') !== '0') {
    const ok = (w: Way) => !w.area && PL.cls.test(w.cls), drive = (w: Way) => !w.area && /^(motorway|trunk|primary|secondary|tertiary|minor)$/.test(w.cls), key = (x: number, z: number) => Math.round(x * 10) + ',' + Math.round(z * 10), at = new Map<string, { w: Way; i: number }[]>();
    for (const w of ways) if (drive(w) || ok(w)) for (let i = 0; i < w.pts.length / 2; i++) { const k = key(w.pts[i * 2], w.pts[i * 2 + 1]); let l = at.get(k); if (!l) at.set(k, l = []); l.push({ w, i }); }
    const sx = PL.at ? (PL.at[1] - lon0) * kx : num('sx', 0), sz = PL.at ? -(PL.at[0] - lat0) * kz : num('sz', 0); let best: { w: Way; i: number } | null = null, bd = Infinity;
    for (const w of ways) if (ok(w)) for (let i = 0; i < w.pts.length / 2; i++) { const d = Math.hypot(w.pts[i * 2] - sx, w.pts[i * 2 + 1] - sz); if (d < bd) { bd = d; best = { w, i }; } }
    if (best) {
      const inside = (x: number, z: number) => x > x0 + 45 && x < x1 - 45 && z > z0 + 45 && z < z1 - 45, used = new Set<Way>([best.w]);
      const walk = (w: Way, i: number, dir: number, budget: number) => { const out: [number, number][] = []; let hx = 0, hz = 0;
        for (let guard = 0; guard < 4000 && budget > 0; guard++) { const j = i + dir, x = w.pts[i * 2], z = w.pts[i * 2 + 1];
          if (j < 0 || j >= w.pts.length / 2) { let pick: { w: Way; i: number; dir: number } | null = null, bk = .2; for (const c of at.get(key(x, z)) ?? []) { if (used.has(c.w)) continue; for (const d2 of [-1, 1]) { const k = c.i + d2; if (k < 0 || k >= c.w.pts.length / 2) continue; const ux = c.w.pts[k * 2] - x, uz = c.w.pts[k * 2 + 1] - z, ul = Math.hypot(ux, uz) || 1, dot = (ux * hx + uz * hz) / ul + (ok(c.w) ? .35 : 0); if (dot > bk) { bk = dot; pick = { w: c.w, i: c.i, dir: d2 }; } } } if (!pick) break; w = pick.w; i = pick.i; dir = pick.dir; used.add(w); continue; }
          const nx = w.pts[j * 2], nz = w.pts[j * 2 + 1], l = Math.hypot(nx - x, nz - z); if (!inside(nx, nz)) break; if (l > .01) { hx = (nx - x) / l; hz = (nz - z) / l; out.push([nx, nz]); budget -= l; } i = j; }
        return out; };
      const fwd = walk(best.w, best.i, 1, PL.len / 2), back = walk(best.w, best.i, -1, PL.len - fwd.reduce((s, p, k) => s + (k ? Math.hypot(p[0] - fwd[k - 1][0], p[1] - fwd[k - 1][1]) : 0), 0)), raw: [number, number][] = [...back.reverse(), [best.w.pts[best.i * 2], best.w.pts[best.i * 2 + 1]], ...fwd];
      // alle 3 m ein Punkt, Ecken gerundet, Höhen geglättet
      const dense = (p: [number, number][], step: number) => { const o: [number, number][] = [p[0]]; let need = step; for (let k = 1; k < p.length; k++) { let ax = p[k - 1][0], az = p[k - 1][1]; const bx = p[k][0], bz = p[k][1]; let l = Math.hypot(bx - ax, bz - az); while (l >= need) { ax += (bx - ax) * need / l; az += (bz - az) * need / l; o.push([ax, az]); l -= need; need = step; } need -= l; } return o; };
      let pts = dense(raw, 3); for (let pass = 0; pass < 6; pass++) pts = pts.map((p, k) => k === 0 || k === pts.length - 1 ? p : [(pts[k - 1][0] + 2 * p[0] + pts[k + 1][0]) / 4, (pts[k - 1][1] + 2 * p[1] + pts[k + 1][1]) / 4] as [number, number]); pts = dense(pts, 3);
      if (pts.length > 20) { const n = pts.length, x = Float32Array.from(pts, p => p[0]), z = Float32Array.from(pts, p => p[1]); let y = Float32Array.from(pts, p => soft(U(p[0]), V(p[1]))); for (let pass = 0; pass < 3; pass++) y = y.map((_, k) => { let s = 0, c = 0; for (let j = Math.max(0, k - 6); j <= Math.min(n - 1, k + 6); j++) { s += y[j]; c++; } return s / c; }); path = { step: 3, n, total: (n - 1) * 3, x, y, z }; }
    }
  }

  // Gelände im Raster der Welt, um die Strecke eingeebnet wie dort
  const pos = new Float32Array((n + 1) ** 2 * 3), norm = new Float32Array((n + 1) ** 2 * 3), uv = new Float32Array((n + 1) ** 2 * 2), idx = new Uint32Array(n * n * 6), find = path ? finder(path) : null, r0 = HALF + 2.5 + 1.45 * size / n, G = n + 3, hs = new Float32Array(G * G);
  const hAt = (u: number, v: number) => { const d = soft(u, v); return path && find ? conform(path, find, X(u), Z(v), d, r0, r0 + 45) : d; };
    for (let b = -1; b <= n + 1; b++) for (let a = -1; a <= n + 1; a++) hs[(b + 1) * G + a + 1] = hAt(a / n, b / n);
  for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) { const k = b * (n + 1) + a, i = (b + 1) * G + a + 1, sx = -(hs[i + 1] - hs[i - 1]) / (X((a + 1) / n) - X((a - 1) / n)), sz = -(hs[i + G] - hs[i - G]) / (Z((b + 1) / n) - Z((b - 1) / n)), l = Math.hypot(sx, 1, sz); pos.set([X(a / n), hs[i], Z(b / n)], k * 3); norm.set([sx / l, 1 / l, sz / l], k * 3); uv.set([U(X(a / n)), V(Z(b / n))], k * 2); }
  for (let b = 0, o = 0; b < n; b++) for (let a = 0; a < n; a++) { const i = b * (n + 1) + a; idx.set([i, i + n + 1, i + 1, i + 1, i + n + 1, i + n + 2], o); o += 6; }
  const groundAt = (x: number, z: number) => { const fa = Math.max(0, Math.min(n - 1e-4, U(x) * n)), fb = Math.max(0, Math.min(n - 1e-4, V(z) * n)), a = Math.floor(fa), b = Math.floor(fb), s = fa - a, t = fb - b, h = (i: number, j: number) => pos[(j * (n + 1) + i) * 3 + 1]; return s + t <= 1 ? h(a, b) + s * (h(a + 1, b) - h(a, b)) + t * (h(a, b + 1) - h(a, b)) : h(a + 1, b + 1) + (1 - s) * (h(a, b + 1) - h(a + 1, b + 1)) + (1 - t) * (h(a + 1, b) - h(a + 1, b + 1)); };

  // Das Straßennetz selbst
  const t0 = performance.now(), out = roads({ ways, terrain: { n, pos, norm }, path, half: HALF, style, lat: lat0, lon: lon0, tier, built, wet }), ms = performance.now() - t0;

  // Bild
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.append(gl.domElement);
  const SUN = new Vector3(-.58, .62, .5).normalize(), L = await look(gl, SUN, true), scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .4, 9000);
  scene.fog = new FogExp2(L.haze, .00013); scene.environment = L.env; scene.environmentIntensity = .62;
  const sun = new DirectionalLight('#fff1dc', 3.5); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', .28), sun, sun.target);
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(8000); sky.rotation.y = L.skyTurn; scene.add(sky);
  const geo = (p: Float32Array | number[], nn: Float32Array | number[] | null, ii: Uint32Array | number[], extra: Record<string, [Float32Array | number[], number]> = {}) => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(p instanceof Float32Array ? p : Float32Array.from(p), 3)); if (nn) g.setAttribute('normal', new BufferAttribute(nn instanceof Float32Array ? nn : Float32Array.from(nn), 3)); for (const k in extra) g.setAttribute(k, new BufferAttribute(extra[k][0] instanceof Float32Array ? extra[k][0] as Float32Array : Float32Array.from(extra[k][0]), extra[k][1])); g.setIndex(new BufferAttribute(ii instanceof Uint32Array ? ii : Uint32Array.from(ii), 1)); if (!nn) g.computeVertexNormals(); return g; };

  // Bodenbild: Wiese, bebaute Flächen heller, Wasser, dazu alle Wege gemalt wie in der Ferne
  const CS = 2048, cv = document.createElement('canvas'); cv.width = cv.height = CS; const cg = cv.getContext('2d')!, m2p = CS / size, alt = !!q.get('alt'), dry = style === 10 || style === 19;
  cg.fillStyle = dry ? '#b89f76' : '#6f8a4a'; cg.fillRect(0, 0, CS, CS);
  { const dc = document.createElement('canvas'); dc.width = dc.height = DG; const dg = dc.getContext('2d')!, im = dg.createImageData(DG, DG); for (let i = 0; i < DG * DG; i++) { const k = cityAt((i % DG + .5) / DG, (Math.floor(i / DG) + .5) / DG); im.data.set([150, 147, 140, Math.round(238 * Math.min(1, k * 1.6))], i * 4); } dg.putImageData(im, 0, 0); cg.imageSmoothingQuality = 'high'; cg.drawImage(dc, 0, 0, CS, CS); }
  cg.globalCompositeOperation = 'source-over'; { const wi = cg.createImageData(1, 1); void wi; cg.save(); cg.globalAlpha = 1; const tmp = document.createElement('canvas'); tmp.width = tmp.height = WS; const tg = tmp.getContext('2d')!, im = tg.createImageData(WS, WS); for (let i = 0; i < WS * WS; i++) im.data.set([58, 96, 118, wd[i * 4] > 127 ? 255 : 0], i * 4); tg.putImageData(im, 0, 0); cg.drawImage(tmp, 0, 0, CS, CS); cg.restore(); }
  cg.lineCap = 'round'; cg.lineJoin = 'round';
  const painted = ways.map(w => ({ w, p: alt ? (OLD[w.cls] && !w.area ? { wide: OLD[w.cls][0], color: OLD[w.cls][1], walk: 0, walkColor: '', prio: 1 } : null) : paintOf(w, rules, built(w.pts[0], w.pts[1])) })).filter(e => e.p).sort((a, b) => a.p!.prio - b.p!.prio);
  for (const pass of [0, 1]) for (const { w, p } of painted) { if (!p) continue; cg.beginPath(); const m = w.pts.length / 2, holes = [...w.holes, m]; let h = 0; for (let i = 0; i < m; i++) { const cx = U(w.pts[i * 2]) * CS, cy = V(w.pts[i * 2 + 1]) * CS; if (i === 0 || (w.area && i === holes[h] && ++h)) cg.moveTo(cx, cy); else cg.lineTo(cx, cy); }
    if (w.area) { if (pass) { cg.fillStyle = p.color; cg.fill('evenodd'); } continue; } if (!pass) { if (!p.walk) continue; cg.strokeStyle = p.walkColor; cg.lineWidth = (p.wide + 2 * p.walk) * m2p; } else { cg.strokeStyle = p.color; cg.lineWidth = p.wide * m2p; } cg.stroke(); }
  const gt = new CanvasTexture(cv); gt.flipY = false; gt.colorSpace = SRGBColorSpace; gt.minFilter = LinearMipmapLinearFilter; gt.anisotropy = 16;
  const det = L.map.grass.clone(); det.wrapS = det.wrapT = RepeatWrapping; det.needsUpdate = true;
  const gm = new MeshStandardMaterial({ map: gt, roughness: 1 }); gm.onBeforeCompile = sh => { sh.uniforms.uDet = { value: det }; sh.fragmentShader = 'uniform sampler2D uDet;\n' + sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\ndiffuseColor.rgb *= clamp(texture2D(uDet, vMapUv * ${(size / 5).toFixed(1)}).g / 0.2158, 0.55, 1.6) * clamp(texture2D(uDet, vMapUv * ${(size / 61).toFixed(1)}).g / 0.2158, 0.8, 1.25);`); };
  const ground = new Mesh(geo(pos, norm, idx, { uv: [uv, 2] }), gm); ground.receiveShadow = true; scene.add(ground);

  // Häuser als graue Kästen
  { const hp: number[] = [], hi: number[] = [], hc: number[] = [];
    houses.forEach((H, hn) => { const m = H.ring.length / 2; let lo = Infinity, hiY = -Infinity, cx = 0, cz = 0; for (let i = 0; i < m; i++) { const y = groundAt(H.ring[i * 2], H.ring[i * 2 + 1]); lo = Math.min(lo, y); hiY = Math.max(hiY, y); cx += H.ring[i * 2] / m; cz += H.ring[i * 2 + 1] / m; } if (cx < x0 || cx > x1 || cz < z0 || cz > z1) return; if (path && find && find(cx, cz, 400) === null) return;
      const top = hiY + H.h, base = lo - 1, o = hp.length / 3, c = .5 + .18 * ((hn * 7919 % 13) / 13), tri = earcut(H.ring, H.holes.length ? H.holes : undefined); for (let i = 0; i < m; i++) { hp.push(H.ring[i * 2], top, H.ring[i * 2 + 1]); hc.push(c * 1.06, c * 1.03, c); } hi.push(...tri.map(t => o + t).reverse());
      const ends = [...H.holes, m]; let s = 0; for (const e of ends) { for (let i = s; i < e; i++) { const j = i + 1 < e ? i + 1 : s, w = hp.length / 3; hp.push(H.ring[i * 2], top, H.ring[i * 2 + 1], H.ring[j * 2], top, H.ring[j * 2 + 1], H.ring[j * 2], base, H.ring[j * 2 + 1], H.ring[i * 2], base, H.ring[i * 2 + 1]); for (let k = 0; k < 4; k++) hc.push(c, c * .98, c * .95); hi.push(w, w + 1, w + 2, w, w + 2, w + 3, w, w + 2, w + 1, w, w + 3, w + 2); } s = e; } });
    if (hi.length) { const g = geo(hp, null, hi, { color: [hc, 3] }), hm = new Mesh(g.toNonIndexed(), new MeshStandardMaterial({ vertexColors: true, roughness: .95 })); hm.geometry.computeVertexNormals(); hm.castShadow = hm.receiveShadow = true; scene.add(hm); } }

  // Fahrbahn der Strecke und ihr Grasrand, nachgebaut wie in der Welt: Band 6 cm über der Mittellinie, Rand fällt bis auf das eingeebnete Gelände
  if (path) { const P = path, mouth = new Set(out.mouths), rp: number[] = [], rn: number[] = [], ruv: number[] = [], ri: number[] = [], tone: number[] = [], surf: number[] = [], mark: number[] = [], vp: number[] = [], vc: number[] = [], vi: number[] = [], GRASS = [.2, .27, .09];
    for (let i = 0; i < P.n; i++) { const a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 1), dx = P.x[b] - P.x[a], dz = P.z[b] - P.z[a], l = Math.hypot(dx, dz) || 1, hx = dx / l, hz = dz / l;
      rp.push(P.x[i] + hz * HALF, P.y[i] + .06, P.z[i] - hx * HALF, P.x[i] - hz * HALF, P.y[i] + .06, P.z[i] + hx * HALF); rn.push(0, 1, 0, 0, 1, 0); ruv.push(0, i * 3, 1, i * 3); for (let s = 0; s < 2; s++) { tone.push(...GRASS); surf.push(0, 0, 0, 0); mark.push(1, mouth.has(i * 2 + s) ? 1 : 0); } if (i < P.n - 1) ri.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
      for (let side = 0; side < 2; side++) { const s = side ? 1 : -1, ex = -hz * s, ez = hx * s, o = vp.length / 3; for (const [w, dy] of [[HALF, -.02], [HALF + 4.5, -.18], [HALF + 4.9, -1.2]]) { vp.push(P.x[i] + ex * w, P.y[i] + dy, P.z[i] + ez * w); vc.push(...GRASS); } if (i < P.n - 1 && !mouth.has(i * 2 + side) && !mouth.has(i * 2 + 2 + side)) for (const j of [0, 1]) { const c = o + j, d = c + 6; if (side) vi.push(c, c + 1, d, c + 1, d + 1, d); else vi.push(c, d, c + 1, c + 1, d, d + 1); } } }
    const across = HALF * 2 / 3.2, tile = (t: typeof L.map.asphalt) => { const c = t.clone(); c.wrapS = c.wrapT = RepeatWrapping; c.repeat.set(across, 1 / 3.2); c.needsUpdate = true; return c; };
    const rm = tarmac(new MeshStandardMaterial({ map: tile(L.map.asphalt), color: sport === 'bike' ? '#a9aeb7' : '#b4b3af', polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, ...(L.normal ? { normalMap: tile(L.normal.asphalt_n), normalScale: new Vector2(.75, .75), roughness: .9 } : {}) }), L, true, HALF * 2);
    const r = new Mesh(geo(rp, rn, ri, { uv: [ruv, 2], tone: [tone, 3], surf: [surf, 4], mark: [mark, 2] }), rm), v = new Mesh(geo(vp, null, vi, { color: [vc, 3] }), new MeshStandardMaterial({ vertexColors: true, roughness: 1 })); r.receiveShadow = v.receiveShadow = true; scene.add(r, v); }

  const RL = roadLook({ tier, yellow: rules.yellow, base: '/world/strasse/', anisotropy: gl.capabilities.getMaxAnisotropy() }), made = RL.meshes(out); scene.add(...made.list);

  // Kamera: vom Rad aus oder im Kreis um einen Punkt der Strecke oder eine Kreuzung
  const s = num('s', path ? path.total * .4 : 0), pi = path ? Math.max(0, Math.min(path.n - 1, Math.round(s / 3))) : 0, ref = path ? new Vector3(path.x[pi], path.y[pi], path.z[pi]) : ((x: number, z: number) => new Vector3(x, groundAt(x, z), z))(PL.ziel ? (PL.ziel[1] - lon0) * kx : num('sx', 0), PL.ziel ? -(PL.ziel[0] - lat0) * kz : num('sz', 0));
  const nodes = new Map<string, { x: number; z: number; arms: number; prio: number }>(); for (const w of ways) { if (w.area) continue; const sp = specOf(w, rules, built(w.pts[0], w.pts[1])); if (!sp?.hard || sp.prio < 4) continue; const m = w.pts.length / 2; for (let i = 0; i < m; i++) { const k = w.pts[i * 2].toFixed(1) + ',' + w.pts[i * 2 + 1].toFixed(1), e = nodes.get(k) ?? { x: w.pts[i * 2], z: w.pts[i * 2 + 1], arms: 0, prio: 0 }; e.arms += i === 0 || i === m - 1 ? 1 : 2; e.prio = Math.max(e.prio, sp.prio); nodes.set(k, e); } }
  const cross = [...nodes.values()].filter(e => e.arms >= 3 && e.x > x0 + 30 && e.x < x1 - 30 && e.z > z0 + 30 && e.z < z1 - 30).sort((a, b) => Math.hypot(a.x - ref.x, a.z - ref.z) - Math.hypot(b.x - ref.x, b.z - ref.z)), jn = num('j', 0), J = jn > 0 ? cross[Math.min(cross.length, jn) - 1] : null;
  const target = J ? new Vector3(J.x, groundAt(J.x, J.z), J.z) : ref.clone(); if (q.has('dx') || q.has('dz')) { target.x += num('dx', 0); target.z += num('dz', 0); target.y = groundAt(target.x, target.z); }
  const wq = q.get('w'); let onWay = false;
  if (wq) { const list = ways.filter(w => !w.area && (w.cls === wq || w.sub === wq) && w.pts.length >= 4).map(w => { let best = 0, bd = Infinity; for (let i = 0; i < w.pts.length / 2 - 1; i++) { const d = Math.hypot(w.pts[i * 2] - ref.x, w.pts[i * 2 + 1] - ref.z); if (d < bd && d > num('wmin', 25)) { bd = d; best = i; } } return { w, i: best, d: bd }; }).filter(e => e.d < Infinity).sort((a, b) => a.d - b.d), e = list[Math.min(list.length - 1, num('wi', 0))];
    if (e) { const { w, i } = e, x = w.pts[i * 2], z = w.pts[i * 2 + 1], ux = w.pts[i * 2 + 2] - x, uz = w.pts[i * 2 + 3] - z, ul = Math.hypot(ux, uz) || 1, sg = num('rev', 0) ? -1 : 1, hx = ux / ul * sg, hz = uz / ul * sg; target.set(x, groundAt(x, z), z);
      if (q.get('v') === 'weg') { onWay = true; const o = num('o', 0), ex = x - hz * o - hx * 2, ez = z + hx * o - hz * 2; cam.position.set(ex, groundAt(ex, ez) + num('h', 1.55), ez); cam.lookAt(x + hx * 24 - hz * o * .5, groundAt(x + hx * 24, z + hz * 24) + 1, z + hz * 24 + hx * o * .5); } } }
  if (onWay) { /* steht schon */ } else if ((q.get('v') ?? 'rad') === 'rad' && path && !J && !q.has('dx') && !wq) { const a = Math.max(0, pi - 1), b = Math.min(path.n - 1, pi + 1), dx = path.x[b] - path.x[a], dz = path.z[b] - path.z[a], l = Math.hypot(dx, dz) || 1, o = num('o', 1.1), f = Math.min(path.n - 1, pi + 9); cam.position.set(ref.x - dz / l * o, ref.y + num('h', 1.55), ref.z + dx / l * o); cam.lookAt(path.x[f] - dz / l * o * .6, path.y[f] + 1, path.z[f] + dx / l * o * .6); }
  else { const az = num('a', 35) * Math.PI / 180, el = num('e', 28) * Math.PI / 180, dist = num('d', 38), hh = num('h', 0); cam.position.set(target.x + Math.sin(az) * Math.cos(el) * dist, target.y + hh + Math.sin(el) * dist, target.z + Math.cos(az) * Math.cos(el) * dist); cam.lookAt(target.x, target.y + hh, target.z); }
  gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const reach = 170, sc = sun.shadow.camera; sc.left = sc.bottom = -reach; sc.right = sc.top = reach; sc.near = 1; sc.far = reach * 8; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5;
  sun.target.position.copy(target); sun.position.copy(target).addScaledVector(SUN, reach * 4);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  let loaded = false; DefaultLoadingManager.onLoad = () => { loaded = true; }; setTimeout(() => { loaded = true; }, 7000);
  const stats = { ort: name, stufe: tier, stil: style, km: +out.km.toFixed(3), dreiecke: out.tris, jeKm: Math.round(out.tris / Math.max(.001, out.km)), flaechen: out.sheets.length, ms: Math.round(ms), wege: ways.length, kreuzungen: cross.length, strecke: path ? Math.round(path.total) : 0, muendungen: out.mouths.length, reichweite: REACH[tier] };
  W.__stats = stats; W.__tris = out.tris;
  let fr = 0, ok = 0; const loop = () => { gl.render(scene, cam); fr++; if (loaded && ++ok === 5) { info.textContent = `${name} Stufe ${tier} (Stil ${style}): ${stats.km} km Straße, ${out.tris} Dreiecke (${stats.jeKm} je km), ${out.sheets.length} Flächen, gebaut in ${stats.ms} ms, ${gl.info.render.calls} Zeichenaufrufe im Bild, ${cross.length} Kreuzungen, Strecke ${stats.strecke} m, ${out.mouths.length} Mündungen`; W.__ready = true; } requestAnimationFrame(loop); }; loop(); void fr;
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

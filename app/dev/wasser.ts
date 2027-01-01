// Werkstatt Wasser: Kanal, Bergsee und Meeresküste mit demselben Himmel und Licht wie die 3D-Welt. Nur zum Entwickeln, gehört nicht zur fertigen Seite
// Aufruf: /dev/wasser.html?n=kanal|see|meer|fluss&v=auge|bruecke|oben|sonne&t=<Stufe 0..3>&zeit=<Sekunden>&live=1&spiegel=1&tiefe=1&ringe=1&ohne=1 (ohne Wasser)&bench=1&art=<Gewässerart>
// Eigene Kamera: &cam=x,y,z,zielx,ziely,zielz   Sonne: &sa=<Richtung in Grad, 0 = Norden>&se=<Höhe in Grad>
import { BackSide, BufferAttribute, BufferGeometry, Color, DataTexture, DepthTexture, DirectionalLight, FogExp2, Group, HemisphereLight, LinearFilter, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, RGBAFormat, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Texture, UnsignedByteType, UnsignedIntType, Vector3, WebGLRenderTarget, WebGLRenderer, type Material } from 'three';
import { look, type Look } from '../src/welt/worldlook';
import { partMaterials } from '../src/welt/worldmats';
import { MIRROR, mirror } from '../src/welt/mirror';
import { beam, box, hip, kit, place, rgb, tone, type Flat, type Kit } from '../src/welt/worldmesh';
import { floaters, water, waterMaps, type Water, type WaterKind } from '../src/welt/worldwater';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __bench?: unknown; __tier?: (n: number) => Promise<number> };
type View = [number, number, number, number, number, number];
type Made = { waters: Mesh[]; views: Record<string, View>; kind: WaterKind; level: number; boat?: { x: number; z: number; yaw: number }; extra?: Mesh[] };
let seedN = 7; const rnd = () => { seedN = (seedN * 16807) % 2147483647; return seedN / 2147483647; };

/** Gitter aus Reihen: rows[j] liefert die Punkte einer Reihe, jeder mit eigenem Wert für shore (und flow) */
function strip(rows: { x: number; y: number; z: number; shore: number; fx?: number; fz?: number }[][]) {
  const n = rows[0].length, pos: number[] = [], sh: number[] = [], fl: number[] = [], idx: number[] = [];
  rows.forEach(r => r.forEach(p => { pos.push(p.x, p.y, p.z); sh.push(p.shore); fl.push(p.fx ?? 0, p.fz ?? 0); }));
  for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i, b = a + 1, c = a + n, d = c + 1; idx.push(a, b, c, b, d, c); }
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('shore', new BufferAttribute(new Float32Array(sh), 1)); g.setAttribute('flow', new BufferAttribute(new Float32Array(fl), 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
/** Gelände aus einer Höhenfunktion über einem Punktgitter, Farbe je Ecke */
function land(pts: [number, number][][], h: (x: number, z: number) => number, col: (x: number, z: number, y: number) => number[], mat: Material) {
  const n = pts[0].length, pos: number[] = [], c: number[] = [], uv: number[] = [], idx: number[] = [];
  pts.forEach(r => r.forEach(([x, z]) => { const y = h(x, z); pos.push(x, y, z); c.push(...col(x, z, y)); uv.push(x / 5, z / 5); }));
  for (let j = 0; j < pts.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i, b = a + 1, d = a + n, e = d + 1; idx.push(a, d, b, b, d, e); }
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('color', new BufferAttribute(new Float32Array(c), 3)); g.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2)); g.setIndex(idx); g.computeVertexNormals();
  const m = new Mesh(g, mat); m.receiveShadow = m.castShadow = true; return m;
}
const wave = (x: number, z: number) => Math.sin(x * .013 + 1.3) * Math.cos(z * .011) + .5 * Math.sin(x * .031 + z * .027) + .25 * Math.sin(x * .07 - z * .063 + 2);

const WALLS = ['#d9a066', '#c9785a', '#e3c9a0', '#d8b48a', '#b9654a', '#e6d3b3', '#cf9a7a', '#c48a5c'].map(rgb), ROOF = rgb('#a8563a'), STONE = rgb('#d8d2c4'), SHUT = ['#2f4a38', '#4a3626', '#35513f'].map(rgb);
/** Haus am Kanal: Putzkörper, Fenster mit Steinrahmen und Läden zur Wasserseite (side: -1 schaut nach -x, 1 nach +x), Walmdach */
function haus(k: Kit, x0: number, x1: number, z0: number, z1: number, base: number, h: number, side: number) {
  const P = place(0, 0, 0), c = WALLS[Math.floor(rnd() * WALLS.length)], fx = side < 0 ? x0 : x1, floors = Math.max(2, Math.round((h - base) / 3.2)), bays = Math.max(2, Math.round((z1 - z0) / 2.6)), bw = (z1 - z0) / bays, sh = SHUT[Math.floor(rnd() * SHUT.length)];
  box(k.plaster, P, x0, x1, -2.5, h, z0, z1, c); box(k.stone, P, x0 - .06, x1 + .06, -2.5, base + .55, z0 - .06, z1 + .06, tone(STONE, .8)); hip(k.roof, P, x0, x1, z0, z1, h, Math.min(x1 - x0, z1 - z0) * .16, .35, ROOF);
  const quad = (b: Kit[keyof Kit], za: number, zb: number, ya: number, yb: number, d: number, col: number[]) => b.face([[fx + side * d, ya, za], [fx + side * d, ya, zb], [fx + side * d, yb, zb], [fx + side * d, yb, za]], [side, 0, 0], col);
  for (let f = 0; f < floors; f++) for (let b = 0; b < bays; b++) { const zc = z0 + (b + .5) * bw, ys = base + f * 3.2 + (f ? 1.0 : .9), yt = ys + (f ? 1.55 : 1.8), w = .42;
    if (!f && rnd() < .3) { quad(k.trim, zc - .7, zc + .7, base, yt + .2, .03, STONE); quad(k.trim, zc - .55, zc + .55, base, yt + .05, .05, rgb('#3b2a1c')); continue; }
    quad(k.trim, zc - w - .14, zc + w + .14, ys - .14, yt + .14, .03, STONE); quad(k.glass, zc - w, zc + w, ys, yt, .045, [.5, .5, .5]);
    if (rnd() < .65) { quad(k.trim, zc - w - .14 - w, zc - w - .14, ys, yt, .06, sh); quad(k.trim, zc + w + .14, zc + w + .14 + w, ys, yt, .06, sh); } }
}

function kanal(k: Kit): Made {
  const P = place(0, 0, 0), HW = 4.3, Q = .95, brick = rgb('#9a6a52'), pave = rgb('#b9b4a8');
  // Uferwege (Fondamenta) links kurz, rechts durchgehend, dahinter Häuser. Weiter hinten stehen die Häuser links direkt im Wasser
  box(k.brick, P, HW, HW + 3.4, -2.5, Q - .16, -112, 70, brick); box(k.stone, P, HW - .08, HW + 3.4, Q - .16, Q, -112, 70, pave); box(k.brick, P, -HW - 2.6, -HW, -2.5, Q - .16, -52, 70, brick); box(k.stone, P, -HW - 2.6, -HW + .08, Q - .16, Q, -52, 70, pave);
  for (let z = 70; z > -110;) { const w = 7 + rnd() * 6; haus(k, HW + 3.4, HW + 3.4 + 9 + rnd() * 3, z - w, z, Q, 9.5 + rnd() * 6, -1); z -= w; }
  for (let z = 70; z > -110;) { const w = 7 + rnd() * 6, x1 = z - w > -52 ? -HW - 2.6 : -HW; haus(k, x1 - 9 - rnd() * 3, x1, Math.max(z - w, z - w), z, z - w > -52 ? Q : 0, 10 + rnd() * 6, 1); z -= w; }
  // Kleine Bogenbrücke aus Stein
  const zb = -30, seg = 14, arc = (t: number): [number, number] => [-HW - 1.2 + t * (2 * HW + 2.4), Q + Math.sin(t * Math.PI) * 1.75];
  for (let i = 0; i < seg; i++) { const [xa, ya] = arc(i / seg), [xb, yb] = arc((i + 1) / seg); beam(k.stone, [xa, ya - .22, zb], [xb, yb - .22, zb], 3.0, .45, tone(STONE, .9)); for (const s of [-1.42, 1.42]) beam(k.stone, [xa, ya + .45, zb + s], [xb, yb + .45, zb + s], .22, .9, STONE); }
  // Wasser: im Kanal schmal, dahinter öffnet es sich zur Lagune
  const hw = (z: number) => z > -112 ? HW : HW + Math.min(900, (-112 - z) * 2.2), rows = []; for (let j = 0; j <= 150; j++) { const z = 70 - (j < 110 ? j * 1.8 : 198 + (j - 110) ** 2 * .9), w = hw(z) + .05, r = []; for (let i = 0; i <= 12; i++) { const x = -w + 2 * w * i / 12; r.push({ x, y: 0, z, shore: w - Math.abs(x) }); } rows.push(r); }
  return { waters: [new Mesh(strip(rows))], kind: 'kanal', level: 0, boat: { x: 1.6, z: 8, yaw: Math.PI - .12 }, views: { auge: [6.3, Q + 1.68, 46, -1.5, .6, -40], bruecke: [.3, Q + 3.5, -29.5, -.4, 0, -72], oben: [2.2, 23, 30, -.3, 0, 6], sonne: [5.6, Q + 1.68, 4, -3, 0, -90], nah: [5.0, Q + 1.5, 20, .5, 0, 13] } };
}

const sm = (t: number) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, mix = (a: number[], b: number[], t: number) => a.map((v, i) => v + (b[i] - v) * Math.max(0, Math.min(1, t)));
const ground = (L: Look, key: 'sand' | 'grass' | 'rock', rep = 1) => { const t = L.map[key].clone(); t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(rep, rep); return new MeshStandardMaterial({ map: t, vertexColors: true, roughness: 1 }); };

function see(_k: Kit, L: Look): Made {
  const C = [0, -170], R = (a: number) => 170 + 38 * Math.sin(3 * a + .4) + 22 * Math.cos(5 * a + 1), ang = (x: number, z: number) => Math.atan2(x - C[0], z - C[1]), dist = (x: number, z: number) => Math.hypot(x - C[0], z - C[1]) - R(ang(x, z));
  // Flaches Kiesufer, Wiesen, dahinter Berge, im Norden hoch und im Süden niedrig
  const h = (x: number, z: number) => { const d = dist(x, z); if (d < 0) return Math.max(-40, d * .28); const far = Math.max(0, d - 90), north = .55 + .45 * Math.cos(ang(x, z) - Math.PI);
    return d * .05 + 2.5 * sm(d / 70) * (1 + wave(x * .6, z * .6)) + far * .5 * north * (.6 + .4 * Math.abs(Math.sin(x / 420 + 1.3 * Math.sin(z / 510)))) + far * far * .00012 * north + sm((far - 250) / 500) * 110 * north * wave(x / 3.1, z / 3.1); };
  const gravel = tone(rgb('#cfc7b5'), 1.5), grass = tone(rgb('#7f9a4f'), 1.5), wood = tone(rgb('#3f5a2f'), 1.25), rock = tone(rgb('#8d8a84'), 1.5), snow = tone(rgb('#f2f4f6'), 2.4);
  const col = (x: number, z: number, y: number) => { const n = wave(x * .9, z * .9), n2 = wave(x / 2.3 + 40, z / 2.3); return y < .4 ? tone(gravel, y < 0 ? .7 : 1) : mix(mix(mix(gravel, mix(grass, wood, sm((n + .1) * 1.2) * sm((y - 4) / 12)), (y - .4) / 1.6), rock, (y - 260 + 90 * n2) / 120), snow, (y - 520 + 110 * n2) / 90); };
  const S1 = [0, .3, .55, .75, .87, .93, .965, .985, .995, 1, 1.004, 1.01, 1.018, 1.03], S2 = [1.03]; while (S2[S2.length - 1] < 12) S2.push(1 + (S2[S2.length - 1] - 1) * 1.16);
  const ring = (S: number[]) => S.map(s => Array.from({ length: 361 }, (_, i) => { const a = i / 360 * 2 * Math.PI, r = R(a) * s; return [C[0] + Math.sin(a) * r, C[1] + Math.cos(a) * r] as [number, number]; }));
  const extra = [land(ring(S1), h, col, ground(L, 'sand')), land(ring(S2), h, col, ground(L, 'grass'))];
  // Wasser als ein Rechteck mit Maske, so wie die Welt es liefert: Blau = Land, Grün = Wurzel aus (Abstand zum Ufer / 200 m)
  const N = 1024, half = 330, data = new Uint8Array(N * N * 4); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = C[0] - half + (i + .5) / N * 2 * half, z = C[1] - half + (j + .5) / N * 2 * half, d = dist(x, z), o = (j * N + i) * 4; data[o] = 0; data[o + 1] = Math.max(0, Math.min(255, Math.sqrt(Math.max(0, -d) / 200) * 255)); data[o + 2] = Math.max(0, Math.min(255, 128 + d * 40)); data[o + 3] = 255; }
  const mask = new DataTexture(data, N, N, RGBAFormat, UnsignedByteType); mask.magFilter = mask.minFilter = LinearFilter; mask.needsUpdate = true;
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([C[0] - half, 0, C[1] - half, C[0] + half, 0, C[1] - half, C[0] - half, 0, C[1] + half, C[0] + half, 0, C[1] + half]), 3)); g.setAttribute('uv', new BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), 2)); g.setAttribute('normal', new BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), 3)); g.setIndex([0, 2, 1, 1, 2, 3]);
  const m = new Mesh(g); m.userData = { mask }; const zs = C[1] + R(0), zn = C[1] - R(Math.PI), eye = (x: number, z: number, e = 1.7) => h(x, z) + e;
  return { waters: [m], kind: 'see', level: 0, extra, boat: { x: 14, z: zs - 30, yaw: 1.1 }, views: { auge: [3, eye(3, zs + 4), zs + 4, -40, 30, C[1] - 260], bruecke: [8, 5.5, zs + 1, -6, 0, zs - 22], oben: [190, 260, zs + 200, 0, 0, C[1]], sonne: [0, eye(0, zn - 4), zn - 4, -94, 6, zn + 200], nah: [1, eye(1, zs + 1.6, 1.3), zs + 1.6, -5, 0, zs - 6] } };
}

function meer(_k: Kit, L: Look): Made {
  const zs = (x: number) => 6 * Math.sin(x / 40) + 3 * Math.sin(x / 13 + 1), h = (x: number, z: number) => { const d = z - zs(x); return d < 0 ? Math.max(-60, d * .12) : d * .055 + sm((d - 26) / 30) * 4 * (1.2 + wave(x, z)) + .06 * wave(x * 6, z * 6) * sm(d / 3); };
  const sand = tone(rgb('#e6d4a8'), 1.9), wet = tone(rgb('#a8946c'), 1.5), grass = tone(rgb('#8a9a58'), 1.5), col = (x: number, z: number, y: number) => mix(mix(wet, sand, (y - .1) / .45), grass, (y - 2.6 + .6 * wave(x * 2, z * 2)) / 2);
  const zr = [-500, -200, -90, -45, -24, -13, -7, -4, -2, -1, 0, 1, 2, 3.5, 5.5, 8, 11, 15, 20, 26, 33, 41, 50, 62, 78, 100, 130, 170, 230, 320, 450], pts = zr.map(d => Array.from({ length: 401 }, (_, i) => { const x = -1000 + i * 5; return [x, zs(x) + d] as [number, number]; }));
  const extra = [land(pts, h, col, ground(L, 'sand'))], rm = ground(L, 'rock', 2); rm.vertexColors = false; rm.color.set('#a9a59c');
  for (const [x, z, s, r] of [[-14, -7, 1.7, .3], [-17, -9.5, 1.1, 1.2], [-11.5, -10.5, .9, 2.2], [22, -5, 1.2, .7], [-40, -15, 2.4, 1.9], [-36, -12, 1.2, 2.9], [9, -19, 1.5, .1]]) { const m = new Mesh(new SphereGeometry(1, 18, 12), rm); m.scale.set(s * 1.35, s * .8, s); m.rotation.set(.2 * r, r, .15); m.position.set(x, s * .12, z + zs(x)); m.castShadow = m.receiveShadow = true; extra.push(m); }
  const rows = []; for (let j = 0; j <= 76; j++) { const d = j < 34 ? -1.2 + j * .8 : 25.2 + (j - 33) ** 2.3 * 1.6, r = []; for (let i = 0; i <= 320; i++) { const x = -2400 + i * 15; r.push({ x, y: 0, z: zs(x) - d, shore: Math.max(0, d) }); } rows.push(r); }
  return { waters: [new Mesh(strip(rows))], kind: 'meer', level: 0, extra, boat: { x: 30, z: -48, yaw: .5 }, views: { auge: [2, h(2, 9) + 1.7, 9, -110, 1, -62], bruecke: [3, 6.5, 6, -14, 0, -13], oben: [110, 150, 120, 0, 0, -45], sonne: [10, h(10, 8) + 1.7, 8, -190, 3, -190], nah: [-6, h(-6, 3.2) + 1.35, 3.2, -15, 0, -8] } };
}

function fluss(_k: Kit, L: Look): Made {
  const mid = (z: number) => 30 * Math.sin(z / 90), HW = 22, h = (x: number, z: number) => { const d = Math.abs(x - mid(z)) - HW; return d < 0 ? Math.max(-5, d * .35) : d * .12 + Math.min(d, 25) * .04 * (1 + wave(x, z)) + .1 * wave(x * 12, z * 12); };
  const mud = tone(rgb('#8d7f63'), 1.4), grass = tone(rgb('#7a9a4c'), 1.5), col = (_x: number, _z: number, y: number) => mix(mud, grass, (y - .3) / 1.2);
  const xr = [-300, -200, -130, -80, -50, -36, -28, -24, -22.5, -21.5, -20, -14, -7, 0, 7, 14, 20, 21.5, 22.5, 24, 28, 36, 50, 80, 130, 200, 300], pts = Array.from({ length: 161 }, (_, j) => { const z = -600 + j * 5; return xr.map(x => [mid(z) + x, z] as [number, number]); });
  const extra = [land(pts, h, col, ground(L, 'grass'))];
  const rows = []; for (let j = 0; j <= 200; j++) { const z = 200 - j * 4, dx = (mid(z + 1) - mid(z - 1)) / 2, l = Math.hypot(dx, 1), r = []; for (let i = 0; i <= 16; i++) { const x = -HW - .3 + (2 * HW + .6) * i / 16, s = HW - Math.abs(x), v = .9 * Math.min(1, s / 8); r.push({ x: mid(z) + x, y: 0, z, shore: Math.max(0, s), fx: -dx / l * v, fz: -1 / l * v }); } rows.push(r); }
  return { waters: [new Mesh(strip(rows))], kind: 'fluss', level: 0, extra, views: { auge: [mid(150) + 25, 1.9, 150, mid(40) - 4, 0, 40], bruecke: [mid(100), 7, 100, mid(60) + 3, 0, 60], oben: [120, 130, 160, 0, 0, 40] } };
}

// Zum Nachsehen einzelner Größen: &dbg=shore|n|rad|foam|lit|alb|bank|sh|depth|rough
const DBG = ({ shore: 'vec3(wShore / 5.0)', n: 'vec3(wN.x * 4.0 + 0.5, wN.z * 4.0 + 0.5, wN.y)', rad: 'radiance', foam: 'vec3(wFoam)', lit: 'wLit', alb: 'wAlb', bank: 'vec3(wToBank * 0.5 + 0.5, wGrad)', sh: 'vec3(wSh)', depth: 'vec3(wDepth / 3.0)', rough: 'vec3(wRough * 4.0)', slow: 'vec3(wSlow * 6.0 + 0.5, wBlur * 10.0)', foot: 'vec3(wFoot * 5.0, wResA, wResA2)', spec: 'reflectedLight.indirectSpecular', dspec: 'reflectedLight.directSpecular' } as Record<string, string>)[q.get('dbg') ?? ''];
async function main() {
  const name = q.get('n') ?? 'kanal', tier = Math.max(0, Math.min(3, num('t', 3))) as Tier, vname = q.get('v') ?? 'auge';
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(1); document.body.append(gl.domElement);
  const k = kit(); seedN = 7 + num('seed', 0);
  // Erst die Szene bauen: sie sagt, wo die Sonne stehen soll
  const pre = { kanal: [118, 40], see: [205, 42], meer: [250, 34], fluss: [150, 38] }[name] ?? [118, 40], sa = num('sa', pre[0]) * Math.PI / 180, se = num('se', pre[1]) * Math.PI / 180, SUN = new Vector3(Math.sin(sa) * Math.cos(se), Math.sin(se), -Math.cos(sa) * Math.cos(se));
  const L = await look(gl, SUN, q.has('env') ? q.get('env') === '1' : tier >= 2), PM = partMaterials(L, tier >= 1), scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .3, 20000);
  const made = name === 'see' ? see(k, L) : name === 'meer' ? meer(k, L) : name === 'fluss' ? fluss(k, L) : kanal(k);
  scene.fog = new FogExp2(L.haze, .00013); if (L.env) { scene.environment = L.env; scene.environmentIntensity = .62; }
  const sun = new DirectionalLight('#fff1dc', L.env ? 3.5 : 2.9); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', L.env ? .28 : 1.5), sun, sun.target);
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(15000); sky.rotation.y = L.skyTurn; scene.add(sky);
  let tris = 0; const mats: [keyof Kit, Material][] = [['plaster', PM.plaster], ['trim', PM.trim], ['glass', PM.glass], ['concrete', PM.concrete], ['brick', PM.brick], ['stone', PM.stone], ['roof', PM.roof], ['metal', PM.metal]];
  for (const [key, mat] of mats) { const f: Flat = k[key].flat(); if (!f.idx.length) continue; const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.norm, 3)); g.setAttribute('uv', new BufferAttribute(f.uv, 2)); g.setAttribute('color', new BufferAttribute(f.col, 3)); g.setIndex(new BufferAttribute(f.idx, 1)); tris += f.idx.length / 3; const m = new Mesh(g, mat); m.castShadow = m.receiveShadow = true; scene.add(m); }
  for (const m of made.extra ?? []) scene.add(m);
  // Wasser
  const maps = await waterMaps(tier, Math.min(num('aniso', 4), gl.capabilities.getMaxAnisotropy())), blank = new Texture(), mir = q.get('spiegel') && tier >= 3 ? mirror(gl, blank) : null, kind = (q.get('art') as WaterKind | null) ?? made.kind;
  const size = () => ({ w: Math.floor(innerWidth), h: Math.floor(innerHeight) }), dt = q.get('tiefe') && tier >= 3 ? new WebGLRenderTarget(size().w, size().h, { depthTexture: new DepthTexture(size().w, size().h, UnsignedIntType) }) : null;
  const wat: Water = water({ tier, maps, kind, sun: SUN, skyLow: L.haze, sky: q.get('ohnehimmel') ? null : { tex: L.sky, turn: L.skyTurn }, ambient: new Color('#dbe8f8').multiplyScalar(L.env ? .28 : 1.5), mirror: mir ? MIRROR : null, depth: dt ? { tex: dt.depthTexture!, near: cam.near, far: cam.far, width: size().w, height: size().h } : null });
  if (!L.env) wat.uniforms.uSunCol.value.copy(sun.color).multiplyScalar(2.9);
  if (q.get('look')) wat.set({ look: JSON.parse(q.get('look')!) }); // einzelne Werte des Aussehens zum Ausprobieren, z. B. &look={"wave":[0.14,0.2,0.1]}
  for (const m of made.waters) { const mask = m.userData.mask as DataTexture | undefined; m.material = wat.make(mask ? { mask, shoreTex: 'wMask.g', reach: 200, soft: !!q.get('weich') } : { shore: true, flow: name === 'fluss', drop: !!q.get('drop') }); if (q.get('drop')) m.geometry.setAttribute('drop', new BufferAttribute(new Float32Array(m.geometry.getAttribute('position').count).fill(.3), 1)); if (DBG) { const mm = m.material as MeshStandardMaterial, old = mm.onBeforeCompile; mm.onBeforeCompile = (sh, r) => { old.call(mm, sh, r); sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight = ' + DBG + ';\n#include <opaque_fragment>'); }; mm.customProgramCacheKey = () => 'wasser-dbg' + DBG; } m.receiveShadow = true; m.position.y = made.level; if (mask) m.renderOrder = 2; scene.add(m); m.visible = !q.get('ohne'); }
  // Etwas, das schwimmt: ein dunkles Boot
  const fl = floaters(wat); if (made.boat && !q.get('ohne')) { const b = new Group(), hull = new Mesh(new SphereGeometry(1, 20, 10), new MeshStandardMaterial({ color: '#15171a', roughness: .35 })); hull.scale.set(.72, .34, 5.2); hull.position.y = .12; hull.castShadow = true; b.add(hull); scene.add(b); fl.add(b, { x: made.boat.x, z: made.boat.z, y: made.level, yaw: made.boat.yaw, len: 9, wide: 1.4 }); }
  gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const reach = name === 'kanal' ? 110 : 160, sc = sun.shadow.camera; sc.left = sc.bottom = -reach; sc.right = sc.top = reach; sc.near = 1; sc.far = reach * 8; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5;
  const v = (q.get('cam')?.split(',').map(Number) as View | undefined) ?? made.views[vname] ?? made.views.auge; cam.position.set(v[0], v[1], v[2]); cam.lookAt(v[3], v[4], v[5]);
  sun.target.position.set(v[0] * .5 + v[3] * .5, 0, v[2] * .5 + v[5] * .5); sun.position.copy(sun.target.position).addScaledVector(SUN, reach * 4);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  const t0 = num('zeit', 12.3), start = performance.now(), live = !!q.get('live');
  if (q.get('ringe')) { const c = made.boat ?? { x: v[3], z: v[5] }; wat.update(t0 - 2.2, cam); wat.ring(c.x - 2.5, c.z + 3, 1.6); wat.update(t0 - .9, cam); wat.ring(c.x - 3.5, c.z + 6.5, 1.3); }
  const frame = (time: number) => {
    wat.update(time, cam); fl.update(time);
    if (mir) { made.waters.forEach(m => m.visible = false); mir.render(cam, made.level, [[scene, .3, 20000]]); cam.near = .3; cam.far = 20000; cam.updateProjectionMatrix(); made.waters.forEach(m => m.visible = !q.get('ohne')); }
    if (dt) { made.waters.forEach(m => m.visible = false); gl.setRenderTarget(dt); gl.render(scene, cam); gl.setRenderTarget(null); made.waters.forEach(m => m.visible = !q.get('ohne')); }
    gl.render(scene, cam);
  };
  let n = 0; const loop = () => { frame(live ? t0 + (performance.now() - start) / 1000 : t0); if (++n === 5) { text(); W.__ready = true; } requestAnimationFrame(loop); };
  const text = (extra = '') => info.textContent = `${name} / ${vname} / Stufe ${wat.tier} / ${kind}${mir ? ' / Spiegel' : ''}${dt ? ' / Tiefe' : ''}: ${Math.round(tris)} Dreiecke Bauten, ${gl.info.render.calls} Aufrufe${extra}`;
  // Stufe im Betrieb wechseln, so wie die Welt es beim Nachregeln macht
  W.__tier = async n => { wat.set({ tier: n as Tier, maps: await waterMaps(n as Tier, 4) }); return wat.tier; };
  if (q.get('bench')) { // Kosten des Wassers: viele Bilder mit und ohne, jeweils bis die Grafikkarte wirklich fertig ist
    const ctx = gl.getContext(), run = (on: boolean) => { made.waters.forEach(m => m.visible = on); for (let i = 0; i < 20; i++) frame(t0); ctx.finish(); const a = performance.now(); for (let i = 0; i < 150; i++) frame(t0 + i * .016); ctx.finish(); const px = new Uint8Array(4); ctx.readPixels(0, 0, 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px); return (performance.now() - a) / 150; };
    const a = run(true), b = run(false), c = run(true), w = (a + c) / 2 - b; W.__bench = { mit: +((a + c) / 2).toFixed(3), ohne: +b.toFixed(3), wasser: +w.toFixed(3) }; made.waters.forEach(m => m.visible = true); frame(t0); text(`\nBild mit Wasser ${((a + c) / 2).toFixed(2)} ms, ohne ${b.toFixed(2)} ms, Wasser ${w.toFixed(2)} ms`); W.__ready = true; return;
  }
  loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

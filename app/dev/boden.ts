// Werkstatt für den Boden: Wiese, Almhang mit Schnee, Savanne und Seeufer auf erfundenem Gelände, aber mit einem absichtlich unscharfen "Luftbild" wie in der echten Welt.
// Nur zum Entwickeln. Aufruf: /dev/boden.html?s=<wiese|alpen|savanne|ufer>&v=<Ansicht>&t=<Grafikstufe 0 bis 3>&time=<Sekunden, hält den Wind an>&grass=0&det=0&season=<0..1>&bench=1&switch=<Stufe, auf die im Betrieb gewechselt wird>
// Kamera von Hand: x, z (Ort), a (Blickrichtung in Grad, 0 = Norden), e (Neigung in Grad), h (Augenhöhe), f (Bildwinkel)
import { BackSide, BufferAttribute, BufferGeometry, CanvasTexture, CylinderGeometry, DirectionalLight, FogExp2, HemisphereLight, IcosahedronGeometry, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, Scene, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderer } from 'three';
import { CLOCK, look } from '../src/welt/worldlook';
import { groundLook, grounded, snowAt, snowCover, snowLine, soilGrass } from '../src/welt/worldground';
import { flowerDrift, GRASS, grassField, type GrassKind } from '../src/welt/worldgrass';
import { gpuName, type Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __bench?: unknown };
// Rauschen für Gelände und Bild
const hash = (x: number, y: number) => { let h = (Math.imul(x, 0x9E3779B1) ^ Math.imul(y, 0x85EBCA77)) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D) >>> 0; h ^= h >>> 12; return (h & 0xFFFF) / 65535; };
const noise = (x: number, y: number) => { const fx = Math.floor(x), fy = Math.floor(y); let tx = x - fx, ty = y - fy; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); const a = hash(fx, fy), b = hash(fx + 1, fy), c = hash(fx, fy + 1), d = hash(fx + 1, fy + 1); return a + (b - a) * tx + (c + (d - c) * tx - a - (b - a) * tx) * ty; };
const fbm = (x: number, y: number, n = 4) => { let s = 0, a = .5, f = 1; for (let i = 0; i < n; i++) { s += a * noise(x * f + i * 17.3, y * f - i * 9.1); a *= .5; f *= 2.03; } return s / (1 - Math.pow(.5, n)); };
const step = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mixc = (a: number[], b: number[], k: number) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

type View = { x: number; z: number; a: number; e: number; h: number; /** Kamera selbst hinstellen: vor die nächste steile Wand oder an den Rand des Schnees */ seek?: 'steil' | 'schnee' | 'blumen' };
type Land = { size: number; lat: number; city: number; /** Trockene Gegend: gelbbraunes Land ist Grasland */ dry?: number; kinds: GrassKind[]; /** Höhe des Geländes */ h: (x: number, z: number) => number; /** Mitte des Wegs: x bei gegebenem z, und halbe Breite */ path: (z: number) => number; half: number; water?: number; /** Farbe des Luftbilds (sRGB 0 bis 255) */ paint: (x: number, z: number, y: number, up: number) => number[]; /** Sorte Gras */ kind: (x: number, z: number, y: number) => number; trees: number[][]; views: Record<string, View> };
const LANDS: Record<string, Land> = {
  wiese: { size: 640, lat: 48, city: 0, kinds: [GRASS.wiese, GRASS.rasen], half: 1.3, path: z => 14 * Math.sin(z / 60) + 5 * Math.sin(z / 23),
    h: (x, z) => 420 + 14 * fbm(x / 170, z / 170, 3) + 1.6 * fbm(x / 23, z / 23, 2),
    paint: (x, z) => { const wood = step(.56, .62, fbm(x / 140 + 3, z / 140, 3) + .12 * step(120, 200, Math.abs(x))), field = noise(x / 90 + 9, z / 60), m = fbm(x / 19, z / 19, 3); const patch = fbm(x / 47 + 31, z / 47 + 5, 3), bare = step(.7, .78, fbm(x / 33 + 60, z / 33, 3)); let c = mixc([92, 116, 60], [118, 132, 66], field); c = mixc(c, [74, 100, 52], m * .7); c = mixc(c, [128, 126, 70], step(.45, .75, patch) * .6); c = mixc(c, [58, 88, 46], step(.55, .25, patch) * .5); c = mixc(c, [132, 112, 80], bare * .8); return mixc(c, [34, 56, 32], wood); },
    kind: (x, z) => noise(x / 90 + 9, z / 60) > .78 ? 1 : 0, trees: [[9, 22, 7], [-13, 4, 9], [16, -30, 8], [-22, -58, 10], [30, 60, 8]],
    views: { weg: { x: 0, z: 52, a: 0, e: -7, h: 1.7 }, seite: { x: -9, z: 30, a: 118, e: -4, h: .75 }, gegenlicht: { x: 6, z: 20, a: 229, e: -5, h: 1.1 }, weit: { x: 30, z: 120, a: -20, e: -5, h: 3 }, nah: { x: 2.5, z: 40, a: 60, e: -28, h: 1.2 }, blumen: { x: 6, z: 40, a: 0, e: -30, h: .8, seek: 'blumen' }, oben: { x: 0, z: 60, a: 0, e: -40, h: 22 } } },
  alpen: { size: 2600, lat: 46.5, city: 0, kinds: [GRASS.alm, GRASS.tundra], half: 1.1, path: z => 40 * Math.sin(z / 150) + 12 * Math.sin(z / 47),
    h: (x, z) => { const band = fbm(x / 230 + 5, z / 230 + 2, 3); return 2470 - z * .5 + 150 * fbm(x / 420, z / 420, 4) + 75 * step(.5, .535, band) + 55 * step(.62, .65, band) + 4 * fbm(x / 31, z / 31, 2); },
    paint: (x, z, y, up) => { const m = fbm(x / 26, z / 26, 3), rock = Math.max(1 - step(.62, .82, up), step(2640, 2900, y + 240 * (m - .5))), white = step(2860, 2960, y + 260 * (fbm(x / 90, z / 90, 3) - .5)) * step(.5, .75, up); let c = mixc([98, 112, 62], [124, 126, 74], m); c = mixc(c, mixc([118, 114, 106], [150, 146, 138], m), rock); return mixc(c, [236, 240, 246], white); },
    kind: (_x, _z, y) => y > 2640 ? 1 : 0, trees: [],
    views: { weg: { x: 0, z: 250, a: 4, e: -3, h: 1.7 }, hang: { x: -60, z: 420, a: 8, e: 9, h: 2.5 }, grenze: { x: 0, z: 0, a: 0, e: -8, h: 1.7, seek: 'schnee' }, schnee: { x: 0, z: -800, a: 20, e: -8, h: 1.7 }, fels: { x: 0, z: 200, a: 0, e: 24, h: 1.7, seek: 'steil' }, blumen: { x: 20, z: 240, a: 0, e: -30, h: .8, seek: 'blumen' }, weit: { x: 200, z: 900, a: -8, e: 6, h: 30 } } },
  savanne: { size: 640, lat: -2.5, city: 0, dry: 1, kinds: [GRASS.steppe], half: 1.5, path: z => 20 * Math.sin(z / 85) + 4 * Math.sin(z / 19),
    h: (x, z) => 1260 + 7 * fbm(x / 210, z / 210, 3) + .8 * fbm(x / 17, z / 17, 2),
    paint: (x, z) => { const m = fbm(x / 22, z / 22, 3), bare = step(.6, .72, fbm(x / 48 + 4, z / 48, 3)), bush = step(.66, .74, fbm(x / 75 + 20, z / 75 + 7, 3)); let c = mixc([170, 148, 92], [190, 168, 104], m); c = mixc(c, [158, 104, 66], bare); return mixc(c, [104, 112, 62], bush * .8); },
    kind: () => 0, trees: [[14, 10, 6], [-26, -22, 7], [40, -70, 6]],
    views: { weg: { x: 0, z: 52, a: 0, e: -6, h: 1.7 }, seite: { x: -8, z: 24, a: 115, e: -3, h: .9 }, weit: { x: 20, z: 110, a: -15, e: -4, h: 2.6 } } },
  ufer: { size: 640, lat: 47, city: 0, kinds: [GRASS.wiese, GRASS.schilf, GRASS.rasen], half: 1.2, water: 400, path: z => 24 + 6 * Math.sin(z / 40),
    h: (x, z) => 400 + (x + 6 * Math.sin(z / 33) + 3 * fbm(x / 20, z / 20, 2) - 3) * .11 + 1.2 * fbm(x / 26, z / 26, 2) - .5,
    paint: (x, z, y) => { const m = fbm(x / 19, z / 19, 3), wet = 1 - step(399.9, 400.25, y), shore = 1 - step(400.2, 401.1, y); let c = mixc([90, 116, 58], [110, 128, 64], m); c = mixc(c, [112, 108, 78], shore * .8); return mixc(c, [30, 52, 58], wet); },
    kind: (_x, _z, y) => y < 400.75 ? 1 : 0, trees: [[34, 8, 8], [44, -40, 9]],
    views: { weg: { x: 24, z: 52, a: -8, e: -6, h: 1.7 }, schilf: { x: 15, z: 30, a: -75, e: -6, h: 1.6 }, weit: { x: 40, z: 110, a: -30, e: -6, h: 3 } } },
};

async function main() {
  const name = q.get('s') ?? 'wiese', T = LANDS[name]; if (!T) throw new Error('Keine Landschaft ' + name + '. Vorhanden: ' + Object.keys(LANDS).join(', '));
  const tier = Math.min(3, Math.max(0, Math.round(num('t', 3)))) as Tier, strong = tier >= 2, V = T.views[q.get('v') ?? 'weg'] ?? Object.values(T.views)[0];
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, tier ? 2 : 1.5)); document.body.append(gl.domElement);
  const season = num('season', NaN), line = snowLine(T.lat, 10, Number.isNaN(season) ? undefined : season);
  const SUN = new Vector3(-.58, .62, .5).normalize(), [L, G] = await Promise.all([look(gl, SUN, strong), groundLook(gl, tier, { snowLine: line, city: T.city, south: T.lat < 0 })]), scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .2, 20000);
  scene.fog = new FogExp2(L.haze, .00013); const sun = new DirectionalLight('#fff1dc', L.env ? 3.5 : 2.9); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', L.env ? .28 : 1.5), sun, sun.target); if (L.env) { scene.environment = L.env; scene.environmentIntensity = .62; }
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(15000); sky.rotation.y = L.skyTurn; scene.add(sky);

  // Gelände: Höhen, Normalen und das unscharfe Luftbild (ein Bildpunkt sind etwa 2 m)
  const N = 320, size = T.size, half = size / 2, pos = new Float32Array((N + 1) * (N + 1) * 3), nor = new Float32Array(pos.length), uv = new Float32Array((N + 1) * (N + 1) * 2), idx = new Uint32Array(N * N * 6);
  const normal = (x: number, z: number, o: number[]) => { const e = 1.2, dx = (T.h(x + e, z) - T.h(x - e, z)) / (2 * e), dz = (T.h(x, z + e) - T.h(x, z - e)) / (2 * e), l = Math.hypot(dx, 1, dz); o[0] = -dx / l; o[1] = 1 / l; o[2] = -dz / l; return o; }, nn = [0, 1, 0];
  for (let j = 0, k = 0; j <= N; j++) for (let i = 0; i <= N; i++, k++) { const x = -half + i / N * size, z = -half + j / N * size; pos.set([x, T.h(x, z), z], k * 3); normal(x, z, nn); nor.set(nn, k * 3); uv.set([i / N, j / N], k * 2); }
  for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; idx.set([a, c, b, b, c, d], k); k += 6; }
  const PG = Math.min(512, Math.round(size / 2)), pic = new Uint8ClampedArray(PG * PG * 4), lin = (v: number) => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
  for (let j = 0, k = 0; j < PG; j++) for (let i = 0; i < PG; i++, k += 4) { const x = -half + (i + .5) / PG * size, z = -half + (j + .5) / PG * size, y = T.h(x, z); normal(x, z, nn); let c = T.paint(x, z, y, nn[1]); const d = Math.abs(x - T.path(z)); c = mixc(c, [168, 150, 118], 1 - step(T.half * .7, T.half + 1.6, d)); const sp = 1 + (hash(i, j) - .5) * .07; pic[k] = c[0] * sp; pic[k + 1] = c[1] * sp; pic[k + 2] = c[2] * sp; pic[k + 3] = 255; }
  const small = new OffscreenCanvas(PG, PG); small.getContext('2d')!.putImageData(new ImageData(pic, PG, PG), 0, 0); const big = document.createElement('canvas'); big.width = big.height = 1024; const bg = big.getContext('2d')!; bg.imageSmoothingQuality = 'high'; bg.filter = 'blur(1.2px)'; bg.drawImage(small, 0, 0, 1024, 1024);
  const aerial = new CanvasTexture(big); aerial.colorSpace = SRGBColorSpace; aerial.flipY = false; aerial.minFilter = LinearMipmapLinearFilter; aerial.magFilter = LinearFilter; aerial.anisotropy = 8;
  const geo = new BufferGeometry(); geo.setAttribute('position', new BufferAttribute(pos, 3)); geo.setAttribute('normal', new BufferAttribute(nor, 3)); geo.setAttribute('uv', new BufferAttribute(uv, 2)); geo.setIndex(new BufferAttribute(idx, 1));
  const U = G.U; if (q.get('det') === '0') U.uSoilB.value.x = 0;
  const land = new Mesh(geo, grounded(new MeshStandardMaterial({ map: aerial, roughness: 1, metalness: 0 }), G)); land.receiveShadow = true; scene.add(land);
  if (T.water !== undefined) { const w = new Mesh(new PlaneGeometry(size, size), new MeshStandardMaterial({ color: '#16302f', roughness: .06, metalness: 0 })); w.rotation.x = -Math.PI / 2; w.position.y = T.water; scene.add(w); }
  // Ein paar Bäume als einfache Körper, nur damit Schatten auf die Wiese fallen
  for (const [x, z, s] of T.trees) { const y = T.h(x, z), trunk = new Mesh(new CylinderGeometry(s * .035, s * .05, s * .5, 8), new MeshStandardMaterial({ color: '#4a3a2a', roughness: 1 })), crown = new Mesh(new IcosahedronGeometry(s * .36, 2), new MeshStandardMaterial({ color: name === 'savanne' ? '#566a34' : '#2f5226', roughness: 1 })); trunk.position.set(x, y + s * .25, z); crown.position.set(x, y + s * .68, z); crown.scale.y = name === 'savanne' ? .45 : 1.15; trunk.castShadow = crown.castShadow = true; scene.add(trunk, crown); }

  // Auskunft für das Gras: derselbe Boden, dieselbe Farbe, dieselbe Schneerechnung
  const c3 = [0, 0, 0], tint = [0, 0, 0];
  const aerialAt = (x: number, z: number) => { const u = Math.min(PG - 1.001, Math.max(0, (x + half) / size * PG - .5)), v = Math.min(PG - 1.001, Math.max(0, (z + half) / size * PG - .5)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = (j * PG + i) * 4, k2 = k + PG * 4; for (let c = 0; c < 3; c++) c3[c] = (lin(pic[k + c]) * (1 - a) + lin(pic[k + 4 + c]) * a) * (1 - b) + (lin(pic[k2 + c]) * (1 - a) + lin(pic[k2 + 4 + c]) * a) * b; return c3; };
  const probe = (x: number, z: number, spread: number, out: Float32Array) => {
    if (Math.abs(x) > half - 2 || Math.abs(z) > half - 2) { out[1] = 0; return true; } const y = T.h(x, z); normal(x, z, nn);
    let amount = soilGrass(aerialAt(x, z), nn[1], tint, T.dry ?? 0); const d = Math.abs(x - T.path(z)); amount = Math.min(1, amount * 1.6) * step(T.half + spread * .5, T.half + .9 + spread * .5, d) * (1 - snowCover(x, y, z, nn[1], nn[2], line, 300, T.lat < 0));
    if (T.water !== undefined) amount *= step(T.water - .25, T.water + .05, y);
    out[0] = y; out[1] = amount; out[2] = tint[0]; out[3] = tint[1]; out[4] = tint[2]; out[5] = T.kind(x, z, y); out[6] = nn[0]; out[7] = nn[2]; return true; };
  const field = q.get('grass') === '0' || !tier && !q.has('switch') ? null : grassField({ tier, kinds: T.kinds, probe, time: CLOCK, wind: [.8, .6, num('wind', .55)], density: num('dens', 1) }); if (field) scene.add(field.group);

  // Kamera
  let sx = V.x, sz = V.z, sa = V.a;
  if (V.seek === 'steil') { let best = 1e9; for (let r = 20; r < 900 && best > 1e8; r += 8) for (let k = 0; k < 48; k++) { const x = V.x + Math.cos(k / 48 * 6.283) * r, z = V.z + Math.sin(k / 48 * 6.283) * r; if (normal(x, z, nn)[1] < .5 && r < best) { best = r; const l = Math.hypot(nn[0], nn[2]); sx = x + nn[0] / l * 26; sz = z + nn[2] / l * 26; sa = Math.atan2(-nn[0], nn[2]) * 180 / Math.PI + 8; } } }
  if (V.seek === 'schnee') for (let z = half - 20; z > -half + 20; z -= 3) { normal(V.x, z, nn); if (snowAt(V.x, T.h(V.x, z), z, nn[1], nn[2], line) > .5) { sz = z + 14; break; } }
  if (V.seek === 'blumen') { let best = -1; for (let j = -40; j <= 40; j += 2) for (let i = -40; i <= 40; i += 2) { const x = V.x + i, z = V.z + j; let s = 0; for (const [a, b] of [[0, 0], [.5, .3], [-.4, .5], [.3, -.5], [-.5, -.3]]) s += flowerDrift(x + a, z + b); const o8 = new Float32Array(8); probe(x, z, .3, o8); if (o8[1] > .6 && Math.abs(x - T.path(z)) > T.half + 2.5 && s > best) { best = s; sx = x; sz = z + 1.5; } } }
  const cx = num('x', sx), cz = num('z', sz), az = num('a', sa) * Math.PI / 180, el = num('e', V.e) * Math.PI / 180, eye = num('h', V.h), dir = new Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)), focus = new Vector3();
  const place = (x: number, z: number) => { cam.position.set(x, T.h(x, z) + eye, z); cam.lookAt(cam.position.clone().add(dir)); const ahead = Math.min(9, eye * 3 + 3); focus.set(x + Math.sin(az) * ahead, 0, z - Math.cos(az) * ahead); focus.y = T.h(focus.x, focus.z);
    sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(SUN, 320); };
  gl.shadowMap.enabled = tier > 0; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.setScalar([1024, 1024, 2048, 4096][tier]); sun.shadow.radius = 2.2; const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5;
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  const fixed = q.has('time'), t0 = performance.now(); place(cx, cz);
  const draw = () => { CLOCK.value = fixed ? num('time', 0) : (performance.now() - t0) / 1000; field?.update(focus, cam, gl.domElement.height); if (field) { U.uSoilG.value.copy(field.shade); if (q.has('under')) U.uSoilG.value.w = num('under', 0); } gl.render(scene, cam); };
  const say = (extra = '') => { info.textContent = `${name} / ${q.get('v') ?? 'weg'} / Stufe ${field ? field.tier() : tier} (Boden ${G.tier}): ${field && field.blades() ? field.blades().toLocaleString('de') + ' Halme (' + field.triangles().toLocaleString('de') + ' Dreiecke) in ' + field.cells() + ' Kacheln' : 'ohne Halme'}, im Bild ${gl.info.render.triangles.toLocaleString('de')} Dreiecke, ${gl.info.render.calls} Aufrufe, Schneegrenze ${Math.round(line)} m${extra}`; };
  if (q.has('switch')) { const to = Math.min(3, Math.max(0, Math.round(num('switch', 0)))) as Tier; for (let i = 0; i < 4; i++) draw(); await G.set({ tier: to }); field?.set({ tier: to }); for (let i = 0; i < 40; i++) draw(); }
  if (q.get('bench')) { // Fahrt mit 30 km/h geradeaus: mittlere und längste Zeit je Bild, gemessen bis die Grafikkarte fertig ist
    for (let i = 0; i < 20; i++) draw(); const ctx = gl.getContext(), times: number[] = [], px = new Uint8Array(4);
    for (let i = 0; i < 150; i++) { const a = performance.now(); place(cx + Math.sin(az) * i * .14, cz - Math.cos(az) * i * .14); draw(); ctx.readPixels(0, 0, 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px); times.push(performance.now() - a); }
    times.sort((a, b) => a - b); const mean = times.reduce((a, b) => a + b, 0) / times.length; W.__bench = { mean, p95: times[Math.floor(times.length * .95)], max: times[times.length - 1] }; say(`\n${gpuName(ctx)}\nBild im Mittel ${mean.toFixed(2)} ms, 95 % unter ${times[Math.floor(times.length * .95)].toFixed(2)} ms, längstes ${times[times.length - 1].toFixed(2)} ms (${innerWidth}x${innerHeight})`); W.__ready = true; return; }
  let n = 0; const loop = () => { draw(); if (++n === 6) { say(); W.__ready = true; } requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

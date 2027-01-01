// Werkstatt für Licht und Nachbearbeitung der 3D-Welt: eine Straße mit Häusern, Wasser, Metall, Glas, Bäumen und fernen Bergen. Nur zum Entwickeln, gehört nicht zur fertigen Seite
// Aufruf: /dev/post.html?sky=klar|gold|bedeckt|hoch|alt (alt = Licht wie bisher) &tier=0..3 (Stufe aus worldtier.ts) &post=0 (direkt zeichnen) &tone=0 (alte Tonkurve) &toe=0..1 &ao=0..1 &bloom=0..2 &haze=<Sichtweite km> &fxaa=0|1 &grade=0 &cmp=.5 (links ohne, rechts mit)
//   &v=strasse|ecke|weit|metall|wasser|gegen  oder &px,py,pz,tx,ty,tz  &saz=<Sonnenrichtung in Grad>  &csm=1 (gestaffelte Schatten, &splits=32-130-600 &csmsize=2048)  &tris=<so viele Dreiecke zusätzlich>  &bench=1 (Zeiten messen)
import { BufferAttribute, Color, DirectionalLight, FogExp2, HemisphereLight, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, Quaternion, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, TorusKnotGeometry, Vector2, Vector3, BackSide, BufferGeometry, WebGLRenderer, type Material } from 'three';
import { flora } from '../src/welt/flora';
import { look } from '../src/welt/worldlook';
import { partMaterials } from '../src/welt/worldmats';
import { box, cyl, hip, kit, lathe, place, rgb, tone, type Flat, type Kit, type Place } from '../src/welt/worldmesh';
import { fogDensity, photoTone, post, type PostOpts } from '../src/welt/worldpost';
import type { Tier } from '../src/welt/worldtier';
import { sky as loadSky, sunShadows, type Shadows, type SkyKind } from '../src/welt/worldsky';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __bench?: Record<string, unknown>; __stats?: Record<string, unknown> };
const VIEWS: Record<string, number[]> = { strasse: [1.6, 1.7, 46, -1, 7, -70], ecke: [-1.5, 1.7, 9, -7, 4.6, -3], weit: [40, 55, 190, 0, 0, -260], metall: [-.6, 1.6, -1.5, 3.4, 1, -10], wasser: [22, 2.4, 44, 60, 0, -90], sonne: [-30, 14, -120, -80, 68, -76], abend: [-30, 14, -120, -101, 46, -58], gegen: [0, 1.7, -150, 1, 6, 0], oben: [0, 120, 60, 0, 0, -40] };
// Zufall mit festem Anfang, damit jedes Bild gleich aussieht
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const noise = (x: number, z: number) => Math.sin(x * .00031 + 1.3) * Math.cos(z * .00027 - .4) * .5 + Math.sin(x * .0009 + z * .0007) * .25 + Math.sin(x * .0023 - z * .0019 + 2.) * .12 + Math.sin(x * .006 + z * .0051) * .05;

function house(k: Kit, P: Place, w: number, floors: number, wall: number[], brick: boolean, roof: number[]) {
  const b = brick ? k.brick : k.plaster, H = floors * 3.1 + .4, bays = Math.max(2, Math.round(w / 3)), bay = w / bays, dark = tone(wall, .82);
  box(b, P, 0, w, 0, H, -9, -.3, wall, { bottom: false }); box(b, P, 0, w, 0, .9, -.3, 0, dark); box(k.stone, P, -.03, w + .03, 0, .5, -.3, .06, [.78, .76, .72]);
  for (let f = 0; f < floors; f++) { const y = f * 3.1 + .9;
    box(b, P, 0, w, y + 1.6, Math.min(H, y + 3.1), -.3, 0, wall);
    for (let i = 0; i <= bays; i++) { const x0 = i === 0 ? 0 : i * bay - .7, x1 = i === bays ? w : i * bay + .7; box(b, P, x0, x1, y, y + 1.6, -.3, 0, wall); }
    for (let i = 0; i < bays; i++) { const x0 = i * bay + .7, x1 = (i + 1) * bay - .7, door = f === 0 && i === 1;
      box(k.glass, P, x0, x1, door ? 0 : y, y + 1.6, -.3, -.26, door ? [.2, .13, .08] : [.75 + rnd() * .3, .78 + rnd() * .3, .85 + rnd() * .3]);
      box(k.trim, P, x0 - .06, x1 + .06, y - .07, y, -.3, .07, [.86, .84, .8]); box(k.trim, P, (x0 + x1) / 2 - .025, (x0 + x1) / 2 + .025, y, y + 1.6, -.26, -.2, [.9, .9, .88]); box(k.trim, P, x0, x1, y + 1.05, y + 1.1, -.26, -.2, [.9, .9, .88]); } }
  box(k.trim, P, -.12, w + .12, H - .22, H, -.3, .16, [.88, .86, .82]); hip(k.roof, P, -.3, w + .3, -9.3, .3, H, 3.2, .3, roof);
  if (rnd() < .7) box(k.brick, P, w * .3, w * .3 + .7, H + .8, H + 3.3, -5.4, -4.7, [.8, .62, .55]);
}
function build(k: Kit) {
  const walls = ['#e9dcc3', '#d9b48f', '#c9d2d6', '#e3c9a6', '#b8623f', '#efe7d6', '#c7a98a', '#9fb0a6'].map(rgb), roofs = ['#8a4a36', '#6d4038', '#5a5f66', '#7a3b2e'].map(rgb);
  for (const side of [0, 1]) { let z = 30; while (z > -250) { const w = 9 + Math.floor(rnd() * 3) * 3, fl = 2 + Math.floor(rnd() * 4), wall = walls[Math.floor(rnd() * walls.length)]; if (z - w < -70 && z > -84) { z -= 16; continue; } // eine Querstraße
      house(k, side ? place(7.5, 0, z - w, 180) : place(-7.5, 0, z, 0), w, fl, wall, rnd() < .25, roofs[Math.floor(rnd() * roofs.length)]); z -= w + (rnd() < .2 ? 3 : 0); } }
  // Gehwege mit Bordstein, Poller, eine Bronzefigur auf Sockel, ein Glashaus
  for (const s of [-1, 1]) { box(k.stone, place(s * 5.2, 0, 40, 0), 0, 300, 0, .14, -2.3 * 1, 2.3, [.74, .73, .7]); for (let z = 30; z > -240; z -= 11) cyl(k.metal, place(s * 3.2, .14, z, 0), 0, 0, 0, .95, .07, .06, 10, [.22, .23, .25]); }
  const S = place(4.2, .14, -12, 0); box(k.stone, S, -.6, .6, 0, 1, -.6, .6, [.8, .78, .72]); lathe(k.metal, S, 0, 0, [[.34, 1], [.3, 1.25], [.2, 1.5], [.28, 1.9], [.36, 2.3], [.3, 2.7], [.16, 2.95], [.2, 3.2], [.17, 3.45], [0, 3.6]], 18, [.62, .43, .24]);
  const G = place(-3.6, .14, -40, 0); for (const [x, z] of [[0, 0], [3, 0], [0, 2.4], [3, 2.4]]) box(k.metal, G, x - .04, x + .04, 0, 2.6, z - .04, z + .04, [.3, .31, .33]); box(k.glass, G, 0, 3, .1, 2.5, -.01, .01, [.9, .95, 1]); box(k.glass, G, 0, 3, .1, 2.5, 2.39, 2.41, [.9, .95, 1]); box(k.metal, G, -.1, 3.1, 2.6, 2.68, -.1, 2.5, [.3, .31, .33]);
}
function hills(): Mesh {
  const g = new PlaneGeometry(120000, 120000, 240, 240); g.rotateX(-Math.PI / 2); const p = g.getAttribute('position'), col = new Float32Array(p.count * 3), c = new Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z), ramp = Math.min(1, Math.max(0, (d - 1400) / 16000)), h = d < 1300 ? -30 : (noise(x, z) * .5 + .5) ** 1.6 * 2600 * ramp + Math.max(0, noise(x * 3.1, z * 2.7)) * 240 * ramp - 12; p.setY(i, h);
    c.setRGB(.07, .13, .04).lerp(new Color(.2, .19, .16), Math.min(1, Math.max(0, (h - 900) / 500))).lerp(new Color(.85, .87, .9), Math.min(1, Math.max(0, (h - 1650) / 250))); col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
  g.setAttribute('color', new BufferAttribute(col, 3)); g.computeVertexNormals(); return new Mesh(g, new MeshStandardMaterial({ vertexColors: true, roughness: 1 }));
}

async function main() {
  const tier = Math.max(0, Math.min(3, Math.round(num('tier', 3)))) as Tier, postTier = (q.get('post') === '0' ? 0 : tier) as Tier, kind = q.get('sky') ?? 'klar', old = kind === 'alt', strong = tier > 1;
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; if (q.get('tone') !== '0' && !old) photoTone(gl, num('toe', .25)); const pr = num('pr', Math.min(devicePixelRatio, 2)); gl.setPixelRatio(pr); gl.autoClear = false; document.body.append(gl.domElement);
  const saz = num('saz', 139) * Math.PI / 180, toward = new Vector3(Math.cos(saz), 0, Math.sin(saz)), OLD = new Vector3(-.58, .62, .5).normalize();
  const [L, S, F] = await Promise.all([look(gl, OLD, strong), old ? null : loadSky(gl, kind as SkyKind, { tier, big: q.has('big') ? q.get('big') !== '0' : undefined, toward, ground: new Color(.13, .15, .08) }), flora().catch(() => null)]);
  const PM = partMaterials(L, strong), far = new Scene(), near = new Scene(), cam = new PerspectiveCamera(num('f', 50), 1, .4, 9000), SUN = S ? S.sun.dir : OLD, hazeKm = num('haze', old ? 0 : S!.visibility), fogCol = S ? S.fog : L.haze;
  const suns = [far, near].map(s => { s.fog = new FogExp2(fogCol, hazeKm ? fogDensity(hazeKm) : .00013); const sun = new DirectionalLight(S ? S.sun.colour : '#fff1dc', (S ? S.sun.intensity : 3.5) * num('sunk', 1)); sun.position.copy(SUN); s.add(sun);
    if (S && q.get('env') === '0') s.add(new HemisphereLight(S.ambient.sky, S.ambient.ground, S.ambient.intensity)); else if (S) { s.environment = S.environment; s.environmentIntensity = num('env', 1); if (num('fill', 0) > 0) s.add(new HemisphereLight('#fff7ea', '#b9a98c', num('fill', 0))); } else { s.add(new HemisphereLight('#dbe8f8', '#7c7a62', L.env ? .28 : 1.5)); if (L.env) { s.environment = L.env; s.environmentIntensity = .62; } } return sun; }), sun = suns[1];
  gl.setClearColor(fogCol);
  if (S) { S.dome.scale.setScalar(60000); far.add(S.dome); if (q.has('show')) (S.dome.material as unknown as { uniforms: { show: { value: number } } }).uniforms.show.value = num('show', 1); } else { const m = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); m.scale.setScalar(60000); m.rotation.y = L.skyTurn; m.frustumCulled = false; far.add(m); }
  far.add(hills());
  // Nahe Welt: Wiese, Straße, Wasser, Häuser, Dinge aus Metall und Glas
  const tile = (n: keyof typeof L.map, u: number, v: number) => { const t = L.map[n].clone(); t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(u, v); return t; }, flatMesh = (w: number, d: number, m: Material, x: number, y: number, z: number) => { const o = new Mesh(new PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); o.receiveShadow = true; near.add(o); return o; };
  flatMesh(3400, 3400, new MeshStandardMaterial({ map: tile('grass', 700, 700), color: '#c9e08f', roughness: 1 }), 0, 0, 0);
  flatMesh(7.6, 330, new MeshStandardMaterial({ map: tile('asphalt' as keyof typeof L.map, 2, 80), color: q.get('road') ?? '#e2e2e2', roughness: .92, normalMap: q.has('nm') ? L.normal?.asphalt_n ?? null : null }), 0, .05, -110);
  flatMesh(60, 420, new MeshStandardMaterial({ color: '#0d2a33', roughness: .07, metalness: 0, envMapIntensity: 1.2 }), 55, .06, -120);
  const k = kit(); build(k); let tris = 0;
  for (const [key, mat] of [['plaster', PM.plaster], ['trim', PM.trim], ['glass', PM.glass], ['concrete', PM.concrete], ['brick', PM.brick], ['stone', PM.stone], ['roof', PM.roof], ['metal', PM.metal]] as [keyof Kit, Material][]) { const f: Flat = k[key].flat(); if (!f.idx.length) continue; const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.norm, 3)); g.setAttribute('uv', new BufferAttribute(f.uv, 2)); g.setAttribute('color', new BufferAttribute(f.col, 3)); g.setIndex(new BufferAttribute(f.idx, 1)); tris += f.idx.length / 3; const m = new Mesh(g, mat); m.castShadow = m.receiveShadow = true; near.add(m); }
  const chrome = new Mesh(new SphereGeometry(.7, 48, 24), new MeshStandardMaterial({ color: '#f2f2f2', metalness: 1, roughness: .04 })); chrome.position.set(2.4, .84, -9); chrome.castShadow = true; near.add(chrome);
  const white = new Mesh(new SphereGeometry(.7, 48, 24), new MeshStandardMaterial({ color: '#e8e8e8', roughness: .9 })); white.position.set(2.4, .84, -6.6); white.castShadow = white.receiveShadow = true; near.add(white);
  if (F) { const M = new Matrix4(), Q = new Quaternion(), UP = new Vector3(0, 1, 0), spots: [number, number, number][] = []; for (let i = 0; i < 150; i++) { const z = 60 - rnd() * 520, side = rnd() < .5 ? -1 : 1, x = side * (22 + rnd() * rnd() * 260); if (x > 24 && x < 86) continue; spots.push([x, z, .8 + rnd() * .7]); } for (let z = 20; z > -230; z -= 22) spots.push([3.9, z, .55], [-3.9, z - 11, .55]);
    const kinds = [...F.leafy, ...F.pine, ...F.birch]; kinds.forEach((plant, n) => { const mine = spots.filter((_, i) => i % kinds.length === n); for (const part of plant.parts) { const m = new InstancedMesh(part.geo, part.mat, mine.length); if (part.depth) m.customDepthMaterial = part.depth; mine.forEach(([x, z, s], i) => { const sc = s * 9 / plant.high; M.compose(new Vector3(x, 0, z), Q.setFromAxisAngle(UP, x * 7 + z), new Vector3(sc, sc, sc)); m.setMatrixAt(i, M); }); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; near.add(m); tris += (part.geo.index ? part.geo.index.count : part.geo.getAttribute('position').count) / 3 * mine.length; } }); }
  const extra = num('tris', 0); if (extra > 0) { const g = new TorusKnotGeometry(2.2, .7, 240, 42), each = g.index!.count / 3, n = Math.ceil(extra / each), m = new MeshStandardMaterial({ color: '#b9a58c', roughness: .8 }); for (let i = 0; i < n; i++) { const o = new Mesh(g, m); o.position.set((rnd() - .5) * 60 + (rnd() < .5 ? -45 : -75), 4 + rnd() * 30, 20 - rnd() * 320); o.rotation.set(rnd() * 6, rnd() * 6, 0); o.castShadow = o.receiveShadow = true; near.add(o); } tris += n * each; }
  // Schatten wie in der Welt: eine Karte rund um die Kamera. Mit csm=1 stattdessen drei gestaffelte Karten bis 600 m
  gl.shadowMap.enabled = strong; gl.shadowMap.type = PCFSoftShadowMap; let csm: Shadows | null = null;
  const single = () => { sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2 * (S?.sun.soft ?? 1); sun.shadow.intensity = S?.sun.shade ?? 1; const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5; near.add(sun.target); };
  if (strong && q.get('csm') === '1' && S) { near.remove(sun); csm = sunShadows(near, cam, S.sun, { splits: q.has('splits') ? q.get('splits')!.split('-').map(Number) : undefined, size: num('csmsize', 2048) }); csm.setup(near);
  } else if (strong) single();
  const v = VIEWS[q.get('v') ?? 'strasse'] ?? VIEWS.strasse, eye = new Vector3(num('px', v[0]), num('py', v[1]), num('pz', v[2])), aim = new Vector3(num('tx', v[3]), num('ty', v[4]), num('tz', v[5])); cam.position.copy(eye); cam.lookAt(aim);
  const aimSun = () => { sun.target.position.set(eye.x, 0, eye.z - 60); sun.position.copy(sun.target.position).addScaledVector(SUN, 320); }; if (!csm && strong) aimSun();
  const o: Partial<PostOpts> = { tier: postTier, haze: hazeKm, hazeColor: fogCol, sun: SUN, sunColor: S ? S.sun.colour : new Color('#fff1dc'), compare: num('cmp', 0) };
  for (const key of ['ao', 'aoRadius', 'bloom', 'bloomAt', 'exposure', 'contrast', 'split', 'saturation', 'vignette', 'grain', 'samples', 'maxPixels', 'hazeHeight', 'hazeBase', 'debug'] as const) if (q.has(key)) o[key] = num(key, 0);
  if (q.has('fxaa')) o.fxaa = q.get('fxaa') === '1'; if (q.get('grade') === '0') Object.assign(o, { contrast: 0, split: 0, saturation: 1, vignette: 0 });
  const P = post(gl, [[far, 40, 90000], [near, .4, 9000]], cam, o);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.near = .4; cam.far = 9000; cam.updateProjectionMatrix(); P.resize(innerWidth, innerHeight, pr); csm?.frustums(); }; fit(); addEventListener('resize', fit);
  let n = 0, last = performance.now(), ms = 16, busy = false, cycled = ''; const ctx = gl.getContext(), px = new Uint8Array(4), frame = () => { if (S) S.dome.position.copy(cam.position); if (csm) { cam.near = .4; cam.far = 9000; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); csm.update(); } P.render(1 / 60); };
  const say = () => { info.textContent = `${kind} · Stufe ${P.opts.tier}${q.get('post') === '0' ? ' (direkt)' : ''} · ${Math.round(tris).toLocaleString('de')} Dreiecke gebaut · ${P.info.calls} Aufrufe, ${P.info.triangles.toLocaleString('de')} Dreiecke je Bild · ${ms.toFixed(1)} ms${cycled ? ' · ' + cycled : ''}`; W.__stats = { calls: P.info.calls, triangles: P.info.triangles, ms, built: tris }; };
  const timed = (frames: number) => { frame(); ctx.readPixels(0, 0, 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px); const t = performance.now(); for (let i = 0; i < frames; i++) { frame(); ctx.readPixels(0, 0, 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px); } return (performance.now() - t) / frames; };
  // Messen: jede Einstellung mehrmals reihum, der beste Durchgang zählt (andere Programme stören sonst das Ergebnis). ms: ganzes Bild samt Warten auf die Grafikkarte, gpu: reine Rechenzeit der Grafikkarte, falls der Browser sie verrät
  const g2 = ctx as WebGL2RenderingContext, tq = g2.getExtension('EXT_disjoint_timer_query_webgl2') as { TIME_ELAPSED_EXT: number } | null;
  const gpu = async (frames: number) => { if (!tq) return -1; const qs: WebGLQuery[] = []; for (let i = 0; i < frames; i++) { const qy = g2.createQuery()!; g2.beginQuery(tq.TIME_ELAPSED_EXT, qy); frame(); g2.endQuery(tq.TIME_ELAPSED_EXT); qs.push(qy); } g2.flush();
    for (let t = 0; t < 150 && !g2.getQueryParameter(qs[qs.length - 1], g2.QUERY_RESULT_AVAILABLE); t++) await new Promise(r => setTimeout(r, 12));
    let sum = 0, k = 0; for (const qy of qs) { if (g2.getQueryParameter(qy, g2.QUERY_RESULT_AVAILABLE)) { sum += g2.getQueryParameter(qy, g2.QUERY_RESULT) / 1e6; k++; } g2.deleteQuery(qy); } return k ? sum / k : -1; };
  const bench = async () => { busy = true; const big = num('maxPixels', 0), free = { ao: undefined, bloom: undefined, fxaa: undefined, samples: undefined, maxPixels: big || undefined, haze: hazeKm }, off = { ao: 0, bloom: 0, haze: 0, fxaa: false };
    const list: [string, Partial<PostOpts>][] = [['Stufe 0', { tier: 0 }], ['Stufe 1', { tier: 1 }], ['Stufe 2', { tier: 2 }], ['Stufe 3', { tier: 3 }], ['3 nur Zwischenbild', { tier: 3, ...off }], ['3 Zwischenbild ohne MSAA', { tier: 3, ...off, samples: 0 }], ['3 + Kantenglättung am Ende', { tier: 3, ...off, fxaa: true }], ['3 + Eckenschatten fein', { tier: 3, ...off, ao: 1 }], ['2 + Eckenschatten einfach', { tier: 2, ...off, ao: .9, samples: 4 }], ['3 + Leuchten', { tier: 3, ...off, bloom: 1 }], ['3 + Dunst', { tier: 3, ...off, haze: hazeKm }]];
    const out: Record<string, { ms: number; gpu: number; calls: number; triangles: number }> = {}; for (let r = 0; r < num('rounds', 5); r++) for (const [name, s] of list) { P.set({ ...free, ...s }); timed(4); const ms = +timed(30).toFixed(2), gp = +(await gpu(16)).toFixed(2); out[name] = { ms: Math.min(ms, out[name]?.ms ?? 1e9), gpu: Math.min(gp, out[name]?.gpu ?? 1e9), calls: P.info.calls, triangles: P.info.triangles }; }
    P.set({ ...free, tier: postTier }); busy = false; W.__bench = out; info.textContent = JSON.stringify(out); };
  const loop = () => { const t = performance.now(); ms += (t - last - ms) * .1; last = t; if (!busy) frame(); if (++n % 20 === 0 && !W.__bench && !busy) say(); /* Probe: im Betrieb zurück zur einen Schattenkarte */ if (n === 8 && csm && q.get('csmoff') === '1') { csm.dispose(); csm = null; near.add(sun); single(); aimSun(); } if (n === 12 && q.get('cycle') === '1') { /* Probe: Stufen im Betrieb wechseln, danach darf nichts übrig bleiben */ const m = gl.info.memory, t0 = m.textures, g0 = m.geometries, p0 = gl.info.programs?.length ?? 0; for (let i = 0; i < 60; i++) { P.set({ tier: (i % 4) as Tier }); frame(); } P.set({ tier: postTier }); frame(); cycled = `Wechsel 60x: Texturen ${t0} -> ${m.textures}, Geometrien ${g0} -> ${m.geometries}, Programme ${p0} -> ${gl.info.programs?.length ?? 0}, Nebel ${near.fog ? 'an' : 'aus'}`; }
    if (n === 12) { if (q.get('bench') === '1') bench().then(() => { W.__ready = true; }, e => { W.__error = String(e); }); else W.__ready = true; } requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

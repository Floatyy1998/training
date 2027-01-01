// Werkstatt für Pflanzen: je Gegend eine kleine Landschaft mit dem Himmel, der Sonne und den Schatten der Welt. Nur zum Entwickeln.
// Aufruf: /dev/flora.html?s=<Gegend>&v=<3|15|80|weg|weit|boden|oben>&t=<Grafikstufe 0 bis 3>&dann=<Stufe, auf die nach dem Laden umgestellt wird>&a=<Art im Blick>&n=<Zahl der Bäume>&lod=<0 nah|1 mittel|3 fern erzwingen>&time=<Sekunden, hält den Wind an>
//   &solo=1 (nur der Baum im Blick, steht frei) &bestand=1 (dazu: Wuchsform wie im Wald) &v=<rand|unten|60> (4 m vor dem Kronenrand, unter der Krone, 60 m)
//   &haus=<Art,Art,…> (Pflanzen an Häusern vor einer Wand; Kasten mit Länge: kasten_rot:1.2) &hlod=1 (nur das grobe Netz) mit gap, dist, blick, h
//   &sky=<klar|gold|bedeckt|hoch>&saz=<Sonnenrichtung in Grad>&ort=<stadt: Bäume wie an Straßen>&x,z,h,a,e,f (Kamera von Hand: Ort, Augenhöhe, Blickrichtung, Neigung, Bildwinkel)
import { BufferAttribute, Color, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshStandardMaterial, PCFShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SRGBColorSpace, TextureLoader, Vector3, WebGLRenderer, WebGLRenderTarget } from 'three';
import { CLOCK } from '../src/welt/worldlook';
import { photoTone } from '../src/welt/worldpost';
import { sky as loadSky, type SkyKind } from '../src/welt/worldsky';
import { ART, ARTEN, FLORA_TIERS, SPOT, floraMix, forest, type Share } from '../src/welt/flora';
import { hauspflanzen, HAUSPFLANZEN_STUFEN } from '../src/welt/hauspflanzenbild';
import { HAUSPFLANZEN } from '../src/welt/hauspflanzen';
import type { Tier } from '../src/welt/worldtier';
import { packenAn } from '../src/welt/bildlader';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __stats?: unknown };
type Land = { name: string; style: number; lat: number; lon?: number; high: number; arid?: boolean; ground: 'grass' | 'sand' | 'forest'; tint: string; sky: SkyKind; /** Wellen im Gelände in Metern */ relief: number };
const LANDS: Record<string, Land> = {
  mitte: { name: 'Mitteleuropa', style: 0, lat: 48, high: 420, ground: 'grass', tint: '#b9cf86', sky: 'klar', relief: 1.6 },
  nord: { name: 'Norden', style: 6, lat: 62, high: 250, ground: 'grass', tint: '#a9bf80', sky: 'klar', relief: 2.2 },
  alpen: { name: 'Alpen, Bergwald', style: 4, lat: 46.6, high: 1650, ground: 'grass', tint: '#b5cc84', sky: 'hoch', relief: 4 },
  grenze: { name: 'Alpen, Baumgrenze', style: 4, lat: 46.6, high: 2050, ground: 'grass', tint: '#b9c58a', sky: 'hoch', relief: 4 },
  mittelmeer: { name: 'Mittelmeer', style: 1, lat: 42, high: 120, ground: 'grass', tint: '#d6cf96', sky: 'klar', relief: 1.8 },
  japan: { name: 'Japan', style: 14, lat: 35, high: 60, ground: 'grass', tint: '#b3cc84', sky: 'klar', relief: 1.2 },
  tropen: { name: 'Tropen', style: 17, lat: 4, high: 20, ground: 'grass', tint: '#a8cc7a', sky: 'klar', relief: 1 },
  savanne: { name: 'Savanne', style: 19, lat: -14, high: 1100, ground: 'sand', tint: '#e6cf9a', sky: 'hoch', relief: 1.2 },
  wueste: { name: 'Wüste in Amerika', style: 10, lat: 32, lon: -112, high: 700, arid: true, ground: 'sand', tint: '#f0d9ae', sky: 'hoch', relief: 1.5 },
  oase: { name: 'Oase', style: 10, lat: 26, lon: 30, high: 100, arid: true, ground: 'sand', tint: '#f3deb4', sky: 'hoch', relief: .8 },
};
const hash = (x: number, y: number) => { let h = (Math.imul(x, 0x9E3779B1) ^ Math.imul(y, 0x85EBCA77)) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D) >>> 0; h ^= h >>> 12; return (h & 0xFFFF) / 65535; };
const noise = (x: number, y: number) => { const fx = Math.floor(x), fy = Math.floor(y); let tx = x - fx, ty = y - fy; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); const a = hash(fx, fy), b = hash(fx + 1, fy), c = hash(fx, fy + 1), d = hash(fx + 1, fy + 1); return a + (b - a) * tx + (c + (d - c) * tx - a - (b - a) * tx) * ty; };
const rng = (seed: number) => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

async function main() {
  const T = LANDS[q.get('s') ?? 'mitte']; if (!T) throw new Error('Keine Gegend ' + q.get('s') + '. Vorhanden: ' + Object.keys(LANDS).join(', '));
  const tier = Math.min(3, Math.max(0, num('t', 3))) as Tier, B = FLORA_TIERS[tier], strong = tier >= 2, view = q.get('v') ?? '15';
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); gl.outputColorSpace = SRGBColorSpace; photoTone(gl); gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, tier ? 2 : 1.5)); document.body.append(gl.domElement);
  const saz = num('saz', -50) * Math.PI / 180, S = await loadSky(gl, (q.get('sky') as SkyKind) ?? T.sky, { strong, toward: new Vector3(Math.sin(saz), 0, Math.cos(saz)), ground: new Color(T.tint).multiplyScalar(.2) }), scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .2, 20000);
  scene.fog = new FogExp2(S.fog, .00013); S.dome.scale.setScalar(9000); scene.add(S.dome); const sun = new DirectionalLight(S.sun.colour, S.sun.intensity); scene.add(sun, sun.target);
  if (S.environment) { scene.environment = S.environment; scene.environmentIntensity = 1; } else scene.add(new HemisphereLight(S.ambient.sky, S.ambient.ground, S.ambient.intensity));
  // Boden: sanfte Wellen, damit nichts wie auf einem Tisch steht
  const high = (x: number, z: number) => T.relief * (noise(x / 37 + 5, z / 37) + .5 * noise(x / 13, z / 13 + 9) - .75), SIZE = 1400, N = 220, pg = new PlaneGeometry(SIZE, SIZE, N, N); pg.rotateX(-Math.PI / 2);
  const pp = pg.getAttribute('position') as BufferAttribute; for (let i = 0; i < pp.count; i++) pp.setY(i, high(pp.getX(i), pp.getZ(i))); pg.computeVertexNormals();
  const gt = await new TextureLoader().loadAsync(import.meta.env.BASE_URL + 'world/' + (T.ground === 'sand' ? 'sand' : T.ground === 'forest' ? 'forest' : 'grass') + '.webp'); gt.colorSpace = SRGBColorSpace; gt.wrapS = gt.wrapT = RepeatWrapping; gt.repeat.set(SIZE / 5, SIZE / 5); gt.anisotropy = 8;
  const ground = new Mesh(pg, new MeshStandardMaterial({ map: gt, color: T.tint, roughness: 1, metalness: 0 })); ground.receiveShadow = true; scene.add(ground);

  // Pflanzen verteilen: ein Baum im Blick, von jeder Art einer am Weg, dahinter Wald
  const solo = q.has('solo'), M = floraMix(T.style, T), town = q.get('ort') === 'stadt', list = (town || !M.wood.length ? M.town : M.wood).filter(([a]) => ARTEN[a]), R = rng(num('seed', 7)), spots: number[] = [], taken: number[][] = [];
  const draw = (l: Share[]) => { let t = l.reduce((s, x) => s + x[1], 0) * R(); for (const x of l) if ((t -= x[1]) <= 0) return x[0]; return l[l.length - 1][0]; };
  const put = (a: number, x: number, z: number, k = .85 + R() * .3) => { spots.push(x, high(x, z), z, a, k, R() * 6.283, (R() - .5) * 1.4, Math.min(1, M.dry + (R() - .5) * .25)); taken.push([x, z, ARTEN[a].r * .55 * k]); };
  const free = (x: number, z: number, r: number) => !(Math.abs(x) < 5 + r * .4 && z > -6 && z < 240) && taken.every(t => Math.hypot(t[0] - x, t[1] - z) > t[2] + r);
  const focus = ART[q.get('a') ?? ''] ?? list[0]?.[0] ?? ART.busch, treeCount = num('n', 400);
  if (ARTEN[focus]) { put(focus, 0, 0, 1); spots[spots.length - 3] = num('yaw', .6); spots[spots.length - 2] = 0; if (solo && q.has('bestand')) for (const [x, z] of [[-3, 4], [3, 4], [5, -1], [-5, -1], [2, -5], [-2, -5]]) put(focus, x, z, .001); } // unsichtbar kleine Nachbarn: der Baum nimmt die Wuchsform aus dem Wald
  // reihe=fichte,tanne,…: mehrere Arten nebeneinander (Stern dahinter: Form als Straßenbaum), Abstand gap in Metern, Kamera dist Meter davor
  const reihe = (q.get('reihe') ?? '').split(',').filter(a => a.replace('*', '') in ART), gap = num('gap', 24); if (reihe.length) { spots.length = 0; reihe.forEach((a, i) => { const x = (i - (reihe.length - 1) / 2) * gap; spots.push(x, high(x, 0), 0, ART[a.replace('*', '')], a.endsWith('*') ? 101 : 1, num('yaw', .6), 0, 0); }); }
  // drei=1: dieselbe Art dreimal, 4 m vor dem Kronenrand, in 15 und in 60 m, so stehen alle drei Bauweisen nebeneinander im selben Licht
  if (q.has('drei')) { spots.length = 0; reihe.push(ARTEN[focus].key); const r = ARTEN[focus].r, d = [Math.max(4.5, r * .8 + 2), Math.max(15, r + 9), 60]; [-36, 5, 34].forEach((w, i) => { const x = d[i] * Math.sin(w * Math.PI / 180), z = 20 - d[i] * Math.cos(w * Math.PI / 180); spots.push(x, high(x, z), z, focus, 1, .6 + i * 1.7, 0, 0); }); }
  if (!solo) list.forEach(([a], i) => { if (a !== focus || list.length < 2) { const side = i % 2 ? 1 : -1, z = 9 + i * 7.5; put(a, side * (7 + ARTEN[a].r * .7 + R() * 3), z + R() * 3); } });
  if (list.length && !solo) for (let tries = 0, n = taken.length; n < treeCount && tries < treeCount * 40; tries++) { const a = draw(list), far = R() < .55, x = (R() - .5) * (far ? 620 : 150), z = far ? 260 - R() * 620 : 120 - R() * 190, r = ARTEN[a].r * (town ? 1.1 : .5); if (!free(x, z, r)) continue; put(a, x, z); n++; }
  let HP: ReturnType<typeof hauspflanzen> | null = null; if (q.has('haus')) { spots.length = 0; const l = q.get('haus')!.split(','), g = num('gap', 1), d: number[] = []; if (q.has('hlod')) HAUSPFLANZEN_STUFEN[tier].nah = 0;
    l.forEach((e, i) => { const [a, lang] = e.split(':'), n = HAUSPFLANZEN.indexOf(a), x = (i - (l.length - 1) / 2) * g; if (n < 0) throw new Error('Keine Hauspflanze ' + a); d.push(n, x, high(x, 0) + (a.startsWith('ampel') ? 2.35 : a.startsWith('kasten') ? 1.15 : 0), a.startsWith('ampel') ? .36 : a.startsWith('kasten') || a === 'bougainvillea' ? 0 : .42, lang ? +lang : 1, 0); });
    HP = hauspflanzen({ tier }); HP.setze(1, Float32Array.from(d)); scene.add(HP.group); const wand = new Mesh(new PlaneGeometry(60, 5), new MeshStandardMaterial({ color: q.get('wand') ?? '#b9aa93', roughness: 1 })); wand.position.set(0, high(0, 0) + 2, -.01); wand.receiveShadow = true; scene.add(wand); }
  const trees = spots.length / SPOT; let bushes = 0, smalls = 0;
  if (M.shrubs.length && !solo) for (let i = 0; i < num('busch', Math.round(M.bushes[1] * 6 + M.bushes[0] * .5 + 30)); i++) { const x = (R() - .5) * 130, z = 95 - R() * 150; if (Math.abs(x) < 2.2) continue; put(draw(M.shrubs), x, z, .7 + R() * .6); bushes++; }
  if (M.ground.length && !solo) for (let i = 0; i < num('klein', Math.round(900 * M.small[1] / 6)); i++) { const x = (R() - .5) * (30 + R() * 90), z = 60 - R() * 90; if (Math.abs(x) < 1.3) continue; const a = draw(M.ground); spots.push(x, high(x, z), z, a, .7 + R() * .7, R() * 6.283, (R() - .5) * 1.2, M.dry); smalls++; }

  if (q.has('roh')) localStorage.setItem('welt.packen', '0'); else localStorage.removeItem('welt.packen'); packenAn(gl, 1); // roh=1: Bilder ungepackt, zum Vergleich
  // bereit=1: Programme vorab im Hintergrund übersetzen lassen wie die Welt; __stats.spaet nennt, was trotzdem erst beim Zeichnen entstand
  const spaet: string[] = [], zwischen = new WebGLRenderTarget(1, 1); /* Schattenkarten werden in ein Zwischenbild gezeichnet und brauchen dafür eigene Programme */ const F = forest({ tier, bereit: q.has('bereit') ? (g, s) => { const a = gl.compileAsync(g, cam, scene), f = scene.fog; scene.fog = null; gl.setRenderTarget(zwischen); const b = s && gl.compileAsync(s, cam, scene); gl.setRenderTarget(null); scene.fog = f; return Promise.all([a, b]); } : undefined, only: q.has('lod') ? num('lod', 0) as 0 | 1 | 3 : undefined }); scene.add(F.group); F.set({ sun: S.sun.dir, sunColour: S.sun.colour.clone().multiplyScalar(S.sun.intensity / Math.PI), gust: num('wind', 1) }); F.put('alles', new Float32Array(spots));
  // Schatten wie in der Welt: eine Karte rund um die Kamera
  if (B.shadows) { gl.shadowMap.enabled = true; gl.shadowMap.type = PCFShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2 * S.sun.soft; sun.shadow.intensity = S.sun.shade; const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5; }
  const fh = ARTEN[focus]?.h ?? 2, fr = ARTEN[focus]?.r ?? 1, V: Record<string, number[]> = { hoch: [fr * .3, fr * .5, 1.7, 0, fh * .8], rand: [fr * .35, fr * .92 + 4, 2.3, 0, Math.min(fh * .5, 4.4)], unten: [fr * .3, fr * .45, 1.7, 0, fh * .62], 60: [6, 60, 1.7, 0, fh * .44], 3: [1.1, 3, 1.7, 0, Math.min(fh * .45, 4.2)], 15: [2.5, 15, 1.7, 0, fh * .46], 80: [7, 80, 1.7, 0, fh * .42], weg: [0, 62, 1.7, 0, 3.2], weit: [40, 230, 14, 0, 6], boden: [1.4, 7, 1.1, 0, .3], oben: [60, 150, 70, 0, 0] };
  if (reihe.length || HP) V.reihe = [0, num('dist', 100), 1.7, 0, num('blick', 11)]; const v = V[reihe.length || HP ? 'reihe' : view] ?? V[15], eye = new Vector3(num('x', v[0]), 0, num('z', v[1])); eye.y = high(eye.x, eye.z) + num('h', v[2]); cam.position.copy(eye);
  if (q.has('a_') || q.has('e')) { const a = num('a_', 0) * Math.PI / 180, e = num('e', 0) * Math.PI / 180; cam.lookAt(eye.x + Math.sin(a) * Math.cos(e), eye.y + Math.sin(e), eye.z - Math.cos(a) * Math.cos(e)); } else cam.lookAt(v[3], high(v[3], 0) + v[4], 0);
  sun.target.position.set(eye.x * .5, 0, eye.z * .5); sun.position.copy(sun.target.position).addScaledVector(S.sun.dir, 320);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  const fixed = q.has('time'), t0 = performance.now(); let n = 0, calm = 0, ms = 0, prev = performance.now(), switched = false, shown = tier;
  const loop = () => {
    const now = performance.now(); ms += (now - prev - ms) * .1; prev = now; CLOCK.value = fixed ? num('time', 0) : (now - t0) / 1000; S.dome.position.copy(cam.position); F.update(cam, innerHeight); HP?.update(cam); const p0 = gl.info.programs!.length; gl.render(scene, cam); if (n) for (const p of gl.info.programs!.slice(p0)) { const k = p.cacheKey.split(','), nah = gl.info.programs!.slice(0, p0).map(o => { const l = o.cacheKey.split(','); return k.flatMap((v, i) => v === l[i] ? [] : [`${i}: ${l[i]?.slice(-40)} > ${v.slice(-40)}`]).concat(l.length === k.length ? [] : ['Länge']); }).sort((a, b) => a.length - b.length)[0] ?? []; /* womit sich das späte Programm vom ähnlichsten fertigen unterscheidet */ spaet.push(n + ' ' + p.name + ' ' + nah.slice(0, 4).join(' | ')); } n++;
    calm = F.busy || HP && !HP.stats.stueck ? 0 : calm + 1;
    if (calm === 6 || (calm > 6 && n % 30 === 0)) { const r = gl.info.render, st = F.stats; W.__stats = { tier: shown, trees, bushes, smalls, ...st, haus: HP?.stats, drawn: r.triangles, drawCalls: r.calls, ms: +ms.toFixed(1), spaet };
      info.textContent = `${T.name}, Stufe ${shown}${switched ? ' (im Betrieb umgestellt von ' + tier + ')' : ''}: ${trees} Bäume, ${bushes} Büsche, ${smalls} Kleines\nnah ${st.near}, mittel ${st.mid}, fern ${st.far}, klein ${st.small}: ${Math.round(st.triangles / 1000)} Tsd. Dreiecke in ${st.calls} Aufrufen (ohne Schatten)\nganzes Bild mit Boden und Schatten: ${Math.round(r.triangles / 1000)} Tsd. Dreiecke, ${r.calls} Aufrufe, ${ms.toFixed(1)} ms\nPakete ${st.packs.join(', ')}: ${(st.bytes / 1048576).toFixed(2)} MB`; }
    if (calm === 8 && q.has('dann') && !switched) { switched = true; calm = 0; shown = num('dann', tier) as Tier; F.set({ tier: shown }); } // im Betrieb umstellen, ohne neu zu laden
    else if (calm === 8) W.__ready = true;
    requestAnimationFrame(loop);
  }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

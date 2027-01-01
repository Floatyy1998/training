// Werkstatt für das Leben der 3D-Welt: ein gepflasterter Platz mit Gassen, einer Straße (die eigene Strecke) und einem Kanal. Menschen gehen, stehen und sitzen, Boote fahren und liegen am Ufer. Nur zum Entwickeln, gehört nicht zur fertigen Seite
// Aufruf: /dev/leben.html?v=nah|platz|weit|kanal|gasse|strasse|film|boot  oder &px,py,pz,tx,ty,tz  &tier=0..3  &style=<Nummer aus worldstyle.ts>  &hour=<Uhrzeit>  &t=<Sekunden Vorlauf, danach steht das Bild>  &run=1 (läuft weiter)
//   &rider=1 (ein Fahrer fährt die Straße entlang, Menschen warten am Rand)  &sky=klar|gold|bedeckt  &bench=1 (Kosten messen)  &f=<Brennweite als Bildwinkel>
import { BoxGeometry, BufferAttribute, BufferGeometry, Color, DirectionalLight, FogExp2, Mesh, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SRGBColorSpace, Vector3, WebGLRenderer, type Material } from 'three';
import { life, LIFE, type Fahrer } from '../src/welt/worldlife';
import { lebensnetz, type Linie } from '../src/welt/worldleben';
import { moebelbild } from '../src/welt/strassenmoebelbild';
import { MASS, MOEBEL, type Moebel } from '../src/welt/strassenmoebel';
import { look } from '../src/welt/worldlook';
import { partMaterials } from '../src/welt/worldmats';
import { box, hip, kit, place, rgb, tone, type Flat, type Kit, type Place } from '../src/welt/worldmesh';
import { fogDensity, photoTone } from '../src/welt/worldpost';
import { sky as loadSky, type SkyKind } from '../src/welt/worldsky';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __stats?: Record<string, unknown>; __step?: (dt: number, n: number) => void };
const VIEWS: Record<string, number[]> = { nah: [3, 1.65, 9, -5, 1.1, -3], platz: [-26, 7, 24, 0, .5, -4], weit: [70, 34, 80, 0, 0, 2], kanal: [-34, 2.3, 18.2, 30, 0, 24.5], gasse: [-27, 1.65, .9, -70, 1.3, -.4], strasse: [-34, 1.5, -22, 40, 1.2, -22], film: [40, 1.15, 23.6, 40, .85, 17.6], boot: [8, 2.2, 18.6, -6, .2, 25] };
let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

function house(k: Kit, P: Place, w: number, deep: number, floors: number, wall: number[], roof: number[]) {
  const H = floors * 3.1 + .4, bays = Math.max(2, Math.round(w / 3)), bay = w / bays;
  box(k.plaster, P, 0, w, 0, H, -deep, -.3, wall, { bottom: false }); box(k.plaster, P, 0, w, 0, .9, -.3, 0, tone(wall, .82));
  for (let f = 0; f < floors; f++) { const y = f * 3.1 + .9; box(k.plaster, P, 0, w, y + 1.6, Math.min(H, y + 3.1), -.3, 0, wall);
    for (let i = 0; i <= bays; i++) box(k.plaster, P, i === 0 ? 0 : i * bay - .7, i === bays ? w : i * bay + .7, y, y + 1.6, -.3, 0, wall);
    for (let i = 0; i < bays; i++) { const x0 = i * bay + .7, x1 = (i + 1) * bay - .7, door = f === 0 && i === 1; box(k.glass, P, x0, x1, door ? 0 : y, y + 1.6, -.3, -.26, door ? [.2, .13, .08] : [.75 + rnd() * .3, .78 + rnd() * .3, .85 + rnd() * .3]); box(k.trim, P, x0 - .06, x1 + .06, y - .07, y, -.3, .07, [.86, .84, .8]); } }
  box(k.trim, P, -.12, w + .12, H - .22, H, -.3, .16, [.88, .86, .82]); hip(k.roof, P, -.3, w + .3, -deep - .3, .3, H, 2.6, .3, roof);
}
/** Eine Häuserzeile ab (x, z) in Richtung deg (0 Norden, 90 Osten); die Fronten schauen nach rechts der Laufrichtung */
function row(k: Kit, x: number, z: number, deg: number, len: number, deep = 9) {
  const walls = ['#e9dcc3', '#d9b48f', '#e3c9a6', '#c98f6a', '#efe7d6', '#c7a98a', '#d8c2a0', '#e6b9a0'].map(rgb), roofs = ['#8a4a36', '#7a4436', '#935440'].map(rgb), P0 = place(x, 0, z, deg); let s = 0;
  while (s < len - 5) { const w = Math.min(len - s, 6 + Math.floor(rnd() * 3) * 3); house(k, place(x + P0.ux * s, 0, z + P0.uz * s, deg), w, deep, 2 + Math.floor(rnd() * 3), walls[Math.floor(rnd() * walls.length)], roofs[Math.floor(rnd() * roofs.length)]); s += w; }
}

async function main() {
  const tier = Math.max(0, Math.min(3, Math.round(num('tier', 3)))) as Tier, strong = tier > 1, style = num('style', 2);
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; photoTone(gl, .25); gl.setPixelRatio(num('pr', 1)); document.body.append(gl.domElement);
  const saz = num('saz', 215) * Math.PI / 180, [L, S] = await Promise.all([look(gl, null, strong), loadSky(gl, (q.get('sky') ?? 'klar') as SkyKind, { tier, toward: new Vector3(Math.cos(saz), 0, Math.sin(saz)), ground: new Color(.2, .19, .17) })]);
  const PM = partMaterials(L, strong), scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .2, 6000);
  scene.fog = new FogExp2(S.fog, fogDensity(S.visibility)); scene.environment = S.environment; gl.setClearColor(S.fog); S.dome.scale.setScalar(5000); scene.add(S.dome);
  const sun = new DirectionalLight(S.sun.colour, S.sun.intensity); scene.add(sun, sun.target);
  gl.shadowMap.enabled = strong; gl.shadowMap.type = PCFSoftShadowMap; if (strong) { sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2 * S.sun.soft; sun.shadow.intensity = S.sun.shade; const sc = sun.shadow.camera; sc.left = sc.bottom = -90; sc.right = sc.top = 90; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .3; }
  // Boden: Pflaster überall, Asphalt für die Straße, Wasser im Kanal mit Ufermauern
  const tile = (n: keyof typeof L.map, u: number, v: number) => { const t = L.map[n].clone(); t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(u, v); return t; }, flat = (w: number, d: number, m: Material, x: number, y: number, z: number) => { const o = new Mesh(new PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); o.receiveShadow = true; scene.add(o); return o; };
  const stone = new MeshStandardMaterial({ map: tile('paved', 110, 40), color: '#d9d2c4', roughness: .9 });
  flat(440, 160, stone, 0, 0, -60); flat(440, 160, new MeshStandardMaterial({ map: tile('paved', 110, 40), color: '#d9d2c4', roughness: .9 }), 0, 0, 108);
  flat(440, 7, new MeshStandardMaterial({ map: tile('asphalt', 110, 2), color: '#dcdcdc', roughness: .92 }), 0, .02, -22);
  flat(440, 8, new MeshStandardMaterial({ color: '#17362f', roughness: .08, metalness: 0 }), 0, -.8, 24);
  for (const z of [20, 28]) { const m = new Mesh(new BoxGeometry(440, 1.6, .5), new MeshStandardMaterial({ map: tile('stone', 150, .6), color: '#b9b1a2', roughness: .95 })); m.position.set(0, -.8, z + (z < 24 ? -.25 : .25)); m.receiveShadow = m.castShadow = true; scene.add(m); }
  const k = kit();
  row(k, -110, -28.2, 90, 104); row(k, 6, -28.2, 90, 100);                 // Straße Nordseite (Lücke für die Gasse nach Norden)
  row(k, 110, -15.8, 270, 86); row(k, -24, -15.8, 270, 86);                // Straße Südseite
  row(k, -66, -2.4, 90, 42, 4.4); row(k, -24, 2.4, 270, 40);               // Gasse nach Westen
  row(k, 24, 1.5, 90, 84, 8); row(k, 108, 6.5, 270, 84, 8);                // Gasse nach Osten
  row(k, 120, 31, 270, 240);                                               // jenseits des Kanals
  const seats: number[] = []; for (const [x, z, yaw] of [[-8, -9, 0], [8, -9, 0], [-12, 9, Math.PI], [12, 9, Math.PI], [-17.5, 0, Math.PI / 2]]) { const P = place(x, 0, z, 90 - yaw * 180 / Math.PI); box(k.stone, P, -.9, .9, .38, .46, -.22, .22, [.5, .36, .24]); box(k.stone, P, -.85, -.72, 0, .38, -.2, .2, [.3, .3, .3]); box(k.stone, P, .72, .85, 0, .38, -.2, .2, [.3, .3, .3]); seats.push(x - .4, z, yaw, .46, x + .45, z, yaw, .46); }
  for (const [key, mat] of [['plaster', PM.plaster], ['trim', PM.trim], ['glass', PM.glass], ['stone', PM.stone], ['roof', PM.roof]] as [keyof Kit, Material][]) { const f: Flat = k[key].flat(); if (!f.idx.length) continue; const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.norm, 3)); g.setAttribute('uv', new BufferAttribute(f.uv, 2)); g.setAttribute('color', new BufferAttribute(f.col, 3)); g.setIndex(new BufferAttribute(f.idx, 1)); const m = new Mesh(g, mat); m.castShadow = m.receiveShadow = true; scene.add(m); }

  // Das Leben: Wege, Strecke, Bänke, ein Aussichtspunkt am Kanal, das Wasser
  const linie = (pts: number[], half: number, auto = false): Linie => { let d = 0; return { w: { cls: auto ? 'secondary' : 'path', sub: auto ? '' : 'pedestrian', service: '', unpaved: false, paved: true, town: true, bridge: false, area: false, pts, holes: [] }, s: { half, kind: 0, walk: auto ? 2.4 : 0, rail: 0 }, car: auto, foot: !auto, skip: false, near: true, v: Array.from({ length: pts.length / 2 }, (_, i) => { if (i) d += Math.hypot(pts[i * 2] - pts[i * 2 - 2], pts[i * 2 + 1] - pts[i * 2 - 1]); return { x: pts[i * 2], z: pts[i * 2 + 1], d, h: half, l: auto ? 2.4 : 0, r: auto ? 2.4 : 0 }; }) }; };
  const platz = { ...linie([], 1).w, area: true, pts: [-20, -14, 20, -14, 20, 14, -20, 14] }, netz = lebensnetz({ rand: [-150, -80, 150, 80], flaechen: [platz], haeuser: [], staemme: [], stadt: () => 1, hoch: () => 0, nass: (_x, z) => z > 20 && z < 28, belegt: (_x, z) => Math.abs(z + 22) < 3.5 ? 3 : 1, strecke: (_x, z) => Math.abs(z + 22), spiegel: () => -.8, wasser: q.get('water') === '0' ? [] : [{ art: 'kanal', pts: [-150, 24, -60, 24, 60, 24, 150, 24] }],
    linien: [linie([-110, -22, 110, -22], 3.5, true), linie([-20, 0, -45, 0, -68, 0], 2.2), linie([-68, 0, -68, 14, -68, 17.6], 1.6), linie([20, 4, 60, 4, 108, 4], 2.3), linie([0, -14, 0, -60], 1.7), linie([-110, 17.6, -20, 17.6, 20, 17.6, 110, 17.6], 1.8), linie([0, 14, 0, 17.6], 2)] });
  const live = life({ tier, style, time: num('hour', 14), monat: num('monat', 6), seed: num('seed', 5), strecke: (_x, z) => Math.abs(z + 22) }); scene.add(live.group); const W0 = {};
  live.dazu(W0, netz); { const l: number[] = []; for (let i = 0; i < seats.length; i += 4) l.push(seats[i], seats[i + 3] - .45, seats[i + 1], seats[i + 2], 1); live.fest(W0, Float32Array.from(l)); }
  await live.settled();
  const riderOn = q.get('rider') === '1', rider = new Mesh(new BoxGeometry(.5, 1.7, 1.8), new MeshStandardMaterial({ color: '#c43' })); rider.visible = riderOn; rider.castShadow = true; scene.add(rider);
  const v = VIEWS[q.get('v') ?? 'nah'] ?? VIEWS.nah, eye = new Vector3(num('px', v[0]), num('py', v[1]), num('pz', v[2])), aim = new Vector3(num('tx', v[3]), num('ty', v[4]), num('tz', v[5])); cam.position.copy(eye); cam.lookAt(aim); cam.updateMatrixWorld();
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  sun.target.position.set(eye.x * .5, 0, eye.z * .5); sun.position.copy(sun.target.position).addScaledVector(S.sun.dir, 300);
  let time = 0; const R = { x: 0, z: -22 }, fahrer = (): Fahrer[] => riderOn ? [{ x: R.x, z: R.z, platz: .85, spur: Array.from({ length: 24 }, (_, i) => [R.x - 6 + i, R.z]).flat() }] : [];
  const step = (dt: number) => { time += dt; R.x = -70 + (time * 5) % 140; rider.position.set(R.x, .85, R.z); live.update(dt, cam, fahrer()); };
  const pre = num('t', 12); for (let i = 0; i < pre * 30; i++) step(1 / 30);
  const draw = () => { S.dome.position.copy(cam.position); gl.render(scene, cam); }, ctx = gl.getContext(), px = new Uint8Array(4);
  const timed = (frames: number, tick: number) => { draw(); ctx.readPixels(0, 0, 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px); const t = performance.now(); for (let i = 0; i < frames; i++) { if (tick) step(tick); draw(); ctx.readPixels(0, 0, 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px); } return (performance.now() - t) / frames; };
  const say = (extra = '') => { const s = live.stats(); gl.info.reset(); draw(); info.textContent = `Stufe ${tier} · ${s.people} Menschen (${s.near} nah, ${s.far} fern, ${s.sorts} Sorten) · ${s.boats} Boote, ${s.crew} an Bord · Leben: ${s.tris.toLocaleString('de')} Dreiecke in ${s.calls} Aufrufen · Bild: ${gl.info.render.calls} Aufrufe, ${gl.info.render.triangles.toLocaleString('de')} Dreiecke${extra}`; W.__stats = { ...s, sceneCalls: gl.info.render.calls, sceneTris: gl.info.render.triangles, budget: LIFE[tier] }; };
  draw(); draw(); W.__step = (dt, n) => { for (let i = 0; i < n; i++) step(dt); say(); }; // für Filmstreifen: von außen weiterschalten
  if (q.get('bench') === '1') { // Kosten: Bild mit und ohne Leben, dazu die Rechenzeit von update allein; der beste von fünf Durchgängen zählt
    let on = 1e9, off = 1e9, cpu = 1e9; for (let r = 0; r < 5; r++) { live.group.visible = true; timed(5, 0); on = Math.min(on, timed(40, 0)); live.group.visible = false; timed(5, 0); off = Math.min(off, timed(40, 0)); live.group.visible = true; const t = performance.now(); for (let i = 0; i < 200; i++) step(1 / 60); cpu = Math.min(cpu, (performance.now() - t) / 200); }
    say(` · mit Leben ${on.toFixed(2)} ms, ohne ${off.toFixed(2)} ms, update ${cpu.toFixed(3)} ms`); Object.assign(W.__stats!, { on, off, cpu }); W.__ready = true; return; }
  if (q.get('cycle') === '1') { // Probe: Stufen im Lauf wechseln, am Ende muss wieder alles da sein
    const seen: string[] = []; for (const t of [0, 2, 1, 3, 0, 3] as Tier[]) { live.set({ tier: t }); await live.ready; await new Promise(r => setTimeout(r, 1500)); for (let i = 0; i < 300; i++) step(1 / 30); const s = live.stats(); seen.push(`${t}: ${s.people} Menschen, ${s.boats} Boote, ${s.sorts} Sorten`); }
    say(' · ' + seen.join(' | ')); W.__ready = true; return; }
  say(); W.__ready = true;
  if (q.get('run') === '1') { let last = performance.now(), n = 0; const loop = () => { const t = performance.now(); step(Math.min(.1, (t - last) / 1000)); last = t; draw(); if (++n % 30 === 0) say(); requestAnimationFrame(loop); }; loop(); }
}
// &atlas=ma01,ma08: zeigt die Haarfelder der Bilder, links die reine Farbe, rechts so ausgeschnitten wie in der Welt
async function atlas(ids: string[]) {
  document.body.style.overflow = 'auto';
  for (const id of ids) { const im = new Image(); im.src = '/models/leben/' + id + '.webp'; await im.decode();
    for (const cut of [0, 1]) { const c = document.createElement('canvas'); c.width = c.height = 256; c.style.cssText = 'position:relative;width:384px;height:384px;image-rendering:pixelated;margin:2px'; const x = c.getContext('2d')!; x.drawImage(im, 512, 256, 256, 256, 0, 0, 256, 256); const d = x.getImageData(0, 0, 256, 256), p = d.data;
      for (let i = 0; i < p.length; i += 4) { if (cut && p[i + 3] < 128) { p[i] = 255; p[i + 1] = 0; p[i + 2] = 255; } p[i + 3] = 255; } x.putImageData(d, 0, 0); document.body.append(c); } }
  W.__ready = true;
}
// &moebel=auto_klein,rad:2 zeigt Straßenmöbel aus der Nähe auf einem Bogen, je zwei Ansichten: von vorn und von hinten schräg. Nach dem Doppelpunkt das Los für Farbe und Abwandlung (0 bis 9)  &weit=<Meter bis zum Rand, sonst 3>  &style, &tier, &sky wie oben
async function schau(namen: string[]) {
  const tier = Math.max(0, Math.min(3, Math.round(num('tier', 3)))) as Tier, gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; photoTone(gl, .25); gl.setPixelRatio(1); gl.setSize(innerWidth, innerHeight); gl.autoClear = false; document.body.append(gl.domElement);
  const S = await loadSky(gl, (q.get('sky') ?? 'klar') as SkyKind, { tier, toward: new Vector3(-.8, 0, .6), ground: new Color(.2, .19, .17) }), scene = new Scene(), cam = new PerspectiveCamera(num('f', 45), 1, .1, 6000); scene.environment = S.environment; S.dome.scale.setScalar(5000); scene.add(S.dome);
  const sun = new DirectionalLight(S.sun.colour, S.sun.intensity); gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0005; sun.shadow.normalBias = .03; { const c = sun.shadow.camera; c.left = c.bottom = -8; c.right = c.top = 8; c.far = 200; c.updateProjectionMatrix(); } scene.add(sun, sun.target); const boden = new Mesh(new PlaneGeometry(4000, 4000), new MeshStandardMaterial({ color: '#6d6a64', roughness: .95 })); boden.rotation.x = -Math.PI / 2; boden.receiveShadow = true; scene.add(boden);
  const B = moebelbild({ tier, stil: num('style', 5) }), stuecke: number[] = []; namen.forEach((n, i) => { const [t, los] = n.split(':'); stuecke.push(MOEBEL.indexOf(t as Moebel), i * 60, 0, 0, 0, (Number(los ?? i % 10) + .5) / 10, 0, 0, 0); }); scene.add(B.group); await B.ready; B.kachel({ free: [] }, { stuecke: Float32Array.from(stuecke), kabel: new Float32Array(0) });
  const zahl = namen.length * 2, je = Math.max(2, Math.ceil(Math.sqrt(zahl * innerWidth / innerHeight / 1.6) / 2) * 2), reihen = Math.ceil(zahl / je), w = Math.floor(innerWidth / je), h = Math.floor(innerHeight / reihen); gl.setScissorTest(true); const fehlt: string[] = [];
  for (let k = 0; k < zahl; k++) { const i = k >> 1, m = MASS[namen[i].split(':')[0] as Moebel], x = i * 60, vorn = k % 2 ? -1 : 1, a = num('weit', 3) + Math.max(m.b, m.t) / 2 * .8; cam.aspect = w / h; cam.updateProjectionMatrix(); cam.position.set(x + a * .74, 1.6, a * .67 * vorn); cam.lookAt(x, .55, 0); cam.updateMatrixWorld(); sun.target.position.set(x, 0, 0); sun.position.copy(sun.target.position).addScaledVector(S.sun.dir, 100); S.dome.position.copy(cam.position); for (let t = 0; t < 8; t++) B.update(.25, cam, h); if (!B.stats().stuecke) fehlt.push(namen[i]);
    const y = innerHeight - h * (Math.floor(k / je) + 1); gl.setViewport(k % je * w, y, w - 2, h - 2); gl.setScissor(k % je * w, y, w - 2, h - 2); gl.clear(); gl.render(scene, cam); }
  info.textContent = namen.join('  ') + (fehlt.length ? '   FEHLT: ' + fehlt.join(' ') : ''); if (fehlt.length) W.__error = 'fehlt: ' + fehlt.join(' '); W.__ready = true;
}
(q.has('moebel') ? schau(q.get('moebel')!.split(',')) : q.has('atlas') ? atlas(q.get('atlas')!.split(',')) : main()).catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

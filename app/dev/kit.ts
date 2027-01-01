// Werkstatt für Bausätze: ein kleines Viertel mit Kanal, Gasse und Platz, gebaut nur über worldkit.ts, mit Himmel, Licht und Schatten der 3D-Welt. Nur zum Entwickeln
// Aufruf: /dev/kit.html?k=<Bausatz>&s=<Blick: kanal (10 m), nah (4 m), platz (30 m), gasse, ufer, oben, weit>&t=<Grafikstufe 0 bis 3>&t2=<danach im Lauf umschalten auf>&bx=&bz=<Standort des Läufers, sonst das Auge>&nur=1 (nur die rund 30 Häuser am Weg)&sch=0 (ohne Schatten)&p=1 (Figur als Maßstab, Platz mit &px=&pz=)
// Oben links und in window.__zahlen: Dreiecke gezeichnet und geschickt, Zeichenaufrufe samt Schattenbild, Dreiecke im Schattenbild, Zeit fürs Aufstellen
// Eigener Blick: &x=&y=&z= (Auge) und &tx=&ty=&tz= (Ziel), &f= (Bildwinkel)
// Andere Kulisse: &ort=dorf (freistehende Häuser an einer Straße), zeile (zwei Häuserzeilen), ecke (Kreuzung mit vier Eckhäusern), stadt (Innenstadt: acht Türme von 60 bis 220 m zwischen niedrigeren Häusern); Blicke dazu: s=dorf, dorf2, dorfnah, dorfoben (Dächer), zeile, stadt, stadt2, stadtfern, stadtoben
// Regeln nur für dieses Bild überschreiben: &r={"dach":{"form":"sattel"},"krone":1} (wird in die Regeln des Bausatzes gemischt, die Dateien bleiben unberührt)
import { BoxGeometry, CylinderGeometry, DirectionalLight, ExtrudeGeometry, FogExp2, HemisphereLight, Mesh, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, Shape, SRGBColorSpace, Vector3, WebGLRenderer, type InstancedMesh, type Object3D } from 'three';
import { look } from '../src/welt/worldlook';
import { sky as himmel, type SkyKind } from '../src/welt/worldsky';
import { photoTone } from '../src/welt/worldpost';
import { baueAlle, bodenRund, ladeKit, rauschen, STUFEN, stufeFuer, type Haus } from '../src/welt/worldkit';
import { schauseiten } from '../src/welt/worldkitbau';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __zahlen?: unknown };
/** Der Weg des Läufers: am Kanal entlang, durch die Gasse auf den Platz */
const WEG = [[-50, 5], [-8.5, 5], [-8.5, 19], [-11, 31]];
const abstand = (x: number, z: number) => { let d = 1e9; for (let i = 0; i + 1 < WEG.length; i++) { const [ax, az] = WEG[i], [bx, bz] = WEG[i + 1], ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))); d = Math.min(d, Math.hypot(x - ax - ex * t, z - az - ez * t)); } return d; };
/** Grundrisse wie aus der Karte: lange zusammengewachsene Blöcke, ein Block mit Innenhof, ein Winkel. [Umriss, Höhe, Innenhof, steht im Wasser] */
type Block = [number[], number, number[]?, boolean?];
const BLOCK: Block[] = [
  [[-62, -3.5, -20, -3.2, -10.2, -3.4, -10.2, -15.2, -25, -14.5, -62, -16], 14.5, undefined, true],
  [[-6.8, -3.4, 14, -3.2, 40, -3.5, 40, -15, 10, -16.5, -6.8, -15.6], 16, undefined, true],
  [[-52, 6.5, -10, 6.5, -10, 19, -52, 19], 13],
  [[-7, 6.5, 12, 6.9, 30, 6.5, 30, 18, -7, 18], 15.5],
  [[-52, 22, -30, 22, -30, 43, -52, 43], 12.5, [-45, 28, -37, 28, -37, 37, -45, 37]],
  [[8, 20.5, 30, 20.5, 30, 43, 19, 43, 19, 33, 8, 33], 16],
  [[-52, 46, 30, 46, 30, 58, -52, 58], 13.5],
];
const FERN: [number[], number][] = [[[-62, -22, 40, -22, 40, -34, -62, -34], 14], [[-52, 62, 30, 62, 30, 74, -52, 74], 15], [[-52, 100, 30, 100, 30, 112, -52, 112], 13], [[-52, 170, 30, 170, 30, 182, -52, 182], 14]];
const BLICK: Record<string, number[]> = { kanal: [-24, 1.7, 5.4, -15, 6.5, -3.4], nah: [3.9, 1.7, 29.6, 8, 3.1, 25.8], platz: [-22.5, 1.7, 33, 8, 6, 27], gasse: [-8.5, 1.7, 17.5, -8.3, 5, -3.4], ufer: [-48, 1.7, 5.2, 10, 6, -1], oben: [-58, 52, 82, -12, 4, 16], weit: [-11, 1.7, 44.5, -11, 7, 6] };

const R4 = (x: number, z: number, w: number, d: number, dreh = 0) => { const c = Math.cos(dreh), s = Math.sin(dreh); return [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].flatMap(([a, b]) => [x + a * c - b * s, z + a * s + b * c]); };
/** Weitere Kulissen: Weg, Häuser am Weg, Häuser in der Ferne, halbe Straßenbreite */
const ORTE: Record<string, { weg: number[][]; block: [number[], number, number[]?, boolean?][]; fern: [number[], number][]; strasse: number }> = {
  dorf: { strasse: 3.5, weg: [[-70, 0], [70, 0]], block: [[R4(-48, -10, 11, 8), 6.5], [R4(-32, -10.5, 9, 9), 9], [R4(-16, -11, 13, 10), 6.3], [R4(1, -10, 8, 8, .12), 9.2], [R4(16, -11, 12, 9), 12], [R4(34, -10.5, 14, 10), 6.6], [R4(-46, 10.5, 12, 9), 9], [R4(-29, 10, 9, 8), 6.2], [R4(-13, 11, 12, 10), 12.2], [R4(3, 10, 8, 7.5), 6.4], [R4(18, 11, 13, 9.5, -.1), 9.3], [R4(36, 10.5, 10, 9), 6.5]], fern: [[R4(-40, -40, 12, 9), 7], [R4(-10, -55, 10, 9), 9], [R4(25, -45, 13, 10), 6.5], [R4(-30, 45, 12, 9), 9], [R4(20, 60, 11, 9), 7], [R4(60, 110, 12, 9), 7]] },
  zeile: { strasse: 3.5, weg: [[-70, 0], [70, 0]], block: [[R4(-31, -9.5, 78, 11), 13], [R4(40, -9.5, 44, 11), 16], [R4(-36, 9.5, 60, 11), 14], [R4(28, 9.5, 56, 11), 12]], fern: [[R4(0, -40, 120, 11), 14], [R4(0, 40, 120, 11), 13], [R4(0, 100, 120, 11), 15]] },
  ecke: { strasse: 3.5, weg: [[-70, 0], [70, 0]], block: [[R4(-10.5, -10, 12, 12), 12], [R4(-32, -9.5, 30, 11), 11], [R4(11, -10.5, 13, 13), 13.5], [R4(33, -9.5, 30, 11), 12], [R4(-11, 10.5, 13, 13), 13], [R4(-33, 9.5, 30, 11), 12], [R4(10.5, 10, 12, 12), 11], [R4(32, 9.5, 30, 11), 13]], fern: [[R4(-24, -36, 38, 11), 13], [R4(24, -36, 38, 11), 12], [R4(-24, 36, 38, 11), 12], [R4(24, 36, 38, 11), 13]] },
  karte: { strasse: 3.5, weg: [[-70, 0], [70, 0]], block: [...([[-40, 8, 9], [-33, 6, 12], [-25, 10, 7], [-16.5, 7, 14], [-8.5, 9, 8.5], [-1, 6, 11.5], [6, 8, 8]] as const).map(([x, b, h]): Block => [R4(x, -9.5, b, 11), h]), ...([[-34, 8, 10], [-26.5, 7, 13], [-19, 8, 8]] as const).map(([x, b, h]): Block => [R4(x, 9.5, b, 11), h]), ...([[-4, 11, 6, 16], [16, 19, 14, 24], [42, 14, 9, 12]] as const).map(([x, z, r, n], i): Block => [Array.from({ length: n }, (_, k) => [x + r * Math.cos(k / n * 6.28319), z + r * Math.sin(k / n * 6.28319)]).flat(), 9 + i])], fern: [[R4(0, -40, 120, 11), 14], [R4(0, 60, 120, 11), 13]] },
  stadt: { strasse: 8, weg: [[-130, 0], [130, 0]], block: [[R4(-70, -24, 30, 30), 180], [R4(-25, -23, 34, 28), 95], [R4(20, -25, 30, 32), 220], [R4(68, -23, 28, 28), 60], [R4(-60, 24, 32, 30), 120], [R4(-15, 24, 28, 30), 150], [R4(30, 23, 36, 28), 75], [R4(75, 24, 26, 30), 200],
    [R4(-48, -18, 10, 18), 24], [R4(45, -18, 14, 18), 30], [R4(-38, 18, 10, 16), 20], [R4(53, 18, 12, 18), 28], [R4(-100, -19, 22, 20), 32], [R4(-98, 20, 26, 22), 26], [R4(104, -20, 26, 22), 34], [R4(108, 21, 24, 24), 22]],
    fern: [[R4(-60, -75, 60, 26), 38], [R4(20, -78, 70, 28), 55], [R4(-30, 76, 80, 26), 30], [R4(70, 78, 50, 30), 90], [R4(-140, -70, 40, 40), 70], [R4(150, 60, 44, 40), 110], [R4(0, -150, 120, 40), 45], [R4(0, 150, 140, 40), 60]] },
};
Object.assign(BLICK, { dorf: [-58, 1.7, 1.2, -20, 5, -7], dorf2: [-6, 1.7, -1.5, 14, 5, 9], dorfoben: [-44, 15, 3, -14, 5, -11], dorfnah: [-27, 3.2, 1.5, -16, 4.5, -8], zeile: [-22, 5, -3, 4, 8, 8], stadt: [-128, 1.7, 3, -10, 70, -12], stadt2: [-52, 1.7, -3, 16, 34, 6], stadtfern: [-430, 70, 400, 0, 85, 0], stadtoben: [-190, 300, 280, 0, 60, 0] });
/** Mischt b in a hinein (Regeln für ein Probebild) */
const mische = (a: Record<string, unknown>, b: Record<string, unknown>) => { for (const [k, v] of Object.entries(b)) { if (v && typeof v === 'object' && !Array.isArray(v) && a[k] && typeof a[k] === 'object' && !Array.isArray(a[k])) mische(a[k] as Record<string, unknown>, v as Record<string, unknown>); else a[k] = v; } };

/** &hang=.08: die Straße steigt nach rechts, die Häuser messen den Boden wie in der Welt */
const HANG = num('hang', 0), boden = (x: number, _z: number) => HANG * x, KANAL = !q.has('ort');

async function main() {
  const ortName = q.get('ort') ?? 'venedig', O = ORTE[ortName]; if (O) { WEG.length = 0; WEG.push(...O.weg); }
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; photoTone(gl); gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.append(gl.domElement);
  const tier = Math.max(0, Math.min(3, num('t', 3))) as Tier, art = (q.get('licht') ?? 'klar') as SkyKind, H = await himmel(gl, art, { tier, big: false, toward: new Vector3(-.58, 0, .5) }), SUN = H.sun.dir, L = await look(gl, SUN, tier > 0), scene = new Scene(), cam = new PerspectiveCamera(num('f', 62), 1, .2, 20000);
  /* Licht genau wie in World.tsx (HELL und daylight). &licht=klar|gold|bedeckt|hoch wählt das Wetter */ const HELL = ({ klar: 1.25, gold: 1.2, bedeckt: 1, hoch: 2.1 } as Record<string, number>)[art] ?? 1.2, schlicht = tier < 2;
  scene.fog = new FogExp2(H.fog, .00013); scene.environment = H.environment; scene.environmentIntensity = schlicht ? .22 : HELL;
  const sun = new DirectionalLight(H.sun.colour, H.sun.intensity); scene.add(new HemisphereLight(H.ambient.sky, H.ambient.ground, schlicht ? H.ambient.intensity * HELL * (tier > 0 ? .8 : 1) : 0), sun, sun.target);
  H.dome.scale.setScalar(15000); scene.add(H.dome);
  // Häuser: alles über den Bausatz
  const kit = await ladeKit(q.get('k') ?? 'venedig', tier, { aniso: Math.min(16, gl.capabilities.getMaxAnisotropy()) });
  if (q.get('r')) mische(kit.plan.R as unknown as Record<string, unknown>, JSON.parse(q.get('r')!));
  const naechst = (x: number, z: number): [number, number] => { let d = 1e9, r: [number, number] = [x, z]; for (let i = 0; i + 1 < WEG.length; i++) { const [ax, az] = WEG[i], [bx, bz] = WEG[i + 1], ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))), e = Math.hypot(x - ax - ex * t, z - az - ez * t); if (e < d) { d = e; r = [ax + ex * t, az + ez * t]; } } return r; };
  const haeuser: Haus[] = [...(O?.block ?? BLOCK), ...(q.get('nur') ? [] : O?.fern ?? FERN)].map(([ring, h, hof, wasser], i) => { let d = 1e9; for (let k = 0; k < ring.length; k += 2) d = Math.min(d, abstand(ring[k], ring[k + 1]), abstand((ring[k] + ring[(k + 2) % ring.length]) / 2, (ring[k + 1] + ring[(k + 3) % ring.length]) / 2)); return { ring, loecher: hof ? [hof] : undefined, y: 0, h, saat: 101 + i * 17, stufe: stufeFuer(d), vorn: O ? naechst(ring.reduce((s, v, k) => k % 2 ? s : s + v, 0) / (ring.length / 2), ring.reduce((s, v, k) => k % 2 ? s + v : s, 0) / (ring.length / 2)) : [-9, 20] as [number, number], tief: wasser ? 1.7 : 0, schau: O ? schauseiten(ring, (a, b) => Math.abs(b) < O.strasse || (ortName === 'ecke' && Math.abs(a) < 4)) : undefined, ...(HANG || KANAL ? { boden: bodenRund(hof ? [ring, hof] : [ring], (a, b, _x, nz) => KANAL && Math.abs(b + nz) < 3.5 ? NaN : boden(a, b)), y: boden(ring[0], ring[1]) } : {}) }; });
  // &k2=<Bausatz>&ab=<Meter>: Häuser unter dieser Höhe (Vorgabe 40) baut der zweite Bausatz, so wie die Welt Hochhäuser und Regionshäuser mischt
  const k2 = q.get('k2') ? await ladeKit(q.get('k2')!, tier, { aniso: Math.min(16, gl.capabilities.getMaxAnisotropy()) }) : null, abH = num('ab', 40);
  const t0 = performance.now(), gebaut = baueAlle(kit.plan, k2 ? haeuser.filter(h => h.h >= abH) : haeuser), g2 = k2 ? baueAlle(k2.plan, haeuser.filter(h => h.h < abH)) : null, dauer = performance.now() - t0, stadt = kit.stelle(gebaut.zellen); scene.add(stadt); if (k2 && g2) stadt.add(k2.stelle(g2.zellen));
  // Boden, Kanal, Brücke, Brunnen: nur Kulisse
  const pflaster = L.map.paved.clone(); pflaster.wrapS = pflaster.wrapT = RepeatWrapping; pflaster.repeat.set(120, 60); const stein = new MeshStandardMaterial({ map: pflaster, color: '#b7b3ab', roughness: .95 }), hell = new MeshStandardMaterial({ color: '#d2cdc0', roughness: .8 });
  const platte = (x0: number, z0: number, x1: number, z1: number) => { const m = new Mesh(new PlaneGeometry(x1 - x0, z1 - z0), stein); m.rotation.set(-Math.PI / 2, Math.atan(-HANG), 0); m.scale.x = Math.hypot(1, HANG); m.position.set((x0 + x1) / 2, boden((x0 + x1) / 2, 0), (z0 + z1) / 2); m.receiveShadow = true; scene.add(m); };
  platte(-300, 3.5, 300, 300); platte(-300, -300, 300, -3.5);
  if (O) { const m = new Mesh(new PlaneGeometry(600, 7), new MeshStandardMaterial({ color: '#34363a', roughness: .92 })); m.rotation.set(-Math.PI / 2, Math.atan(-HANG), 0); m.scale.x = Math.hypot(1, HANG); m.position.y = -.01; m.scale.y = O.strasse / 3.5; m.receiveShadow = true; scene.add(m); if (O.strasse > 3.5) { platte(-300, -O.strasse, 300, -3.5 + .001); platte(-300, 3.5 - .001, 300, O.strasse); } }
  const vorKulisse = scene.children.length;
  const welle = rauschen(); welle.repeat.set(30, 1.2); const wasser = new Mesh(new PlaneGeometry(600, 7), new MeshStandardMaterial({ color: '#2c4a41', roughness: .1, metalness: 0, bumpMap: welle, bumpScale: 1.2, envMapIntensity: 1.6 })); wasser.rotation.x = -Math.PI / 2; wasser.position.set(0, -.8, 0); wasser.receiveShadow = true; scene.add(wasser);
  const kai = new Mesh(new BoxGeometry(600, 1.9, .5), new MeshStandardMaterial({ color: '#5d5a4c', roughness: .9 })); kai.position.set(0, -1.1, 3.75); const kante = new Mesh(new BoxGeometry(600, .2, .45), hell); kante.position.set(0, -.08, 3.7); kante.receiveShadow = kante.castShadow = true; scene.add(kai, kante);
  const bogen = new Shape(); for (let i = 0; i <= 16; i++) { const z = -4.6 + 9.2 * i / 16; bogen[i ? 'lineTo' : 'moveTo'](z, 1.5 * Math.cos(z / 4.6 * Math.PI / 2) + .05); } for (let i = 16; i >= 0; i--) { const z = -3.3 + 6.6 * i / 16; bogen.lineTo(z, Math.max(-.9, 1.25 * Math.sqrt(Math.max(0, 1 - (z / 3.3) ** 2)) - .15)); }
  const fuge = L.map.paved.clone(); fuge.wrapS = fuge.wrapT = RepeatWrapping; fuge.repeat.set(.3, .3); const quader = new MeshStandardMaterial({ map: fuge, color: '#cfc8b8', roughness: .9 }); const bruecke = new Mesh(new ExtrudeGeometry(bogen, { depth: 3.4, bevelEnabled: false }), quader); bruecke.rotation.y = -Math.PI / 2; bruecke.position.set(-6.8, 0, 0); bruecke.castShadow = bruecke.receiveShadow = true; scene.add(bruecke);
  for (const x of [-10.2, -6.95]) { const g = new Shape(); for (let i = 0; i <= 16; i++) { const z = -4.6 + 9.2 * i / 16; g[i ? 'lineTo' : 'moveTo'](z, 1.5 * Math.cos(z / 4.6 * Math.PI / 2) + .95); } for (let i = 16; i >= 0; i--) { const z = -4.6 + 9.2 * i / 16; g.lineTo(z, 1.5 * Math.cos(z / 4.6 * Math.PI / 2)); } const m = new Mesh(new ExtrudeGeometry(g, { depth: .15, bevelEnabled: false }), quader); m.rotation.y = -Math.PI / 2; m.position.set(x + .15, 0, 0); m.castShadow = m.receiveShadow = true; scene.add(m); }
  const grau = new MeshStandardMaterial({ color: '#b9b2a2', roughness: .85, flatShading: true }); for (const [r0, r1, h, y] of [[2.1, 2.1, .16, .08], [1.6, 1.6, .16, .24], [.62, .56, .2, .42], [.74, .6, .62, .83], [.84, .8, .14, 1.21]]) { const m = new Mesh(new CylinderGeometry(r0, r1, h, 8), grau); m.position.set(-12, y, 33); m.rotation.y = Math.PI / 8; m.castShadow = m.receiveShadow = true; scene.add(m); } // Brunnen auf dem Platz
  const holz = new MeshStandardMaterial({ color: '#4a3a2a', roughness: .9 }); for (const [x, z, n] of [[-34, -2.5, .05], [-31.5, -2.4, -.04], [-17, -2.6, .03], [3, -2.5, -.05], [5.6, -2.3, .04], [22, -2.5, .02]]) { const m = new Mesh(new CylinderGeometry(.1, .13, 4.4, 8), holz); m.position.set(x, .9, z); m.rotation.z = n; m.castShadow = true; scene.add(m); } // Pfähle zum Festmachen der Boote
  if (O) for (const o of scene.children.slice(vorKulisse)) scene.remove(o);
  if (q.get('p')) { const man = new Mesh(new BoxGeometry(.5, 1.8, .3), new MeshStandardMaterial({ color: '#d0452f' })); man.position.set(num('px', -14), .9, num('pz', 4.6)); man.castShadow = true; scene.add(man); }
  if (q.get('sch') !== '0') { gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.2 * H.sun.soft; sun.shadow.intensity = H.sun.shade; const sc = sun.shadow.camera; const weit = ortName === 'stadt' ? 300 : 95; sc.left = sc.bottom = -weit; sc.right = sc.top = weit; sc.near = 1; sc.far = ortName === 'stadt' ? 1600 : 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.00006; sun.shadow.normalBias = .06;
    /* &karte=2048: Schattenbild wie in der Welt (World.tsx, versatz); &weich= Vielfaches der Weichheit, &nv= Vielfaches des Versatzes, &halb= halbe Breite in Metern */ const ka = num('karte', 0); if (ka) { const hb = num('halb', 110), punkt = 2 * hb / ka, nv = num('nv', 1); sun.shadow.mapSize.set(ka, ka); sc.left = sc.bottom = -hb; sc.right = sc.top = hb; sc.updateProjectionMatrix(); sun.shadow.normalBias = punkt * 1.4 * nv; sun.shadow.bias = -(.02 + punkt * .35 * nv) / (sc.far - sc.near); sun.shadow.radius *= num('weich', 1); } }
  if (O) sun.target.position.set(0, 0, 0); else sun.target.position.set(-11, 0, 22); sun.position.copy(sun.target.position).addScaledVector(SUN, ortName === 'stadt' ? 700 : 320);
  const b = BLICK[q.get('s') ?? q.get('ort') ?? 'kanal'] ?? BLICK.kanal; /* Der Blick am Kanal steht in der Kulisse 'zeile' mitten in einem Haus */ const kx = num('x', b[0]), kt = num('tx', b[3]); cam.position.set(kx, num('y', b[1]) + boden(kx, 0), num('z', b[2])); cam.lookAt(kt, num('ty', b[4]) + boden(kt, 0), num('tz', b[5]));
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  if (q.has('t2')) { await kit.set({ tier: Math.max(0, Math.min(3, num('t2', 0))) as Tier }); await k2?.set({ tier: kit.tier }); }
  kit.blick(num('bx', cam.position.x), num('bz', cam.position.z)); k2?.blick(num('bx', cam.position.x), num('bz', cam.position.z));   // wie in der Welt: Zellen fern vom Betrachter werden flach
  /** Was der Bausatz in diesem Bild kostet. aufrufe: sichtbare Netze. geschickt: Dreiecke, die an die Grafikkarte gehen. gezeichnet: was davon nach dem Umblenden je Fassadenabschnitt übrig bleibt */
  const zaehle = () => {
    const st = STUFEN[kit.tier], ex = num('bx', cam.position.x), ez = num('bz', cam.position.z); let aufrufe = 0, geschickt = 0, gezeichnet = 0, schatten = 0;
    stadt.traverse((o: Object3D) => {
      const m = o as Mesh; if (!m.isMesh || !m.visible || !m.geometry.index) return; const g = m.geometry, ix = g.index!.array, i0 = g.drawRange.start, n = Math.min(g.index!.count - i0, g.drawRange.count), inst = (m as InstancedMesh).isInstancedMesh ? (m as InstancedMesh).count : 1, ort = g.getAttribute('kitHaus'), fern = !!m.userData.kitFern;
      aufrufe++; geschickt += n / 3 * inst; if (m.castShadow && gl.shadowMap.enabled) { aufrufe++; schatten += n / 3 * inst; }
      if (!ort || kit.tier === 0) { gezeichnet += n / 3 * inst; return; }
      const nahe = (j: number) => Math.hypot(ort.getX(j) - ex, ort.getY(j) - ez) <= st.weit;
      if (inst > 1 || (m as InstancedMesh).isInstancedMesh) { for (let j = 0; j < inst; j++) if (nahe(j)) gezeichnet += n / 3; }
      else for (let t = i0; t < i0 + n; t += 3) { const j = ix[t], nah = nahe(j); if (fern ? !(ort.getZ(j) < st.nah && nah) : nah) gezeichnet++; }
    });
    return { aufrufe, geschickt: Math.round(geschickt), gezeichnet: Math.round(gezeichnet), schatten: Math.round(schatten) };
  };
  let n = 0; const loop = () => { gl.render(scene, cam); if (++n === 6) { const z = zaehle(), r = gl.info.render; W.__zahlen = { ...z, haeuser: haeuser.length, stufe: kit.tier, bildDreiecke: r.triangles, bildAufrufe: r.calls, bauzeit: Math.round(dauer) }; info.textContent = `${kit.name}, Stufe ${kit.tier}, ${haeuser.length} Blöcke: ${z.gezeichnet} Dreiecke gezeichnet (${z.geschickt} geschickt) in ${z.aufrufe} Aufrufen, Schattenbild ${z.schatten}; ganzes Bild ${r.triangles} / ${r.calls}; aufgestellt in ${Math.round(dauer)} ms`; W.__ready = true; } requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

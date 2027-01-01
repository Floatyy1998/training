// Werkstatt für den Bausatz Paris: ein Boulevard (28 m breit) mit Haussmann-Blöcken von 19 bis 23 m, dahinter eine Gasse mit Altbauten und ein Platz mit einem Ziegelblock. Nur zum Entwickeln
// Aufruf: /dev/kit-paris.html?s=<Blick: nah (4 m), zehn (10 m), hoch, breit, boulevard, ecke, platz, gasse, alt, brique, dach, oben>&t=<Grafikstufe 0 bis 3>&sch=0 (ohne Schatten)&p=1 (Figur als Maßstab)&pfad=<anderer Ordner der Bausatzdateien>
// Eigener Blick: &x=&y=&z= (Auge) und &tx=&ty=&tz= (Ziel), &f= (Bildwinkel). Regeln nur für dieses Bild: &r={"dach":{"neigung":20}} (gilt für alle drei Spielarten), &alle=<Bausatz> stellt alle Blöcke mit einer Spielart auf
import { BackSide, BoxGeometry, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderer } from 'three';
import { look } from '../src/welt/worldlook';
import { baueAlle, ladeKit, plan, stufeFuer, type Haus, type Kit } from '../src/welt/worldkit';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __zahlen?: unknown };
const R4 = (x0: number, z0: number, x1: number, z1: number) => [x0, z0, x1, z0, x1, z1, x0, z1];
/** [Umriss, Höhe, Bausatz, Punkt auf der Straße] */
const BLOCK: [number[], number, string, [number, number]][] = [
  // Boulevard, Nordseite (in der Sonne) und Südseite
  [R4(-96, -36, -40, -14), 22.4, 'paris', [-70, 0]], [R4(-34, -36, 30, -14), 21.6, 'paris', [0, 0]], [R4(36, -36, 96, -14), 22.8, 'paris', [60, 0]], [R4(102, -36, 170, -14), 21, 'paris', [130, 0]], [R4(176, -36, 250, -14), 22.4, 'paris', [200, 0]],
  [R4(-96, 14, -30, 34), 22, 'paris', [-60, 0]], [R4(-22, 14, 44, 34), 21.2, 'paris', [10, 0]], [R4(102, 14, 170, 34), 22.6, 'paris', [130, 0]], [R4(176, 14, 250, 34), 20.6, 'paris', [200, 0]],
  // zweite Reihe und Ferne
  [R4(-96, -74, -20, -44), 22, 'paris', [-60, -40]], [R4(-12, -74, 70, -44), 21, 'paris', [30, -40]], [R4(78, -74, 170, -44), 22.6, 'paris', [120, -40]], [R4(-96, -120, 10, -82), 21.4, 'paris', [-40, -78]], [R4(18, -120, 130, -82), 22.2, 'paris', [70, -78]],
  // Gasse mit Altbauten (läuft vom Boulevard nach Süden), Platz mit Ziegelblock
  [R4(-48, 38, -30, 96), 12.4, 'paris_alt', [-26, 60]], [R4(-22, 38, -4, 96), 13.6, 'paris_alt', [-26, 60]], [R4(0, 38, 44, 54), 11.2, 'paris_alt', [20, 36]], [R4(-80, 38, -52, 70), 14.4, 'paris_alt', [-66, 36]],
  [R4(60, 14, 84, 62), 19.4, 'paris_brique', [52, 40]], [R4(0, 62, 84, 84), 19.2, 'paris_brique', [40, 58]],
];
const BLICK: Record<string, number[]> = {
  nah: [-7, 1.7, -10, -3.2, 2.5, -14], zehn: [-16, 1.7, -4, -7, 5.5, -14], hoch: [-13, 1.7, -3, -6, 15, -14], breit: [-2, 1.7, 12.5, -2, 10.5, -14], boulevard: [-88, 1.7, -3, 10, 8, -6], ecke: [-37, 1.7, 2, -44, 9, -14],
  platz: [47, 1.7, 52, 60, 8, 34], gasse: [-26.5, 1.7, 90, -25.5, 5, 40], alt: [-29, 1.7, 62, -22, 5, 54], brique: [46, 1.7, 44, 60, 8, 36], dach: [-24, 27, 4, 6, 21, -18], oben: [-70, 52, 70, -5, 10, -5],
};

async function main() {
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.append(gl.domElement);
  const tier = Math.max(0, Math.min(3, num('t', 3))) as Tier, SUN = new Vector3(-.42, .8, .46).normalize(), L = await look(gl, SUN, tier > 0), scene = new Scene(), cam = new PerspectiveCamera(num('f', 62), 1, .2, 20000);
  scene.fog = new FogExp2(L.haze, .00013); scene.environment = L.env; scene.environmentIntensity = .62;
  const sun = new DirectionalLight('#fff1dc', 3.5); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', .28), sun, sun.target);
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(15000); sky.rotation.y = L.skyTurn; scene.add(sky);
  const b = BLICK[q.get('s') ?? 'zehn'] ?? BLICK.zehn; cam.position.set(num('x', b[0]), num('y', b[1]), num('z', b[2])); cam.lookAt(num('tx', b[3]), num('ty', b[4]), num('tz', b[5]));
  const bx = num('bx', cam.position.x), bz = num('bz', cam.position.z), alle = q.get('alle');
  const strecke = (ax: number, az: number, cx: number, cz: number) => { const dx = cx - ax, dz = cz - az, t = Math.max(0, Math.min(1, ((bx - ax) * dx + (bz - az) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(ax + dx * t - bx, az + dz * t - bz); };
  const kits: Kit[] = [], pfad = q.get('pfad') ?? undefined, t0 = performance.now(), zahl: Record<string, number> = {}; let teile = 0;
  for (const name of ['paris', 'paris_alt', 'paris_brique']) {
    const hier = BLOCK.map((e, i) => ({ e, i })).filter(({ e }) => (alle ?? e[2]) === name); if (!hier.length) continue;
    const kit = await ladeKit(name, tier, { aniso: Math.min(16, gl.capabilities.getMaxAnisotropy()), ...(pfad ? { pfad } : {}) }); kits.push(kit);
    if (q.has('r')) { const r = JSON.parse(q.get('r')!); for (const k in r) { const ziel = (kit.info.regeln as unknown as Record<string, unknown>); ziel[k] = r[k] && typeof r[k] === 'object' && !Array.isArray(r[k]) ? { ...(ziel[k] as object), ...r[k] } : r[k]; } Object.assign(kit.plan, plan(kit.info)); }
    const haeuser: Haus[] = hier.map(({ e: [ring, h, , vorn], i }) => { let d = 1e9; for (let k = 0; k < ring.length; k += 2) d = Math.min(d, strecke(ring[k], ring[k + 1], ring[(k + 2) % ring.length], ring[(k + 3) % ring.length])); return { ring, y: 0, h, saat: 311 + i * 23, stufe: stufeFuer(d), vorn }; }).sort((x, y) => x.stufe - y.stufe);
    const gebaut = baueAlle(kit.plan, haeuser); scene.add(kit.stelle(gebaut.zellen)); let n = 0; for (const z of gebaut.zellen) for (const t of z.teile) n += t.lage.length / 16 * kit.info.teile[t.i].dreiecke; zahl[name] = Math.round(n); teile += n;
    kit.blick(bx, bz);
  }
  const dauer = performance.now() - t0;
  const pflaster = L.map.paved.clone(); pflaster.wrapS = pflaster.wrapT = RepeatWrapping; pflaster.repeat.set(160, 160); const stein = new MeshStandardMaterial({ map: pflaster, color: '#a3a19b', roughness: .95 });
  const boden = new Mesh(new PlaneGeometry(800, 800), stein); boden.rotation.x = -Math.PI / 2; boden.receiveShadow = true; scene.add(boden);
  const bahn = new Mesh(new PlaneGeometry(700, 15), new MeshStandardMaterial({ color: '#3d3e41', roughness: .9 })); bahn.rotation.x = -Math.PI / 2; bahn.position.set(60, .02, 0); bahn.receiveShadow = true; scene.add(bahn);
  if (q.get('p')) { const man = new Mesh(new BoxGeometry(.5, 1.75, .3), new MeshStandardMaterial({ color: '#d0452f' })); man.position.set(num('px', -5), .875, num('pz', -12.6)); man.castShadow = true; scene.add(man); }
  if (q.get('sch') !== '0') { gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0004; sun.shadow.normalBias = .05; }
  sun.target.position.set(bx + 20, 0, bz); sun.position.copy(sun.target.position).addScaledVector(SUN, 320);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  let n = 0; const loop = () => { gl.render(scene, cam); if (++n === 6) { const r = gl.info.render; W.__zahlen = { stufe: tier, bildDreiecke: r.triangles, bildAufrufe: r.calls, teileDreiecke: Math.round(teile), jeBausatz: zahl, bauzeit: Math.round(dauer) }; info.textContent = `paris, Stufe ${tier}: ganzes Bild ${r.triangles} Dreiecke in ${r.calls} Aufrufen; Teile aufgestellt ${Math.round(teile)} Dreiecke (${Object.entries(zahl).map(([k, v]) => k + ' ' + v).join(', ')}); geladen und aufgestellt in ${Math.round(dauer)} ms`; W.__ready = true; } requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

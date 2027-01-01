// Werkstatt für den Bausatz Machiya: eine Gasse wie in Gion mit niedrigen Häuserzeilen (5 bis 7 m), einzelnen Häusern, einem Kura hinter einer Tempelmauer. Nur zum Entwickeln
// Aufruf: /dev/kit-machiya.html?s=<Blick: nah (4 m), kanal (10 m), platz (30 m, die Gasse entlang), gegen, kura, mauer, ecke, oben, weit>&t=<Grafikstufe 0 bis 3>&sch=0 (ohne Schatten)&p=1 (Figur als Maßstab)&pfad=<anderer Ordner der Bausatzdateien>
// Eigener Blick: &x=&y=&z= (Auge) und &tx=&ty=&tz= (Ziel), &f= (Bildwinkel). Regeln nur für dieses Bild: &r={"dach":{"form":"sattel"}}
import { BackSide, BoxGeometry, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderer } from 'three';
import { look } from '../src/welt/worldlook';
import { baueAlle, ladeKit, plan, stufeFuer, type Haus, type Kit } from '../src/welt/worldkit';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __zahlen?: unknown };
const R4 = (x0: number, z0: number, x1: number, z1: number) => [x0, z0, x1, z0, x1, z1, x0, z1];
/** [Umriss, Höhe, Bausatz] */
const BLOCK: [number[], number, string?][] = [
  [R4(-46, -14.5, 20, -2.4), 5.2], [R4(23, -15, 29, -2.4), 5], [R4(29.3, -15, 35, -2.4), 7], [R4(35.3, -15, 42, -2.4), 5.4],
  [R4(-46, 2.4, -40.5, 15), 5], [R4(-40.2, 2.4, -33.5, 15), 5.6], [R4(-33.2, 2.4, -27, 15), 7], [R4(-26.7, 2.4, -20, 15), 5], [R4(-16.5, 2.4, 6, 13), 5.4],
  [R4(10, 5.2, 16.5, 13), 6.4, 'machiya_kura'], [R4(7.5, 2.4, 46, 3.0), 2.3, 'machiya_mauer'], [R4(45.4, 3.0, 46, 22), 2.3, 'machiya_mauer'], [R4(24, 8, 38, 19), 5.6],
  [R4(-46, -42, 20, -30), 5.4], [R4(-46, 30, 6, 42), 5], [R4(-46, 60, 30, 72), 5.6], [R4(-46, 100, 30, 112), 5.2], [R4(-46, 170, 30, 182), 5.4],
];
const BLICK: Record<string, number[]> = { nah: [-8, 1.7, 1.6, -5.4, 2.0, -2.4], kanal: [-30, 1.7, 1.6, -21, 2.8, -2.4], platz: [-44, 1.7, .4, -10, 2.8, -.7], gegen: [-37, 1.7, -1.5, -30, 2.6, 2.4], kura: [3, 1.7, -1.2, 14, 3.2, 6], mauer: [19, 1.7, -1.3, 34, 1.7, 2.6], ecke: [22.5, 1.7, 1.8, 18, 3, -4], oben: [-40, 30, 38, -5, 2, 0], weit: [44, 1.7, 0, 0, 3, -.5] };

async function main() {
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.append(gl.domElement);
  const tier = Math.max(0, Math.min(3, num('t', 3))) as Tier, SUN = new Vector3(-.42, .8, .46).normalize(), L = await look(gl, SUN, tier > 0), scene = new Scene(), cam = new PerspectiveCamera(num('f', 62), 1, .2, 20000);
  scene.fog = new FogExp2(L.haze, .00013); scene.environment = L.env; scene.environmentIntensity = .62;
  const sun = new DirectionalLight('#fff1dc', 3.5); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', .28), sun, sun.target);
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(15000); sky.rotation.y = L.skyTurn; scene.add(sky);
  const b = BLICK[q.get('s') ?? 'kanal'] ?? BLICK.kanal; cam.position.set(num('x', b[0]), num('y', b[1]), num('z', b[2])); cam.lookAt(num('tx', b[3]), num('ty', b[4]), num('tz', b[5]));
  const kits: Kit[] = [], pfad = q.get('pfad') ?? undefined, t0 = performance.now(); let teile = 0;
  for (const name of ['machiya', 'machiya_kura', 'machiya_mauer']) {
    const kit = await ladeKit(name, tier, { aniso: Math.min(16, gl.capabilities.getMaxAnisotropy()), ...(pfad ? { pfad } : {}) }); kits.push(kit);
    if (q.has('r')) { Object.assign(kit.info.regeln, JSON.parse(q.get('r')!)); Object.assign(kit.plan, plan(kit.info)); }
    const haeuser: Haus[] = BLOCK.map((e, i) => ({ e, i })).filter(({ e }) => (e[2] ?? 'machiya') === name).map(({ e: [ring, h], i }) => { let d = 1e9; for (let k = 0; k < ring.length; k += 2) d = Math.min(d, Math.abs(ring[k + 1]), Math.abs((ring[k + 1] + ring[(k + 3) % ring.length]) / 2)); const mx = (ring[0] + ring[2]) / 2; return { ring, y: 0, h, saat: 211 + i * 19, stufe: stufeFuer(d), vorn: [mx, 0] as [number, number] }; });
    const gebaut = baueAlle(kit.plan, haeuser); scene.add(kit.stelle(gebaut.zellen)); for (const z of gebaut.zellen) for (const t of z.teile) teile += t.lage.length / 16 * kit.info.teile[t.i].dreiecke;
    kit.blick(num('bx', cam.position.x), num('bz', cam.position.z));
  }
  const dauer = performance.now() - t0;
  const pflaster = L.map.paved.clone(); pflaster.wrapS = pflaster.wrapT = RepeatWrapping; pflaster.repeat.set(120, 120); const stein = new MeshStandardMaterial({ map: pflaster, color: '#a9a59c', roughness: .95 });
  const boden = new Mesh(new PlaneGeometry(600, 600), stein); boden.rotation.x = -Math.PI / 2; boden.receiveShadow = true; scene.add(boden);
  if (q.get('p')) { const man = new Mesh(new BoxGeometry(.5, 1.75, .3), new MeshStandardMaterial({ color: '#d0452f' })); man.position.set(num('px', -18), .875, num('pz', -.6)); man.castShadow = true; scene.add(man); }
  if (q.get('sch') !== '0') { gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const sc = sun.shadow.camera; sc.left = sc.bottom = -80; sc.right = sc.top = 80; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0004; sun.shadow.normalBias = .05; }
  sun.target.position.set(-5, 0, 0); sun.position.copy(sun.target.position).addScaledVector(SUN, 320);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  let n = 0; const loop = () => { gl.render(scene, cam); if (++n === 6) { const r = gl.info.render; W.__zahlen = { stufe: tier, bildDreiecke: r.triangles, bildAufrufe: r.calls, teileDreiecke: Math.round(teile), bauzeit: Math.round(dauer) }; info.textContent = `machiya, Stufe ${tier}: ganzes Bild ${r.triangles} Dreiecke in ${r.calls} Aufrufen; Teile aufgestellt ${Math.round(teile)} Dreiecke; geladen und aufgestellt in ${Math.round(dauer)} ms`; W.__ready = true; } requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

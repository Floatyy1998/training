// Werkstatt für den Bausatz Gewerbe: ein Gewerbegebiet mit 48 m breitem Hof. Nordseite (in der Sonne): Logistikhalle 110 m, Markt, alte Fabrik, Hof mit Scheunen. Südseite (im Schatten): Werkhalle, Fachmarktzeile, zweite Fabrik, hohe Halle. Nur zum Entwickeln
// Aufruf: /dev/kit-gewerbe.html?s=<Blick: nah (4 m), zehn (10 m), vierzig, oben, dach; mnah, mzehn, mvierzig (Markt); anah, azehn, avierzig (alte Fabrik); hnah, hzehn, hvierzig (Hof); zeile, werk, hoch (Südseite)>&t=<Grafikstufe 0 bis 3>&sch=0 (ohne Schatten)&p=1 (Figur als Maßstab)&pfad=<anderer Ordner der Bausatzdateien>
// Eigener Blick: &x=&y=&z= (Auge) und &tx=&ty=&tz= (Ziel), &f= (Bildwinkel). Regeln nur für dieses Bild: &r={"dach":{"neigung":20}} (gilt für alle Spielarten), &alle=<Bausatz> stellt alle Gebäude mit einer Spielart auf, &saat=<Zahl> würfelt neu
import { BackSide, BoxGeometry, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderer } from 'three';
import { look } from '../src/welt/worldlook';
import { baueAlle, ladeKit, plan, stufeFuer, type Haus, type Kit } from '../src/welt/worldkit';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __zahlen?: unknown };
const R4 = (x0: number, z0: number, x1: number, z1: number) => [x0, z0, x1, z0, x1, z1, x0, z1];
/** [Umriss, Höhe, Bausatz, Punkt auf der Straße] */
const BLOCK: [number[], number, string, [number, number]][] = [
  // Nordseite, Schauseiten nach Süden in der Sonne
  [R4(-170, -74, -60, -14), 9.2, 'gewerbe', [-115, 0]], [R4(-48, -52, 12, -14), 6.2, 'gewerbe_markt', [-18, 0]], [R4(24, -62, 104, -14), 10.4, 'gewerbe_alt', [64, 0]],
  [R4(120, -36, 164, -14), 5.8, 'gewerbe_hof', [142, 0]], [R4(172, -60, 192, -14), 4.6, 'gewerbe_hof', [182, 0]], [R4(124, -74, 160, -48), 7, 'gewerbe_hof', [142, -40]],
  // Südseite
  [R4(-170, 34, -110, 70), 7.4, 'gewerbe', [-140, 20]], [R4(-100, 34, 20, 60), 6, 'gewerbe_markt', [-40, 20]], [R4(30, 34, 80, 64), 12.6, 'gewerbe_alt', [55, 20]], [R4(90, 34, 180, 90), 11.5, 'gewerbe', [135, 20]],
  // zweite Reihe: Winkelbau und eine sehr lange Halle
  [[-170, -130, -110, -130, -110, -84, -140, -84, -140, -100, -170, -100], 6.4, 'gewerbe', [-125, -80]], [R4(-100, -130, 50, -84), 12, 'gewerbe', [-25, -78]],
];
const BLICK: Record<string, number[]> = {
  nah: [-112, 1.7, -10, -108, 2.4, -14], zehn: [-120, 1.7, -4, -109, 4, -14], vierzig: [-115, 1.7, 26, -115, 4.5, -14], oben: [-70, 95, 120, -10, 0, -20], dach: [-100, 24, 14, -115, 8, -44],
  mnah: [-20, 1.7, -10, -16, 2.4, -14], mzehn: [-28, 1.7, -4, -17, 3.5, -14], mvierzig: [-18, 1.7, 26, -18, 3.5, -14],
  anah: [62, 1.7, -10, 66, 2.8, -14], azehn: [54, 1.7, -4, 65, 5, -14], avierzig: [64, 1.7, 26, 64, 6, -14],
  hnah: [140, 1.7, -10, 144, 2.4, -14], hzehn: [132, 1.7, -4, 143, 3.5, -14], hvierzig: [152, 1.7, 26, 150, 3.5, -20],
  zeile: [-70, 1.7, 14, -40, 3.5, 34], werk: [-128, 1.7, 22, -140, 3.5, 34], hoch: [120, 1.7, 14, 135, 5, 34],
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
  for (const name of ['gewerbe', 'gewerbe_markt', 'gewerbe_alt', 'gewerbe_hof']) {
    const hier = BLOCK.map((e, i) => ({ e, i })).filter(({ e }) => (alle ?? e[2]) === name); if (!hier.length) continue;
    const kit = await ladeKit(name, tier, { aniso: Math.min(16, gl.capabilities.getMaxAnisotropy()), ...(pfad ? { pfad } : {}) }); kits.push(kit);
    if (q.has('r')) { const r = JSON.parse(q.get('r')!); for (const k in r) { const ziel = (kit.info.regeln as unknown as Record<string, unknown>); ziel[k] = r[k] && typeof r[k] === 'object' && !Array.isArray(r[k]) ? { ...(ziel[k] as object), ...r[k] } : r[k]; } Object.assign(kit.plan, plan(kit.info)); }
    const haeuser: Haus[] = hier.map(({ e: [ring, h, , vorn], i }) => { let d = 1e9; for (let k = 0; k < ring.length; k += 2) d = Math.min(d, strecke(ring[k], ring[k + 1], ring[(k + 2) % ring.length], ring[(k + 3) % ring.length])); return { ring, y: 0, h, saat: num('saat', 311) + i * 23, stufe: stufeFuer(d), vorn }; }).sort((x, y) => x.stufe - y.stufe);
    const gebaut = baueAlle(kit.plan, haeuser); scene.add(kit.stelle(gebaut.zellen)); let n = 0; for (const z of gebaut.zellen) for (const t of z.teile) n += t.lage.length / 16 * kit.info.teile[t.i].dreiecke; zahl[name] = Math.round(n); teile += n;
    kit.blick(bx, bz);
  }
  const dauer = performance.now() - t0;
  const pflaster = L.map.paved.clone(); pflaster.wrapS = pflaster.wrapT = RepeatWrapping; pflaster.repeat.set(160, 160); const stein = new MeshStandardMaterial({ map: pflaster, color: '#a3a19b', roughness: .95 });
  const boden = new Mesh(new PlaneGeometry(800, 800), stein); boden.rotation.x = -Math.PI / 2; boden.receiveShadow = true; scene.add(boden);
  const bahn = new Mesh(new PlaneGeometry(700, 9), new MeshStandardMaterial({ color: '#3d3e41', roughness: .9 })); bahn.rotation.x = -Math.PI / 2; bahn.position.set(0, .02, 10); bahn.receiveShadow = true; scene.add(bahn);
  if (q.get('p')) { const man = new Mesh(new BoxGeometry(.5, 1.75, .3), new MeshStandardMaterial({ color: '#d0452f' })); man.position.set(num('px', -110), .875, num('pz', -12.6)); man.castShadow = true; scene.add(man); }
  if (q.get('sch') !== '0') { gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0004; sun.shadow.normalBias = .05; }
  sun.target.position.set(bx + 20, 0, bz); sun.position.copy(sun.target.position).addScaledVector(SUN, 320);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  let n = 0; const loop = () => { gl.render(scene, cam); if (++n === 6) { const r = gl.info.render; W.__zahlen = { stufe: tier, bildDreiecke: r.triangles, bildAufrufe: r.calls, teileDreiecke: Math.round(teile), jeBausatz: zahl, bauzeit: Math.round(dauer) }; info.textContent = `gewerbe, Stufe ${tier}: ganzes Bild ${r.triangles} Dreiecke in ${r.calls} Aufrufen; Teile aufgestellt ${Math.round(teile)} Dreiecke (${Object.entries(zahl).map(([k, v]) => k + ' ' + v).join(', ')}); geladen und aufgestellt in ${Math.round(dauer)} ms`; W.__ready = true; } requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

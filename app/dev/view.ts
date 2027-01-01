// Werkstatt: zeigt Bauwerke mit denselben Materialien, demselben Himmel und Licht wie die 3D-Welt. Nur zum Entwickeln, gehört nicht zur fertigen Seite
// Aufruf: /dev/?m=<Datei in dev ohne .ts>&n=<Name der Szene>&a=<Blickrichtung in Grad>&e=<Höhenwinkel>&d=<Abstand in m>&h=<Blickhöhe in m>&g=<Boden: paved, grass, sand, none>&p=1 (Mensch als Maßstab)
import { BackSide, BoxGeometry, BufferAttribute, BufferGeometry, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderer, type Material } from 'three';
import { look } from '../src/welt/worldlook';
import { partMaterials } from '../src/welt/worldmats';
import { kit, type Flat, type Kit } from '../src/welt/worldmesh';

type Made = void | { /** Halbe Größe in Metern, für den Abstand der Kamera */ r?: number; /** Höhe, auf die die Kamera schaut */ h?: number };
const mods = import.meta.glob<{ scenes: Record<string, (k: Kit) => Made> }>('./*.ts'), q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __tris?: number };
async function main() {
  const file = './' + (q.get('m') ?? 'probe') + '.ts', load = mods[file]; if (!load) throw new Error('Keine Datei ' + file + '. Vorhanden: ' + Object.keys(mods).join(', '));
  const { scenes } = await load(), name = q.get('n') ?? Object.keys(scenes)[0], make = scenes[name]; if (!make) throw new Error('Keine Szene ' + name + '. Vorhanden: ' + Object.keys(scenes).join(', '));
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.append(gl.domElement);
  const SUN = new Vector3(-.58, .62, .5).normalize(), L = await look(gl, SUN, true), PM = partMaterials(L, true), scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .3, 20000);
  scene.fog = new FogExp2(L.haze, .00013); scene.environment = L.env; scene.environmentIntensity = .62;
  const sun = new DirectionalLight('#fff1dc', 3.5); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', .28), sun, sun.target);
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(15000); sky.rotation.y = L.skyTurn; scene.add(sky);
  const k = kit(), made = make(k) || {}, mats: [keyof Kit, Material][] = [['plaster', PM.plaster], ['trim', PM.trim], ['glass', PM.glass], ['concrete', PM.concrete], ['brick', PM.brick], ['stone', PM.stone], ['roof', PM.roof], ['metal', PM.metal]];
  let lo = new Vector3(Infinity, Infinity, Infinity), hi = new Vector3(-Infinity, -Infinity, -Infinity), tris = 0;
  for (const [key, mat] of mats) { const f: Flat = k[key].flat(); if (!f.idx.length) continue; const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.norm, 3)); g.setAttribute('uv', new BufferAttribute(f.uv, 2)); g.setAttribute('color', new BufferAttribute(f.col, 3)); g.setIndex(new BufferAttribute(f.idx, 1)); g.computeBoundingBox(); lo.min(g.boundingBox!.min); hi.max(g.boundingBox!.max); tris += f.idx.length / 3; const m = new Mesh(g, mat); m.castShadow = m.receiveShadow = true; scene.add(m); }
  if (!tris) throw new Error('Die Szene hat nichts gebaut');
  const size = hi.clone().sub(lo), r = made.r ?? Math.max(size.x, size.z, size.y) / 2, mid = hi.clone().add(lo).multiplyScalar(.5), lookY = num('h', made.h ?? Math.max(1.6, size.y * .42));
  const ground = q.get('g') ?? 'paved'; if (ground !== 'none') { const t = (ground === 'grass' ? L.map.grass : ground === 'sand' ? L.map.sand : L.map.paved).clone(); t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(600, 600); const gm = new Mesh(new PlaneGeometry(3000, 3000), new MeshStandardMaterial({ map: t, color: ground === 'grass' ? '#c9e08f' : ground === 'sand' ? '#ffe9bf' : '#d9d6cf', roughness: 1 })); gm.rotation.x = -Math.PI / 2; gm.position.set(mid.x, -.02, mid.z); gm.receiveShadow = true; scene.add(gm); }
  if (q.get('p')) { const man = new Mesh(new BoxGeometry(.5, 1.8, .3), new MeshStandardMaterial({ color: '#d0452f' })); man.position.set(mid.x + Math.min(r * .5, 6), .9, mid.z + Math.min(r * .5, 6)); man.castShadow = true; scene.add(man); }
  gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const reach = Math.max(30, r * 1.8), sc = sun.shadow.camera; sc.left = sc.bottom = -reach; sc.right = sc.top = reach; sc.near = 1; sc.far = reach * 8; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5;
  sun.target.position.set(mid.x, 0, mid.z); sun.position.copy(sun.target.position).addScaledVector(SUN, reach * 4);
  const az = num('a', 35) * Math.PI / 180, el = num('e', 12) * Math.PI / 180, dist = num('d', r * 3.1 + 8);
  cam.position.set(mid.x + Math.sin(az) * Math.cos(el) * dist, lookY + Math.sin(el) * dist, mid.z + Math.cos(az) * Math.cos(el) * dist); cam.lookAt(mid.x, lookY, mid.z);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  info.textContent = `${q.get('m') ?? 'probe'} / ${name}: ${Math.round(tris)} Dreiecke, ${size.x.toFixed(1)} x ${size.y.toFixed(1)} x ${size.z.toFixed(1)} m`; W.__tris = tris;
  let n = 0; const loop = () => { gl.render(scene, cam); if (++n === 4) W.__ready = true; requestAnimationFrame(loop); }; loop();
}
main().catch(e => { W.__error = String(e?.message ?? e); info.textContent = 'Fehler: ' + W.__error; console.error(e); });

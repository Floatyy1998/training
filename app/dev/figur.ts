// Werkstatt für die Menschenfiguren: alle Menschen nebeneinander als Läufer oder Radfahrer, unter Himmel und Sonne der 3D-Welt. Nur zum Entwickeln, gehört nicht zur fertigen Seite
// Aufruf: /dev/figur.html?sport=run|bike &ids=m01,f03 (ohne Angabe alle, &von=0&bis=8 wählt einen Ausschnitt) &tier=0..3 &v=<Tempo m/s> &t=<Sekunden Bewegung> &crank=<Kurbelwinkel in Grad>
//   &dreh=<Grad, jede Figur um die Hochachse> &zoom=ganz|halb|gesicht|haende|fuesse &n=<welche Figur für die Nahaufnahme> &um=<Grad, Kamera um das Ziel> &hoch=<m> &fern=1 (Kamera 75 m weg: vereinfachtes Netz) &geist=1
//   Aussehen: &look=<Text aus dem Profil> oder einzeln &muster=0..3 &ton=0..4|reihe &lang=1 &brille=0 &traeger=1 &hose=1 (lange Laufhose) &kappe=1 &farben=trikot,hose,schuhe,kopf,absetz (ohne #) &looks=<Text,Text,...> (eine Figur je Text) &reihen=<so viele nebeneinander, die übrigen dahinter> &tiefe=<Abstand der Reihen in m> &grenze=<m: ab hier das vereinfachte Netz, statt des Werts der Stufe>  &px,py,pz,tx,ty,tz &f=<Brennweite in Grad>
import { BackSide, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshBasicMaterial, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderer } from 'three';
import { figure, type Figure } from '../src/welt/avatar';
import { FAR } from '../src/welt/human';
import { decode, defaultLook, PEOPLE, type Look } from '../src/lib/look';
import { look as worldLook } from '../src/welt/worldlook';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __stats?: Record<string, unknown>; __figs?: Figure[] };
const COLORS = ['#2f5fa8', '#c8372d', '#f0c038', '#8a4fc0', '#e8742c', '#7fb6e6', '#d94f8a', '#f4f6f9', '#1d2b4a', '#cbb27f', '#8fa9bd', '#c98474', '#6b4a35', '#8a93a3', '#14161b', '#c3cad6'];
const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));

async function main() {
  const sport = q.get('sport') === 'bike' ? 'bike' : 'run', tier = (q.has('tier') ? Math.max(0, Math.min(3, Math.round(num('tier', 3)))) : 3) as Tier, ghost = q.get('geist') === '1', far = q.get('fern') === '1';
  const looks = q.get('looks')?.split(',') ?? null, all = (looks ? looks.map(l => decode(l, '#c3cad6').person) : q.get('ids')?.split(',') ?? PEOPLE.map(p => p.id)).slice(num('von', 0), num('bis', 99)), proReihe = num('reihen', all.length), gap = num('gap', sport === 'bike' ? 1 : .92), turn = num('dreh', 0) * Math.PI / 180;
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; gl.toneMappingExposure = 1; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.append(gl.domElement);
  const SUN = new Vector3(-.58, .62, .5).normalize(), L = await worldLook(gl, SUN, true), scene = new Scene(), cam = new PerspectiveCamera(num('f', far ? 2.6 : 30), 1, .05, 20000);
  scene.fog = new FogExp2(L.haze, .00013); scene.environment = L.env; scene.environmentIntensity = .62;
  const sun = new DirectionalLight('#fff1dc', 3.5); scene.add(new HemisphereLight('#dbe8f8', '#7c7a62', .28), sun, sun.target);
  const sky = new Mesh(new SphereGeometry(1, 40, 20), new MeshBasicMaterial({ map: L.sky, side: BackSide, fog: false, depthWrite: false })); sky.scale.setScalar(9000); sky.rotation.y = L.skyTurn; sky.frustumCulled = false; scene.add(sky);
  const road = L.map.asphalt?.clone() ?? null; if (road) { road.wrapS = road.wrapT = RepeatWrapping; road.repeat.set(40, 40); }
  const ground = new Mesh(new PlaneGeometry(240, 240), new MeshStandardMaterial({ map: road, color: road ? '#ffffff' : '#6d7076', roughness: .95 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  if (q.has('grenze')) for (const f of FAR as { out: number; back: number }[]) { f.out = num('grenze', 62); f.back = f.out * .9; }
  const figs: Figure[] = [], width = (Math.min(proReihe, all.length) - 1) * gap;
  all.forEach((id, i) => {
    const color = COLORS[i % COLORS.length], base: Look = q.has('look') ? decode(q.get('look'), color) : { ...defaultLook(color), person: id as Look['person'] }, cols = q.get('farben')?.split(',').map(c => '#' + c);
    const L2: Look = { ...base, person: q.has('look') && !q.has('ids') ? base.person : id as Look['person'], tone: q.get('ton') === 'reihe' ? i % 5 : num('ton', base.tone), pattern: num('muster', q.has('look') ? base.pattern : i % 4), long: q.has('lang') ? q.get('lang') === '1' : base.long, glasses: q.has('brille') ? q.get('brille') === '1' : base.glasses,
      singlet: q.has('traeger') ? q.get('traeger') === '1' : base.singlet, tights: q.has('hose') ? q.get('hose') === '1' : base.tights, cap: q.has('kappe') ? q.get('kappe') === '1' : base.cap, ...(cols ? { jersey: cols[0] ?? base.jersey, shorts: cols[1] ?? base.shorts, shoes: cols[2] ?? base.shoes, head: cols[3] ?? base.head, accent: cols[4] ?? base.accent } : {}) };
    const f = figure(sport, color, ghost, looks ? looks[i] : L2, tier); f.root.position.set(i % proReihe * gap - width / 2, 0, -Math.floor(i / proReihe) * num('tiefe', 2.5)); f.root.rotation.y = turn; f.root.traverse(o => { const m = o as Mesh; if (m.isMesh && !(m.material as MeshStandardMaterial).transparent) m.castShadow = true; }); scene.add(f.root); figs.push(f);
  });
  const ok = await Promise.all(figs.map(f => f.ready)); W.__figs = figs;
  // Bewegung bis zum gewünschten Augenblick abspielen, immer in gleichen Schritten, damit jedes Bild gleich aussieht
  const v = num('v', sport === 'bike' ? 8 : 3), t = num('t', sport === 'bike' ? 0 : 1.37), crank = num('crank', 40) * Math.PI / 180;
  if (sport === 'bike') figs.forEach(f => { f.update(crank / (2 * Math.PI), v, 60); f.update(0, v, 60); }); else for (let i = 0; i < Math.round(t * 60); i++) figs.forEach(f => f.update(1 / 60, v));

  gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2.2; const reach = Math.max(3, width * .62 + 2), sc = sun.shadow.camera; sc.left = sc.bottom = -reach; sc.right = sc.top = reach; sc.near = 1; sc.far = reach * 8; sc.updateProjectionMatrix(); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02;
  sun.target.position.set(0, 0, 0); sun.position.copy(sun.target.position).addScaledVector(SUN, reach * 4);
  const size = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; size();
  const n = Math.min(figs.length - 1, num('n', 0)), fx = n * gap - width / 2, zoom = q.get('zoom') ?? 'ganz', at = new Vector3(), from = new Vector3(), head = new Vector3(); scene.updateMatrixWorld(true); (figs[n].root.getObjectByName('Head') ?? figs[n].root).getWorldPosition(head);
  if (far) { at.set(0, .95, 0); from.set(14, 5, 73); }
  else if (zoom === 'gesicht') { at.copy(head).add(new Vector3(0, .07, 0)); from.copy(at).add(new Vector3(.16, .03, .8).applyAxisAngle(new Vector3(0, 1, 0), turn)); cam.fov = num('f', 22); }
  else if (zoom === 'halb') { at.copy(head).add(new Vector3(0, -.2, 0)); from.copy(at).add(new Vector3(.4, .1, 1.9).applyAxisAngle(new Vector3(0, 1, 0), turn)); cam.fov = num('f', 26); }
  else if (zoom === 'haende') { at.set(fx, .96, .44); from.set(fx + .75, 1.3, 1.05); cam.fov = num('f', 24); }
  else if (zoom === 'fuesse') { at.set(fx, .32, -.08); from.set(fx + 1.5, .42, .12); cam.fov = num('f', 24); }
  else { const half = Math.tan(cam.fov * Math.PI / 360), need = Math.max((width + 1.5) / cam.aspect, 2.25); at.set(0, .93, 0); from.set(0, 1.25, need / (2 * half)); }
  // &um=<Grad> dreht die Kamera um das Ziel, &hoch=<m> hebt sie
  if (q.has('um')) from.sub(at).applyAxisAngle(new Vector3(0, 1, 0), num('um', 0) * Math.PI / 180).add(at); from.y += num('hoch', 0);
  if (q.has('px')) from.set(num('px', 0), num('py', 1.2), num('pz', 5)); if (q.has('tx')) at.set(num('tx', 0), num('ty', 1), num('tz', 0));
  cam.position.copy(from); cam.lookAt(at); cam.updateProjectionMatrix();
  // Für das vereinfachte Netz braucht es ein paar Bilder: erst beim Zeichnen merkt die Figur, wie weit die Kamera weg ist, und lädt es nach
  for (let i = 0; i < (far || q.has('px') || proReihe < all.length ? 30 : 2); i++) { gl.render(scene, cam); if (far || q.has('px') || proReihe < all.length) { await sleep(80); figs.forEach(f => f.update(0, v, 60)); } }
  gl.info.autoReset = false; gl.info.reset(); gl.render(scene, cam);
  W.__stats = { triangles: gl.info.render.triangles, calls: gl.info.render.calls, textures: gl.info.memory.textures, geometries: gl.info.memory.geometries, ok };
  info.textContent = `${sport === 'bike' ? 'Rad' : 'Laufen'} · Stufe ${tier} · ${all.join(' ')} · ${ok.filter(Boolean).length}/${ok.length} geladen · ${gl.info.render.triangles} Dreiecke, ${gl.info.render.calls} Aufrufe, ${gl.info.memory.textures} Bilder`;
  if (q.get('info') === '0') info.style.display = 'none';
  addEventListener('resize', () => { size(); gl.render(scene, cam); }); W.__ready = true;
}
/** &wahl=1 zeigt statt der Reihe die Auswahl „Deine Figur" aus den Einstellungen, ohne Anmeldung (Speichern geht hier also nicht) */
async function picker() {
  const [{ createElement }, { createRoot }, P] = await Promise.all([import('react'), import('react-dom/client'), import('../src/components/welt/LookPicker'), import('../src/styles.css')]);
  document.documentElement.style.cssText = 'height:auto;overflow:auto'; document.body.style.cssText = 'height:auto;overflow:auto'; info.style.display = 'none';
  const el = document.createElement('main'); el.className = 'page mid'; document.body.append(el); createRoot(el).render(createElement('section', null, createElement('h2', null, 'Deine Figur'), createElement(P.default)));
  setTimeout(() => { if (q.has('klick')) (document.querySelectorAll('.lookpick button')[num('klick', 0)] as HTMLElement | undefined)?.click(); setTimeout(() => { W.__ready = true; }, 2600); }, 2600);
}
(q.get('wahl') === '1' ? picker() : main()).catch(e => { W.__error = String(e?.stack ?? e); info.textContent = String(e); });

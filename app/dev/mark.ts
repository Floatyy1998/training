// Werkstatt für Wahrzeichen und Bautypen: stellt sie über worldmark.ts auf eine Sandebene, mit Himmel, Licht und Schatten der 3D-Welt. Nur zum Entwickeln
// Aufruf: /dev/mark.html?m=<Kennungen mit Komma, oder "alle"; das erste ist die Mitte>&t=<Grafikstufe 0 bis 3>&himmel=<hoch, klar, gold, bedeckt>
// Blick: &az=<Kompassrichtung, in der das Auge von der Mitte aus steht>&d=<Abstand von der Mitte in m>&h=<Augenhöhe>&ty=<Zielhöhe>&f=<Bildwinkel>; Ziel verschieben: &ox=&oz= (Meter nach Osten, Süden)
// oder frei: &x=&y=&z= (Auge) und &tx=&ty=&tz= (Ziel); &saz=<Sonne steht in dieser Kompassrichtung>
// Bautypen: &typ=<Namen mit Komma>: je Typ eine Reihe in verschiedenen Größen und Abständen. &hang=1: schräger Boden (prüft das Aufsetzen); &boden=gras
// Oben links und in window.__zahlen: Dreiecke und Zeichenaufrufe des Bildes, Ladezeit bis alles steht, geladene Bytes aus models/
import { Color, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, RepeatWrapping, Scene, SRGBColorSpace, TextureLoader, Vector3, WebGLRenderer } from 'three';
import { marks, types, type Place } from '../src/lib/worldmark';
import { fogDensity, photoTone } from '../src/lib/worldpost';
import { sky as loadSky, type SkyKind } from '../src/lib/worldsky';
import type { Tier } from '../src/lib/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __zahlen?: unknown };

async function main() {
  const tier = Math.max(0, Math.min(3, Math.round(num('t', 3)))) as Tier, strong = tier > 0, t0 = performance.now();
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; photoTone(gl, .25); gl.setPixelRatio(num('pr', 1)); document.body.append(gl.domElement);
  const saz = num('saz', 140) * Math.PI / 180, gras = q.get('boden') === 'gras', S = await loadSky(gl, (q.get('himmel') ?? (gras ? 'klar' : 'hoch')) as SkyKind, { tier, toward: new Vector3(Math.sin(saz), 0, -Math.cos(saz)), ground: gras ? new Color(.12, .2, .06) : new Color(.42, .33, .22) });
  const scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .5, 30000);
  scene.fog = new FogExp2(S.fog, fogDensity(num('sicht', S.visibility))); gl.setClearColor(S.fog); S.dome.scale.setScalar(25000); scene.add(S.dome);
  if (S.environment) scene.environment = S.environment; else scene.add(new HemisphereLight(S.ambient.sky, S.ambient.ground, S.ambient.intensity));
  const sun = new DirectionalLight(S.sun.colour, S.sun.intensity); scene.add(sun, sun.target);
  gl.shadowMap.enabled = strong; gl.shadowMap.type = PCFSoftShadowMap;
  // Boden: Sand (oder Gras) aus den Bodentexturen der Welt
  const TL = new TextureLoader(), art = gras ? 'gras' : 'sand', bt = async (n: string, color: boolean) => { const t = await TL.loadAsync(`${import.meta.env.BASE_URL}world/boden/${art}_${n}.webp`); t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(5000, 5000); t.anisotropy = 8; if (color) t.colorSpace = SRGBColorSpace; return t; };
  const hang = num('hang', 0), hoehe = (x: number, z: number) => hang ? (x * .03 + z * .02) * hang : 0;
  const boden = new Mesh(new PlaneGeometry(40000, 40000, hang ? 40 : 1, hang ? 40 : 1), new MeshStandardMaterial(gras ? { map: await bt('c', true), normalMap: await bt('n', false), roughness: .95 } : { roughness: .95, color: '#c9ad82' })); boden.rotation.x = -Math.PI / 2; boden.receiveShadow = true;
  if (hang) { const p = boden.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, hoehe(p.getX(i), -p.getY(i))); boden.geometry.computeVertexNormals(); }
  scene.add(boden);

  const M = marks({ tier, anisotropy: Math.min(8, gl.capabilities.getMaxAnisotropy()) }), T = types({ tier, anisotropy: Math.min(8, gl.capabilities.getMaxAnisotropy()) }); scene.add(M.group, T.group);
  const index = await M.ready, want = (q.get('m') ?? '').split(',').filter(Boolean), list = want[0] === 'alle' ? index : want.map(id => index.find(e => e.id === id)).filter(e => !!e);
  if (want.length && !list.length) throw new Error('Kein Wahrzeichen mit dieser Kennung im Register: ' + want.join(', '));
  const lat0 = num('lat', list[0]?.lat ?? 0), lon0 = num('lon', list[0]?.lon ?? 0), toLocal = (lat: number, lon: number): [number, number] => [(lon - lon0) * 111320 * Math.cos(lat0 * Math.PI / 180), -(lat - lat0) * 110950];
  M.load(list, toLocal);
  // Bautypen: je Typ eine Reihe nach Osten, verschieden groß und gedreht, dazu einige in der Ferne
  const typen = (q.get('typ') ?? '').split(',').filter(Boolean), orte: Place[] = []; await T.ready;
  typen.forEach((typ, k) => { if (!T.has(typ)) throw new Error('Bautyp fehlt im Register: ' + typ); const z = k * 70;
    orte.push({ typ, x: 0, y: hoehe(0, z), z, yaw: 0 }, { typ, x: 45, y: hoehe(45, z), z, yaw: -.5, w: num('w', 0) || undefined, h: num('hh', 0) || undefined }, { typ, x: 95, y: hoehe(95, z), z: z - 5, yaw: .9, w: 9, d: 22, h: 30 }, { typ, x: -50, y: hoehe(-50, z), z: z + 4, yaw: 2.4, w: 16, d: 40, h: 62 });
    for (let i = 0; i < 12; i++) orte.push({ typ, x: -400 + i * 130, y: hoehe(-400 + i * 130, z - 300 - i * 90), z: z - 300 - i * 90, yaw: i * 1.3 }); });
  await T.place(orte);

  const r0 = list[0]?.r ?? 30, az = num('az', 20) * Math.PI / 180, d = num('d', r0 * 1.2), ox = num('ox', 0), oz = num('oz', 0);
  const eye = new Vector3(num('x', ox + Math.sin(az) * d), 0, num('z', oz - Math.cos(az) * d)); eye.y = num('y', hoehe(eye.x, eye.z) + num('h', 1.7));
  const ziel = new Vector3(num('tx', ox), num('ty', (list[0]?.h ?? 20) * .4), num('tz', oz)); cam.position.copy(eye); cam.lookAt(ziel);
  if (strong) { sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 2 * S.sun.soft; sun.shadow.intensity = S.sun.shade; const sc = sun.shadow.camera, w = Math.max(60, Math.min(700, num('schatten', Math.max(r0 * 1.2, d * .9)))); sc.left = sc.bottom = -w; sc.right = sc.top = w; sc.near = 1; sc.far = 4000; sc.updateProjectionMatrix(); sun.shadow.bias = -.0004; sun.shadow.normalBias = w / 900;
    const mitte = d > r0 * 3 ? ziel : eye.clone().lerp(ziel, .5); sun.target.position.copy(mitte); sun.position.copy(mitte).addScaledVector(S.sun.dir, 2000); } else sun.position.copy(S.sun.dir).multiplyScalar(2000);
  const fit = () => { gl.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; fit(); addEventListener('resize', fit);
  const t2 = q.has('t2') ? Math.round(num('t2', tier)) as Tier : null; let ruhig = 0, fertig = 0, n = 0;
  const frame = () => {
    S.dome.position.copy(cam.position); M.update(cam, hang || q.has('sitz') ? hoehe : undefined); T.update(cam); gl.render(scene, cam); n++;
    const a = M.stats(), b = T.stats(); ruhig = a.loading ? 0 : ruhig + 1;
    if (ruhig === 12 && !fertig) { fertig = performance.now() - t0; if (t2 != null) { M.set({ tier: t2 }); T.set({ tier: t2 }); } }
    if (fertig && ruhig > 40 && !W.__ready) {
      const res = (performance.getEntriesByType('resource') as PerformanceResourceTiming[]).filter(e => e.name.includes('/models/')), bytes = res.reduce((s, e) => s + (e.encodedBodySize || e.transferSize || 0), 0);
      const z = { stufe: t2 ?? tier, dreiecke: gl.info.render.triangles, aufrufe: gl.info.render.calls, laden_ms: Math.round(fertig), bytes, dateien: res.length, texturen: gl.info.memory.textures, marken: a, typen: b }; W.__zahlen = z;
      info.textContent = `Stufe ${z.stufe} · ${z.dreiecke.toLocaleString('de')} Dreiecke · ${z.aufrufe} Aufrufe · geladen in ${z.laden_ms} ms · ${(bytes / 1e6).toFixed(2)} MB in ${res.length} Dateien · gezeigt ${a.shown}/${a.marks} mit ${a.tris.toLocaleString('de')} Dreiecken${typen.length ? ` · ${b.placed} Bauten ${b.tris.toLocaleString('de')}` : ''}`;
      if (q.has('still')) info.style.display = 'none'; W.__ready = true; }
    requestAnimationFrame(frame);
  };
  frame();
}
main().catch(e => { W.__error = String(e?.stack ?? e); info.textContent = String(e); });

// Werkstatt für Wahrzeichen und Bautypen: stellt sie über worldmark.ts auf eine Sandebene, mit Himmel, Licht und Schatten der 3D-Welt. Nur zum Entwickeln
// Aufruf: /dev/mark.html?m=<Kennungen mit Komma, oder "alle"; das erste ist die Mitte>&t=<Grafikstufe 0 bis 3>&himmel=<hoch, klar, gold, bedeckt>
// Blick: &az=<Kompassrichtung, in der das Auge von der Mitte aus steht>&d=<Abstand von der Mitte in m>&h=<Augenhöhe>&ty=<Zielhöhe>&f=<Bildwinkel>; Ziel verschieben: &ox=&oz= (Meter nach Osten, Süden)
// oder frei: &x=&y=&z= (Auge) und &tx=&ty=&tz= (Ziel); &saz=<Sonne steht in dieser Kompassrichtung>
// Bautypen: &typ=<Namen mit Komma>: je Typ eine Reihe in verschiedenen Größen und Abständen. &hang=1: schräger Boden (prüft das Aufsetzen); &boden=gras
// &lx=&lz=&ly=&ld=: ein Läufer (1,80 m) als Maßstab an dieser Stelle (Meter nach Osten, Süden und oben, Blickrichtung in Grad)
// &probe=1: Modelle aus models/mark/probe/ statt aus dem echten Ordner (Rohfassungen, die die Welt noch nicht zeigen soll)
// Oben links und in window.__zahlen: Dreiecke und Zeichenaufrufe des Bildes, Ladezeit bis alles steht, geladene Bytes aus models/
import { CanvasTexture, Color, DirectionalLight, FogExp2, HemisphereLight, Mesh, MeshStandardMaterial, MirroredRepeatWrapping, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, Scene, SRGBColorSpace, Vector3, WebGLRenderer } from 'three';
import { groundLook, grounded } from '../src/welt/worldground';
import { marks, types, type Place } from '../src/welt/worldmark';
import { figure } from '../src/welt/avatar';
import { fogDensity, photoTone } from '../src/welt/worldpost';
import { sky as loadSky, type SkyKind } from '../src/welt/worldsky';
import type { Tier } from '../src/welt/worldtier';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => q.has(k) ? Number(q.get(k)) : d, info = document.getElementById('info')!;
const W = window as unknown as { __ready?: boolean; __error?: string; __zahlen?: unknown };

async function main() {
  const tier = Math.max(0, Math.min(3, Math.round(num('t', 3)))) as Tier, strong = tier > 0, t0 = performance.now();
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; photoTone(gl, .25); gl.setPixelRatio(num('pr', 1)); document.body.append(gl.domElement);
  const saz = num('saz', 140) * Math.PI / 180, gras = q.get('boden') === 'gras', S = await loadSky(gl, (q.get('himmel') ?? (gras ? 'klar' : 'hoch')) as SkyKind, { tier, toward: new Vector3(Math.sin(saz), 0, -Math.cos(saz)), ground: gras ? new Color(.09, .12, .05) : new Color(.42, .33, .22) });
  const scene = new Scene(), cam = new PerspectiveCamera(num('f', 55), 1, .5, 30000);
  scene.fog = new FogExp2(S.fog, fogDensity(num('sicht', S.visibility))); gl.setClearColor(S.fog); S.dome.scale.setScalar(25000); scene.add(S.dome);
  if (S.environment) scene.environment = S.environment; else scene.add(new HemisphereLight(S.ambient.sky, S.ambient.ground, S.ambient.intensity));
  const sun = new DirectionalLight(S.sun.colour, S.sun.intensity); scene.add(sun, sun.target);
  gl.shadowMap.enabled = strong; gl.shadowMap.type = PCFSoftShadowMap;
  // Boden wie in der Welt: ein (hier gemaltes) Luftbild gibt die Farbe, worldground.ts die Fotostruktur darüber
  const hang = num('hang', 0), hoehe = (x: number, z: number) => hang ? (x * .03 + z * .02) * hang : 0, PX = 1024, WEIT = 2600, bild = document.createElement('canvas'); bild.width = bild.height = PX;
  const wz = (x: number, y: number) => { const v = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return v - Math.floor(v); }, wv = (x: number, y: number) => { const a = Math.floor(x), b = Math.floor(y), s = (t: number) => t * t * (3 - 2 * t), u = s(x - a), v = s(y - b); return (wz(a, b) * (1 - u) + wz(a + 1, b) * u) * (1 - v) + (wz(a, b + 1) * (1 - u) + wz(a + 1, b + 1) * u) * v; };
  const g2 = bild.getContext('2d')!, px = g2.createImageData(PX, PX), [hell, dunkel] = gras ? [[112, 124, 70], [78, 96, 48]] : [[214, 189, 146], [178, 150, 110]];
  for (let j = 0, k = 0; j < PX; j++) for (let i = 0; i < PX; i++, k += 4) { const f = Math.min(1, Math.max(0, .45 * wv(i / 90, j / 90) + .3 * wv(i / 23, j / 23) + .2 * wv(i / 6, j / 6) + .12 * wz(i, j) - .05)); for (let c = 0; c < 3; c++) px.data[k + c] = hell[c] + (dunkel[c] - hell[c]) * f; px.data[k + 3] = 255; }
  g2.putImageData(px, 0, 0); const luft = new CanvasTexture(bild); luft.colorSpace = SRGBColorSpace; luft.wrapS = luft.wrapT = MirroredRepeatWrapping; luft.repeat.setScalar(40000 / WEIT); luft.offset.setScalar(.5 - 20000 / WEIT); luft.anisotropy = 8;
  const bodenMat = grounded(new MeshStandardMaterial({ map: luft, roughness: 1 }), await groundLook(gl, tier, { snowLine: 99999 }));
  const boden = new Mesh(new PlaneGeometry(40000, 40000, hang ? 40 : 1, hang ? 40 : 1), bodenMat); boden.rotation.x = -Math.PI / 2; boden.receiveShadow = true;
  if (hang) { const p = boden.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, hoehe(p.getX(i), -p.getY(i))); boden.geometry.computeVertexNormals(); }
  scene.add(boden);

  const base = q.has('probe') ? `${import.meta.env.BASE_URL}models/mark/probe/` : undefined, M = marks({ tier, base, anisotropy: Math.min(8, gl.capabilities.getMaxAnisotropy()) }), T = types({ tier, base, anisotropy: Math.min(8, gl.capabilities.getMaxAnisotropy()) }); scene.add(M.group, T.group);
  const index = await M.ready, want = (q.get('m') ?? '').split(',').filter(Boolean), list = want[0] === 'alle' ? index : want.map(id => index.find(e => e.id === id)).filter(e => !!e);
  if (want.length && !list.length) throw new Error('Kein Wahrzeichen mit dieser Kennung im Register: ' + want.join(', '));
  const lat0 = num('lat', list[0]?.lat ?? 0), lon0 = num('lon', list[0]?.lon ?? 0), toLocal = (lat: number, lon: number): [number, number] => [(lon - lon0) * 111320 * Math.cos(lat0 * Math.PI / 180), -(lat - lat0) * 110950];
  for (const e of list) delete e.hoehe; // der Boden der Werkstatt liegt auf 0, nicht auf Meereshöhe
  M.load(list, toLocal);
  // Bautypen: je Typ eine Reihe nach Osten, verschieden groß und gedreht, dazu einige in der Ferne
  const typen = (q.get('typ') ?? '').split(',').filter(Boolean), orte: Place[] = []; await T.ready;
  typen.forEach((typ, k) => { if (!T.has(typ)) throw new Error('Bautyp fehlt im Register: ' + typ); const z = k * 70;
    orte.push({ typ, x: 0, y: hoehe(0, z), z, yaw: 0 }, { typ, x: 45, y: hoehe(45, z), z, yaw: -.5, w: num('w', 0) || undefined, h: num('hh', 0) || undefined }, { typ, x: 95, y: hoehe(95, z), z: z - 5, yaw: .9, w: 9, d: 22, h: 30 }, { typ, x: -50, y: hoehe(-50, z), z: z + 4, yaw: 2.4, w: 16, d: 40, h: 62 });
    for (let i = 0; i < 12; i++) orte.push({ typ, x: -400 + i * 130, y: hoehe(-400 + i * 130, z - 300 - i * 90), z: z - 300 - i * 90, yaw: i * 1.3 }); });
  await T.place(orte);

  if (q.has('lx')) { const f = figure('run', '#c8372d', false, null, tier); f.root.position.set(num('lx', 0), hoehe(num('lx', 0), num('lz', 0)) + num('ly', 0), num('lz', 0)); f.root.rotation.y = num('ld', 0) * Math.PI / 180; f.root.traverse(o => { if ((o as Mesh).isMesh) o.castShadow = true; }); scene.add(f.root); await f.ready; for (let i = 0; i < 82; i++) f.update(1 / 60, 3); f.root.traverse(o => { if ((o as Mesh).isMesh) o.castShadow = true; }); }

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

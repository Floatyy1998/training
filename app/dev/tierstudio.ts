// Leichtes Fotostudio für die Tierseiten: ein kleiner Himmel, ein Boden, eine Sonne. Lädt absichtlich nicht die Materialien der ganzen Welt (das waren rund 240 MB auf der Karte).
// Eine Seite macht viele Bilder nacheinander: window.__zeig('<Abfrage>') räumt das vorige weg und meldet sich, wenn das neue steht
import { ACESFilmicToneMapping, BufferAttribute, BufferGeometry, CanvasTexture, Color, DirectionalLight, EquirectangularReflectionMapping, Group, HemisphereLight, LinearFilter, Mesh, MeshStandardMaterial, NeutralToneMapping, PCFSoftShadowMap, PerspectiveCamera, PMREMGenerator, RepeatWrapping, Scene, SRGBColorSpace, Vector3, WebGLRenderer, type Texture } from 'three';

export const SONNE = new Vector3(.45, .62, .64).normalize(), info = document.getElementById('info')!, W = window as unknown as { __ready?: boolean; __error?: string; __zeig?: (q: string) => Promise<string>; __last?: () => object };
/** Weg der Prüfstrecken: Lage und Richtung bei Meter d */
export type Ort = { x: number; y: number; z: number; hx: number; hz: number; slope: number };

const laden = async (name: string, w: number, h: number): Promise<ImageBitmap> => createImageBitmap(await (await fetch(import.meta.env.BASE_URL + 'world/' + name + '.webp')).blob(), { resizeWidth: w, resizeHeight: h, resizeQuality: 'high' });
async function kachel(name: string): Promise<Texture> { const b = await laden(name, 512, 512), c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!; g.drawImage(b, 0, 0); b.close(); if (name === 'grass') { g.globalCompositeOperation = 'color'; g.globalAlpha = .9; g.fillStyle = '#6f7d46'; g.fillRect(0, 0, 512, 512); } /* ohne die bunten Flecken, die erst die Welt umfärbt */ const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t; }

export async function studio() {
  const gl = new WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); gl.outputColorSpace = SRGBColorSpace; gl.toneMapping = NeutralToneMapping; void ACESFilmicToneMapping; gl.setSize(innerWidth, innerHeight); document.body.appendChild(gl.domElement); gl.shadowMap.enabled = true; gl.shadowMap.type = PCFSoftShadowMap; gl.info.autoReset = false;
  const scene = new Scene(), cam = new PerspectiveCamera(20, innerWidth / innerHeight, .1, 400), buehne = new Group(); scene.add(buehne);
  // Himmel: obere Hälfte aus dem Himmelsbild der Welt, untere Hälfte Bodenfarbe
  const b = await laden('sky-4k', 2048, 512), c = document.createElement('canvas'); c.width = 2048; c.height = 1024; const g = c.getContext('2d')!; g.drawImage(b, 0, 0); b.close(); const low = g.createLinearGradient(0, 512, 0, 1024); low.addColorStop(0, '#8d9678'); low.addColorStop(.1, '#6f7a55'); low.addColorStop(1, '#4d5040'); g.fillStyle = low; g.fillRect(0, 512, 2048, 512);
  const himmel = new CanvasTexture(c); himmel.colorSpace = SRGBColorSpace; himmel.mapping = EquirectangularReflectionMapping; himmel.generateMipmaps = false; himmel.minFilter = LinearFilter; const pm = new PMREMGenerator(gl), env = pm.fromEquirectangular(himmel).texture; pm.dispose(); scene.environment = env; scene.environmentIntensity = .62;
  const sun = new DirectionalLight('#fff1dc', 3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; scene.add(sun, sun.target, new HemisphereLight('#cfe0f5', '#8d8472', .5));
  const [gras, belag] = await Promise.all([kachel('grass'), kachel('paved')]), matGras = new MeshStandardMaterial({ map: gras, roughness: 1, color: new Color(1.55, 1.62, 1.35) }), matWeg = new MeshStandardMaterial({ map: belag, roughness: 1, color: new Color(1.15, 1.1, 1.02), polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }), matWand = new MeshStandardMaterial({ color: '#b9ada0', roughness: .95 });
  /** Band entlang des Wegs von links a bis rechts z, hoch: Höhe über dem Weg je Rand */
  const band = (pose: (d: number) => Ort, von: number, bis: number, a: number, z: number, ha = 0, hz = 0, m = 2.2) => { const n = Math.ceil((bis - von) / .5), P = new Float32Array((n + 1) * 6), U = new Float32Array((n + 1) * 4), I: number[] = []; for (let i = 0; i <= n; i++) { const d = von + (bis - von) * i / n, q = pose(d); [a, z].forEach((s, k) => { P.set([q.x - q.hz * s, q.y + (k ? hz : ha), q.z + q.hx * s], (i * 2 + k) * 3); U.set([(s + (k ? hz : ha)) / m, d / m], (i * 2 + k) * 2); }); if (i) I.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2); } const f = new BufferGeometry(); f.setAttribute('position', new BufferAttribute(P, 3)); f.setAttribute('uv', new BufferAttribute(U, 2)); f.setIndex(I); f.computeVertexNormals(); return f; };
  const muell: { dispose(): void }[] = [];
  return {
    gl, scene, cam, buehne, sun, merken: (x: { dispose(): void }) => { muell.push(x); },
    leeren() { muell.splice(0).forEach(x => x.dispose()); buehne.clear(); },
    /** Wiese mit Weg. breit: halbe Wegbreite. wand: halbe lichte Breite zwischen zwei Mauern auf der Strecke von … bis */
    boden(pose: (d: number) => Ort, von: number, bis: number, breit: number, wand?: { halb: number; von: number; bis: number; hoch: number }) {
      const teil = (f: BufferGeometry, m: MeshStandardMaterial) => { const x = new Mesh(f, m); x.receiveShadow = true; muell.push(f); buehne.add(x); return x; }; teil(band(pose, von, bis, -9, 9), matGras); if (!pose(von).slope && !pose(bis).slope) teil(band(d => ({ x: 0, y: -.02, z: d, hx: 0, hz: 1, slope: 0 }), -160, 160, -160, 160), matGras); teil(band(pose, von, bis, -breit, breit, .012, .012, 1.6), matWeg); const e = band(() => ({ x: 0, y: 0, z: 0, hx: 0, hz: 1, slope: 0 }), 0, 1, 0, 0); e.dispose();
      if (wand) for (const s of [-1, 1]) { matWand.side = 2; const f = band(pose, wand.von, wand.bis, s * wand.halb, s * (wand.halb + .001), 0, wand.hoch), x = teil(f, matWand); x.castShadow = true; } },
    /** Sonne und Schatten auf eine Stelle ausrichten, weite in m */
    licht(at: Vector3, weite: number) { const s = sun.shadow.camera; s.left = s.bottom = -weite; s.right = s.top = weite; s.near = 1; s.far = weite * 8; s.updateProjectionMatrix(); sun.target.position.copy(at); sun.position.copy(at).addScaledVector(SONNE, weite * 4); sun.target.updateMatrixWorld(); },
    bild(sil = false) { gl.toneMapping = sil ? 0 : NeutralToneMapping; gl.shadowMap.enabled = !sil; scene.background = sil ? new Color('#fff') : himmel; scene.backgroundRotation.y = scene.environmentRotation.y = 2.2; const w = innerWidth, h = innerHeight; if (gl.domElement.width !== w || gl.domElement.height !== h) { gl.setSize(w, h); cam.aspect = w / h; } cam.updateProjectionMatrix(); gl.info.reset(); gl.render(scene, cam); },
  };
}
export type Studio = Awaited<ReturnType<typeof studio>>;
export const warte = (ms: number) => new Promise(r => setTimeout(r, ms));
/** Seite anmelden: zeig baut ein Bild auf und gibt eine Zeile Text zurück */
export function seite(bauen: (s: Studio) => (q: URLSearchParams) => Promise<string>) {
  studio().then(async s => { const zeig = bauen(s); W.__zeig = async q => { s.leeren(); const p = new URLSearchParams(q), t = await zeig(p); info.textContent = p.get('info') === '1' ? t : ''; info.style.display = p.get('info') === '1' ? '' : 'none'; return `${t} · ${s.gl.info.render.triangles} Dreiecke, ${s.gl.info.render.calls} Aufrufe, ${s.gl.info.memory.textures} Texturen, ${s.gl.info.memory.geometries} Netze`; }; if (location.search.length > 1) await W.__zeig(location.search.slice(1)); W.__ready = true; }).catch(e => { W.__error = String(e?.stack ?? e); });
}

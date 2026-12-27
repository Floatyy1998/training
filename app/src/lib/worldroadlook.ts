// Aussehen des Straßennetzes: Beläge aus Fotos, dazu gemalte Markierungen und Abnutzung. Die Flächen selbst baut worldroads.ts im Hintergrund-Faden.
import { BufferAttribute, BufferGeometry, CanvasTexture, ClampToEdgeWrapping, Color, DoubleSide, LinearMipmapLinearFilter, Mesh, MeshLambertMaterial, MeshStandardMaterial, RepeatWrapping, SRGBColorSpace, TextureLoader, Vector2, type Material, type Texture } from 'three';
import type { Tier } from './worldtier';
import { BRIGHT, MATS, ROWS, type Kind, type RoadsOut, type Sheet } from './worldroads';

/** Kantenlänge eines Fotos in Metern, Rauheit und Helligkeit je Belag (Reihenfolge wie MATS) */
const SIZE = [2.1, 1.85, 2, 2, 3, 2, 1.6, 1, 1.5, 1], ROUGH = [1, 1, .9, .82, .8, 1, .88, .72, 1, .34];
/** Reihenfolge beim Zeichnen der aufliegenden Flächen: Plätze zuunterst, Hauptstraßen zuoberst */
const ORDER = [4, 3, 6, 2, 5, 1, 0, 7, 8, 9];
type Hooked = Material & { onBeforeCompile: (sh: { uniforms: Record<string, { value: unknown }>; vertexShader: string; fragmentShader: string }) => void; customProgramCacheKey: () => string };

/** Markierungen als Bild: längs 12 m (wiederholt sich), quer acht Zeilen. Farbe überall gesetzt, nur die Deckkraft zeichnet die Linien: so bleiben die Ränder beim Verkleinern sauber */
export function marksTexture(yellow: boolean, big: boolean, anisotropy: number): Texture {
  const W = big ? 1024 : 512, RH = big ? 256 : 128, c = document.createElement('canvas'); c.width = W; c.height = RH * ROWS; const g = c.getContext('2d')!, m = W / 12;
  const line = (row: number, f0: number, f1: number, on: number, off: number, start = 0) => { g.fillStyle = '#fff'; const y = (row + f0) * RH, h = Math.max(big ? 3 : 2, (f1 - f0) * RH); if (!off) { g.fillRect(0, y, W, h); return; } for (let x = start; x < 12; x += on + off) g.fillRect(x * m, y, on * m, h); };
  for (const r of [0, 2, 3, 4, 5]) { line(r, .02, .05, 1, 0); line(r, .95, .98, 1, 0); }
  line(0, .49, .51, 4, 8); line(1, .49, .51, 3, 3); line(2, .49, .51, 4, 8); line(3, .337, .353, 6, 6); line(3, .647, .663, 6, 6, 3); line(4, .478, .494, 1, 0); line(4, .506, .522, 1, 0);
  line(6, 0, 1, .5, .5, .25); line(7, .14, .86, .26, .34); line(7, .27, .294, 1, 0); line(7, .706, .73, 1, 0);
  const d = g.getImageData(0, 0, W, RH * ROWS), px = d.data, rnd = (a: number, b: number) => { const v = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - Math.floor(v); };
  for (let y = 0; y < RH * ROWS; y++) { const row = Math.floor(y / RH), f = (y % RH) / RH, mid = f > .44 && f < .56 && (row === 0 || row === 1 || row === 4) && yellow, rail = row === 7 && ((f > .26 && f < .304) || (f > .696 && f < .74));
    const col = row === 7 ? (rail ? [150, 152, 158] : [74, 66, 60]) : mid ? [226, 170, 30] : [214, 214, 206];
    for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, a = px[i + 3]; px[i] = col[0]; px[i + 1] = col[1]; px[i + 2] = col[2];
      // abgefahrene Farbe: feines Korn und weiche Wolken nehmen etwas Deckkraft weg
      if (a && row !== 7) px[i + 3] = a * (.8 + .2 * rnd(x >> 1, y >> 1)) * (.86 + .14 * Math.sin(x * .05 + row * 1.7) * Math.sin(y * .31 + x * .011)); } }
  g.putImageData(d, 0, 0);
  const t = new CanvasTexture(c); t.flipY = false; t.wrapS = RepeatWrapping; t.wrapT = ClampToEdgeWrapping; t.colorSpace = SRGBColorSpace; t.minFilter = LinearMipmapLinearFilter; t.anisotropy = anisotropy; t.needsUpdate = true; return t;
}

/** Abnutzung als Bild: quer über die Fahrbahn (u), längs 48 m (v). Mittelgrau heißt unverändert: dunklere Fahrspuren, helle staubige Ränder, wenige Flicken und feine Risse */
export function wearTexture(anisotropy: number): Texture {
  const W = 256, H = 1024, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!; let seed = 7; const rnd = () => { seed = seed * 16807 % 2147483647; return seed / 2147483647; };
  g.fillStyle = 'rgb(128,128,128)'; g.fillRect(0, 0, W, H);
  // große, weiche Wolken: lange Straßen sollen nicht wie Tapete wirken
  for (let i = 0; i < 40; i++) { const x = rnd() * W, y = rnd() * H, r = 40 + rnd() * 110, v = rnd() < .5 ? 104 : 150; for (const dy of [-H, 0, H]) { const q = g.createRadialGradient(x, y + dy, 0, x, y + dy, r); q.addColorStop(0, `rgba(${v},${v},${v},.34)`); q.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = q; g.fillRect(x - r, y + dy - r, 2 * r, 2 * r); } }
  // Flicken: ein Streifen neuerer Asphalt entlang einer Spur, wie nach einer Leitungsarbeit, mit vergossener Fuge
  for (let i = 0; i < 4; i++) { const w = (.12 + rnd() * .16) * W, h = 90 + rnd() * 260, x = (.08 + rnd() * .7) * W, y = rnd() * H, v = rnd() < .65 ? 110 + rnd() * 8 : 138 + rnd() * 6; for (const dy of [-H, 0, H]) { g.fillStyle = `rgba(${v},${v},${v},.7)`; g.fillRect(x, y + dy, w, h); g.strokeStyle = 'rgba(84,84,86,.55)'; g.lineWidth = 1.2; g.strokeRect(x, y + dy, w, h); } }
  // Fahrspuren etwas dunkler und glatter gefahren, Ränder heller vom Staub
  const tracks = g.createLinearGradient(0, 0, W, 0); for (let i = 0; i <= 64; i++) { const f = i / 64; let k = 0; for (const t of [.15, .37, .63, .85]) k += Math.exp(-(((f - t) / .06) ** 2)); const edge = Math.max(0, 1 - Math.min(f, 1 - f) / .05); tracks.addColorStop(f, edge > 0 ? `rgba(176,172,160,${(edge * .4).toFixed(3)})` : `rgba(84,84,86,${(Math.min(1, k) * .16).toFixed(3)})`); }
  g.fillStyle = tracks; g.fillRect(0, 0, W, H);
  // Risse: feine Längs- und Querrisse, einzelne mit Bitumen vergossen
  for (let i = 0; i < 16; i++) { let x = rnd() * W, y = rnd() * H; const tar = rnd() < .25, long = rnd() < .6; g.strokeStyle = tar ? 'rgba(62,62,64,.8)' : 'rgba(86,86,88,.5)'; g.lineWidth = tar ? 1.7 : .8; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 16; k++) { x += long ? (rnd() - .5) * 5 : 5 + rnd() * 12; y += long ? 12 + rnd() * 30 : (rnd() - .5) * 10; g.lineTo(x, y); } g.stroke(); }
  const t = new CanvasTexture(c); t.wrapS = ClampToEdgeWrapping; t.wrapT = RepeatWrapping; t.minFilter = LinearMipmapLinearFilter; t.anisotropy = anisotropy; t.needsUpdate = true; return t;
}

export type RoadLook = { /** Material zu Belag und Art (0 aufliegend, 1 weicher Rand, 2 erhaben) */ mat(mat: number, kind: Kind): Material; /** Reihenfolge beim Zeichnen */ order(mat: number, kind: Kind): number; set(o: { tier: Tier }): void; /** Baut die Körper einer Kachel; `free` gibt ihre Flächen wieder her */ meshes(out: RoadsOut): { list: Mesh[]; free: () => void }; /** Nach `set`: vorhandene Körper auf die neue Stufe umstellen */ refresh(list: Mesh[]): void; dispose(): void };
/** base: Ordner der Bilder, z. B. import.meta.env.BASE_URL + 'world/strasse/' */
export function roadLook(o: { tier: Tier; yellow: boolean; base: string; anisotropy?: number }): RoadLook {
  let tier = o.tier; const ani = o.anisotropy ?? 8, loader = new TextureLoader(), tex = new Map<string, Texture>(), mats = new Map<string, Material>(), own: { dispose(): void }[] = [];
  let marks: Texture | null = null, marksBig = false, wear: Texture | null = null;
  const load = (name: string, size: number, color: boolean) => { let t = tex.get(name); if (!t) { t = loader.load(o.base + name + '.webp'); t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(1 / size, 1 / size); t.anisotropy = ani; if (color) t.colorSpace = SRGBColorSpace; tex.set(name, t); } return t; };
  const paint = (mat: Material, kind: number, plain: boolean) => { const m = mat as Hooked;
    m.onBeforeCompile = sh => { const big = tier >= 2; if (!marks || marksBig !== big) { marks?.dispose(); marks = marksTexture(o.yellow, big, ani); marksBig = big; } wear ??= wearTexture(ani);
      Object.assign(sh.uniforms, { uMarks: { value: marks }, uWear: { value: wear } });
      sh.vertexShader = 'attribute vec4 road; varying vec4 vRoad;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoad = road;');
      sh.fragmentShader = 'uniform sampler2D uMarks; uniform sampler2D uWear; varying vec4 vRoad;\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{ ${kind === 1 ? `float e = min(vRoad.x, 1.0 - vRoad.x) * 2.0, n = ${plain ? '0.5' : 'texture2D(map, vMapUv * 0.23).g * 3.2'};
  // weicher, ausgefranster Rand; bei Feldwegen wächst in der Mitte Gras durch
  diffuseColor.a *= smoothstep(0.0, 0.62, e + (n - 0.5) * 0.55) * (1.0 - vRoad.w * 0.62 * smoothstep(0.72, 0.95, e + (n - 0.5) * 0.3));`
        : `diffuseColor.rgb *= mix(vec3(1.0), texture2D(uWear, vec2(vRoad.x, vRoad.y / 48.0)).rgb * 2.0, vRoad.w);
  if (vRoad.z > -0.5) { vec4 m = texture2D(uMarks, vec2(vRoad.y / 12.0, (floor(vRoad.z + 0.5) + clamp(vRoad.x, 0.015, 0.985)) / ${ROWS}.0)); diffuseColor.rgb = mix(diffuseColor.rgb, m.rgb, m.a); }`} }`);
    };
    m.customProgramCacheKey = () => 'strasse' + kind + (plain ? 'p' : ''); return mat; };
  const make = (mat: number, kind: Kind): Material => {
    const name = MATS[mat], fine = tier >= 2, steel = mat === 9, k = BRIGHT[mat], common = { vertexColors: true, side: DoubleSide, color: steel ? new Color('#a9aaac') : new Color(k, k, k), map: steel ? null : load(name + (fine ? '' : '_k'), SIZE[mat], true), transparent: kind === 1, depthWrite: kind === 2, polygonOffset: kind !== 2, polygonOffsetFactor: kind === 3 ? -4 : -1.5, polygonOffsetUnits: kind === 3 ? -6 : -3 };
    const m = fine ? new MeshStandardMaterial({ ...common, roughness: ROUGH[mat], metalness: steel ? .75 : 0, ...(steel ? {} : { normalMap: load(name + '_n', SIZE[mat], false), normalScale: new Vector2(.9, .9) }) }) : new MeshLambertMaterial(common);
    own.push(m); return steel ? m : paint(m, kind === 3 ? 0 : kind, false);
  };
  const L: RoadLook = {
    mat: (mat, kind) => { const key = mat + ':' + kind + ':' + (tier >= 2 ? 'f' : 'k'); let m = mats.get(key); if (!m) mats.set(key, m = make(mat, kind)); return m; },
    order: (mat, kind) => kind === 3 ? 30 : kind === 2 ? 0 : kind === 1 ? -5 : 1 + ORDER.indexOf(mat),
    set: q => { tier = q.tier; },
    meshes: out => { const list: Mesh[] = [], geos: BufferGeometry[] = [];
      for (const s of out.sheets as Sheet[]) { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(s.pos, 3)); g.setAttribute('normal', new BufferAttribute(s.norm, 3)); g.setAttribute('uv', new BufferAttribute(s.uv, 2)); g.setAttribute('road', new BufferAttribute(s.road, 4)); g.setAttribute('color', new BufferAttribute(s.col, 3)); g.setIndex(new BufferAttribute(s.idx, 1)); g.computeBoundingSphere(); geos.push(g);
        const m = new Mesh(g, L.mat(s.mat, s.kind)); m.renderOrder = L.order(s.mat, s.kind); m.receiveShadow = true; m.userData.road = [s.mat, s.kind]; list.push(m); }
      return { list, free: () => geos.forEach(g => g.dispose()) }; },
    refresh: list => { for (const m of list) { const r = m.userData.road as [number, Kind] | undefined; if (r) m.material = L.mat(r[0], r[1]); } },
    dispose: () => { own.forEach(m => m.dispose()); tex.forEach(t => t.dispose()); marks?.dispose(); wear?.dispose(); },
  };
  return L;
}

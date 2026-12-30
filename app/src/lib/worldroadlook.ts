// Aussehen des Straßennetzes: Beläge aus Fotos, dazu gemalte Markierungen und Abnutzung. Die Flächen selbst baut worldroads.ts im Hintergrund-Faden.
import { AddEquation, BufferAttribute, BufferGeometry, CanvasTexture, ClampToEdgeWrapping, Color, CustomBlending, DoubleSide, DstColorFactor, LinearMipmapLinearFilter, Mesh, MeshBasicMaterial, MeshLambertMaterial, MeshStandardMaterial, OneFactor, RepeatWrapping, ShaderChunk, SRGBColorSpace, SrcColorFactor, Vector2, ZeroFactor, type Material, type Texture } from 'three';
import { Bildlader, gleich } from './bildlader';
import type { Tier } from './worldtier';
import { WEGTON } from './worldfels3';
import { BILD, BORD, BRIGHT, MEAN, ORDER, ROWS, SPUR, type Kind, type RoadsOut, type Sheet } from './worldroads';

/** Kantenlänge eines Fotos in Metern (Teiler von 12, so passen die Fugen über Kachelgrenzen und zum gepflasterten Boden) und Rauheit je Belag (Reihenfolge wie MATS) */
/** Kies: Der größte Stein im Bild misst ein Fünftel der Kante, bei 1,1 m also rund 20 cm */
/** Kantenlänge eines Bilds in Metern. Daraus folgt die Steingröße: pflaster 8 Steine quer = 15 cm, pflaster_gross 25 cm, steinplatten 3 Platten = 50 cm, klinker 8 Steine längs = 19 x 9 cm, mosaik 15 Steine = 7 cm, platten 5 = 40 cm */ export const SIZE = [2, 2, 2, 1.2, 1.5, 1.1, 1.5, 1, 1.5, 1, 2, 3, 1, 1, 1, 1, 1.5, 1.2, 1, 1, 2, 1, 1.2, 1, 2, 3, 2, 1.5, 1.5, 2.4, 1.2, 1]; const ROUGH = [1, 1, .9, .82, .8, 1, .88, .72, 1, .5, .86, .9, .84, .84, .92, .92, .88, .84, .74, .72, 1, .92, .86, .88, 1, 1, .82, .78, .82, .84, .86, .8]; // Iberia: Mosaik aus Kalkstein (14, 15, 21) ist matt, bei .76 spiegelte es den blauen Himmel
/** Sättigung und Kontrast je Belag, gemessen an echten Straßenfotos (1, 1 heißt wie im Bild) */
/** Breite der Rinne in der Mitte der Pflastergassen (Reihe 14) in Metern */
export const RINNE = .38;
const TON: Record<number, [satt: number, kontrast: number]> = { 12: [.9, 1.45], 13: [.8, 1.45], 27: [.6, 1], 28: [.55, 1], 29: [.7, .72], 31: [.4, .75] };
/** Wie ein Foto gestreut wird, damit sich nichts wiederholt. Art 1: Raster aus x mal y gleichen Platten, jede Platte einzeln gewürfelt (z: Versatz jeder zweiten Reihe). Art 2: y Reihen, jede Reihe für sich verschoben. Art 3: zwei Ausschnitte, um x, y versetzt, in weichen Flecken gemischt. 0: unverändert */
export const RASTER: [x: number, y: number, z: number, art: number][] = [[.37, .61, 0, 3], [.37, .61, 0, 3], [.4, .4, 0, 3], [.37, .61, 0, 3], [1, 3, 0, 2], [.37, .61, 0, 3], [.3125, .3125, 0, 3], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [4, 4, .5, 1], [2, 2, 0, 1], [.37, .61, 0, 3], [.37, .61, 0, 3], [.37, .61, 0, 3], [.37, .61, 0, 3], [.3125, .3125, 0, 3], [6, 6, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [.37, .61, 0, 3], [.37, .61, 0, 3], [4, 4, .5, 1], [0, 0, 0, 0], [.37, .61, 0, 3], [.37, .61, 0, 3], [.37, .61, 0, 3], [0, 0, 0, 0], [0, 0, 0, 0], /* ganze Bögen und Reihen, damit beide Ausschnitte aufeinander liegen */ [.5, .38889, 0, 3], [.41, 0, 0, 3], [.37, .61, 0, 3]];
/** Baustein für Shader (WebGL 2): Zufall, weiches Rauschen und streu(). Auch für den gepflasterten Boden in worldlook.ts gedacht */
export const STREU = `
float zufall(vec2 p) { uvec2 q = uvec2(ivec2(p)) * uvec2(1597334673u, 3812015801u); uint n = (q.x ^ q.y) * 1597334673u; n = (n ^ (n >> 15)) * 2246822519u; return float((n ^ (n >> 13)) >> 8) / 16777216.0; }
float rausch(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(zufall(i), zufall(i + vec2(1.0, 0.0)), f.x), mix(zufall(i + vec2(0.0, 1.0)), zufall(i + 1.0), f.x), f.y); }
void streu(vec2 uv, vec4 r, vec2 ort, out vec2 a, out vec2 b, out float m) { a = uv; b = uv; m = 0.0;
  if (r.w > 2.5) { b = uv + r.xy; m = smoothstep(0.42, 0.58, rausch(ort * 0.41)); }
  else if (r.w > 1.5) { float z = floor(uv.y * r.y), n = mod(z, 40.0); a = vec2(uv.x + zufall(vec2(n, 3.0)), (floor(zufall(vec2(n, 8.0)) * r.y) + fract(uv.y * r.y)) / r.y); }
  else if (r.w > 0.5) { vec2 g = uv * r.xy; float z = floor(g.y); g.x -= r.z * mod(z, 2.0); vec2 c = mod(vec2(floor(g.x), z), 40.0); a = (floor(vec2(zufall(c), zufall(c + 71.0)) * r.xy) + fract(g)) / r.xy; } }
/** Halbe Breite eines Wegs in Metern, aus der Lage quer (0..1) und dem Ort. Auf Flächen ohne Rand sehr groß */
float halbeBreite(float quer, vec2 ort) { vec2 X = dFdx(ort), Y = dFdy(ort); float a = dFdx(quer), b = dFdy(quer), d = X.x * Y.y - X.y * Y.x; return 0.5 / max(length(vec2(a * Y.y - b * X.y, b * X.x - a * Y.x)) / max(abs(d), 1e-12), 5e-5); }
/** Große helle und dunkle Zonen, 2 bis 10 m: Laufspuren, alte Nässe, Flicken */
float wolke(vec2 ort) { return 0.86 + 0.28 * (0.6 * rausch(ort * 0.13) + 0.4 * rausch(ort * 0.57 + 19.0)); }
/** Große Asphaltflächen: rechteckige Flicken mit vergossener Fuge, w ist die Breite eines Bildpunkts in Metern */
float flicken(vec2 ort, float w) { vec2 o = mat2(0.921, 0.389, -0.389, 0.921) * ort, c = floor(o / 13.0); float z = zufall(c); if (z > 0.6) return 1.0;
  vec2 s = vec2(2.0 + 7.0 * zufall(c + 31.0), 1.4 + 4.5 * zufall(c + 57.0)), d = abs(o - (c + 0.5) * 13.0 - (vec2(zufall(c + 83.0), zufall(c + 97.0)) - 0.5) * (12.0 - s)) - s * 0.5; float e = max(d.x, d.y);
  return mix(1.0, z < 0.38 ? 0.86 : 1.12, 1.0 - smoothstep(-w, w, e)) * (1.0 - 0.42 * (1.0 - smoothstep(0.025, 0.026 + w, abs(e))) * clamp(1.3 - w * 5.0, 0.0, 1.0)); }`;
/** Platten, die der Shader legt: Länge und Breite in Metern (Teiler von 240, dem Raster der uv-Ursprünge), wie unregelmäßig, halbe Fuge, Bänder alle so viele Meter, deren halbe Breite */
export const LEGE: Record<number, { l: number; b: number; wild: number; fuge: number; alle: number; band: number }> = { 27: { l: 1.2, b: .75, wild: .34, fuge: .008, alle: 12, band: .17 }, 28: { l: .8, b: .6, wild: 0, fuge: .004, alle: 6, band: .2 } };
/** Legt Platten in Reihen quer zu p.y. col: Lage im Bild samt Ableitungen (Stein ohne Fuge aus dem Foto von steinplatten), f: Anteil Fuge, t: Ton der Platte, k: Neigung an der Kante. Alles in Metern gerechnet und in der Ferne auf den Mittelwert geführt, damit nichts flimmert */
const VERLEGE = `
const vec4 STUECK[8] = vec4[8](vec4(0.09, 0.685, 0.34, 0.29), vec4(0.46, 0.685, 0.22, 0.29), vec4(0.725, 0.685, 0.33, 0.29), vec4(0.105, 0.35, 0.28, 0.295), vec4(0.815, 0.35, 0.255, 0.295), vec4(0.03, 0.015, 0.295, 0.3), vec4(0.36, 0.015, 0.255, 0.3), vec4(0.655, 0.015, 0.335, 0.3));
float kante(float i, float n, float r, float s, float wild) { return (i + wild * (zufall(vec2(mod(i, n), r)) - 0.5)) * s; }
vec2 deckung(vec2 e, vec2 w, float halb) { return clamp((min(e + 0.5 * w, vec2(halb)) - max(e - 0.5 * w, vec2(-halb))) / w, 0.0, 1.0); }
void verlege(vec2 p, vec2 M, float wild, float halb, out vec2 uv, out vec2 gx, out vec2 gy, out float f, out vec2 t, out vec2 k) {
  vec2 X = dFdx(p), Y = dFdy(p), w = max(abs(X) + abs(Y), vec2(1e-5)), N = 240.0 / M; float r = floor(p.y / M.y); if (p.y < kante(r, N.y, 901.0, M.y, wild)) r -= 1.0; else if (p.y >= kante(r + 1.0, N.y, 901.0, M.y, wild)) r += 1.0;
  float y0 = kante(r, N.y, 901.0, M.y, wild), y1 = kante(r + 1.0, N.y, 901.0, M.y, wild), z = mod(r, N.y); p.x += M.x * (wild > 0.0 ? zufall(vec2(z, 17.0)) : 0.5 * mod(z, 2.0));
  float c = floor(p.x / M.x); if (p.x < kante(c, N.x, z, M.x, wild)) c -= 1.0; else if (p.x >= kante(c + 1.0, N.x, z, M.x, wild)) c += 1.0; float x0 = kante(c, N.x, z, M.x, wild), x1 = kante(c + 1.0, N.x, z, M.x, wild); vec2 id = vec2(mod(c, N.x), z);
  vec2 lo = p - vec2(x0, y0), hi = vec2(x1, y1) - p, e = min(lo, hi), g = vec2(x1 - x0, y1 - y0), d = deckung(max(e + (rausch(p * 9.0) - 0.5) * halb * 1.2, 0.0), w, halb); d = mix(d, 2.0 * halb / M, smoothstep(0.35, 1.0, w / M)); f = 1.0 - (1.0 - d.x) * (1.0 - d.y);
  vec4 s = STUECK[int(floor(zufall(id + 311.0) * 7.999))]; vec2 q = clamp(lo / g, 0.0, 1.0), v = vec2(zufall(id + 523.0) < 0.5 ? -1.0 : 1.0, zufall(id + 761.0) < 0.5 ? -1.0 : 1.0); uv = s.xy + s.zw * (0.5 + (q - 0.5) * v); gx = X * s.zw * v / g; gy = Y * s.zw * v / g;
  float weit = 1.0 - smoothstep(0.4, 1.2, max(w.x / M.x, w.y / M.y)); t = mix(vec2(0.5), vec2(zufall(id), zufall(id + 97.0)), weit); k = (1.0 - smoothstep(vec2(halb), vec2(halb + 0.022), e)) * mix(vec2(-1.0), vec2(1.0), step(hi, lo)) * clamp(1.4 - w * 45.0, 0.0, 1.0); }`;
type Hooked = Material & { onBeforeCompile: (sh: { uniforms: Record<string, { value: unknown }>; vertexShader: string; fragmentShader: string }) => void; customProgramCacheKey: () => string };

/** Markierungen als Bild: längs 12 m (wiederholt sich), quer eine Zeile je Art. Farbe überall gesetzt, nur die Deckkraft zeichnet die Linien: so bleiben die Ränder beim Verkleinern sauber */
export function marksTexture(yellow: boolean, big: boolean, anisotropy: number): Texture {
  const W = big ? 1024 : 512, RH = big ? 256 : 128, c = document.createElement('canvas'); c.width = W; c.height = RH * ROWS; const g = c.getContext('2d')!, m = W / 12;
  const line = (row: number, f0: number, f1: number, on: number, off: number, start = 0) => { g.fillStyle = '#fff'; const y = (row + f0) * RH, h = Math.max(big ? 3 : 2, (f1 - f0) * RH); if (!off) { g.fillRect(0, y, W, h); return; } for (let x = start; x < 12; x += on + off) g.fillRect(x * m, y, on * m, h); };
  for (const r of [0, 2, 3, 4, 5]) { line(r, .028, .042, 1, 0); line(r, .958, .972, 1, 0); }
  line(0, .49, .51, 4, 8); line(1, .49, .51, 3, 3); for (const r of [2, 8]) line(r, .49, .51, 4, 8); for (const r of [3, 9]) { line(r, .337, .353, 6, 6); line(r, .647, .663, 6, 6, 3); } for (const r of [4, 10]) { line(r, .478, .494, 1, 0); line(r, .506, .522, 1, 0); } line(11, 0, 1, 1, 0);
  for (const r of [12, 13]) { line(r, 0, .085, 1, 0); line(r, .915, 1, 1, 0); } line(13, .118, .134, 1, 0); line(13, .866, .882, 1, 0); line(14, .44, .56, 1, 0); line(15, 0, .075, 1, 0); line(15, .925, 1, 1, 0); // Rinne aus Betonsteinen am Rand, in Japan mit weißer Linie davor
  line(6, 0, 1, .5, .5, .25); line(7, .14, .86, .26, .34); line(7, .27, .294, 1, 0); line(7, .706, .73, 1, 0);
  const d = g.getImageData(0, 0, W, RH * ROWS), px = d.data, rnd = (a: number, b: number) => { const v = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - Math.floor(v); };
  for (let y = 0; y < RH * ROWS; y++) { const row = Math.floor(y / RH), f = (y % RH) / RH, mid = f > .44 && f < .56 && (row === 0 || row === 1 || row === 4 || row === 10) && yellow, rail = row === 7 && ((f > .26 && f < .304) || (f > .696 && f < .74));
    const col = row === 7 ? (rail ? [150, 152, 158] : [74, 66, 60]) : mid ? [226, 170, 30] : [214, 214, 206];
    const fr = Math.min(f, 1 - f), gosse = (row === 12 || row === 13) && fr < .1, gasse = row === 14 ? fr > .435 : row === 15 && fr < .08, naht = gosse && fr > .076;
    for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, a = px[i + 3]; if (gasse && a) { /* Rinne in der Mitte: zwei Reihen Platten, dazwischen die nasse, dunkle Kehle. Rand: lange Granitsteine, zur Gasse hin eine offene Fuge */ const lang = row === 14 ? .75 : .9, st = Math.floor(x / m / lang + (f < .5 ? 0 : .37)), fuge = x / m / lang + (f < .5 ? 0 : .37) - st < .025, kehle = row === 14 ? fr > .488 : false, rand = row === 14 ? fr < .444 : fr > .066, /* Reihe 14: heller Stein, die Kehle nur feucht-dunkler, Fugen grau statt schwarz */ v = row === 14 ? (kehle ? 114 + 10 * rnd(x >> 3, 5) : fuge || rand ? 106 : 156 + 22 * rnd(st, row + (f < .5 ? 0 : 7))) : fuge || rand ? 60 : 146 + 26 * rnd(st, row + (f < .5 ? 0 : 7)); px[i] = v; px[i + 1] = v * .985; px[i + 2] = v * .945; px[i + 3] = row === 14 ? 228 : 215; continue; } if (gosse) { const st = Math.floor(x / m / .6), fuge = x / m / .6 - st < .03, v = naht || fuge ? 62 : 138 + 16 * rnd(st, row + (f < .5 ? 0 : 7)); px[i] = v; px[i + 1] = v * .99; px[i + 2] = v * .95; if (a) px[i + 3] = 225; continue; } px[i] = col[0]; px[i + 1] = col[1]; px[i + 2] = col[2];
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
export function roadLook(o: { tier: Tier; yellow: boolean; base: string; anisotropy?: number; /** Kern: gewalzter feiner Gartenkies statt des groben */ feinkies?: boolean }): RoadLook {
  let tier = o.tier; const ani = o.anisotropy ?? 8, loader = new Bildlader(), tex = new Map<string, Texture>(), mats = new Map<string, Material>(), own: { dispose(): void }[] = [];
  let marks: Texture | null = null, marksBig = false, wear: Texture | null = null;
  /** Dasselbe Foto in anderer Größe (gehplatten30) teilt sich das Bild, nur der Maßstab ist anders */ const load = (name: string, size: number, color: boolean) => { const key = name + '@' + size; let t = tex.get(key); if (!t) { const kopf = tex.get(name); if (kopf) { t = kopf.clone(); (kopf.userData.auch ??= []).push(t); if ((kopf.image as HTMLImageElement | null)?.width) t.needsUpdate = true; } else { t = loader.load(o.base + name + '.webp', q => { for (const c of (q.userData.auch ?? []) as Texture[]) gleich(c, q); }); tex.set(name, t); } t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(1 / size, 1 / size); t.anisotropy = ani; if (color) t.colorSpace = SRGBColorSpace; tex.set(key, t); } return t; };
  const paint = (mat: Material, kind: number, plain: boolean, nr = 0) => { const m = mat as Hooked, /** Belag mit weichem Rand, über den Sand weht */ sandig = kind === 1 && nr !== 5, R = RASTER[nr], G = (v: number) => v.toFixed(5), fine = tier >= 2, bahn = BILD[nr].bahn, S0 = SIZE[nr], asphalt = nr < 2 || nr === 20, erde = nr === 5 || nr === 8, hell = MEAN[nr][0] * .2126 + MEAN[nr][1] * .7152 + MEAN[nr][2] * .0722, [satt, kon] = TON[nr] ?? [1, 1];
    /** Muster aus schwarzem und weißem Stein: am Gehweg zwei Randlinien und eine Kette in der Mitte, auf Plätzen Wellen */
    const muster = nr === 14 ? `float q = vRoad.x * 2.0 * vRoad.y, W = 2.0 * vRoad.y, r = min(q, W - q), s = 0.24 * sin(vMapUv.y * ${G(S0 * 2 * Math.PI / 2.5)}), c = q - W * 0.5, w = 0.012 + fwidth(q); float d = 1.0 - smoothstep(0.0, w, abs(r - 0.27) - 0.06); if (W > 1.9) d = max(d, 1.0 - smoothstep(0.0, w, min(abs(c - s), abs(c + s)) - 0.05)); diffuseColor.rgb *= mix(1.0, 0.13, d);`
      : nr === 15 ? `vec2 p = vMapUv * ${G(S0)}; float s = abs(fract((p.x + 0.62 * sin(p.y * 1.2566)) / 2.8) - 0.5) * 2.8, w = 0.012 + fwidth(s); diffuseColor.rgb *= mix(1.0, 0.13, smoothstep(-w, w, s - 0.7));` : '';
    /** Platten aus dem Shader: Stein, Fuge, Ton je Platte, dazu auf Plätzen Bänder (28, im Quadrat) oder Rinnen aus schmalen Steinen (27) */
    const Q = LEGE[nr], platten = Q ? `vec2 bX, bY, bA, bB, bKipp; float bM = 0.0, bL = 0.0; vec2 bC = vec2(0.0), bCX = vec2(0.0), bCY = vec2(0.0); vec4 bFarbe; { vec2 p = vMapUv * ${G(S0)}, t; float f; verlege(p, vec2(${G(Q.l)}, ${G(Q.b)}), ${G(Q.wild)}, ${G(Q.fuge)}, bA, bX, bY, f, t, bKipp); bB = bA; bFarbe = textureGrad(map, bA, bX, bY);
    float band = 1.0; if (vRoad.z < -1.5) { vec2 w = max(fwidth(p), vec2(1e-5)), h = abs(mod(p + ${G(Q.alle / 2)}, ${G(Q.alle)}) - ${G(Q.alle / 2)}); ${nr === 28 ? 'bool quer = h.x < h.y; float e = min(h.x, h.y), l = quer ? p.y : p.x, we = quer ? w.x : w.y, wl = quer ? w.y : w.x;' : 'float e = h.y, l = p.x, we = w.y, wl = w.x;'} float innen = clamp((${G(Q.band)} - e) / we + 0.5, 0.0, 1.0), stoss = abs(fract(l) - 0.5) - 0.5;
      float rand = deckung(vec2(abs(e - ${G(Q.band)})), vec2(we), ${G(Q.fuge)}).x, naht = deckung(vec2(-stoss), vec2(wl), ${G(Q.fuge)}).x * step(wl, 0.6); ${nr === 27 ? 'naht = max(naht, deckung(vec2(e), vec2(we), 0.02).x * 0.9);' : ''} f = max(mix(f, naht, innen), rand); band = mix(1.0, ${nr === 28 ? '1.28' : '0.74'} * (0.92 + 0.16 * zufall(vec2(floor(l), floor((quer27 + 3.0) / 6.0)))), innen); bKipp *= 1.0 - innen; t = mix(t, vec2(0.5), innen); }
    float g = dot(bFarbe.rgb, vec3(0.2126, 0.7152, 0.0722)); bFarbe.rgb = mix(vec3(g), bFarbe.rgb, ${G(satt)}) * ${nr === 27 ? 'mix(0.85, 1.15, t.x) * mix(vec3(0.97, 1.0, 1.03), vec3(1.05, 1.0, 0.92), t.y)' : 'mix(0.88, 1.12, t.x) * mix(vec3(0.98, 1.0, 1.02), vec3(1.03, 1.0, 0.95), t.y)'} * band * mix(1.0, 0.3, f); }
  diffuseColor *= bFarbe;
  diffuseColor.rgb *= mix(1.0, wolke(vOrt.xz), 0.85);`.replace('quer27', nr === 28 ? '(quer ? p.x : p.y)' : 'p.y') : '';
    const bild = platten || `vec2 bX = dFdx(vMapUv), bY = dFdy(vMapUv), bA, bB; float bM; streu(vMapUv, vec4(${R.map(G).join(', ')}), vOrt.xz, bA, bB, bM);
  vec4 bFarbe = textureGrad(map, bA, bX, bY);${R[3] === 3 ? (fine ? ' if (bM > 0.0) bFarbe = mix(bFarbe, textureGrad(map, bB, bX, bY), bM);' : ' bM = 0.0;') : ''}
  float bL = 0.0; vec2 bC = vec2(0.0), bCX = vec2(0.0), bCY = vec2(0.0);
  ${bahn && kind === 2 ? `{ float W = 2.0 * vRoad.y, q = vRoad.x * W, B = W < 2.35 ? 1.0 : 2.0, lo = (W - B) * 0.5; vec2 p = vec2(q - lo, vMapUv.y * ${G(S0)}) * 0.5, e; float t; bCX = dFdx(p); bCY = dFdy(p); if (q > lo && q < lo + B) { bL = 1.0; streu(p, vec4(2.0, 2.0, 0.0, 1.0), vOrt.xz, bC, e, t); bFarbe = textureGrad(uBahn, bC, bCX, bCY); float g = dot(bFarbe.rgb, vec3(0.2126, 0.7152, 0.0722)); bFarbe.rgb = mix(vec3(g), bFarbe.rgb, 0.45) * 1.35; } }` : ''}
  ${nr === 5 ? /* Getretene Wege wirken aus Augenhöhe sonst wie glatter Sand: helle Steinchen, dunkle Erde */ `{ float g = dot(bFarbe.rgb, vec3(0.2126, 0.7152, 0.0722)); bFarbe.rgb *= pow(clamp(g / ${G(hell)}, 0.2, 4.0), 0.7); }` : ''}
  ${asphalt || erde ? '' : `if (bL < 0.5) { float g = dot(bFarbe.rgb, vec3(0.2126, 0.7152, 0.0722)); bFarbe.g = min(bFarbe.g, max(bFarbe.r, bFarbe.b)); // Fugen in Städten sind grau vom Straßenstaub, nicht grün
    bFarbe.rgb = mix(vec3(g), bFarbe.rgb, ${G(satt)} * smoothstep(${G(hell * .12)}, ${G(hell * .6)}, g) * 0.75 + ${G(satt * .25)});${kon === 1 ? '' : ` bFarbe.rgb *= pow(clamp(g / ${G(hell)}, 0.05, 4.0), ${G(kon - 1)});`} }`}
  diffuseColor *= bFarbe; { ${muster} }
  diffuseColor.rgb *= mix(1.0, wolke(vOrt.xz), ${asphalt ? '0.55' : '0.85'});
  ${asphalt && fine ? /* Splitt im Asphalt: einzelne helle und dunkle Körner von 7 bis 12 mm, nur nah an der Kamera, sonst wirkt die Fahrbahn wie gestrichen */ `{ vec2 q = vOrt.xz * 85.0 + 4096.0; float w = max(fwidth(q.x), fwidth(q.y)), k = 1.0 - smoothstep(0.35, 1.6, w); if (k > 0.0) { float z = zufall(floor(q + 0.35 * vec2(rausch(q * 0.7), rausch(q.yx * 0.7)))); diffuseColor.rgb *= 1.0 + k * (z > 0.86 ? 0.42 * (z - 0.86) / 0.14 + 0.1 : 0.22 * z - 0.17); } }` : ''}
  ${BORD.includes(nr) ? `{ float f = abs(fract(vRoad.y) - 0.5), w = fwidth(vRoad.y); diffuseColor.rgb *= 1.0 - 0.55 * smoothstep(0.492 - w, 0.498, f) * clamp(1.0 - w * 6.0, 0.0, 1.0);
    diffuseColor.rgb *= 0.9 + 0.2 * zufall(vec2(floor(vRoad.y), 5.0)); ${nr === 18 ? 'float s = step(0.5, fract(vRoad.y / 2.0)), ab = smoothstep(0.35, 0.7, rausch(vOrt.xz * 9.0 + vOrt.y * 7.0) * 0.6 + rausch(vOrt.xz * 1.7) * 0.5); diffuseColor.rgb = mix(mix(vec3(0.045), vec3(0.62, 0.61, 0.56), s), diffuseColor.rgb, ab * 0.75);' : nr === 19 ? 'if (vRoad.x < 0.5) diffuseColor.rgb = mix(vec3(0.13, 0.125, 0.12), vec3(0.16, 0.085, 0.05), smoothstep(0.5, 0.85, rausch(vOrt.xz * 3.1)) * 0.7);' : ''} }` : ''}
  ${kind === 0 && asphalt ? 'if (vRoad.z < -1.5) { vec2 w = fwidth(vOrt.xz); diffuseColor.rgb *= flicken(vOrt.xz, w.x + w.y); }' : ''}
  ${kind === 0 && !asphalt && nr !== 15 && nr !== 31 ? `if (vRoad.z < -1.5) { vec2 p = vMapUv * ${G(S0)}, f = abs(mod(p + 3.0, 6.0) - 3.0), w = fwidth(p); float e = min(f.x, f.y), k = min(w.x + w.y, 1.0), band = 1.0 - smoothstep(0.2, 0.201 + k * 0.5, e), fuge = (1.0 - smoothstep(0.004, 0.012 + k, abs(e - 0.2))) * clamp(1.0 - k * 9.0, 0.0, 1.0); diffuseColor.rgb *= mix(0.95 + 0.1 * zufall(mod(floor((p + 0.0) / 6.0), 40.0)), ${[4, 3, 16, 29].includes(nr) ? '1.3' : '0.72'}, band) * (1.0 - 0.45 * fuge); }` : ''}`;
    const relief = ShaderChunk.normal_fragment_maps.replaceAll('texture2D( normalMap, vNormalMapUv )', `${Q ? '(' : ''}(bL > 0.5 ? ${bahn ? 'textureGrad(uBahnN, bC, bCX, bCY)' : 'vec4(0.5, 0.5, 1.0, 1.0)'} : mix(textureGrad(normalMap, bA, bX, bY), textureGrad(normalMap, bB, bX, bY), bM))${Q ? ' + vec4(bKipp * 0.2, 0.0, 0.0))' : ''}`);
    m.onBeforeCompile = sh => { const big = tier >= 2; if (!marks || marksBig !== big) { marks?.dispose(); marks = marksTexture(o.yellow, big, ani); marksBig = big; } wear ??= wearTexture(ani);
      Object.assign(sh.uniforms, { uMarks: { value: marks }, uWear: { value: wear }, uWegton: WEGTON, ...(bahn ? { uBahn: { value: load(bahn + (fine ? '' : '_k'), 2, true) }, ...(fine ? { uBahnN: { value: load(bahn + '_n', 2, false) } } : {}) } : {}) });
      sh.vertexShader = 'attribute vec4 road; varying vec4 vRoad; varying vec3 vOrt;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoad = road; vOrt = (modelMatrix * vec4(position, 1.0)).xyz;');
      sh.fragmentShader = 'uniform sampler2D uMarks; uniform sampler2D uWear; uniform vec3 uWegton; varying vec4 vRoad; varying vec3 vOrt;' + (bahn ? 'uniform sampler2D uBahn; uniform sampler2D uBahnN;' : '') + STREU + (Q ? VERLEGE : '') + '\n' + (plain ? sh.fragmentShader : sh.fragmentShader.replace('#include <map_fragment>', bild).replace('#include <normal_fragment_maps>', fine ? relief : '#include <normal_fragment_maps>')).replace('#include <color_fragment>', `#include <color_fragment>
{ ${nr === SPUR ? `// Spur im Sand: ein Faktor auf den Boden darunter, in der Mitte festgetreten, etwas dunkler und grauer als loser Sand (in Fotos gemessen), am Rand lose Steinchen. Keine eigene Farbe, keine eigene Kante
  vec2 o = vOrt.xz; float e = min(vRoad.x, 1.0 - vRoad.x) * 2.0, halb = halbeBreite(vRoad.x, o), zack = (rausch(o * 1.1) - 0.5) * 0.55 + (rausch(o * 4.3) - 0.5) * 0.25 - 0.1, kern = smoothstep(0.0, 0.8, e + zack);
  if (vRoad.z < -5.0) kern *= 1.0 - smoothstep(0.0, 0.8, 1.0 - min(vRoad.y, vRoad.w - vRoad.y) / halb + zack); // Enden: hier übernimmt die Kappe
  kern *= 1.0 - smoothstep(110.0, 300.0, distance(cameraPosition, vOrt));
  float g = dot(bFarbe.rgb, vec3(0.2126, 0.7152, 0.0722)) / ${G(hell)}, rinne = halb > 1.35 && halb < 2.4 ? /* zwei Radspuren gibt es nur auf Fahrwegen, nicht auf breiten Plätzen */ exp(-pow((abs(vRoad.x - 0.5) - 0.28) / 0.08, 2.0)) : 0.0;
  vec3 f = uWegton * mix(1.0, clamp(g, 0.35, 1.7), 0.55) * (1.0 + 0.2 * (rausch(o * 3.1) - 0.5) + 0.2 * (rausch(o * 8.7) - 0.5) - 0.14 * rinne); f *= 1.0 - 0.08 * smoothstep(0.05, 0.3, kern) * (1.0 - smoothstep(0.35, 0.85, kern));
  diffuseColor = vec4(mix(vec3(1.0), f, kern), 1.0);`
        : sandig ? `vec2 o = vOrt.xz; float e = min(vRoad.x, 1.0 - vRoad.x) * 2.0, halb = halbeBreite(vRoad.x, o), staub = clamp(vRoad.w, 0.0, 1.0), n = rausch(o * 0.31) * 0.55 + rausch(o * 1.3 + 7.0) * 0.3 + rausch(o * 5.1) * 0.15;
  diffuseColor.rgb *= mix(vec3(1.0), texture2D(uWear, vec2(vRoad.x, vRoad.y / 48.0)).rgb * 2.0, ${asphalt ? '0.8' : '0.0'});
  if (vRoad.z > -0.5) { vec4 m = texture2D(uMarks, vec2(vRoad.y / 12.0, (floor(vRoad.z + 0.5) + clamp(vRoad.x, 0.015, 0.985)) / ${ROWS}.0)); diffuseColor.rgb = mix(diffuseColor.rgb, m.rgb, m.a * (0.35 + 0.4 * rausch(o * 0.9 + 3.0))); }
  // Sand vom Rand her, in Buchten verschieden tief, dazu einzelne Zungen quer über den Weg und ein dünner Schleier. Der Belag wird dort durchsichtig, zu sehen ist der echte Boden
  float tief = min(mix(0.05, 1.8, smoothstep(0.25, 0.8, n)) * staub, 0.65 * halb), zunge = smoothstep(0.6, 0.86, rausch(o * vec2(0.085, 0.15) + 31.0)) * (0.55 + 0.45 * rausch(o * 2.7));
  diffuseColor.a *= smoothstep(0.0, 0.35, e * halb - tief) * (1.0 - 0.75 * staub * zunge) * (1.0 - 0.16 * staub);
  ${asphalt ? '' : `diffuseColor.a *= mix(1.0, smoothstep(${G(hell * .3)}, ${G(hell * .75)}, dot(bFarbe.rgb, vec3(0.2126, 0.7152, 0.0722))), 0.75);`}`
        : kind === 1 ? `float e = min(vRoad.x, 1.0 - vRoad.x) * 2.0, n = ${plain ? '0.5' : 'texture2D(map, vMapUv * 0.23).g * 3.2'};
  // weicher, ausgefranster Rand; bei Feldwegen wächst in der Mitte Gras durch
  diffuseColor.a *= smoothstep(0.0, 0.62, e + (n - 0.5) * 0.55) * (1.0 - vRoad.w * 0.62 * smoothstep(0.72, 0.95, e + (n - 0.5) * 0.3));`
        : `diffuseColor.rgb *= mix(vec3(1.0), texture2D(uWear, vec2(vRoad.x, vRoad.y / 48.0)).rgb * 2.0, vRoad.w);
  if (vRoad.z > -0.5) { float mR = floor(vRoad.z + 0.5), mQ = vRoad.x; /* Rinne in der Mitte: 38 cm breit, wie breit die Gasse auch ist (im Bild 13 % der Reihe) */ if (mR == 14.0) mQ = 0.5 + (vRoad.x - 0.5) * 2.0 * halbeBreite(vRoad.x, vOrt.xz) / ${G(RINNE / .13)}; vec4 m = texture2D(uMarks, vec2(vRoad.y / 12.0, (mR + clamp(mQ, 0.015, 0.985)) / ${ROWS}.0)); diffuseColor.rgb = mix(diffuseColor.rgb, m.rgb, m.a); }`} }`);
    };
    m.customProgramCacheKey = () => 'strasse' + kind + (plain ? 'p' : '') + (plain ? '' : ':' + nr) + (fine ? 'f' : ''); return mat; };
  const make = (mat: number, kind: Kind): Material => {
    // Die Spur malt nicht, sie multipliziert: Ergebnis = 2 x Faktor/2 x Boden. Licht, Schatten und Farbe kommen vom Boden darunter
    if (mat === SPUR) { const m = new MeshBasicMaterial({ side: DoubleSide, map: load(BILD[mat].farbe + (tier >= 2 ? '' : '_k'), SIZE[mat], true), transparent: true, depthWrite: false, fog: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -2, blending: CustomBlending, blendEquation: AddEquation, blendSrc: DstColorFactor, blendDst: SrcColorFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: OneFactor }); own.push(m); paint(m, 1, false, SPUR);
      const vorher = m.onBeforeCompile; m.onBeforeCompile = (sh, r) => { vorher.call(m, sh, r); /* Schreibt die Karte gleich fertige Bildschirmfarben, gilt der Faktor im Helligkeitsmaß des Bildschirms */ sh.fragmentShader = sh.fragmentShader.replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '').replace('#include <opaque_fragment>', 'float direkt = step(0.6, linearToOutputTexel(vec4(0.5, 0.5, 0.5, 1.0)).r); gl_FragColor = vec4(mix(diffuseColor.rgb, pow(max(diffuseColor.rgb, 0.0), vec3(0.4545)), direkt) * 0.5, 1.0);'); }; return m; }
    const { farbe: name, gross = '', relief = name } = /* Kern: gleiche mittlere Farbe wie kies */ mat === 5 && o.feinkies ? { farbe: 'kies_fein' } as (typeof BILD)[number] : BILD[mat], fine = tier >= 2, steel = mat === 9, k = BRIGHT[mat], common = { vertexColors: true, side: DoubleSide, color: steel ? new Color('#8b8a87') : new Color(k, k, k), map: steel ? null : load(name + (fine ? gross : '_k'), SIZE[mat], true), transparent: kind === 1, /** Wege mit weichem Rand liegen übereinander und wachsen zusammen, deshalb verdeckt keiner den anderen */ depthWrite: kind !== 3 && kind !== 1, alphaTest: kind === 1 ? .01 : 0, polygonOffset: kind !== 2, /* Nur ein fester, winziger Versatz. Ein neigungsabhängiger (Factor) schiebt flach gesehene Flächen um Meter nach vorn, je Dreieck verschieden weit, und der Eckenschatten macht daraus dunkle Flecken auf der Straße */ polygonOffsetFactor: 0, polygonOffsetUnits: kind === 3 ? -8 : steel ? -3 : -2 };
    const m = fine ? new MeshStandardMaterial({ ...common, roughness: ROUGH[mat], metalness: steel ? .2 : 0, ...(steel ? {} : { normalMap: load(relief + '_n', SIZE[mat], false), normalScale: new Vector2(.9, .9) }) }) : new MeshLambertMaterial(common);
    own.push(m); return steel ? m : paint(m, kind === 3 ? 0 : kind, false, mat);
  };
  /* NY2: Belag 21 (Rio, Macau, Lissabon) merken, damit das Band der Strecke dort sein Wellenmuster bekommt (WELLE in worldlook.ts) */ const welle = (mat: number, m: Material) => { const t = (m as MeshLambertMaterial).map; if (mat === 21 && t) t.userData.welle = 1; return m; };
  const L: RoadLook = {
    mat: (mat, kind) => { const key = mat + ':' + kind + ':' + (tier >= 2 ? 'f' : 'k'); let m = mats.get(key); if (!m) mats.set(key, m = welle(mat, make(mat, kind))); return m; },
    order: (mat, kind) => kind === 3 ? 40 : kind === 2 ? 0 : kind === 1 ? -9 + ORDER.indexOf(mat) * .1 : 1 + ORDER.indexOf(mat),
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

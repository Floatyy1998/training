// Aussehen der 3D-Welt: fotografierter Himmel, der auch das Licht liefert, und Fototexturen für Boden, Straße, Wände und Dächer (Poly Haven und ambientCG, alle CC0)
import { weltdatei } from './weltquelle.ts';
import { MIRROR } from './mirror';
import { zahlenFrei } from './worldfrei';
import { BERGBODEN } from './worldbergboden.ts'; // Berg:
import { SOIL_GLSL, type Ground } from './worldground';
import { DUERR, KALKWEG, FELS_LICHT, type Felslook } from './worldfels3';
import { CanvasTexture, ClampToEdgeWrapping, Color, DataArrayTexture, EquirectangularReflectionMapping, LinearFilter, LinearMipmapLinearFilter, PMREMGenerator, RepeatWrapping, RGFormat, SRGBColorSpace, Texture, TextureLoader, Vector3, Vector4, type Material, type WebGLRenderer } from 'three';
import { Bildlader, gleich, stapelbild } from './bildlader';
import { flaeche, rohbild, sicher } from './ersatzbild.ts';

/** Zeit in Sekunden für alles, was sich von selbst bewegt: Wind, Wolkenschatten, Wasser, Vögel */
export const CLOCK = { value: 0 };
/** Pflaster der Gegend: Foto und Relief des Belags, den auch das Straßennetz für Plätze nimmt. k: 1 durch die Größe in Metern, dann die Farbe. on: erst 1, wenn das Foto da ist. rau: 1, wenn es ein Relief gibt. Gilt für Boden, Rand und Weg zugleich, damit nirgends eine Naht entsteht */
export const PLATZ = { tex: { value: null as Texture | null }, norm: { value: null as Texture | null }, k: { value: new Vector4(.33, 1, 1, 1) }, on: { value: 0 }, rau: { value: 0 }, /** Boden: Stein der Plätze auf Stufe 0 (Bild in norm, weil es dort kein Relief gibt): x Maßstab, dann Farbe; x 0: aus. welle: mit Wellenmuster */ s: { value: new Vector4(0, 1, 1, 1) }, welle: { value: 0 } };
/** Wo die Sonne im Himmelsbild steht, als Anteil der Breite */
const SUN_U = .598;
/** Die fünf alten Bodenfotos liegen in einem Stapel (uErde) und belegen so im Shader nur einen der 16 Bildplätze. Ebene 0: Fels, der auch Flecken und Wolkenschatten macht, 1: Pflaster, 2: Gras, 3: Sand, 4: Schnee */
const ERDE = ['rock', 'paved', 'grass', 'sand', 'snow'] as const;
const COLOR = ['asphalt', 'plaster', 'roof', 'stone', 'wall', 'brick', 'concrete'] as const, NORMAL = ['asphalt_n', 'roof_n', 'stone_n', 'wall_n', 'brick_n', 'concrete_n'] as const, FACADES = 0; // hohe Häuser kommen jetzt aus dem Bausatz hochhaus
export type Look = { /** Mit `spaet`: lädt Foto und Relief dieser Oberflächen nach. Ein zweiter Aufruf wartet auf denselben Ladevorgang */ lade: (name: typeof COLOR[number]) => Promise<unknown>; /** Bodenfotos als Stapel, Reihenfolge wie ERDE */ erde: DataArrayTexture; /** Einzelne Fotos. Die aus ERDE gibt es nur mit eigenem Himmelsbild (Werkstätten), in der Welt steht dafür der Beton */ map: Record<typeof COLOR[number] | typeof ERDE[number], Texture>; normal: Record<typeof NORMAL[number], Texture> | null; /** Fotofassaden hoher Häuser: Farbe, auf starken Geräten auch Relief und Glanz (Grün: Rauheit, Blau: Metall) */ facade: { map: Texture; normal: Texture | null; orm: Texture | null }[]; sky: Texture; /** Drehung der Himmelskugel, damit die Sonne im Bild zum Licht passt */ skyTurn: number; env: Texture | null; haze: Color; /** Boden mit Fotos, Relief und Schnee (worldground.ts). Wer ihn hier einträgt, bevor er Materialien baut, bekommt ihn in Boden, Rand und Fahrbahn */ soil?: Ground | null; /** Gestein der Gegend für steile Hänge und Felsnetze (worldfels3.ts), einzutragen wie soil */ fels?: Felslook | null; free: () => void };

/** spaet: nur das Foto der Fahrbahn gleich laden, alle anderen Oberflächen erst mit `lade`, wenn eine Kachel sie braucht. sun: Richtung zur Sonne für das eigene Himmelsbild. null: Himmel und Licht kommen von woanders (worldsky.ts), dann wird hier kein Himmelsbild geladen */
export async function look(gl: WebGLRenderer, sun: Vector3 | null, strong: boolean, spaet = false): Promise<Look> {
  const base = weltdatei('world/'), L = new TextureLoader(), PL = new Bildlader(), /* Schwache Geräte bekommen alle Fotos in halber Größe */ halb = strong ? '' : '_k', ani = Math.min(16, gl.capabilities.getMaxAnisotropy()), all: Texture[] = [];
  const get = async (name: string, color: boolean) => { const t = await (strong ? PL.sicher(base + name + '.webp', { farbe: color }) : sicher(base + name + halb + '.webp', u => L.loadAsync(u), f => new CanvasTexture(flaeche(f)) as Texture)); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = ani; if (color) t.colorSpace = SRGBColorSpace; all.push(t); return t; };
  const offen = new Map<string, () => Promise<unknown>>(), geholt = new Map<string, Promise<unknown>>(), lade = (n: string) => { let p = geholt.get(n); if (!p) geholt.set(n, p = Promise.all([n, n + '_n'].map(q => offen.get(q)?.()))); return p; };
  /** Leeres Bild, das `lade` füllt */ const leer = (name: string, color: boolean) => { const t = PL.leer(); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = ani; if (color) t.colorSpace = SRGBColorSpace; all.push(t); offen.set(name, () => PL.sicher(base + name + halb + '.webp', { farbe: color }).then(q => { gleich(t, q); q.dispose(); })); return t; }, hol = (name: string, color: boolean) => spaet && !name.startsWith('asphalt') ? leer(name, color) : get(name, color);
  // Zeichnet worldground.ts den Boden, bleiben Gras, Sand und Schnee liegen, und statt des Pflasters genügt das kleine Schneebild. Das spart gut ein Megabyte beim Laden
  const stapel = async (namen: readonly string[], K = strong ? 1024 : 512) => { const g = new OffscreenCanvas(K, K).getContext('2d', { willReadFrequently: true })!, data = new Uint8Array(K * K * 4 * namen.length); (await Promise.all(namen.map(n => rohbild(base + n + halb + '.webp', { colorSpaceConversion: 'none', imageOrientation: 'flipY' })))).forEach((b, i) => { g.drawImage(b, 0, 0, K, K); b.close(); data.set(g.getImageData(0, 0, K, K).data, i * K * K * 4); });
    const fest = await stapelbild(data, K, namen.length); if (fest) { fest.wrapS = fest.wrapT = RepeatWrapping; fest.anisotropy = ani; fest.colorSpace = SRGBColorSpace; all.push(fest); return fest as unknown as DataArrayTexture; }
    const t = new DataArrayTexture(data, K, K, namen.length); t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = ani; t.colorSpace = SRGBColorSpace; t.needsUpdate = true; all.push(t); return zahlenFrei(t); };
  const big = strong && gl.capabilities.maxTextureSize >= 8192;
  // Auf schwachen Geräten reichen die Fassaden in halber Größe
  const small = async (name: string) => { const t = await get(name, true); if (strong) return t; const c = document.createElement('canvas'); c.width = c.height = 512; c.getContext('2d')!.drawImage(t.image as HTMLImageElement, 0, 0, 512, 512); const s = new CanvasTexture(c); s.wrapS = s.wrapT = RepeatWrapping; s.anisotropy = ani; s.colorSpace = SRGBColorSpace; t.dispose(); all.push(s); return s as Texture; };
  const [erde, maps, normals, sky, facade] = await Promise.all([stapel(sun ? ERDE : ['rock', 'snow']), Promise.all([...COLOR, ...sun ? ERDE : []].map(n => hol(n, true))), strong ? Promise.all(NORMAL.map(n => hol(n, false))) : null, sun ? L.loadAsync(base + (big ? 'sky-8k' : 'sky-4k') + '.webp') : null, Promise.all(Array.from({ length: FACADES }, async (_, i) => { const [map, normal, orm] = await Promise.all([small('f' + i), strong ? get('f' + i + '_n', false) : null, strong ? get('f' + i + '_o', false) : null]); return { map, normal, orm }; }))]);
  const map = Object.fromEntries([...COLOR, ...ERDE].map((n, i) => [n, maps[i] ?? maps[COLOR.indexOf('concrete')]])) as Look['map'], normal = normals ? Object.fromEntries(NORMAL.map((n, i) => [n, normals[i]])) as NonNullable<Look['normal']> : null;
  if (!sky || !sun) { const none = new Texture(); all.push(none); return { lade, erde, map, normal, facade, sky: none, skyTurn: 0, env: null, haze: new Color(.6, .68, .78), free: () => all.forEach(t => t.dispose()) }; }
  // Das Himmelsbild zeigt nur die obere Hälfte. Unter dem Horizont wiederholt sich dessen letzte Zeile
  sky.colorSpace = SRGBColorSpace; sky.wrapS = RepeatWrapping; sky.wrapT = ClampToEdgeWrapping; sky.repeat.set(1, 2); sky.offset.set(0, -1); sky.generateMipmaps = false; sky.minFilter = LinearFilter; all.push(sky);
  const img = sky.image as HTMLImageElement, one = document.createElement('canvas'); one.width = one.height = 1; const g1 = one.getContext('2d', { willReadFrequently: true })!; g1.drawImage(img, 0, img.height * .93, img.width, img.height * .07, 0, 0, 1, 1);
  const px = g1.getImageData(0, 0, 1, 1).data, haze = new Color().setRGB(px[0] / 255, px[1] / 255, px[2] / 255, SRGBColorSpace);
  let env: Texture | null = null;
  if (strong) {
    // Rundbild fürs Licht: oben der Himmel, unten ein dunklerer Boden. Die Sonne steht dort, wo auch das Licht herkommt
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d')!, shift = (((Math.atan2(sun.z, sun.x) / (2 * Math.PI) + .5 - SUN_U) % 1) + 1) % 1 * 1024;
    g.drawImage(img, shift, 0, 1024, 256); g.drawImage(img, shift - 1024, 0, 1024, 256);
    const low = g.createLinearGradient(0, 256, 0, 512); low.addColorStop(0, '#' + haze.getHexString()); low.addColorStop(.12, '#7b7d68'); low.addColorStop(1, '#4d5040'); g.fillStyle = low; g.fillRect(0, 256, 1024, 256);
    const flat = new CanvasTexture(c); flat.colorSpace = SRGBColorSpace; flat.mapping = EquirectangularReflectionMapping; const pm = new PMREMGenerator(gl); env = pm.fromEquirectangular(flat).texture; pm.dispose(); flat.dispose(); all.push(env);
  }
  return { lade, erde, map, normal, facade, sky, skyTurn: Math.atan2(sun.z, -sun.x) - SUN_U * 2 * Math.PI, env, haze, free: () => all.forEach(t => t.dispose()) };
}

type Hooked = Material & { onBeforeCompile: Material['onBeforeCompile']; customProgramCacheKey: () => string };
/** Schatten im Luftbild leuchtet der blaue Himmel aus: auf der Wiese lagen sie wie Pfützen. Wo die Karte kein Wasser kennt, ist nichts am Boden blau. Dunkle blaue Stellen bekommen Farbton und fast die Helligkeit ihrer Umgebung (kleine Stufe desselben Bildes), helle nur einen neutralen Ton */
const ENTBLAUT = `#if defined(EXACT) && defined(USE_MAP)
vec3 entblaut(vec3 c, float wm, vec2 uv) {
  float blau = smoothstep(0.92, 1.12, c.b / max(max(c.r, c.g), 0.0001)) * (1.0 - smoothstep(0.08, 0.3, wm));
  if (blau < 0.01) return c;
  float l = dot(c, vec3(0.3, 0.59, 0.11)), stufe = max(0.0, log2(float(textureSize(map, 0).x)) - 5.0);
  vec3 um = textureLod(map, uv, stufe).rgb; um.b = min(um.b, max(um.r, um.g) * 0.86); float lu = max(dot(um, vec3(0.3, 0.59, 0.11)), 0.004);
  vec3 hell = vec3(max(c.r, c.g * 0.96), c.g, min(c.b, c.g * 0.93)), schatten = um * clamp(mix(l / lu, 1.0, 0.72), 0.3, 1.1);
  return mix(c, mix(schatten, hell, smoothstep(0.09, 0.24, l)), blau);
}
#endif`;
const DET = `
uniform sampler2D uMirrorTex; uniform mat4 uMirror; uniform float uMirrorOn; uniform float uMirrorY; uniform vec3 uSun;
uniform highp sampler2DArray uErde; uniform float uTime; uniform float uNass; uniform float uDuerr;
#define fels2D(p) texture(uErde, vec3(p, 0.0))
#define pflaster2D(p) texture(uErde, vec3(p, 1.0))
varying vec3 vW; varying vec3 vWN; float wetK = 0.0, wetM = 0.0, bachM = 0.0;
#ifdef SOIL_ON
Soil gSoil;
#endif
// Pflaster der Gegend, nach Metern in der Welt ausgerichtet. Große Flecken brechen die Wiederholung
uniform sampler2D uPlatz; uniform sampler2D uPlatzN; uniform vec4 uPlatzK; uniform float uPlatzOn; uniform float uPlatzR; uniform vec4 uPlatzS; uniform float uPlatzW; float platzK = 0.0;
// Große Pflasterflächen sind nie aus einem Guss: hier und da ein neu verlegtes Feld mit eigenem Ton und Versatz, dazu breite helle und dunkle Stellen
float wurf(vec2 c) { return fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453); }
vec3 feld(vec2 p) { vec2 m = p / vec2(8.6, 6.4) + vec2(0.0, 0.37 * floor(p.x / 8.6)), c = floor(m), f = fract(m); float h = wurf(c); if (h < 0.9) return vec3(0.0, 0.0, 1.0); vec2 lo = vec2(wurf(c + 3.1), wurf(c + 7.7)) * 0.35, hi = 1.0 - vec2(wurf(c + 1.3), wurf(c + 5.9)) * 0.35; if (any(lessThan(f, lo)) || any(greaterThan(f, hi))) return vec3(0.0, 0.0, 1.0); return vec3(wurf(c + 11.0), wurf(c + 13.0), h > 0.96 ? 1.12 : 0.84); }
vec3 platz(vec2 p) { float a = fels2D(p * 0.017).g / 0.2158, b = fels2D(p * 0.13 + 0.3).g / 0.2158; vec2 u = p * uPlatzK.x; vec3 f = feld(p); f.z = mix(f.z, 1.0, smoothstep(25.0, 70.0, distance(vW, cameraPosition))); return textureGrad(uPlatz, u + f.xy, dFdx(u), dFdy(u)).rgb * f.z * uPlatzK.yzw * mix(1.0, clamp(a, 0.6, 1.35), 0.34) * mix(1.0, clamp(b, 0.6, 1.3), 0.16); }
// Boden: Auf Stufe 0 fehlen die Plätze des Straßennetzes. k: Anteil ihres Steins am Boden
vec3 platzS(vec2 p, float k) { vec3 c = platz(p); if (uPlatzS.x <= 0.0 || k < 0.003) return c; vec2 u = p * uPlatzS.x; vec3 s = textureGrad(uPlatzN, u, dFdx(u), dFdy(u)).rgb * uPlatzS.yzw * mix(1.0, clamp(fels2D(p * 0.017).g / 0.2158, 0.6, 1.35), 0.34);
  if (uPlatzW > 0.5) { float q = abs(fract((p.x + 0.62 * sin(p.y * 1.2566)) / 2.8) - 0.5) * 2.8, w = 0.012 + fwidth(q); s *= mix(1.0, mix(1.0, 0.13, smoothstep(-w, w, q - 0.7)), 1.0 - smoothstep(0.5, 1.6, w)); } return mix(c, s, k); }
vec3 platzN(vec2 p, vec3 up) { vec2 u = p * uPlatzK.x, n = textureGrad(uPlatzN, u + feld(p).xy, dFdx(u), dFdy(u)).xy * 2.0 - 1.0; return normalize(up + vec3(n.x, 0.0, n.y) * 0.9 * uPlatzR); }
// Wolkenschatten: große weiche Flecken, die langsam über das Land ziehen
float cloudK(vec2 p) { float a = fels2D(p * 0.00013 + uTime * vec2(0.0016, 0.0007)).g, b = fels2D(p * 0.00005 - uTime * vec2(0.0004, 0.0009)).g; return mix(0.76, 1.05, smoothstep(0.13, 0.27, a * 0.6 + b * 0.4)); }
// Die Bodenbilder sind im Mittel grau. So bleibt die Farbe des Geländes, und das Foto bringt nur die Struktur
float nearK = 1.0;
vec3 det(float t, vec2 p) { vec3 a = mix(vec3(1.0), texture(uErde, vec3(p * 0.29, t)).rgb / 0.2158, 0.3 + 0.55 * nearK);
#ifdef FINE
  a *= mix(vec3(1.0), texture(uErde, vec3(p * 0.031 + 0.37, t)).rgb / 0.2158, 0.3);
#endif
  return min(a, vec3(3.0)); }
vec3 earth(vec3 c, float wm) {
  // Weißabgleich: Luftbilder haben oft einen Stich ins Violette oder Türkise. Grauer Boden ist grau, Wiesen sind grün
  c.rb -= max(0.0, min(c.r, c.b) - c.g) * 0.85;
  float gr = smoothstep(1.0, 1.25, c.g / max(max(c.r, c.b), 0.0001)), l0 = dot(c, vec3(0.3, 0.59, 0.11)), s0 = (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / max(max(c.r, max(c.g, c.b)), 0.001);
  c.r = mix(c.r, max(c.r, c.g * 0.6), gr * 0.8); c.b = mix(c.b, min(c.b, c.g * 0.44), gr * 0.8);
  // Luftbilder zeigen Wiesen unter Wolken und Bäumen fast schwarz, so dunkel ist kein Gras
  float gn = smoothstep(0.96, 1.05, c.g / max(max(c.r, c.b), 0.0001));
#ifdef SOIL_ON
  // Kern K: dunkles Grün in der Ferne ist Wald, keine Wiese. Der Ton kommt dann aus dem Luftbild statt aus dem Wiesenfoto, nah wie fern gleich, damit an der Kachelgrenze nichts springt
  float waldF = gn * smoothstep(300.0, 750.0, distance(vW, cameraPosition)) * (1.0 - smoothstep(0.035, 0.08, l0)) * (1.0 - smoothstep(0.05, 0.3, wm)) * 0.8; vec3 waldT = max(l0, 0.014) * vec3(0.92, 1.22, 0.6);
#endif
#ifdef EXACT
  { float hell = mix(1.0, pow(0.125 / clamp(l0, 0.012, 0.125), 0.65), gn * (1.0 - smoothstep(0.2, 0.5, wm)) * (1.0 - 0.9 * smoothstep(300.0, 750.0, distance(vW, cameraPosition)))); /* Kern K: nur nahe Wiesen aufhellen. Weiter weg wurde so jeder dunkle Waldhang zur hellgrünen Wiese (Heidelberg), und an der Grenze zur fernen Kachel, die nichts aufhellt, sprang der Ton */ c *= hell; l0 *= hell; }
#endif
  // Wasser bleibt, wie es ist: nur was kaum Farbe hat, wird zu warmem Grau
  c = mix(c, l0 * vec3(1.03, 1.0, 0.92), (1.0 - smoothstep(0.1, 0.24, s0)) * 0.8 * (1.0 - 0.7 * gn));
  float lum = dot(c, vec3(0.3, 0.59, 0.11)), hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), sat = (hi - lo) / max(hi, 0.001);
#ifdef EXACT
  wetM = wm; wetK = smoothstep(0.35, 0.65, wm);
#ifndef WATER
  // Bäche sind auf den Hang gemalt. Als Spiegel lägen sie dort wie weiße Tücher: hier ist es ein Bett aus nassen Steinen mit ausgefranstem Rand, darin ein schmaler Faden Wasser, der nur im Flachen glatt ist und am Hang schäumt
  float schaum = 0.0;
  if (bachM > 0.04) { wm = bachM; float n = fels2D(vW.xz * 0.31).g / 0.2158 - 1.0, bett = smoothstep(0.25, 0.6, wm + n * 0.4), faden = smoothstep(0.62, 1.0, wm + n * 0.6), hang = smoothstep(0.012, 0.12, 1.0 - vWN.y); vec2 ab = normalize(vWN.xz + vec2(0.0001, 0.0)), lauf = vec2(dot(vW.xz, vec2(-ab.y, ab.x)) * 1.9, dot(vW.xz, ab) * 0.4 - uTime * 0.55);
    schaum = faden * hang * smoothstep(0.92, 1.35, fels2D(lauf).g / 0.2158); wetK = faden * (1.0 - 0.85 * hang); wm = 0.0; c = mix(c, vec3(0.105, 0.1, 0.088) * (1.0 + 0.5 * n), bett * 0.9); }
#endif
  c = mix(c, c * 0.6, smoothstep(0.06, 0.35, wm) * (1.0 - wetK)); // nasser Rand am Ufer
#else
  wetK = smoothstep(0.03, 0.09, c.b - max(c.r, c.g));
#endif
#ifdef SOIL_ON
  // Fotos, Relief und Schnee je nach dem, was das Luftbild an dieser Stelle zeigt
  vec3 bodenN = normalize(vWN);
#ifdef FELS_ON
  float gruen = smoothstep(0.0, 0.03, c.g - max(c.r, c.b) * 0.97) * smoothstep(0.55, 0.68, bodenN.y);
  bodenN = normalize(bodenN + vec3(0.0, vFels.x > 0.5 ? 3.0 : 0.9 * gruen, 0.0)); // was auf Absätzen und am Fuß der Felsen liegt, ist der Boden der Gegend, nicht graues Geröll
#endif
  gSoil = soil(c, vW, bodenN, distance(vW, cameraPosition)); vec3 water = c, land = gSoil.albedo; land.g = mix(land.g, min(land.g, mix(land.b, land.r, 0.5)), uDuerr * (1.0 - smoothstep(0.0, 0.03, c.g - max(c.r, c.b))));
#ifdef FELS_ON
  felsen(land, gSoil, vW, normalize(vWN), distance(vW, cameraPosition), gruen);
#endif
  // Eine Wiese ist nie glatt: Büschel, Senken und Halme in drei Größen. Sonst wirkt der Hang hinter den gewachsenen Halmen wie Plastik
  { float wiese = smoothstep(1.02, 1.2, land.g / max(max(land.r, land.b), 0.0001)) * (1.0 - gSoil.snow), da = distance(vW, cameraPosition);
    if (wiese > 0.01) { float n1 = soilNoise(vW.xz * vec2(3.1, 2.3)), n2 = soilNoise(vW.xz * 0.62 + 17.0), n3 = soilNoise(vW.xz * 0.085 + 5.0), nah = 1.0 - smoothstep(25.0, 90.0, da), mittel = 1.0 - smoothstep(120.0, 420.0, da);
      float t = 0.93 + (n1 - 0.5) * 0.5 * nah + (n2 - 0.5) * 0.34 * mittel + (n3 - 0.5) * 0.24; land = mix(land, vec3(land.r * mix(1.0, 1.0 + 0.16 * n3, mittel), land.g, min(land.b, land.g * 0.46)) * t, wiese); } }
  land = mix(land, waldT, waldF * (1.0 - gSoil.snow));
#if defined(EXACT) && !defined(WATER)
  land = mix(land, vec3(0.5, 0.55, 0.56), schaum * 0.75);
#endif
#else
  nearK = 1.0 - smoothstep(90.0, 520.0, distance(vW, cameraPosition));
  float steep = 1.0 - smoothstep(0.60, 0.80, vWN.y), green = smoothstep(0.0, 0.05, c.g - max(c.r, c.b) * 0.97), white = smoothstep(0.5, 0.72, lum) * (1.0 - smoothstep(0.12, 0.32, sat)), dry = (1.0 - green) * smoothstep(1.15, 1.4, c.r / max(c.b, 0.001));
  float wR = steep, wS = white * (1.0 - steep * 0.5), wG = green * (1.0 - wR) * (1.0 - wS), wD = dry * (1.0 - wR) * (1.0 - wS) * (1.0 - wG), wP = max(0.0, 1.0 - wR - wS - wG - wD);
  vec2 p = vW.xz; vec3 d = vec3(0.0);
  if (wG > 0.003) d += wG * det(2.0, p); if (wR > 0.003) d += wR * det(0.0, p * 0.45 + vW.y * 0.1); if (wS > 0.003) d += wS * det(4.0, p * 0.7); if (wD > 0.003) d += wD * det(3.0, p * 0.55); if (wP > 0.003) d += wP * det(1.0, p * 0.8);
  d /= max(0.001, wG + wR + wS + wD + wP);
  // Steile Hänge sind Fels, auch wenn das Satellitenbild dort grün verwischt ist
  c = mix(c, vec3(lum) * vec3(1.04, 0.99, 0.92) + 0.03, steep * 0.7 * (1.0 - white));
  // Wiesen etwas frischer, als der Satellit sie sieht
  c = mix(c, (vec3(lum) + (c - lum) * 1.3) * vec3(0.95, 1.07, 0.86), wG * 0.8);
  vec3 water = c, land = c * d;
#endif
#ifdef EXACT
#ifdef FINE
  water = mix(vec3(0.05, 0.105, 0.095), vec3(0.012, 0.042, 0.058), smoothstep(0.62, 1.0, wm));
#else
  water = vec3(0.07, 0.2, 0.3);
#endif
#endif
#if defined(EXACT) && !defined(WATER)
  if (bachM > 0.04) water = land * vec3(0.5, 0.56, 0.54) + vec3(0.004, 0.008, 0.008); // klares flaches Wasser: man sieht die Steine darin
#endif
  return mix(land, water, wetK) * cloudK(vW.xz);
}
// Kleine Wellen aus sechs Wellenzügen, leicht verbogen, damit kein Muster entsteht
vec2 ripple(vec2 q, float t) {
  q += 1.6 * vec2(sin(q.y * 0.21 + t * 0.2), sin(q.x * 0.17 - t * 0.15)); vec2 n = vec2(0.0);
  n += vec2(0.80, 0.60) * cos(dot(q, vec2(0.80, 0.60)) * 1.9 + t * 1.6) * 0.9; n += vec2(-0.45, 0.89) * cos(dot(q, vec2(-0.45, 0.89)) * 2.7 - t * 1.9) * 0.7; n += vec2(0.98, -0.17) * cos(dot(q, vec2(0.98, -0.17)) * 4.3 + t * 2.4) * 0.5;
  n += vec2(0.28, 0.96) * cos(dot(q, vec2(0.28, 0.96)) * 6.1 + t * 2.9) * 0.4; n += vec2(-0.71, -0.71) * cos(dot(q, vec2(-0.71, -0.71)) * 9.7 - t * 3.6) * 0.28; n += vec2(0.6, -0.8) * cos(dot(q, vec2(0.6, -0.8)) * 14.3 + t * 4.4) * 0.2;
  return n;
}`;
/** Foto für Kies und Erde auf dem Band der Strecke: dasselbe wie im Straßennetz (Kachel 2 m) */
export const KIES: { value: Texture | null } = { value: null };
/** NY2: Wellenmosaik auf dem Band der Strecke. Auf Stufe 0 zeichnet nur dieses Band die Promenade von Copacabana, das Straßennetz mit seinem Muster (Belag 15 in worldroadlook.ts) fehlt dort. Lissabon hat denselben Stein, aber gelblich getönt und ohne Wellen */
const WELLE = { get value() { const k = PLATZ.k.value; return PLATZ.tex.value?.userData.welle && Math.abs(k.y - k.w) < .02 ? 1 : 0; } };
const PFLASTER = { uPlatz: PLATZ.tex, uPlatzN: PLATZ.norm, uPlatzK: PLATZ.k, uPlatzOn: PLATZ.on, uPlatzR: PLATZ.rau, uPlatzS: PLATZ.s, uPlatzW: PLATZ.welle };
/** pflaster: Maske der Kachel, wo der Boden gepflastert ist (nur 'nah'). fern: das Pflaster weicht ab etwa 60 m dem Bild darunter, für scharfe Luftbilder. 'rand' liest es stattdessen je Ecke aus dem Attribut stein. Boden: Farbe aus Karte und Satellit, Struktur aus Fotos von Gras, Fels, Sand, Schnee und Pflaster. Wasser spiegelt. Mit dem Namen 'wasser' wird daraus die Wasserfläche selbst: dieselbe Form wie der Boden, je Ecke um drop tiefer, sichtbar nur, wo die Karte Wasser zeigt */
export function earthy<T extends Material>(mat: T, L: Look, fine: boolean, key: string, vertex = '', uniforms: Record<string, { value: unknown }> = {}, pflaster: Texture | null = null, fern = false, /** Steile Stellen als Fels der Gegend zeichnen. Nur wo die Kachel welche hat: das kostet einen Bildplatz */ felsig = false): T {
  const m = mat as unknown as Hooked, water = key === 'wasser', S = L.soil ?? null, X = S && felsig && !water && L.fels || null, plain = water || key === 'fern', karte = !!pflaster, ecke = key === 'rand', stein = karte || ecke;
  mat.name ||= water ? 'wasserflaeche' : 'boden-' + key + (fern ? '-scharf' : '') + (X ? '-fels' : '');
  m.onBeforeCompile = sh => {
    if (S) Object.assign(sh.uniforms, S.U, X?.U, BERGBODEN.U /* Berg: */);
    Object.assign(sh.uniforms, uniforms, PFLASTER, { uPflaster: { value: pflaster }, uMirrorTex: MIRROR.tex, uMirror: MIRROR.mat, uMirrorOn: MIRROR.on, uMirrorY: MIRROR.y, uSun: MIRROR.sun, uTime: CLOCK, uDuerr: DUERR, uErde: { value: L.erde }, /* Trockene Kacheln bringen ihre Lochmaske ohne Blau mit (lochbild in World.tsx). Blau 0 hieße sonst Wasser */ uNass: { value: (mat as { alphaMap?: Texture | null }).alphaMap?.format === RGFormat ? 0 : 1 } });
    sh.vertexShader = 'varying vec3 vW; varying vec3 vWN;\n' + (X ? X.vert : '') + (water ? 'attribute float drop;\n' : '') + (ecke ? 'attribute float stein; varying float vStein;\n' : '') + Object.keys(uniforms).map(k => `uniform vec3 ${k};\n`).join('') + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (water ? 'transformed.y -= drop; vW = transformed; vWN = vec3(0.0, 1.0, 0.0);\n' : 'vW = position; vWN = normal;\n') + (ecke ? 'vStein = stein;\n' : '') + (X ? 'vFels = fels;\n' : '') + vertex);
    sh.fragmentShader = (fine ? '#define FINE\n' : '') + (key !== 'fern' ? '#define EXACT\n' : '') + (water ? '#define WATER\n' : '') + (stein ? '#define PFLASTER\n' + (karte ? 'uniform sampler2D uPflaster;\n' : 'varying float vStein;\n') : '') + (S ? '#define SOIL_ON\n' + (plain ? S.head(true) : '#define SOIL_LEVEL ' + Math.min(2, S.tier) + '\n') + (BERGBODEN.an && !water ? '#define BERG\n' : '') /* Berg: */ + SOIL_GLSL + '\n' + (X ? X.frag() : '') : '') + DET + '\n' + sh.fragmentShader.replace('#include <map_pars_fragment>', '#include <map_pars_fragment>\n' + ENTBLAUT).replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + FELS_LICHT).replace('#include <alphamap_fragment>', '#ifdef WATER\ndiffuseColor.a *= 1.0 - texture2D(alphaMap, vAlphaMapUv).b;\n#else\n#include <alphamap_fragment>\n#endif').replace('#include <color_fragment>', '#include <color_fragment>\nfloat wm = 0.0;\n#ifdef USE_ALPHAMAP\n{ vec2 am = texture2D(alphaMap, vAlphaMapUv).gb; wm = (1.0 - am.y) * uNass; bachM = (am.x - am.y) * uNass; }\n#endif\n\n#if defined(EXACT) && defined(USE_MAP)\ndiffuseColor.rgb = entblaut(diffuseColor.rgb, wm, vMapUv);\n#endif\ndiffuseColor.rgb = earth(diffuseColor.rgb, wm);' + (stein ? `
platzK = smoothstep(0.3, 0.7, ${karte ? 'texture2D(uPflaster, vAlphaMapUv).r' : 'vStein'}) * uPlatzOn * (1.0 - wetK)${fern ? ' * (1.0 - smoothstep(45.0, 120.0, distance(vW, cameraPosition)))' : ''};
if (platzK > 0.003) diffuseColor.rgb = mix(diffuseColor.rgb, platzS(vW.xz, ${karte ? 'smoothstep(0.78, 0.92, texture2D(uPflaster, vAlphaMapUv).r)' : 'clamp(vStein - 1.0, 0.0, 1.0)'}), platzK);` : '')).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n#ifdef SOIL_ON\nroughnessFactor = gSoil.rough;\n#endif\nroughnessFactor = mix(roughnessFactor, mix(0.045, 0.17, smoothstep(40.0, 700.0, distance(vW, cameraPosition))), wetK);\nroughnessFactor = mix(roughnessFactor, 0.84, platzK);')
      // Wasser kräuselt sich: die Spiegelung wandert leicht
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n#if defined(SOIL_ON) && !defined(SOIL_PLAIN)\nnormal = normalize((viewMatrix * vec4(gSoil.normal, 0.0)).xyz);\n#endif\n#ifdef PFLASTER\nif (platzK > 0.003) normal = normalize(mix(normal, (viewMatrix * vec4(platzN(vW.xz, normalize(vWN)), 0.0)).xyz, platzK));\n#endif\nif (wetK > 0.01) { vec2 rp = ripple(vW.xz, uTime) * (0.03 / (1.0 + distance(vW, cameraPosition) * 0.012)); normal = normalize(normal + wetK * (viewMatrix * vec4(rp.x, 0.0, rp.y, 0.0)).xyz); }')
      // Wasser spiegelt die Umgebung: Häuser, Bäume, Wolken und die Figuren. Flach gesehen stark, von oben kaum, dazu Glitzern zur Sonne hin
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>
#if defined(SOIL_ON) && !defined(SOIL_PLAIN) && NUM_DIR_LIGHTS > 0
if (gSoil.snow > 0.05 && platzK < 0.5) gl_FragColor.rgb *= 1.0 + gSoil.snow * (1.0 - wetK) * soilSparkle(vW, normal, normalize(vViewPosition), directionalLights[0].direction, distance(vW, cameraPosition));
#endif
#if defined(FINE) && defined(EXACT)
if (wetK > 0.01 && uMirrorOn > 0.5) {
  vec3 Vw = normalize(cameraPosition - vW); vec2 rp = ripple(vW.xz, uTime) / (1.0 + distance(vW, cameraPosition) * 0.012); vec3 Nw = normalize(vec3(rp.x * 0.05, 1.0, rp.y * 0.05));
  float fres = 0.025 + 0.975 * pow(1.0 - clamp(dot(Nw, Vw), 0.0, 1.0), 5.0), glint = pow(max(dot(reflect(-uSun, Nw), Vw), 0.0), 500.0) * 5.0;
  vec4 rc = uMirror * vec4(vW, 1.0); vec3 refl = texture2D(uMirrorTex, clamp(rc.xy / rc.w + vec2(rp.x * 0.003, rp.y * 0.008), 0.002, 0.998)).rgb;
  vec3 body = mix(vec3(0.05, 0.105, 0.095), vec3(0.012, 0.042, 0.058), smoothstep(0.62, 1.0, wetM)) * cloudK(vW.xz);
  // Nur Wasser auf der Höhe des Spiegels zeigt das Spiegelbild, anderes den Himmel
  gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(body, refl, fres) + glint * vec3(1.0, 0.95, 0.85), wetK * (1.0 - smoothstep(0.6, 1.8, abs(vW.y - uMirrorY))));
}
#endif`);
  };
  // Hoch und Ultra teilen sich ein Programm (sie unterscheiden sich nur in der Größe der Fotos): so stockt nichts, wenn der Regler zwischen beiden wechselt
  m.customProgramCacheKey = () => key + (stein ? karte ? 'p' : 'e' : '') + (fern ? 'w' : '') + (fine ? 'f' : 'g') + (S ? plain ? 'sp' : 'sd' + Math.min(2, S.tier) : '') + (X ? X.key() : '') + (BERGBODEN.an && !water ? 'berg' : '') /* Berg: */;
  // Wechselt die Grafikstufe, wird der Boden neu übersetzt, solange es das Material gibt
  if (S && !plain) mat.addEventListener('dispose', S.watch(mat)); if (X && !plain) mat.addEventListener('dispose', X.watch(mat)); return mat;
}
/** Fahrbahn: Asphalt als Grund, je Punkt gemischt mit Steinplatten, Kies, Erde oder Holzbohlen (surf), Linien, wo mark es sagt. Am Rand wächst der Boden weich darüber, außer auf Brücken. Braucht je Punkt die Farbe des Bodens daneben (tone). wide: Breite der Fahrbahn in Metern */
export function tarmac<T extends Material>(mat: T, L: Look, fine: boolean, wide: number): T {
  const m = mat as unknown as Hooked, S = L.soil ?? null; mat.name ||= 'fahrbahn';
  m.onBeforeCompile = sh => {
    if (S) Object.assign(sh.uniforms, S.U);
    Object.assign(sh.uniforms, PFLASTER, { uMirrorTex: MIRROR.tex, uMirror: MIRROR.mat, uMirrorOn: MIRROR.on, uMirrorY: MIRROR.y, uSun: MIRROR.sun, uTime: CLOCK, uWide: { value: wide }, uKalkweg: KALKWEG, uKies: KIES, uErde: { value: L.erde }, uWelle: WELLE /* NY2 */ });
    sh.vertexShader = 'attribute vec3 tone; attribute vec4 surf; attribute vec2 mark; varying float vPlatzS; varying vec3 vTone; varying vec4 vSurf; varying vec2 vMark; varying vec2 vRaw; varying vec3 vW; varying vec3 vWN;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position; vWN = vec3(0.0, 1.0, 0.0); vTone = tone; vSurf = vec4(min(surf.x, 1.0), surf.yzw); vPlatzS = max(surf.x - 1.0, 0.0); vMark = mark; vRaw = uv;');
    sh.fragmentShader = (fine ? '#define FINE\n' : '') + '#define EXACT\nuniform float uWelle; uniform float uWide; uniform float uKalkweg; uniform sampler2D uKies; varying float vPlatzS; varying vec3 vTone; varying vec4 vSurf; varying vec2 vMark; varying vec2 vRaw;\n' + (S ? '#define SOIL_ON\n' + S.head(true) + SOIL_GLSL + '\n' : '') + DET + '\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{ float x = abs(vRaw.x - 0.5) * 2.0, n = fels2D(vW.xz * 0.19).g / 0.2158, wear = pflaster2D(vW.xz * 0.11).r / 0.2158, loose = clamp(vSurf.y + vSurf.z, 0.0, 1.0);
  vec2 ru = vec2((vRaw.x - 0.5) * uWide, vRaw.y); vec3 col = diffuseColor.rgb;
  // Das Pflaster der Gegend, genau wie auf dem Boden daneben
  if (vSurf.x > 0.003) col = mix(col, uPlatzOn > 0.5 ? platzS(vW.xz, vPlatzS) : pflaster2D(ru / 3.2).rgb * vec3(1.5, 1.46, 1.38), vSurf.x);
  // NY2: dieselben Wellen wie Belag 15: 2,8 m breit, 5 m lang
  if (uWelle * vSurf.x > 0.003 && uPlatzW * vPlatzS < 0.5) { float s = abs(fract((ru.x + 0.62 * sin(ru.y * 1.2566)) / 2.8) - 0.5) * 2.8, w = 0.012 + fwidth(s); col *= mix(1.0, mix(1.0, 0.13, smoothstep(-w, w, s - 0.7)), vSurf.x * uWelle * (1.0 - smoothstep(0.5, 1.6, w))); }
  // Feiner Kies wie auf Parkwegen, zwei Größen übereinander, damit sich nichts sichtbar wiederholt. Bis das Foto da ist, gilt seine mittlere Farbe
  vec3 kies = loose > 0.003 ? texture2D(uKies, vW.xz * 0.5).rgb : vec3(1.0); if (kies.r + kies.g + kies.b < 0.004) kies = vec3(0.294, 0.221, 0.148);
  kies *= 1.15 * mix(1.0, clamp(fels2D(vW.xz * 0.037).g / 0.2158, 0.6, 1.4), 0.35);
  // In der Wüste hat der Weg die Farbe des Sandes daneben
  vec3 ton = vTone / vec3(0.338, 0.254, 0.17); float sand = smoothstep(1.05, 1.25, vTone.r / max(vTone.g, 0.001));
  if (vSurf.y > 0.003) col = mix(col, kies * mix(vec3(1.0), ton * 0.88, sand * 0.7), vSurf.y);
  // Festgetretene Erde, in der Farbe der Umgebung
  if (vSurf.z > 0.003) col = mix(col, kies * mix(vec3(0.62, 0.62, 0.64), ton, max(0.3, sand * 0.7)), vSurf.z);
  // Gizeh: heller, festgefahrener Kalk, vom Kies nur die Körnung
  if (uKalkweg * loose > 0.003) col = mix(col, vTone * vec3(1.12, 1.11, 1.14) * mix(1.0, dot(kies, vec3(0.2126, 0.7152, 0.0722)) / 0.267, 0.55), uKalkweg * loose);
  /* und Asphalt ist ausgeblichen, mit Kalkstaub darauf */ col = mix(col, vTone * 0.62, uKalkweg * (1.0 - clamp(vSurf.x + loose + vSurf.w, 0.0, 1.0)) * clamp(0.3 + 0.2 * wear, 0.0, 0.7));
  // Holzbohlen quer, jede etwas anders
  if (vSurf.w > 0.003) { float bi = floor(vRaw.y / 0.17), bf = fract(vRaw.y / 0.17), h = fract(sin(bi * 12.9898) * 43758.5453);
    vec3 wood = vec3(0.26, 0.19, 0.125) * (0.72 + 0.5 * h) * clamp(fels2D(vec2(ru.x * 0.55 + h * 7.0, vRaw.y * 0.06)).g / 0.2158, 0.6, 1.35) * (0.35 + 0.65 * smoothstep(0.0, 0.08, bf) * smoothstep(1.0, 0.92, bf)); col = mix(col, wood, vSurf.w); }
  /* Berg: 2 nur Randlinien, 3 nur Mittellinie */ float rand = step(vMark.x, 2.5), mitte = 1.0 - step(1.5, vMark.x) * rand, line = (1.0 - smoothstep(0.014, 0.022, abs(x - mix(0.86, 0.94, step(1.5, vMark.x))))) * rand + (1.0 - smoothstep(0.011, 0.018, x)) * step(fract(vRaw.y / 12.0), 0.34) * mitte;
  col = mix(col, vec3(0.74, 0.74, 0.71), clamp(line, 0.0, 1.0) * clamp(0.35 + wear * 0.5, 0.0, 0.92) * min(vMark.x, 1.0) * (1.0 - clamp(vSurf.x + loose + vSurf.w, 0.0, 1.0)));
  // Rand: auf losem Belag breit und unregelmäßig, auf Platten und Brücken gar nicht. Liegen die Platten im Sand, weht er vom Rand her darüber: sonst endete das Band in der Wüste mit einer schnurgeraden Kante
  float frans = vSurf.x * sand, e = smoothstep(mix(mix(0.88, 0.7, loose), 0.62, frans), 1.0, x + (n - 1.0) * mix(mix(0.09, 0.2, loose), 0.26, frans)) * (1.0 - vMark.y) * (1.0 - vSurf.x * (1.0 - sand)) * (1.0 - vSurf.w), sun = mix(cloudK(vW.xz), 1.0, vSurf.x);
  diffuseColor.rgb = e > 0.002 ? mix(col * sun, earth(vTone, 0.0), e) : col * sun; }`).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif (vSurf.x > 0.003 && uPlatzOn * uPlatzR > 0.5) normal = normalize(mix(normal, (viewMatrix * vec4(platzN(vW.xz, vec3(0.0, 1.0, 0.0)), 0.0)).xyz, vSurf.x));');
  };
  m.customProgramCacheKey = () => 'bahn9' + (fine ? 'f' : '') + (S ? 's' : ''); return mat;
}
/** Hauswand: große Flecken und senkrechte Regenspuren, damit die Fläche nicht wie frisch gestrichen aussieht */
export function weathered<T extends Material>(mat: T, L: Look): T {
  const m = mat as unknown as Hooked; mat.name ||= 'wand-verwittert';
  m.onBeforeCompile = sh => {
    sh.uniforms.uErde = { value: L.erde };
    sh.fragmentShader = 'uniform highp sampler2DArray uErde;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n{ float blot = texture(uErde, vec3(vMapUv * 0.11, 0.0)).g / 0.2158, run = texture(uErde, vec3(vMapUv.x * 0.9 + 0.3, vMapUv.y * 0.045 + 0.3, 0.0)).g / 0.2158; diffuseColor.rgb *= mix(1.0, clamp(blot, 0.5, 1.3), 0.3) * mix(1.0, clamp(run, 0.55, 1.2), 0.24); }');
  };
  m.customProgramCacheKey = () => 'wand'; return mat;
}
/** Fotofassade: wo die Karte Metall meldet, ist Glas. Das spiegelt den Himmel heller, als die dunkle Farbe im Foto es zulässt */
export function glazed<T extends Material>(mat: T): T {
  const m = mat as unknown as Hooked; mat.name ||= 'fassade';
  m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_METALNESSMAP\ndiffuseColor.rgb *= mix(1.0, 3.4, texture2D(metalnessMap, vMetalnessMapUv).b);\n#endif'); };
  m.customProgramCacheKey = () => 'glas'; return mat;
}

// Aussehen der 3D-Welt: fotografierter Himmel, der auch das Licht liefert, und Fototexturen für Boden, Straße, Wände und Dächer (Poly Haven und ambientCG, alle CC0)
import { MIRROR } from './mirror';
import { SOIL_GLSL, type Ground } from './worldground';
import { CanvasTexture, ClampToEdgeWrapping, Color, EquirectangularReflectionMapping, LinearFilter, PMREMGenerator, RepeatWrapping, SRGBColorSpace, Texture, TextureLoader, Vector3, type Material, type WebGLRenderer } from 'three';

/** Zeit in Sekunden für alles, was sich von selbst bewegt: Wind, Wolkenschatten, Wasser, Vögel */
export const CLOCK = { value: 0 };
/** Wo die Sonne im Himmelsbild steht, als Anteil der Breite */
const SUN_U = .598;
const COLOR = ['grass', 'rock', 'sand', 'snow', 'paved', 'asphalt', 'plaster', 'roof', 'stone', 'wall', 'brick', 'concrete'] as const, NORMAL = ['asphalt_n', 'roof_n', 'stone_n', 'wall_n', 'brick_n', 'concrete_n'] as const, FACADES = 8;
export type Look = { map: Record<typeof COLOR[number], Texture>; normal: Record<typeof NORMAL[number], Texture> | null; /** Fotofassaden hoher Häuser: Farbe, auf starken Geräten auch Relief und Glanz (Grün: Rauheit, Blau: Metall) */ facade: { map: Texture; normal: Texture | null; orm: Texture | null }[]; sky: Texture; /** Drehung der Himmelskugel, damit die Sonne im Bild zum Licht passt */ skyTurn: number; env: Texture | null; haze: Color; /** Boden mit Fotos, Relief und Schnee (worldground.ts). Wer ihn hier einträgt, bevor er Materialien baut, bekommt ihn in Boden, Rand und Fahrbahn */ soil?: Ground | null; free: () => void };

/** sun: Richtung zur Sonne für das eigene Himmelsbild. null: Himmel und Licht kommen von woanders (worldsky.ts), dann wird hier kein Himmelsbild geladen */
export async function look(gl: WebGLRenderer, sun: Vector3 | null, strong: boolean): Promise<Look> {
  const base = import.meta.env.BASE_URL + 'world/', L = new TextureLoader(), ani = Math.min(16, gl.capabilities.getMaxAnisotropy()), all: Texture[] = [];
  const get = async (name: string, color: boolean) => { const t = await L.loadAsync(base + name + '.webp'); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = ani; if (color) t.colorSpace = SRGBColorSpace; all.push(t); return t; };
  const big = strong && gl.capabilities.maxTextureSize >= 8192;
  // Auf schwachen Geräten reichen die Fassaden in halber Größe
  const small = async (name: string) => { const t = await get(name, true); if (strong) return t; const c = document.createElement('canvas'); c.width = c.height = 512; c.getContext('2d')!.drawImage(t.image as HTMLImageElement, 0, 0, 512, 512); const s = new CanvasTexture(c); s.wrapS = s.wrapT = RepeatWrapping; s.anisotropy = ani; s.colorSpace = SRGBColorSpace; t.dispose(); all.push(s); return s as Texture; };
  const [maps, normals, sky, facade] = await Promise.all([Promise.all(COLOR.map(n => get(n, true))), strong ? Promise.all(NORMAL.map(n => get(n, false))) : null, sun ? L.loadAsync(base + (big ? 'sky-8k' : 'sky-4k') + '.webp') : null, Promise.all(Array.from({ length: FACADES }, async (_, i) => { const [map, normal, orm] = await Promise.all([small('f' + i), strong ? get('f' + i + '_n', false) : null, strong ? get('f' + i + '_o', false) : null]); return { map, normal, orm }; }))]);
  const map = Object.fromEntries(COLOR.map((n, i) => [n, maps[i]])) as Look['map'], normal = normals ? Object.fromEntries(NORMAL.map((n, i) => [n, normals[i]])) as NonNullable<Look['normal']> : null;
  if (!sky || !sun) { const none = new Texture(); all.push(none); return { map, normal, facade, sky: none, skyTurn: 0, env: null, haze: new Color(.6, .68, .78), free: () => all.forEach(t => t.dispose()) }; }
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
  return { map, normal, facade, sky, skyTurn: Math.atan2(sun.z, -sun.x) - SUN_U * 2 * Math.PI, env, haze, free: () => all.forEach(t => t.dispose()) };
}

type Hooked = Material & { onBeforeCompile: Material['onBeforeCompile']; customProgramCacheKey: () => string };
const DET = `
uniform sampler2D uMirrorTex; uniform mat4 uMirror; uniform float uMirrorOn; uniform float uMirrorY; uniform vec3 uSun;
uniform sampler2D uGrass; uniform sampler2D uRock; uniform sampler2D uSand; uniform sampler2D uSnow; uniform sampler2D uPaved; uniform float uTime;
varying vec3 vW; varying vec3 vWN; float wetK = 0.0, wetM = 0.0;
#ifdef SOIL_ON
Soil gSoil;
#endif
// Wolkenschatten: große weiche Flecken, die langsam über das Land ziehen
float cloudK(vec2 p) { float a = texture2D(uRock, p * 0.00013 + uTime * vec2(0.0016, 0.0007)).g, b = texture2D(uRock, p * 0.00005 - uTime * vec2(0.0004, 0.0009)).g; return mix(0.76, 1.05, smoothstep(0.13, 0.27, a * 0.6 + b * 0.4)); }
// Die Bodenbilder sind im Mittel grau. So bleibt die Farbe des Geländes, und das Foto bringt nur die Struktur
float nearK = 1.0;
vec3 det(sampler2D t, vec2 p) { vec3 a = mix(vec3(1.0), texture2D(t, p * 0.29).rgb / 0.2158, 0.3 + 0.55 * nearK);
#ifdef FINE
  a *= mix(vec3(1.0), texture2D(t, p * 0.031 + 0.37).rgb / 0.2158, 0.3);
#endif
  return min(a, vec3(3.0)); }
vec3 earth(vec3 c, float wm) {
  float lum = dot(c, vec3(0.3, 0.59, 0.11)), hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), sat = (hi - lo) / max(hi, 0.001);
#ifdef EXACT
  wetM = wm; wetK = smoothstep(0.35, 0.65, wm);
  c = mix(c, c * 0.6, smoothstep(0.06, 0.35, wm) * (1.0 - wetK)); // nasser Rand am Ufer
#else
  wetK = smoothstep(0.03, 0.09, c.b - max(c.r, c.g));
#endif
#ifdef SOIL_ON
  // Fotos, Relief und Schnee je nach dem, was das Luftbild an dieser Stelle zeigt
  gSoil = soil(c, vW, normalize(vWN), distance(vW, cameraPosition)); vec3 water = c, land = gSoil.albedo;
#else
  nearK = 1.0 - smoothstep(90.0, 520.0, distance(vW, cameraPosition));
  float steep = 1.0 - smoothstep(0.60, 0.80, vWN.y), green = smoothstep(0.0, 0.05, c.g - max(c.r, c.b) * 0.97), white = smoothstep(0.5, 0.72, lum) * (1.0 - smoothstep(0.12, 0.32, sat)), dry = (1.0 - green) * smoothstep(1.15, 1.4, c.r / max(c.b, 0.001));
  float wR = steep, wS = white * (1.0 - steep * 0.5), wG = green * (1.0 - wR) * (1.0 - wS), wD = dry * (1.0 - wR) * (1.0 - wS) * (1.0 - wG), wP = max(0.0, 1.0 - wR - wS - wG - wD);
  vec2 p = vW.xz; vec3 d = vec3(0.0);
  if (wG > 0.003) d += wG * det(uGrass, p); if (wR > 0.003) d += wR * det(uRock, p * 0.45 + vW.y * 0.1); if (wS > 0.003) d += wS * det(uSnow, p * 0.7); if (wD > 0.003) d += wD * det(uSand, p * 0.55); if (wP > 0.003) d += wP * det(uPaved, p * 0.8);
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
  return mix(land, water, wetK) * cloudK(vW.xz);
}
// Kleine Wellen aus sechs Wellenzügen, leicht verbogen, damit kein Muster entsteht
vec2 ripple(vec2 q, float t) {
  q += 1.6 * vec2(sin(q.y * 0.21 + t * 0.2), sin(q.x * 0.17 - t * 0.15)); vec2 n = vec2(0.0);
  n += vec2(0.80, 0.60) * cos(dot(q, vec2(0.80, 0.60)) * 1.9 + t * 1.6) * 0.9; n += vec2(-0.45, 0.89) * cos(dot(q, vec2(-0.45, 0.89)) * 2.7 - t * 1.9) * 0.7; n += vec2(0.98, -0.17) * cos(dot(q, vec2(0.98, -0.17)) * 4.3 + t * 2.4) * 0.5;
  n += vec2(0.28, 0.96) * cos(dot(q, vec2(0.28, 0.96)) * 6.1 + t * 2.9) * 0.4; n += vec2(-0.71, -0.71) * cos(dot(q, vec2(-0.71, -0.71)) * 9.7 - t * 3.6) * 0.28; n += vec2(0.6, -0.8) * cos(dot(q, vec2(0.6, -0.8)) * 14.3 + t * 4.4) * 0.2;
  return n;
}`;
/** Boden: Farbe aus Karte und Satellit, Struktur aus Fotos von Gras, Fels, Sand, Schnee und Pflaster. Wasser spiegelt. Mit dem Namen 'wasser' wird daraus die Wasserfläche selbst: dieselbe Form wie der Boden, je Ecke um drop tiefer, sichtbar nur, wo die Karte Wasser zeigt */
export function earthy<T extends Material>(mat: T, L: Look, fine: boolean, key: string, vertex = '', uniforms: Record<string, { value: unknown }> = {}): T {
  const m = mat as unknown as Hooked, water = key === 'wasser', S = L.soil ?? null, plain = water || key === 'fern';
  m.onBeforeCompile = sh => {
    if (S) Object.assign(sh.uniforms, S.U);
    Object.assign(sh.uniforms, uniforms, { uMirrorTex: MIRROR.tex, uMirror: MIRROR.mat, uMirrorOn: MIRROR.on, uMirrorY: MIRROR.y, uSun: MIRROR.sun, uTime: CLOCK, uGrass: { value: L.map.grass }, uRock: { value: L.map.rock }, uSand: { value: L.map.sand }, uSnow: { value: L.map.snow }, uPaved: { value: L.map.paved } });
    sh.vertexShader = 'varying vec3 vW; varying vec3 vWN;\n' + (water ? 'attribute float drop;\n' : '') + Object.keys(uniforms).map(k => `uniform vec3 ${k};\n`).join('') + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (water ? 'transformed.y -= drop; vW = transformed; vWN = vec3(0.0, 1.0, 0.0);\n' : 'vW = position; vWN = normal;\n') + vertex);
    sh.fragmentShader = (fine ? '#define FINE\n' : '') + (key !== 'fern' ? '#define EXACT\n' : '') + (water ? '#define WATER\n' : '') + (S ? '#define SOIL_ON\n' + (plain ? S.head(true) : '#define SOIL_LEVEL ' + Math.min(2, S.tier) + '\n') + SOIL_GLSL + '\n' : '') + DET + '\n' + sh.fragmentShader.replace('#include <alphamap_fragment>', '#ifdef WATER\ndiffuseColor.a *= 1.0 - texture2D(alphaMap, vAlphaMapUv).b;\n#else\n#include <alphamap_fragment>\n#endif').replace('#include <color_fragment>', '#include <color_fragment>\nfloat wm = 0.0;\n#ifdef USE_ALPHAMAP\nwm = 1.0 - texture2D(alphaMap, vAlphaMapUv).b;\n#endif\ndiffuseColor.rgb = earth(diffuseColor.rgb, wm);').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n#ifdef SOIL_ON\nroughnessFactor = gSoil.rough;\n#endif\nroughnessFactor = mix(roughnessFactor, mix(0.045, 0.17, smoothstep(40.0, 700.0, distance(vW, cameraPosition))), wetK);')
      // Wasser kräuselt sich: die Spiegelung wandert leicht
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n#if defined(SOIL_ON) && !defined(SOIL_PLAIN)\nnormal = normalize((viewMatrix * vec4(gSoil.normal, 0.0)).xyz);\n#endif\nif (wetK > 0.01) { vec2 rp = ripple(vW.xz, uTime) * (0.03 / (1.0 + distance(vW, cameraPosition) * 0.012)); normal = normalize(normal + wetK * (viewMatrix * vec4(rp.x, 0.0, rp.y, 0.0)).xyz); }')
      // Wasser spiegelt die Umgebung: Häuser, Bäume, Wolken und die Figuren. Flach gesehen stark, von oben kaum, dazu Glitzern zur Sonne hin
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>
#if defined(SOIL_ON) && !defined(SOIL_PLAIN) && NUM_DIR_LIGHTS > 0
if (gSoil.snow > 0.05) gl_FragColor.rgb *= 1.0 + gSoil.snow * (1.0 - wetK) * soilSparkle(vW, normal, normalize(vViewPosition), directionalLights[0].direction, distance(vW, cameraPosition));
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
  m.customProgramCacheKey = () => key + (fine ? 'f' : 'g') + (S ? plain ? 'sp' : 'sd' + Math.min(2, S.tier) : '');
  // Wechselt die Grafikstufe, wird der Boden neu übersetzt, solange es das Material gibt
  if (S && !plain) mat.addEventListener('dispose', S.watch(mat)); return mat;
}
/** Fahrbahn: Asphalt als Grund, je Punkt gemischt mit Steinplatten, Kies, Erde oder Holzbohlen (surf), Linien, wo mark es sagt. Am Rand wächst der Boden weich darüber, außer auf Brücken. Braucht je Punkt die Farbe des Bodens daneben (tone). wide: Breite der Fahrbahn in Metern */
export function tarmac<T extends Material>(mat: T, L: Look, fine: boolean, wide: number): T {
  const m = mat as unknown as Hooked, S = L.soil ?? null;
  m.onBeforeCompile = sh => {
    if (S) Object.assign(sh.uniforms, S.U);
    Object.assign(sh.uniforms, { uMirrorTex: MIRROR.tex, uMirror: MIRROR.mat, uMirrorOn: MIRROR.on, uMirrorY: MIRROR.y, uSun: MIRROR.sun, uTime: CLOCK, uWide: { value: wide }, uGrass: { value: L.map.grass }, uRock: { value: L.map.rock }, uSand: { value: L.map.sand }, uSnow: { value: L.map.snow }, uPaved: { value: L.map.paved } });
    sh.vertexShader = 'attribute vec3 tone; attribute vec4 surf; attribute vec2 mark; varying vec3 vTone; varying vec4 vSurf; varying vec2 vMark; varying vec2 vRaw; varying vec3 vW; varying vec3 vWN;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position; vWN = vec3(0.0, 1.0, 0.0); vTone = tone; vSurf = surf; vMark = mark; vRaw = uv;');
    sh.fragmentShader = (fine ? '#define FINE\n' : '') + '#define EXACT\nuniform float uWide; varying vec3 vTone; varying vec4 vSurf; varying vec2 vMark; varying vec2 vRaw;\n' + (S ? '#define SOIL_ON\n' + S.head(true) + SOIL_GLSL + '\n' : '') + DET + '\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{ float x = abs(vRaw.x - 0.5) * 2.0, n = texture2D(uGrass, vW.xz * 0.19).g / 0.2158, wear = texture2D(uPaved, vW.xz * 0.11).r / 0.2158, loose = clamp(vSurf.y + vSurf.z, 0.0, 1.0);
  vec2 ru = vec2((vRaw.x - 0.5) * uWide, vRaw.y); vec3 col = diffuseColor.rgb;
  // Steinplatten quer zur Laufrichtung verlegt
  if (vSurf.x > 0.003) col = mix(col, texture2D(uPaved, ru / 3.2).rgb * vec3(1.5, 1.46, 1.38), vSurf.x);
  // Feiner Kies wie auf Parkwegen
  if (vSurf.y > 0.003) col = mix(col, texture2D(uSand, vW.xz * 0.9).rgb / 0.2158 * clamp(texture2D(uRock, vW.xz * 2.3).g / 0.2158, 0.72, 1.3) * vec3(0.36, 0.33, 0.28), vSurf.y);
  // Festgetretene Erde, in der Farbe der Umgebung
  if (vSurf.z > 0.003) col = mix(col, texture2D(uSand, vW.xz * 0.45).rgb / 0.2158 * clamp(texture2D(uRock, vW.xz * 1.1).g / 0.2158, 0.7, 1.25) * mix(vec3(0.21, 0.16, 0.11), vTone, 0.3), vSurf.z);
  // Holzbohlen quer, jede etwas anders
  if (vSurf.w > 0.003) { float bi = floor(vRaw.y / 0.17), bf = fract(vRaw.y / 0.17), h = fract(sin(bi * 12.9898) * 43758.5453);
    vec3 wood = vec3(0.26, 0.19, 0.125) * (0.72 + 0.5 * h) * clamp(texture2D(uRock, vec2(ru.x * 0.55 + h * 7.0, vRaw.y * 0.06)).g / 0.2158, 0.6, 1.35) * (0.35 + 0.65 * smoothstep(0.0, 0.08, bf) * smoothstep(1.0, 0.92, bf)); col = mix(col, wood, vSurf.w); }
  float line = (1.0 - smoothstep(0.014, 0.022, abs(x - 0.86))) + (1.0 - smoothstep(0.011, 0.018, x)) * step(fract(vRaw.y / 12.0), 0.34);
  col = mix(col, vec3(0.74, 0.74, 0.71), clamp(line, 0.0, 1.0) * clamp(0.35 + wear * 0.5, 0.0, 0.92) * vMark.x * (1.0 - clamp(vSurf.x + loose + vSurf.w, 0.0, 1.0)));
  // Rand: auf losem Belag breit und unregelmäßig, auf Platten und Brücken gar nicht
  float e = smoothstep(mix(0.88, 0.7, loose), 1.0, x + (n - 1.0) * mix(0.09, 0.2, loose)) * (1.0 - vMark.y) * (1.0 - vSurf.x) * (1.0 - vSurf.w), sun = cloudK(vW.xz);
  diffuseColor.rgb = e > 0.002 ? mix(col * sun, earth(vTone, 0.0), e) : col * sun; }`);
  };
  m.customProgramCacheKey = () => 'bahn2' + (fine ? 'f' : '') + (S ? 's' : ''); return mat;
}
/** Hauswand: große Flecken und senkrechte Regenspuren, damit die Fläche nicht wie frisch gestrichen aussieht */
export function weathered<T extends Material>(mat: T, L: Look): T {
  const m = mat as unknown as Hooked;
  m.onBeforeCompile = sh => {
    sh.uniforms.uGrunge = { value: L.map.rock };
    sh.fragmentShader = 'uniform sampler2D uGrunge;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n{ float blot = texture2D(uGrunge, vMapUv * 0.11).g / 0.2158, run = texture2D(uGrunge, vec2(vMapUv.x * 0.9, vMapUv.y * 0.045) + 0.3).g / 0.2158; diffuseColor.rgb *= mix(1.0, clamp(blot, 0.5, 1.3), 0.3) * mix(1.0, clamp(run, 0.55, 1.2), 0.24); }');
  };
  m.customProgramCacheKey = () => 'wand'; return mat;
}
/** Fotofassade: wo die Karte Metall meldet, ist Glas. Das spiegelt den Himmel heller, als die dunkle Farbe im Foto es zulässt */
export function glazed<T extends Material>(mat: T): T {
  const m = mat as unknown as Hooked;
  m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_METALNESSMAP\ndiffuseColor.rgb *= mix(1.0, 3.4, texture2D(metalnessMap, vMetalnessMapUv).b);\n#endif'); };
  m.customProgramCacheKey = () => 'glas'; return mat;
}

// Boden der 3D-Welt aus der Nähe: Das Luftbild liefert nur die Farbe, hier kommt die Struktur dazu (Gras, Waldboden, Erde, Schotter, Fels, Sand, Schnee, Asphalt)
// als Fotos mit Relief, dazu Schnee nach Breitengrad, Höhe und Jahreszeit. Vier Grafikstufen, im Betrieb umschaltbar.
// Texturen: ambientCG, alle CC0 (siehe public/world/boden/quellen.json)
import { weltdatei } from './weltquelle.ts';
import { DataArrayTexture, LinearFilter, LinearMipmapLinearFilter, RepeatWrapping, RGBAFormat, SRGBColorSpace, UnsignedByteType, Vector3, Vector4, type Material, type WebGLRenderer } from 'three';
import { stapelbild } from './bildlader';
import { BERG_GLSL } from './worldbergboden.ts'; // Berg:
import { zahlenFrei } from './worldfrei';
import type { Tier } from './worldtier';
import { bodenschichten } from './worldstadtboden.ts';
import { rohbild } from './ersatzbild.ts';

/** Reihenfolge der Schichten in den Texturstapeln */
export const LAYERS = ['gras', 'wald', 'erde', 'schotter', 'fels', 'sand', 'schnee', 'asphalt'] as const;
export type SoilOptions = { /** Hochland der Anden: der Boden trägt in der Ferne Ichu-Gras (hochgras.ts) */ ichu?: boolean; /** Schneegrenze in Metern (Höhe y der Welt). Ohne Schnee: 99999 */ snowLine?: number; /** Breite des fleckigen Übergangs in Metern */ band?: number; /** Wie städtisch die Gegend ist (0 bis 1): graue ebene Flächen sind dann Asphalt statt Schotter */ city?: number; /** Südhalbkugel: dort hält sich Schnee an Südhängen */ south?: boolean; /** So hoch reicht das nahe Gelände höchstens (Meter). Liegt die Schneegrenze weit darüber, bleibt das Schneefoto ungeladen */ hoch?: number };
export type SoilUniforms = { uSoilC: { value: DataArrayTexture | null }; uSoilR: { value: DataArrayTexture | null }; uSoilAvg: { value: Vector3[] }; /** x Schneegrenze, y Breite des Übergangs, z Stadt, w Halbkugel (1 Nord, -1 Süd) */ uSoilA: { value: Vector4 }; /** x Fotos an (1) oder aus (0), y Stärke des Reliefs, z und w: Reichweite der feinen und der groben Struktur in Metern */ uSoilB: { value: Vector4 };
  /** Wo dichtes Gras steht, ist der Boden darunter dunkler: x und z des Blickpunkts, Radius, Stärke (0 = aus). Jedes Bild aus `shade` der Wiese übernehmen */ uSoilG: { value: Vector4 }; /** 1: Hochland mit Ichu-Gras (hochgras.ts), 0: aus */ uSoilT: { value: number }; /** Kern: 1 auf dem Streifen Boden gleich neben Wegen und Straßen (Wegboden): dort liegt Erde, kein Bruchstein */ uSoilW: { value: number } };
/** Der Boden einer Welt: geladene Fotos, gemeinsame Werte für alle Bodenmaterialien und die Grafikstufe.
 *  Stufe 0: ein Blick ins Foto je Bildpunkt, kein Relief. 1: feine und grobe Struktur, kein Relief. 2: alles, Fotos mit 512 Pixeln. 3: alles mit 1024 Pixeln */
export type Ground = { /** Stufe, die gerade gilt. Nach `set` erst, wenn die Fotos dafür geladen sind */ tier: Tier; U: SoilUniforms;
  /** Gehört im Fragment-Shader vor SOIL_GLSL. far: ferne Kacheln ohne Fotos (nur Farbkorrektur und Schnee) */ head: (far?: boolean) => string;
  /** Zusatz für customProgramCacheKey, damit three je Stufe ein eigenes Programm baut */ key: (far?: boolean) => string;
  /** Material anmelden: Es wird neu übersetzt, wenn die Stufe wechselt. Rückgabe meldet es wieder ab */ watch: (m: Material) => () => void;
  /** Stufe oder Schnee im Betrieb ändern. Fehlende Fotos werden nachgeladen, erst dann gilt die neue Stufe */ set: (o: SoilOptions & { tier?: Tier }) => Promise<void>; free: () => void };

const lin = (v: number) => v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4);
// Je Stufe: Kantenlänge der Fotos, Stärke des Reliefs, Reichweite der feinen und der groben Struktur in Metern
const PIXELS = [256, 512, 512, 1024], RANGE = [[0, 34, 34], [0, 45, 150], [1.1, 50, 170], [1.15, 55, 190]];
/** Lädt die Bodenbilder für die Stufe und stapelt sie zu Texturen (Farbe, ab Stufe 2 auch Relief mit Höhe) */
export async function groundLook(gl: WebGLRenderer, tier: Tier, o: SoilOptions = {}, base = weltdatei('world/boden/')): Promise<Ground> {
  // Schnee wird nur geladen, wo es ihn gibt. Asphalt immer und immer als letzte Schicht, siehe bodenschichten
  const da = bodenschichten((o.snowLine ?? 99999) - (o.band ?? 300) * 3 <= (o.hoch ?? 9000)), n = da.length, ani = Math.min(8, gl.capabilities.getMaxAnisotropy()), avg = LAYERS.map(() => new Vector3(.2, .2, .2)), watched = new Set<Material>();
  const U: SoilUniforms = { uSoilC: { value: null }, uSoilR: { value: null }, uSoilAvg: { value: avg }, uSoilA: { value: new Vector4(o.snowLine ?? 99999, o.band ?? 300, o.city ?? 0, o.south ? -1 : 1) }, uSoilB: { value: new Vector4(1, 0, 34, 34) }, uSoilG: { value: new Vector4(0, 0, 18, 0) }, uSoilT: { value: o.ichu ? 1 : 0 }, uSoilW: { value: 0 } };
  const stack = async (suffix: string, S: number, color: boolean) => {
    const cv = new OffscreenCanvas(S, S), g = cv.getContext('2d', { willReadFrequently: true })!, data = new Uint8Array(S * S * 4 * n), maps = await Promise.all(da.map(i => rohbild(base + LAYERS[i] + suffix + '.webp', { colorSpaceConversion: 'none' })));
    maps.forEach((bm, i) => { g.clearRect(0, 0, S, S); g.drawImage(bm, 0, 0, S, S); bm.close(); const px = g.getImageData(0, 0, S, S).data; data.set(px, i * S * S * 4);
      if (color) { let r = 0, gg = 0, b = 0, c = 0; for (let k = 0; k < px.length; k += 4 * 37) { r += lin(px[k] / 255); gg += lin(px[k + 1] / 255); b += lin(px[k + 2] / 255); c++; } avg[da[i]].set(r / c, gg / c, b / c); } });
    const fest = color && S > 256 ? await stapelbild(data, S, n) : null; if (fest) { fest.wrapS = fest.wrapT = RepeatWrapping; fest.anisotropy = ani; fest.colorSpace = SRGBColorSpace; return fest as unknown as DataArrayTexture; }
    const t = new DataArrayTexture(data, S, S, n); t.format = RGBAFormat; t.type = UnsignedByteType; t.wrapS = t.wrapT = RepeatWrapping; t.generateMipmaps = true; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.anisotropy = S > 256 ? ani : Math.min(2, ani); if (color) t.colorSpace = SRGBColorSpace; t.needsUpdate = true; return zahlenFrei(t);
  };
  let have = '', job = 0, dead = false;
  const G: Ground = { tier, U, head: far => far ? '#define SOIL_PLAIN\n' : `#define SOIL_LEVEL ${G.tier}\n`, key: far => far ? 'p' : 'd' + G.tier, watch: m => { watched.add(m); return () => { watched.delete(m); }; },
    set: async p => {
      const A = U.uSoilA.value; if (p.snowLine !== undefined) A.x = p.snowLine; if (p.band !== undefined) A.y = p.band; if (p.city !== undefined) A.z = p.city; if (p.south !== undefined) A.w = p.south ? -1 : 1;
      if (p.tier === undefined) return; const t = p.tier, relief = t >= 2, want = PIXELS[t] + (relief ? 'r' : ''), my = ++job;
      if (want !== have) { // Nur Ultra lädt die großen Fotos, alle anderen die halb so großen (Hoch 1,1 statt 4,3 MB, darunter 0,4 MB ohne Relief)
        const [c, r] = await Promise.all([stack(t > 2 ? '_c' : '_k', PIXELS[t], true), relief ? stack(t > 2 ? '_n' : '_nk', PIXELS[t], false) : null]); if (dead || my !== job) { c.dispose(); r?.dispose(); return; }
        U.uSoilC.value?.dispose(); U.uSoilR.value?.dispose(); U.uSoilC.value = c; U.uSoilR.value = r; have = want; }
      G.tier = t; U.uSoilB.value.set(U.uSoilB.value.x, RANGE[t][0], RANGE[t][1], RANGE[t][2]); for (const m of watched) m.needsUpdate = true; },
    free: () => { dead = true; U.uSoilC.value?.dispose(); U.uSoilR.value?.dispose(); watched.clear(); } };
  await G.set({ tier }); return G;
}

// ---------- Schnee ----------
/** Übliche Jahreszeit der Welt: Frühsommer. 0 ist Hochsommer (nur ewiger Schnee), 1 tiefer Winter */
export const SEASON = .06;
// Grenze des ewigen Schnees und Grenze der Schneedecke im tiefen Winter je Breitengrad, in Metern über dem Meer
const PERM = [[0, 4900], [10, 4950], [20, 5400], [28, 5300], [35, 4300], [40, 3500], [46, 2950], [50, 2500], [55, 2000], [60, 1500], [65, 1100], [70, 700], [75, 350], [80, 100], [90, 0]], WINTER = [[0, 4900], [10, 4900], [20, 4600], [25, 3900], [30, 3000], [35, 1900], [40, 1000], [45, 400], [50, 100], [55, -200], [90, -400]];
const table = (t: number[][], a: number) => { for (let i = 1; i < t.length; i++) if (a <= t[i][0]) { const k = (a - t[i - 1][0]) / (t[i][0] - t[i - 1][0]); return t[i - 1][1] + (t[i][1] - t[i - 1][1]) * k; } return t[t.length - 1][1]; };
/** Jahreszeit eines Tages an einem Ort: 0 Hochsommer, 1 tiefer Winter. In den Tropen ohne Bedeutung */
export function seasonAt(date: Date, lat: number): number { const day = (Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate()) - Date.UTC(date.getUTCFullYear(), 0, 0)) / 864e5, k = .5 + .5 * Math.cos(2 * Math.PI * (day - 20) / 365); return lat >= 0 ? k : 1 - k; }
/** Ab welcher Höhe (Meter über dem Meer) Schnee liegt. Ohne Längengrad gilt das Mittel der Erde; mit ihm sind Ostasien und das Innere Nordamerikas im Winter kälter, Westeuropa milder */
export function snowLine(lat: number, lon?: number, season = SEASON): number {
  const a = Math.abs(lat), south = lat < 0; let perm = table(PERM, a), winter = table(WINTER, a);
  if (south && a > 33) { perm -= 500; winter += 250; } // Süden: feuchter (Gletscher reichen tiefer), aber milde Winter am Meer
  if (lon !== undefined && !south && a > 33) { if (lon > 100 && lon < 150) winter -= a > 41 ? 1000 : 600; else if (lon > -105 && lon < -55) winter -= 450; else if (lon > -12 && lon < 16 && a < 62) winter += 300; }
  return perm + (Math.min(perm, winter) - perm) * Math.min(1, Math.max(0, season));
}
// Gleiches Rauschen wie im Shader, damit das Gras genau dort fehlt, wo der Boden Schnee zeigt
const hash = (x: number, y: number) => { let h = (Math.imul(x, 0x9E3779B1) ^ Math.imul(y, 0x85EBCA77)) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D) >>> 0; h ^= h >>> 12; h = Math.imul(h, 0x297A2D39) >>> 0; h ^= h >>> 15; return (h & 0xFFFF) / 65535; };
const noise = (x: number, y: number) => { const fx = Math.floor(x), fy = Math.floor(y); let tx = x - fx, ty = y - fy; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); const a = hash(fx, fy), b = hash(fx + 1, fy), c = hash(fx, fy + 1), d = hash(fx + 1, fy + 1); return a + (b - a) * tx + (c + (d - c) * tx - a - (b - a) * tx) * ty; };
const step = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Wie viel Schnee an einem Ort liegt (0 bis 1), weich wie aus der Ferne gesehen. up: Normale nach oben (1 = eben), nz: Normale nach Süden. Entspricht dem Shader */
export function snowAt(x: number, y: number, z: number, up: number, nz: number, line: number, band = 300, south = false): number {
  const big = noise(x * .004, z * .004), mid = noise(x * .031, z * .031), fine = noise(x * .23, z * .23), k = (y - (line + (big - .5) * band * 1.2 + nz * (south ? -170 : 170))) / band;
  return step(-.1, .1, k + (mid - .5) * 1.1 + (fine - .5) * .3) * step(.42 - .1 * Math.min(2, Math.max(0, k)), .74, up);
}
/** Dasselbe mit der scharfen, ausgefransten Kante, die der Boden aus der Nähe zeigt: für Gras und alles andere, was im Schnee nicht stehen soll */
export function snowCover(x: number, y: number, z: number, up: number, nz: number, line: number, band = 300, south = false): number {
  const s = snowAt(x, y, z, up, nz, line, band, south); return s <= 0 || s >= 1 ? s : step(.42, .58, s + (noise(x * 2.3, z * 2.3) - .5) * .5 + (noise(x * 9, z * 9) - .5) * .22);
}
/** Wie viel Gras ein Fleck Luftbild zeigt (0 bis 1) und welche Farbe der Boden dort im Bild bekommt. c und out: lineares RGB. Entspricht dem Shader.
 *  dry (0 bis 1): In trockenen Gegenden zählt auch gelbbraunes Land als Grasland (Steppe, Savanne) */
export function soilGrass(c: ArrayLike<number>, up: number, out?: Float32Array | number[], dry = 0): number {
  const r = c[0], g = c[1], b = c[2], lum = r * .3 + g * .59 + b * .11, hi = Math.max(r, g, b), lo = Math.min(r, g, b), sat = (hi - lo) / Math.max(hi, .001), steep = 1 - step(.6, .8, up), green = step(.9, 1.02, g / Math.max(r, .001)) * step(1.05, 1.3, g / Math.max(b, .001)), white = step(.5, .72, lum) * (1 - step(.12, .32, sat)), wG = green * (1 - steep);
  if (out) { const k1 = steep * .9 * (1 - white), k2 = wG * .8, lr = lum + (.17 - lum) * .45 * steep; let R = r + (lr * 1.05 + .02 - r) * k1, G = g + (lr * .99 + .02 - g) * k1, B = b + (lr * .91 + .02 - b) * k1; R += ((lum + (R - lum) * 1.14) * .97 - R) * k2; G += ((lum + (G - lum) * 1.14) * 1.04 - G) * k2; B += ((lum + (B - lum) * 1.14) * .9 - B) * k2; out[0] = Math.max(0, R); out[1] = Math.max(0, G); out[2] = Math.max(0, B); }
  // Trockenes Grasland ist im Luftbild gelbbraun, nackte Erde eher rötlich
  return dry > 0 ? Math.max(wG, dry * (1 - green) * step(1.15, 1.4, r / Math.max(b, .001)) * (1 - white) * (1 - step(1.2, 1.45, r / Math.max(g, .001))) * (1 - steep)) : wG;
}

// ---------- Shader ----------
/** GLSL für den Fragment-Shader. Davor gehört `G.head()` (Stufe) oder `G.head(true)` (ferne Kacheln: keine Fotos, nur Farbkorrektur und Schnee).
 *  Aufruf: `Soil so = soil(luftbildfarbe, ortInDerWelt, normaleInDerWelt, abstandZurKamera);` danach `so.albedo`, `so.normal` (Welt), `so.rough`, `so.snow` */
export const SOIL_GLSL = /* glsl */`
#ifndef SOIL_LEVEL
#define SOIL_LEVEL 3
#endif
struct Soil { vec3 albedo; vec3 normal; float rough; float snow; };
uniform vec4 uSoilA; uniform vec4 uSoilB; uniform vec4 uSoilG; uniform float uSoilT; uniform float uSoilW;
float soilHash(ivec2 p) { uint h = uint(p.x) * 0x9E3779B1u ^ uint(p.y) * 0x85EBCA77u; h ^= h >> 15; h *= 0x2C1B3C6Du; h ^= h >> 12; h *= 0x297A2D39u; h ^= h >> 15; return float(h & 0xFFFFu) / 65535.0; }
float soilNoise(vec2 p) { vec2 f = floor(p), t = p - f; t = t * t * (3.0 - 2.0 * t); ivec2 i = ivec2(f); return mix(mix(soilHash(i), soilHash(i + ivec2(1, 0)), t.x), mix(soilHash(i + ivec2(0, 1)), soilHash(i + ivec2(1, 1)), t.x), t.y); }
// Schnee: über der Grenze geschlossen, um sie herum in Flecken, an Sonnenhängen später, auf steilem Fels gar nicht
float soilSnow(vec3 p, float up, float nz) {
  float band = uSoilA.y, big = soilNoise(p.xz * 0.004), mid = soilNoise(p.xz * 0.031), fine = soilNoise(p.xz * 0.23);
  float k = (p.y - (uSoilA.x + (big - 0.5) * band * 1.2 + nz * uSoilA.w * 170.0)) / band;
  return smoothstep(-0.1, 0.1, k + (mid - 0.5) * 1.1 + (fine - 0.5) * 0.3) * smoothstep(0.42 - 0.1 * clamp(k, 0.0, 2.0), 0.74, up);
}
#ifndef SOIL_PLAIN
uniform highp sampler2DArray uSoilC; uniform vec3 uSoilAvg[8];
// Kachelbreite in Metern und Rauheit je Schicht: Gras, Waldboden, Erde, Schotter, Fels, Sand, Schnee, Asphalt
const float SOIL_SIZE[8] = float[8](1.7, 2.3, 2.4, 2.1, 5.0, 3.2, 3.4, 2.6);
const float SOIL_ROUGH[8] = float[8](0.9, 0.95, 0.95, 0.9, 0.86, 0.92, 0.6, 0.82);
// Wie stark die vergrößerte Struktur mitspielt: Blätter und Halme sehen vergrößert falsch aus, Fels und Sand nicht
const float SOIL_BIG[8] = float[8](0.2, 0.3, 0.5, 0.4, 1.0, 0.55, 0.6, 0.35);
// Das Foto als Abweichung von seiner mittleren Farbe: So bleibt die Farbe des Luftbilds, und aus der Ferne ändert sich nichts
vec3 soilRatio(vec3 t, vec3 avg) { return clamp(mix(vec3(dot(t, vec3(0.3, 0.59, 0.11)) / dot(avg, vec3(0.3, 0.59, 0.11))), t / max(avg, vec3(0.004)), 0.75), 0.25, 3.0); }
#if SOIL_LEVEL < 2
// Einfache Stufen: nur die Farbe, eben aufgelegt, kein Relief. Stufe 0 schaut je Bildpunkt ein einziges Mal ins Foto
vec3 soilTex(int i, vec2 p, vec2 dx, vec2 dy, float kF, float kC) {
  float s = 1.0 / SOIL_SIZE[i], L = float(i); vec3 avg = uSoilAvg[i], r = 1.0 + (soilRatio(textureGrad(uSoilC, vec3(p * s, L), dx * s, dy * s).rgb, avg) - 1.0) * kF;
#if SOIL_LEVEL == 1
  const mat2 R = mat2(0.7986, 0.6018, -0.6018, 0.7986); float sc = s * 0.217; r *= 1.0 + (soilRatio(textureGrad(uSoilC, vec3(R * p * sc + 0.37, L), R * dx * sc, R * dy * sc).rgb, avg) - 1.0) * SOIL_BIG[i] * kC;
#endif
  return r;
}
#else
uniform highp sampler2DArray uSoilR;
// Ebener Boden: einmal fein, einmal gedreht und fünfmal so groß, damit sich nichts sichtbar wiederholt. n: Neigung der Oberfläche in Weltachsen
void soilFlat(int i, vec2 p, vec2 dx, vec2 dy, float kF, float kC, out vec3 r, out vec3 n, out float h) {
  float s = 1.0 / SOIL_SIZE[i], L = float(i), sc = s * 0.217; vec3 avg = uSoilAvg[i]; const mat2 R = mat2(0.7986, 0.6018, -0.6018, 0.7986);
  vec2 q = R * p * sc + 0.37; vec4 cc = textureGrad(uSoilC, vec3(q, L), R * dx * sc, R * dy * sc), rc = textureGrad(uSoilR, vec3(q, L), R * dx * sc, R * dy * sc);
  r = 1.0 + (soilRatio(cc.rgb, avg) - 1.0) * SOIL_BIG[i] * kC; vec2 nc = (rc.rg * 2.0 - 1.0) * SOIL_BIG[i] * kC, nw = vec2(nc.x * 0.7986 - nc.y * 0.6018, -nc.x * 0.6018 - nc.y * 0.7986); h = rc.b;
  if (kF > 0.003) { vec4 cf = textureGrad(uSoilC, vec3(p * s, L), dx * s, dy * s), rf = textureGrad(uSoilR, vec3(p * s, L), dx * s, dy * s); r *= 1.0 + (soilRatio(cf.rgb, avg) - 1.0) * kF; vec2 nf = (rf.rg * 2.0 - 1.0) * kF; nw += vec2(nf.x, -nf.y); h = mix(h, rf.b, kF); }
  n = vec3(nw.x, 0.0, nw.y);
}
// Fels an steilen Hängen: von drei Seiten aufgelegt, damit sich an Wänden nichts in die Länge zieht
void soilCliff(vec3 wp, vec3 wn, vec3 dx, vec3 dy, float kC, out vec3 r, out vec3 n, out float h) {
  float s = 1.0 / SOIL_SIZE[4], t = 0.0; vec3 avg = uSoilAvg[4], bw = pow(abs(wn), vec3(4.0)); bw /= bw.x + bw.y + bw.z; r = vec3(0.0); n = vec3(0.0); h = 0.0;
  // Das Foto nach einem groben Rauschen verschieben: so reihen sich seine Kacheln nicht sichtbar aneinander
  vec2 wv = vec2(soilNoise(wp.xz * 0.06 + wp.y * 0.05), soilNoise(wp.zx * 0.06 - wp.y * 0.05 + 23.0)) - 0.5; wp += vec3(wv.x, wv.y - wv.x, wv.y) * 2.4;
  if (bw.y > 0.05) { vec2 u = wp.xz * s, a = dx.xz * s, b = dy.xz * s; vec4 c = textureGrad(uSoilC, vec3(u, 4.0), a, b), m = textureGrad(uSoilR, vec3(u, 4.0), a, b); vec2 e = m.rg * 2.0 - 1.0; r += bw.y * soilRatio(c.rgb, avg); n += bw.y * vec3(e.x, 0.0, -e.y); h += bw.y * m.b; t += bw.y; }
  if (bw.z > 0.05) { vec2 u = vec2(wp.x, -wp.y) * s, a = vec2(dx.x, -dx.y) * s, b = vec2(dy.x, -dy.y) * s; vec4 c = textureGrad(uSoilC, vec3(u, 4.0), a, b), m = textureGrad(uSoilR, vec3(u, 4.0), a, b); vec2 e = m.rg * 2.0 - 1.0; r += bw.z * soilRatio(c.rgb, avg); n += bw.z * vec3(e.x, e.y, 0.0); h += bw.z * m.b; t += bw.z; }
  if (bw.x > 0.05) { vec2 u = vec2(wp.z, -wp.y) * s, a = vec2(dx.z, -dx.y) * s, b = vec2(dy.z, -dy.y) * s; vec4 c = textureGrad(uSoilC, vec3(u, 4.0), a, b), m = textureGrad(uSoilR, vec3(u, 4.0), a, b); vec2 e = m.rg * 2.0 - 1.0; r += bw.x * soilRatio(c.rgb, avg); n += bw.x * vec3(0.0, e.y, e.x); h += bw.x * m.b; t += bw.x; }
  r /= t;
  // Dasselbe Foto noch einmal größer und gedreht; ein grobes Rauschen entscheidet, wo welches gilt. So fällt die Wiederholung nicht mehr auf
  float pick = smoothstep(0.38, 0.62, soilNoise(vec2(wp.x + wp.z, wp.y) * 0.11 + 7.0));
  if (pick > 0.01) { vec2 u = (bw.y > max(bw.x, bw.z) ? wp.xz : bw.z > bw.x ? vec2(wp.x, wp.y) : vec2(wp.z, wp.y)) * s * 0.37, a = (bw.y > max(bw.x, bw.z) ? dx.xz : bw.z > bw.x ? dx.xy : dx.zy) * s * 0.37, b = (bw.y > max(bw.x, bw.z) ? dy.xz : bw.z > bw.x ? dy.xy : dy.zy) * s * 0.37; const mat2 R = mat2(0.8, 0.6, -0.6, 0.8); r = mix(r, soilRatio(textureGrad(uSoilC, vec3(R * u + 0.31, 4.0), R * a, R * b).rgb, avg), pick * 0.85); n *= 1.0 - 0.5 * pick; }
  r = 1.0 + (r - 1.0) * kC; n *= kC * 1.3 / t; h /= t;
}
#endif
#endif
// Glitzern im Schnee: einzelne Körner werfen die Sonne zurück, nur aus der Nähe. n, v (zur Kamera) und l (zur Sonne) im selben Raum. Ergebnis mal Schneemenge auf die fertige Farbe aufschlagen
float soilSparkle(vec3 wp, vec3 n, vec3 v, vec3 l, float dist) {
  float fade = 1.0 - smoothstep(8.0, 30.0, dist); if (fade < 0.01) return 0.0;
  ivec2 cell = ivec2(floor(wp.xz * (dist < 7.0 ? 260.0 : 70.0))); if (soilHash(cell) < 0.93) return 0.0;
  vec3 m = normalize(n + (vec3(soilHash(cell + 3), soilHash(cell + 11), soilHash(cell + 19)) - 0.5) * 1.6);
  return pow(max(dot(reflect(-l, m), v), 0.0), 24.0) * 7.0 * fade;
}
${BERG_GLSL}
// Schatten unter Bäumen sind in scharfen Luftbildern blaugrün, denn sie bekommen nur Licht vom Himmel. Ein einziger ist oft breiter als das, was man vor sich sieht: Der Boden lag dann als dunkelblauer Kies da wie Wasser am Hang.
// Wasser kommt hier nie an (das zeichnet der Aufrufer nach der Karte). Also Waldboden und Gras, und wo Stadt ist und das Bild kein Grün zeigt, grauer Belag
vec3 soilSchatten(vec3 c) {
  float l = dot(c, vec3(0.3, 0.59, 0.11)), bg = c.b / max(c.g, 0.0001), kalt = smoothstep(0.52, 0.72, bg) * smoothstep(1.0, 1.28, c.b / max(c.r, 0.0001)) * (1.0 - smoothstep(0.10, 0.22, l)); if (kalt < 0.004) return c;
  float hell = mix(1.0, pow(0.125 / clamp(l, 0.012, 0.125), 0.65), smoothstep(0.95, 1.05, bg)); return mix(c, mix(vec3(0.70, 1.25, 0.40), vec3(1.02, 1.0, 0.93), uSoilA.z * smoothstep(0.85, 1.0, bg)) * l * hell, kalt); }
Soil soilTal(vec3 c, vec3 wp, vec3 wn, float dist) {
#ifndef SOIL_PLAIN
  c = soilSchatten(c);
#endif
  Soil S; float up = wn.y, lum = dot(c, vec3(0.3, 0.59, 0.11)), hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), sat = (hi - lo) / max(hi, 0.001);
  float steep = 1.0 - smoothstep(0.60, 0.80, up), green = smoothstep(0.9, 1.02, c.g / max(c.r, 0.001)) * smoothstep(1.05, 1.3, c.g / max(c.b, 0.001)), white = smoothstep(0.5, 0.72, lum) * (1.0 - smoothstep(0.12, 0.32, sat)), rest = 1.0 - steep, wG = green * rest;
  // Schnee aus der Rechnung, und wo das Luftbild nahe der Grenze schon Weiß zeigt (Gletscher, Firnfelder)
  float snow = max(soilSnow(wp, up, wn.z), white * rest * smoothstep(-2.5, -0.6, (wp.y - uSoilA.x) / uSoilA.y));
  // Steile Hänge sind Fels mit waagrechten Bänken, egal was das Luftbild dort in die Länge zieht. Wiesen etwas frischer, als der Satellit sie sieht
  vec3 t = mix(c, vec3(mix(lum, 0.17, 0.45 * steep)) * vec3(1.05, 0.99, 0.91) + 0.02, steep * 0.9 * (1.0 - white));
  if (steep > 0.01) t *= 1.0 + steep * (1.0 - smoothstep(300.0, 900.0, dist)) * ((soilNoise(vec2((wp.x + wp.z) * 0.035, wp.y * 0.33)) - 0.5) * 0.4 + (soilNoise(vec2(wp.x - wp.z, wp.y * 1.7) * 0.021) - 0.5) * 0.3);
  t = mix(t, (vec3(lum) + (t - lum) * 1.14) * vec3(0.97, 1.04, 0.9), wG * 0.8);
  // Wo der Schnee gerade weggetaut ist, liegt das Gras noch braun und platt
  t *= mix(vec3(1.0), vec3(0.76, 0.68, 0.52), smoothstep(0.03, 0.45, snow) * rest);
  // Ichu im Hochland: aufrechte Büschel verdecken den Boden umso mehr, je flacher man darüber blickt. Nah stehen sie als Netz da, darum erst ab etwa 20 m
  if (uSoilT > 0.0) { float k = uSoilT * smoothstep(2900.0, 3250.0, wp.y) * (1.0 - smoothstep(4650.0, 4950.0, wp.y)) * smoothstep(0.66, 0.88, up) * (1.0 - 0.75 * green) * (1.0 - snow) * smoothstep(8.0, 45.0, dist);
    if (k > 0.01) { float f = 0.35 + 0.8 * soilNoise(wp.xz * 0.019) + 0.7 * soilNoise(wp.xz * 0.13 + 7.0), nah = 1.0 - smoothstep(120.0, 420.0, dist), b = 1.0 - exp(-0.075 * f / max(dot(normalize(cameraPosition - wp), wn), 0.012)); b = mix(b, b * smoothstep(0.32, 0.62, soilNoise(wp.xz * 0.62 + 3.0)) * 1.5, nah * (1.0 - b)); t = mix(t, vec3(0.29, 0.222, 0.092) * (0.8 + 0.4 * soilNoise(wp.xz * 0.05 + 11.0)), k * min(b, 1.0) * 0.85); } }
  const vec3 SNOW = vec3(0.78, 0.82, 0.88);
  S.albedo = mix(t, SNOW, snow); S.normal = wn; S.rough = mix(0.95, 0.6, snow); S.snow = snow;
#ifndef SOIL_PLAIN
  vec3 dx = dFdx(wp), dy = dFdy(wp); float kF = uSoilB.x * (1.0 - smoothstep(uSoilB.z * 0.3, uSoilB.z, dist)), kC = uSoilB.x * (1.0 - smoothstep(uSoilB.w * 0.35, uSoilB.w, dist));
  if (max(kF, kC) < 0.003) return S;
  float city = uSoilA.z, dark = 1.0 - smoothstep(0.03, 0.075, lum), bright = smoothstep(0.16, 0.34, lum), warm = (1.0 - green) * smoothstep(1.15, 1.4, c.r / max(c.b, 0.001)) * (1.0 - white), pale = white * (1.0 - green), /* Kern: In der Stadt ist eine schräge Kante am Gehweg noch kein Geröllhang */ scree = 1.0 - mix(smoothstep(0.80, 0.93, up), smoothstep(0.50, 0.72, up), city);
  float grey = max(0.0, 1.0 - green - warm - pale), road = city * (1.0 - scree); float w[8];
  w[0] = wG * (1.0 - 0.7 * dark); w[1] = wG * 0.7 * dark; w[2] = warm * rest * (1.0 - bright); w[5] = (warm * bright + pale * (1.0 - road)) * rest; w[3] = grey * rest * (1.0 - road); w[7] = (grey + pale) * rest * road; w[4] = steep; w[6] = 0.0;
  /* Kern: Im Ort liegt auf grauem, ebenem Boden festgetretene Erde und kein grober Bruchstein. Der lag als Geröllstreifen zwischen Weg und Fahrbahn */ { float tritt = max(0.75 * smoothstep(0.08, 0.3, city) * (1.0 - scree), 0.95 * uSoilW * smoothstep(0.75, 0.93, up)); w[2] += w[3] * tritt; w[3] *= 1.0 - tritt; }
  /* Hochland der Anden: zwischen den Horsten liegt Grus und Kies, nicht weiche Erde */ { float grus = w[2] * 0.55 * uSoilT; w[2] -= grus; w[3] += grus; }
  // Zwischen dichten Halmen liegt der Boden im Schatten und nimmt deren Farbe an
  vec3 shade = mix(vec3(1.0), vec3(0.36, 0.4, 0.28), uSoilG.w * min(1.0, w[0] + 0.6 * w[1]) * (1.0 - smoothstep(uSoilG.z * 0.5, uSoilG.z, distance(wp.xz, uSoilG.xy))) * (1.0 - smoothstep(8.0, 26.0, dist)));
  // Ab mittlerer Entfernung trägt der Boden die Büschel selbst: helle Spitzen, dunkle Lücken. Nur so fein, wie ein Bildpunkt noch auflöst, sonst flimmert es
  float tuftK = min(1.0, w[0] + 0.6 * w[1]) * smoothstep(uSoilG.z * 0.3, uSoilG.z * 0.9 + 0.01, dist) * (1.0 - smoothstep(70.0, 130.0, dist));
  if (tuftK > 0.01) { float px = max(length(dx.xz), length(dy.xz)), m = (soilNoise(wp.xz * 2.7) - 0.5) * (1.0 - smoothstep(0.12, 0.4, px * 2.7)) + (soilNoise(wp.xz * 0.9 + 31.0) - 0.5) * 0.8 * (1.0 - smoothstep(0.12, 0.4, px * 0.9)) + (soilNoise(wp.xz * 7.0 + 9.0) - 0.5) * 0.6 * (1.0 - smoothstep(0.12, 0.4, px * 7.0));
    shade *= 1.0 + tuftK * m * vec3(0.5, 0.56, 0.36); }
  // Rand des Schnees aus der Nähe: scharf und ausgefranst statt als grauer Schleier
  float edge = (soilNoise(wp.xz * 2.3) - 0.5) * 0.5 + (soilNoise(wp.xz * 9.0) - 0.5) * 0.22;
  /* Kern: Böschungen und Kanten am Weg tragen oft die Normale des Bodens daneben. Ob eine Fläche steht, sagt deshalb ihre wahre Lage: Von oben aufgelegt, zog sich der Kies an ihnen zu senkrechten Streifen */ vec3 gn = cross(dx, dy); gn /= max(length(gn), 1e-12); bool steht = abs(gn.y) < 0.5; vec3 wq = steht ? gn : wn;
#if SOIL_LEVEL < 2
  bool bw = steht || bergWand(wp, wn);
#else
  bool bw = steht;
#endif
  vec2 bp = bergAuf(wp, wq, bw), bx = bergAuf(dx, wq, bw), by = bergAuf(dy, wq, bw); // Berg:
#if SOIL_LEVEL == 0
  int top = 0; float best = 0.0; for (int i = 0; i < 8; i++) if (w[i] > best) { best = w[i]; top = i; }
  float sE = mix(snow, smoothstep(0.42, 0.58, snow + edge), kF); if (sE > 0.5) top = 6;
  S.albedo = mix(t * shade, SNOW, sE) * soilTex(top, bp, bx, by, kF, 0.0); S.rough = mix(SOIL_ROUGH[top], SOIL_ROUGH[6], sE); S.snow = sE;
#elif SOIL_LEVEL == 1
  vec3 aR = vec3(0.0); float aQ = 0.0, aW = 0.0;
  for (int i = 0; i < 8; i++) { if (w[i] < 0.05) continue; float b = w[i] * w[i]; aR += b * soilTex(i, bp, bx, by, kF, kC); aQ += b * SOIL_ROUGH[i]; aW += b; }
  if (aW > 0.0) { aR /= aW; aQ /= aW; } else { aR = vec3(1.0); aQ = 0.95; }
  float sE = mix(snow, smoothstep(0.42, 0.58, snow + edge), kC); S.albedo = t * aR * shade; S.rough = aQ; S.snow = sE;
  if (sE > 0.002) { S.albedo = mix(S.albedo, SNOW * soilTex(6, wp.xz, dx.xz, dy.xz, kF, kC), sE); S.rough = mix(aQ, SOIL_ROUGH[6], sE); }
#else
  vec3 aR = vec3(0.0), aN = vec3(0.0); float aH = 0.0, aQ = 0.0, aW = 0.0;
  for (int i = 0; i < 8; i++) { if (w[i] < 0.02) continue; vec3 r, n; float h; if (i == 4) soilCliff(wp, wn, dx, dy, kC, r, n, h); else soilFlat(i, bp, bx, by, kF, kC, r, n, h);
    float b = w[i] * (0.35 + h); b *= b * b; aR += b * r; aN += b * n; aH += b * h; aQ += b * SOIL_ROUGH[i]; aW += b; }
  if (aW > 0.0) { aR /= aW; aN /= aW; aH /= aW; aQ /= aW; } else { aR = vec3(1.0); aH = 0.5; aQ = 0.95; }
  S.albedo = t * aR * shade; S.rough = aQ; S.snow = 0.0;
  if (snow > 0.002) { // Steine und Buckel schauen am Rand noch heraus
    float sE = mix(snow, smoothstep(0.42, 0.58, snow + edge + (aH - 0.5) * -0.14), kC); vec3 r, n; float h; soilFlat(6, wp.xz, dx.xz, dy.xz, kF, kC, r, n, h);
    S.albedo = mix(S.albedo, SNOW * r, sE); aN = mix(aN, n * 0.8, sE); S.rough = mix(S.rough, SOIL_ROUGH[6], sE); S.snow = sE;
  }
  S.normal = normalize(wn + aN * uSoilB.y);
#endif
#endif
  return S;
}
// Im Gebirge übernimmt an Hängen und über der Baumgrenze worldhangglsl.ts. Der Rand ist weich, der übliche Boden rechnet nur, wo er noch zu sehen ist
#ifdef BERG
uniform mat4 projectionMatrix;
// Richtung der gezeichneten Fläche. Aus dFdx(wp) wäre sie voller Körner: Weit weg vom Start der Strecke ist die Stelle in der Welt nur auf etwa einen Zentimeter genau. Die Tiefe des Bildpunkts ist es viel besser, und ihr Kehrwert ist auf jeder Fläche eine Ebene
vec3 hangFlaeche(vec3 wp) {
  vec3 v = (viewMatrix * vec4(wp, 1.0)).xyz; vec2 p = vec2(projectionMatrix[0][0], projectionMatrix[1][1]), nd = v.xy * p / -v.z, px = 2.0 * gl_FragCoord.xy / max(nd + 1.0, 0.0001); float t = gl_FragCoord.w;
  vec2 n = vec2(dFdx(t), dFdy(t)) * p * px * 0.5; vec3 g = (vec4(n, dot(n, nd / p) - t, 0.0) * viewMatrix).xyz; return g * (g.y < 0.0 ? -1.0 : 1.0) / max(length(g), 1e-20); }
#endif
Soil soil(vec3 c, vec3 wp, vec3 wn, float dist) {
#ifdef BERG
  vec3 dx = dFdx(wp), dy = dFdy(wp), g = hangFlaeche(wp), weich = wn; /* Böschungen neben der Straße tragen weichere Richtungen, als sie steil sind: dort zählt die Fläche selbst */ { float ab = wn.y - g.y; /* nah auch andersherum: Wo zwei Netze fast aufeinander liegen, zeigen beide so dasselbe */ if (abs(ab) > 0.03) wn = normalize(mix(wn, g, smoothstep(0.03, 0.1, abs(ab)) * (ab > 0.0 ? 1.0 : 1.0 - smoothstep(60.0, 120.0, dist)))); } float k = hangStark(wp, wn.y); if (k < 0.004) return soilTal(c, wp, wn, dist);
  Soil H; hangBoden(c, wp, wn, dist, dx, dy, H.albedo, H.normal, H.rough, H.snow); /* Das Licht folgt halb der weichen Richtung, sonst stünden die Dreiecke einzeln da */ H.normal = normalize(H.normal + (weich - wn) * 0.55); float ewig = soilSnow(wp, wn.y, wn.z) * (1.0 - H.snow); if (ewig > 0.002) { H.albedo = mix(H.albedo, vec3(0.78, 0.82, 0.88), ewig); H.normal = normalize(mix(H.normal, wn, ewig * 0.8)); H.rough = mix(H.rough, 0.6, ewig); H.snow = max(H.snow, ewig); }
  if (k > 0.996) return H; Soil S = soilTal(c, wp, wn, dist); S.albedo = mix(S.albedo, H.albedo, k); S.normal = normalize(mix(S.normal, H.normal, k)); S.rough = mix(S.rough, H.rough, k); S.snow = mix(S.snow, H.snow, k); return S;
#else
  return soilTal(c, wp, wn, dist);
#endif
}`;
type Hooked = Material & { onBeforeCompile: Material['onBeforeCompile']; customProgramCacheKey: () => string };
/** Macht aus einem Standardmaterial einen Boden: `map` ist das Luftbild (oder `color` die Farbe), dazu kommen Struktur, Relief und Schnee. far: ferne Kacheln ohne Fotos.
 *  Für Materialien, die nichts anderes am Shader ändern. Die Welt mit ihrem eigenen Bodenshader bindet SOIL_GLSL selbst ein (siehe Bericht) */
export function grounded<T extends Material>(mat: T, G: Ground, far = false, key = 'boden'): T {
  const m = mat as unknown as Hooked;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, G.U);
    sh.vertexShader = 'varying vec3 vSoilW; varying vec3 vSoilN;\n' + sh.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvSoilW = (modelMatrix * vec4(transformed, 1.0)).xyz; vSoilN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = G.head(far) + 'varying vec3 vSoilW; varying vec3 vSoilN;\n' + SOIL_GLSL + '\n' + sh.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\nSoil so = soil(diffuseColor.rgb, vSoilW, normalize(vSoilN), distance(vSoilW, cameraPosition)); diffuseColor.rgb = so.albedo;')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = so.rough;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize((viewMatrix * vec4(so.normal, 0.0)).xyz);')
      .replace('#include <opaque_fragment>', '#include <opaque_fragment>\n#if NUM_DIR_LIGHTS > 0\nif (so.snow > 0.05) gl_FragColor.rgb *= 1.0 + so.snow * soilSparkle(vSoilW, normal, normalize(vViewPosition), directionalLights[0].direction, distance(vSoilW, cameraPosition));\n#endif');
  };
  m.customProgramCacheKey = () => key + G.key(far); if (!far) G.watch(mat); return mat;
}

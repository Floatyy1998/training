// Wasser der 3D-Welt: Kanal, See, Fluss, Meer, Hafen, Teich. Ein Material für flache Wasserflächen, das den Himmel spiegelt, zur Sonne hin glitzert,
// am Ufer heller und klarer wird, sich kräuselt und in engen Kanälen die Hauswände statt des Himmels zeigt. Texturen in public/world/wasser (selbst erzeugt, Grund: Poly Haven, CC0)
import { weltdatei } from './weltquelle.ts';
import { Color, Matrix4, MeshPhysicalMaterial, RepeatWrapping, SRGBColorSpace, Vector2, Vector3, Vector4, type Object3D, type PerspectiveCamera, type Texture } from 'three';
import { Bildlader } from './bildlader.ts';
import type { Tier } from './worldtier';

export type WaterKind = 'kanal' | 'see' | 'fluss' | 'meer' | 'hafen' | 'teich' | 'becken';
/** Aussehen einer Gewässerart. Farben wie im Bild gesehen (sRGB), Längen in Metern */
export type WaterLook = {
  /** Farbe im flachen und im tiefen Wasser, Farbton des Grunds, wie steinig er ist (0 Sand oder Schlamm, 1 Kiesel) */ shallow: string; deep: string; bed: string; stones: number;
  /** Sichttiefe: so weit sieht man ins Wasser */ clarity: number; /** Tiefe je Meter Abstand vom Ufer und größte Tiefe */ slope: number; max: number;
  /** Stärke der feinen Kräuselwellen, der schrägen zweiten Schar und der langen Wellen */ wave: [number, number, number]; /** Ab diesem Abstand vom Ufer sind die Wellen voll da */ calm: number;
  /** Rauheit nah und fern: fern verschwimmen die Wellen zu einem matten Glanz */ rough: [number, number];
  /** Dünung, die auch Boote hebt: Höhe in Metern für drei Wellenlängen */ swell: [number, number, number]; /** Wellenlängen dazu als Teiler von 120 m: [a, b] ergibt 120 / Wurzel(a² + b²) Meter in Richtung (a, b) */ lambda: [number, number][];
  /** Was sich statt des Himmels spiegelt, wenn Ufer oder Häuser im Weg sind: zwei Farben, zwischen denen es wechselt, Höhe, halbe Breite des Gewässers (0: unbekannt, offen) */ bank: string; bank2: string; bankH: number; half: number;
  /** Häuser am Ufer: Breite eines Hauses in Metern, dann wechselt die Farbe von Haus zu Haus und es gibt dunkle Fenster. 0: Bäume und Hänge, weicher Wechsel */ houses: number;
  /** Wie steil das Land hinter dem Ufer ansteigt (Höhe je Meter): 0 flaches Land, 0.3 Berge ringsum, die sich im Wasser spiegeln */ rise: number;
  /** Schaum am Ufer: Breite, Stärke, Brandung (Weg der anrollenden Linie in Metern, 0: keine) */ foam: [number, number, number];
  /** Wie schnell die Wellenmuster wandern, 1 ist offenes Wasser */ speed: number;
  /** Wie stark sich Himmel und Ufer spiegeln. 1 ist glattes Wasser, gekräuselte Flüsse spiegeln bei flachem Blick weniger */ spiegel?: number;
};
export const WATER: Record<WaterKind, WaterLook> = {
  kanal: { shallow: '#5f7d68', deep: '#40604f', bed: '#7c7a66', stones: 0.3, clarity: .45, slope: 4, max: 3, wave: [.1, .12, .05], calm: 1.2, rough: [.04, .1], swell: [.007, .004, .004], lambda: [[20, 0], [0, 36], [12, 9]], bank: '#b9744f', bank2: '#d8b98c', bankH: 12, half: 4.5, houses: 9, rise: 0, foam: [.14, .06, 0], speed: .55 },
  see: { shallow: '#4fb3a6', deep: '#12466e', bed: '#c9c4b4', stones: 1, clarity: 6, slope: .45, max: 22, wave: [.15, .11, .1], calm: 9, rough: [.045, .13], swell: [.02, .012, .01], lambda: [[10, 0], [0, 16], [5, 3]], bank: '#33472b', bank2: '#5d6b45', bankH: 16, half: 0, houses: 0, rise: 0, foam: [.3, .07, 0], speed: .8 },
  fluss: { shallow: '#7a7850', deep: '#414a36', bed: '#8d8467', stones: 0.5, clarity: .5, slope: .7, max: 5, wave: [.13, .1, .05], calm: 3, rough: [.045, .12], swell: [.01, .006, .005], lambda: [[15, 0], [0, 24], [9, 7]], bank: '#34482a', bank2: '#5f6f3f', bankH: 9, half: 0, houses: 0, rise: 0, foam: [.25, .05, 0], speed: .8 },
  meer: { shallow: '#3aa39f', deep: '#0c3560', bed: '#e2d3ac', stones: 0.25, clarity: 5, slope: .12, max: 60, wave: [.2, .15, .26], calm: 14, rough: [.055, .17], swell: [.12, .07, .05], lambda: [[3, 0], [0, 5], [6, 5]], bank: '#6b6a58', bank2: '#8a8468', bankH: 0, half: 0, houses: 0, rise: 0, foam: [2.2, .85, 7], speed: 1 },
  hafen: { shallow: '#3f6b6c', deep: '#1c3a46', bed: '#6a6a5c', stones: 0.3, clarity: 1.4, slope: 3, max: 9, wave: [.13, .1, .09], calm: 5, rough: [.045, .13], swell: [.025, .015, .01], lambda: [[10, 0], [0, 16], [8, 6]], bank: '#7a6a58', bank2: '#b9a98c', bankH: 8, half: 0, houses: 14, rise: 0, foam: [.2, .12, 0], speed: .8 },
  /* Zierbecken: flach, klar, heller Stein am Grund, darüber der Himmel */ becken: { shallow: '#8d9a88', deep: '#5f7269', bed: '#a29a84', stones: .05, clarity: .75, slope: .3, max: .7, wave: [.05, .03, 0], calm: 2, rough: [.03, .07], swell: [.002, .001, .001], lambda: [[24, 0], [0, 40], [15, 12]], bank: '#8f8a74', bank2: '#a8a088', bankH: 5, half: 0, houses: 0, rise: 0, foam: [.1, 0, 0], speed: .5 },
  teich: { shallow: '#5d6a45', deep: '#2c3824', bed: '#6c6448', stones: 0.2, clarity: .6, slope: .3, max: 2, wave: [.05, .03, 0], calm: 2, rough: [.03, .07], swell: [.002, .001, .001], lambda: [[24, 0], [0, 40], [15, 12]], bank: '#33472b', bank2: '#56683c', bankH: 7, half: 0, houses: 0, rise: 0, foam: [.1, 0, 0], speed: .4 },
};

/** Raster, in dem alle Muster aufgehen: der Nullpunkt der Muster springt nur um Vielfache davon, so bleiben die Zahlen im Bild klein und genau */
const P = 120, G = 9.81, SIZE = { a: 2.5, a2: 6, b: 40, gust: 120, foam: 3, bed: 2.4 }, RINGS = 6;

export type WaterMaps = { a: Texture; b: Texture | null; gust: Texture | null; foam: Texture | null; bed: Texture | null; dispose: () => void };
/** Lädt, was die Stufe braucht: Stufe 0 nur kleine Kräuselwellen, Stufe 1 dazu lange Wellen und Böen, ab Stufe 2 alles in voller Größe mit Schaum und Grund */
export async function waterMaps(tier: Tier, anisotropy = 8, base = weltdatei('world/wasser/')): Promise<WaterMaps> {
  const L = new Bildlader(), all: Texture[] = [], get = async (name: string, color = false) => { const t = await L.sicher(base + name + '.webp'); t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = anisotropy; if (color) t.colorSpace = SRGBColorSpace; all.push(t); return t; };
  const k = tier >= 2 ? '' : '_k', [a, b, gust, foam, bed] = await Promise.all([get('wellen_a' + k), tier >= 1 ? get('wellen_b' + k) : null, tier >= 1 ? get('boe') : null, tier >= 2 ? get('schaum') : null, tier >= 2 ? get('grund', true) : null]);
  return { a, b, gust, foam, bed, dispose: () => all.forEach(t => t.dispose()) };
}

/** Spiegelbild von außen (mirror.ts): Bild, Abbildung von der Welt ins Bild, an oder aus, Höhe der gespiegelten Fläche */
export type MirrorIn = { tex: { value: Texture | null }; mat: { value: Matrix4 }; on: { value: number }; y: { value: number } };
/** Tiefe der Szene ohne Wasser, als eigenes Bild (nicht der Tiefenspeicher, in den gerade gezeichnet wird) */
export type DepthIn = { tex: Texture; near: number; far: number; width: number; height: number };
export type WaterOpts = {
  tier: Tier; maps: WaterMaps; kind?: WaterKind;
  /** Richtung zur Sonne und ihr Licht (Farbe mal Stärke, wie beim DirectionalLight) */ sun: Vector3; sunColor?: Color;
  /** Licht vom Himmel auf eine waagrechte Fläche zusätzlich zum Umgebungsbild: Himmelsfarbe des HemisphereLight mal seine Stärke (in der Welt 0,28 mit Umgebungsbild, 1,5 ohne) */ ambient?: Color;
  /** Himmel für die Spiegelung ohne Umgebungsbild: am Horizont und oben */ skyLow?: Color; skyHigh?: Color;
  /** Das Himmelsbild der Welt (obere Hälfte eines Rundumbilds, so wie worldlook es auf die Himmelskugel legt) und deren Drehung: dann spiegeln sich auch ohne Umgebungsbild die echten Wolken */ sky?: { tex: Texture; turn: number } | null;
  /** Woher der Wind kommt, als Richtung, in die die Wellen laufen (x nach Osten, z nach Süden) */ wind?: [number, number];
  mirror?: MirrorIn | null; depth?: DepthIn | null;
};
export type WaterMake = {
  /** Maske der Kachel als alphaMap: wo ist Wasser. cover: Ausdruck in GLSL über wMask (Standard wie bisher: 1 - Blau) */ mask?: Texture | null; cover?: string; /** Breite und Tiefe der Fläche in Metern (x, z), über die die Maske reicht: Dann liegt unter Brücken und davor ihr dunkles Spiegelbild. Die Maske trägt dort im Grün den Wert 60 */ feld?: [number, number]; /** Zierbecken in der Maske, je vier Werte 0 bis 1: links, oben, rechts, unten. Flaches, klares Wasser über hellem Stein */ klar?: number[];
  /** Abstand zum Ufer aus der Maske: Ausdruck über wMask, z. B. 'wMask.g'. Gespeichert ist die Wurzel: Wert = Wurzel(Abstand / reach), also 0 am Ufer und 1 ab reach Metern (Standard 200). So ist es am Ufer fein und reicht trotzdem weit */ shoreTex?: string; reach?: number;
  /** Eigene Werte je Ecke: shore (Abstand zum Ufer in Metern), flow (Strömung in m/s als x, z), drop (um so viel liegt die Fläche tiefer als die Ecke) */ shore?: boolean; flow?: boolean; drop?: boolean;
  /** Abstand zum Ufer, wenn nichts davon geliefert wird */ shoreDefault?: number;
  /** Weicher Rand statt hartem Schnitt an der Maske */ soft?: boolean;
};

const lin = (hex: string) => new Color(hex), k2 = (l: [number, number]) => { const s = 2 * Math.PI / P; return [l[0] * s, l[1] * s] as const; };
/** Dieselbe Dünung wie im Bild, für alles, was schwimmt: Höhe der Wasserfläche über ihrer Ruhelage */
export function swellAt(look: WaterLook, x: number, z: number, time: number) {
  let h = 0; for (let i = 0; i < 3; i++) { const [kx, kz] = k2(look.lambda[i]), w = Math.sqrt(G * Math.hypot(kx, kz)); h += look.swell[i] * Math.sin(kx * x + kz * z - w * time * look.speed); } return h;
}

const VERT_HEAD = `varying vec3 vWp;
#ifdef W_SHORE_ATTR
attribute float shore; varying float vShore;
#endif
#ifdef W_FLOW
attribute vec2 flow; varying vec2 vFlow;
#endif
#ifdef W_DROP
attribute float drop;
#endif
`, VERT_BODY = `#include <begin_vertex>
#ifdef W_DROP
transformed.y -= drop;
#endif
vWp = (modelMatrix * vec4(transformed, 1.0)).xyz;
#ifdef W_SHORE_ATTR
vShore = shore;
#endif
#ifdef W_FLOW
vFlow = flow;
#endif`;

const FRAG_HEAD = `varying vec3 vWp;
#ifdef W_SHORE_ATTR
varying float vShore;
#endif
#ifdef W_FLOW
varying vec2 vFlow; uniform vec3 uFlowP;
#endif
uniform vec2 uOrigin; uniform vec4 uOffAB; uniform vec4 uOffCD; uniform vec2 uOffF;
uniform sampler2D tA; uniform sampler2D tB; uniform sampler2D tGust; uniform sampler2D tFoam; uniform sampler2D tBed;
uniform vec3 uSun; uniform vec3 uSunCol; uniform vec3 uAmbient; uniform vec3 uSkyLow; uniform vec3 uSkyHigh;
uniform vec3 uShallow; uniform vec3 uDeep; uniform vec3 uBed; uniform vec3 uBank; uniform vec3 uBank2; uniform vec2 uBankP; uniform vec3 uBody; uniform vec4 uWave; uniform vec4 uLook; uniform vec4 uFoam; uniform float uStones; uniform float uSpiegel; uniform vec2 uShoreP; uniform vec2 uFeld;
#ifdef W_KLAR
uniform vec4 uKlar[W_KLAR];
#endif
uniform vec4 uSwell[3]; uniform vec4 uRing[${RINGS}]; uniform vec2 uProj;
#ifdef W_MIRROR
uniform sampler2D uMirrorTex; uniform mat4 uMirror; uniform float uMirrorOn; uniform float uMirrorY;
#endif
#ifdef W_DEPTH
uniform sampler2D tDepth; uniform vec4 uDepthP;
#endif
#ifdef W_SKY
uniform sampler2D tSky; uniform vec2 uSkyP;
#endif
vec3 wTex(sampler2D t, vec2 uv) { return texture2D(t, uv).xyz * 2.0 - 1.0; }
float wNoise(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
#ifdef W_SHORE_TEX
float wShoreOf(vec4 wMask) { return W_SHORE_TEX; }
#endif
`;

// Nach der Grundfarbe: alles, was das Wasser an diesem Punkt ausmacht. Die Namen beginnen mit w, damit sie sich mit nichts beißen
const FRAG_FIELD = `#include <color_fragment>
vec3 wV = normalize(cameraPosition - vWp); float wDist = distance(cameraPosition, vWp); vec2 wP = vWp.xz - uOrigin;
float wCover = 1.0, wShore = uShoreP.x, wZier = 0.0;
// Richtung zum nächsten Ufer: dorthin, wo der Uferabstand am schnellsten kleiner wird
vec2 wToBank = vec2(0.0); float wGrad = 0.0;
#ifdef USE_ALPHAMAP
vec4 wMask = texture2D(alphaMap, vAlphaMapUv); wCover = W_COVER;
#ifdef W_KLAR
for (int i = 0; i < W_KLAR; i++) { vec4 k = uKlar[i]; if (all(greaterThan(vAlphaMapUv, k.xy)) && all(lessThan(vAlphaMapUv, k.zw))) wZier = 1.0; }
#endif
#ifdef W_SHORE_TEX
{ float v0 = wShoreOf(wMask); wShore = v0 * v0 * uShoreP.y;
#if W_TIER >= 1
  vec2 e = 1.5 / vec2(textureSize(alphaMap, 0)), guv = vec2(wShoreOf(texture2D(alphaMap, vAlphaMapUv + vec2(e.x, 0.0))) - wShoreOf(texture2D(alphaMap, vAlphaMapUv - vec2(e.x, 0.0))), wShoreOf(texture2D(alphaMap, vAlphaMapUv + vec2(0.0, e.y))) - wShoreOf(texture2D(alphaMap, vAlphaMapUv - vec2(0.0, e.y))));
  vec2 ax = dFdx(vWp.xz), ay = dFdy(vWp.xz), ux = dFdx(vAlphaMapUv), uy = dFdy(vAlphaMapUv); float det = ax.x * ay.y - ax.y * ay.x;
  if (abs(det) > 1e-12) { vec2 g = vec2(dot(guv, ux * ay.y - uy * ax.y), dot(guv, uy * ax.x - ux * ay.x)) / det; float l = length(g); if (l > 1e-7) { wToBank = -g / l; wGrad = smoothstep(0.004, 0.012, length(guv)); } }
#endif
}
#endif
#endif
#ifdef W_SHORE_ATTR
wShore = vShore;
#if W_TIER >= 1
{ vec2 ax = dFdx(vWp.xz), ay = dFdy(vWp.xz); float sx = dFdx(wShore), sy = dFdy(wShore), det = ax.x * ay.y - ax.y * ay.x;
  if (abs(det) > 1e-12) { vec2 g = vec2(sx * ay.y - sy * ax.y, sy * ax.x - sx * ay.x) / det; float l = length(g); if (l > 0.05 && l < 6.0) { wToBank = -g / l; wGrad = 1.0; } } }
#endif
#endif
float wGust = 0.5;
#if W_TIER >= 1
wGust = texture2D(tGust, wP / ${SIZE.gust.toFixed(1)} + uOffCD.zw).r;
#endif
float wCalm = mix(0.45, 1.0, smoothstep(0.0, uWave.w, wShore)) * mix(0.55, 1.3, wGust) * (1.0 - 0.6 * wZier);
// Wellen: feine Kräuselwellen, eine zweite Schar quer dazu, lange Wellen, Dünung, Ringe
vec2 wn = vec2(0.0);
#ifdef W_FLOW
vec3 wa = mix(wTex(tA, (wP - vFlow * uFlowP.x) / ${SIZE.a.toFixed(1)} + uOffAB.xy), wTex(tA, (wP - vFlow * uFlowP.y) / ${SIZE.a.toFixed(1)} + uOffAB.xy + 0.37), uFlowP.z);
#else
vec3 wa = wTex(tA, wP / ${SIZE.a.toFixed(1)} + uOffAB.xy);
#endif
wn += wa.xy * uWave.x; vec2 wa2 = vec2(0.0), wLow = vec2(0.0);
#if W_TIER >= 1
#ifdef W_FLOW
vec2 wq = vec2(wP.y, -wP.x), wf = vec2(vFlow.y, -vFlow.x); vec3 wb = mix(wTex(tA, (wq - wf * uFlowP.x) / ${SIZE.a2.toFixed(1)} + uOffAB.zw), wTex(tA, (wq - wf * uFlowP.y) / ${SIZE.a2.toFixed(1)} + uOffAB.zw + 0.61), uFlowP.z);
#else
vec3 wb = wTex(tA, vec2(wP.y, -wP.x) / ${SIZE.a2.toFixed(1)} + uOffAB.zw);
#endif
wa2 = vec2(-wb.y, wb.x); wn += wa2 * uWave.y;
wLow = wTex(tB, wP / ${SIZE.b.toFixed(1)} + uOffCD.xy).xy * uWave.z;
#endif
wn *= wCalm; wLow *= wCalm;
// Was im Bild noch als einzelne Welle zu erkennen ist, verschiebt das Spiegelbild. Was dafür zu fein ist, macht es nur unscharf, sonst flimmert es wie Sand
float wFoot = length(fwidth(wP)), wResA = 1.0 - smoothstep(0.02, 0.1, wFoot), wResA2 = 1.0 - smoothstep(0.06, 0.25, wFoot), wResB = 1.0 - smoothstep(0.5, 2.5, wFoot);
vec2 wSlow = (wa.xy * (uWave.x * wResA) + wa2 * (uWave.y * wResA2)) * wCalm + wLow * wResB; float wBlur = ((1.0 - wResA) * uWave.x + (1.0 - wResA2) * uWave.y + (1.0 - wResB) * uWave.z) * wCalm * 0.35;
// Dünung: krumme Kämme, die an- und abschwellen, und in der Ferne verschwinden. Gerade und gleich stark bis zum Horizont sähen sie aus wie ein gepflügtes Feld. Die Zahlen gehen im Raster von ${P} m auf
#if W_TIER >= 2
float wNah = 1.0 - smoothstep(25.0, 160.0, wDist);
#else
float wNah = 1.0 - smoothstep(10.0, 34.0, wDist); wLow *= 0.3 + 0.7 * wNah;
#endif
wNah *= 1.0 - wZier;
if (wNah > 0.0) { vec2 wq = wP * ${(2 * Math.PI / P).toFixed(8)};
  for (int i = 0; i < 3; i++) { float n = float(i), biege = 2.0 * sin(wq.x + 2.0 * wq.y + n * 2.1) + 1.3 * sin(3.0 * wq.y - 4.0 * wq.x + n * 4.3) + 0.7 * sin(9.0 * wq.x + 7.0 * wq.y + n), kraft = 0.94 + 0.76 * sin(2.0 * wq.x - (3.0 + n) * wq.y + n * 1.7) * sin(5.0 * wq.y + (4.0 - n) * wq.x + n * 0.9);
    vec2 sw = uSwell[i].xy * (uSwell[i].z * kraft * wNah * cos(dot(uSwell[i].xy, wP) - uSwell[i].w + biege)); wLow -= sw; wSlow -= sw; } }
wn += wLow;
#if W_TIER >= 1
for (int i = 0; i < ${RINGS}; i++) { vec4 r = uRing[i]; if (r.w > 0.0) { vec2 d = wP - r.xy; float l = length(d) + 0.001, x = l - r.z * 0.85; vec2 ring = d / l * (cos(x * 13.0) * exp(-x * x * 2.2) * r.w / (1.0 + l * 0.7)); wn += ring; wSlow += ring; } }
#endif
vec3 wN = normalize(vec3(wn.x, 1.0, wn.y));
float wRough = clamp(mix(uLook.x, uLook.y, smoothstep(12.0, 500.0, wDist)) * mix(0.8, 1.25, wGust), 0.02, 1.0);
// Tiefe: aus dem Abstand zum Ufer, auf der höchsten Stufe aus dem, was wirklich hinter dem Wasser liegt
float wDepth = uBody.z * (1.0 - exp(-wShore * uBody.y / uBody.z)), wEdge = 0.0;
wDepth = mix(wDepth, 0.4, wZier);
#ifdef W_DEPTH
{ float d = texture2D(tDepth, gl_FragCoord.xy * uDepthP.zw).x, zs = uDepthP.x * uDepthP.y / (uDepthP.y - d * (uDepthP.y - uDepthP.x)), thick = zs - vViewPosition.z;
  if (d < 0.99999 && thick > 0.0) { wDepth = min(max(wDepth, 0.02), thick * max(wV.y, 0.1)); wEdge = 1.0 - smoothstep(0.0, 0.3, thick); } }
#endif
// Farbe des Wassers: flach heller und klarer, dort scheint der Grund durch und flimmert mit den Wellen
float wSee = exp(-wDepth / uBody.x); vec3 wAlb = mix(uDeep, uShallow, exp(-wDepth / (uBody.x * 2.2 + 0.4)));
#if W_TIER >= 2
{ vec3 bed = texture2D(tBed, wP / ${SIZE.bed.toFixed(1)} + wn * (0.5 * min(wDepth, 1.5)), min(wDepth * 1.4, 3.0)).rgb; bed = mix(vec3(0.42), mix(vec3(dot(bed, vec3(0.333))), bed, uStones), 0.3 + 0.7 * uStones) * uBed * 2.1;
  float ca = 1.0 + 2.2 * max(dot(wa.xy, wa2), 0.0) * smoothstep(0.05, 0.5, wDepth);
  wAlb = mix(wAlb, bed * ca * mix(vec3(1.0), normalize(uShallow) * 1.6, min(wDepth * 0.7, 1.0)), wSee); }
#else
wAlb = mix(wAlb, uBed * 0.45 * mix(vec3(1.0), normalize(uShallow) * 1.6, min(wDepth * 0.7, 1.0)), wSee);
#endif
// Zierbecken: 40 cm Wasser über hellem Stein, darauf das Netz aus Licht, das die Wellen werfen
if (wZier > 0.0) { float licht = 1.0; vec3 stein = vec3(0.42, 0.42, 0.37);
#if W_TIER >= 1
  licht += 1.6 * max(dot(wa.xy, wa2), 0.0) * wResA2; stein *= 0.9 + 0.2 * texture2D(tGust, wP / 9.0).r;
#endif
  wAlb = stein * licht * vec3(0.8, 0.96, 0.98); }
// Licht von oben auf die Fläche, mit dem Schatten der Häuser
float wSh = 1.0;
#ifdef USE_SHADOWMAP
wSh = getShadowMask();
#endif
vec3 wIrr = uAmbient;
#ifdef USE_ENVMAP
wIrr += getIBLIrradiance(normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz));
#endif
vec3 wLit = (wIrr + uSunCol * max(uSun.y, 0.0) * wSh) * RECIPROCAL_PI;
// Auch von oben, wo sich kaum etwas spiegelt, sind Kräusel und Böen zu sehen, sonst wirkt ein Fluss wie eine Lehmfläche
wAlb *= 1.0 + clamp(dot(wLow, uSun.xz) * 4.0, -0.22, 0.3) + clamp(dot(wSlow, vec2(0.8, 0.6)) * 5.0, -0.24, 0.3) + (wGust - 0.5) * 0.5;
// Schaum: ein schmaler Saum am Ufer, am Meer dazu Linien, die anrollen
float wFoam = 0.0;
#if W_TIER >= 2
{ float ft = texture2D(tFoam, wP / ${SIZE.foam.toFixed(1)} + uOffF + wn * 0.25).r * (0.55 + 0.9 * texture2D(tFoam, wP / 1.3 - uOffF * 2.0 + 0.4).r), fx = wShore / (uFoam.x * mix(0.6, 1.5, wGust)), band = mix(smoothstep(0.0, 0.14, fx), 0.75, 0.3) * (1.0 - smoothstep(0.14, 1.0, fx));
  if (uFoam.z > 0.0) { float ph = fract(uFoam.w + wGust * 0.6 + ft * 0.08), pos = (1.0 - ph) * uFoam.z, w = 0.25 + pos * 0.12; band = max(band, exp(-(wShore - pos) * (wShore - pos) / (w * w)) * (0.25 + 0.75 * ph) * smoothstep(0.0, 0.4, wShore)); band = max(band, (1.0 - smoothstep(0.0, uFoam.z * 0.45, wShore)) * 0.55 * (1.0 - ph)); }
  band = max(band, wEdge * 0.8);
  wFoam = smoothstep(1.05 - band, 1.4 - band, ft * 0.9) * (0.7 + 0.3 * ft) * uFoam.y * step(0.001, band); }
#endif
diffuseColor.rgb = vec3(0.0);`;

const FRAG_ALPHA = `#ifdef USE_ALPHAMAP
diffuseColor.a *= wCover;
#endif`;

// Nach dem Umgebungslicht: was sich wirklich spiegelt. Ohne Umgebungsbild ein Himmelsverlauf, an Ufern und zwischen Häusern deren Farbe, auf der höchsten Stufe das echte Spiegelbild
const FRAG_REFLECT = `#include <lights_fragment_maps>
{ vec3 Rw = reflect(-wV, wN); Rw.y = abs(Rw.y);
  // Kern: Auf bewegtem Meer sieht man bei flachem Blick vor allem die zugewandten Wellenflanken. Sie spiegeln den Himmel weiter oben, nicht den hellen Dunst am Horizont: Sonst liegt dort eine graue Fläche statt eines blauen Meers
  bool wMeer = uFoam.z > 0.0; if (wMeer) Rw = normalize(vec3(Rw.x, sqrt(Rw.y * Rw.y + 0.07), Rw.z)); float hor = max(length(Rw.xz), 0.001), elev = Rw.y / hor;
#ifndef USE_ENVMAP
  radiance = mix(uSkyLow, uSkyHigh, pow(clamp(Rw.y, 0.0, 1.0), 0.45));
#ifdef W_SKY
  { vec3 d = normalize(vec3(Rw.x * uSkyP.x - Rw.z * uSkyP.y, max(Rw.y, 0.02), Rw.x * uSkyP.y + Rw.z * uSkyP.x)); radiance = texture2D(tSky, vec2(atan(d.z, -d.x) * 0.15915494, asin(d.y) * 0.63661977)).rgb; }
#endif
#endif
#if W_TIER >= 1
  if (uLook.z > 0.0 || uBankP.y > 0.0) { vec2 r0 = -wV.xz / max(length(wV.xz), 0.001), side = wToBank; float c = dot(r0, wToBank), t = (wShore + 2.0) * 3.0;
    // Wie weit ist es in Blickrichtung bis zum Ufer: aus der ruhigen Fläche gerechnet, damit es nicht flimmert. Die Wellen verschieben nur, wie hoch am Ufer der Blick ankommt
    if (wGrad > 0.0) { float tg = 1e5; if (c > 0.0) tg = wShore / max(c, 0.01); else if (uLook.w > 0.0 && wShore < uLook.w * 1.6) { tg = max(2.0 * uLook.w - wShore, wShore) / max(-c, 0.01); side = -wToBank; }
#if defined(W_FELD) && defined(W_SHORE_TEX) && !defined(W_MIRROR)
    // Liegt das nächste Ufer im Rücken, sucht der Blick das Ufer gegenüber in der Maske. Sonst spiegelte die nahe Hälfte eines Sees nur Himmel und sah aus wie ein weißer Saum
    else { float w = max(wShore, 1.5); for (int i = 0; i < 6; i++) { vec2 q = vAlphaMapUv + r0 * w / uFeld; if (q.x < 0.0 || q.y < 0.0 || q.x > 1.0 || q.y > 1.0) { w = 1e5; break; } float a = wShoreOf(textureLod(alphaMap, q, 0.0)); a *= a * uShoreP.y; if (a < 1.0) break; w += a; } tg = w; side = -wToBank; }
#endif
    t = mix(t, tg, wGrad); }
    t = mix(min(t, 1500.0), 1e5, smoothstep(0.7, 1.0, wShore / uShoreP.y));
    // Die Stelle am Ufer in festen Weltachsen: so bleibt das Muster ruhig, auch wenn die Richtung zum Ufer leicht schwankt
    vec2 hp = vWp.xz + r0 * min(t, 600.0); float u = (abs(side.x) > abs(side.y) ? hp.y : hp.x) + dot(wSlow, vec2(-side.y, side.x)) * min(t, 40.0) * 0.8, hgt = max(wV.y / max(length(wV.xz), 0.001) + 2.0 * dot(wV.xz, wSlow), 0.0) * t, blurH = (2.0 * wBlur + wRough * 0.4) * t, soft = texture2D(tGust, vec2(u / 53.0, hgt / 37.0 + 0.3)).r, tone = soft;
    // Was dort steht: von Haus zu Haus oder von Baum zu Baum eine andere Farbe, unten nass und dunkel, die Seite zur Sonne hell, bei Häusern dunkle Fenster
    if (uBankP.x > 0.0) { float cu = u / uBankP.x + soft * 0.5, cell = floor(cu), sd = step(0.0, side.x + side.y * 0.7) * 37.7; tone = mix(fract(sin(cell * 12.9898 + sd) * 43758.5453), fract(sin((cell + 1.0) * 12.9898 + sd) * 43758.5453), smoothstep(0.9, 1.0, fract(cu))); }
    float top = uLook.z * (uBankP.x > 0.0 ? 0.8 + 0.4 * tone : 0.55 + 0.9 * soft), hit = 1.0 - smoothstep(top - blurH - 0.3, top + blurH + 0.6, hgt);
    vec3 bc = mix(mix(uBank, uBank2, tone), vec3(0.5, 0.47, 0.4), wZier) * (0.85 + 0.3 * soft);
    if (uBankP.x > 0.0) { float wy = fract(hgt / 3.3 - 0.3), wx = fract(u / 2.3 + tone * 5.0); bc = mix(bc, vec3(0.035, 0.04, 0.045), smoothstep(0.38, 0.46, wy) * (1.0 - smoothstep(0.86, 0.94, wy)) * smoothstep(0.26, 0.32, wx) * (1.0 - smoothstep(0.68, 0.74, wx)) * clamp(1.0 - blurH / 2.2, 0.0, 1.0) * 0.8); }
    bc *= mix(vec3(0.16, 0.2, 0.15), vec3(1.0), smoothstep(0.1 - blurH * 0.5, 1.3 + blurH, hgt));
    // In einer Häuserschlucht kommt die Sonne nur bis zu einer bestimmten Höhe an die Wand, darunter liegt der Schatten der Häuser gegenüber
    float sunW = max(dot(-side, uSun.xz), 0.0), line = uLook.w > 0.0 ? uLook.z * (0.8 + 0.4 * soft) - 2.0 * uLook.w * uSun.y / max(sunW, 0.05) : -1e3;
    vec3 light = (wIrr * 0.55 + uSunCol * sunW * smoothstep(line - 1.5 - blurH, line + 1.5 + blurH, hgt)) * RECIPROCAL_PI;
    // Berge und Hänge hinter dem Ufer: sie steigen an, also spiegeln sie sich auch weit draußen noch, blasser, je weiter weg
    if (uBankP.y > 0.0) { float sky = uBankP.y * (0.45 + 1.1 * texture2D(tGust, r0 * 0.31 + 0.5).r), es = hgt / max(t, 0.5), eb = blurH / max(t, 0.5) + 0.01, far = (1.0 - smoothstep(sky - eb, sky + eb, es)) * (1.0 - hit);
      bc = mix(bc, mix(mix(uBank, uBank2, soft) * 0.9, uSkyLow * 2.2, 0.35 + 0.3 * smoothstep(0.3, 1.0, es / sky)), far); light = mix(light, (wIrr * 0.6 + uSunCol * max(dot(-r0, uSun.xz) * 0.6 + uSun.y * 0.5, 0.0)) * RECIPROCAL_PI, far); hit = max(hit, far); }
    radiance = mix(radiance, bc * light, hit * 0.95 * (1.0 - 0.6 * wZier)); }
#else
  if (uLook.w > 0.0) radiance = mix(radiance, mix(uBank, uBank2, 0.4) * wLit * 0.6, 0.7);
#endif
#if W_TIER >= 1 && defined(W_FELD) && !defined(W_MIRROR)
  // Brücken spiegeln sich dunkel: Wo trifft der gespiegelte Blick in Höhe von Unterseite, Bogen und Geländer auf das Bauwerk?
  { vec2 r1 = Rw.xz / hor; float dunkel = 0.0; for (int i = 0; i < 4; i++) { float t1 = min(float(i) * 2.6 / max(elev, 0.03), 80.0), g = texture2D(alphaMap, vAlphaMapUv + r1 * t1 / uFeld).g; dunkel = max(dunkel, smoothstep(0.06, 0.2, g) * (1.0 - smoothstep(0.27, 0.4, g)) * (1.0 - smoothstep(45.0, 80.0, t1))); }
    radiance = mix(radiance, mix(uBank, vec3(0.16), 0.5) * wLit * 0.45, dunkel * 0.85); }
#endif
#ifdef W_MIRROR
  if (uMirrorOn > 0.5) { vec4 rc = uMirror * vec4(vWp, 1.0); vec2 f = normalize(wV.xz + vec2(1e-5)), muv = rc.xy / rc.w + vec2(dot(wSlow, vec2(-f.y, f.x)) * uProj.x * 0.35, dot(wSlow, f) * uProj.y) * (0.8 * clamp(wShore / 2.5, 0.2, 1.0));
    float lost = (wBlur * 0.16 + wRough * 0.02) * uProj.y, j = wNoise(gl_FragCoord.xy) - 0.5; vec3 m = vec3(0.0);
    for (int i = 0; i < 8; i++) m += textureLod(uMirrorTex, clamp(muv + vec2(0.0, (float(i) - 3.5 + j) * lost), 0.002, 0.998), 0.0).rgb;
    radiance = mix(radiance, m * 0.125, 1.0 - smoothstep(0.6, 1.8, abs(vWp.y - uMirrorY))); }
#endif
  // Gekräuseltes Wasser spiegelt von oben gesehen wenig und zum Horizont hin mehr Himmel: So liegt dort ein heller Schimmer statt einer einzigen Fläche
  if (wMeer) radiance *= mix(vec3(1.0), vec3(0.83, 1.02, 1.09) /* gemessen: Haeundae 101 109 121, Foto 93 110 126 */ * 0.6, smoothstep(0.4, 0.95, 1.0 - wV.y)) * mix(1.0, uSpiegel, 0.4);
  else if (uSpiegel != 1.0 && wZier < 0.5) radiance *= uSpiegel * mix(0.62, 1.7, pow(1.0 - clamp(wV.y, 0.0, 1.0), 24.0));
#if W_TIER >= 1
  // Breite trübe Flüsse: Böen und Strömung als helle und dunkle Felder, sonst liegt dort weit draußen eine einzige graue Fläche
  if (uSpiegel > 1.0) { float f1 = texture2D(tGust, wP / 95.0 + uOffCD.zw).r, f2 = texture2D(tGust, vec2(wP.x + wP.y * 0.6, wP.y - wP.x * 0.6) / 31.0 - uOffCD.zw).r; radiance *= clamp(1.0 + (f1 - 0.5) * 0.35 + (f2 - 0.5) * 0.25, 0.7, 1.35) * /* Schwebstoffe färben auch, was sich spiegelt: gelbbraun statt grau wie eine Straße */ vec3(1.09, 1.0, 0.88) * /* Wellenflanken: zum Betrachter geneigt dunkel, abgewandt hell */ clamp(1.0 + dot(wLow * wResB + wa2 * uWave.y * wResA2, -wV.xz / max(length(wV.xz), 0.001)) * 2.5, 0.6, 1.5);
    // Kurze Kabbelwellen von Schiffen und Wind, drei Größen gegeneinander gedreht: sie bleiben bis zum anderen Ufer als feine Striche stehen
    vec2 c1 = wTex(tA, wP / 13.0 + uOffAB.xy).xy, c2 = wTex(tA, vec2(wP.y, -wP.x) / 29.0 + uOffAB.zw).xy, c3 = wTex(tA, wP / 83.0 - uOffAB.xy).xy; radiance *= clamp(1.0 + dot(c1 + vec2(-c2.y, c2.x) + c3 * smoothstep(60.0, 200.0, wDist), -wV.xz / max(length(wV.xz), 0.001)) * (0.9 + 1.3 * smoothstep(15.0, 150.0, wDist)), 0.6, 1.45); }
#endif
}`;

const FRAG_OUT = `{ float wF = 0.02 + 0.98 * pow(1.0 - clamp(dot(wN, wV), 0.0, 1.0), 5.0); if (uFoam.z > 0.0) wF *= 0.6; // Kern: Wellenflanken lassen auch flach gesehen noch Wasserfarbe durch
  outgoingLight += wAlb * wLit * (1.0 - wF);
  outgoingLight = mix(outgoingLight, vec3(0.86, 0.88, 0.86) * wLit, wFoam); }
#include <opaque_fragment>`;

/** Wasser anlegen. make() liefert je Wasserfläche ein Material (alle teilen sich Einstellungen und Programm), update() einmal je Bild, set() ändert Stufe, Art oder Aussehen im Betrieb */
export function water(o: WaterOpts) {
  const w0: [number, number] = o.wind ?? [.8, .6], fit = (want: Tier, m: WaterMaps) => (!m.b || !m.gust ? 0 : !m.foam || !m.bed ? Math.min(want, 1) : want) as Tier;
  let maps = o.maps, tier = fit(o.tier, maps), look: WaterLook = { ...WATER[o.kind ?? 'see'] }, wind = new Vector2(...w0).normalize(), now = 0, mirror = o.mirror ?? null, depth = o.depth ?? null, ringAt = 0;
  const /** Materialien, die noch leben */ made = new Set<MeshPhysicalMaterial>(), rings: { x: number; z: number; t: number; s: number }[] = [];
  const U = {
    uOrigin: { value: new Vector2() }, uOffAB: { value: new Vector4() }, uOffCD: { value: new Vector4() }, uOffF: { value: new Vector2() }, uFlowP: { value: new Vector3() },
    tA: { value: maps.a as Texture | null }, tB: { value: maps.b }, tGust: { value: maps.gust }, tFoam: { value: maps.foam }, tBed: { value: maps.bed },
    uSun: { value: o.sun }, uSunCol: { value: o.sunColor ?? new Color('#fff1dc').multiplyScalar(3.5) }, uAmbient: { value: o.ambient ?? new Color('#dbe8f8').multiplyScalar(.28) }, uSkyLow: { value: o.skyLow ?? new Color('#c8d8e8') }, uSkyHigh: { value: o.skyHigh ?? new Color('#4f86c9') },
    uShallow: { value: new Color() }, uDeep: { value: new Color() }, uBed: { value: new Color() }, uBank: { value: new Color() }, uBank2: { value: new Color() }, uBankP: { value: new Vector2() }, uBody: { value: new Vector3() }, uWave: { value: new Vector4() }, uLook: { value: new Vector4() }, uFoam: { value: new Vector4() }, uStones: { value: 1 }, uSpiegel: { value: 1 }, uShoreP: { value: new Vector2(30, 200) },
    uSwell: { value: [new Vector4(), new Vector4(), new Vector4()] }, uRing: { value: Array.from({ length: RINGS }, () => new Vector4()) }, uProj: { value: new Vector2(1, 1) },
    uMirrorTex: mirror?.tex ?? { value: null }, uMirror: mirror?.mat ?? { value: new Matrix4() }, uMirrorOn: mirror?.on ?? { value: 0 }, uMirrorY: mirror?.y ?? { value: 0 },
    tDepth: { value: depth?.tex ?? null as Texture | null }, uDepthP: { value: new Vector4(.3, 20000, 1, 1) },
    tSky: { value: o.sky?.tex ?? null }, uSkyP: { value: new Vector2(Math.cos(o.sky?.turn ?? 0), Math.sin(o.sky?.turn ?? 0)) },
  };
  const paint = () => {
    U.uShallow.value.copy(lin(look.shallow)); U.uDeep.value.copy(lin(look.deep)); U.uBed.value.copy(lin(look.bed)); U.uBank.value.copy(lin(look.bank)); U.uBank2.value.copy(lin(look.bank2)); U.uBankP.value.set(look.houses, look.rise); U.uBody.value.set(look.clarity, look.slope, look.max);
    U.uWave.value.set(look.wave[0], look.wave[1], look.wave[2], look.calm); U.uLook.value.set(look.rough[0], look.rough[1], look.bankH, look.half); U.uFoam.value.set(look.foam[0], look.foam[1], look.foam[2], 0); U.uStones.value = look.stones; U.uSpiegel.value = look.spiegel ?? 1;
    if (depth) U.uDepthP.value.set(depth.near, depth.far, 1 / depth.width, 1 / depth.height);
  };
  const defs = (m: MeshPhysicalMaterial) => { const d = m.defines as Record<string, string | number>; d.W_TIER = tier; if (tier >= 3 && mirror) d.W_MIRROR = ''; else delete d.W_MIRROR; if (tier >= 3 && depth) d.W_DEPTH = ''; else delete d.W_DEPTH; if (o.sky) d.W_SKY = ''; else delete d.W_SKY; m.needsUpdate = true; };
  paint();
  return {
    uniforms: U,
    get look() { return look; }, get tier() { return tier; },
    /** Material für eine Wasserfläche. Die Fläche soll Schatten empfangen (receiveShadow), wirft aber keinen */
    make(w: WaterMake = {}) {
      const m = new MeshPhysicalMaterial({ color: 0x000000, roughness: .05, metalness: 0, ior: 1.333, alphaMap: w.mask ?? null, transparent: !!w.mask && !!w.soft, alphaTest: w.mask && !w.soft ? .5 : 0 });
      const d = m.defines as Record<string, string | number>; if (w.mask) { d.W_COVER = w.cover ?? '(1.0 - wMask.b)'; if (w.shoreTex) d.W_SHORE_TEX = '(' + w.shoreTex + ')'; } if (w.shore) d.W_SHORE_ATTR = ''; if (w.flow) d.W_FLOW = ''; if (w.drop) d.W_DROP = ''; if (w.mask && w.feld) d.W_FELD = ''; if (w.mask && w.klar?.length) d.W_KLAR = w.klar.length / 4;
      const own = { uShoreP: { value: new Vector2(w.shoreDefault ?? 30, w.reach ?? 200) }, uFeld: { value: new Vector2(...(w.feld ?? [1, 1])) }, uKlar: { value: Array.from({ length: (w.klar?.length ?? 0) / 4 }, (_, i) => new Vector4(w.klar![i * 4], w.klar![i * 4 + 1], w.klar![i * 4 + 2], w.klar![i * 4 + 3])) } };
      m.onBeforeCompile = sh => {
        Object.assign(sh.uniforms, U, own);
        sh.vertexShader = VERT_HEAD + sh.vertexShader.replace('#include <begin_vertex>', VERT_BODY);
        sh.fragmentShader = FRAG_HEAD + sh.fragmentShader.replace('#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>').replace('#include <color_fragment>', FRAG_FIELD).replace('#include <alphamap_fragment>', FRAG_ALPHA)
          .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = wRough;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize((viewMatrix * vec4(wN, 0.0)).xyz);')
          .replace('#include <lights_fragment_maps>', FRAG_REFLECT).replace('#include <opaque_fragment>', FRAG_OUT);
      };
      m.customProgramCacheKey = () => 'wasser'; defs(m); made.add(m); /* Wer eine Wasserfläche löscht, gibt nur ihr Material frei. Sonst hielte die Liste die Materialien aller Kacheln fest, und set() stellte auch die toten um */ m.addEventListener('dispose', () => made.delete(m)); return m;
    },
    /** Einmal je Bild: Zeit in Sekunden und die Kamera, mit der gleich gezeichnet wird */
    update(time: number, camera: PerspectiveCamera) {
      now = time; const e = camera.matrixWorld.elements, ox = Math.round(e[12] / P) * P, oz = Math.round(e[14] / P) * P, sp = look.speed, f = (v: number) => v - Math.floor(v), wx = wind.x, wz = wind.y, cx = wx * .34 - wz * .94, cz = wz * .34 + wx * .94;
      U.uOrigin.value.set(ox, oz); U.uProj.value.set(camera.projectionMatrix.elements[0], camera.projectionMatrix.elements[5]);
      // Jedes Muster wandert mit dem Wind, die zweite Schar schräg dazu. Die Versätze bleiben zwischen 0 und 1, damit auch nach Stunden nichts ruckelt
      U.uOffAB.value.set(f(-wx * .38 * sp * time / SIZE.a), f(-wz * .38 * sp * time / SIZE.a), f(-cz * .5 * sp * time / SIZE.a2), f(cx * .5 * sp * time / SIZE.a2));
      U.uOffCD.value.set(f(-wx * 1.5 * sp * time / SIZE.b), f(-wz * 1.5 * sp * time / SIZE.b), f(-wx * 2.2 * sp * time / SIZE.gust), f(-wz * 2.2 * sp * time / SIZE.gust)); U.uOffF.value.set(f(-wx * .05 * time / SIZE.foam), f(-wz * .05 * time / SIZE.foam));
      const ph = f(time / 3); U.uFlowP.value.set(ph * 3, f(ph + .5) * 3, Math.abs(2 * ph - 1)); U.uFoam.value.w = f(time * .11);
      for (let i = 0; i < 3; i++) { const [kx, kz] = k2(look.lambda[i]), w = Math.sqrt(G * Math.hypot(kx, kz)) * look.speed; U.uSwell.value[i].set(kx, kz, look.swell[i], (w * time) % (2 * Math.PI)); }
      for (let i = 0; i < RINGS; i++) { const r = rings[i], age = r ? time - r.t : 99; U.uRing.value[i].set(r ? r.x - ox : 0, r ? r.z - oz : 0, age, r && age < 7 ? r.s * (1 - age / 7) : 0); }
    },
    /** Stufe, Art, einzelne Werte des Aussehens, Wind, Texturen einer anderen Stufe, Spiegel oder Tiefe im Betrieb ändern */
    set(s: { tier?: Tier; kind?: WaterKind; look?: Partial<WaterLook>; wind?: [number, number]; maps?: WaterMaps; depth?: DepthIn | null }) {
      if (s.maps) { maps = s.maps; U.tA.value = maps.a; U.tB.value = maps.b; U.tGust.value = maps.gust; U.tFoam.value = maps.foam; U.tBed.value = maps.bed; }
      if (s.kind) look = { ...WATER[s.kind] }; if (s.look) Object.assign(look, s.look); if (s.wind) wind.set(...s.wind).normalize();
      if (s.depth !== undefined) { depth = s.depth; U.tDepth.value = depth?.tex ?? null; }
      // Fehlt eine Textur für die gewünschte Stufe, gilt die höchste, die mit den geladenen auskommt
      if (s.tier !== undefined || s.maps || s.depth !== undefined) { tier = fit(s.tier ?? tier, maps); made.forEach(defs); }
      paint();
    },
    /** Ringe auf dem Wasser, die sich ausbreiten: etwas ist hineingefallen oder ein Ruder taucht ein */
    ring(x: number, z: number, strength = 1) { rings[ringAt] = { x, z, t: now, s: strength * .2 }; ringAt = (ringAt + 1) % RINGS; },
    /** Höhe der Wasserfläche über ihrer Ruhelage an einem Punkt, passend zum Bild */
    height(x: number, z: number, time = now) { return swellAt(look, x, z, time); },
    dispose() { for (const m of [...made]) m.dispose(); made.clear(); },
    /** So viele Materialien leben gerade */ get zahl() { return made.size; },
  };
}
export type Water = ReturnType<typeof water>;

/** Lässt Dinge auf dem Wasser schwimmen: sie heben und senken sich mit der Dünung und wiegen sich leicht. Für Boote, Bojen, Treibgut */
export function floaters(w: Water) {
  const list: { o: Object3D; x: number; z: number; y: number; yaw: number; len: number; wide: number; seed: number; calm: number }[] = [];
  return {
    /** y: Höhe der Wasserfläche dort, len und wide: Länge und Breite des Rumpfs, yaw: Richtung des Bugs (Drehung um die Hochachse), calm: wie stark es auch ohne Wellen schaukelt */
    add(o: Object3D, p: { x: number; z: number; y: number; yaw?: number; len?: number; wide?: number; calm?: number }) { list.push({ o, x: p.x, z: p.z, y: p.y, yaw: p.yaw ?? 0, len: p.len ?? 6, wide: p.wide ?? 1.6, seed: (p.x * 12.9898 + p.z * 78.233) % 6.283, calm: p.calm ?? 1 }); o.rotation.order = 'YXZ'; },
    remove(o: Object3D) { const i = list.findIndex(f => f.o === o); if (i >= 0) list.splice(i, 1); },
    update(time: number) {
      for (const f of list) {
        const s = Math.sin(f.yaw), c = Math.cos(f.yaw), h = (a: number, b: number) => w.height(f.x + s * a + c * b, f.z + c * a - s * b, time), bow = h(f.len / 2, 0), stern = h(-f.len / 2, 0), port = h(0, -f.wide / 2), star = h(0, f.wide / 2);
        // Auch stilles Wasser steht nie ganz: ein langsames Wiegen, bei jedem Boot anders
        const idle = f.calm * .012, t = time + f.seed;
        f.o.position.set(f.x, f.y + (bow + stern + port + star) / 4 + Math.sin(t * .9) * idle * .6, f.z);
        f.o.rotation.set(Math.atan2(stern - bow, f.len) + Math.sin(t * .7) * idle, f.yaw, Math.atan2(port - star, f.wide) + Math.sin(t * 1.1 + 1.7) * idle * 2.4);
      }
    },
  };
}

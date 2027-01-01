// Wiese der 3D-Welt: einzelne Halme in Büscheln rund um den Blickpunkt, dazwischen Blattrosetten, Blüten und Rispen, alles wiegt sich im Wind.
// Die Halme stehen in Kacheln, die mit der Kamera mitwandern; am Rand wachsen sie aus dem Boden, statt aufzutauchen. Farbe, Höhe und Menge kommen
// vom Boden darunter, damit nichts grell leuchtet. Vier Grafikstufen, im Betrieb umschaltbar: 0 ohne Halme, 1 lichte Büschel, 2 mittel, 3 volle Wiese
import { BufferAttribute, BufferGeometry, DataTexture, DoubleSide, Group, InstancedBufferAttribute, InstancedBufferGeometry, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshStandardMaterial, RGBAFormat, Sphere, SRGBColorSpace, UnsignedByteType, Vector3, Vector4, type PerspectiveCamera } from 'three';
import type { Tier } from './worldtier';

/** Bilder im Blütenblatt, in dieser Reihenfolge. In `palette` und `ear` steht die Nummer ab 1 (1 = Margerite, 9 = Rispe) */
export const FLOWERS = ['Margerite', 'Hahnenfuß', 'Flockenblume', 'Mohn', 'Lichtnelke', 'Kornblume', 'Habichtskraut', 'Löwenzahn', 'Rispe', 'Schilfwedel', 'Reisrispe', 'Federgras', 'Edelweiß', 'Pusteblume', 'Wollgras', 'Enzian'] as const;
/** Eine Sorte Bewuchs. Farben als Faktor zur Farbe des Bodens (linear) */
export type GrassKind = { /** Höhe in Metern */ high: number; /** Streuung der Höhe (0 bis 1) */ vary: number; /** Mittlere Breite eines Halms in Metern */ wide: number; /** Dichte: 1 = so viele Halme, wie die Grafikstufe hergibt */ dense: number; /** Halme je Büschel */ tuft: number; /** Radius eines Büschels in Metern */ clump: number; /** Wie weich: Neigung und Ausschlag im Wind (0 steif bis 1) */ soft: number; /** Farbe an der Spitze */ tip: [number, number, number]; /** Anteil vertrockneter Halme und ihre Farbe (feste Farbe, linear) */ dryShare: number; dry: [number, number, number];
  /** Anteil der Halme mit Blüte (im Mittel; sie stehen in Flecken) und welche Blüten (Nummern aus FLOWERS ab 1) */ flowers: number; palette: number[]; /** Anteil hoher Stängel mit Rispe und deren Bild (Nummer aus FLOWERS ab 1) */ ears: number; ear: number; /** Anteil der Büschel, die eine Rosette breiter Blätter sind (Wegerich, Klee, Löwenzahn) */ herbs: number };
/** Fertige Sorten: üppige Wiese mit Blumen, Almwiese, kurzer Rasen, trockene Steppe oder Savanne, Tundra, Schilf am Ufer, Reisfeld */
export const GRASS = {
  wiese: { high: .34, vary: .5, wide: .013, dense: 1, tuft: 5, clump: .07, soft: .85, tip: [1.2, 1.27, .88], dryShare: .12, dry: [.3, .25, .1], flowers: .02, palette: [1, 2, 3, 2, 8, 4, 1], ears: .012, ear: 9, herbs: .1 },
  alm: { high: .19, vary: .55, wide: .012, dense: 1.4, tuft: 5, clump: .06, soft: .75, tip: [1.18, 1.26, .86], dryShare: .07, dry: [.3, .25, .1], flowers: .03, palette: [2, 16, 1, 5, 7, 13, 3], ears: .006, ear: 9, herbs: .16 },
  rasen: { high: .065, vary: .25, wide: .009, dense: 1.6, tuft: 3, clump: .06, soft: .45, tip: [1.14, 1.2, .9], dryShare: .02, dry: [.3, .26, .12], flowers: .004, palette: [1, 8], ears: 0, ear: 9, herbs: .05 },
  steppe: { high: .55, vary: .5, wide: .009, dense: .55, tuft: 9, clump: .09, soft: .9, tip: [1.4, 1.34, 1], dryShare: .75, dry: [.4, .32, .14], flowers: 0, palette: [], ears: .02, ear: 12, herbs: 0 },
  tundra: { high: .1, vary: .5, wide: .007, dense: 1, tuft: 7, clump: .07, soft: .6, tip: [1.18, 1.14, .84], dryShare: .35, dry: [.3, .25, .13], flowers: .014, palette: [15, 1, 16], ears: 0, ear: 9, herbs: .06 },
  schilf: { high: 1.9, vary: .25, wide: .024, dense: .65, tuft: 3, clump: .12, soft: .38, tip: [1.3, 1.32, .9], dryShare: .4, dry: [.46, .38, .2], flowers: 0, palette: [], ears: .3, ear: 10, herbs: 0 },
  reis: { high: .48, vary: .12, wide: .012, dense: 1.3, tuft: 6, clump: .05, soft: .7, tip: [1.24, 1.42, .8], dryShare: 0, dry: [.3, .26, .12], flowers: 0, palette: [], ears: .1, ear: 11, herbs: 0 },
  /* Ichu: feste Horste aus vielen steifen, feinen Halmen, blass strohfarben, unten dunkler */ ichu: { high: .36, vary: .4, wide: .006, dense: .3, tuft: 24, clump: .055, soft: .55, tip: [1.45, 1.37, 1.08], dryShare: .85, dry: [.48, .385, .19], flowers: 0, palette: [], ears: 0, ear: 12, herbs: 0 },
  /* Rand des Bergregenwalds: breite Gräser und Blattrosetten, kaum Blüten */ nebelwald: { high: .4, vary: .55, wide: .017, dense: .85, tuft: 5, clump: .08, soft: .9, tip: [1.14, 1.22, .84], dryShare: .05, dry: [.24, .21, .1], flowers: .002, palette: [5, 13, 5], ears: .008, ear: 9, herbs: .3 },
  /* Wiese außerhalb Europas: ohne Mohn, Kornblumen und Margeriten, nur hier und da Löwenzahn */ gras: { high: .3, vary: .5, wide: .013, dense: 1, tuft: 5, clump: .07, soft: .85, tip: [1.18, 1.25, .88], dryShare: .12, dry: [.3, .25, .1], flowers: .005, palette: [8, 14, 5], ears: .012, ear: 9, herbs: .16 },
  /* Waldboden: lichtes, niedriges Kraut im Schatten, fast keine Blüten */ waldboden: { high: .15, vary: .6, wide: .009, dense: .4, tuft: 4, clump: .07, soft: .8, tip: [1.08, 1.18, .82], dryShare: .1, dry: [.2, .16, .08], flowers: .0006, palette: [13], ears: 0, ear: 9, herbs: .32 },
  /* Zwergbambus (Sasa) im Schatten der Zedern in Japan: breite, steife Blätter in Trupps */ sasa: { high: .32, vary: .45, wide: .023, dense: .34, tuft: 3, clump: .1, soft: .35, tip: [1.06, 1.15, .78], dryShare: .06, dry: [.34, .3, .15], flowers: 0, palette: [], ears: 0, ear: 9, herbs: .16 },
  /* Polstermoor im Hochland: kurz, dicht, grün */ polster: { high: .05, vary: .3, wide: .009, dense: 1.6, tuft: 4, clump: .05, soft: .3, tip: [1.1, 1.16, .84], dryShare: .1, dry: [.3, .26, .13], flowers: 0, palette: [], ears: 0, ear: 9, herbs: .04 },
} satisfies Record<string, GrassKind>;

/** Die Sorten einer Gegend in der Reihenfolge, die das Bodenbild nennt (Wiese, Alm, Rasen, Steppe, Tundra, Schilf, Reis, Wüste, Waldboden). style: Nummer aus worldstyle.ts. Im Hochland der Anden ist die Steppe Ichu und das Feuchtgebiet ein Polstermoor, in den feuchten Tropen wächst statt der Blumenwiese das Gras am Waldrand */
export function sorten(style: number, lat: number, high: number): GrassKind[] {
  const anden = style === 20 && high > 2900, tropen = !anden && Math.abs(lat) < 24 && high < 2900 && style !== 10, europa = [0, 1, 2, 3, 4, 5, 6, 15, 16].includes(style);
  return [tropen ? GRASS.nebelwald : anden ? GRASS.ichu : europa ? GRASS.wiese : GRASS.gras, tropen ? GRASS.nebelwald : anden ? GRASS.polster : GRASS.alm, GRASS.rasen, anden ? GRASS.ichu : GRASS.steppe, anden ? GRASS.ichu : GRASS.tundra, GRASS.schilf, GRASS.reis, GRASS.steppe, tropen ? GRASS.nebelwald : style === 7 || style === 14 ? GRASS.sasa : GRASS.waldboden];
}

/** Auskunft über den Boden an einem Ort. Schreibt in out: [0] Höhe y, [1] Grasmenge 0 bis 1, [2..4] Farbe des Bodens (lineares RGB, so wie der Boden sie zeigt),
 *  [5] Sorte (Nummer in kinds), [6] und [7] Normale des Geländes in x und z. spread: Kantenlänge der Fläche in Metern, für die die Auskunft gilt
 *  (Wege und Ufer bei großem spread großzügiger aussparen). Rückgabe false: Der Boden ist dort noch nicht geladen, später noch einmal fragen */
export type GroundProbe = (x: number, z: number, spread: number, out: Float32Array) => boolean;
export type GrassOptions = { tier: Tier; kinds: GrassKind[]; probe: GroundProbe; /** Gemeinsame Uhr in Sekunden (CLOCK aus worldlook) */ time: { value: number }; /** Richtung, in die der Wind weht (x, z), und Stärke 0 bis 1 */ wind?: [number, number, number]; /** Schatten der Welt auf dem Gras (Standard: an ab Stufe 2) */ shadows?: boolean; /** Dichte insgesamt, 1 = Stufe voll */ density?: number; /** Beim ersten Bild alles auf einmal wachsen lassen (Standard). false: über die ersten Bilder verteilt */ burst?: boolean };
export type GrassField = { group: Group; /** Jedes Bild aufrufen. focus: Punkt am Boden, um den herum Gras stehen soll (etwa zwischen Kamera und Figur). height: Höhe des Bildes in Pixeln */ update: (focus: Vector3, cam: PerspectiveCamera, height: number) => void;
  /** Neu wachsen lassen, wenn sich der Boden geändert hat: überall oder nur im Rechteck x0, z0 bis x1, z1 */ refresh: (x0?: number, z0?: number, x1?: number, z1?: number) => void; /** Grafikstufe oder Dichte im Betrieb ändern; das Gras wächst dann über einige Bilder neu */ set: (p: { tier?: Tier; density?: number }) => void; tier: () => Tier;
  /** Halme und Dreiecke, die gerade gezeichnet werden können */ blades: () => number; triangles: () => number; cells: () => number; wind: Vector4; /** Für uSoilG des Bodens: Blickpunkt x und z, Radius, Stärke. Jedes Bild übernehmen, dann liegt der Boden unter den Halmen im Schatten */ shade: Vector4; dispose: () => void };

type Ring = { /** Radius in Metern */ r: number; /** Kantenlänge einer Kachel */ cell: number; /** Halme je Quadratmeter */ per: number; /** Abschnitte je Halm */ seg: number; /** Büschel so viel mal größer und dafür seltener */ tuft: number };
/** Ringe je Grafikstufe, von innen nach außen */
export const GRASS_TIERS: Record<Tier, Ring[]> = {
  0: [],
  1: [{ r: 11, cell: 5.5, per: 30, seg: 2, tuft: 2 }],
  2: [{ r: 11, cell: 4.4, per: 80, seg: 2, tuft: 1 }, { r: 34, cell: 11.34, per: 8, seg: 1, tuft: 1.5 }],
  3: [{ r: 7, cell: 2.8, per: 330, seg: 4, tuft: 1 }, { r: 20, cell: 5, per: 60, seg: 2, tuft: 1 }, { r: 50, cell: 12.5, per: 7, seg: 1, tuft: 1.5 }],
};
// Je Stufe: wie dunkel der Boden unter den Halmen wird und in welchem Umkreis, und wie viele Bodenabfragen je Bild erlaubt sind
const UNDER = [0, .25, .7, .9], UNDER_R = [0, 9, 16, 26], BUDGET = [0, 800, 1500, 2000];

const VERT_PARS = /* glsl */`
attribute vec4 aRoot; attribute vec4 aCol; attribute vec4 aTip; attribute vec4 aVar; attribute vec4 aNor;
uniform float uTime; uniform vec4 uWind; uniform vec3 uFocus; uniform vec4 uFade; uniform vec3 uLod;
varying vec3 vGrass; varying vec2 vGrassT; varying vec4 vHead;
// Breite der Blütenbilder in Metern und wie viel länger als breit (Rispen)
const float G_SIZE[16] = float[16](0.034, 0.022, 0.03, 0.058, 0.024, 0.036, 0.026, 0.038, 0.014, 0.1, 0.05, 0.013, 0.032, 0.042, 0.034, 0.03);
const float G_LONG[16] = float[16](1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 5.5, 3.2, 3.0, 6.0, 1.0, 1.0, 1.0, 1.0);
// Böen: breite Wellen, die mit dem Wind über das Land laufen
float grassGust(vec2 p) { vec2 q = p - uWind.xy * uTime * uWind.w; float g = 0.5 + 0.5 * (sin(dot(q, vec2(0.11, 0.05))) * 0.5 + sin(dot(q, vec2(-0.047, 0.13)) + 1.7) * 0.3 + sin(dot(q, vec2(0.31, -0.23)) + 0.4) * 0.2); return smoothstep(0.25, 0.95, g); }
`;
const VERT_MAIN = /* glsl */`
float gT = min(position.y, 1.0), gHead = max(position.y - 1.0, 0.0) * 2.0, gArt = floor(aTip.a * 32.0 + 0.5); bool gLeaf = gArt > 16.5, gCard = gArt > 0.5 && !gLeaf;
// Am Rand des Rings wächst der Halm aus dem Boden; jeder ein wenig früher oder später, damit keine Kante entsteht
float gD = distance(aRoot.xz, uFocus.xz), gJ = gD + (aNor.z - 0.5) * (uFade.w - uFade.z) * 0.8, gS = (1.0 - smoothstep(uFade.z, uFade.w, gJ)) * smoothstep(uFade.x, uFade.y, gJ);
float gH = aRoot.w * gS, gYaw = aVar.x * 6.2832; vec2 gDir = vec2(cos(gYaw), sin(gYaw)), gSide = vec2(-gDir.y, gDir.x);
float gG = grassGust(aRoot.xz), gFl = sin(uTime * (2.6 + 2.2 * aVar.z) + aVar.z * 40.0) * 0.1 * (0.35 + gG);
vec2 gWd = uWind.xy * (uWind.z * aVar.w * (0.15 + 0.85 * gG + gFl));
// Der Halm ist ein Bogen: unten fast aufrecht, zur Spitze hin immer stärker geneigt, bis sie überhängt. Der Wind drückt ihn dazu in seine Richtung
float gLean = aVar.y * (0.3 + 0.7 * aVar.w), gA0 = gLean * (gLeaf ? 0.95 : 0.3), gK = max(0.05, gLean * (gLeaf ? 1.2 : 1.75)), gA = gA0 + gK * gT;
vec3 gPos = aRoot.xyz; gPos.xz += gDir * ((cos(gA0) - cos(gA)) / gK * gH) + gWd * (gH * gT * gT * 0.6); gPos.y += gH * ((sin(gA) - sin(gA0)) / gK - 0.22 * dot(gWd, gWd) * gT * gT);
vec3 gCam = cameraPosition - gPos; float gDist = length(gCam), gPix = gDist * uLod.y; vec2 gView = normalize(vec2(-gCam.z, gCam.x) + 0.00001);
// Halme drehen sich ein Stück zur Kamera, sonst verschwinden die, die man von der Kante sieht. In der Ferne nie schmaler als ein Bildpunkt
gSide = normalize(mix(gSide, gView * (dot(gSide, gView) < 0.0 ? -1.0 : 1.0), gLeaf ? 0.2 : 0.45));
/* Der Stängel trägt die Rispe bis oben und wird nie schmaler als knapp ein Bildpunkt, sonst schweben die Ähren */ float gW = max(aCol.a * 0.16 * uLod.x * (gCard ? 0.45 : 1.0), gPix * (gCard ? 0.8 : 1.0)) * gS * (gLeaf ? pow(sin(3.1416 * (0.05 + 0.95 * gT)), 0.7) : (0.62 + 0.38 * smoothstep(0.0, 0.3, gT)) * (gCard ? 1.0 - 0.35 * gT : 1.0 - gT * gT * gT));
vHead = vec4(0.0);
if (gHead > 0.5) { gW = 0.0;
  if (gCard) { // Blüte oder Rispe: ein kleines Bild auf dem Stängel. Blüten schauen schräg nach oben zur Kamera, Rispen stehen in der Verlängerung des Halms
    int tile = int(gArt) - 1; bool ear = G_LONG[tile] > 1.5; float v = (gHead - 1.5) * 2.0, gG0 = G_SIZE[tile] * (0.8 + 0.4 * aVar.z) * (ear ? 1.0 : 0.5 + 0.5 * uLod.x), gEnd = gS * (1.0 - uLod.z * smoothstep(uFade.w * 0.45, uFade.w * 0.9, gD)), w = max(gG0, gPix * (ear ? 1.0 : 2.2)) * gEnd, len = (ear ? gG0 * (0.65 + 0.7 * fract(aVar.z * 13.7)) * gEnd : w) * G_LONG[tile]; /* Rispen werden in der Ferne nicht länger, und jede steht anders */ vec2 gKipp = vec2(cos(aVar.z * 44.0), sin(aVar.z * 44.0)) * (0.1 + 0.6 * fract(aVar.z * 7.3));
    vec3 up3 = ear ? normalize(vec3(gDir.x * 0.25 + gWd.x * 0.7 + gKipp.x, 1.0, gDir.y * 0.25 + gWd.y * 0.7 + gKipp.y)) : cross(vec3(gView.x, 0.0, gView.y), normalize(gCam / gDist + vec3(0.0, 0.75, 0.0)));
    gPos += up3 * ((ear ? v + 1.0 : v) * 0.5 * len); gSide = gView; gW = w;
    float ph = aVar.z * 6.2832; vec2 uv = vec2(position.x, v); if (!ear) uv = vec2(uv.x * cos(ph) - uv.y * sin(ph), uv.x * sin(ph) + uv.y * cos(ph));
    vHead = vec4(uv, 1.0, float(tile) + 0.49 * clamp(w / gPix / 6.0 - 0.35, 0.0, 1.0)); } }
gPos.xz += gSide * (position.x * 0.5 * gW);
vec3 gN = vec3(aNor.x * 2.0 - 1.0, 0.0, aNor.y * 2.0 - 1.0); gN.y = sqrt(max(0.05, 1.0 - gN.x * gN.x - gN.z * gN.z));
vec3 objectNormal = normalize(gN + vec3(gSide.x, 0.0, gSide.y) * (position.x * 0.4) + vec3(gDir.x, 0.0, gDir.y) * (0.1 + 0.3 * sin(gA) * gT));
vec3 gGround = aCol.rgb * aCol.rgb, gTipC = aTip.rgb * aTip.rgb;
// Unten dunkel, wo die Nachbarn das Licht wegnehmen; Böen legen die Halme um und lassen sie heller schimmern. Am äußeren Rand geht die Farbe in die des Bodens über
vGrass = mix(gGround * vec3(0.74, 0.8, 0.62), gTipC, pow(gT, 1.25)) * mix(mix(0.88, 0.5, aNor.w), 1.0, smoothstep(0.0, 0.75, gT)) * (1.0 + 0.2 * (gG - 0.4) * gT * uWind.z);
float gFar = uLod.z * 0.92 * smoothstep(max(uFade.x, uFade.w * 0.16), max(uFade.w * 0.55, uFade.x + 12.0), gD);
vGrass = mix(vGrass, gGround, gFar); vGrassT = vec2(gT * (1.0 - gFar) * (1.0 - 0.85 * smoothstep(5.0, 28.0, gDist)), position.x);
`;
const FRAG_PARS = /* glsl */`
varying vec3 vGrass; varying vec2 vGrassT; varying vec4 vHead; uniform sampler2D uFlowers; uniform vec3 uFlowerAvg[16];
`;
const FRAG_COLOR = /* glsl */`
vec2 gHx = dFdx(vHead.xy) * 0.125, gHy = dFdy(vHead.xy) * 0.125; float gThru = vGrassT.x; diffuseColor.rgb = vGrass;
if (vHead.z > 0.002) { // Blütenbild; der Übergang vom Stängel zum Bild bleibt leer
  if (vHead.z < 0.998) discard; float tile = floor(vHead.w + 0.001), near = fract(vHead.w) / 0.49; vec3 fc = uFlowerAvg[int(tile)];
  if (near < 0.3) { if (dot(vHead.xy, vHead.xy) > 1.0) discard; } // aus der Ferne ein Farbtupfer
  else { vec4 f = textureGrad(uFlowers, (vec2(mod(tile, 4.0), floor(tile * 0.25)) + clamp(vec2(vHead.x, -vHead.y) * 0.5 + 0.5, 0.02, 0.98)) * 0.25, gHx, gHy); if (f.a < 0.5) discard; fc = mix(fc, f.rgb, smoothstep(0.3, 0.6, near)); }
  diffuseColor.rgb = fc * 0.86; gThru = 0.25;
} else diffuseColor.rgb *= 0.88 + 0.2 * smoothstep(0.0, 0.5, abs(vGrassT.y)); // Mittelrippe
#if NUM_DIR_LIGHTS > 0
// Gegen die Sonne gesehen leuchten die Halme durch
{ float back = pow(max(dot(normalize(-vViewPosition), directionalLights[0].direction), 0.0), 2.5); diffuseColor.rgb *= 1.0 + back * gThru * vec3(1.3, 1.35, 0.55); }
#endif
`;

const ph = (x: number, y: number) => { let h = (Math.imul(x, 0x9E3779B1) ^ Math.imul(y, 0x85EBCA77)) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D) >>> 0; h ^= h >>> 12; return (h & 0xFFFF) / 65535; };
/** Weiches Rauschen 0 bis 1 für Flecken in der Wiese */
const patch = (x: number, y: number) => { const fx = Math.floor(x), fy = Math.floor(y); let tx = x - fx, ty = y - fy; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); const a = ph(fx, fy), b = ph(fx + 1, fy), c = ph(fx, fy + 1), d = ph(fx + 1, fy + 1); return a + (b - a) * tx + (c + (d - c) * tx - a - (b - a) * tx) * ty; };
const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Wie dicht an einem Ort Blumen stehen (0,05 fast keine bis 9 mitten in einer Gruppe, im Mittel etwa 0,5): große Flecken, darin kleine Gruppen */
export const flowerDrift = (x: number, z: number) => .05 + 9 * sm(.5, .78, patch(x / 13, z / 13)) * sm(.4, .75, patch(x / 1.9 + 21, z / 1.9 + 4));
const seeded = (s: number) => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

/** Blüten und Rispen als kleine gemalte Bilder, vier mal vier auf einem Blatt, dazu die mittlere Farbe je Bild (linear) für die Ferne */
function flowerSheet(): { tex: DataTexture; avg: Vector3[] } {
  const T = 128, S = T * 4, TAU = Math.PI * 2, rnd = seeded(7), cv = (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(S, S) : Object.assign(document.createElement('canvas'), { width: S, height: S })) as HTMLCanvasElement, g = cv.getContext('2d', { willReadFrequently: true })!;
  // Ein Blütenblatt von innen (r0) nach außen (r1), b breit; tip: 1 runde, 0 spitze Spitze
  const petal = (a: number, r0: number, r1: number, b: number, c0: string, c1: string, tip = 1) => { g.save(); g.rotate(a); const gr = g.createLinearGradient(r0, 0, r1, 0); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.beginPath(); g.moveTo(r0, 0); g.bezierCurveTo(r0 + (r1 - r0) * .3, -b * .6, r1 - b * .5 * tip, -b * .55, r1, 0); g.bezierCurveTo(r1 - b * .5 * tip, b * .55, r0 + (r1 - r0) * .3, b * .6, r0, 0); g.fillStyle = gr; g.fill(); g.restore(); };
  const ring = (n: number, r0: number, r1: number, b: number, c0: string, c1: string, tip = 1, jit = .12, rot = 0) => { for (let i = 0; i < n; i++) petal(rot + (i + (rnd() - .5) * jit * 2) / n * TAU, r0, r1 * (1 - jit * rnd()), b, c0, c1, tip); };
  const dot = (x: number, y: number, r: number, c: string, ry = r) => { g.beginPath(); g.ellipse(x, y, r, ry, 0, 0, TAU); g.fillStyle = c; g.fill(); };
  const heart = (r: number, c0: string, c1: string, n = 26) => { dot(0, 0, r, c0); for (let i = 0; i < n; i++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * r * .85; dot(Math.cos(a) * d, Math.sin(a) * d, r * .13, c1); } };
  const line = (x0: number, y0: number, x1: number, y1: number, w: number, c: string) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = w; g.lineCap = 'round'; g.strokeStyle = c; g.stroke(); };
  const pick = (c: string[]) => c[Math.floor(rnd() * c.length)];
  const draw: (() => void)[] = [
    () => { ring(19, 12, 57, 11, '#e2e2d6', '#fbfbf5', .9); heart(13, '#e8b61c', '#c0860c'); },
    () => { ring(5, 4, 53, 42, '#e6a80a', '#f9d62a', 1.25, .05); heart(9, '#c8a614', '#9a8810', 12); },
    () => { ring(22, 8, 57, 7, '#7a44ac', '#b478dc', .3, .3); ring(16, 6, 40, 6, '#6c3a9c', '#9c60ca', .3, .3, .2); heart(11, '#4e2a78', '#7c4caa', 18); },
    () => { ring(2, 0, 57, 86, '#a8160e', '#e23624', 1.6, .03); ring(2, 0, 53, 80, '#b41c12', '#ea4432', 1.6, .03, Math.PI / 2); dot(0, 0, 13, '#1e1014'); ring(10, 3, 12, 3, '#3a2a30', '#5c4c42', .5); dot(0, 0, 4, '#6a7a3a'); },
    () => { for (let i = 0; i < 5; i++) for (const k of [-.17, .17]) petal(i / 5 * TAU + k, 7, 55, 16, '#cc5c88', '#f2a0c0', 1.1); dot(0, 0, 6, '#f6e6ee'); },
    () => { for (let i = 0; i < 8; i++) for (const k of [-.21, 0, .21]) petal(i / 8 * TAU + k, 24, 57 - Math.abs(k) * 22, 9, '#3856be', '#648cee', .2); ring(14, 4, 28, 6, '#3a2c86', '#5c4ab2', .4, .3); dot(0, 0, 6, '#2e2260'); },
    () => { ring(24, 8, 56, 7.5, '#d6620e', '#f59c2e', 1.1, .15); ring(16, 5, 38, 7, '#ce580c', '#ec8a22', 1.1, .15, .13); heart(9, '#b84a0a', '#8a3406', 14); },
    () => { ring(30, 10, 57, 6, '#e8b212', '#fbde32', 1.1, .15); ring(22, 6, 42, 6, '#e4aa10', '#f6d226', 1.1, .15, .1); ring(14, 2, 26, 6, '#dca20e', '#f0c61e', 1.1, .2, .2); dot(0, 0, 5, '#d69a0c'); },
    () => { dot(0, 0, 44, '#84844e', 62); for (let i = 0; i < 260; i++) { const y = -58 + rnd() * 116, wx = 42 * Math.sqrt(Math.max(0, 1 - y * y / 3844)); dot((rnd() * 2 - 1) * wx, y, 9, pick(['#96945c', '#74763f', '#a39f68', '#666a3a', '#8a8652']), 2.2); } },
    () => { for (let i = 0; i < 90; i++) { const t = rnd(), x = -8 + 18 * t * t, y = 60 - 116 * t, s = rnd() < .72 ? 1 : -1, len = (6 + 22 * rnd()) * (1 - .55 * t); line(x, y, x + s * len, y - len * (.25 - .5 * rnd()) + 5, 2.4, pick(['#7a5e4e', '#9a7e62', '#b89c78', '#6c5244'])); } line(-8, 62, 10, -56, 2.6, '#8a7458'); },
    () => { g.beginPath(); g.moveTo(-18, 62); g.bezierCurveTo(-16, 10, -6, -44, 18, -50); g.bezierCurveTo(34, -52, 44, -34, 46, -14); g.lineWidth = 2.2; g.strokeStyle = '#a8a24a'; g.stroke(); for (let i = 0; i < 46; i++) { const t = .25 + .75 * rnd(), a = 1 - t, x = a * a * a * -18 + 3 * a * a * t * -16 + 3 * a * t * t * -6 + t * t * t * 18 + (t > .8 ? (t - .8) * 140 : 0), y = a * a * a * 62 + 3 * a * a * t * 10 + 3 * a * t * t * -44 + t * t * t * -50 + (t > .8 ? (t - .8) * 170 : 0); dot(x + (rnd() - .5) * 9, y + 4 + rnd() * 7, 5.2, pick(['#c8b848', '#b0a23c', '#d8c860', '#bcae44']), 2.3); } },
    () => { line(0, 62, 0, -26, 2, '#94814f'); for (let i = 0; i < 18; i++) { const y = 26 - i * 3.6; for (const s of [-1, 1]) { line(s * 3, y, s * (9 + rnd() * 15), y - 24 - rnd() * 22, 1.3, '#a18d5a'); dot(s * 3.4, y, 4.4, pick(['#8f7c4a', '#7f6d42', '#9d8a57']), 1.7); } } },
    () => { ring(9, 6, 56, 15, '#c6c6b2', '#f1f1e7', .25, .35); ring(6, 4, 34, 12, '#d2d2c2', '#f5f5ed', .3, .3, .3); for (let i = 0; i < 6; i++) dot(Math.cos(i / 6 * TAU) * 7, Math.sin(i / 6 * TAU) * 7, 4.6, '#d6c64e'); dot(0, 0, 4.6, '#b6a636'); },
    () => { dot(0, 0, 20, '#dcdcd4'); for (let i = 0; i < 46; i++) { const a = i / 46 * TAU + rnd() * .1, r = 44 + rnd() * 9; line(Math.cos(a) * 6, Math.sin(a) * 6, Math.cos(a) * r, Math.sin(a) * r, 2.3, '#efefe9'); dot(Math.cos(a) * r, Math.sin(a) * r, 3.6, '#fbfbf7'); } dot(0, 0, 5, '#8a7a5a'); },
    () => { dot(0, 42, 6, '#6c6c3c'); for (let i = 0; i < 12; i++) { const a = rnd() * TAU, d = Math.sqrt(rnd()) * 24; dot(Math.cos(a) * d, Math.sin(a) * d - 4, 14 + rnd() * 8, i % 4 ? '#f7f7f3' : '#e4e4de'); } for (let i = 0; i < 40; i++) { const a = rnd() * TAU; line(Math.cos(a) * 26, Math.sin(a) * 26 - 4, Math.cos(a) * (40 + rnd() * 12), Math.sin(a) * (40 + rnd() * 12) - 4, 2.2, '#f3f3ef'); } },
    () => { ring(5, 4, 56, 30, '#1c2a8a', '#3c54d2', .15, .04); ring(5, 4, 30, 12, '#283aa8', '#4862da', .5, .04, TAU / 10); dot(0, 0, 9, '#dfe4f4'); for (let i = 0; i < 5; i++) dot(Math.cos(i / 5 * TAU) * 6, Math.sin(i / 5 * TAU) * 6, 1.8, '#27307a'); },
  ];
  draw.forEach((f, i) => { g.save(); g.translate((i % 4 + .5) * T, (Math.floor(i / 4) + .5) * T); g.beginPath(); g.rect(-T / 2, -T / 2, T, T); g.clip(); f(); g.restore(); });
  // Durchsichtige Stellen bekommen die mittlere Farbe des Bildes, sonst hätten die Ränder beim Verkleinern einen dunklen Saum
  const px = new Uint8Array(g.getImageData(0, 0, S, S).data.buffer), lin = (v: number) => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }, avg: Vector3[] = [];
  for (let t = 0; t < 16; t++) { const x0 = t % 4 * T, y0 = Math.floor(t / 4) * T; let r = 0, gg = 0, b = 0, n = 0, R = 0, G = 0, B = 0;
    for (let y = y0; y < y0 + T; y++) for (let x = x0; x < x0 + T; x++) { const k = (y * S + x) * 4; if (px[k + 3] > 200) { r += px[k]; gg += px[k + 1]; b += px[k + 2]; R += lin(px[k]); G += lin(px[k + 1]); B += lin(px[k + 2]); n++; } }
    n = Math.max(1, n); r /= n; gg /= n; b /= n; avg.push(new Vector3(R / n, G / n, B / n));
    for (let y = y0; y < y0 + T; y++) for (let x = x0; x < x0 + T; x++) { const k = (y * S + x) * 4; if (px[k + 3] < 8) { px[k] = r; px[k + 1] = gg; px[k + 2] = b; } } }
  const tex = new DataTexture(px, S, S, RGBAFormat, UnsignedByteType); tex.colorSpace = SRGBColorSpace; tex.generateMipmaps = true; tex.minFilter = LinearMipmapLinearFilter; tex.magFilter = LinearFilter; tex.needsUpdate = true; return { tex, avg };
}

/** Ein Halm als schmales Band aus seg Abschnitten, darüber zwei Reihen für das Blütenbild. x: Seite (-1, 1), y: Höhe 0 bis 1, darüber 1.5 und 2 */
function bladeShape(seg: number): BufferGeometry {
  const rows = seg + 3, pos = new Float32Array(rows * 2 * 3), idx: number[] = [];
  for (let i = 0; i < rows; i++) { const y = i <= seg ? i / seg : i === seg + 1 ? 1.5 : 2; pos.set([-1, y, 0, 1, y, 0], i * 6); /* Die Spitze ist ohne Breite: dort reicht ein Dreieck. Zwischen Spitze und Blütenbild ist nichts zu sehen, dort liegt keins */ if (i && i !== seg + 1) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2); if (i !== seg) idx.push(a + 1, a + 3, a + 2); } }
  // Die Normale rechnet der Shader selbst; ohne das Attribut würde three aber auf kantige Schattierung umschalten
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(pos, 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array(pos.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(idx); return g;
}
type Cell = { ring: number; ix: number; iz: number; state: 'wait' | 'ok' | 'empty'; at: number; mesh: Mesh | null; n: number };
type Buf = { geo: InstancedBufferGeometry; root: Float32Array; col: Uint8Array; tip: Uint8Array; va: Uint8Array; nor: Uint8Array };

export function grassField(o: GrassOptions): GrassField {
  const group = new Group(), cells = new Map<string, Cell>(), out = new Float32Array(8), q = Math.sqrt, byte = (v: number) => Math.max(0, Math.min(255, Math.round(v * 255)));
  const wind = new Vector4(o.wind?.[0] ?? .8, o.wind?.[1] ?? .6, o.wind?.[2] ?? .5, 4.5), focus = new Vector3(1e9, 0, 1e9), shade = new Vector4(0, 0, 1, 0), sheet = flowerSheet();
  let tier = o.tier, dens = o.density ?? 1, first = o.burst ?? true;
  const build = (t: Tier) => GRASS_TIERS[t].map((R, i, all) => {
    // Wo weniger Halme stehen, sind sie breiter: so bleibt die Wiese geschlossen
    const inner = i ? all[i - 1].r : 0, fade = new Vector4(i ? inner * .5 : -2, i ? inner * .95 : -1, R.r * (i === all.length - 1 ? .72 : .55), R.r), lod = new Vector3(i ? Math.min(3.2, q(140 / R.per) * .85) : Math.min(1.5, Math.pow(140 / R.per, .35)), 0, i === all.length - 1 ? 1 : 0), cap = Math.ceil(R.per * dens * R.cell * R.cell * 1.6) + 64;
    const mat = new MeshStandardMaterial({ roughness: .66, metalness: 0, side: DoubleSide });
    mat.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, { uTime: o.time, uWind: { value: wind }, uFocus: { value: focus }, uFade: { value: fade }, uLod: { value: lod }, uFlowers: { value: sheet.tex }, uFlowerAvg: { value: sheet.avg } });
      sh.vertexShader = VERT_PARS + sh.vertexShader.replace('#include <beginnormal_vertex>', VERT_MAIN).replace('#include <begin_vertex>', 'vec3 transformed = gPos;');
      // Die Normale zeigt fast nach oben wie der Boden. Für Rückseiten darf sie nicht umklappen, sonst wäre jeder zweite Halm dunkel
      sh.fragmentShader = FRAG_PARS + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + FRAG_COLOR).replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);');
    };
    mat.customProgramCacheKey = () => 'gras';
    return { ...R, inner, lod, cap, mat, shape: bladeShape(R.seg), free: [] as Buf[] };
  });
  let rings = build(tier);
  const buffer = (ri: number): Buf => { const R = rings[ri], old = R.free.pop(); if (old) return old;
    const geo = new InstancedBufferGeometry(); geo.setIndex(R.shape.index); geo.setAttribute('position', R.shape.getAttribute('position')); geo.setAttribute('normal', R.shape.getAttribute('normal'));
    const root = new Float32Array(R.cap * 4), col = new Uint8Array(R.cap * 4), tip = new Uint8Array(R.cap * 4), va = new Uint8Array(R.cap * 4), nor = new Uint8Array(R.cap * 4);
    geo.setAttribute('aRoot', new InstancedBufferAttribute(root, 4)); geo.setAttribute('aCol', new InstancedBufferAttribute(col, 4, true)); geo.setAttribute('aTip', new InstancedBufferAttribute(tip, 4, true)); geo.setAttribute('aVar', new InstancedBufferAttribute(va, 4, true)); geo.setAttribute('aNor', new InstancedBufferAttribute(nor, 4, true));
    return { geo, root, col, tip, va, nor }; };
  /** Lässt eine Kachel wachsen. Rückgabe: Zahl der Bodenabfragen, oder -1, wenn der Boden noch fehlt */
  const grow = (c: Cell): number => {
    const R = rings[c.ring], x0 = c.ix * R.cell, z0 = c.iz * R.cell, rnd = seeded((c.ix * 73856093) ^ (c.iz * 19349663) ^ (c.ring * 83492791)), gap = q(3 * R.tuft / (R.per * dens)), cols = Math.max(1, Math.round(R.cell / gap)), stepG = R.cell / cols, spread = c.ring ? stepG : .3, wideR = q(R.tuft);
    // Erst die Ecken und die Mitte fragen: Fehlt der Boden, lohnt der Rest nicht
    for (const [u, v] of [[.5, .5], [.02, .02], [.98, .02], [.02, .98], [.98, .98]]) if (!o.probe(x0 + u * R.cell, z0 + v * R.cell, spread, out)) return -1;
    const B = buffer(c.ring), { root, col, tip, va, nor } = B; let n = 0, lo = Infinity, hi = -Infinity, asked = 5;
    for (let j = 0; j < cols && n < R.cap; j++) for (let i = 0; i < cols && n < R.cap; i++) {
      const tx = x0 + (i + rnd()) * stepG, tz = z0 + (j + rnd()) * stepG, r0 = rnd(), r1 = rnd(); asked++;
      if (!o.probe(tx, tz, spread, out)) { R.free.push(B); return -1; } const amount = out[1]; if (amount < .04) continue;
      const K = o.kinds[Math.min(o.kinds.length - 1, Math.max(0, Math.round(out[5])))], ty = out[0], gr = out[2], gg = out[3], gb = out[4], nx = out[6], nz = out[7], ny = q(Math.max(.05, 1 - nx * nx - nz * nz));
      // Am Rand der Wiese wird das Gras lichter und kürzer; auch mittendrin steht es mal dichter, mal lichter
      const full = Math.min(1, Math.max(0, (amount - .08) / .5)), expect = 3 * R.tuft * K.dense * full * full * (3 - 2 * full) * (.6 + .8 * patch(tx / 2.7 + 50, tz / 2.7 - 20)), size = K.tuft * R.tuft, keep = Math.min(1, expect / size); if (r0 > keep) continue;
      // Die Wiese ist fleckig: hier steht das Gras höher, dort drängen sich Rosetten breiter Blätter, und Blumen blühen in Gruppen, in denen eine Farbe vorherrscht
      const tall = .66 + .56 * patch(tx / 1.4 + 3, tz / 1.4) + .3 * (patch(tx / 6.3 + 11, tz / 6.3 - 5) - .5), herb = K.herbs > 0 && rnd() < K.herbs * (.4 + 1.2 * patch(tx / 3.1 - 30, tz / 3.1 + 2));
      const many = herb ? 4 + Math.floor(rnd() * 4) : Math.max(1, Math.round((keep < 1 ? size : expect) * (.6 + .8 * r1))), reach = herb ? .012 : K.clump * wideR, shadeK = .8 + .4 * rnd(), warm = .88 + .28 * rnd(), out0 = rnd() * 6.283, dryL = Math.min(1.6, .5 + .5 * (gr * .3 + gg * .59 + gb * .11) / .16);
      let drift = 0, lead = 0, earK = 0;
      if (!herb && K.flowers > 0 && K.palette.length) { drift = flowerDrift(tx, tz); lead = K.palette[Math.floor(patch(tx / 19 + 40, tz / 19 - 9) * .999 * K.palette.length)]; }
      if (!herb && K.ears > 0) earK = (.25 + 2.6 * sm(.42, .8, patch(tx / 8 - 7, tz / 8 + 13))) * /* Wo nur einzelne Büschel stehen, etwa zwischen Häusern, ragten die Rispen allein aus der Erde */ sm(.45, .85, full);
      for (let b = 0; b < many && n < R.cap; b++, n++) {
        const a = herb ? out0 + b / many * 6.283 + (rnd() - .5) * .7 : out0 + b * 2.4 + rnd() * .9, cf = q(rnd()), rr = reach * cf, bx = tx + Math.cos(a) * rr, bz = tz + Math.sin(a) * rr, by = ty - (nx * (bx - tx) + nz * (bz - tz)) / ny - .015, o4 = n * 4, v1 = rnd(), v2 = rnd(), v3 = rnd(), v4 = rnd(), sh = shadeK * (.9 + .2 * rnd());
        const cr = gr * sh * warm, cg = gg * sh, cb = gb * sh / warm; let code = 0, h: number, wide: number, lean: number, soft = K.soft, tr = cr, tg = cg, tb = cb;
        if (herb) { code = 17; h = Math.min(K.high * .6 + .03, .05 + .07 * v1) * (.6 + .4 * full); wide = .016 + .016 * v4; lean = .55 + .45 * v2; soft = .5; tr *= .88; tg *= 1; tb *= .78; }
        else { // Im Büschel sind die mittleren Halme die längsten, die äußeren neigen sich nach außen
          const dry = v2 < K.dryShare, ear = v3 > 1 - K.ears * earK; code = ear ? K.ear : !dry && v3 < K.flowers * drift ? (rnd() < .75 ? lead : K.palette[Math.floor(rnd() * K.palette.length)]) : 0;
          h = K.high * tall * (1 - K.vary + 2 * K.vary * v1) * (.6 + .4 * full) * (1.08 - .38 * cf) * (ear ? 1.5 : code ? 1.15 + .25 * v4 : 1); wide = K.wide * (.5 + 1.1 * v4 * v4); lean = (.2 + .8 * Math.pow(rnd(), 1.4)) * (.65 + .35 * cf) * (code ? .5 : 1);
          tr *= K.tip[0]; tg *= K.tip[1]; tb *= K.tip[2]; if (dry) { const k = .55 + .45 * rnd(); tr += (K.dry[0] * dryL - tr) * k; tg += (K.dry[1] * dryL - tg) * k; tb += (K.dry[2] * dryL - tb) * k; } }
        root[o4] = bx; root[o4 + 1] = by; root[o4 + 2] = bz; root[o4 + 3] = h; lo = Math.min(lo, by); hi = Math.max(hi, by + h);
        // Farben als Wurzel gespeichert: so reichen acht Bit auch für dunkles Grün. col ist die Farbe des Bodens, tip die der Spitze
        col[o4] = byte(q(cr)); col[o4 + 1] = byte(q(cg)); col[o4 + 2] = byte(q(cb)); col[o4 + 3] = byte(wide / .16);
        tip[o4] = byte(q(tr)); tip[o4 + 1] = byte(q(tg)); tip[o4 + 2] = byte(q(tb)); tip[o4 + 3] = Math.round(code / 32 * 255);
        va[o4] = byte((((a + (herb ? 0 : (rnd() - .5) * 1.6)) / 6.2832) % 1 + 1) % 1); va[o4 + 1] = byte(lean); va[o4 + 2] = byte(rnd()); va[o4 + 3] = byte(soft * (code && code < 17 ? .7 : 1));
        nor[o4] = byte(nx * .5 + .5); nor[o4 + 1] = byte(nz * .5 + .5); nor[o4 + 2] = byte(rnd()); nor[o4 + 3] = byte(full * Math.min(1, h / .3));
      }
    }
    if (!n) { R.free.push(B); c.state = 'empty'; return asked; }
    for (const k of ['aRoot', 'aCol', 'aTip', 'aVar', 'aNor']) { const at = B.geo.getAttribute(k) as InstancedBufferAttribute; at.clearUpdateRanges(); at.addUpdateRange(0, n * 4); at.needsUpdate = true; }
    B.geo.instanceCount = n; B.geo.boundingSphere = new Sphere(new Vector3(x0 + R.cell / 2, (lo + hi) / 2, z0 + R.cell / 2), Math.hypot(R.cell * .72, (hi - lo) / 2) + 1.5);
    const m = new Mesh(B.geo, R.mat); m.receiveShadow = (o.shadows ?? true) && tier >= 2; m.castShadow = false; m.matrixAutoUpdate = false; m.userData.buf = B; group.add(m); c.mesh = m; c.n = n; c.state = 'ok'; return asked;
  };
  const drop = (key: string, c: Cell) => { if (c.mesh) { group.remove(c.mesh); rings[c.ring].free.push(c.mesh.userData.buf as Buf); } cells.delete(key); };
  const update = (f: Vector3, cam: PerspectiveCamera, height: number) => {
    focus.copy(f); shade.set(f.x, f.z, UNDER_R[tier], UNDER[tier]); const pix = 2 * Math.tan(cam.fov * Math.PI / 360) / Math.max(1, height) * .85; for (const R of rings) R.lod.y = pix;
    const now = performance.now(), todo: [number, string, Cell][] = [];
    rings.forEach((R, ri) => {
      const reach = R.r + R.cell * .1, a0 = Math.floor((f.x - reach) / R.cell), a1 = Math.floor((f.x + reach) / R.cell), b0 = Math.floor((f.z - reach) / R.cell), b1 = Math.floor((f.z + reach) / R.cell);
      for (let iz = b0; iz <= b1; iz++) for (let ix = a0; ix <= a1; ix++) {
        // Abstand des Blickpunkts zur Kachel (0, wenn er darin liegt)
        const dx = Math.max(ix * R.cell - f.x, 0, f.x - (ix + 1) * R.cell), dz = Math.max(iz * R.cell - f.z, 0, f.z - (iz + 1) * R.cell), d = Math.hypot(dx, dz); if (d > reach) continue;
        /* Ganz im inneren Ring ist diese Kachel ausgeblendet: gar nicht erst wachsen lassen */ if (ri && Math.hypot(Math.max(Math.abs(ix * R.cell - f.x), Math.abs((ix + 1) * R.cell - f.x)), Math.max(Math.abs(iz * R.cell - f.z), Math.abs((iz + 1) * R.cell - f.z))) < rings[ri - 1].r * .5) continue;
        const key = ri + ':' + ix + ':' + iz; let c = cells.get(key); if (!c) cells.set(key, c = { ring: ri, ix, iz, state: 'wait', at: 0, mesh: null, n: 0 }); if (c.state === 'wait' && now >= c.at) todo.push([d + ri * 4, key, c]);
      }
    });
    for (const [key, c] of cells) { const R = rings[c.ring], dx = Math.max(c.ix * R.cell - f.x, 0, f.x - (c.ix + 1) * R.cell), dz = Math.max(c.iz * R.cell - f.z, 0, f.z - (c.iz + 1) * R.cell); if (Math.hypot(dx, dz) > R.r + R.cell * .6) drop(key, c); }
    // Nur ein Teil je Bild, das Nächste zuerst: so ruckelt nichts, wenn man schnell fährt
    todo.sort((a, b) => a[0] - b[0]); let budget = first ? 1e9 : BUDGET[tier]; first = false;
    for (const [, , c] of todo) { if (budget <= 0) break; const asked = grow(c); if (asked < 0) { c.at = now + 400; budget -= 5; } else budget -= asked; }
  };
  const refresh = (x0 = -Infinity, z0 = -Infinity, x1 = Infinity, z1 = Infinity) => { for (const [key, c] of [...cells]) { const s = rings[c.ring].cell; if (c.ix * s < x1 && (c.ix + 1) * s > x0 && c.iz * s < z1 && (c.iz + 1) * s > z0) drop(key, c); } };
  const scrap = () => { refresh(); for (const R of rings) { R.free.forEach(b => b.geo.dispose()); R.shape.dispose(); R.mat.dispose(); } };
  return { group, update, refresh, wind, shade, tier: () => tier,
    set: p => { const t = p.tier ?? tier, d = p.density ?? dens; if (t === tier && d === dens) return; scrap(); tier = t; dens = d; rings = build(t); },
    blades: () => { let n = 0; for (const c of cells.values()) n += c.n; return n; }, triangles: () => { let n = 0; for (const c of cells.values()) n += c.n * (2 * rings[c.ring].seg + 1); return n; }, cells: () => group.children.length,
    dispose: () => { scrap(); sheet.tex.dispose(); } };
}

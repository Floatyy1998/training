// Tiere der 3D-Welt: lädt Modell, Farben und Bewegungsplan einer Art und zeichnet einzelne Tiere (Begleiter) oder ganze Herden.
// Die Bewegung rechnet tierleib.ts, hier steht nur Laden und Zeichnen. Jede Haltung liegt als Zeile in einer kleinen Textur, die Grafikkarte verformt danach das Netz:
// So kostet eine ganze Herde einer Art nur wenige Zeichenaufrufe. Fell besteht nah aus vielen dünnen Schalen mit Haarmuster, darüber hängen einzelne Locken.
// Vorn ist +z, links +x, Meter, Ursprung am Boden unter der Mitte des Tiers. Schnittstelle für andere Teile: ladeTier, TierArt, Tier, Herde
import { weltdatei } from '../weltquelle.ts';
import { BufferAttribute, DataArrayTexture, DataTexture, DoubleSide, DynamicDrawUsage, FloatType, FrontSide, Group, InstancedBufferAttribute, InstancedBufferGeometry, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshDepthMaterial, MeshStandardMaterial, NearestFilter, NoColorSpace, RGBADepthPacking, RGBAFormat, RepeatWrapping, SRGBColorSpace, Sphere, TextureLoader, UnsignedByteType, Vector2, Vector3, Color, BufferGeometry, type Camera, type InterleavedBufferAttribute, type Material, type Object3D, type SkinnedMesh, type Texture, ShaderChunk } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { leib, type GangPlan, type Leib, type Skelett, type Zustand } from './tierleib.ts';
import type { Tier as Stufe } from '../worldtier';
import { hole } from '../adresse.ts';

export type { GangPlan, GangWerte, Gang, HalsHaltung, Kette, Leib, RuheHaltung, Zustand } from './tierleib';

/** Alle Arten. Hunde heißen hund_<rasse> */
export type Art = 'lama' | 'alpaka' | 'giraffe' | 'elefant' | 'kuh' | 'schaf' | 'ziege' | 'dromedar' | 'yak' | 'pferd' | 'esel' | `hund_${string}`;
/** Fellzeichnung aus zwei Farben. Jedes Tier bekommt aus seinem seed eine eigene Verteilung: gedreht, gespiegelt, größer oder kleiner. scheck: große Flecken. socken: Gesicht, Halsvorderseite und Beine in der zweiten Farbe. kopf: Kopf und Hals. sattel: Fleck auf dem Rücken. tupfen: kleine Flecken. wild: Bauch und Innenseite der Beine */
/** Fellzeichnung aus zwei Farben. maske: dunkles Gesicht. blesse: weißes Gesicht, je nach form mit Halsstreif oder weißen Beinen. vorn, hinten: Vorhand oder Hinterhand in der zweiten Farbe. wild: heller Bauch und helle Kehle. kappe: dunkler Scheitel und Nacken. flecken: helles Maul und verstreute helle Flecken */
export type Zeichnung = { art: 'maske' | 'blesse' | 'vorn' | 'hinten' | 'wild' | 'kappe' | 'flecken'; /** Bilddatei der zweiten Farbe */ zweit: string; /** Spielart der Zeichnung, 0 bis 1 */ form?: number };
export type Variante = { id: string; name: string; /** Bilddatei mit Farbe oder Fellzeichnung */ farbe: string; /** Zeichnung in einer zweiten Farbe über farbe */ muster?: Zeichnung; /** Das Farbbild enthält eine fertig gemalte Zeichnung */ gemalt?: boolean; /** Zubehör, das diese Variante von sich aus trägt */ zubehoer?: string[]; /** Wie oft sie in Herden vorkommt, 1 = üblich, 0 = nur auf Wunsch */ haeufig?: number };
/** Inhalt von public/models/tiere/<art>.json */
export type TierPlan = {
  art: string; name: string; glb: string;
  /** Maße im Stehen mit Fell in m. kopf: Oberkante des Kopfs ohne Ohren und Hörner. hoeheGesenkt: höchster Punkt bei senken = 1 */
  masse: { breite: number; laenge: number; hoehe: number; schulter: number; kopf: number; hoeheGesenkt?: number };
  /** Orte am Kopf des stehenden Tiers in m, für Fellzeichnungen: Mitte des linken Auges und Maulspitze */
  kopf?: { auge: [number, number, number]; maul: [number, number, number] };
  /** Dreiecke nah, mittel, fern */ stufen: [number, number, number];
  varianten: Variante[];
  /** normal: OpenGL-Richtung. orm: Rot Schatten in Falten, Grün Rauheit, Blau Metall. locken: Haarsträhnen mit Alphakanal */
  texturen: { normal?: string; orm?: string; locken?: string };
  /** Es gibt zu jedem Bild eine halb so große Fassung <name>.h.webp für schwache Geräte */ halb?: boolean;
  /** Fell aus Schalen. laenge: Meter bei COLOR_0 Rot = 1. dichte: wie oft sich das Haarmuster über die ganze Textur wiederholt. schichten: Anzahl bei Stufe 2 und 3 */
  fell?: { laenge: number; dichte: number; schichten?: [number, number]; schwer?: number; wolle?: number; kraus?: number; /** So viele verfilzte Locken liegen bei voller Wolle über dem Vlies */ zotten?: number; /** Feine Wolle (Lama): Locken aus dünnen gewellten Haaren in jeder Wolllänge, wenige Schalen darunter, Zeichnungen fertig gemalt */ fein?: number };
  rauh?: number;
  gang: GangPlan; /** Übersicht: Dauer einer Schrittfolge und übliches Tempo */ gaenge: Record<string, { dauer: number; v?: number }>;
  /** Punkte zum Festmachen: halfter, halsband, sattel … versatz: vom Knochen aus in Metern, in den Achsen des stehenden Tiers */
  anker: Record<string, { knochen: string; versatz: [number, number, number] }>;
  /** Zubehör im Modell (Netze zub_<name>) mit deutschem Namen */ zubehoer?: Record<string, string>;
  quellen: string[];
};

/** Was jede Stufe zeigt. nah und mittel: bis zu dieser Entfernung das feine und das mittlere Netz, fell: Schalen bis dorthin, locken: Strähnen bis dorthin */
export const TIERSTUFEN: Record<Stufe, { nah: number; mittel: number; fell: number; schichten: number; locken: number; schatten: number }> = {
  0: { nah: 0, mittel: 0, fell: 0, schichten: 0, locken: 0, schatten: 0 },
  1: { nah: 0, mittel: 18, fell: 0, schichten: 0, locken: 16, schatten: 0 },
  2: { nah: 11, mittel: 42, fell: 9, schichten: 12, locken: 26, schatten: 40 },
  3: { nah: 20, mittel: 70, fell: 16, schichten: 22, locken: 45, schatten: 80 },
};

export type TierOpts = { variante?: string; seed?: number; /** Größe gegenüber dem Modell, Vorgabe 1 */ groesse?: number; /** Zubehör zusätzlich zur Variante, z. B. ['halfter'] */ zubehoer?: string[]; /** Farbe von Halsband, Halfter und Strick */ band?: string; /** Wolle: 0 frisch geschoren, .4 halb nachgewachsen, .75 voll. Ohne Angabe entscheidet seed */ wolle?: number; /** Geländehöhe im Raum, in dem root liegt */ boden?: ((x: number, z: number) => number) | null };
/** Ein einzelnes Tier. Lage: root.position setzen und root.rotation.y drehen (sonst keine Drehung), danach update aufrufen */
export type Tier = {
  root: Group; readonly plan: TierPlan;
  /** Nach dem Setzen der Lage einmal je Bild. v: Tempo in m/s. zustand weglassen: das Tier läuft nach Tempo und beschäftigt sich im Stehen selbst */
  update(dt: number, v: number, zustand?: Zustand): void;
  /** Lage eines Festmachpunkts im selben Raum wie root.position */ anker(name: string, ziel: Vector3): Vector3;
  /** Lage irgendeines Knochens im selben Raum wie root.position (z. B. Kopf) */ knochen(name: string, ziel: Vector3): Vector3;
  /** Hals senken von 0 bis 1 für niedrige Durchgänge, wird weich ausgeführt */ senken: number;
  /** Wohin das Tier schaut, im selben Raum wie root.position, oder null */ blick: Vector3 | null;
  boden: ((x: number, z: number) => number) | null; readonly zustand: Zustand;
  /** Stufe, Farbe oder Zubehör wechseln */ set(o: { tier?: Stufe; variante?: string; zubehoer?: string[]; band?: string }): void;
  /** Erscheinen und Verschwinden, 0 bis 1 */ sichtbar: number;
  /** Die Grafikkarte hat vom Körper schon Punkte ins Bild gesetzt. Vorher darf nichts gezeigt werden, was am Tier hängt */ readonly gesehen: boolean;
  dispose(): void;
};
/** Ein Tier in einer Herde: Lage frei setzen (x, y, z, yaw), dann leib.update. an = false blendet es aus der Herde */
export type HerdenTier = { leib: Leib; an: boolean; /** Nummer der Variante */ farbe: number; fade: number; zubehoer: string[]; /** Eigene Verteilung der Fellzeichnung, 0 bis 1 */ zeichnung?: number; /** Länge der Wolle wie in TierOpts */ wolle?: number };
export type Herde = { group: Group; tiere: HerdenTier[]; /** Neues Tier in der Herde, null wenn sie voll ist */ neu(o: { seed: number; groesse?: number; variante?: string; zubehoer?: string[]; wolle?: number }): HerdenTier | null; /** Nach allen leib.update einmal je Bild */ zeichnen(kamera: Vector3): void; set(o: { tier: Stufe }): void; stats(): { tiere: number; dreiecke: number; aufrufe: number }; dispose(): void };
export type TierArt = { art: string; plan: TierPlan; skelett: Skelett; neu(o?: TierOpts & { tier?: Stufe }): Tier; herde(cap: number, tier: Stufe): Herde; dispose(): void };

// ---------- Zeichnen ----------
const VPARS = `uniform sampler2D uKnochen; uniform vec4 uFell; attribute vec4 aFell; attribute vec4 aKnochen; attribute vec4 aGewicht; attribute vec4 aTier; attribute float aFade; varying vec4 vTier; varying float vFade; varying vec2 vTUv; varying float vFellL;
#ifdef LOCKEN
attribute vec2 aOrt; attribute vec3 aRuh; varying vec2 vKarte; flat varying vec2 vZot;
#endif
#ifdef BUNT
attribute vec4 aBunt; varying vec4 vBunt;
#endif
#ifdef MUSTER
attribute vec4 aMuster; attribute vec3 aZone; flat varying vec4 vMuster; varying float vWolle; varying vec4 vMO; varying vec4 vMR; uniform sampler2D uOrt; uniform sampler2D uRicht; uniform vec3 uOrtMin; uniform vec3 uOrtSpan; uniform vec4 uLeib;
// Länge der Wolle dieses Tiers gegenüber dem Modell. Im Nachkomma von M.y steht, wie es geschoren ist: 0 frisch geschoren, um die Hälfte halb nachgewachsen, darüber voll. Trägt die Art Zotten (uFell.w), ist das volle Vlies noch etwas dicker
// An Kruppe und Keulen wächst es dabei weniger, sonst sieht das Tier von hinten wie eine Kugel aus, aus der unten Füße ragen.
// Der Hals bleibt bei manchen flauschig (dann sitzt am Halsansatz die Stufe der Schur), bei anderen ist er glatt. Kopf und Läufe sind immer kurz
float tierWolle(float py, float pz, float bein, float hk, vec4 M) { float w = fract(M.y);
  float voll = uFell.w * smoothstep(.55, .72, w), rumpf = mix(.18, 1., smoothstep(.05, .8, w)) * (1. + .3 * voll * mix(.45, 1., smoothstep(-.44, -.16, pz))), nacken = w < .2 ? 1.2 : fract(M.z * 37.3 + .21) < .3 ? .5 : 1. + .15 * voll;
  return mix(mix(mix(rumpf, nacken, smoothstep(.10, .20, hk)), 1., smoothstep(.75, .95, hk)), 1., bein); }
#endif
mat4 tierK(float b, float r) { int x = int(b + .5) * 3; int y = int(r + .5); vec4 p = texelFetch(uKnochen, ivec2(x, y), 0), q = texelFetch(uKnochen, ivec2(x + 1, y), 0), s = texelFetch(uKnochen, ivec2(x + 2, y), 0); return mat4(p.x, q.x, s.x, 0., p.y, q.y, s.y, 0., p.z, q.z, s.z, 0., p.w, q.w, s.w, 1.); }
mat4 tierM() { mat4 m = tierK(aKnochen.x, aTier.x) * aGewicht.x; if (aGewicht.y > 0.) m += tierK(aKnochen.y, aTier.x) * aGewicht.y; if (aGewicht.z > 0.) m += tierK(aKnochen.z, aTier.x) * aGewicht.z; if (aGewicht.w > 0.) m += tierK(aKnochen.w, aTier.x) * aGewicht.w; return m; }
`;
const VNRM = `#include <beginnormal_vertex>
mat4 tM = tierM(); vec3 tN = normalize(mat3(tM) * objectNormal); objectNormal = tN; vTier = aTier; vFade = aFade;
#ifdef MUSTER
vMuster = aMuster;
#endif`;
const VPOS = `vec3 transformed = (tM * vec4(position, 1.)).xyz; float tWo = 1.;
#ifdef LOCKEN
vZot = vec2(0.);
#endif
#ifdef MUSTER
// Ort, Richtung und Körperzone in Ruhe: Haut und Fell nehmen sie genau vom Eckpunkt, eine Locke nimmt Ort und Zone ihrer Wurzel und fragt nur die Richtung der Haut aus der Karte. Der Ort aus der Karte mischte an den Nähten des Bildes linkes und rechtes Bein, das gab dunkle Punkte
#ifdef LOCKEN
vMO = vec4(aRuh / uLeib.x, aZone.x); vMR = vec4(texture2D(uRicht, aOrt).rgb * 2. - 1., aZone.y - aZone.z);
#else
vMO = vec4(position / uLeib.x, aZone.x); vMR = vec4(normal, aZone.y - aZone.z); // im vierten Wert von vMR: 0 Rumpf, bis 1 Hals und Kopf, bis -1 Schwanz
#endif
tWo = tierWolle(vMO.y, vMO.z, vMO.w, vMR.w, aMuster); vWolle = tWo;
#ifdef LOCKEN
#if defined(FEIN) && defined(ZOTTEN)
transformed = (tM * vec4(mix(aRuh, position, clamp(tWo * 1.05, .3, 1.)), 1.)).xyz;
#else
transformed = (tM * vec4(position, 1.)).xyz;
#endif
#ifdef ZOTTEN
vZot = vec2(fract(sin(dot(aRuh, vec3(127.1, 311.7, 74.7))) * 43758.5453), 1.); // jede Locke bekommt einen eigenen Ton
#endif
#endif
#endif
vFellL = aFell.r * tWo; vec3 tSch = vec3(0.);
#ifdef LOCKEN
vKarte = uv; vTUv = aOrt;
#else
vTUv = uv; { float tl = aFell.r * uFell.x * tWo, th = aTier.z, tg = .5 * smoothstep(1., 2.2, tWo); tSch = transformed + tN * tl * .55; // Haut und alle Fellschichten fragen den Schatten in halber Fellhöhe ab, sonst wird sein Rand fleckig
#ifndef SCHALE
if (aTier.w > .5) { transformed -= tN * min(.003, tl * .5); th = 0.; }
#endif
 th = tg + (1. - tg) * th; // dicke Wolle ist unten dicht: die Haut selbst rückt bis zur halben Felllänge nach außen, sonst ändert lange Wolle den Umriss kaum
 vec3 tc = mat3(tM) * (aFell.gba * 2. - 1.); transformed += (tN * (1. - .3 * th) + tc * th * .75 - vec3(0., uFell.y * th * (1. + 1.5 * smoothstep(1., 1.4, tWo)), 0.)) * tl * th; tSch -= transformed; }
#endif
#ifdef BUNT
vBunt = aBunt;
#endif`;
const FPARS = `vec2 tierG = vec2(0.); uniform highp sampler2DArray uFarbe; uniform sampler2D uHaar; uniform vec4 uFell; uniform vec4 uHaarW; uniform vec3 uBand; varying vec4 vTier; varying float vFade; varying vec2 vTUv; varying float vFellL;
#ifdef LOCKEN
uniform sampler2D uLocken; varying vec2 vKarte; flat varying vec2 vZot;
#ifdef ZOTTEN
uniform sampler2D uZottel;
#define tierLk() texture2D(uZottel, vKarte)
#else
#define tierLk() texture2D(uLocken, vKarte)
#endif
#endif
#ifdef BUNT
varying vec4 vBunt;
#endif
#ifdef MUSTER
uniform sampler2D uOrt; uniform sampler2D uRicht; uniform vec3 uOrtMin; uniform vec3 uOrtSpan; uniform vec4 uLeib; uniform vec4 uKopf; flat varying vec4 vMuster; varying float vWolle; varying vec4 vMO; varying vec4 vMR;
const mat3 MSCHIEF = mat3(.844, .449, -.293, -.293, .844, .449, .449, -.293, .844); // dreht das Rauschen aus den Achsen des Tiers, sonst laufen Ränder senkrecht oder waagrecht
float mh(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float mn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(mh(i), mh(i + vec3(1., 0., 0.)), f.x), mix(mh(i + vec3(0., 1., 0.)), mh(i + vec3(1., 1., 0.)), f.x), f.y), mix(mix(mh(i + vec3(0., 0., 1.)), mh(i + vec3(1., 0., 1.)), f.x), mix(mh(i + vec3(0., 1., 1.)), mh(i + vec3(1.)), f.x), f.y), f.z); }
// Anteil der zweiten Farbe an dieser Stelle. Gerechnet am stehenden Tier im Raum, darum laufen Zeichnungen ohne Naht über Hals, Rumpf und Beine. Maße in Schulterhöhen: y nach oben, z nach vorn.
// Jede Art ist einem Foto echter Lamas nachgebaut (Liste in scripts/blender/tiere_lama.py). Kein Rand läuft waagrecht, senkrecht oder an einem Gelenk entlang: Er folgt einer schrägen Linie am Körper,
// die ein grobes Rauschen um 5 bis 10 cm verbiegt, mit Inseln der anderen Farbe daneben, und ist ein weiches Band von 2 bis 4 cm, in dem sich die Strähnen mischen
float tierMuster(vec3 p, vec3 n, float bein, float hk, vec4 M, float haar, float lang) {
  float sp = p.x < 0. ? -1. : 1.; // nicht sign(): das gibt genau auf der Mittellinie 0, dort lag dann der Augenfleck in der Kopfmitte
  float sd = M.z, form = M.w, s1 = fract(sd * 7.31 + .13), s2 = fract(sd * 13.71 + .57), s3 = fract(sd * 29.17 + .31), s4 = fract(sd * 53.93 + .77);
  vec3 q = p; if (s1 > .5) q.x = -q.x; float w = s2 * 6.2832, c = cos(w), s = sin(w); vec3 d = MSCHIEF * (vec3(q.x * c + q.z * s, q.y, q.z * c - q.x * s) * mix(.85, 1.25, s3)) + vec3(s1, s2, s3) * 37.;
  float v1 = mn(d * 1.6 + 11.), v2 = mn(d * 1.6 + 29.); d += vec3(v1 - .5, v2 - .5, .5 - v1) * .45;
  float g = mn(d * 2.6) * .65 + mn(d * 5.7 + 7.) * .35, insel = mn(d * 10. + 3.), zot = mn(d * 29. + 13.), R = (g - .5) * .80 + (insel - .5) * .24 + (zot - .5) * .035 * mix(.35, 1., smoothstep(.02, .25, lang)), B = .014 + haar * 0., m = 0., zung = mn(vec3(p.x * 26., p.y * 4.5, p.z * 26.) + sd * 31.), Rn = (g - .5) * .36 + (zung - .5) * .11; // Rn: ruhiger Rand ohne Inseln fern der Grenze, dafür mit Zungen von 2 bis 6 cm entlang der hängenden Strähnen // nichts Feineres als die Zottel (4 cm) verbiegt den Rand: Rauschen in der Größe einzelner Haare gab dort, wo der Rand flach verläuft, Pfeffer und Salz
  // Kopf: t läuft vom Genick (0) zur Maulspitze (1), de ist der Abstand zum Auge der eigenen Seite. Hals: hy von der Schulter (0) zum Genick (1), vorn 1 an der Kehle, -1 im Nacken
  float kopf = smoothstep(.55, .9, hk), hals = smoothstep(.08, .2, hk) * (1. - kopf), rumpf = (1. - bein) * (1. - smoothstep(.05, .2, hk)), t = (p.z - uLeib.y) / (uKopf.w - uLeib.y), hy = clamp((p.y - .9) / (uLeib.z - .9), 0., 1.), vorn = n.z * .9 - n.y * .3;
  float de = length((p - vec3(sp * uKopf.x, uKopf.y, uKopf.z)) * vec3(.8, 1.15, .8)), latz = length((p - vec3(0., mix(.74, .82, s3), .43)) * vec3(1.2, .85, 1.5)), wisch = length((p - vec3(sp * uKopf.x, uKopf.y + .012, uKopf.z - .035)) * vec3(.8, 1.25, .55)), // latz: Abstand zur Mitte der Brust. wisch: Abstand zu einem länglichen Fleck vom Auge zum Ohr hin
    lh = fract(s3 * 3.7 + s1 * 1.9 + step(0., p.x) * .37 + step(0., p.z) * .61); // je Bein ein eigener Wert. Kein steiler Hash: der Zufallswert des Tiers kommt als Wert je Bildpunkt an, und ein Hash mit großem Faktor machte aus seinen Rundungsfehlern einzelne Punkte in der anderen Farbe
  if (M.x < 1.5) { // dunkle Maske: Maul, Nasenrücken und Augen dunkel, über Wangen und Stirn läuft sie aus
    m = kopf * max(smoothstep(.14, .62, t + (g - .5) * .4) * .94, (1. - smoothstep(.03, .09, de + R * .3)) * .9); }
  else if (M.x < 2.5) { // dunkles Tier mit weißem Gesicht. form bis 1/3: dazu ein unterbrochener weißer Streif vorn am Hals, der zur Brust breiter wird. Bis 2/3: Stirn und Ohren auch weiß. Darüber: weiße Beine
    float mitte = form > .34 && form < .67 ? 1. : 0., auge = 1. - mix(smoothstep(-B, B, de - mix(.042, .066, s3) + R * .25), smoothstep(-.028, .028, length((p - vec3(sp * uKopf.x, uKopf.y + .006, uKopf.z - .012)) * vec3(.8, 1.15, .78)) - mix(.040, .052, s3) + Rn * .15), mitte);
    float rand = mix(t - mix(.24, .40, s2) + (p.y - uKopf.y) * .9, t - mix(.02, .16, s2) + (p.y - uKopf.y) * .6 + max(0., p.y - uKopf.y - .04) * 2.5, mitte), bm = mix(B, .035, mitte), gesicht = smoothstep(.2, .5, hk) * smoothstep(-bm, bm, rand + mix(R * .6, Rn * .9, mitte)) * (1. - auge);
    float streif = 0., fuss = 0.;
    if (form < .34) { // Kehlstreif und Brustfleck in einem Zug: breit unter dem Kinn, am Hals schmal und stellenweise spitz auslaufend, zur Brust hin ein Fleck, der nach unten ausfranst. Die Breite ändert sich, nie schneidet eine Höhe den Streif gerade ab
      float yh = (p.y - .9) / (uLeib.z - .9), quer = abs(p.x + (mn(vec3(p.y * 5. + s2 * 11., s1 * 7., 1.5)) - .5) * .07), luecke = smoothstep(.42, .72, mn(vec3(p.y * 8. + s1 * 17., s2 * 9., s3 * 5.)));
      float breit = .020 + .040 * smoothstep(.60, .95, yh) + step(.3, s1) * mix(.045, .075, s4) * exp(-pow((yh + .02) / .30, 2.)) - .048 * luecke * smoothstep(-.1, .25, yh) - .16 * smoothstep(-.22, -.62, yh);
      streif = (1. - bein) * (1. - kopf) * smoothstep(-.05, .15, n.z) * smoothstep(-.010, .010, breit - quer + (g - .5) * .13 + (insel - .5) * .055 + (zung - .5) * .065); }
    if (mitte > .5) streif = hals * smoothstep(-.12, .12, vorn - .5 + (hy - mix(.45, .75, s3)) * 2. + Rn * 2.5 + (mn(vec3(p.x * 14., p.y * 4.5, p.z * 14.) + sd * 23.) - .5) * .45); // das Weiß zieht vorn an der Kehle ein Stück hinunter und wird dabei schmal
    if (form > .67 || s1 > .62 && mitte < .5) { float hs = lh < .22 ? -1. : mix(.10, .47, lh); fuss = (1. - smoothstep(-B, B, p.y - hs + n.z * (s2 - .5) * .10 + R * .8)) * (1. - smoothstep(.50, .58, p.y)); }
    m = max(max(gesicht, streif), fuss); }
  else if (M.x < 3.5) { // vorn die zweite Farbe: Kopf, Hals und Vorhand, der Rand läuft schräg hinter der Schulter über den Rumpf. form über 1/2: dunkle Flecken um die Augen
    float tief = max(bein, 1. - smoothstep(.50, .66, p.y)), u = mix(p.z - clamp(p.y - .8, -.22, .22) * mix(.5, 1.1, s3) + smoothstep(.05, .3, hk) * .4 - mix(-.05, .15, s4) + R * 1.3 - (insel - .5) * .24, p.z * 2. + Rn * .3, tief); m = smoothstep(-B, B, u); /* tief: an den Läufen entscheidet nur vorn oder hinten, sonst sitzt eine weiße Insel am schwarzen Hinterbein */ if (form > .5) m *= smoothstep(-.03, .03, wisch - mix(.05, .07, s3) + Rn * .22); }
  else if (M.x < 4.5) { // hinten die zweite Farbe: Kruppe, Keulen und Hinterbeine, der Rand läuft von der Hüfte schräg nach vorn unten zum Bauch
    float u1 = -p.z - mix(.10, .22, s4) + (.7 - p.y) * .5, u2 = mix(.80, .88, s3) - p.y + (-p.z - .3) * .6; m = smoothstep(-B, B, min(u1, u2) + Rn * .45) * (1. - smoothstep(.0, .12, hk)) * smoothstep(-.5, -.15, hk); } // der Rücken bleibt bis zur Kruppe in der Grundfarbe, der Schwanz auch
  else if (M.x < 5.5) { // Wildzeichnung: Rücken und Nacken dunkel, hell sind Bauch, Innenseiten und Unterbeine, Kehle und Untergesicht. form 1: der ganze Hals und Kopf hell, nur am Halsansatz zieht das Dunkle den Nacken hinauf
    float linie = mix(.56, .66, s4) + abs(p.z + .05) * mix(.10, .30, s2) + p.z * (s3 - .5) * .3 + form * .05, unten = smoothstep(-B, B, linie - p.y + Rn * mix(.7, 1.3, form)) * (1. - smoothstep(.05, .2, hk));
    float innen = smoothstep(.05, .5, -sp * n.x + (g - .5) * .6) * (1. - smoothstep(.56, .66, p.y)), lauf = bein * smoothstep(-B, B, mix(.22, .46, lh) + form * .14 - p.y + Rn);
    float brust = (1. - bein) * smoothstep(-B, B, mix(.20, .30, s4) - latz + Rn);
    float kehle = hals * smoothstep(-.10, .10, mix(vorn - .35, (hy - mix(.15, .6, s2)) * 1.6 + vorn * .5, form) + (g - .5) * 1.0);
    float gesicht = kopf * mix(smoothstep(-B, B, uKopf.y - .015 - p.y + (t - .5) * .08 + R * .5), 1., smoothstep(.4, .8, form));
    m = max(max(max(unten, innen), max(lauf, brust)), max(kehle, gesicht)); }
  else if (M.x < 6.5) { // Kappe: Scheitel, Ohren und Wangen in der zweiten Farbe, sie läuft im Nacken unterschiedlich weit den Hals hinab. Vor den Augen bleibt das Gesicht hell, um die Augen dunkel
    float schopf = smoothstep(.06, .025, abs(p.x)) * smoothstep(uKopf.y, uKopf.y + .03, p.y), nacken = smoothstep(-B, B, mix(.11, .17, s4) + form * .06 + schopf * .05 - length((p - vec3(0., uLeib.z + .02, uLeib.y - .03)) * vec3(1., mix(.95, .7, form), 1.)) + R * .45), gesicht = smoothstep(-B, B, t - mix(.42, .58, s2) - schopf * .08 + max(0., uKopf.y - .02 - p.y) * 1.5 + R * .6); // schopf: oben auf der Mittellinie reicht die Kappe bis vor den Stirnschopf, sonst wurzeln einzelne seiner Haare im Weiß und stehen hell über der Kappe
    m = max(smoothstep(.08, .2, hk) * nacken * (1. - gesicht * kopf), (1. - smoothstep(-B, B, de - mix(.035, .055, s3) + R * .25)) * kopf * step(.3, s1)); }
  else { // helles Maul und heller Brustfleck, sonst nichts (Tupfen gibt es bei Lamas nicht)
    float brust = (1. - bein) * smoothstep(-.03, .03, mix(.15, .24, s4) - latz + Rn);
    m = max(kopf * smoothstep(-.07, .07, t - mix(.66, .82, s2) + (uKopf.y - p.y) * .9 + Rn) * .95, brust * .92); }
  return smoothstep(.3, .7, clamp(m, 0., 1.)); // scharfe Grenze: jedes Haar trägt die Farbe seiner Wurzel, dazwischen liegt kein grauer Saum
}
// Kein Fell ist in sich einfarbig: wolkig ungleich über den Körper, Bauch, Keulen und Läufe vom Schmutz gelblich grau, der Rücken von der Sonne ausgeblichen,
// jede Strähne an der Wurzel dunkler und an der Spitze rötlich heller, das kurze glatte Haar an Gesicht und Läufen etwas matter als die Wolle. spitze: 0 Wurzel, 1 Spitze. lang: Felllänge in m
#ifdef FEIN
#define TON .35
#else
#define TON 1.
#endif
vec3 tierTon(vec3 f, vec3 p, vec3 n, float bein, float hk, float sd, float spitze, float lang) {
  float hell = smoothstep(.10, .55, dot(f, vec3(.3, .6, .1))), s1 = fract(sd * 17.31 + .43), s2 = fract(sd * 23.71 + .17); vec3 d = MSCHIEF * p * 3.1 + sd * 53.; float wolk = mn(d) * .6 + mn(d * 2.7 + 5.) * .4, rumpf = (1. - bein) * (1. - smoothstep(.05, .2, hk));
  float bauch = (1. - smoothstep(.5, .72, p.y)) * smoothstep(-.2, .5, -n.y) * rumpf, keule = (1. - smoothstep(-.5, -.3, p.z)) * (1. - smoothstep(.6, .95, p.y)) * rumpf, laeufe = bein * (1. - smoothstep(.1, .45, p.y));
  float schmutz = clamp(max(max(bauch, keule * .8), laeufe * .7) * (.45 + .9 * wolk), 0., 1.) * mix(.5, 1., s1), oben = smoothstep(.2, .85, n.y) * rumpf;
  f *= mix(.84 + .32 * wolk, .95 + .10 * wolk, hell) * (1. + .30 * hell * (1. - schmutz)); f = mix(f, f * vec3(.80, .74, .62), schmutz * mix(.25, .6, hell)); f = mix(f, f * vec3(1.28, 1.12, .88) + vec3(.035, .02, .008), oben * (1. - hell) * mix(.4, .85, s2) * TON);
  f *= mix(vec3(1.), mix(vec3(.84, .87, .93), mix(vec3(1.08, 1.02, .96), vec3(1.20, 1.05, .85), TON), spitze), (1. - hell) * smoothstep(.02, .10, lang));
  float kurz = 1. - smoothstep(.012, .04, lang), l = dot(f, vec3(.3, .6, .1)); return mix(f, mix(vec3(l), f, .72) * mix(.90, .97, hell), kurz * .8);
}
#endif
#ifdef HAUT
float samt(vec2 u) { return texture2D(uHaar, u * uHaarW.x * vec2(1.9, .42)).r * .00013 + texture2D(uHaar, u * uHaarW.x * vec2(.62, .20) + .27).r * .00024; } // Höhe des kurzen Fells in m
#endif
`;
const FADE = 'if (vFade < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard;\n#include <clipping_planes_fragment>';
const FMAP = `#ifdef BUNT
diffuseColor.rgb *= mix(vBunt.rgb, uBand * (.55 + .9 * vBunt.r), vBunt.a);
vec2 gw = vTUv * 2600.; diffuseColor.rgb *= 1. + (1. - smoothstep(.7, 2.4, max(fwidth(gw.x), fwidth(gw.y)))) * .24 * sin(gw.x) * sin(gw.y); if (vTUv.y > .005) diffuseColor.rgb *= .84 + .32 * texture2D(uHaar, vTUv * vec2(22., 60.)).g * texture2D(uHaar, vTUv * 7. + .3).b * 2.; // Gewebe: die UV der Riemen sind Meter, dazu leicht ungleiche Färbung
#else
#if defined(FEIN) && defined(SCHALE)
vec3 tierF = texture(uFarbe, vec3(vTUv + (vec2(texture2D(uHaar, vTUv * uHaarW.x * vec2(.9, .4)).g, texture2D(uHaar, vTUv * uHaarW.x * vec2(.8, .33) + .5).g) - .5) * vec2(.0025, .007) * smoothstep(.02, .2, vFellL), vTier.y)).rgb; // jedes Haar trägt die Farbe seiner Wurzel: Farbgrenzen verzahnen sich Strähne für Strähne
#else
vec3 tierF = texture(uFarbe, vec3(vTUv, vTier.y)).rgb;
#endif
#ifdef MUSTER
{ vec3 mp = vMO.xyz, mq = normalize(vMR.xyz); float mB = vMO.w, mK = vMR.w;
if (vMuster.x > .5) tierF = mix(tierF, texture(uFarbe, vec3(vTUv, floor(vMuster.y + .01))).rgb, tierMuster(mp, mq, mB, mK, vMuster, texture2D(uHaar, vTUv * uHaarW.x * vec2(.9, .26)).r, vFellL));
#ifdef LOCKEN
tierF = tierTon(tierF, mp, mq, mB, mK, vMuster.z, vKarte.y, .1); 
#ifdef FEIN
tierF *= mix(1., (.95 + .10 * vZot.x) * mix(.80, 1.05, smoothstep(0., .45, vKarte.y)), vZot.y);
#else
tierF *= mix(1., (.90 + .20 * vZot.x) * mix(.72, 1.06, smoothstep(0., .5, vKarte.y)), vZot.y);
#endif
 // volle Wolle: jede Locke in etwas anderem Ton, an der Wurzel liegt sie im Schatten der Nachbarn
#else
tierF = tierTon(tierF, mp, mq, mB, mK, vMuster.z, vTier.z, vFellL * uFell.x);
#endif
}
#endif
#ifdef LOCKEN
vec4 lk = tierLk(); float deck = clamp((lk.a - .42) / max(fwidth(lk.a), .02) + .5, 0., 1.); deck = mix(deck, clamp((lk.a - .08) * 1.25, 0., 1.), step(.5, uFell.z) * smoothstep(.8, 2.5, 512. * max(fwidth(vKarte.x), fwidth(vKarte.y)))); /* klein im Bild: Anteil der Haare statt voller Fläche */ 
#if defined(FEIN) && defined(ZOTTEN)
float fernL = smoothstep(35., 90., 512. * max(fwidth(vKarte.x), fwidth(vKarte.y))); deck = mix(deck, clamp((lk.a - .06) * 1.9, 0., 1.), fernL); tierF *= mix(1., .80 + .28 * vKarte.y, fernL); /* Herde ab etwa 8 m: Locken bleiben als Büschel mit dunkler Wurzel lesbar, sonst wirkt das Tier wie glatter Ton. Näher nicht, da sähen sie aus wie Federn */
#endif
#if defined(MUSTER) && !(defined(FEIN) && defined(ZOTTEN))
if (vWolle < .97) deck *= 1. - smoothstep(vWolle * 1.15 - .33, vWolle * 1.15 - .15, vKarte.y);
#endif
if (deck <= .02) discard; diffuseColor.a = deck; float hw = smoothstep(.10, .55, dot(tierF, vec3(.3, .6, .1))); 
#ifdef ZOTTEN

#ifdef FEIN
if (vWolle < .34) discard; tierF *= mix(.50, .72, hw) + mix(.68, .36, hw) * lk.r;
#else
if (vWolle < .7) discard; /* geschorener Hals: keine Locken */ tierF *= mix(.42, .66, hw) + mix(.84, .44, hw) * lk.r;
#endif

#else
tierF *= uFell.z > .5 ? mix(.52, .74, hw) + mix(.52, .30, hw) * lk.r : mix(.34, .60, hw) + mix(.70, .46, hw) * lk.r;
#endif
#endif
#ifdef SCHALE
float lang = vFellL * uFell.x, wo = uHaarW.y * smoothstep(.010, .032, lang), strich = step(.5, uFell.z); vec2 hu = vTUv * uHaarW.x * mix(vec2(1.), vec2(1.12, mix(.30, .74, uHaarW.z)), strich); float kr = texture2D(uHaar, vTUv * uHaarW.x * .31 + .13).b; hu.x += strich * wo * mix(.0070, .0125, uHaarW.z) * sin(vTUv.y * uHaarW.x * 47. + kr * 21.) * (.5 + kr); /* gekräuselte Wolle */ // strich: das Haar läuft im Bild nach unten, Strähnen werden länglich
vec4 hr = strich > .5 ? mix(texture2D(uHaar, hu * 1.9), texture2D(uHaar, hu), smoothstep(.009, .018, lang)) : lang < .013 ? texture2D(uHaar, hu * 1.9) : texture2D(uHaar, hu), gr = texture2D(uHaar, hu * mix(.42, .70, strich) + .61), bs = texture2D(uHaar, hu * mix(.17, .34, strich) + .37); float bu = texture2D(uHaar, vTUv * uHaarW.x * .23 + .37).b;
float hw = smoothstep(.10, .55, dot(tierF, vec3(.3, .6, .1))); // helle Wolle streut das Licht: keine dunklen Wurzeln
float hoch = mix(hr.r, mix((bs.r * .80 + hr.r * .42) * (.70 + .45 * bu), (gr.r * .60 + hr.r * .44 + bs.r * .18) * (.72 + .42 * bu), strich), wo) * smoothstep(.012, .085, vFellL); vec4 zo = texture2D(uHaar, vTUv * uHaarW.x * vec2(.085, .030) + vec2(kr * .02, .19)); float zk = strich * smoothstep(.030, .058, lang) * (1. - .8 * uHaarW.z); hoch *= mix(1., .58 + .66 * zo.r, zk); /* Zotteln: handbreite Büschel, dazwischen wird das Fell tiefer und dunkler */ hoch = max(hoch, mix(.32, .52, uHaarW.z) * smoothstep(.007, .015, lang) * strich); // der Grund der Wolle ist immer dicht, sonst schaut die Haut durch
 float hz = vTier.z + strich * wo * .055 * (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5); /* Schalenhöhe je Bildpunkt leicht verstreut, sonst zeichnen sich die Schalen am Rand als Kamm ab */ float deck = clamp((hoch - hz) / max(fwidth(hoch) * .55, mix(.03, .085, strich * wo)) + .5, 0., 1.); if (deck <= .02) discard; diffuseColor.a = deck; // Teildeckung: Haarkanten werden mit der Mehrfachabtastung weich
tierF *= mix(1., mix(mix(mix(.62, mix(.42, .56, strich), wo), mix(.68, .86, strich), hw), mix(1.12, 1.05, hw), vTier.z), smoothstep(.02, .14, vFellL)) * mix(.84 + .32 * hr.g, .90 + .20 * hr.g, strich) * mix(1., mix((.76 + .38 * bs.g) * (.80 + .36 * bu), (.91 + .15 * gr.g) * (.94 + .10 * bs.g) * (.92 + .15 * bu) * mix(1., .90 + .20 * zo.g, zk), strich), wo);
#else
#ifndef LOCKEN
if (uFell.z > 0.) { float kz = smoothstep(.002, .012, vFellL);
#ifdef USE_ROUGHNESSMAP
kz = smoothstep(.45, .75, texture2D(roughnessMap, vTUv).g); // überall außer auf Augapfel und Nägeln
#endif
vec4 fein = texture2D(uHaar, vTUv * uHaarW.x * vec2(1.9, .42)), buesch = texture2D(uHaar, vTUv * uHaarW.x * vec2(.62, .20) + .27); tierF *= mix(1., (.80 + .20 * fein.g + .20 * fein.r) * (.93 + .13 * buesch.g), kz);
#ifdef HAUT
tierG = (vec2(samt(vTUv + dFdx(vTUv)), samt(vTUv + dFdy(vTUv))) - samt(vTUv)) * kz * (1. - smoothstep(.02, .05, vFellL * uFell.x));
#endif
} // kurzes, samtiges Fell auf der Haut, längs zum Haarstrich; tierG: Gefälle seiner Höhe zum Nachbarpunkt, für das Licht
#endif
tierF *= mix(1., mix(.5, .92, smoothstep(.10, .55, dot(tierF, vec3(.3, .6, .1)))), vTier.w * min(1., vFellL * 3.));
#endif
diffuseColor.rgb *= tierF;
#endif`;
/** Dunkles Fell im Gegenlicht: Auch schwarze Haare spiegeln ein paar Prozent des Himmels, am Rand mehr, und gegen die Sonne leuchten ihre Spitzen als schmaler Saum. Ohne das blieb vom Tier nur ein Umriss.
 *  Alles hängt am Licht, das dort wirklich ankommt (Himmel, Sonne samt Schatten), darum leuchtet nachts nichts von selbst. Helles Fell bleibt, wie es ist */
const SAUM = `#include <lights_fragment_end>
{ vec3 sV = normalize(vViewPosition), sL = vec3(0.); float sR = 1. - saturate(dot(normal, sV)), sH = dot(diffuseColor.rgb, vec3(.3, .6, .1)), sD = 1. - smoothstep(.02, .14, sH), sT = .45 + 1.1 * smoothstep(.0, .05, sH), sG = 0.;
#if NUM_DIR_LIGHTS > 0
sG = smoothstep(.15, -.55, dot(sV, directionalLights[0].direction)); sL = directionalLights[0].color * .16; // sG: wie weit die Sonne hinter dem Tier steht. sL: was der besonnte Boden davon zurückwirft
reflectedLight.directDiffuse += directLight.color * RECIPROCAL_PI * sD * .16 * pow(sR, 4.) * saturate(-dot(sV, directLight.direction)) * vec3(1.08, 1., .90);
#endif
reflectedLight.indirectDiffuse += (irradiance + sL * sG) * RECIPROCAL_PI * sD * sT * (.014 + .028 * sG + (.03 + .04 * sG) * sR * sR * sR) * vec3(1.06, 1., .94);
}`;
type U = Record<string, { value: unknown }>;
function umbau<M extends Material>(m: M, u: U, key: string, depth: boolean): M {
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = VPARS + (depth ? s.vertexShader.replace('#include <begin_vertex>', 'mat4 tM = tierM(); vec3 tN = normalize(mat3(tM) * normal); vTier = aTier; vFade = aFade;\n' + VPOS) : s.vertexShader.replace('#include <beginnormal_vertex>', VNRM).replace('#include <begin_vertex>', VPOS).replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n#ifdef USE_SHADOWMAP\nvec4 tSw = vec4(tSch, 0.);\n#ifdef USE_INSTANCING\ntSw = instanceMatrix * tSw;\n#endif\nworldPosition += modelMatrix * tSw;\n#endif'));
    s.fragmentShader = FPARS + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADE).replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef LOCKEN\nnormal = normalize(vNormal);\n#endif').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n#ifdef HAUT\n{ vec3 tx = dFdx(-vViewPosition), ty = dFdy(-vViewPosition), r1 = cross(ty, normal), r2 = cross(normal, tx); float de = dot(tx, r1); vec3 gd = sign(de) * (tierG.x * r1 + tierG.y * r2); normal = normalize(abs(de) * normal - gd); }\n#endif').replace('#include <map_fragment>', depth ? (m.defines?.LOCKEN !== undefined ? 'if (tierLk().a < .42) discard;\n#if defined(MUSTER) && !(defined(FEIN) && defined(ZOTTEN))\nif (vWolle < .97 && vKarte.y > vWolle * 1.15 - .2) discard;\n#endif' : '') : FMAP); if (!depth && (m.defines?.FELL !== undefined)) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', SAUM); if (!depth) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', ShaderChunk.lights_fragment_begin.replace(/directionalLightShadow\.shadowIntensity/g, m.defines?.LOCKEN !== undefined || m.defines?.SCHALE !== undefined ? 'directionalLightShadow.shadowIntensity * .8' : 'directionalLightShadow.shadowIntensity * mix(1., .72, smoothstep(.05, .18, vFellL))')); }; // Licht dringt ein Stück ins Fell
  m.customProgramCacheKey = () => 'tier' + key + (depth ? 'T' : 'F'); return m;
}

/** Haarmuster, einmal für alle Tiere: Rot Höhe der Strähne an dieser Stelle, Grün Helligkeit der Strähne, Blau Büschel */
let HAAR: DataTexture | null = null;
function haar(): DataTexture {
  if (HAAR) return HAAR; const n = 512, c = 104, d = new Uint8Array(n * n * 4), zell = new Float32Array(c * c * 5); // je Zelle eine Strähne: Lage, Höhe, Helligkeit, Dicke
  for (let j = 0; j < c; j++) for (let i = 0; i < c; i++) for (let k = 0; k < 5; k++) { const s = Math.sin(i * 127.1 + j * 311.7 + (k + 1) * 74.7) * 43758.5453; zell[(j * c + i) * 5 + k] = s - Math.floor(s); }
  const weich = (m: number) => { const g = new Float32Array(m * m); for (let i = 0; i < g.length; i++) { const s = Math.sin(i * 91.7 + m) * 24634.6345; g[i] = s - Math.floor(s); } return (x: number, y: number) => { const fx = x / n * m, fy = y / n * m, i = Math.floor(fx), j = Math.floor(fy), u = fx - i, v = fy - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), i1 = (i + 1) % m, j1 = (j + 1) % m; return (g[j * m + i] * (1 - a) + g[j * m + i1] * a) * (1 - b) + (g[j1 * m + i] * (1 - a) + g[j1 * m + i1] * a) * b; }; }, w1 = weich(9), w2 = weich(21);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const gx = x / n * c, gy = y / n * c, ci = Math.floor(gx), cj = Math.floor(gy); let best = 0, shade = .5;
    for (let j = cj - 1; j <= cj + 1; j++) for (let i = ci - 1; i <= ci + 1; i++) { const q = (((j + c) % c) * c + (i + c) % c) * 5, dx = gx - i - .2 - .6 * zell[q], dy = gy - j - .2 - .6 * zell[q + 1], t = (.55 + .45 * zell[q + 2]) * (1.18 - Math.sqrt(dx * dx + dy * dy) / (.62 + .3 * zell[q + 4])); if (t > best) { best = t; shade = zell[q + 3]; } }
    const k = (y * n + x) * 4; d[k] = Math.min(255, best * 255); d[k + 1] = shade * 255; d[k + 2] = Math.min(255, (w1(x, y) * .6 + w2(x, y) * .4) * 255); d[k + 3] = 255; }
  const t = new DataTexture(d, n, n, RGBAFormat); t.wrapS = t.wrapT = RepeatWrapping; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return HAAR = t;
}

let ZOTTEL: DataTexture | null = null;
/** Bild für die Locken voller Wolle: vier Spalten, in jeder eine verfilzte Locke aus gewellten Fasern. Oben setzt jede Faser an anderer Stelle an, nach unten laufen sie zu drei ungleich langen Spitzen zusammen. Rot, Grün, Blau = Helligkeit der Fasern, Alpha = Wolle */
function zottel(): DataTexture {
  if (ZOTTEL) return ZOTTEL; const B = 512, H = 256, C = 4, cw = B / C, a = new Float32Array(B * H), h = new Float32Array(B * H).fill(.6), d = new Uint8Array(B * H * 4), r = zufall(7);
  for (let c = 0; c < C; c++) { const weite = .10 + .05 * c, welle = 1.6 + 1.3 * r(), ph = r() * 6.28, bogen = (r() - .5) * .16;
    for (let k = 0; k < 24; k++) { const o = (k % 12 + .5) / 12 * 2 - 1 + (r() - .5) * .16, start = r() * .10 + .05 * o * o, ende = (.70 + .30 * r()) * (1 - .22 * Math.abs(o)), ziel = Math.round(o * 1.4) * weite + (r() - .5) * .05, hell = (.16 + .84 * r()) * (1 - .22 * o * o), dick = cw * (.022 + .024 * r()), p2 = r() * 6.28;
      for (let y = 0; y < H; y++) { const v = (y + .5) / H; if (v < start || v > ende) continue; const zu = Math.pow(v, 1.5), x = (c + .5 + (o * .33 * (1 - .3 * Math.pow(1 - v, 3))) * (1 - zu) + ziel * zu + Math.sin(v * 6.28 * welle + ph) * .060 * v ** .5 + Math.sin(v * 6.28 * 3.5 + p2) * .016 + bogen * v * v) * cw, w = dick * Math.min(1, (v - start) / .06) * Math.pow(Math.max(0, 1 - Math.pow(v / ende, 4)), .6);
        for (let X = Math.max(c * cw + 2, Math.floor(x - w - 1)); X <= Math.min((c + 1) * cw - 3, Math.ceil(x + w + 1)); X++) { const e = Math.abs(X + .5 - x), al = Math.max(0, Math.min(1, w - e + .5)), i = y * B + X; if (al <= 0) continue; const ton = hell * (1 - .45 * (e / Math.max(w, .5)) ** 2) + .10; if (al > a[i] * .7) h[i] = ton; a[i] = Math.max(a[i], al); } } } }
  for (let i = 0; i < B * H; i++) { d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = Math.round(Math.min(1, h[i]) * 255); d[i * 4 + 3] = Math.round(a[i] * 255); }
  const t = new DataTexture(d, B, H, RGBAFormat); t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return ZOTTEL = t;
}
let KRAUS: DataTexture | null = null;
/** Bild für die Büschel der Huacaya-Wolle: vier Spalten, in jeder ein dichtes, stumpf endendes Büschel aus stark gekräuselten Fasern, 3 bis 5 cm lang. Lange, spitze Haare sähen am Alpaka nach Lama aus */
function krause(): DataTexture {
  if (KRAUS) return KRAUS; const B = 1024, H = 256, C = 4, cw = B / C, a = new Float32Array(B * H), h = new Float32Array(B * H).fill(.72), d = new Uint8Array(B * H * 4), r = zufall(29);
  for (let c = 0; c < C; c++) { const g = Array.from({ length: 5 }, (_, i) => ({ m: (i + .5) / 5 * 1.5 - .75 + (r() - .5) * .16, ph: r() * 6.28, f: 3.2 + 1.6 * r(), amp: .016 + .014 * r(), hell: .62 + .20 * r(), ende: .74 + .20 * r() }));
    for (let k = 0; k < 130; k++) { const b = g[k % 5], o = (r() - .5) * .40, ganz = b.m + o, start = r() * .10 + .06 * ganz * ganz, ende = b.ende * (.80 + .22 * r()) * (1 - .20 * ganz * ganz), hell = b.hell + (r() - .5) * .24, dick = 1.1 + 1.0 * r(), p2 = r() * 6.28, f2 = 7 + 4 * r();
      for (let y = 0; y < H; y++) { const v = (y + .5) / H; if (v < start || v > ende) continue; const x = (c + .5 + (b.m * (1 - .18 * v) + o * (1 - .55 * v)) * .42 + Math.sin(v * 6.28 * b.f + b.ph) * b.amp + Math.sin(v * 6.28 * f2 + p2) * .007) * cw, w = dick * Math.min(1, (v - start) / .06) * Math.max(0, 1 - (v / ende) ** 9) ** .5;
        for (let X = Math.max(c * cw + 3, Math.floor(x - w - 1)); X <= Math.min((c + 1) * cw - 4, Math.ceil(x + w + 1)); X++) { const e = Math.abs(X + .5 - x), al = Math.max(0, Math.min(1, w - e + .5)), i = y * B + X; if (al <= 0) continue; if (al > a[i] * .7) h[i] = hell * (1 - .25 * (e / Math.max(w, .5)) ** 2) * (.80 + .28 * v) * (.92 + .10 * Math.sin(v * 6.28 * b.f * 2 + b.ph)); a[i] = Math.max(a[i], al); } } } }
  for (let i = 0; i < B * H; i++) { d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = Math.round(Math.min(1, h[i]) * 255); d[i * 4 + 3] = Math.round(a[i] * 255); }
  const t = new DataTexture(d, B, H, RGBAFormat); t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return KRAUS = t;
}
let FLAUSCH: DataTexture | null = null;
/** Bild für die Locken feiner Wolle: vier Spalten, in jeder rund 90 dünne, gewellte Haare in lockeren Büscheln. Helligkeit fast gleich, damit keine Locke wie ein Blatt aussieht; Wurzel und Spitzen laufen einzeln aus */
function flausch(): DataTexture {
  if (FLAUSCH) return FLAUSCH; const B = 1024, H = 512, C = 4, cw = B / C, a = new Float32Array(B * H), h = new Float32Array(B * H).fill(.7), d = new Uint8Array(B * H * 4), r = zufall(19);
  for (let c = 0; c < C; c++) { const g = Array.from({ length: 6 }, (_, i) => ({ m: (i + .5) / 6 * 1.5 - .75 + (r() - .5) * .12, ziel: ((i + .5) / 6 * 2 - 1) * .55 + (r() - .5) * .22, ph: r() * 6.28, f: 1.5 + 1.6 * r(), amp: .025 + .035 * r(), hell: .62 + .20 * r(), ende: .72 + .26 * r() })), bogen = (r() - .5) * .22;
    for (let k = 0; k < 96; k++) { const b = g[k % 6], o = (r() - .5) * .34, zu = .30 + .45 * r(), start = r() * .12, ende = b.ende * (.72 + .30 * r()), hell = b.hell + (r() - .5) * .22, dick = 1.15 + 1.1 * r(), p2 = r() * 6.28, f2 = 3 + 3 * r();
      for (let y = 0; y < H; y++) { const v = (y + .5) / H; if (v < start || v > ende) continue; const z = zu * v ** 1.4, x = (c + .5 + ((b.m + o) * (1 - z) + b.ziel * z) * .44 + Math.sin(v * 6.28 * b.f + b.ph) * b.amp * v ** .6 + Math.sin(v * 6.28 * f2 + p2) * .008 + bogen * v * v * .5) * cw, w = dick * Math.min(1, (v - start) / .05) * Math.max(0, 1 - (v / ende) ** 5) ** .5;
        for (let X = Math.max(c * cw + 3, Math.floor(x - w - 1)); X <= Math.min((c + 1) * cw - 4, Math.ceil(x + w + 1)); X++) { const e = Math.abs(X + .5 - x), al = Math.max(0, Math.min(1, w - e + .5)), i = y * B + X; if (al <= 0) continue; if (al > a[i] * .7) h[i] = hell * (1 - .25 * (e / Math.max(w, .5)) ** 2) * (.86 + .22 * v); a[i] = Math.max(a[i], al); } } } }
  for (let i = 0; i < B * H; i++) { d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = Math.round(Math.min(1, h[i]) * 255); d[i * 4 + 3] = Math.round(a[i] * 255); }
  const t = new DataTexture(d, B, H, RGBAFormat); t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return FLAUSCH = t;
}
const zufall = (s: number) => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

type Netz = { geo: BufferGeometry; tris: number };
type Bilder = { normal: Texture | null; orm: Texture | null; locken: Texture | null; halb: boolean };
/** Karten für die Fellzeichnung, 256 Punkte breit. Gebraucht wird davon nur noch die Richtung der Haut unter der Wurzel einer Strähne, alles andere kommt genau von den Ecken: ort sagt, wo ein Bildpunkt am stehenden Tier liegt (dazu im vierten Wert der Anteil Unterbein), richt, wohin er zeigt (dazu 0 Rumpf, steigend den Hals hinauf, 1 Kopf) */
type Karten = { ort: DataTexture; richt: DataTexture; min: Vector3; span: Vector3; /** Schulterhöhe in m, dann in Schulterhöhen: Kopfgelenk z und y, Maulspitze y */ leib: [number, number, number, number]; /** in Schulterhöhen: Auge x, y, z und Maulspitze z */ kopf: [number, number, number, number] };
/** Wolle eines Tiers ohne eigene Angabe: etwa ein Fünftel frisch geschoren, ein Drittel halb nachgewachsen, der Rest voll */
/** Volle Wolle, mehr gibt es nicht */ export const WOLLE_MAX = .75;
export const wolleVon = (seed: number) => { const s = Math.sin(seed * 39.3468 + 4.1) * 24634.6345, r = s - Math.floor(s); return r < .2 ? 0 : r < .52 ? .4 : WOLLE_MAX; };
const ZEICHNUNG: Record<Zeichnung['art'], number> = { maske: 1, blesse: 2, vorn: 3, hinten: 4, wild: 5, kappe: 6, flecken: 7 };
/** Körperzone eines Knochens für die Zeichnung: -1 Unterbein, 1 Kopf, dazwischen der Hals von unten nach oben, 0 Rumpf */
const zoneVon = (n: string) => /^(Unterarm|Mittelhand|Zehen|Unterschenkel|Mittelfuss)/.test(n) ? -1 : /^(Kopf|Kiefer|Ohr)/.test(n) ? 1 : /^Hals\d/.test(n) ? Math.min(.7, .15 + .1 * +n[4]) : 0;
function musterKarten(N: Netz, sk: Skelett, plan: TierPlan, G: number): Karten {
  const g = N.geo, P = attr(g, 'position')!, Q = attr(g, 'normal')!, UV = attr(g, 'uv')!, K = attr(g, 'aKnochen')!, W = attr(g, 'aGewicht')!, I = g.getIndex()!, c = P.count, min = new Vector3(Infinity, Infinity, Infinity), max = new Vector3(-Infinity, -Infinity, -Infinity), v = new Vector3();
  const zone = sk.name.map(zoneVon);
  for (let i = 0; i < c; i++) { v.fromBufferAttribute(P, i); min.min(v); max.max(v); } const span = max.clone().sub(min), E = new Float32Array(c * 8);
  for (let i = 0; i < c; i++) { let bein = 0, hk = 0; for (let k = 0; k < 4; k++) { const z = zone[K.getComponent(i, k)] ?? 0, w = W.getComponent(i, k); if (z < 0) bein += w; else hk += z * w; } E.set([(P.getX(i) - min.x) / span.x, (P.getY(i) - min.y) / span.y, (P.getZ(i) - min.z) / span.z, Q.getX(i), Q.getY(i), Q.getZ(i), bein, hk], i * 8); }
  // Dreiecke ins Bild zeichnen, danach die Ränder der Inseln ein Stück nach außen ziehen
  let a = new Float32Array(G * G * 8), voll = new Uint8Array(G * G);
  for (let t = 0; t < I.count; t += 3) { const i0 = I.getX(t), i1 = I.getX(t + 1), i2 = I.getX(t + 2), x0 = UV.getX(i0) * G, y0 = UV.getY(i0) * G, x1 = UV.getX(i1) * G, y1 = UV.getY(i1) * G, x2 = UV.getX(i2) * G, y2 = UV.getY(i2) * G, fl = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (Math.abs(fl) < 1e-9) continue;
    for (let y = Math.max(0, Math.floor(Math.min(y0, y1, y2) - .5)); y <= Math.min(G - 1, Math.ceil(Math.max(y0, y1, y2))); y++) for (let x = Math.max(0, Math.floor(Math.min(x0, x1, x2) - .5)); x <= Math.min(G - 1, Math.ceil(Math.max(x0, x1, x2))); x++) { const px = x + .5, py = y + .5; let w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / fl, w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / fl, w0 = 1 - w1 - w2; const knapp = Math.min(w0, w1, w2); if (knapp < -.35 || knapp < 0 && voll[y * G + x] === 2) continue;
      w0 = Math.max(0, w0); w1 = Math.max(0, w1); w2 = Math.max(0, w2); const s = w0 + w1 + w2, q = (y * G + x) * 8; for (let e = 0; e < 8; e++) a[q + e] = (E[i0 * 8 + e] * w0 + E[i1 * 8 + e] * w1 + E[i2 * 8 + e] * w2) / s; voll[y * G + x] = knapp < 0 ? 1 : 2; } }
  for (let lauf = 0; lauf < (G > 256 ? 8 : 6); lauf++) { const b = a.slice(), bv = voll.slice(); for (let y = 0; y < G; y++) for (let x = 0; x < G; x++) { if (voll[y * G + x]) continue; let n = 0; const q = (y * G + x) * 8; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= G || Y >= G || !voll[Y * G + X]) continue; n++; for (let e = 0; e < 8; e++) b[q + e] += a[(Y * G + X) * 8 + e]; } if (n) { for (let e = 0; e < 8; e++) b[q + e] /= n; bv[y * G + x] = 1; } } a = b; voll = bv; }
  const o = new Uint8Array(G * G * 4), r = new Uint8Array(G * G * 4), b8 = (x: number) => Math.max(0, Math.min(255, Math.round(x * 255))); for (let i = 0; i < G * G; i++) { const q = i * 8, l = Math.hypot(a[q + 3], a[q + 4], a[q + 5]) || 1; o[i * 4] = b8(a[q]); o[i * 4 + 1] = b8(a[q + 1]); o[i * 4 + 2] = b8(a[q + 2]); o[i * 4 + 3] = b8(a[q + 6]); r[i * 4] = b8(a[q + 3] / l * .5 + .5); r[i * 4 + 1] = b8(a[q + 4] / l * .5 + .5); r[i * 4 + 2] = b8(a[q + 5] / l * .5 + .5); r[i * 4 + 3] = b8(a[q + 7]); }
  const bild = (d: Uint8Array) => { const t = new DataTexture(d, G, G, RGBAFormat); t.minFilter = t.magFilter = LinearFilter; t.generateMipmaps = false; t.colorSpace = NoColorSpace; t.needsUpdate = true; return t; }, kopf = sk.rest[Math.max(0, sk.name.indexOf('Kopf'))], H = plan.masse.schulter;
  const au = plan.kopf?.auge ?? [.05 * H, kopf.y + .035 * H, kopf.z + .13 * H], ma = plan.kopf?.maul ?? [0, kopf.y - .01 * H, kopf.z + .26 * H];
  return { ort: bild(o), richt: bild(r), min, span, leib: [H, kopf.z / H, kopf.y / H, ma[1] / H], kopf: [Math.abs(au[0]) / H, au[1] / H, au[2] / H, ma[2] / H] };
}
const DIR = weltdatei('models/tiere/'), EINS = new Vector2(1, -1), HALB = new Vector2(.7, -.7); // Normalbilder in OpenGL-Richtung, die Bilder liegen aber mit der ersten Zeile oben
const halbName = (f: string, halb: boolean) => halb ? f.replace(/\.webp$/, '.h.webp') : f;

/** Alle Tiere einer Art, die zusammen gezeichnet werden: eine Textur mit einer Zeile je Tier, ein Zeichenaufruf je Netz */
function rudel(A: { plan: TierPlan; sk: Skelett; netze: Map<string, Netz>; bilder: Bilder; karten?: Karten | null }, cap: number, farben: DataArrayTexture, band: string) {
  const n = A.sk.name.length, F = A.plan.fell, daten = new Float32Array(n * 3 * cap * 4), knochen = new DataTexture(daten, n * 3, cap, RGBAFormat, FloatType); knochen.minFilter = knochen.magFilter = NearestFilter; knochen.generateMipmaps = false; knochen.needsUpdate = true;
  const group = new Group(), u: U = { uKnochen: { value: knochen }, uFell: { value: [F?.laenge ?? 0, F?.schwer ?? .22, A.netze.has('fell_w') ? 1 : 0, A.netze.has('zotten') ? 1 : 0] }, uFarbe: { value: farben }, uHaar: { value: haar() }, uHaarW: { value: [F?.dichte ?? 8, F?.wolle ?? .5, F?.kraus ?? 0, 0] }, uBand: { value: new Color(band) }, uLocken: { value: A.bilder.locken }, uZottel: { value: F?.fein ? F.kraus ? krause() : flausch() : zottel() } }; if (A.karten) Object.assign(u, { uOrt: { value: A.karten.ort }, uRicht: { value: A.karten.richt }, uOrtMin: { value: A.karten.min }, uOrtSpan: { value: A.karten.span }, uLeib: { value: A.karten.leib }, uKopf: { value: A.karten.kopf } });
  const mats = new Map<string, [Material, Material]>(), teile = new Map<string, { mesh: Mesh; geo: InstancedBufferGeometry; a: InstancedBufferAttribute; f: InstancedBufferAttribute; m: InstancedBufferAttribute | null; tris: number; n: number }>(); let sicht = 6; const vCam = new Vector3(), vMe = new Vector3();
  // Nur beim einzelnen Tier: Eine Sichtabfrage meldet, ob vom Körper wirklich etwas im Bild gelandet ist. Fehlt der Grafikkarte Speicher oder scheitert ein Programm, zeichnet sie nämlich ohne Meldung gar nichts
  let gesehen = cap > 1, frage: WebGLQuery | null = null, laeuft = false;
  const fragen = (gl: WebGL2RenderingContext) => {
    if (frage && gl.getQueryParameter(frage, gl.QUERY_RESULT_AVAILABLE)) { gesehen = !!gl.getQueryParameter(frage, gl.QUERY_RESULT); gl.deleteQuery(frage); frage = null; }
    if (gesehen || frage || gl.getQuery(gl.ANY_SAMPLES_PASSED, gl.CURRENT_QUERY)) return;
    frage = gl.createQuery(); if (!frage) { gesehen = !gl.isContextLost(); return; } gl.beginQuery(gl.ANY_SAMPLES_PASSED, frage); laeuft = true;
  };
  const mat = (art: 'leib' | 'schale' | 'locken' | 'zotten' | 'bunt') => { let p = mats.get(art); if (p) return p; const B = A.bilder, key = art + (F?.fein ? 'f' : ''), defines: Record<string, string> = art === 'schale' ? { SCHALE: '' } : art === 'locken' ? { LOCKEN: '' } : art === 'zotten' ? { LOCKEN: '', ZOTTEN: '' } : art === 'bunt' ? { BUNT: '' } : A.netze.has('fell_w') ? { HAUT: '' } : {}, haut = art === 'leib'; if (A.karten && art !== 'bunt') defines.MUSTER = ''; if (F?.fein && art !== 'bunt') defines.FEIN = ''; if (F && art !== 'bunt') defines.FELL = '';
    const m = new MeshStandardMaterial({ roughness: art === 'bunt' ? .85 : haut && B.orm ? 1 : A.plan.rauh ?? .95, metalness: 0, normalMap: haut || art === 'schale' ? B.normal : null, normalScale: haut ? EINS : HALB, roughnessMap: haut ? B.orm : null, aoMap: haut || art === 'schale' ? B.orm : null, side: art === 'locken' || art === 'zotten' || art === 'bunt' ? DoubleSide : FrontSide }); m.defines = { ...m.defines, ...defines }; if (art === 'schale') m.aoMapIntensity = .5; if (art === 'schale' || art === 'locken' || art === 'zotten') m.alphaToCoverage = true;
    const d = new MeshDepthMaterial({ depthPacking: RGBADepthPacking, side: art === 'leib' ? FrontSide : DoubleSide }); d.defines = { ...defines }; p = [umbau(m, u, key, false), umbau(d, u, key, true)]; mats.set(art, p); return p; };
  function teil(name: string, netz: string, art: 'leib' | 'schale' | 'locken' | 'zotten' | 'bunt', platz: number) { let t = teile.get(name); if (t) return t; const N = A.netze.get(netz); if (!N) return null;
    const g = new InstancedBufferGeometry(); g.setIndex(N.geo.getIndex()); for (const k in N.geo.attributes) g.setAttribute(k, N.geo.attributes[k]); const a = new InstancedBufferAttribute(new Float32Array(platz * 4), 4), f = new InstancedBufferAttribute(new Float32Array(platz), 1); a.setUsage(DynamicDrawUsage); f.setUsage(DynamicDrawUsage); g.setAttribute('aTier', a); g.setAttribute('aFade', f); g.instanceCount = 0; const mu = A.karten && art !== 'bunt' ? new InstancedBufferAttribute(new Float32Array(platz * 4), 4) : null; if (mu) { mu.setUsage(DynamicDrawUsage); g.setAttribute('aMuster', mu); }
    const [m, d] = mat(art), mesh = new Mesh(g, m); mesh.customDepthMaterial = d; mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.castShadow = art !== 'schale'; mesh.name = 'tier-' + A.plan.art + '-' + name; if (art === 'schale') mesh.renderOrder = 1; group.add(mesh);
    mesh.onBeforeRender = (r, _s, cam: Camera) => { sicht = vCam.setFromMatrixPosition(cam.matrixWorld).distanceTo(vMe.setFromMatrixPosition(group.matrixWorld)); if (!gesehen && art === 'leib') fragen(r.getContext() as WebGL2RenderingContext); };
    if (cap === 1 && art === 'leib') mesh.onAfterRender = r => { if (!laeuft) return; const gl = r.getContext() as WebGL2RenderingContext; gl.endQuery(gl.ANY_SAMPLES_PASSED); laeuft = false; };
    teile.set(name, t = { mesh, geo: g, a, f, m: mu, tris: N.tris, n: 0 }); return t; }
  let mus: readonly number[] | undefined; const dazu = (t: ReturnType<typeof teil>, zeile: number, farbe: number, h: number, fell: number, fade: number) => { if (!t) return; const i = t.n++; if (i >= t.a.count) return; t.a.setXYZW(i, zeile, farbe, h, fell); t.f.setX(i, fade); t.m?.setXYZW(i, mus?.[0] ?? 0, mus?.[1] ?? 0, mus?.[2] ?? 0, mus?.[3] ?? .5); };
  return {
    group, u, get sicht() { return sicht; }, get gesehen() { return gesehen; },
    leer() { for (const t of teile.values()) t.n = 0; },
    /** Ein Tier eintragen. m: Lage in der Welt als [cos, sin, x, y, z, Größe]. muster: [Art der Zeichnung oder 0, Lage der zweiten Farbe im Stapel und im Nachkomma die Länge der Wolle, eigene Verteilung 0 bis 1, Spielart der Zeichnung] */
    dazu(zeile: number, L: Leib, m: readonly number[], farbe: number, stufe: Stufe, weit: number, zub: readonly string[], fade: number, muster?: readonly number[]) {
      mus = muster; const [c, s, x, y, z, g] = m, o = L.out, at = zeile * n * 12, S = TIERSTUFEN[stufe], eng1 = cap > 1 ? .62 : 1; // in der Herde gelten kürzere Entfernungen, sonst werden es zu viele Dreiecke
      for (let k = 0; k < n * 12; k += 12) { for (let j = 0; j < 4; j++) { const a = o[k + j] * g, b = o[k + 4 + j] * g, d = o[k + 8 + j] * g, w = j === 3 ? 1 : 0; daten[at + k + j] = a * c + d * s + w * x; daten[at + k + 4 + j] = b + w * y; daten[at + k + 8 + j] = -a * s + d * c + w * z; } }
      const lod = weit < S.nah * eng1 ? 'nah' : weit < S.mittel || stufe === 1 && cap === 1 ? 'mittel' : 'fern', schalen = F && weit < S.fell * eng1 ? (stufe === 3 ? F.schichten?.[1] ?? S.schichten : F.schichten?.[0] ?? S.schichten) : 0, voll = A.netze.has('zotten') && stufe > 1 && weit < S.locken && (mus?.[1] ?? 0) % 1 > (F?.fein ? .2 : .6), eng = F?.fein ? weit > S.fell * eng1 * .6 ? Math.min(schalen, 4) : schalen : voll && schalen ? stufe === 3 ? 8 : 5 : weit > S.fell * eng1 * .6 ? Math.min(schalen, Math.max(6, Math.round(schalen * .55))) : schalen;
      dazu(teil('leib-' + lod, lod, 'leib', cap), zeile, farbe, F ? schalen ? .06 : A.netze.has('fell_w') ? .92 : .72 : 0, schalen ? 1 : 0, fade);
      if (schalen && A.netze.has('fell_w')) { const w = teil('schale', 'fell_w', 'schale', Math.min(cap, 8) * 30), k = teil('schale-k', 'fell_k', 'schale', Math.min(cap, 8) * 8), kurz = Math.max(2, Math.round(F?.fein ? eng * .45 : (voll ? schalen : eng) / 4)); for (let i = 1; i <= eng; i++) dazu(w, zeile, farbe, i / (eng + .5), 1, fade); for (let i = 1; i <= kurz; i++) dazu(k, zeile, farbe, i / (kurz + .4), 1, fade); }
      else if (schalen) { const t = teil('schale', cap === 1 ? 'fellnah' : 'fell', 'schale', Math.min(cap, 8) * 30); for (let i = 1; i <= eng; i++) dazu(t, zeile, farbe, i / (eng + .5), 1, fade); }
      if (weit < S.locken) dazu(teil('locken', 'locken', 'locken', cap), zeile, farbe, 0, 0, fade);
      if (voll) { const viele = stufe === 3 && schalen > 0; dazu(teil(viele ? 'zotten' : 'zotten-h', viele ? 'zotten' : 'zotten_h', 'zotten', cap), zeile, farbe, 0, 0, fade); } // die Locken decken das Vlies, darum genügen darunter weniger Schalen
      for (const k of zub) if (weit < 60) dazu(teil('zub-' + k, 'zub_' + k, 'bunt', cap), zeile, 0, 0, 0, fade);
      for (const [k, t] of teile) t.mesh.castShadow = !k.startsWith('schale') && k !== 'locken' && !k.startsWith('zotten') && S.schatten > 0; // Haarkarten würden dunkle Flecken auf das eigene Fell werfen
    },
    fertig() { let tris = 0, rufe = 0; for (const t of teile.values()) { const k = Math.min(t.n, t.a.count); t.geo.instanceCount = k; t.mesh.visible = k > 0; if (!k) continue; t.a.needsUpdate = true; t.f.needsUpdate = true; if (t.m) t.m.needsUpdate = true; tris += k * t.tris; rufe++; } knochen.needsUpdate = true; return { tris, rufe }; },
    kugel(r: number, h: number) { for (const t of teile.values()) { t.geo.boundingSphere = new Sphere(new Vector3(0, h, 0), r); t.mesh.frustumCulled = true; } },
    dispose() { for (const t of teile.values()) t.geo.dispose(); for (const [a, b] of mats.values()) { a.dispose(); b.dispose(); } knochen.dispose(); group.removeFromParent(); },
  };
}

// ---------- Laden ----------
const attr = (g: BufferGeometry, k: string) => g.getAttribute(k) as BufferAttribute | InterleavedBufferAttribute | undefined;
/** Netz auf unsere Namen und die gemeinsame Knochenliste bringen */
function netz(m: SkinnedMesh, nummer: Map<string, number>, bunt: boolean, karte: boolean): Netz {
  const g = m.geometry, si = attr(g, 'skinIndex'), sw = attr(g, 'skinWeight'), col = attr(g, 'color'), pos = attr(g, 'position')!, c = pos.count, idx = new Uint8Array(c * 4), wt = new Uint8Array(c * 4), fell = new Uint8Array(c * 4), zo = new Uint8Array(c * 3), out = new BufferGeometry();
  for (let i = 0; i < c; i++) { let sum = 0; for (let k = 0; k < 4; k++) { idx[i * 4 + k] = si ? nummer.get(m.skeleton.bones[si.getComponent(i, k)].name) ?? 0 : 0; const w = Math.round((sw ? sw.getComponent(i, k) : k ? 0 : 1) * 255); wt[i * 4 + k] = w; sum += w; } wt[i * 4] += 255 - sum; if (si) { let bein = 0, hk = 0, schwanz = 0; for (let k = 0; k < 4; k++) { const name = m.skeleton.bones[si.getComponent(i, k)].name, z = zoneVon(name), w = wt[i * 4 + k]; if (z < 0) bein += w; else hk += z * w; if (/^Schwanz/.test(name)) schwanz += w; } zo[i * 3] = Math.min(255, Math.round(bein)); zo[i * 3 + 1] = Math.min(255, Math.round(hk)); zo[i * 3 + 2] = Math.min(255, Math.round(schwanz)); } for (let k = 0; k < 4; k++) fell[i * 4 + k] = Math.round((col ? k < col.itemSize ? col.getComponent(i, k) : 1 : k ? .5 : 0) * 255); }
  out.setAttribute('position', pos as BufferAttribute); out.setAttribute('normal', attr(g, 'normal') as BufferAttribute); const uv = attr(g, 'uv'); if (uv) out.setAttribute('uv', uv as BufferAttribute); else out.setAttribute('uv', new BufferAttribute(new Float32Array(c * 2), 2)); if (karte) { out.setAttribute('aOrt', (attr(g, 'uv1') ?? uv) as BufferAttribute); out.setAttribute('aRuh', new BufferAttribute(wurzeln(pos, uv), 3)); }
  out.setAttribute('aZone', new BufferAttribute(zo, 3, true)); out.setAttribute('aKnochen', new BufferAttribute(idx, 4)); out.setAttribute('aGewicht', new BufferAttribute(wt, 4, true)); out.setAttribute('aFell', new BufferAttribute(bunt ? new Uint8Array(c * 4) : fell, 4, true)); if (bunt) out.setAttribute('aBunt', new BufferAttribute(fell, 4, true)); out.setIndex(g.getIndex()); return { geo: out, tris: (g.getIndex()?.count ?? c) / 3 };
}
/** Für jede Ecke einer Strähne die Mitte ihrer Wurzel. Eine Strähne ist ein Band aus Paaren von Ecken, das erste Paar (v nahe 0) sitzt an der Haut */
function wurzeln(pos: BufferAttribute | InterleavedBufferAttribute, uv?: BufferAttribute | InterleavedBufferAttribute): Float32Array {
  const c = pos.count, o = new Float32Array(c * 3); let x = 0, y = 0, z = 0;
  for (let i = 0; i < c; i++) { if (!uv || uv.getY(i) < .02 && (i === 0 || uv.getY(i - 1) >= .02)) { const j = Math.min(c - 1, i + 1); x = (pos.getX(i) + pos.getX(j)) / 2; y = (pos.getY(i) + pos.getY(j)) / 2; z = (pos.getZ(i) + pos.getZ(j)) / 2; } o[i * 3] = x; o[i * 3 + 1] = y; o[i * 3 + 2] = z; }
  return o;
}
/** Locken der vollen Wolle: viele schmale, spitz auslaufende Bänder über dem ganzen Vlies, je sieben Ecken und fünf Dreiecke. An Flanke, Hals und Keulen fallen sie nach unten, auf dem Rücken liegen sie wirr und fallen zu beiden Seiten, unter dem Bauch hängen sie frei.
 *  Die Reihenfolge ist zufällig, darum ist der Anfang der Liste eine gleichmäßig dünnere Fassung für die Ferne. laenge: Felllänge in m bei aFell = 1 */
export function zottenNetz(N: Netz, laenge: number, zahl: number, fein = false, kraus = false): Netz {
  const g = N.geo, P = attr(g, 'position')!, Q = attr(g, 'normal')!, U = attr(g, 'uv')!, F = attr(g, 'aFell')!, Z = attr(g, 'aZone')!, K = attr(g, 'aKnochen')!, W = attr(g, 'aGewicht')!, I = g.getIndex()!, r = zufall(41), T = I.count / 3, summe = new Float64Array(T), A = new Vector3(), B = new Vector3(), C = new Vector3();
  const v3 = (a: BufferAttribute | InterleavedBufferAttribute, i: number, o: Vector3) => o.set(a.getX(i), a.getY(i), a.getZ(i)), gew = (i: number) => { const l = F.getX(i) * laenge; return Math.max(0, Math.min(1, (l - (fein ? .022 : .018)) / .03)) * (fein ? 1 : 1 - Z.getX(i)) * (1 - Math.max(0, Math.min(1, (Z.getY(i) - .55) / .3))) * (1 - .5 * Z.getZ(i)); };
  let s = 0; for (let t = 0; t < T; t++) { const a = I.getX(t * 3), b = I.getX(t * 3 + 1), c = I.getX(t * 3 + 2); v3(P, a, A); const fl = v3(P, b, B).sub(A).cross(v3(P, c, C).sub(A)).length(); s += fl * (gew(a) + gew(b) + gew(c)); summe[t] = s; }
  const E = zahl * 7, pos = new Float32Array(E * 3), nor = new Float32Array(E * 3), uv = new Float32Array(E * 2), ort = new Float32Array(E * 2), ruh = new Float32Array(E * 3), zo = new Uint8Array(E * 3), kn = new Uint8Array(E * 4), ge = new Uint8Array(E * 4), fe = new Uint8Array(E * 4), idx = new Uint16Array(zahl * 15);
  const p = new Vector3(), n = new Vector3(), d = new Vector3(), q = new Vector3(), x = new Vector3(), quer = new Vector3(), dir = new Vector3(), sum3 = (a: BufferAttribute | InterleavedBufferAttribute, i: number[], w: number[], o: Vector3) => o.set(a.getX(i[0]) * w[0] + a.getX(i[1]) * w[1] + a.getX(i[2]) * w[2], a.getY(i[0]) * w[0] + a.getY(i[1]) * w[1] + a.getY(i[2]) * w[2], a.getZ(i[0]) * w[0] + a.getZ(i[1]) * w[1] + a.getZ(i[2]) * w[2]);
  for (let k = 0; k < zahl; k++) { const ziel = r() * s; let lo = 0, hi = T - 1; while (lo < hi) { const m = lo + hi >> 1; if (summe[m] < ziel) lo = m + 1; else hi = m; }
    const i = [I.getX(lo * 3), I.getX(lo * 3 + 1), I.getX(lo * 3 + 2)]; let a = r(), b = r(); if (a + b > 1) { a = 1 - a; b = 1 - b; } const w = [1 - a - b, a, b], nah = i[w.indexOf(Math.max(...w))];
    sum3(P, i, w, p); sum3(Q, i, w, n).normalize(); sum3(F, i, w, q); const l = Math.max(.02, q.x * laenge), fell = q.x; d.set(q.y * 2 - 1, q.z * 2 - 1, (F.getW(i[0]) * w[0] + F.getW(i[1]) * w[1] + F.getW(i[2]) * w[2]) * 2 - 1); sum3(Z, i, w, q); const hals = Math.min(1, q.y * 3), zx = q.x, zy = q.y, zz = q.z, oben = Math.max(0, Math.min(1, (n.y - .35) / .4)), bauch = Math.max(0, Math.min(1, (-n.y - .15) / .4));
    // Richtung in der Haut: Strich des Fells, dazu die Schwere, auf dem Rücken mehr Zufall
    dir.copy(d).multiplyScalar(.5); dir.y -= 1; dir.x += Math.sign(p.x || 1) * oben * .9; dir.addScaledVector(n, -dir.dot(n)); const zuf = (kraus ? .55 : .28) + .75 * oben; x.set(r() - .5, r() - .5, r() - .5).multiplyScalar(2 * zuf); dir.add(x.addScaledVector(n, -x.dot(n))); if (dir.lengthSq() < 1e-4) dir.set(0, 0, -1); dir.normalize();
    quer.crossVectors(n, dir).normalize().multiplyScalar(Math.cos(x.x)).addScaledVector(n, Math.sin((r() - .5) * .9)).normalize();
    const lang = kraus ? (.046 + .026 * r()) * Math.min(1.1, .45 + l / .07) * (1 - .15 * hals) : (fein ? .078 + .050 * r() : .100 + .085 * r()) * Math.min(1.25, .35 + l / .085) * (1 - .30 * hals) * (1 - .25 * oben) * (1 + bauch * (.15 + (r() < .12 && !fein ? .8 : 0))), breit = kraus ? (.044 + .026 * r()) * (1 - .15 * hals) * (1 - .30 * zx) : (fein ? .052 + .034 * r() : .034 + .028 * r()) * (1 - .25 * hals) * (1 - .35 * zx), krumm = (r() - .5) * (fein ? .7 : 1.1), hoch = kraus ? .60 : (fein ? .42 : .55) - .2 * hals, sp = Math.floor(r() * 4), um = r() < .5 ? -1 : 1, o = k * 7; x.copy(p).addScaledVector(n, l * .30);
    for (let z = 0; z < 4; z++) { for (let e = z < 3 ? -1 : 0; e < 2; e += 2) { const j = z < 3 ? o + z * 2 + (e > 0 ? 1 : 0) : o + 6; if (z === 3 && e > 0) break;
        pos[j * 3] = x.x + quer.x * e * breit * .5; pos[j * 3 + 1] = x.y + quer.y * e * breit * .5; pos[j * 3 + 2] = x.z + quer.z * e * breit * .5; q.copy(n).multiplyScalar(.85).addScaledVector(quer, e * .45).addScaledVector(dir, .12).normalize(); nor[j * 3] = q.x; nor[j * 3 + 1] = q.y; nor[j * 3 + 2] = q.z;
        uv[j * 2] = (sp + .5 + .48 * e * um) / 4; uv[j * 2 + 1] = .004 + .99 * z / 3; ort[j * 2] = U.getX(i[0]) * w[0] + U.getX(i[1]) * w[1] + U.getX(i[2]) * w[2]; ort[j * 2 + 1] = U.getY(i[0]) * w[0] + U.getY(i[1]) * w[1] + U.getY(i[2]) * w[2]; ruh[j * 3] = p.x; ruh[j * 3 + 1] = p.y; ruh[j * 3 + 2] = p.z; zo[j * 3] = Math.round(zx * 255); zo[j * 3 + 1] = Math.round(zy * 255); zo[j * 3 + 2] = Math.round(zz * 255);
        kn[j * 4] = K.getX(nah); kn[j * 4 + 1] = K.getY(nah); kn[j * 4 + 2] = K.getZ(nah); kn[j * 4 + 3] = K.getW(nah); ge[j * 4] = Math.round(W.getX(nah) * 255); ge[j * 4 + 1] = Math.round(W.getY(nah) * 255); ge[j * 4 + 2] = Math.round(W.getZ(nah) * 255); ge[j * 4 + 3] = Math.round(W.getW(nah) * 255); fe[j * 4] = Math.round(fell * 255); fe[j * 4 + 1] = fe[j * 4 + 2] = fe[j * 4 + 3] = 128; }
      // erst aus dem Vlies heraus, dann anliegen und an der Spitze der Schwere nach
      const heb = [hoch, .06, -.10][z] ?? 0; q.copy(dir).addScaledVector(quer, krumm * (z + .4) * .5).addScaledVector(n, heb); q.y -= .18 * z + bauch * .7; x.addScaledVector(q.normalize(), lang / 3); }
    idx.set([o, o + 1, o + 2, o + 1, o + 3, o + 2, o + 2, o + 3, o + 4, o + 3, o + 5, o + 4, o + 4, o + 5, o + 6], k * 15); }
  const geo = new BufferGeometry(), setze = (k: string, a: Float32Array | Uint8Array, n: number, norm = false) => geo.setAttribute(k, new BufferAttribute(a, n, norm)); setze('position', pos, 3); setze('normal', nor, 3); setze('uv', uv, 2); setze('aOrt', ort, 2); setze('aRuh', ruh, 3); setze('aZone', zo, 3, true); setze('aKnochen', kn, 4); setze('aGewicht', ge, 4, true); setze('aFell', fe, 4, true); geo.setIndex(new BufferAttribute(idx, 1));
  return { geo, tris: zahl * 5 };
}
/** Netz für die Schalen: nur die Flächen, auf denen wirklich Fell wächst */
function fellNetz(n: Netz): Netz { const f = attr(n.geo, 'aFell')!, i = n.geo.getIndex()!, keep: number[] = []; for (let k = 0; k < i.count; k += 3) { const a = i.getX(k), b = i.getX(k + 1), c = i.getX(k + 2); if (Math.max(f.getX(a), f.getX(b), f.getX(c)) > .025) keep.push(a, b, c); } const g = new BufferGeometry(); for (const k in n.geo.attributes) g.setAttribute(k, n.geo.attributes[k]); g.setIndex(keep); return { geo: g, tris: keep.length / 3 }; }
async function pixel(url: string): Promise<ImageData> { const r = await hole(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = await createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const x = c.getContext('2d', { willReadFrequently: true })!; x.drawImage(b, 0, 0); b.close(); return x.getImageData(0, 0, c.width, c.height); }
function stapel(bilder: ImageData[]): DataArrayTexture { const { width: w, height: h } = bilder[0], d = new Uint8Array(w * h * 4 * bilder.length); bilder.forEach((b, i) => { if (b.width === w && b.height === h) d.set(b.data, i * w * h * 4); }); const t = new DataArrayTexture(d, w, h, bilder.length); t.format = RGBAFormat; t.type = UnsignedByteType; t.colorSpace = SRGBColorSpace; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; }

const CACHE = new Map<string, Promise<TierArt>>();
/** Lädt eine Art. Wird sie mehrfach verlangt, kommt dieselbe zurück. Stufe 0 und 1 laden halb so große Bilder */
export function ladeTier(art: Art | string, tier: Stufe): Promise<TierArt> { const halb = tier < 2, k = art + (halb ? '-h' : ''); let p = CACHE.get(k); if (!p) { p = lade(art, halb, () => CACHE.delete(k)); CACHE.set(k, p); p.catch(() => CACHE.delete(k)); } return p; }
/** Nur der Bewegungsplan und die Maße, ohne Modell: schnell genug für Auswahl und Abstände */
export const ladePlan = (art: Art | string): Promise<TierPlan> => hole(DIR + art + '.json').then(r => { if (!r.ok) throw new Error('Tier fehlt: ' + art); return r.json() as Promise<TierPlan>; });

async function lade(art: string, halbWunsch: boolean, weg: () => void): Promise<TierArt> {
  const plan = await ladePlan(art), halb = halbWunsch && !!plan.halb, tl = new TextureLoader(), bild = (f: string | undefined, srgb: boolean) => f ? tl.loadAsync(DIR + halbName(f, halb)).then(t => { t.flipY = false; t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace; t.anisotropy = 8; t.needsUpdate = true; return t; }) : Promise.resolve(null);
  const [glb, normal, orm, locken] = await Promise.all([new GLTFLoader().loadAsync(DIR + plan.glb), bild(plan.texturen.normal, false), bild(plan.texturen.orm, false), bild(plan.texturen.locken, false)]);
  glb.scene.updateMatrixWorld(true); const knochen: Object3D[] = [], skins: SkinnedMesh[] = []; glb.scene.traverse(o => { if ((o as SkinnedMesh).isSkinnedMesh) skins.push(o as SkinnedMesh); }); const alle = new Set(skins.flatMap(s => s.skeleton.bones)); glb.scene.traverse(o => { if (alle.has(o as never)) knochen.push(o); }); // Eltern stehen vor ihren Kindern
  const nummer = new Map(knochen.map((b, i) => [b.name, i])), sk: Skelett = { name: knochen.map(b => b.name), parent: knochen.map(b => { let p = b.parent; while (p && !nummer.has(p.name)) p = p.parent; return p ? nummer.get(p.name)! : -1; }), rest: knochen.map(b => b.getWorldPosition(new Vector3())) };
  const netze = new Map<string, Netz>(); for (const s of skins) netze.set(s.name, netz(s, nummer, s.name.startsWith('zub_'), s.name === 'locken')); for (const k of ['nah', 'mittel', 'fern']) if (!netze.has(k)) throw new Error(`${art}: Netz ${k} fehlt`); if (plan.fell) { netze.set('fell', fellNetz(netze.get('fell') ?? netze.get('mittel')!)); netze.set('fellnah', fellNetz(netze.get('nah')!)); if (!netze.has('fell_k')) netze.delete('fell_w'); const w = netze.get('fell_w'); if (w && plan.fell.zotten) { const z = zottenNetz(w, plan.fell.laenge, plan.fell.zotten, !!plan.fell.fein, !!plan.fell.kraus), h = new BufferGeometry(); for (const k in z.geo.attributes) h.setAttribute(k, z.geo.attributes[k]); const n = Math.round(plan.fell.zotten * .45) * 5; h.setIndex(new BufferAttribute(z.geo.getIndex()!.array.slice(0, n * 3), 1)); netze.set('zotten', z); netze.set('zotten_h', { geo: h, tris: n }); } }
  const A = { plan, sk, netze, bilder: { normal, orm, locken, halb } satisfies Bilder, karten: plan.fell?.fein || plan.varianten.some(v => v.muster) ? musterKarten(netze.get('nah')!, sk, plan, 256) : null }, farben = new Map<string, Promise<ImageData>>(), farbe = (datei: string, klein = halb) => { const f = halbName(datei, klein); let p = farben.get(f); if (!p) farben.set(f, p = pixel(DIR + f)); return p; }, wolleDort = (seed: number) => { const w = wolleVon(seed); return plan.fell?.fein ? Math.max(.4, w === .4 ? .55 : w) : w; }, wurf = (seed: number) => { const s = Math.sin(seed * 78.233 + 1.7) * 43758.5453; return s - Math.floor(s); }, var1 = (id?: string) => plan.varianten.find(v => v.id === id) ?? plan.varianten[0];
  const grau = () => stapel([new ImageData(new Uint8ClampedArray([128, 118, 105, 255]), 1, 1)]), einzeln = new Map<string, DataArrayTexture>();

  function neu(o: TierOpts & { tier?: Stufe } = {}): Tier {
    let stufe: Stufe = o.tier ?? (halbWunsch ? 1 : 3), v = var1(o.variante), extra = o.zubehoer ?? [], tot = false, bilder: DataArrayTexture = grau(), eigen = true; const root = new Group(), L = leib(plan.gang, sk, { seed: o.seed, groesse: o.groesse }), R = rudel(A, 1, bilder, o.band ?? '#a3222b'), fwd = new Vector3(), lage = [1, 0, 0, 0, 0, L.groesse]; let bilanz = { tris: 0, rufe: 0 }; root.name = 'tier-' + art; root.userData.stats = () => bilanz; root.add(R.group); L.boden = o.boden ?? null;
    const eigenart = wurf(o.seed ?? 1), wolle = Math.max(0, Math.min(WOLLE_MAX, o.wolle ?? wolleDort(o.seed ?? 1))) * .98, farbeHolen = () => { const w = v; Promise.all(w.muster ? [farbe(w.farbe), farbe(w.muster.zweit)] : [farbe(w.farbe)]).then(b => { if (tot || w !== v) return; let t = einzeln.get(w.id); if (!t) einzeln.set(w.id, t = stapel(b)); if (eigen) bilder.dispose(); bilder = t; eigen = false; R.u.uFarbe.value = t; }).catch(() => { /* bleibt grau */ }); }; farbeHolen();
    const zeig = () => { R.leer(); if (T.sichtbar > 0) R.dazu(0, L, lage, 0, stufe, R.sicht, [...new Set([...(v.zubehoer ?? []), ...extra])], T.sichtbar, v.muster && !eigen ? [ZEICHNUNG[v.muster.art], 1 + wolle, eigenart, v.muster.form ?? .5] : [0, wolle, eigenart, 0]); bilanz = R.fertig(); R.kugel(Math.max(plan.masse.hoehe, plan.masse.laenge) * L.groesse * .75, plan.masse.hoehe * .5 * L.groesse); };
    const T: Tier = { root, plan, sichtbar: 1, get gesehen() { return R.gesehen; }, get senken() { return L.senken; }, set senken(x) { L.senken = x; }, get blick() { return L.blick; }, set blick(x) { L.blick = x; }, get boden() { return L.boden; }, set boden(f) { L.boden = f; }, get zustand() { return L.zustand; },
      update(dt, tempo, zustand) { fwd.set(0, 0, 1).applyQuaternion(root.quaternion); L.x = root.position.x; L.y = root.position.y; L.z = root.position.z; L.yaw = Math.atan2(fwd.x, fwd.z); L.update(dt, tempo, zustand); zeig(); },
      anker(name, ziel) { const a = plan.anker[name] ?? Object.values(plan.anker)[0], i = Math.max(0, sk.name.indexOf(a.knochen)); return L.punkt(i, fwd.set(...a.versatz).add(sk.rest[i]), ziel).multiplyScalar(L.groesse).applyQuaternion(root.quaternion).add(root.position); },
      knochen(name, ziel) { const i = Math.max(0, sk.name.indexOf(name)); return L.punkt(i, sk.rest[i], ziel).multiplyScalar(L.groesse).applyQuaternion(root.quaternion).add(root.position); },
      set(p) { if (p.tier !== undefined) stufe = p.tier; if (p.zubehoer) extra = p.zubehoer; if (p.band) (R.u.uBand.value as Color).set(p.band); if (p.variante && p.variante !== v.id) { v = var1(p.variante); farbeHolen(); } },
      dispose() { tot = true; if (eigen) bilder.dispose(); R.dispose(); root.removeFromParent(); } };
    return T;
  }
  function herde(cap: number, start: Stufe): Herde {
    let stufe = start, tot = false, bereit = false; const vs = plan.varianten, dateien = [...new Set(vs.flatMap(v => v.muster ? [v.farbe, v.muster.zweit] : [v.farbe]))], H = grau(), R = rudel(A, cap, H, '#b3392f'), tiere: HerdenTier[] = [], lage = [1, 0, 0, 0, 0, 1], m = [0, 0, 0, 0]; let st = { tris: 0, rufe: 0 }, zahl = 0;
    Promise.all(dateien.map(f => farbe(f, halb || !!plan.fell?.fein && !!plan.halb))).then(b => { if (tot) return; const t = stapel(b); R.u.uFarbe.value = t; H.dispose(); bereit = true; }).catch(() => { bereit = true; });
    return { group: R.group, tiere,
      neu(o) { if (tiere.length >= cap) return null; let i = vs.findIndex(v => v.id === o.variante); if (i < 0) { let sum = 0; for (const v of vs) sum += v.haeufig ?? 1; const s = Math.sin(o.seed * 12.9898) * 43758.5453; let r = (s - Math.floor(s)) * sum; i = 0; while (i < vs.length - 1 && (r -= vs[i].haeufig ?? 1) > 0) i++; } const t: HerdenTier = { leib: leib(plan.gang, sk, { seed: o.seed, groesse: o.groesse }), an: true, farbe: i, fade: 0, zubehoer: [...(vs[i].zubehoer ?? []), ...(o.zubehoer ?? [])], zeichnung: wurf(o.seed), wolle: o.wolle ?? wolleDort(o.seed) }; tiere.push(t); return t; },
      zeichnen(k) { R.leer(); zahl = 0; if (bereit) tiere.forEach((t, i) => { if (!t.an || t.fade <= 0) return; const L = t.leib; lage[0] = Math.cos(L.yaw); lage[1] = Math.sin(L.yaw); lage[2] = L.x; lage[3] = L.y; lage[4] = L.z; lage[5] = L.groesse; const v = vs[t.farbe] ?? vs[0]; R.dazu(i, L, lage, dateien.indexOf(v.farbe), stufe, Math.hypot(L.x - k.x, L.y + 1 - k.y, L.z - k.z), t.zubehoer, t.fade, (m[0] = v.muster ? ZEICHNUNG[v.muster.art] : 0, m[1] = (v.muster ? dateien.indexOf(v.muster.zweit) : 0) + Math.max(0, Math.min(WOLLE_MAX, t.wolle ?? WOLLE_MAX)) * .98, m[2] = t.zeichnung ?? .5, m[3] = v.muster?.form ?? .5, m)); zahl++; }); st = R.fertig(); },
      set(o) { stufe = o.tier; }, stats: () => ({ tiere: zahl, dreiecke: st.tris, aufrufe: st.rufe }), dispose() { tot = true; (R.u.uFarbe.value as Texture).dispose(); R.dispose(); } };
  }
  return { art, plan, skelett: sk, neu, herde, dispose() { weg(); for (const n of netze.values()) n.geo.dispose(); for (const t of einzeln.values()) t.dispose(); A.karten?.ort.dispose(); A.karten?.richt.dispose(); normal?.dispose(); orm?.dispose(); locken?.dispose(); } };
}

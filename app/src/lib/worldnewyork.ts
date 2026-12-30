// New York: was an Times Square und auf der High Line von Hand gesetzt ist. Tafeln und Bildschirme an Fassaden und Wahrzeichen (scripts/blender/mark_newyork.py), Pflanzen in den Beeten des Viadukts.
// Reine Rechnung ohne three, läuft im Faden. Maße in Metern ab der Platzmitte: x nach Osten, y nach Norden. Bilder und Namen sind erfunden
import type { Frame } from './worldgeo';
import { REKLAME } from './worldreklame.ts';
import { REKLAMEFELDER } from './worldreklamefelder.ts';
import { ART } from './flora.ts';
import linie from './worldnewyork.json' with { type: 'json' };

export const TIMES_SQUARE: readonly [number, number] = [40.7580, -73.9857];
/** Belag der High Line über dem Meer, wie DECK in mark_newyork.py */ export const DECK = 12.2;
/** halbe Breite des Dielenwegs und Abstand der Brüstung von der Achse, wie WEG und H - .5 */ const WEG = 2.15, INNEN = 5.1;
/** Birken in Hochbeeten aus Cortenstahl, Meter entlang der Strecke, wie BEET */ const HAIN: readonly (readonly [number, number])[] = [[96, 205], [930, 1010], [1090, 1180]];
/** Daran erkennt der Faden die Pflanzen auf dem Viadukt: das graue Luftbild darunter zählt für sie nicht */ export const TROCKEN = .051;
type Kasten = readonly [x0: number, z0: number, x1: number, z1: number];
export const nyNahe = (F: Frame) => Math.hypot((F.lat0 - TIMES_SQUARE[0]) * F.kz, (F.lon0 - TIMES_SQUARE[1]) * F.kx) < 9000;

/** Eine Wand voller Schilder: Punkt an der Fassade, Kompassrichtung der Schauseite, Versatz längs, unten, oben, Breite, Felder von unten nach oben (die Reihe beginnt von vorn, bis es oben nicht mehr passt) */
type Wand = [x: number, y: number, k: number, laengs: number, unten: number, oben: number, breit: number, felder: number[]];
const W: Wand[] = [
  // Schilderturm am Nordende des Platzes, darunter die roten Stufen
  [73.6, 151.8, 209, 0, 5.6, 73, 12.6, [4, 22, 7, 2, 12, 0, 24, 9, 3, 6, 5]],
  // One Times Square: Stapel an der schmalen Nordseite, große Wände an den Flanken
  [-60.7, -176, 30, 0, 6.4, 104, 10.8, [3, 25, 6, 0, 10, 4, 23, 11, 1, 9, 2, 7, 24, 5, 12]],
  [-61.2, -189.8, 104, 0, 7, 62, 15, [5, 24, 0, 12, 3, 9]], [-69.8, -185.5, 299, 0, 7, 62, 15, [2, 22, 4, 6, 1, 10]],
  // Westseite: Hotel mit seinen drei Vorsprüngen, dahinter die großen Theaterhäuser
  [12.5, 67.7, 106, 0, 5.2, 33, 13.2, [24, 1, 6, 4]], [2.5, 33.6, 106, 0, 5.2, 33, 7.6, [23, 5, 9, 2, 12, 0]], [-.5, 23.3, 106, -.5, 5.2, 33, 12, [25, 3, 11, 0]],
  [-21.2, -33.7, 119, -15.5, 5, 24.5, 14.6, [4, 9]], [-21.2, -33.7, 119, 0, 5, 24.5, 14.6, [25, 2, 6]], [-21.2, -33.7, 119, 15.5, 5, 24.5, 14.6, [5, 12]],
  [-53.5, -92.6, 119, -12, 5, 30, 12, [22, 3, 7, 0]], [-53.5, -92.6, 119, 12, 5, 30, 12, [24, 5, 10, 4]],
  // Ostseite
  [43.7, 19.9, 298, -20.4, 5, 19.8, 13, [0, 24]], [43.7, 19.9, 298, -6.8, 5, 19.8, 13, [23, 3]], [43.7, 19.9, 298, 6.8, 5, 19.8, 13, [5, 25]], [43.7, 19.9, 298, 20.4, 5, 19.8, 13, [22, 4]],
  [-14.4, -126.3, 286, -23, 5, 24.5, 14.6, [1, 12]], [-14.4, -126.3, 286, -7.7, 5, 24.5, 14.6, [24, 4, 9]], [-14.4, -126.3, 286, 7.7, 5, 24.5, 14.6, [2, 6]], [-14.4, -126.3, 286, 23, 5, 24.5, 14.6, [22, 0, 10]],
];
/** x, y, Kompassrichtung, Mitte über dem Boden, Breite, Höhe, Feld */
export type Tafel = [x: number, y: number, k: number, z: number, b: number, h: number, feld: number];
export const TAFELN: Tafel[] = W.flatMap(([x, y, k, l, unten, oben, b, felder]) => {
  const aus: Tafel[] = [], a = k * Math.PI / 180; let z = unten;
  for (let i = 0; i < 40; i++) { const f = felder[i % felder.length], h = b * REKLAMEFELDER[f][4] / REKLAMEFELDER[f][3]; if (z + h > oben) break; aus.push([x + Math.cos(a) * l, y - Math.sin(a) * l, k, z + h / 2, b, h, f]); z += h + .22; }
  return aus; });

/** Die festen Tafeln, deren Mitte in dieser Kachel liegt, in der Form von worldreklame.ts */
export function nyTafeln(F: Frame, K: Kasten, boden: (x: number, z: number) => number): number[] {
  const aus: number[] = []; if (!nyNahe(F)) return aus; const X = (TIMES_SQUARE[1] - F.lon0) * F.kx, Z = (F.lat0 - TIMES_SQUARE[0]) * F.kz;
  for (const [x, y, k, z, b, h, feld] of TAFELN) { const wx = X + x, wz = Z - y * F.kz / 110950 /* Maße der Fassaden mit 110950 m je Breitengrad, wie in mark_newyork.py */; if (wx < K[0] || wx >= K[2] || wz < K[1] || wz >= K[3]) continue; const a = k * Math.PI / 180, nx = Math.sin(a), nz = -Math.cos(a), y0 = boden(wx + nx * 2, wz + nz * 2); aus.push(wx + nx * .3, y0 + z, wz + nz * .3, nx, nz, b, h, .4, feld, y0); }
  return aus;
}
/** Gewürfelte Tafeln weichen den festen: weg ist, was sich in der Ansicht einer festen Tafel überschneidet und höchstens 4 m vor oder hinter ihr hängt */
export function nyFrei(reklame: Float32Array, fest: readonly number[]): Float32Array {
  if (!fest.length) return reklame; const aus: number[] = [];
  for (let i = 0; i + REKLAME <= reklame.length; i += REKLAME) { let weg = false;
    for (let j = 0; j < fest.length && !weg; j += REKLAME) { const dx = reklame[i] - fest[j], dz = reklame[i + 2] - fest[j + 2], nx = fest[j + 3], nz = fest[j + 4], q = reklame[i + 3] * nx + reklame[i + 4] * nz, breit = Math.abs(q) * reklame[i + 5] / 2 + (1 - Math.abs(q)) * .4;
      weg = Math.abs(dx * nx + dz * nz) < 4 && Math.abs(dx * nz - dz * nx) < fest[j + 5] / 2 + breit && Math.abs(reklame[i + 1] - fest[j + 1]) < (fest[j + 6] + reklame[i + 6]) / 2; }
    if (!weg) for (let k = 0; k < REKLAME; k++) aus.push(reklame[i + k]); }
  return Float32Array.from(aus);
}

const GRAS = ['grasbusch', 'grasbusch', 'trockengras', 'grasbusch', 'blume', 'farn', 'blume', 'busch'];
/** Pflanzen in den Beeten der High Line in dieser Kachel, je acht Zahlen wie spots in world.worker.ts: x, y, z, Art, Größe, Drehung, Ton, Trockenheit */
export function nyPflanzen(F: Frame, K: Kasten, tier: number): number[] {
  const aus: number[] = []; if (!nyNahe(F)) return aus; const A = linie.achse, P = A.map(([lo, la]) => [(lo - F.lon0) * F.kx, (F.lat0 - la) * F.kz]);
  if (!P.some(([x, z]) => x > K[0] - 12 && x < K[2] + 12 && z > K[1] - 12 && z < K[3] + 12)) return aus;
  const wurf = (i: number, k: number) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); }, schritt = [/* NY2: 0,43 Mio Dreiecke im Hain */ 1.4, .55, .45, .4][tier] ?? .45;
  for (let s = linie.ab + 1, n = 0; s < linie.ab + (A.length - 1) * linie.schritt - 1; s += schritt) for (const seite of [-1, 1]) { n++;
    const t = (s - linie.ab) / linie.schritt, i = Math.min(A.length - 2, Math.floor(t)), f = t - i, ux = P[i + 1][0] - P[i][0], uz = P[i + 1][1] - P[i][1], l = Math.hypot(ux, uz) || 1, rx = -uz / l, rz = ux / l, q = A[i][2] + (A[i + 1][2] - A[i][2]) * f;
    const innen = q + seite * (WEG + .35), aussen = seite * (INNEN - .3), hain = HAIN.some(([a, b]) => s > a && s < b), setz = (art: string, v: number, g: number, y: number, ton: number) => { const o = innen + (aussen - innen) * v, x = P[i][0] + ux * f + rx * o, z = P[i][1] + uz * f + rz * o; if (x < K[0] || x >= K[2] || z < K[1] || z >= K[3]) return; aus.push(x, y, z, ART[art], g, wurf(n, 9) * 6.283, ton, TROCKEN); };
    if ((aussen - innen) * seite < .3) continue; const y = DECK + (hain ? .3 : .05);
    // Ein Beet wechselt alle paar Meter seine Leitstaude, wie im Vorbild: Gräserwogen, dazwischen Blütenstauden, niedrige Büsche
    const leit = GRAS[Math.floor(wurf(Math.floor(s / 7), seite + 2) * GRAS.length)], art = wurf(n, 1) < .62 ? leit === 'busch' ? 'grasbusch' : leit : GRAS[Math.floor(wurf(n, 2) * 7)];
    setz(art, Math.sqrt(wurf(n, 3)) * .96 + .02, art === 'blume' ? .9 + wurf(n, 4) * .5 : .75 + wurf(n, 4) * .55, y, wurf(n, 5) * 1.2 - .6);
    if (leit === 'busch' && wurf(n, 6) < .16) setz('busch', .55 + wurf(n, 7) * .4, .32 + wurf(n, 8) * .22, y, wurf(n, 5) - .5);
    if (wurf(n, 6) > 1 - schritt * (hain ? tier ? .2 : .13 : .022)) setz('birke', .35 + wurf(n, 7) * .5, hain ? .26 + wurf(n, 8) * .16 : .2 + wurf(n, 8) * .1, y - .05, wurf(n, 5) * .8 - .3);
  }
  return aus;
}
/** Auf dem Times Square steht kein Baum: Pflanzen (acht Zahlen je Stück) zwischen der 44. und der 47. Straße fallen weg */
export function nyOhneBaum(F: Frame, spots: number[]) {
  if (!nyNahe(F)) return; const X = (-73.98535 - F.lon0) * F.kx, Z = (F.lat0 - 40.75865) * F.kz; let n = 0;
  for (let i = 0; i < spots.length; i += 8) if (Math.hypot(spots[i] - X, spots[i + 2] - Z) > 150) { for (let k = 0; k < 8; k++) spots[n + k] = spots[i + k]; n += 8; }
  spots.length = n;
}

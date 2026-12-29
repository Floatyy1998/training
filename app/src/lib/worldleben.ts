// Wo in der 3D-Welt Menschen gehen und Boote fahren können. Läuft im Worker, einmal je naher Kachel, und braucht weder three.js noch Browser.
// Ein Streifen ist ein Band aus Querbalken: jeder Balken hat einen linken und einen rechten Endpunkt mit Höhe, dazwischen ist Platz für einen Menschen samt Schultern.
// Wer sich nur zwischen den Balken bewegt, steht nie in einem Haus, im Wasser oder in einem Baum und immer auf dem Boden.

import { BOOTE, bootsfeld, LIEGT } from './worldlebenboote.ts';
import type { Schutz } from './strassenmoebelschutz.ts';

/** Arten von Streifen */
export const GASSE = 0, PROMENADE = 1, GEHWEG = 2, PARKWEG = 3, PFAD = 4, PLATZ = 5;
/** Zahlen je Balken: x, y, z links, x, y, z rechts */
export const BALKEN = 6;
/** Zahlen je Streifen: erster Balken, Anzahl, Art, Merkmale (1 links Wasser, 2 rechts Wasser, 4 Fahrbahn einer schmalen Gasse, 8 Rand der Kachel am Anfang, 16 am Ende) */
export const STREIFEN = 4;
/** Zahlen je Verbindung: Streifen, Ende (0 Anfang, 1 Ende), Zielstreifen, Balken im Zielstreifen */
export const VERBINDUNG = 4;
/** Zahlen je Fleck: Streifen, Balken (mit Bruchteil), wie viele Menschen hier üblich sind, ehe die Gegend mitredet */
export const FLECK = 3;
/** Zahlen je Wasserlinie: erster Punkt, Anzahl, Art (Nummer in WASSER), Belebtheit in Hundertsteln */
export const WASSERLINIE = 4;
export const WASSER = ['kanal', 'fluss', 'see', 'meer', 'hafen', 'teich'] as const;
export type Lebensnetz = { balken: Float32Array; /** je Balken: 1 dort oder bis zum nächsten Balken liegt Fahrbahn, hier geht man, aber niemand steht; 2 schmale Gasse, in der man am Rand aneinander vorbeigeht; 4 breite Fußgängerstraße: Der Streifen der Strecke ist nur frei, solange ein Fahrer in der Nähe ist */ bahn: Uint8Array; /** Nischen neben schmalen Gassen, wo jemand stehen darf: x, y, z, Blickrichtung, Art wie bei den festen Plätzen */ nischen: Float32Array; streifen: Int32Array; /** je vier Zahlen: Streifen, Ende (0 oder 1, dazu 2, wenn zwei aneinander vorbeipassen), Streifen und Balken drüben */ verbindungen: Int32Array; flecken: Float32Array; /** je Punkt x, z, Höhe der Wasserfläche, halbe Breite */ wasser: Float32Array; wasserlinien: Int32Array; /** festgemachte Boote, die worldlife.ts zeichnet: je LIEGT Zahlen, siehe worldlebenboote.ts */ boote: Float32Array };

/** Das Nötige aus den Mittellinien von worldroads.ts (dort type Line) */
export type Linie = { w: { cls: string; sub: string; service: string; unpaved: boolean; paved: boolean; town?: boolean; bridge: boolean; area: boolean; pts: ArrayLike<number>; holes: number[] }; s: { half: number; kind: number; walk: number; rail: number }; car: boolean; foot: boolean; skip: boolean; near: boolean; v: { x: number; z: number; d: number; h: number; l: number; r: number; wl?: number; wr?: number }[]; weg?: [number, number][]; aufKies?: boolean; /** Ladenstraße unter einem Dach: belebt, aber kein Gedränge (Merkmal 32 am Streifen) */ halle?: boolean };
export type Vorgabe = { /** Denkmäler und Schutzgebiete, siehe strassenmoebelschutz.ts */ schutz?: Schutz;
  linien: Linie[]; /** Plätze und Fußgängerzonen als Flächen */ flaechen: Linie['w'][];
  /** Kachel: x0, z0, x1, z1 */ rand: [number, number, number, number];
  /** Umrisse, in die niemand hinein darf: Häuser, Wahrzeichen; x, z hintereinander */ haeuser: ArrayLike<number>[];
  /** Stämme, Pfosten und Ähnliches: x, z, Radius hintereinander */ staemme: ArrayLike<number>;
  nass(x: number, z: number): boolean; /** 0 frei, 1 Weg oder Platz, 2 Gehweg, 3 Fahrbahn, 4 Kreuzung */ belegt(x: number, z: number): number;
  /** Höhe, auf der man hier steht */ hoch(x: number, z: number): number; /** Abstand zur Strecke in Metern, höchstens r, sonst null */ strecke(x: number, z: number, r: number): number | null;
  /** Wie dicht hier gebaut ist, 0 bis 1 */ stadt(x: number, z: number): number;
  /** Mittellinien des Wassers: x, z hintereinander, Art, Höhe der Fläche */ wasser?: { pts: ArrayLike<number>; art: typeof WASSER[number] }[]; spiegel?(x: number, z: number): number; /** Festgemachte Boote aus worldlebenboote.ts */ boote?: Float32Array;
  /** Höfe von Wahrzeichen aus worldlebenhof.ts, x, z hintereinander: Dort sind besonders viele Menschen */ hoefe?: number[][];
  /** So weit neben der Mitte der Strecke hat niemand etwas verloren: halbe Wegbreite und Abstand dazu */ band?: number;
};

/** So viel bleibt neben dem Streifen der Strecke frei: Dort steht und geht niemand */
export const ABSTAND = .8;
/** Gassen unter dieser Breite sind ausgenommen: Daneben ist kein Platz, also geht man am Rand vorbei wie in Wirklichkeit */
export const SCHMAL = 6;
/** Halbe Schulterbreite und ein wenig Luft zur Wand */
const LUFT = .36, SCHRITT = 2.6;
/** Bis zu diesem Abstand von der Strecke gibt es Streifen */
export const UMKREIS = 145;
/** Menschen je 100 m Weg, je Art */
const JE100 = [8.5, 7, 4, 2, .45, 6];

/** Hängt ein Feld an ein anderes. Nie push(...feld): Bei Zehntausenden Zahlen reicht im Worker der Stapel nicht (Amsterdam 1200: 37.314 Zahlen, 28.12.) */
export function anhaengen<T>(ziel: T[], feld: ArrayLike<T>): void { for (let i = 0; i < feld.length; i++) ziel.push(feld[i]); }

/** Raster über Umrisse und Stämme. Die Rückgabe sagt, ob an einer Stelle im Umkreis nichts steht */
export function hindernisse(ringe: ArrayLike<number>[], staemme: ArrayLike<number> = [], zelle = 8): (x: number, z: number, abstand: number) => boolean {
  const kante = new Map<number, number[]>(), ring = new Map<number, number[]>(), stamm = new Map<number, number[]>(), K: number[] = [], PAD = 1, k = (a: number, b: number) => (a + 40000) * 80001 + b + 40000;
  const in_ = (m: Map<number, number[]>, x0: number, z0: number, x1: number, z1: number, i: number) => { for (let a = Math.floor((x0 - PAD) / zelle); a <= Math.floor((x1 + PAD) / zelle); a++) for (let b = Math.floor((z0 - PAD) / zelle); b <= Math.floor((z1 + PAD) / zelle); b++) { const q = k(a, b), l = m.get(q); if (l) l.push(i); else m.set(q, [i]); } };
  ringe.forEach((r, i) => { const n = r.length >> 1; if (n < 3) return; let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (let a = 0, j = n - 1; a < n; j = a++) { const ax = r[j * 2], az = r[j * 2 + 1], bx = r[a * 2], bz = r[a * 2 + 1]; x0 = Math.min(x0, bx); x1 = Math.max(x1, bx); z0 = Math.min(z0, bz); z1 = Math.max(z1, bz); if (ax === bx && az === bz) continue; in_(kante, Math.min(ax, bx), Math.min(az, bz), Math.max(ax, bx), Math.max(az, bz), K.length); K.push(ax, az, bx, bz); } in_(ring, x0, z0, x1, z1, i); });
  for (let i = 0; i + 2 < staemme.length; i += 3) in_(stamm, staemme[i], staemme[i + 1], staemme[i], staemme[i + 1], i);
  return (x, z, abstand) => { const q = k(Math.floor(x / zelle), Math.floor(z / zelle)), s = stamm.get(q); if (s) for (const i of s) if (Math.hypot(staemme[i] - x, staemme[i + 1] - z) < staemme[i + 2] + abstand) return false;
    const l = kante.get(q); if (l) for (const o of l) { const ax = K[o], az = K[o + 1], ex = K[o + 2] - ax, ez = K[o + 3] - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))), dx = ax + ex * t - x, dz = az + ez * t - z; if (dx * dx + dz * dz < abstand * abstand) return false; }
    const g = ring.get(q); if (g) for (const i of g) { const r = ringe[i], n = r.length >> 1; let drin = false; for (let a = 0, j = n - 1; a < n; j = a++) { const zi = r[a * 2 + 1], zj = r[j * 2 + 1]; if (zi > z !== zj > z && x < (r[j * 2] - r[a * 2]) * (z - zi) / (zj - zi) + r[a * 2]) drin = !drin; } if (drin) return false; }
    return true; };
}
/** Breite des Pflasters zwischen Fahrbahn und Hauswand, wo die Karte keinen Gehweg kennt (Hanoi, Neapel). x, z: Mitte der Straße, nx, nz: Richtung zur Seite, h: halbe Fahrbahn. 0, wenn es schmaler als 1,1 m ist */
export function vorfeld(x: number, z: number, nx: number, nz: number, h: number, belegt: (x: number, z: number) => number, steht: (x: number, z: number, abstand: number) => boolean): number { const ab = h + .3; let q = ab; while (q < h + 6) { const a = x + nx * q, b = z + nz * q, k = belegt(a, b); if (k !== 1 && k !== 2 || !steht(a, b, .02)) break; q += .3; } return q - ab < 1.1 ? 0 : q - ab; }
const drinnen = (p: ArrayLike<number>, holes: number[], x: number, z: number) => { let c = false; const n = p.length >> 1, g = [0, ...holes, n]; for (let q = 0; q + 1 < g.length; q++) for (let i = g[q], j = g[q + 1] - 1; i < g[q + 1]; j = i++) { const zi = p[i * 2 + 1], zj = p[j * 2 + 1]; if (zi > z !== zj > z && x < (p[j * 2] - p[i * 2]) * (z - zi) / (zj - zi) + p[i * 2]) c = !c; } return c; };
const zufall = (x: number, z: number) => { const s = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return s - Math.floor(s); };

/** Balken beim Bauen: Mitte, Richtung nach rechts, Spielraum von a bis b (links negativ) */
type Bau = { x: number; z: number; nx: number; nz: number; a: number; b: number; quer: boolean; /** 1 schmale Gasse, durch die die Strecke führt, 2 breite Fußgängerstraße, durch die sie führt */ s?: number };

export function lebensnetz(I: Vorgabe): Lebensnetz {
  /** Steht zwischen dieser Stelle und dem nächsten Punkt der Strecke kein Haus? Die Richtung dorthin folgt aus dem Abstand ringsum */
  const mauern = hindernisse(I.haeuser), zuSehen = (x: number, z: number, d: number) => { if (d < 3) return true; const e = .6, w = (a: number, b: number) => I.strecke(x + a, z + b, 47) ?? 47, gx = w(e, 0) - w(-e, 0), gz = w(0, e) - w(0, -e), l = Math.hypot(gx, gz); if (l < .2) return d < 8; for (let t = 1.2; t < d - 1; t += 1.2) if (!mauern(x - gx / l * t, z - gz / l * t, 0)) return false; return true; };
  const [x0, z0, x1, z1] = I.rand, steht = hindernisse(I.haeuser, I.staemme), balken: number[] = [], streifen: number[] = [], verbindungen: number[] = [], flecken: number[] = [], wasser: number[] = [], wasserlinien: number[] = [];
  const nass = (x: number, z: number, r: number) => I.nass(x, z) || I.nass(x + r, z) || I.nass(x - r, z) || I.nass(x, z + r) || I.nass(x, z - r);
  const inKachel = (x: number, z: number) => x >= x0 && x <= x1 && z >= z0 && z <= z1, amRand = (x: number, z: number) => Math.min(x - x0, x1 - x, z - z0, z1 - z) < 3.2;
  /** Ist hier Platz für einen Menschen? Fahrbahnen sind ein eigener Fall */
  const bahn: number[] = [], band = I.band ?? 0, abseits = (x: number, z: number, luft: number) => { if (!band) return true; const d = I.strecke(x, z, band + 1); return d === null || d >= band + luft; };
  const platz = (x: number, z: number, schmal = false) => steht(x, z, schmal ? LUFT - .05 : LUFT) && !nass(x, z, .45) && (schmal || abseits(x, z, .06)), eng = (x: number, z: number, schmal = false) => steht(x, z, LUFT - .06) && !nass(x, z, .3) && (schmal || abseits(x, z, .02));
  /** Von Wand zu Wand (oder bis ans Wasser), höchstens bis SCHMAL gemessen */
  const weite = (x: number, z: number, nx: number, nz: number) => { let w = 0; for (const s of [-1, 1]) for (let q = s < 0 ? 0 : .25; q <= SCHMAL && w < SCHMAL && mauern(x + nx * s * q, z + nz * s * q, 0) /* Bäume und Masten machen keinen Weg eng */ && !I.nass(x + nx * s * q, z + nz * s * q); q += .25) w += .25; return w; };

  /** Macht aus Balken fertige Streifen: Höhen dazu, Lücken trennen, an Knicken im Boden Balken einschieben */
  function setze(bau: (Bau | null)[], art: number, merkmal: number, dichte: number) {
    let lauf: Bau[] = [];
    const schluss = () => {
      // Wo ein Fußweg auf der Straße endet, hört er am Bordstein auf
      while (lauf.length && lauf[0].quer) lauf.shift(); while (lauf.length && lauf[lauf.length - 1].quer) lauf.pop();
      const B = lauf; lauf = []; if (B.length < 2) return; let len = 0; for (let i = 1; i < B.length; i++) len += Math.hypot(B[i].x - B[i - 1].x, B[i].z - B[i - 1].z); if (len < 3) return;
      const P: number[][] = [], punkt = (b: Bau) => { const xl = b.x + b.nx * b.a, zl = b.z + b.nz * b.a, xr = b.x + b.nx * b.b, zr = b.z + b.nz * b.b; return [xl, I.hoch(xl, zl), zl, xr, I.hoch(xr, zr), zr, b.s ?? 0]; }, mitte = (a: number[], b: number[]) => { const q = a.map((v, i) => (v + b[i]) / 2); const yl = I.hoch(q[0], q[2]), yr = I.hoch(q[3], q[5]); const fehler = Math.max(Math.abs(yl - q[1]), Math.abs(yr - q[4])); q[1] = yl; q[4] = yr; return [q, fehler] as const; };
      const stuecke: number[][][] = []; let stueck: number[][] = [];
      B.forEach((b, i) => { const p = punkt(b), v = P[P.length - 1]; P.push(p); if (!i) { stueck.push(p); return; }
        const fein = (a: number[], c: number[], tiefe: number) => { const [m, f] = mitte(a, c); if (f > .018 && tiefe < 4 && Math.hypot(a[0] - c[0], a[2] - c[2]) > .3) { fein(a, m, tiefe + 1); stueck.push(m); fein(m, c, tiefe + 1); } };
        // Zu steil zum Gehen: eine Mauer oder ein Absturz
        const l = Math.hypot((p[0] + p[3] - v[0] - v[3]) / 2, (p[2] + p[5] - v[2] - v[5]) / 2), dy = Math.abs(p[1] + p[4] - v[1] - v[4]) / 2; if (dy > Math.max(.3, l * .85) || Math.abs(p[1] - p[4]) > .1 + .3 * (b.b - b.a)) { if (stueck.length > 1) stuecke.push(stueck); stueck = [p]; return; }
        fein(v, p, 0); stueck.push(p); });
      if (stueck.length > 1) stuecke.push(stueck);
      // Erst mit den eingeschobenen Balken zeigt sich eine Mauerkante mitten im Weg: höher als ein Bordstein steigt niemand
      const teile: number[][][] = []; for (const q of stuecke) { let von = 0; for (let i = 1; i < q.length; i++) { const a = q[i - 1], b = q[i], l = Math.min(Math.hypot(b[0] - a[0], b[2] - a[2]), Math.hypot(b[3] - a[3], b[5] - a[5])), h = Math.max(Math.abs(b[1] - a[1]), Math.abs(b[4] - a[4])); if (h > Math.max(.19, l * .85)) { if (i - von > 1) teile.push(q.slice(von, i)); von = i; } } if (q.length - von > 1) teile.push(von ? q.slice(von) : q); }
      // Der Boden muss auch zwischen den Balken und in ihrer Mitte dort liegen, wo der Streifen ihn annimmt: an einem Geländer oder einer Stufe längs im Weg ist er zu Ende
      const liegt = (a: number[], b: number[], t: number, qs: number[]) => qs.every(q => { const g = (k: number) => (a[k] * (1 - q) + a[k + 3] * q) * (1 - t) + (b[k] * (1 - q) + b[k + 3] * q) * t; return Math.abs(I.hoch(g(0), g(2)) - g(1)) < (art === PFAD ? .1 : .06); });
      const eben: number[][][] = []; for (const q of teile) { let l: number[][] = []; const zu = () => { if (l.length > 1) eben.push(l); l = []; }; q.forEach((b, i) => { if (!liegt(b, b, 0, [.25, .5, .75])) { zu(); return; } if (l.length && Math.hypot(b[0] - q[i - 1][0], b[2] - q[i - 1][2]) > .2 && [.25, .5, .75].some(t => !liegt(q[i - 1], b, t, [0, .25, .5, .75, 1]))) zu(); l.push(b); }); zu(); }
      for (const q of eben) { const nr = streifen.length / STREIFEN, von = balken.length / BALKEN, e = q[q.length - 1], m = q[q.length >> 1], weit = 2.6; let M = merkmal; const l = Math.hypot(m[3] - m[0], m[5] - m[2]) || 1;
        if (I.nass(m[0] - (m[3] - m[0]) / l * weit, m[2] - (m[5] - m[2]) / l * weit)) M |= 1; if (I.nass(m[3] + (m[3] - m[0]) / l * weit, m[5] + (m[5] - m[2]) / l * weit)) M |= 2;
        if (amRand((q[0][0] + q[0][3]) / 2, (q[0][2] + q[0][5]) / 2)) M |= 8; if (amRand((e[0] + e[3]) / 2, (e[2] + e[5]) / 2)) M |= 16;
        const A = art === GASSE && M & 3 && !(M & 4) ? PROMENADE : art; streifen.push(von, q.length, A, M); for (const b of q) balken.push(b[0], b[1], b[2], b[3], b[4], b[5]); const mx = (m[0] + m[3]) / 2, mz = (m[2] + m[5]) / 2, voll = I.hoefe?.some(h => drinnen(h, [], mx, mz)) ? (art === PLATZ ? 18 : 4) / Math.max(1, dichte) : q.some(b => b[6] === 2) ? 2.4 : 1; /* durch die Fußgängerstraße selbst gehen viele */
        for (let i = 0; i < q.length; i++) { const a = q[i], b = q[Math.min(i + 1, q.length - 1)], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[2] - a[2]) / .8)); let da = 0; for (let t = 0; t <= n && !da; t++) for (const s of [0, .25, .5, .75, 1]) { const g = (k: number) => (a[k] * (1 - s) + a[k + 3] * s) * (1 - t / n) + (b[k] * (1 - s) + b[k + 3] * s) * t / n; if (I.belegt(g(0), g(2)) >= 3) { da = 1; break; } } bahn.push(da | (a[6] === 1 || b[6] === 1 ? 2 : 0) | (a[6] === 2 || b[6] === 2 ? 4 : 0)); }
        // Flecken: alle acht Meter einer. Was die Figur von der Strecke aus sieht, zählt am meisten, Gassen hinter den Häusern fast nichts
        let seit = 3; for (let i = 1; i < q.length; i++) { const a = q[i - 1], b = q[i], s = Math.hypot((b[0] + b[3] - a[0] - a[3]) / 2, (b[2] + b[5] - a[2] - a[5]) / 2); seit += s; while (seit >= 8) { seit -= 8; const t = s ? 1 - seit / s : 1, x = (a[0] + a[3] + (b[0] + b[3] - a[0] - a[3]) * t) / 2, z = (a[2] + a[5] + (b[2] + b[5] - a[2] - a[5]) * t) / 2, d = I.strecke(x, z, 45), nah = d === null ? 0 : d < 16 ? 1 : 1 - (d - 16) / 29 * .7, sicht = d === null ? .015 : zuSehen(x, z, d) ? nah * (A === PFAD ? d < 4 ? 4 /* der Weg selbst: alle paar Minuten kommt jemand */ : 1 : d < Math.max(4, band + 2) ? 5 : band ? 2.2 : 1.6 /* wo der Weg selbst frei bleibt, ist in den Seitengassen und auf den Plätzen in Sichtweite mehr los */) : .05; flecken.push(nr, i - 1 + Math.max(0, Math.min(1, t)), 8 * JE100[A] / 100 * dichte * sicht * voll); } } }
    };
    for (const b of bau) { const v = lauf[lauf.length - 1]; if (!b) { schluss(); continue; }
      if (v && !v.s !== !b.s && band && [0, .25, .5, .75, 1].some(q => !abseits(v.x + v.nx * (v.a + (v.b - v.a) * q), v.z + v.nz * (v.a + (v.b - v.a) * q), 0) || !abseits(b.x + b.nx * (b.a + (b.b - b.a) * q), b.z + b.nz * (b.a + (b.b - b.a) * q), 0))) { /* die Gasse wird weit: hier hört der Streifen auf, hinaus führt eine Verbindung */ schluss(); lauf.push(b); continue; }
      if (v) { // Auch zwischen zwei Balken muss es frei sein. Ragt eine Hausecke hinein, rücken beide Enden auf dieser Seite nach innen
        const ok = (q: number) => { const oa = v.a + (v.b - v.a) * q, ob = b.a + (b.b - b.a) * q, ax = v.x + v.nx * oa, az = v.z + v.nz * oa, ex = b.x + b.nx * ob - ax, ez = b.z + b.nz * ob - az, n = Math.max(2, Math.ceil(Math.hypot(ex, ez) / .28)); for (let i = 1; i < n; i++) if (!eng(ax + ex * i / n, az + ez * i / n, !!v.s && !!b.s)) return false; return true; }; let frei = true;
        for (const e of [0, 1] as const) for (let go = 0; frei && !ok(e); go++) { const ruck = v.s && b.s ? .06 : .15; if (go > (ruck < .1 ? 60 : 24) || v.b - v.a < .3 || b.b - b.a < .3) { frei = false; break; } if (e) { v.b -= ruck; b.b -= ruck; } else { v.a += ruck; b.a += ruck; } }
        if (!frei || ![.2, .4, .6, .8].every(ok)) schluss(); }
      lauf.push(b); }
    schluss();
  }

  /** Straßen, deren Gehweg nur am Pflaster zu erkennen ist */ const feld = new Set<Linie>();
  /** Balken entlang einer Linie. von und bis: Spielraum an einem Punkt der Linie, links negativ */
  function entlang(L: Linie, von: (h: number, l: number, r: number, w: number) => [number, number], art: number, merkmal: number, dichte: number, fahrbahn: 'nie' | 'quer' | 'ja', /** wo der Streifen der Strecke den Weg teilt: linkes (-1) oder rechtes Stück (1). 2: der ganze Weg, wenn daneben Platz zum Ausweichen ist */ nur = 0) {
    const V = L.v, bau: (Bau | null)[] = []; let quer = 0, sicher = -1, fern = -1; /* bis zu diesem Meter ist die Strecke sicher nah oder sicher fern */
    const nah = (x: number, z: number, d: number) => { if (d <= sicher) return true; if (d < fern) return false; const q = I.strecke(x, z, UMKREIS); if (q === null) { fern = d + 8; return false; } sicher = d + UMKREIS - q; return true; };
    for (let i = 0; i < V.length - 1; i++) { const a = V[i], b = V[i + 1], l = b.d - a.d; if (l < .05) continue; const n = Math.max(1, Math.ceil(l / SCHRITT));
      for (let j = i ? 1 : 0; j <= n; j++) { const t = j / n, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t; if (!inKachel(x, z) || !nah(x, z, a.d + l * t) || L.weg?.some(w => a.d + l * t > w[0] && a.d + l * t < w[1])) { bau.push(null); quer = 0; continue; }
        let tx = (b.x - a.x) / l, tz = (b.z - a.z) / l; if (j === n && V[i + 2]) { const c = V[i + 2], m = c.d - b.d || 1; tx += (c.x - b.x) / m; tz += (c.z - b.z) / m; } const tl = Math.hypot(tx, tz) || 1, nx = -tz / tl, nz = tx / tl, g = (p: number, q: number) => p + (q - p) * t, vf = feld.has(L), H = g(a.h, b.h), [o0, o1] = von(H, vf ? vorfeld(x, z, -nx, -nz, H, I.belegt, mauern) : g(a.l, b.l), vf ? vorfeld(x, z, nx, nz, H, I.belegt, mauern) : g(a.r, b.r), 0), wl = g(a.wl ?? 0, b.wl ?? 0), wr = g(a.wr ?? 0, b.wr ?? 0), p0 = o0 - (o0 < 0 && o1 > 0 ? wl : 0), p1 = o1 + (o0 < 0 && o1 > 0 ? wr : 0);
        if (p1 - p0 < .1) { bau.push(null); continue; } // das längste freie Stück quer zum Weg
        const schmal = band > 0 && I.strecke(x, z, band + Math.max(Math.abs(p0), Math.abs(p1))) !== null && (art === PFAD || art === PARKWEG ? p1 - p0 + 2 * LUFT < SCHMAL : weite(x, z, nx, nz) < SCHMAL - .4 || /* nur die Mündung einer Seitengasse: davor und dahinter ist es eng */ [-1, 1].every(s => [2, 3.5].some(k => { const X = x + nz * s * k, Z = z - nx * s * k; return steht(X, Z, 0) && weite(X, Z, nx, nz) < SCHMAL - .4; }))); if (schmal && nur === 1) { bau.push(null); quer = 0; continue; } const ganz = nur === 2 && !schmal && I.strecke(x, z, band + Math.max(Math.abs(p0), Math.abs(p1))) !== null;
        const m = Math.max(1, Math.ceil((p1 - p0) / (schmal ? .1 : .3))); let best = 0, ba = 0, bb = 0, s = -1, aufBahn = 0, hv = NaN; const teile: [number, number][] = []; const stufe = art === PFAD ? .16 : .06; /* am Bordstein und an der Kaimauer ist der Streifen zu Ende */ for (let q = 0; q <= m + 1; q++) { const o = p0 + (p1 - p0) * q / m, xx = x + nx * o, zz = z + nz * o; let ok = q <= m && (ganz ? steht(xx, zz, LUFT) && !nass(xx, zz, .45) : platz(xx, zz, schmal)); if (ok && fahrbahn !== 'ja' && I.belegt(xx, zz) >= 3) { if (fahrbahn === 'nie') ok = false; else aufBahn++; } const h = ok ? I.hoch(xx, zz) : NaN; if (s >= 0 && (!ok || Math.abs(h - hv) > stufe)) { if (q - 1 > s) teile.push([s, q - 1]); if (q - s > best) { best = q - s; ba = s; bb = q - 1; } s = -1; } hv = h; if (ok && s < 0) s = q; }
        if (ganz && best) { const o = [ba, bb].map(q => p0 + (p1 - p0) * q / m); if (!o.some(q => abseits(x + nx * q, z + nz * q, .15))) best = 0; }
        if (nur && nur < 2 && !schmal && teile.length) { if (teile.length < 2 && nur > 0) best = 0; else [ba, bb] = teile[nur < 0 ? 0 : teile.length - 1]; }
        if (!best || (bb - ba) * (p1 - p0) / m < .25) { bau.push(null); quer = 0; continue; }
        const q = aufBahn > m / 2; quer = q ? quer + l / n : 0; if (quer > 17) { bau.push(null); continue; } bau.push({ x, z, nx, nz, a: p0 + (p1 - p0) * ba / m, b: p0 + (p1 - p0) * bb / m, quer: q, s: schmal ? 1 : ganz ? 2 : 0 }); } }
    setze(bau, art, merkmal | (L.halle ? 32 : 0), dichte);
  }

  /** Liegt die Strecke auf diesem Weg, gehen die Menschen links und rechts neben ihrem Streifen, wo Platz ist */
  const beide = (L: Linie, von: Parameters<typeof entlang>[1], art: number, merkmal: number, dichte: number, fahrbahn: 'nie' | 'quer' | 'ja') => { const auf = band > 0 && L.v.some((v, i) => { const n = L.v[i + 1] ?? v, k = Math.max(1, Math.ceil(Math.hypot(n.x - v.x, n.z - v.z) / 4)); for (let t = 0; t < k; t++) if (I.strecke(v.x + (n.x - v.x) * t / k, v.z + (n.z - v.z) * t / k, band + v.h) !== null) return true; return false; }); if (auf && art === GASSE && !L.car) entlang(L, von, art, merkmal, dichte, fahrbahn, 2); else if (auf) for (const s of [-1, 1]) entlang(L, von, art, merkmal, dichte, fahrbahn, s); else entlang(L, von, art, merkmal, dichte, fahrbahn); };
  for (const L of I.linien) { if (L.skip || L.s.rail || L.w.area || L.v.length < 2 || L.w.cls === 'motorway' || L.w.cls === 'trunk') continue; const m = L.v[L.v.length >> 1], stadt = I.stadt(m.x, m.z), ort = !!L.w.town || stadt > .25;
    if (L.car) {
      let hat = L.v.some(v => v.l > 1 || v.r > 1); if (!hat && ort) { let n = 0; for (let i = 1; i < L.v.length && n < 2; i++) { const a = L.v[i - 1], b = L.v[i], l = Math.hypot(b.x - a.x, b.z - a.z); if (l < 1) continue; for (let t = Math.min(6, l / 2); t < l && n < 2; t += 12) { const x = a.x + (b.x - a.x) * t / l, z = a.z + (b.z - a.z) * t / l, nx = -(b.z - a.z) / l, nz = (b.x - a.x) / l; if (inKachel(x, z) && (vorfeld(x, z, nx, nz, a.h, I.belegt, mauern) > 1.3 || vorfeld(x, z, -nx, -nz, a.h, I.belegt, mauern) > 1.3)) n++; } } if (n > 1) { feld.add(L); hat = true; } }
      if (hat) { beide(L, (h, l) => [-h - l + LUFT, -h - .32], GEHWEG, 0, ort ? .5 + .7 * stadt : .15, 'nie'); beide(L, (h, _l, r) => [h + .32, h + r - LUFT], GEHWEG, 0, ort ? .5 + .7 * stadt : .15, 'nie'); }
      // Schmale Gassen ohne Gehweg gehören den Fußgängern
      else if (ort && /^(minor|service|track|busway)$/.test(L.w.cls) && L.v.every(v => v.h < 3.4)) beide(L, h => [-h + LUFT, h - LUFT], GASSE, 4, .35 + .65 * stadt, 'ja');
      continue; }
    if (/^(cycleway|bridleway|corridor)$/.test(L.w.sub)) continue;
    const art = ort && !L.w.unpaved && (L.s.kind === 0 || L.w.sub === 'pedestrian' || stadt > .5) ? GASSE : ort || L.w.paved ? PARKWEG : PFAD; beide(L, h => [-h + LUFT * .8, h - LUFT * .8], art, 0, art === GASSE ? .35 + .65 * Math.max(stadt, L.w.sub === 'pedestrian' ? .8 : 0) : 1, 'quer'); }

  // Nischen: Wo eine Hauswand neben einer schmalen Gasse einen halben Meter und mehr zurückspringt, steht jemand, ohne im Weg zu sein
  const nischen: number[] = []; if (band) for (const L of I.linien) { if (L.skip || L.s.rail || L.w.area || L.v.length < 2 || L.car && L.v.some(v => v.h >= 3.4 || v.l > 1 || v.r > 1)) continue; const M: { x: number; z: number; nx: number; nz: number; e: [number, number] }[] = [];
    for (let i = 1; i < L.v.length; i++) { const a = L.v[i - 1], b = L.v[i], l = Math.hypot(b.x - a.x, b.z - a.z); if (l < .3) continue; const nx = -(b.z - a.z) / l, nz = (b.x - a.x) / l; for (let t = 0; t < l; t += .5) { const x = a.x + (b.x - a.x) * t / l, z = a.z + (b.z - a.z) * t / l; if (!inKachel(x, z) || I.strecke(x, z, 2) === null || !steht(x, z, 0)) continue; const tief = (s: number) => { let q = .2; while (q < 6 && steht(x + nx * s * q, z + nz * s * q, 0) && !I.nass(x + nx * s * q, z + nz * s * q)) q += .1; return q - .1; }; M.push({ x, z, nx, nz, e: [tief(-1), tief(1)] }); } }
    for (const s of [0, 1]) { let lauf = 0, letzte = -99; for (let k = 0; k <= M.length; k++) { const um = k < M.length ? M.slice(Math.max(0, k - 10), k + 11).map(q => q.e[s]).sort((a, b) => a - b) : [0], wand = um[Math.floor(um.length * .35)], q = M[k], t = q ? q.e[s] - wand : 0; if (t > .5 && t < 3 && wand < 4) { lauf++; continue; } if (lauf >= 2 && lauf <= 12) { const j = k - 1 - (lauf >> 1), g = M[j], v = s ? 1 : -1, o = g.e[s] - LUFT - .04, x = g.x + g.nx * v * o, z = g.z + g.nz * v * o; if ((j - letzte) > 7 && zufall(x, z) < .6 && steht(x, z, LUFT) && !nass(x, z, .45) && (abseits(x, z, .1) || I.strecke(x, z, 1.85) === null && M.slice(Math.max(0, j - 6), j + 7).some(p => weite(p.x, p.z, p.nx, p.nz) < SCHMAL - 1) /* im Streifen der Strecke nur, wo es wirklich eng ist */) && I.belegt(x, z) < 3 && Math.abs(I.hoch(x, z) - I.hoch(g.x, g.z)) < .4) { letzte = j; nischen.push(x, I.hoch(x, z), z, Math.atan2(-g.nx * v, -g.nz * v) + (zufall(z, x) - .5) * .9, 0); } } lauf = 0; } } }
  // Plätze: ein loses Netz aus Punkten, an denen man sich neu entscheidet
  let knoten = 0; for (const w of [...(I.hoefe ?? []).map(pts => ({ pts, holes: [] as number[], voll: 1, eng: true })), ...I.flaechen.map(q => ({ pts: q.pts, holes: q.holes, voll: 1, eng: false }))]) { const p = w.pts, n0 = (w.holes[0] ?? p.length / 2); let a0 = Infinity, b0 = Infinity, a1 = -Infinity, b1 = -Infinity; for (let i = 0; i < n0; i++) { a0 = Math.min(a0, p[i * 2]); a1 = Math.max(a1, p[i * 2]); b0 = Math.min(b0, p[i * 2 + 1]); b1 = Math.max(b1, p[i * 2 + 1]); } a0 = Math.max(a0, x0); a1 = Math.min(a1, x1); b0 = Math.max(b0, z0); b1 = Math.min(b1, z1); if (a1 - a0 < 6 || b1 - b0 < 6) continue;
    const W = w.eng ? 5 : 7, H = w.eng ? .9 : 1.25, ok = (x: number, z: number) => drinnen(p, w.holes, x, z) && platz(x, z) && I.belegt(x, z) < 3, weit = (x: number, z: number) => ok(x, z) && [0, 1, 2, 3, 4, 5].every(k => ok(x + Math.cos(k * 1.047) * H, z + Math.sin(k * 1.047) * H)), at = new Map<string, [number, number]>();
    for (let a = Math.floor(a0 / W); a <= Math.ceil(a1 / W) && knoten < 500; a++) for (let b = Math.floor(b0 / W); b <= Math.ceil(b1 / W) && knoten < 500; b++) for (let go = 0; go < 3; go++) { const x = (a + .5 + (zufall(a + go, b) - .5) * .7) * W, z = (b + .5 + (zufall(b, a + go * 7) - .5) * .7) * W; if (!inKachel(x, z) || I.strecke(x, z, 110) === null || !weit(x, z)) continue; at.set(a + ',' + b, [x, z]); knoten++; break; }
    for (const [k, [x, z]] of at) { const [a, b] = k.split(',').map(Number); for (const [u, v] of [[1, 0], [0, 1], ...((a + b) & 1 ? [[1, 1]] : [[1, -1]])]) { const q = at.get((a + u) + ',' + (b + v)); if (!q) continue; const l = Math.hypot(q[0] - x, q[1] - z), n = Math.ceil(l / 1.4), nx = -(q[1] - z) / l, nz = (q[0] - x) / l; let frei = true; for (let i = 1; i < n && frei; i++) for (const o of [-H, 0, H]) if (!ok(x + (q[0] - x) * i / n + nx * o, z + (q[1] - z) * i / n + nz * o)) { frei = false; break; } if (!frei) continue;
        setze([0, .5, 1].map(t => ({ x: x + (q[0] - x) * t, z: z + (q[1] - z) * t, nx, nz, a: -H, b: H, quer: false })), PLATZ, 0, w.voll); } } }

  // Höfe der Wahrzeichen: vor Ständen, Toren und Geländern steht man und schaut, dazwischen reden kleine Gruppen
  for (const h of I.hoefe ?? []) { let a0 = Infinity, b0 = Infinity, a1 = -Infinity, b1 = -Infinity; for (let i = 0; i < h.length; i += 2) { a0 = Math.min(a0, h[i]); a1 = Math.max(a1, h[i]); b0 = Math.min(b0, h[i + 1]); b1 = Math.max(b1, h[i + 1]); } a0 = Math.max(a0, x0); a1 = Math.min(a1, x1); b0 = Math.max(b0, z0); b1 = Math.min(b1, z1); const T = 1.1, wahl: { x: number; z: number; g: number; yaw: number; gruppe: boolean }[] = [];
    const gut = (x: number, z: number) => drinnen(h, [], x, z) && steht(x, z, LUFT) && abseits(x, z, .35) && !nass(x, z, .5) && I.belegt(x, z) < 3;
    for (let a = Math.floor(a0 / T); a <= a1 / T; a++) for (let b = Math.floor(b0 / T); b <= b1 / T; b++) { const u = zufall(a * 3 + 1, b), x = (a + u) * T, z = (b + zufall(b * 3 + 1, a)) * T; if (!inKachel(x, z)) continue; const d = I.strecke(x, z, 40); if (d === null || !gut(x, z)) continue; let sx = 0, sz = 0, wand = 0; for (let k = 0; k < 8; k++) { const c = Math.cos(k * .7854), s = Math.sin(k * .7854); if (!steht(x + c * .85, z + s * .85, 0)) { wand++; sx += c; sz += s; } }
      const w = zufall(x * 3, z * 3); if (wand > 1 && wand < 6 && Math.hypot(sx, sz) > .8 && w < .5) wahl.push({ x, z, g: w * 2 + d / 40, yaw: Math.atan2(sx, sz) + (u - .5) * .7, gruppe: false }); else if (!wand && w < .1 && [0, 1, 2, 3].every(k => gut(x + Math.cos(k * 1.571) * 1.1, z + Math.sin(k * 1.571) * 1.1))) wahl.push({ x, z, g: w * 10 + d / 40, yaw: w * 63, gruppe: true }); }
    wahl.sort((p, q) => p.g - q.g); const da: number[] = [], frei = (x: number, z: number, r: number) => { for (let i = 0; i < da.length; i += 2) if (Math.hypot(da[i] - x, da[i + 1] - z) < r) return false; return true; }, stell = (x: number, z: number, yaw: number, art: number) => { da.push(x, z); nischen.push(x, I.hoch(x, z), z, yaw, art); };
    for (const p of wahl) { if (da.length >= 120) break; if (!p.gruppe) { if (frei(p.x, p.z, .72)) stell(p.x, p.z, p.yaw, 0); continue; } if (!frei(p.x, p.z, 2.2)) continue; const n = zufall(p.z, p.x) < .6 ? 2 : 3; for (let k = 0; k < n; k++) { const w = p.yaw + k * 6.283 / n; stell(p.x + Math.sin(w) * .52, p.z + Math.cos(w) * .52, w + Math.PI, k ? 0 : 2); } } }

  // Verbindungen: von jedem Ende zum nächsten Balken anderer Streifen, wenn der Weg dorthin frei ist
  { const Z = 6, feld = new Map<number, number[]>(), k = (x: number, z: number) => (Math.floor(x / Z) + 40000) * 80001 + Math.floor(z / Z) + 40000, M = (b: number) => [(balken[b * 6] + balken[b * 6 + 3]) / 2, (balken[b * 6 + 1] + balken[b * 6 + 4]) / 2, (balken[b * 6 + 2] + balken[b * 6 + 5]) / 2], von: number[] = []; const N = streifen.length / STREIFEN;
    for (let s = 0; s < N; s++) for (let i = 0; i < streifen[s * 4 + 1]; i++) { const b = streifen[s * 4] + i, m = M(b), q = k(m[0], m[2]), l = feld.get(q); von[b] = s; if (l) l.push(b); else feld.set(q, [b]); }
    for (let s = 0; s < N; s++) for (const e of [0, 1]) { const b = streifen[s * 4] + (e ? streifen[s * 4 + 1] - 1 : 0), m = M(b), naechste = new Map<number, [number, number]>(); const platzig = streifen[s * 4 + 2] === PLATZ;
      for (const u of [-1, 0, 1]) for (const v of [-1, 0, 1]) for (const c of feld.get(k(m[0] + u * Z, m[2] + v * Z)) ?? []) { const t = von[c]; if (t === s) continue; const q = M(c), d = Math.hypot(q[0] - m[0], q[2] - m[2]); if (d > (platzig && streifen[t * 4 + 2] === PLATZ ? .4 : 5.5) || Math.abs(q[1] - m[1]) > .25 + d * .5) continue; const alt = naechste.get(t); if (!alt || d < alt[0]) naechste.set(t, [d, c]); }
      for (const [t, [d, c]] of [...naechste].sort((p, q) => p[1][0] - q[1][0]).slice(0, 7)) { const q = M(c), n = Math.max(2, Math.ceil(d / .2)), px = (m[2] - q[2]) / (d || 1) * .26, pz = (q[0] - m[0]) / (d || 1) * .26; let frei = true, breit = d > 1.6; /* breit: zwei kommen aneinander vorbei */ for (let i = 1; i < n && frei; i++) { const x = m[0] + (q[0] - m[0]) * i / n, z = m[2] + (q[2] - m[2]) * i / n; if (!platz(x, z, !!((bahn[b] | bahn[c]) & 6)) || !(streifen[t * 4 + 3] & 4 || streifen[s * 4 + 3] & 4) && I.belegt(x, z) >= 3 || Math.abs(I.hoch(x, z) - m[1] - (q[1] - m[1]) * i / n) > .08) frei = false; else if (breit && d * i / n > .6 && d * (n - i) / n > .6) for (const v of [-1, 1]) if (!steht(x + px * v, z + pz * v, LUFT - .06) || nass(x + px * v, z + pz * v, .3)) breit = false; } if (frei) verbindungen.push(s, breit ? e + 2 : e, t, c - streifen[t * 4]); } } }

  // Wasser: Linien mit gemessener Breite, geteilt, wo es zu schmal wird. Festgemachte Boote zählen als Ufer, so fährt niemand in sie hinein
  const B = I.boote ?? new Float32Array(0), leer = bootsfeld(B), offen = (x: number, z: number) => I.nass(x, z) && leer(x, z, .25), gondeln: number[] = []; for (let i = 0; i < B.length; i += LIEGT) if (BOOTE[B[i]] === 'gondel') gondeln.push(B[i + 1], B[i + 3]);
  for (const w of I.wasser ?? []) { const p = w.pts, zug: number[][] = []; const fertig = () => { const q = zug.splice(0), teil: number[][] = []; const weg = () => { const l = teil.splice(0); if (l.length < 4) return; let len = 0; for (let i = 1; i < l.length; i++) len += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]); if (len < 18) return; const m = l[l.length >> 1], stand = gondeln.some((x, i) => i % 2 === 0 && Math.hypot(x - m[0], gondeln[i + 1] - m[1]) < 170), breit = Math.min(...l.map(e => e[3])); wasserlinien.push(wasser.length / 4, l.length, WASSER.indexOf(w.art), stand ? 130 : 100); for (const e of l) wasser.push(e[0], e[1], e[2], breit); };
      // Die Fahrlinie liegt in der Mitte des freien Wassers, über drei Punkte geglättet
      q.forEach((e, i) => { let v = 0, n = 0; for (let k = Math.max(0, i - 1); k <= Math.min(q.length - 1, i + 1); k++) { v += Math.max(-4, Math.min(4, (q[k][5] - q[k][4]) / 2)); n++; } v /= n; const h = Math.min(e[4] + v, e[5] - v); if (h < 1.3 || teil.length > 3 && h < teil[teil.length - 1][3] * .4) weg(); if (h >= 1.3) { const P = [e[0] + e[2] * v, e[1] + e[3] * v, e[6], h], o = teil[teil.length - 1]; /* auch zwischen zwei Messpunkten liegt kein Boot in der Fahrrinne */ if (o) { const dx = P[0] - o[0], dz = P[1] - o[1], l = Math.hypot(dx, dz) || 1; let gut = true; for (let t = .15; t < 1 && gut; t += .175) for (const b of [-1.1, 0, 1.1]) if (!leer(o[0] + dx * t - dz / l * b, o[1] + dz * t + dx / l * b, .1)) gut = false; if (!gut) weg(); } teil.push(P); } }); weg(); };
    for (let i = 0; i + 3 < p.length; i += 2) { const ax = p[i], az = p[i + 1], ex = p[i + 2] - ax, ez = p[i + 3] - az, l = Math.hypot(ex, ez); if (l < .1) continue; const n = Math.max(1, Math.ceil(l / 5)); for (let j = i ? 1 : 0; j <= n; j++) { const x = ax + ex * j / n, z = az + ez * j / n; if (!inKachel(x, z) || !offen(x, z) || I.strecke(x, z, 420) === null) { fertig(); continue; }
        const mess = (s: number) => { let o = 0; while (o < 40 && offen(x - ez / l * s * (o + .4), z + ex / l * s * (o + .4))) o += .4; return o; }; zug.push([x, z, -ez / l, ex / l, mess(-1), mess(1), I.spiegel?.(x, z) ?? 0]); } } fertig(); }

  return { balken: Float32Array.from(balken), bahn: Uint8Array.from(bahn), nischen: Float32Array.from(nischen), streifen: Int32Array.from(streifen), verbindungen: Int32Array.from(verbindungen), flecken: Float32Array.from(flecken), wasser: Float32Array.from(wasser), wasserlinien: Int32Array.from(wasserlinien), boote: Float32Array.from(Array.from(B).filter((_, i) => B[i - i % LIEGT] > 6)) };
}
/** Alles, was mit der Nachricht des Workers übergeben statt kopiert wird */
export const lebensfracht = (l: Lebensnetz | null): ArrayBuffer[] => l ? [l.balken, l.bahn, l.nischen, l.streifen, l.verbindungen, l.flecken, l.wasser, l.wasserlinien, l.boote].map(q => q.buffer as ArrayBuffer) : [];

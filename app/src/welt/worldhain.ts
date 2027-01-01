// Drei Orte in Japan, die wegen ihrer Natur gelaufen werden: der Bambushain von Arashiyama, der Kanal am Philosophenpfad (Kyoto) und der Meguro in Tokio.
// Die Kartenkacheln nennen weder die Baumart des Hains noch die Breite eines Kanals. Lage und Achsen stehen darum in worldhain.json (OpenStreetMap, ODbL).
// Läuft im eigenen Faden, ohne three. Überall sonst ist hainAn null, dann bleibt jede Zeile der Welt, wie sie ist.
import DATEN from './worldhain.json' with { type: 'json' };
import { ART, SPOT } from './flora.ts';
import type { Finder, Frame, Path } from './worldgeo.ts';
import { darin, type Flaeche } from './worldgrund.ts';
import { beam, builder, type Builder, type Flat, type V3 } from './worldmesh.ts';

type P2 = [number, number];
export type Hainstoff = 'stein' | 'beton' | 'lack' | 'zaun' | 'gitter' | 'wasser' | /** Blütenblätter am Boden und auf dem Wasser */ 'blueten' | /** kein Netz: pos nennt die Laternen für die Nacht */ 'licht';
/** Was der Faden fertig baut, gezeichnet von worldhainbild.ts */
export type Hainteil = { stoff: Hainstoff; f: Flat };
/** Ein gemauertes Gerinne: Punkte der Achse alle 3 m, Richtung nach links quer dazu */
export type Rinne = { art: 'kanal' | 'fluss'; halb: number; tief: number; n: number; x: number[]; z: number[]; qx: number[]; qz: number[]; /** 1: hier geht ein Weg darüber */ steg: Uint8Array; /** Höhe der Strecke daneben, NaN wo sie fern ist */ y: number[]; /** Meter bis zur Strecke */ weit: number[] };
export type Hain = { wald: Flaeche[]; rinnen: Rinne[]; eben: Flaeche[]; /** Freibord des Flusses in Metern, siehe worldspiegel.ts */ bord: [number, number] | null; halb: number };

/** Meter zwischen Strecke und Mauer: Randstreifen mit den Kirschen */ export const UFER = { kanal: 1.4, fluss: 1.9 };
const STEP = 3, DECK = .34, streu = (x: number, z: number, n = 0) => { let h = Math.imul(Math.round(x * 10) + 7919 * n, 374761393) ^ Math.imul(Math.round(z * 10) - 104729 * n, 668265263); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const ring = (r: P2[], y: number | number[] = 0, rand = 0, saum = 0): Flaeche => { const X = r.map(p => p[0]), Z = r.map(p => p[1]); return { r, b: [Math.min(...X), Math.max(...X), Math.min(...Z), Math.max(...Z)], y: typeof y === 'number' ? r.map(() => y) : y, rand, saum }; };

function rinne(art: Rinne['art'], achse: P2[], stege: [number, number, number][], P: Path, find: Finder, HALF: number): Rinne {
  const halb = art === 'kanal' ? 1.6 : 4.5, tief = art === 'kanal' ? 1.05 : 3.9, x: number[] = [], z: number[] = [], soll = HALF + UFER[art] + halb;
  let rest = 0; for (let i = 1; i < achse.length; i++) { const [ax, az] = achse[i - 1], [bx, bz] = achse[i], l = Math.hypot(bx - ax, bz - az); let d = rest; for (; d < l; d += STEP) { x.push(ax + (bx - ax) * d / l); z.push(az + (bz - az) * d / l); } rest = d - l; }
  const n = x.length, steg = new Uint8Array(n), qx = new Array<number>(n).fill(0), qz = new Array<number>(n).fill(0), y = new Array<number>(n).fill(NaN), weit = new Array<number>(n).fill(99);
  const richte = () => { for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = x[b] - x[a], dz = z[b] - z[a], l = Math.hypot(dx, dz) || 1; qx[i] = dz / l; qz[i] = -dx / l; } };
  // Auf welcher Seite liegt die Strecke? Wo sie den Kanal überquert, wechselt das Vorzeichen: dort steht ein Steg
  const seite = (i: number) => { const f = find(x[i], z[i], 40); if (!f) return 0; const a = Math.max(0, f.i - 1), b = Math.min(P.n - 1, f.i + 1), dx = P.x[b] - P.x[a], dz = P.z[b] - P.z[a], l = Math.hypot(dx, dz) || 1; return ((x[i] - P.x[f.i]) * dz - (z[i] - P.z[f.i]) * dx) / l; };
  const s = x.map((_, i) => seite(i)), roh = x.map((_, i) => find(x[i], z[i], 40)?.dist ?? 99); for (let i = 1; i < n; i++) if (s[i] * s[i - 1] < 0 && Math.min(roh[i], roh[i - 1]) < 5) for (let k = Math.max(0, i - 3); k <= Math.min(n - 1, i + 2); k++) steg[k] = 1;
  // Karte und Strecke sind auf 1 bis 3 m genau. Zu nah am Weg rückt die Achse weg, bis der Randstreifen Platz hat, weich über 12 m
  const schub = s.map((v, i) => roh[i] < soll && v ? (soll - roh[i]) * Math.sign(v) : 0), sx = x.slice(), sz = z.slice();
  for (let i = 0; i < n; i++) { const f = roh[i] < 40 ? find(sx[i], sz[i], 40) : null; if (!f) continue; const a = Math.max(0, f.i - 1), b = Math.min(P.n - 1, f.i + 1), dx = P.x[b] - P.x[a], dz = P.z[b] - P.z[a], l = Math.hypot(dx, dz) || 1; let m = 0, g = 0; for (let k = -4; k <= 4; k++) if (schub[i + k] !== undefined && !(steg[i + k] && k) && (!s[i + k] || s[i + k] * s[i] > 0)) { const w = 5 - Math.abs(k); m += Math.max(Math.abs(schub[i + k]) * .9, Math.abs(schub[i])) * w; g += w; } const v = g ? m / g * Math.sign(s[i] || 1) : 0; x[i] = sx[i] + dz / l * v; z[i] = sz[i] - dx / l * v; }
  for (let r = 0; r < 3; r++) { const u = x.slice(), v = z.slice(); for (let i = 1; i < n - 1; i++) { x[i] = (u[i - 1] + 2 * u[i] + u[i + 1]) / 4; z[i] = (v[i - 1] + 2 * v[i] + v[i + 1]) / 4; } }
  richte();
  for (let i = 0; i < n; i++) { const f = find(x[i], z[i], 40); if (f) { weit[i] = f.dist; if (f.dist < 16) y[i] = P.y[f.i]; } /* bleibt trotz allem zu wenig Platz, geht der Weg darüber */ if (weit[i] < HALF + halb + .5) steg[i] = 1; }
  for (const [kx, kz, breit] of stege) { let b = 0, d = 1e9; for (let i = 0; i < n; i++) { const q = Math.hypot(sx[i] - kx, sz[i] - kz); if (q < d) { d = q; b = i; } } if (d > STEP) continue; const w = Math.max(1, Math.round((breit + .8) / 2 / STEP)); for (let k = Math.max(0, b - w); k <= Math.min(n - 1, b + w); k++) steg[k] = 1; }
  // Kein Stück offenes Wasser unter 9 m zwischen zwei Stegen
  for (let i = 0; i < n;) { if (steg[i]) { i++; continue; } let e = i; while (e < n && !steg[e]) e++; if (e - i < 4) for (let k = i; k < e; k++) steg[k] = 1; i = e; }
  return { art, halb, tief, n, x, z, qx, qz, steg, y, weit };
}

/** Liegt die Strecke an einem der drei Orte? Sonst null */
export function hainAn(P: Path, F: Frame, find: Finder, HALF: number): Hain | null {
  if (F.lat0 < 34.9 || F.lat0 > 35.8 || F.lon0 < 135.5 || F.lon0 > 139.8) return null;
  const m = (p: number[]): P2 => [(p[0] - F.lon0) * F.kx, (F.lat0 - p[1]) * F.kz], nah = (l: P2[]) => l.some(p => find(p[0], p[1], 60));
  const wald = DATEN.hain.map(r => r.map(m)).filter(nah).map(r => ring(r)), rinnen: Rinne[] = [];
  const K = DATEN.kanal.achse.map(m), M = DATEN.fluss.achse.map(m); if (nah(K)) rinnen.push(rinne('kanal', K, DATEN.kanal.stege.map(q => [...m(q), q[2]] as [number, number, number]), P, find, HALF)); if (nah(M)) rinnen.push(rinne('fluss', M, [], P, find, HALF));
  if (!wald.length && !rinnen.length) return null;
  /* Am Kanal liegt das Land beidseits auf Höhe des Wegs: Die Höhendaten ziehen den Hang sonst bis ans Wasser */ const eben: Flaeche[] = [];
  for (const R of rinnen) for (let i = 0; i + 1 < R.n; i += 14) { const l: number[] = []; for (let k = i; k <= Math.min(R.n - 1, i + 14); k += 2) if (R.y[k] === R.y[k]) l.push(k); if (l.length < 2) continue; const b = R.halb + DECK, p = (k: number, s: number): P2 => [R.x[k] + R.qx[k] * b * s, R.z[k] + R.qz[k] * b * s]; eben.push(ring([...l.map(k => p(k, 1)), ...l.slice().reverse().map(k => p(k, -1))], [...l.map(k => R.y[k] - .08), ...l.slice().reverse().map(k => R.y[k] - .08)], R.art === 'kanal' ? 13 : 8, R.art === 'kanal' ? 34 : 22)); }
  return { wald, rinnen, eben, bord: rinnen.some(r => r.art === 'fluss') ? [3.8, 4.8] : null, halb: HALF };
}

/** Baut dieses Werk das Gewässer der Karte selbst? Dann malt die Kachel dort keinen Bach. pts: Punkte der Linie in Metern */
export function eigenesWasser(H: Hain, pts: P2[]): boolean {
  let da = 0; for (const [x, z] of pts) if (H.rinnen.some(R => { for (let i = 0; i < R.n; i++) if (Math.abs(R.x[i] - x) < 14 && Math.abs(R.z[i] - z) < 14) return true; return false; })) da++; return pts.length > 1 && da >= pts.length * .4;
}
/** Zusammenhängende offene Stücke eines Gerinnes in diesem Kasten, erster und letzter Punkt. nass: dort hat die Karte schon eine Wasserfläche */
export function stuecke(R: Rinne, K: [number, number, number, number], nass: (x: number, z: number) => boolean, mitSteg = false): [number, number][] {
  const out: [number, number][] = [], gut = (i: number) => (mitSteg || !R.steg[i]) && R.x[i] > K[0] - 12 && R.x[i] < K[1] + 12 && R.z[i] > K[2] - 12 && R.z[i] < K[3] + 12 && !nass(R.x[i], R.z[i]); let a = -1;
  for (let i = 0; i <= R.n; i++) { if (i < R.n && gut(i)) { if (a < 0) a = i; } else if (a >= 0) { if (i - 1 - a > 1) out.push([a, i - 1]); a = -1; } } return out;
}
/** Umriss eines Stücks, rand Meter breiter als das Wasser */
export const rinnenUmriss = (R: Rinne, [a, b]: [number, number], rand: number): P2[] => { const r = R.halb + rand, l: P2[] = [], q: P2[] = []; for (let i = a; i <= b; i++) { l.push([R.x[i] + R.qx[i] * r, R.z[i] + R.qz[i] * r]); q.push([R.x[i] - R.qx[i] * r, R.z[i] - R.qz[i] * r]); } return [...l, ...q.reverse()]; };

export type Bauplatz = { /** x0, x1, z0, z1 der Kachel */ kasten: [number, number, number, number]; stufe: number; /** Gelände */ high: (x: number, z: number) => number; /** Gelände samt Böschung am Weg */ boden: (x: number, z: number) => number; find: Finder; /** Hier hat die Karte schon eine Wasserfläche */ nass: (x: number, z: number) => boolean; /** Weg, Platz oder Fahrbahn so nah? */ weg: (x: number, z: number, r: number) => number; /** Brücke der Karte? */ bruecke: (x: number, z: number, r: number) => boolean; /** Bodenfläche in der Farbe des Geländes: vier Ecken und eine Stelle für den Ton */ rasen: (p: V3[], x: number, z: number, /** Pflaster statt Wiese */ hart: boolean) => void; /** Ufer der Karte als Ringe [x, z, x, z, …], Wasser und Inseln */ ufer: number[][][] };
export type Bau = { teile: Hainteil[]; /** fertige Plätze wie in flora.ts (SPOT) */ pflanzen: number[]; tris: number };

/** Beton der Flussmauern: alt und dunkel, Mauer und Deckstein. Die Kachel nimmt dieselben Töne */ export const BETON: V3 = [.36, .36, .33], BETONKANTE: V3 = [.5, .49, .46];
/** Der Streifen am Kanal ist bewachsen, auch wo das Bodenbild dort Sand oder ein Dach zeigt */ export const wiesenton = (c: number[]): number[] => { const k = Math.max(0, Math.min(1, (c[0] * 1.12 - c[1]) / .03)); return c.map((v, i) => v + ([.075, .098, .036][i] - v) * k); };
const STEIN: V3 = [.95, .93, .9], FUSS: V3 = [.42, .45, .36], NASSBETON: V3 = [.17, .19, .14], KANTE: V3 = [.72, .71, .67], EISEN: V3 = [.035, .05, .042], PAPIER: V3 = [.86, .8, .72];
export function hainBau(H: Hain, P: Path, o: Bauplatz): Bau {
  const S = builder(1.9), B = builder(4), L = builder(), Z = builder(), G = builder(), T = builder(), lampen: number[] = [], wp: number[] = [], wi: number[] = [], pflanzen: number[] = [], [x0, x1, z0, z1] = o.kasten, drin = (x: number, z: number) => x >= x0 && x < x1 && z >= z0 && z < z1;
  const kirsche = (x: number, z: number, y: number, dx: number, dz: number, g: number) => { pflanzen.push(x, y, z, /* hier blühen sie immer */ ART.yoshinob, 100 + g, Math.atan2(-dz, dx) + (streu(x, z, 3) - .5) * .7, streu(x, z, 4) * 1.4 - .7, .05); };
  /* Geländer, Kirschen und Laternen an einer Uferkante a nach b, Wasser in Richtung n. lauf: Meter seit Anfang */
  const kante = (a: V3, b: V3, nx: number, nz: number, lauf: number) => { const l = Math.hypot(b[0] - a[0], b[2] - a[2]); if (l < .05) return; const u = (q: V3, h: number): V3 => [q[0] - nx * .16, q[1] + h, q[2] - nz * .16]; G.face([u(a, .06), u(b, .06), u(b, 1.1), u(a, 1.1)], [-nx, 0, -nz], [1, 1, 1], [[lauf / 2, 0], [(lauf + l) / 2, 0], [(lauf + l) / 2, 1], [lauf / 2, 1]]); if (o.stufe) beam(L, u(a, 1.13), u(b, 1.13), .07, .06, EISEN); };
  const laterne = (x: number, y: number, z: number) => { lampen.push(x, y + 2.94, z); beam(L, [x, y - .1, z], [x, y + 2.75, z], .09, .09, EISEN); beam(L, [x, y + 2.72, z], [x, y + 3.16, z], .3, .3, PAPIER); beam(L, [x, y + 3.16, z], [x, y + 3.22, z], .4, .4, EISEN); };
  /* Blütenblätter: bis 4,8 m neben der Mauer, auch auf dem Weg, dazu Flöße am Rand des Wassers. d: Meter ab der Mauer, Bild siehe hain.py (oben 5 x 5 m Boden, unten 5 x 2,5 m Wasser) */
  const LIFT = o.stufe || H.bord ? .085 : /* am Kanal ragt sonst das grobe Gelände der Stufe 0 darüber */ .13, wegY = (x: number, z: number) => { const f = o.find(x, z, H.halb + .15); if (!f) return NaN; let y = P.y[f.i], best = f.dist; for (const k of [f.i - 1, f.i]) { if (k < 0 || k + 1 >= P.n) continue; const dx = P.x[k + 1] - P.x[k], dz = P.z[k + 1] - P.z[k], t = Math.max(0, Math.min(1, ((x - P.x[k]) * dx + (z - P.z[k]) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(P.x[k] + dx * t - x, P.z[k] + dz * t - z); if (d <= best) { best = d; y = P.y[k] + (P.y[k + 1] - P.y[k]) * t; } } return y + LIFT; };
  const streife = (a: V3, b: V3, na: P2, nb: P2, u0: number, u1: number, tiefen: number[], hoch: (x: number, z: number, d: number, s: 0 | 1) => number, v: (d: number) => number) => { const q = (p: V3, n: P2, d: number, s: 0 | 1): V3 => { const x = p[0] + n[0] * d, z = p[2] + n[1] * d; return [x, hoch(x, z, d, s), z]; }; for (let i = 0; i + 1 < tiefen.length; i++) { const d = tiefen[i], e = tiefen[i + 1]; T.face([q(a, na, d, 0), q(b, nb, d, 1), q(b, nb, e, 1), q(a, na, e, 0)], [0, 1, 0], [1, 1, 1], [[u0, v(d)], [u1, v(d)], [u1, v(e)], [u0, v(e)]]); } };
  const BODEN = [.02, 1.6, 4.8], KANALBODEN = [.02, 1.1, 4.8], amBoden = (d: number) => 1 - d / 5 * 2 / 3, imWasser = (d: number) => (1 - d / 2.5) / 3;
  for (const R of H.rinnen) { const kanal = R.art === 'kanal', M = kanal ? S : B, wand = kanal ? STEIN : BETON, fuss = kanal ? FUSS : NASSBETON, rand = kanal ? KANTE : BETONKANTE;
    /* Oberkante: neben der Strecke ihre Höhe, sonst das Land an beiden Ufern, über 20 m geglättet */ const roh = R.x.map((x, i) => { if (R.y[i] === R.y[i]) return R.y[i] - .06; if (!drin(x, R.z[i])) return NaN; const w = R.halb + 3.4; return Math.min(o.high(x + R.qx[i] * w, R.z[i] + R.qz[i] * w), o.high(x - R.qx[i] * w, R.z[i] - R.qz[i] * w)) + .04; }), top = roh.map((_, i) => { let s = 0, c = 0; for (let k = -4; k <= 4; k++) { const v = roh[i + k]; if (v === v && v !== undefined) { s += v; c++; } } return c ? s / c : NaN; });
    const alle = stuecke(R, o.kasten, o.nass, true), p = (i: number, d: number, y: number): V3 => [R.x[i] + R.qx[i] * d, y, R.z[i] + R.qz[i] * d], bank = kanal ? 4.6 : 4.2;
    for (const [a, e] of alle) for (let i = a; i < e; i++) { const k = i + 1; if (!drin((R.x[i] + R.x[k]) / 2, (R.z[i] + R.z[k]) / 2) || !(top[i] === top[i] && top[k] === top[k])) continue;
      const zu = R.steg[i] && R.steg[k], halbzu = !zu && (R.steg[i] || R.steg[k]), w = R.halb, l = Math.hypot(R.x[k] - R.x[i], R.z[k] - R.z[i]), y0 = top[i], y1 = top[k], s0 = y0 - R.tief, s1 = y1 - R.tief;
      for (const s of [1, -1]) { /* Uferstreifen über dem Loch im Gelände. Zur Strecke hin endet er an ihrem Rand */ const f0 = o.find(R.x[i], R.z[i], w + 9), amWeg = f0 && ((P.x[f0.i] - R.x[i]) * R.qx[i] + (P.z[f0.i] - R.z[i]) * R.qz[i]) * s > 0 && f0.dist < w + bank + H.halb, aus = amWeg ? Math.max(w + .5, f0.dist - H.halb + .25) : w + bank, d1 = w + DECK, mitte = amWeg ? aus : w + 3.3, bo = (j: number, d: number, dy: number, yy: number) => amWeg ? yy + .02 : Math.max(yy - 2.6, Math.min(yy + 2.6, o.high(R.x[j] + R.qx[j] * d * s, R.z[j] + R.qz[j] * d * s))) + dy, ton: [number, number] = [R.x[i] + R.qx[i] * (w + 3.4) * s, R.z[i] + R.qz[i] * (w + 3.4) * s];
        o.rasen([p(i, d1 * s, y0 + .02), p(k, d1 * s, y1 + .02), p(k, mitte * s, bo(k, mitte, .03, y1)), p(i, mitte * s, bo(i, mitte, .03, y0))], ...ton, !kanal); if (!amWeg) o.rasen([p(i, mitte * s, bo(i, mitte, .03, y0)), p(k, mitte * s, bo(k, mitte, .03, y1)), p(k, aus * s, bo(k, aus, -.12, y1)), p(i, aus * s, bo(i, aus, -.12, y0))], ...ton, !kanal);
        if (!zu && Math.min(R.weit[i], R.weit[k]) < 60) { const weg = (j: number): P2 => [R.qx[j] * s, R.qz[j] * s], hin = (j: number): P2 => [-R.qx[j] * s, -R.qz[j] * s], um = s > 0 ? 0 : 2.3, u0 = (i * STEP + um) / 5, u1 = (k * STEP + um) / 5; streife(p(i, d1 * s, 0), p(k, d1 * s, 0), weg(i), weg(k), u0, u1, kanal ? KANALBODEN : BODEN, (x, z, d, e) => { const g = wegY(x, z); return g === g ? g : d < bank - DECK ? bo(e ? k : i, d1 + d, LIFT - .025, e ? y1 : y0) : o.boden(x, z) + LIFT; }, amBoden);
          streife(p(i, (w - .02) * s, 0), p(k, (w - .02) * s, 0), hin(i), hin(k), u0, u1, [0, Math.min(w - .05, 2.5)], (_x, _z, _d, e) => (e ? s1 : s0) + .025, imWasser); }
        if (zu) continue; const n: V3 = [-R.qx[i] * s, 0, -R.qz[i] * s], h = kanal ? .1 : .16; /* Deckstein */ M.face([p(i, d1 * s, y0 + h), p(k, d1 * s, y1 + h), p(k, (w - .05) * s, y1 + h), p(i, (w - .05) * s, y0 + h)], [0, 1, 0], rand); M.face([p(i, d1 * s, y0 - .1), p(k, d1 * s, y1 - .1), p(k, d1 * s, y1 + h), p(i, d1 * s, y0 + h)], [-n[0], 0, -n[2]], rand); M.face([p(i, (w - .05) * s, y0 - .16), p(k, (w - .05) * s, y1 - .16), p(k, (w - .05) * s, y1 + h), p(i, (w - .05) * s, y0 + h)], n, rand);
        /* Wand, unten nass und bemoost */ const g = kanal ? .3 : .95; M.face([p(i, w * s, s0 + g), p(k, w * s, s1 + g), p(k, w * s, y1 - .1), p(i, w * s, y0 - .1)], n, wand); M.face([p(i, w * s, s0 - .5), p(k, w * s, s1 - .5), p(k, w * s, s1 + g), p(i, w * s, s0 + g)], n, fuss);
        if (!kanal && Math.min(R.weit[i], R.weit[k]) < 90 && !o.bruecke(R.x[i] + R.qx[i] * w * s, R.z[i] + R.qz[i] * w * s, 1.2)) kante([...p(i, w * s, y0 + h)], [...p(k, w * s, y1 + h)], n[0], n[2], i * STEP);
        /* Kirschen in Reihe, Hecken dazwischen */ if (R.weit[i] < 130 && !halbzu) { const takt = kanal ? 2 : 3, off = kanal ? w + .72 : w + 1.05, q = p(i, off * s, 0), frei = !o.weg(q[0], q[2], .25) && !o.bruecke(q[0], q[2], 3) && !(o.find(q[0], q[2], H.halb + .45)); if (frei && (i + (s > 0 ? 0 : 1)) % takt === 0 && streu(q[0], q[2], 1) > .07) kirsche(q[0], q[2], (amWeg ? y0 : bo(i, off, 0, y0)) - .06, n[0], n[2], .84 + streu(q[0], q[2], 2) * .26);
          else if (frei && kanal && streu(q[0], q[2], 5) > .22) for (const t of [.2, .7]) { const c = p(i, (w + .72) * s, 0), d = p(k, (w + .72) * s, 0), hx = c[0] + (d[0] - c[0]) * t, hz = c[2] + (d[2] - c[2]) * t; if (o.find(hx, hz, H.halb + .5)) continue; pflanzen.push(hx, y0 + (y1 - y0) * t - .05, hz, ART.hecke, .34 + streu(hx, hz) * .16, streu(hx, hz, 1) * 6.28, streu(hx, hz, 2) * 2 - 1, .06); }
          if (!kanal && (i + (s > 0 ? 1 : 3)) % 6 === 0) { const c = p(i, (w + .5) * s, 0); if (!o.bruecke(c[0], c[2], 2)) laterne(c[0], y0, c[2]); } } }
      if (zu) { /* Steg: Platte aus Stein, die Wege der Karte liegen darüber */ M.face([p(i, d1Deck(w), y0 - .02), p(k, d1Deck(w), y1 - .02), p(k, -d1Deck(w), y1 - .02), p(i, -d1Deck(w), y0 - .02)], [0, 1, 0], KANTE); continue; }
      { const q = wp.length / 3; for (const [j, yy] of [[i, s0], [k, s1]] as const) for (const d of [w + .02, -w - .02]) wp.push(...p(j, d, yy)); wi.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); const c = (wp[(q + 2) * 3 + 2] - wp[q * 3 + 2]) * (wp[(q + 1) * 3] - wp[q * 3]) - (wp[(q + 2) * 3] - wp[q * 3]) * (wp[(q + 1) * 3 + 2] - wp[q * 3 + 2]); if (c < 0) wi.splice(-6, 6, q, q + 1, q + 2, q + 1, q + 3, q + 2); }
      if (halbzu) { /* Stirn des Stegs: dunkle Öffnung, darüber der Sturz, darauf eine niedrige Brüstung aus Stein */ const j = R.steg[i] ? i : k, r = R.steg[i] ? 1 : -1, y = top[j], tx = -R.qz[j] * r, tz = R.qx[j] * r, vor = Math.sign((R.x[R.steg[i] ? k : i] - R.x[j]) * tx + (R.z[R.steg[i] ? k : i] - R.z[j]) * tz) || 1, n: V3 = [tx * vor, 0, tz * vor]; M.face([p(j, w, y - .42), p(j, -w, y - .42), p(j, -w, y), p(j, w, y)], n, wand); L.face([p(j, w, y - R.tief - .5), p(j, -w, y - R.tief - .5), p(j, -w, y - .42), p(j, w, y - .42)], n, [.008, .009, .007]);
        if (kanal) { const A = p(j, w + DECK, y + .28), E = p(j, -w - DECK, y + .28); beam(S, [A[0] - n[0] * .14, A[1], A[2] - n[2] * .14], [E[0] - n[0] * .14, E[1], E[2] - n[2] * .14], .28, .56, STEIN); } } } }
  /* Fluss, wo die Karte seine Fläche kennt: Die Mauer baut die Kachel, hier kommen Geländer, Kirschen und Laternen dazu */
  if (H.bord) for (const w of o.ufer) for (const r of w) { let lauf = 0; const n = r.length / 2; for (let i = 0; i < n; i++) { const ax = r[i * 2], az = r[i * 2 + 1], k = (i + 1) % n, bx = r[k * 2], bz = r[k * 2 + 1], l = Math.hypot(bx - ax, bz - az); if (l < .3 || l > 400) continue; const t = Math.ceil(l / 4); let nx = (bz - az) / l, nz = -(bx - ax) / l; if (!o.nass((ax + bx) / 2 + nx * 3, (az + bz) / 2 + nz * 3)) { nx = -nx; nz = -nz; }
      if (!o.nass((ax + bx) / 2 + nx * 3, (az + bz) / 2 + nz * 3) || o.nass((ax + bx) / 2 - nx * 3, (az + bz) / 2 - nz * 3)) continue;
      for (let q = 0; q < t; q++, lauf += l / t) { const f = (e: number): [number, number] => [ax + (bx - ax) * e / t, az + (bz - az) * e / t], [cx, cz] = f(q), [dx, dz] = f(q + 1), mx = (cx + dx) / 2, mz = (cz + dz) / 2; if (!drin(mx, mz) || !H.rinnen.some(R => { for (let j = 0; j < R.n; j++) if (R.weit[j] < 60 && Math.hypot(R.x[j] - mx, R.z[j] - mz) < 24) return true; return false; }) || o.bruecke(mx, mz, 1.5)) continue; const hoch = (x: number, z: number) => o.high(x, z) + .11;
        { const na: P2 = [-nx, -nz], nb: P2 = [nx, nz], fern = (e: number) => [cx + (dx - cx) * e + nx * 4, cz + (dz - cz) * e + nz * 4] as const, spiegel = o.nass(...fern(0)) && o.nass(...fern(1)) ? Math.min(o.high(...fern(0)), o.high(...fern(1))) : NaN, ab = (x: number, z: number): V3 => [x, 0, z]; streife(ab(cx - nx * .34, cz - nz * .34), ab(dx - nx * .34, dz - nz * .34), na, na, lauf / 5, (lauf + l / t) / 5, BODEN, (x, z) => { const g = wegY(x, z); return g === g ? g : o.boden(x, z) + LIFT; }, amBoden);
          if (spiegel < Math.min(hoch(cx, cz), hoch(dx, dz)) - 1.5) streife(ab(cx + nx * .03, cz + nz * .03), ab(dx + nx * .03, dz + nz * .03), nb, nb, lauf / 5, (lauf + l / t) / 5, [0, 2.5], () => spiegel + .04, imWasser); }
        kante([cx, hoch(cx, cz), cz], [dx, hoch(dx, dz), dz], nx, nz, lauf); const nr = Math.floor(lauf / 8.4) !== Math.floor((lauf + l / t) / 8.4), px = mx - nx * 1.25, pz = mz - nz * 1.25;
        if (nr && !o.bruecke(px, pz, 3) && !o.find(px, pz, H.halb + .45) && o.weg(px, pz, .2) < 3 && streu(px, pz, 1) > .06) kirsche(px, pz, o.boden(px, pz) - .06, nx, nz, .86 + streu(px, pz, 2) * .26); if (Math.floor(lauf / 17) !== Math.floor((lauf + l / t) / 17)) laterne(cx - nx * .55, o.boden(cx - nx * .55, cz - nz * .55), cz - nz * .55); } } }
  if (H.wald.length) zaun(H, P, o, Z);
  const teile = ([['stein', S], ['beton', B], ['lack', L], ['zaun', Z], ['gitter', G], ['blueten', T]] as [Hainstoff, Builder][]).filter(q => q[1].idx.length).map(([stoff, b]) => ({ stoff, f: b.flat() })), wn = new Float32Array(wp.length); for (let i = 1; i < wn.length; i += 3) wn[i] = 1; const wu = new Float32Array(wp.length / 3 * 2); for (let i = 0; i < wu.length / 2; i++) { wu[i * 2] = wp[i * 3] - x0; wu[i * 2 + 1] = wp[i * 3 + 2] - z0; }
  if (lampen.length) teile.push({ stoff: 'licht', f: { pos: Float32Array.from(lampen), norm: new Float32Array(0), uv: new Float32Array(0), col: new Float32Array(0), idx: new Uint32Array(0) } });
  if (wi.length) teile.push({ stoff: 'wasser', f: { pos: Float32Array.from(wp), norm: wn, uv: wu, col: new Float32Array(0), idx: Uint32Array.from(wi) } }); return { teile, pflanzen, tris: teile.reduce((s, t) => s + t.f.idx.length / 3, 0) };
}
const d1Deck = (w: number) => w + 1.2;

/** Abstand der Mitte des Reisigzauns vom Rand der Strecke */ const ZAUN = .5;
/** Punkt neben der Strecke */
const neben = (P: Path, i: number, d: number): P2 => { const a = Math.max(0, i - 1), b = Math.min(P.n - 1, i + 1), dx = P.x[b] - P.x[a], dz = P.z[b] - P.z[a], l = Math.hypot(dx, dz) || 1; return [P.x[i] + dz / l * d, P.z[i] - dx / l * d]; };
/** Reisigzaun (kogakigaki) beidseits des Wegs, wo er durch den Hain führt: zwei Lagen, oben zum Weg geneigt */
function zaun(H: Hain, P: Path, o: Bauplatz, Z: Builder) {
  const B = 2.4, W = 1.8, lagen = o.stufe ? [[0, .1, 0], [.17, .02, .47]] : [[0, .1, 0]];
  for (const s of [1, -1]) { let lauf = 0; for (let i = 0; i + 1 < P.n; i++) { const d = H.halb + ZAUN, a = neben(P, i, d * s), b = neben(P, i + 1, d * s), l = Math.hypot(b[0] - a[0], b[1] - a[1]), m: P2 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; lauf += l; if (l < .3 || l > 9 || m[0] < o.kasten[0] || m[0] >= o.kasten[1] || m[1] < o.kasten[2] || m[1] >= o.kasten[3]) continue;
      const t = neben(P, i, (d + 2.4) * s); if (!darin(H.wald, t[0], t[1]) || o.weg(...neben(P, i, (d + 1.5) * s), .3) || o.weg(...neben(P, i + 1, (d + 1.5) * s), .3)) continue; const f = o.find(m[0], m[1], d + 2); if (f && f.dist < H.halb + .3) continue;
      const ya = o.boden(...a) - .06, yb = o.boden(...b) - .06, r = neben(P, i, 1), nx = (P.x[i] - r[0]) * s, nz = (P.z[i] - r[1]) * s;
      for (const [weg, neig, schub] of lagen) { const q = (p: P2, y: number, h: number, k: number): V3 => [p[0] - nx * (weg - k), y + h, p[1] - nz * (weg - k)], u0 = (lauf - l) / B + schub, u1 = lauf / B + schub; Z.face([q(a, ya, 0, 0), q(b, yb, 0, 0), q(b, yb, W, neig * 1.6), q(a, ya, W, neig * 1.6)], [nx, .05, nz], weg ? [.62, .6, .58] : [1, 1, 1], [[u0, 0], [u1, 0], [u1, 1], [u0, 1]]); } } }
}

/** Nimmt die Wiese aus den Feldern am Gerinne: cover wie im Faden, RGBA, seite mal seite Felder, oben vier Bit von A die Menge */
export function ohneWiese(H: Hain, cover: Uint8Array, seite: number, K: [number, number, number, number]): void { const f = (K[1] - K[0]) / seite; for (const R of H.rinnen) for (let i = 0; i < R.n; i++) { const r = R.halb + f * .75; for (let b = Math.floor((R.z[i] - r - K[2]) / f); b <= (R.z[i] + r - K[2]) / f; b++) for (let a = Math.floor((R.x[i] - r - K[0]) / f); a <= (R.x[i] + r - K[0]) / f; a++) if (a >= 0 && b >= 0 && a < seite && b < seite) cover[(b * seite + a) * 4 + 3] &= 15; } }

/** Bambus: je Platz eine Gruppe von elf bis zwölf Halmen. Am Weg dicht, dahinter lichter, denn die vorderen decken die hinteren. Rückgabe wie picks im Faden: Art, x, y, z, Größe, Trockenheit, Rang */
export function bambus(H: Hain, P: Path, o: Pick<Bauplatz, 'kasten' | 'stufe' | 'boden' | 'find' | 'weg'>): number[][] {
  const out: number[][] = [], [x0, x1, z0, z1] = o.kasten, G = 2.7, ab = H.halb + ZAUN + 2; if (!H.wald.length) return out;
  for (const w of H.wald) for (let a = Math.floor(Math.max(x0, w.b[0]) / G); a <= Math.min(x1, w.b[1]) / G; a++) for (let b = Math.floor(Math.max(z0, w.b[2]) / G); b <= Math.min(z1, w.b[3]) / G; b++) {
    const x = (a + .5 + (streu(a, b, 1) - .5) * .7) * G, z = (b + .5 + (streu(a, b, 2) - .5) * .7) * G; if (x < x0 || x >= x1 || z < z0 || z >= z1 || !darin([w], x, z)) continue; const f = o.find(x, z, 60); if (!f || f.dist < ab) continue;
    const k = f.dist < ab + 5 ? 1 : f.dist < 14 ? .72 : f.dist < 26 ? .42 : .24; if (streu(a, b, 3) > k || o.weg(x, z, 1.3)) continue; out.push([ART.moso, x, o.boden(x, z) - .1, z, .84 + streu(a, b, 4) * .3, .06, 900 - f.dist]); }
  return out;
}
/** Im Hain wächst nichts anderes: nimmt fremde Bäume aus der Liste */
export const nurBambus = (H: Hain, picks: number[][]) => { if (H.wald.length) for (let i = picks.length - 1; i >= 0; i--) if (picks[i][0] !== ART.moso && darin(H.wald, picks[i][1], picks[i][3])) picks.splice(i, 1); };
/** Pflanzen aus der Wiese und vom Hang haben im Gerinne und im Hain nichts zu suchen (spots im Faden, je SPOT Werte). Gibt die bereinigte Liste zurück */
export function raeume(H: Hain, spots: number[]): number[] { const R = H.rinnen, out: number[] = []; for (let i = 0; i < spots.length; i += SPOT) { const x = spots[i], z = spots[i + 2]; /* Auch die übrigen Kirschen am Wasser blühen, nicht nur die in der Reihe */ if (spots[i + 3] === ART.kirschgruen && R.some(r => { for (let k = 0; k < r.n; k += 4) if (Math.abs(r.x[k] - x) < 70 && Math.abs(r.z[k] - z) < 70) return true; return false; })) spots[i + 3] = ART.kirsche; let weg = H.wald.length > 0 && spots[i + 3] !== ART.moso && spots[i + 3] !== ART.farn && darin(H.wald, x, z); for (const r of R) { if (weg) break; for (let k = 0; k < r.n; k++) if (Math.abs(r.x[k] - x) < 9 && Math.abs(r.z[k] - z) < 9 && Math.hypot(r.x[k] - x, r.z[k] - z) < r.halb + (r.weit[k] < 60 ? 2.2 : .8)) { weg = true; break; } } if (!weg) for (let k = 0; k < SPOT; k++) out.push(spots[i + k]); } return out; }

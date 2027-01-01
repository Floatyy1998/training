// 3D-Welt, Berghänge: wo neben der Passstraße Felsbrocken, Blockschutt, Schneereste und Zwergsträucher liegen. Rechnet im Faden der Kacheln, ohne three.
// Ausgangspunkt ist die Strecke: Alle 8 m fallen einige Würfe neben sie, viele dicht am Rand, wenige weit oben am Hang. So kostet eine Kachel gleich viel, ob sie im Tal oder an 30 Kehren liegt.
// Blöcke liegen in Gruppen und an Hangfüßen, nicht gleichmäßig verstreut. Der Wurf hängt nur an der Nummer des Streckenpunkts: Jede Kachel nimmt, was in ihr liegt, und an der Grenze fehlt nichts und steht nichts doppelt.
import type { Tier } from './worldtier';

/** Werte je Brocken: x, y, z, Größe in Metern, Drehung, Art (0 bis 5 Fels, 6 Schnee), Richtung nach oben x, y, z, Ton 0 bis 1 */
export const BROCKEN = 10, SCHNEE = 6;
export type Streugrund = { P: { n: number; x: ArrayLike<number>; y: ArrayLike<number>; z: ArrayLike<number> }; half: number; tier: Tier; /** Grenzen der Kachel */ x0: number; x1: number; z0: number; z1: number; /** Baumgrenze in Metern */ baum: number; boden: (x: number, z: number) => number; /** Kein Weg, Haus, Wasser im Umkreis r (Meter) */ frei: (x: number, z: number, r: number) => boolean; /** Zeigt das Luftbild hier Grün? */ gruen: (x: number, z: number) => boolean; /** Süden der Erde */ sued?: boolean };
export type Pflanze = { x: number; y: number; z: number; art: 'alpenrose' | 'latsche' | 'grasbusch'; gross: number };

const wurf = (a: number, b: number) => { let h = Math.imul(a, 0x9E3779B1) ^ Math.imul(b, 0x85EBCA77); h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D); h ^= h >>> 12; h = Math.imul(h, 0x297A2D39); return ((h ^ h >>> 15) >>> 0) / 4294967296; };
const wolke = (x: number, z: number) => { const a = Math.floor(x), b = Math.floor(z), s = x - a, t = z - b, u = s * s * (3 - 2 * s), v = t * t * (3 - 2 * t), q = (i: number, k: number) => wurf(a + i, (b + k) * 7919 + 17); return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v; };
const stufe = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Würfe je 8 m und Weite in Metern */
const MENGE: Record<Tier, [number, number]> = { 0: [8, 90], 1: [15, 130], 2: [20, 170], 3: [26, 200] };

export function streue(g: Streugrund): { brocken: Float32Array; pflanzen: Pflanze[] } {
  const { P } = g, aus: number[] = [], pflanzen: Pflanze[] = [], [K, R] = MENGE[g.tier], rand = R + 20; let weg = 0, nr = -1;
  for (let i = 1; i < P.n - 1; i++) {
    weg += Math.hypot(P.x[i] - P.x[i - 1], P.z[i] - P.z[i - 1]); if (Math.floor(weg / 8) === nr) continue; nr = Math.floor(weg / 8);
    if (P.x[i] < g.x0 - rand || P.x[i] > g.x1 + rand || P.z[i] < g.z0 - rand || P.z[i] > g.z1 + rand) continue;
    let dx = P.x[i + 1] - P.x[i - 1], dz = P.z[i + 1] - P.z[i - 1]; const l = Math.hypot(dx, dz); if (l < 1e-6) continue; dx /= l; dz /= l;
    for (let k = 0; k < K; k++) {
      const w = (q: number) => wurf(nr * 64 + k, q), weit = w(1) ** 1.9 * R, seite = w(2) < .5 ? -1 : 1, ab = (g.half + 1.6 + weit) * seite, laengs = (w(3) - .5) * 8, x = P.x[i] - dz * ab + dx * laengs, z = P.z[i] + dx * ab + dz * laengs;
      if (x < g.x0 || x >= g.x1 || z < g.z0 || z >= g.z1) continue;
      const y = g.boden(x, z); /* Neben Tunneln und hohen Mauern passt der Boden nicht zur Straße: dort liegt nichts dicht am Rand */ if (weit < 12 && Math.abs(y - P.y[i]) > 2.5 + weit * 1.3) continue;
      const nx = (g.boden(x - 3, z) - g.boden(x + 3, z)) / 6, nz = (g.boden(x, z - 3) - g.boden(x, z + 3)) / 6, nl = Math.hypot(nx, 1, nz), up = 1 / nl; /* Steiler als etwa 44 Grad bleibt kein Block liegen */ if (up < .72) continue;
      const alp = stufe(-450, 250, y - g.baum), nest = wolke(x / 34, z / 34), gruen = g.gruen(x, z), r = w(4);
      // Schneereste: am Rand der Straße und in Mulden der Schattenseite, erst ab etwa 2400 m und nur stellenweise
      const schatten = (g.sued ? nz : -nz) / nl;
      if (weit < 26 && up > .8 && w(5) < .5 * stufe(2380, 2650, y) * stufe(.5, .72, wolke(x / 21 + 90, z / 21) + schatten * .5)) { const s = 1.6 + 4.2 * w(6); if (g.frei(x, z, s * .5 + .5)) aus.push(x, y - .04, z, s, Math.atan2(-dz, dx) + (w(7) - .5) * .5, SCHNEE, nx / nl, up, nz / nl, w(8)); continue; }
      const steil = stufe(.03, .16, 1 - up), dicht = (.12 + .95 * alp) * (.24 + .55 * steil + .55 * stufe(.45, .75, nest)) * (gruen ? .62 : 1.15);
      if (r < dicht) {
        // Viele kleine, wenige große. Große liegen nie am Rand
        const q = w(6), s = Math.min(.24 + .65 * q + 1.9 * q ** 9 + weit * .008, .35 + weit * .14) * (weit > 45 ? 1.35 : 1), wahl = Math.min(5, Math.floor(w(7) * 6)), /* Art 3 ist eine Platte: groß sähe sie aus wie ein Kasten */ art = wahl === 3 && s > .8 ? 1 : wahl, gr = art === 3 || art === 4 ? s * 1.35 : s; if (!g.frei(x, z, gr * .55 + .4)) continue;
        /* Der Block sinkt ein, am Hang tiefer: Talseitig darf keine Luft darunter sein */
        aus.push(x, y - gr * (.1 + .42 * Math.sqrt(1 - up * up)), z, gr, w(8) * 6.283, art, nx / nl, up, nz / nl, w(9)); continue; }
      // Zwergsträucher um die Baumgrenze: Alpenrosen und Latschen in Flecken, darüber nur noch Polster und Büschel
      const h = y - g.baum; if (!gruen && w(10) > .4 || weit > 75) continue; const fleck = wolke(x / 19 + 40, z / 19 + 11);
      if (h > -450 && h < 330 && r > .55 && fleck > .5) { if (g.frei(x, z, 1.3)) pflanzen.push({ x, y, z, art: h < 60 && w(11) < .3 && weit > 5 ? 'latsche' : 'alpenrose', gross: (.45 + .4 * w(12)) * (h > 100 ? .7 : 1) }); }
      else if (h > -300 && h < 650 && r > .7 && weit < 40 && g.frei(x, z, .7)) pflanzen.push({ x, y, z, art: 'grasbusch', gross: .4 + .3 * w(12) });
    }
  }
  return { brocken: Float32Array.from(aus), pflanzen };
}

/** Höhe, nach der sich die Pflanzenmischung richtet: Die Baumgrenze der Gegend (baumgrenze) und die Lage zählen, nicht nur der Breitengrad. Am Südhang steigt der Wald rund 90 m höher als am Nordhang. nz: Steigung nach Süden hin abfallend (1 wären 45 Grad) */
export const baumhoehe = (h: number, baum: number, breitengrenze: number, nz: number, sued = false): number => h + breitengrenze - baum - Math.max(-1, Math.min(1, (sued ? -nz : nz) * 2.2)) * 90;
/** Bergwald unter der Baumgrenze: Je näher sie kommt, desto mehr Lärchen und Kiefern (sie stehen auch für die Arve), Fichten bleiben zurück, Laubbäume noch früher. rel: Höhe über der Baumgrenze. arten: Nummern der Fichte, Tanne, Lärche, Kiefer */
export function bergwald(wood: [number, number][], rel: number, arten: { fichte: number; tanne: number; laerche: number; kiefer: number }): [number, number][] {
  const t = stufe(-550, -120, rel); if (t <= 0) return wood; const l = wood.map(([a, w]) => [a, w * (a === arten.fichte || a === arten.tanne ? 1 - .88 * t : a === arten.laerche ? 1 + 1.5 * t : a === arten.kiefer ? 1 : 1 - .95 * stufe(-850, -450, rel))] as [number, number]), summe = wood.reduce((s, q) => s + q[1], 0);
  if (!l.length) return l; for (const [a, k] of [[arten.laerche, .6], [arten.kiefer, .35]]) { const q = l.find(e => e[0] === a), soll = summe * k * t; if (q) q[1] = Math.max(q[1], soll); else l.push([a, soll]); } return l;
}

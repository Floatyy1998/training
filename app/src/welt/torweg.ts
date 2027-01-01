// 3D-Welt: die tausend Tore am Fushimi Inari in Kyoto. Der Weg läuft auf vier Kilometern durch Röhren aus roten Torii.
// Der Verlauf liegt hier fest, darum stehen die Tore auch auf hochgeladenen Strecken, die diesem Weg folgen. Modell: Bautyp senbon (vier Tore auf 2,4 m)
import { pose, type Path } from './worldgeo.ts';

export type Tor = { d: number; x: number; z: number; yaw: number };
const START: [number, number] = [34.96699, 135.77473];
/** Schritte des Wegs in hunderttausendstel Grad: Breite, Länge, Breite, Länge … (rund 20 m je Schritt) */
const WEG = '0 0 -14 13 -15 13 -14 14 -5 21 4 14 18 -2 3 10 -4 21 -5 21 -1 19 2 20 -8 20 -7 20 8 -23 8 -19 -4 -20 3 -20 5 -20 4 -22 15 -9 18 -2 17 -1 6 20 3 21 11 17 9 18 4 21 13 15 14 9 10 10 3 22 9 19 1 21 -3 22 -4 21 -4 20 9 19 14 13 9 17 9 15 17 2 18 1 17 -1 18 3 18 3 18 1 17 -5 18 -5 17 3 15 12 -5 18 -8 19 -7 21 -9 19 -9 19 -7 20 1 21 6 21 2 22 -14 12 -11 17 -8 19 -13 15 -17 4 -10 12 2 19 -5 20 -7 20 -11 18 -4 21 0 22 3 22 11 17 11 17 13 16 11 17 15 12 11 17 7 20 8 19 7 20 -1 21 -12 16 -13 15 -17 7 -17 8 -16 9 -14 14 -5 15 12 17 9 18 -16 9 -16 2 -13 2 -18 0 -15 13 -13 15 -13 15 -16 10 -18 4 -17 3 -18 1 -18 -2 -18 -4 -14 -12 -6 -20 7 -19 12 -16 5 -20 0 2 -6 19 -12 16 -5 20 6 20 15 11 17 4 18 1 18 -1 18 -3 17 -5 16 -10 13 -15 13 -15 15 -12 18 0 14 0 16 -5 14 -10 -10 -18 -12 -16 8 -15 13 -14 17 -9 17 -7 17 -8 12 -15 11 -17 1 -20 -8 -20 -8 -20 -7 -20 -12 -16 -14 -13 -12 -16 -12 -16 -11 -17 -10 -18 -3 -22 0 -22 5 -20 10 -18 8 -20 4 -21 -2 -19 11 -10 17 -5 13 -15 8 -20 11 -16 13 -13 -2 -22 -6 -20 -1 -22 8 -20 9 -19 9 -19 6 -20 8 -20 4 -18 -15 -10 -18 -3 -17 5 -18 5 -18 -1 -18 -3 -17 -3 -18 1 -18 0 -17 -4 -7 -16 -10 -16 -14 -13 -9 -19 6 -21 3 -21 3 -22 -2 -21 -6 -19 2 -22 -4 -21 -6 -20 1 -22 2 -21 -6 -20 -5 -21 -4 -22 2 -21 -11 -18 -13 -15';
/** Länge eines Stücks und so weit reicht die berühmte lückenlose Röhre am Anfang */
export const STUECK = 2.4; const DICHT = 105;
/** Abwechselnd Röhre (40 bis 70 m) und freies Stück (8 bis 25 m): Enden der Abschnitte entlang des Wegs */
const enden = (lang: number) => { const l = [DICHT]; let s = DICHT, k = 0; const z = () => { const v = Math.sin(++k * 127.1) * 43758.5453; return v - Math.floor(v); }; while (s < lang) { s += 8 + z() * 17; l.push(s); s += 40 + z() * 30; l.push(s); } return l; };

/** Wo stehen Tore über der Strecke? ort: Längen- und Breitengrad in Metern der Welt. half: halbe Breite des Wegs. Leer, wenn die Strecke nicht dort entlangführt */
export function tore(p: Path, ort: (lat: number, lon: number) => { x: number; z: number }, half: number, frei: (i: number) => boolean = () => true): Tor[] {
  const q = ort(...START); let nah = false; for (let i = 0; i < p.n && !nah; i += 8) nah = Math.hypot(p.x[i] - q.x, p.z[i] - q.z) < 2500; if (!nah) return [];
  const z = WEG.split(' ').map(Number), X: number[] = [], Z: number[] = [], S = [0]; let la = START[0], lo = START[1];
  for (let i = 0; i < z.length; i += 2) { la += z[i] * 1e-5; lo += z[i + 1] * 1e-5; const w = ort(la, lo); if (X.length) S.push(S[S.length - 1] + Math.hypot(w.x - X[X.length - 1], w.z - Z[Z.length - 1])); X.push(w.x); Z.push(w.z); }
  const grenzen = enden(S[S.length - 1]), tunnel = (s: number) => { const k = grenzen.findIndex(e => s < e); return k >= 0 && k % 2 === 0; }, out: Tor[] = [], /** Wo auf dem Weg schon Tore stehen, je halbes Stück die Streckenmeter */ steht = new Map<number, number>(), um = 2 * half + 2.2;
  /** Bogenlänge auf dem Weg, falls der Punkt höchstens 9 m daneben liegt, sonst -1. Hinauf und hinab ist es großteils derselbe Weg: es zählt immer der erste Durchgang, damit jedes Tor nur einmal steht */
  const stelle = (x: number, y: number) => {
    const da: [number, number][] = []; let best = 9;
    for (let i = 0; i + 1 < X.length; i++) { const ex = X[i + 1] - X[i], ez = Z[i + 1] - Z[i], l = ex * ex + ez * ez || 1, u = ((x - X[i]) * ex + (y - Z[i]) * ez) / l, t = Math.max(0, Math.min(1, u)), d = Math.hypot(x - X[i] - ex * t, y - Z[i] - ez * t); if (d >= 9 || i === 0 && u < 0 || i === X.length - 2 && u > 1) continue; da.push([d, S[i] + (S[i + 1] - S[i]) * t]); best = Math.min(best, d); }
    const erst = da.find(q => q[0] <= best + 2.5); if (!erst) return -1; let m = erst; for (const q of da) if (q[0] < m[0] && q[1] < erst[1] + 40) m = q; return m[1];
  };
  for (let d = STUECK / 2; d < p.total; d += STUECK) {
    const h = pose(p, d), s = stelle(h.x, h.z); if (s < 0 || !tunnel(s) || !frei(Math.round(d / p.step))) continue;
    // Treppenabsätze und Kuppen bleiben frei, sehr Steiles auch: Dort hingen die Pfosten in der Luft
    const vor = pose(p, Math.min(p.total, d + 6)), nach = pose(p, Math.max(0, d - 6)), auf = (vor.y - h.y) / 6, ab = (h.y - nach.y) / 6; if (s > DICHT && Math.abs(auf - ab) > .1 || Math.abs(h.slope) > .32) continue;
    // Läuft die Strecke dicht daneben noch einmal vorbei, stünden die Pfosten auf ihr. Auf demselben Weg zurück stehen die Tore schon
    const weit = (i: number) => i < 0 || i >= p.n ? 1e9 : Math.hypot(p.x[i] - h.x, p.z[i] - h.z); let eng = false; for (let i = 0; i < p.n && !eng; i++) { if (Math.abs(i * p.step - d) < 16) continue; const a = weit(i); eng = a > 1.6 && a < um && Math.abs(p.y[i] - h.y) < 4 && a <= weit(i - 1) && a <= weit(i + 1); } if (eng) continue;
    const b = Math.round(s / STUECK * 2); if ([-2, -1, 0, 1, 2].some(k => d - (steht.get(b + k) ?? d) > 16) || /* in Spitzkehren */ out.slice(-8).some(o => d - o.d > 3 && Math.hypot(o.x - h.x, o.z - h.z) < 2.2)) continue;
    steht.set(b, d); out.push({ d, x: h.x, z: h.z, yaw: Math.atan2(-h.hx, -h.hz) });
  }
  return out;
}

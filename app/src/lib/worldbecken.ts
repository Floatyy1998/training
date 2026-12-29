// Zierbecken in Parks und Gärten (Tuilerien, Luxembourg): niedriger Steinrand, das Wasser steht knapp darunter und über dem Boden daneben, das Gelände bleibt unberührt.
// Lage und Maß kommen aus den Fundstellen `brunnen` (models/typ/orte), Rechnung ohne three, läuft im Faden der Kacheln
import type { Sheet } from './worldroads';

export type Becken = { x: number; z: number; /** Boden am Rand */ y: number; /** Außenmaß längs und quer in Metern */ l: number; b: number; /** Richtung der Längsachse, x nach Osten, z nach Süden */ ax: number; az: number };
type P2 = [number, number];
/** Höhe und Breite des Rands, Wasserspiegel unter der Oberkante, so tief reicht die Mauer in den Boden */
export const RAND = { hoch: .46, breit: .7, wasser: .12, tief: 1.2 };
/** Zierbecken unter 5 m sind Trink- oder Schalenbrunnen, über 90 m Teiche der Karte */
export const istBecken = (l: number, b: number) => Math.min(l, b) >= 5 && Math.max(l, b) <= 90;

/** Umriss gegen den Uhrzeigersinn in der Ebene (längs, quer), je Kante ein Punkt. Große gleichseitige Becken sind Achtecke, kleine rund, längliche haben runde Enden */
export function umriss(l: number, b: number, fein: number): { p: P2; eckig: boolean }[] {
  const L = Math.max(l, b) / 2, B = Math.min(l, b) / 2; if (L < B * 1.25) { const acht = L > 25, n = acht ? 8 : fein, r = acht ? L / Math.cos(Math.PI / 8) : L; return Array.from({ length: n }, (_, i) => { const a = (i + .5) / n * Math.PI * 2; return { p: [Math.cos(a) * r, Math.sin(a) * r] as P2, eckig: acht }; }); }
  const n = Math.max(4, fein >> 1), out: { p: P2; eckig: boolean }[] = []; for (const s of [1, -1]) for (let i = 0; i <= n; i++) { const a = (i / n - .5) * Math.PI + (s < 0 ? Math.PI : 0); out.push({ p: [s * (L - B) + Math.cos(a) * B, Math.sin(a) * B], eckig: false }); } return out;
}
const kante = (a: P2, b: P2): P2 => { const x = b[0] - a[0], y = b[1] - a[1], s = Math.hypot(x, y) || 1; return [y / s, -x / s]; };
/** Umriss in der Welt, so weit nach außen gerückt */
export function ringVon(b: Becken, rand = 0): P2[] { const U = umriss(b.l + rand * 2, b.b + rand * 2, 24), [ax, az] = b.b > b.l ? [-b.az, b.ax] : [b.ax, b.az]; return U.map(({ p: [u, v] }) => [b.x + u * ax - v * az, b.z + u * az + v * ax]); }

export type Beckennetz = { rand: Sheet | null; wasser: { pos: Float32Array; norm: Float32Array; uv: Float32Array; idx: Uint32Array } | null };
/** origin: Bezugspunkt der Belagsbilder wie im Straßennetz. ton: Farbe des Steins */
export function beckenNetz(liste: Becken[], fein: number, origin: P2, mat = 7, ton: [number, number, number] = [1.05, 1, .9]): Beckennetz {
  if (!liste.length) return { rand: null, wasser: null };
  const pos: number[] = [], norm: number[] = [], uv: number[] = [], road: number[] = [], idx: number[] = [], wp: number[] = [], wi: number[] = [];
  for (const b of liste) { const U = umriss(b.l, b.b, fein), n = U.length, [ax, az] = b.b > b.l ? [-b.az, b.ax] : [b.ax, b.az], welt = (u: number, v: number): P2 => [b.x + u * ax - v * az, b.z + u * az + v * ax], top = b.y + RAND.hoch, wy = top - RAND.wasser;
    const N = U.map((_, i) => kante(U[i].p, U[(i + 1) % n].p)), /* innere Ecke: beide Kanten um die Randbreite nach innen */ innen = U.map(({ p }, i): P2 => { const a = N[(i + n - 1) % n], c = N[i], k = RAND.breit / Math.max(.3, 1 + a[0] * c[0] + a[1] * c[1]); return [p[0] - (a[0] + c[0]) * k, p[1] - (a[1] + c[1]) * k]; }), weich = (i: number, e: number): P2 => { if (U[i % n].eckig) return N[e]; const a = N[(i + n - 1) % n], c = N[i % n], s = Math.hypot(a[0] + c[0], a[1] + c[1]) || 1; return [(a[0] + c[0]) / s, (a[1] + c[1]) / s]; };
    let lang = 0; for (let i = 0; i < n; i++) { const k = (i + 1) % n, A = U[i].p, B = U[k].p, C = innen[i], D = innen[k], s = Math.hypot(B[0] - A[0], B[1] - A[1]), na = weich(i, i), nb = weich(i + 1, i);
      const streif = (p: [P2, number, P2, number][], /** quer in Metern */ q0: number, q1: number, oben: boolean, aus: number) => { const o = pos.length / 3; p.forEach(([pt, y, nn], j) => { const [x, z] = welt(pt[0], pt[1]); pos.push(x, y, z); if (oben) norm.push(0, 1, 0); else { const [mx, mz] = [nn[0] * ax - nn[1] * az, nn[0] * az + nn[1] * ax]; norm.push(mx * aus, 0, mz * aus); } uv.push(lang + (j === 1 || j === 2 ? s : 0), j > 1 ? q1 : q0); road.push(j > 1 ? 1 : 0, lang + (j === 1 || j === 2 ? s : 0), -1, 0); }); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
      streif([[A, b.y - RAND.tief, na, 0], [B, b.y - RAND.tief, nb, 0], [B, top, nb, 0], [A, top, na, 0]], 0, RAND.tief + RAND.hoch, false, 1);
      streif([[A, top, na, 0], [B, top, nb, 0], [D, top, nb, 0], [C, top, na, 0]], 0, RAND.breit, true, 1);
      streif([[C, top, na, 0], [D, top, nb, 0], [D, wy - .3, nb, 0], [C, wy - .3, na, 0]], 0, RAND.wasser + .3, false, -1); lang += s; }
    const m = wp.length / 3; wp.push(b.x, wy, b.z); for (const c of innen) { const [x, z] = welt(c[0], c[1]); wp.push(x, wy, z); } for (let i = 0; i < n; i++) { const p = m + 1 + i, q = m + 1 + (i + 1) % n, kreuz = (wp[p * 3 + 2] - b.z) * (wp[q * 3] - b.x) - (wp[p * 3] - b.x) * (wp[q * 3 + 2] - b.z); if (kreuz > 0) wi.push(m, p, q); else wi.push(m, q, p); } }
  const col = new Float32Array(pos.length); for (let i = 0; i < col.length; i++) col[i] = ton[i % 3]; const wn = new Float32Array(wp.length); for (let i = 1; i < wn.length; i += 3) wn[i] = 1; const wu = new Float32Array(wp.length / 3 * 2); for (let i = 0; i < wu.length / 2; i++) { wu[i * 2] = wp[i * 3] - origin[0]; wu[i * 2 + 1] = wp[i * 3 + 2] - origin[1]; }
  return { rand: { mat, kind: 2, pos: Float32Array.from(pos), norm: Float32Array.from(norm), uv: Float32Array.from(uv), road: Float32Array.from(road), col, idx: Uint32Array.from(idx) }, wasser: { pos: Float32Array.from(wp), norm: wn, uv: wu, idx: Uint32Array.from(wi) } };
}

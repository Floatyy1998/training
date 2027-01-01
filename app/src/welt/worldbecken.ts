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

/** Was um die Becken steht: grüne Stühle im Kreis wie in den Tuilerien, in der Mitte ein Wasserstrahl. Serienteile wie bei den Brücken: x, y, z, Drehung, Länge, Höhe, Neigung */
export function beckenKram(liste: Becken[], stufe: number, frei: (x: number, z: number) => boolean): { form: string; ton: [number, number, number]; lage: Float32Array }[] {
  const stuhl: number[] = [], liege: number[] = [], strahl: number[] = [], wuerfel = (n: number) => { let h = Math.imul(n ^ 0x9e3779b9, 0x85ebca6b); h = Math.imul(h ^ h >>> 13, 0xc2b2ae35); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
  for (const b of liste) { const r = Math.max(b.l, b.b) / 2; if (Math.min(b.l, b.b) < 10) continue; const h = Math.min(6.5, r * .32); strahl.push(b.x, b.y + RAND.hoch - RAND.wasser, b.z, 0, h / 6.5, h / 5.5, 0); if (!stufe) continue;
    const saat = Math.round(b.x * 7 + b.z * 13), R = ringVon(b, 2.1), n = R.length; let nr = 0; for (let i = 0; i < n; i++) { const [ax, az] = R[i], [cx, cz] = R[(i + 1) % n], l = Math.hypot(cx - ax, cz - az), k = Math.floor(l / 1.15); for (let q = 0; q < k; q++) { nr++; const u = wuerfel(saat + nr * 5); /* in Gruppen, dazwischen Lücken */ if (wuerfel(saat + (nr >> 2) * 977) > .74 || u > .9) continue; const t = (q + .5 + (wuerfel(saat + nr * 11) - .5) * .5) / k, aus = wuerfel(saat + nr * 17) * 2.6 - .6, x0 = ax + (cx - ax) * t, z0 = az + (cz - az) * t, d = Math.hypot(x0 - b.x, z0 - b.z), x = x0 + (x0 - b.x) / d * aus, z = z0 + (z0 - b.z) / d * aus; if (!frei(x, z)) continue; /* Blick zum Wasser, jeder etwas anders gerückt */ const w = Math.atan2(b.x - x, b.z - z) + (wuerfel(saat + nr * 23) - .5) * 1.5; (wuerfel(saat + nr * 29) < .4 ? liege : stuhl).push(x, b.y, z, w, 1, 1, 0); } } }
  return ([['parkstuhl', stuhl], ['parkliege', liege], ['strahl', strahl]] as const).filter(q => q[1].length).map(([form, l]) => ({ form, ton: [1, 1, 1], lage: Float32Array.from(l) }));
}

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

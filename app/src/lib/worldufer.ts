// 3D-Welt: Stadtufer an breiten Flüssen. Wo gleich hinter dem Ufer eine Hauptstraße oder eine Häuserzeile steht, hat ein Fluss in der Stadt eine senkrechte Kaimauer mit Uferweg am Wasser (Paris, Budapest).
// Wiesen in der Stadt (Dresden am Königsufer) und alles außerhalb behalten ihre Böschung. Läuft im Faden der Kacheln, nur Zahlen, ohne three
import { builder, type V3 } from './worldmesh.ts';
import type { Brueckenteile } from './worldbridgebau.ts';

const SM = (a: number, b: number, v: number) => { const q = Math.max(0, Math.min(1, (v - a) / (b - a))); return q * q * (3 - 2 * q); };
const mitteVon = (l: number[], t = .5) => l.length ? l.sort((a, b) => a - b)[Math.floor((l.length - 1) * t)] : NaN;
/** Straßen, die auf einem Kai laufen: Feldwege und Uferpfade zählen nicht */
const KAISTRASSE = /^(motorway|trunk|primary|secondary|tertiary)$/;
/** So nah steht am Kai eine Hauptstraße oder ein Haus */ const NAH = 45;

/** Wo hat der Fluss in dieser Kachel einen Kai? 0 bis 1 je Rasterpunkt, am Land und im Wasser bis 110 m um das Ufer. null: nirgends.
 *  Es zählen nur Flüsse ab etwa 55 m Breite, die durch die Kachel laufen, in einer dicht bebauten Stadt, und Ufer, an denen auf gut der Hälfte der Länge Straße oder Häuser nah am Wasser stehen */
export function kaifeld({ nass, G, zelle, xs, zs, stadt, ways, haeuser }: { nass: Uint8Array; G: number; zelle: number; xs: ArrayLike<number>; zs: ArrayLike<number>; /** wie dicht bebaut, 0 bis 1 */ stadt: (i: number) => number; ways: { cls: string; bridge?: boolean; tunnel?: boolean; pts: ArrayLike<number> }[]; /** Hausmitten x, z */ haeuser: ArrayLike<number> }): Float32Array | null {
  const innen = (i: number) => { const a = i % G; return a > 0 && a < G - 1 && i >= G && i < G * G - G; }, acht = [-1, 1, -G, G, -G - 1, -G + 1, G - 1, G + 1], weg = [1, 1, 1, 1, Math.SQRT2, Math.SQRT2, Math.SQRT2, Math.SQRT2];
  const fern = (quelle: (i: number) => boolean) => { const D = new Float32Array(G * G).fill(Infinity); for (let i = 0; i < G * G; i++) if (innen(i) && quelle(i)) D[i] = 0; for (let r = 0; r < 2; r++) for (const vor of [true, false]) for (let q = 0; q < G * G; q++) { const i = vor ? q : G * G - 1 - q; if (!innen(i)) continue; for (let k = 0; k < 8; k++) if (acht[k] < 0 === vor) D[i] = Math.min(D[i], D[i + acht[k]] + weg[k] * zelle); } return D; };
  // Breites Wasser wie in wasserstand (worldspiegel.ts), dazu lang: Teiche und Hafenbecken sind keine Flüsse
  const land = fern(i => !nass[i]), tief = Math.max(28, 1.9 * zelle), war = new Uint8Array(G * G), kern = new Uint8Array(G * G); let da = false;
  for (let s = 0; s < G * G; s++) { if (!innen(s) || war[s] || !nass[s] || land[s] < tief) continue; const c = [s]; war[s] = 1; let a0 = G, a1 = 0, b0 = G, b1 = 0, mitte = 0; for (let k = 0; k < c.length; k++) { const i = c[k]; mitte = Math.max(mitte, land[i]); const a = i % G, b = Math.floor(i / G); a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b); for (const o of acht) { const j = i + o; if (innen(j) && !war[j] && nass[j] && land[j] >= tief) { war[j] = 1; c.push(j); } } }
    /* Berührt er den Rand der Kachel, geht er dort weiter */ const rand = a0 < 4 || b0 < 4 || a1 > G - 5 || b1 > G - 5; /* Über 700 m breit ist es ein See, eine Bucht oder das Meer mit Strand */ if (mitte < 350 && Math.hypot(a1 - a0, b1 - b0) * zelle > (rand ? 150 : 600)) { for (const i of c) kern[i] = 1; da = true; } }
  if (!da) return null;
  const fluss = fern(i => !!kern[i]), am: number[] = []; for (let i = 0; i < G * G; i++) if (innen(i) && !nass[i] && land[i] === 0 && fluss[i] < tief + 2 * zelle && acht.some(o => nass[i + o])) am.push(i); if (!am.length) return null;
  // Was steht nah am Wasser? Straßen als Punkte alle 12 m und Hausmitten in einem Raster aus Feldern von NAH Metern
  const felder = new Map<string, number[]>(), rein = (x: number, z: number) => { const k = Math.floor(x / NAH) + ':' + Math.floor(z / NAH), l = felder.get(k); if (l) l.push(x, z); else felder.set(k, [x, z]); };
  for (const w of ways) if (KAISTRASSE.test(w.cls) && !w.bridge && !w.tunnel) for (let i = 0; i + 3 < w.pts.length; i += 2) { const ex = w.pts[i + 2] - w.pts[i], ez = w.pts[i + 3] - w.pts[i + 1], n = Math.max(1, Math.ceil(Math.hypot(ex, ez) / 12)); for (let k = 0; k < n; k++) rein(w.pts[i] + ex * k / n, w.pts[i + 1] + ez * k / n); }
  for (let i = 0; i + 1 < haeuser.length; i += 2) rein(haeuser[i], haeuser[i + 1]);
  const steht = (x: number, z: number) => { const a = Math.floor(x / NAH), b = Math.floor(z / NAH); for (let u = a - 1; u <= a + 1; u++) for (let v = b - 1; v <= b + 1; v++) { const l = felder.get(u + ':' + v); if (l) for (let i = 0; i < l.length; i += 2) if ((l[i] - x) ** 2 + (l[i + 1] - z) ** 2 < (NAH + zelle * .5) ** 2) return true; } return false; };
  // Dicht bebaut ist die Stadt, wenn irgendwo im Umkreis von 350 m die Häuser stehen, auch am anderen Ufer: Ein Park am Fluss ändert daran nichts
  const S = new Float32Array(G * G); for (let i = 0; i < G * G; i++) if (innen(i)) S[i] = stadt(i); for (let r = 0; r < 2; r++) for (const vor of [true, false]) for (let q = 0; q < G * G; q++) { const i = vor ? q : G * G - 1 - q; if (innen(i)) for (let k = 0; k < 8; k++) if (acht[k] < 0 === vor) S[i] = Math.max(S[i], S[i + acht[k]] - weg[k] * zelle / 350 * .5); }
  const stimme = am.map(i => steht(xs[i % G], zs[Math.floor(i / G)]) ? 1 : 0), K = new Float32Array(G * G), R = 110; let etwas = false; const orte = am.map(i => [xs[i % G], zs[Math.floor(i / G)]]);
  for (let i = 0; i < G * G; i++) { const a = i % G, b = Math.floor(i / G), x = xs[a], z = zs[b]; if (nass[i] ? /* Das nasse Raster ist gröber als der Umriss: Es reicht bis 13 m über die Mauer aufs Land */ land[i] > Math.max(3 * zelle, 36) : fluss[i] > tief + R + zelle) continue; let s = 0, g = 0; for (let k = 0; k < am.length; k++) { const d = Math.hypot(orte[k][0] - x, orte[k][1] - z); if (d > R + zelle) continue; const q = (1 - d / (R + zelle * 1.01)) ** 2; s += stimme[k] * q; g += q; } if (!g) continue; const v = SM(.35, .55, s / g) * SM(.1, .22, S[innen(i) ? i : Math.max(1, Math.min(G - 2, b)) * G + Math.max(1, Math.min(G - 2, a))]); if (v > .01) { K[i] = v; etwas = true; } }
  return etwas ? K : null;
}

/** Am Kai liegt die Stadt bis an die Mauer auf Straßenhöhe. Die Höhendaten verschmieren die Kante über 30 bis 80 m zu einem Hang: Hier zählt das Land weiter hinten. Gibt je Rasterpunkt die Höhe des Kais (NaN: keine Vorgabe) und die Meter bis zum Wasser zurück */
export function kaihoehe({ feld, land, nass, spiegel, G, zelle, grenzen = [2.2, 8] }: { feld: Float32Array; /** Höhe des Landes ohne Dächer */ land: (i: number) => number; nass: Uint8Array; /** Wasserspiegel, NaN wo keiner feststeht */ spiegel: ArrayLike<number>; G: number; zelle: number; /** siehe Kaistein */ grenzen?: [number, number] }): { hoch: Float32Array; weit: Float32Array } {
  const H = new Float32Array(G * G).fill(NaN), innen = (a: number, b: number) => a > 0 && b > 0 && a < G - 1 && b < G - 1, D = new Float32Array(G * G).fill(Infinity), W = new Float32Array(G * G).fill(NaN);
  for (let i = 0; i < G * G; i++) if (innen(i % G, Math.floor(i / G)) && nass[i] && isFinite(spiegel[i])) { D[i] = 0; W[i] = spiegel[i]; }
  for (let r = 0; r < 2; r++) for (const vor of [1, -1]) for (let q = 0; q < G * G; q++) { const i = vor > 0 ? q : G * G - 1 - q, a = i % G, b = Math.floor(i / G); if (!innen(a, b)) continue; for (const [o, d] of [[-1, 1], [-G, 1], [-G - 1, Math.SQRT2], [-G + 1, Math.SQRT2]]) { const j = i + o * vor; if (D[j] + d * zelle < D[i]) { D[i] = D[j] + d * zelle; W[i] = W[j]; } } }
  // Straßenhöhe: das Land 45 bis 110 m vom Wasser, auf derselben Seite. Nie mehr als ein paar Meter über dem Spiegel: Darüber ist es ein Hang und kein Kai
  const r = Math.ceil(120 / zelle), roh = new Float32Array(G * G).fill(NaN); for (let b = 1; b < G - 1; b++) for (let a = 1; a < G - 1; a++) { const i = b * G + a; if (!feld[i] || !isFinite(W[i]) || D[i] > 110) continue; const l: number[] = []; for (let v = Math.max(1, b - r); v <= Math.min(G - 2, b + r); v++) for (let u = Math.max(1, a - r); u <= Math.min(G - 2, a + r); u++) { const j = v * G + u; if (nass[j] || D[j] < 45 || D[j] > 110 || Math.hypot(u - a, v - b) * zelle > 120) continue; /* liegt Wasser dazwischen, ist es das andere Ufer */ let trocken = true; for (const t of [.3, .5, .7]) if (nass[Math.round(b + (v - b) * t) * G + Math.round(a + (u - a) * t)] && !nass[i]) trocken = false; if (trocken) l.push(land(j)); } if (l.length < 3) continue; roh[i] = Math.max(W[i] + grenzen[0], Math.min(W[i] + grenzen[1], mitteVon(l, .5))); }
  // Eine Kaimauer läuft über Straßenzüge gleich hoch: über gut 100 m gemittelt
  let q: Float32Array = roh; for (let lauf = Math.min(60, Math.ceil((90 / zelle) ** 2)); lauf > 0; lauf--) { const o = new Float32Array(G * G).fill(NaN); for (let b = 1; b < G - 1; b++) for (let a = 1; a < G - 1; a++) { const i = b * G + a; if (isNaN(q[i])) continue; let s = 0, c = 0; for (let v = b - 1; v <= b + 1; v++) for (let u = a - 1; u <= a + 1; u++) { const h = q[v * G + u]; if (!isNaN(h)) { s += h; c++; } } o[i] = s / c; } q = o; }
  for (let i = 0; i < G * G; i++) if (!isNaN(q[i])) H[i] = q[i]; return { hoch: H, weit: D };
}
/** Hebt das Land am Kai auf die Straßenhöhe, bis 60 m vom Wasser ganz, bis 110 m auslaufend. Gesenkt wird nichts. h: Höhe bisher, d: Meter bis zum Wasser */
export const aufKai = (h: number, kai: number, k: number, d: number) => isNaN(kai) || kai <= h ? h : h + (kai - h) * k * (1 - SM(60, 110, d));

/** Gleich an der Mauer liegt das Land genau auf der Höhe des Kais, sonst läuft ihre Oberkante in Wellen: bis 15 m vom Wasser ganz, bis 45 m auslaufend */
export const amKaiRand = (h: number, kai: number, k: number, d: number) => isNaN(kai) ? h : h + (kai - h) * k * (1 - SM(15, 45, d));

/** Der Umriss des Wassers mit weniger Punkten: Was weniger als eps Meter neben der Linie liegt, fällt weg. Anfang und Ende bleiben. Lange Seiten sind danach in Stücke bis lang Meter geteilt: Der Faden prüft je Stück nur die Mitte, und liegt dort ein Brückenpfeiler, fehlte sonst die Mauer auf der ganzen Länge. m: Meter je Einheit des Umrisses */
export function uferLinie(ring: { x: number; y: number }[], eps: number, m: number, lang = Infinity): { x: number; y: number }[] {
  if (!(eps > 0)) return ring; const teile = (l: { x: number; y: number }[]) => l.flatMap((p, i) => { const q = l[i + 1], n = q ? Math.ceil(Math.hypot(q.x - p.x, q.y - p.y) * m / lang) : 1; return n > 1 ? Array.from({ length: n }, (_, k) => k ? { x: p.x + (q.x - p.x) * k / n, y: p.y + (q.y - p.y) * k / n } : p) : [p]; }); if (ring.length < 5) return teile(ring); const e2 = (eps / m) ** 2, bleibt = new Uint8Array(ring.length), stapel: [number, number][] = []; let weit = 0; for (let i = 1; i < ring.length; i++) if (Math.hypot(ring[i].x - ring[0].x, ring[i].y - ring[0].y) > Math.hypot(ring[weit].x - ring[0].x, ring[weit].y - ring[0].y)) weit = i;
  bleibt[0] = bleibt[weit] = bleibt[ring.length - 1] = 1; stapel.push([0, weit], [weit, ring.length - 1]);
  while (stapel.length) { const [a, b] = stapel.pop()!, p = ring[a], q = ring[b], ex = q.x - p.x, ey = q.y - p.y, l2 = ex * ex + ey * ey; let d = 0, k = -1; for (let i = a + 1; i < b; i++) { const x = ring[i].x - p.x, y = ring[i].y - p.y, t = l2 ? Math.max(0, Math.min(1, (x * ex + y * ey) / l2)) : 0, e = (x - ex * t) ** 2 + (y - ey * t) ** 2; if (e > d) { d = e; k = i; } } if (k > 0 && d > e2) { bleibt[k] = 1; stapel.push([a, k], [k, b]); } }
  const out = ring.filter((_, i) => bleibt[i]); return teile(out.length > 3 ? out : ring);
}

export type Kaistein = { /** Mauer */ ton: V3; /** Deckstein und Brüstung */ hell: V3; /** Pflaster des Uferwegs */ pflaster: V3; /** Brüstung oben auf der Mauer, Meter. 0: keine */ bruest: number; /** Breite des Uferwegs unten am Wasser. 0: keiner */ weg: number; /** So viele Meter liegt der Kai über dem Spiegel: mindestens, höchstens */ hoch: [number, number] };
const STEIN: [number, number, number, number, Kaistein][] = [
  /* Paris: Kalkstein. Die Straße liegt gut sechs Meter über der Seine, davor der Uferweg */ [48.8, 48.9, 2.24, 2.42, { ton: [.6, .54, .43], hell: [.68, .62, .51], pflaster: [.4, .37, .32], bruest: .95, weg: 7, hoch: [6, 7.5] }],
  /* Budapest: heller, gelblicher Kalk, unten die Uferstraße */ [47.44, 47.56, 19, 19.1, { ton: [.5, .46, .38], hell: [.58, .54, .46], pflaster: [.36, .34, .31], bruest: 0, weg: 7, hoch: [2.2, 8] }],
];
/** Eigene Kaimauer dieser Stadt. null: Dort baut der Faden die Mauer wie an jedem Stadtufer, die Regel oben und die Höhe des Kais gelten trotzdem */
export const kaistein = (lat: number, lon: number): Kaistein | null => STEIN.find(q => lat > q[0] && lat < q[1] && lon > q[2] && lon < q[3])?.[4] ?? null;

/** Zahlen je Kante der Kaimauer: x0, oben0, z0, x1, oben1, z1, Spiegel0, Spiegel1, Richtung zum Wasser am Anfang und am Ende (x, z, an Ecken länger als 1), 1: davor ist Platz für den Uferweg, 1: hier steht eine Brüstung (nicht unter Brücken) */
export const KANTE = 14;
/** Baut die Kaimauern: Mauer aus Quadern mit Deckstein und Brüstung, davor am Wasser der Uferweg mit seiner eigenen niedrigen Mauer. Der Weg liegt auf dem Wasser vor der Kante der Karte, so bleibt an Land alles, wo es war */
export function kaimauer(kanten: ArrayLike<number>, s: Kaistein, stufe: number): Brueckenteile {
  const B = builder(), K = 3, n = kanten.length / KANTE, mal = (c: V3, f: number): V3 => [c[0] * f, c[1] * f, c[2] * f]; let lauf = 0;
  for (let e = 0; e < n; e++) { const o = e * KANTE, [x0, y0, z0, x1, y1, z1, w0, w1, ax, az, bx, bz, frei, oben] = Array.from({ length: KANTE }, (_, k) => kanten[o + k]), l = Math.hypot(x1 - x0, z1 - z0); if (l < .05) continue;
    const vor: V3 = [(ax + bx) / 2, 0, (az + bz) / 2], hin: V3 = [-vor[0], 0, -vor[2]], p = (q: 0 | 1, d: number, y: number): V3 => q ? [x1 + bx * d, y, z1 + bz * d] : [x0 + ax * d, y, z0 + az * d], u0 = lauf / K, u1 = (lauf + l) / K; lauf += l;
    const wand = (d: number, a0: number, a1: number, b0: number, b1: number, h: V3, c: V3) => { if (b0 - a0 < .01 && b1 - a1 < .01) return; B.face([p(0, d, a0), p(1, d, a1), p(1, d, b1), p(0, d, b0)], h, c, [[u0, a0 / K], [u1, a1 / K], [u1, b1 / K], [u0, b0 / K]]); }, platte = (d0: number, d1: number, h0: number, h1: number, c: V3) => B.face([p(0, d0, h0), p(1, d0, h1), p(1, d1, h1), p(0, d1, h0)], [0, 1, 0], c, [[u0, d0 / K], [u1, d0 / K], [u1, d1 / K], [u0, d1 / K]]);
    const mitWeg = frei > 0 && s.weg > 0 && Math.min(y0 - w0, y1 - w1) > 3.2, /* So hoch liegt der Uferweg über dem Wasser */ H = 1.1, nass = mal(s.ton, .42), fuss0 = mitWeg ? w0 + H - .1 : w0 - 1.3, fuss1 = mitWeg ? w1 + H - .1 : w1 - 1.3, grenz = (y: number, w: number) => Math.max(w - 1.3, Math.min(w + .45, y - .3));
    /* Deckstein und Brüstung */ const t = s.bruest, oben0 = y0 - .28, oben1 = y1 - .28; if (stufe > 0) { wand(.07, oben0, oben1, y0, y1, vor, s.hell); platte(-.45, .07, y0, y1, s.hell); } else platte(-.45, 0, y0, y1, s.hell); const wo0 = stufe > 0 ? oben0 : y0, wo1 = stufe > 0 ? oben1 : y1;
    if (t && oben && Math.min(y0 - w0, y1 - w1) > 2.5) { wand(0, y0, y1, y0 + t, y1 + t, vor, s.ton); wand(-.4, y0 - .05, y1 - .05, y0 + t, y1 + t, hin, s.ton); platte(-.44, .04, y0 + t, y1 + t, s.hell); }
    if (mitWeg) { wand(0, fuss0, fuss1, wo0, wo1, vor, s.ton); const b = s.weg; platte(-.02, b - .4, w0 + H, w1 + H, s.pflaster); platte(b - .4, b, w0 + H + .01, w1 + H + .01, s.hell); wand(b, w0 + .35, w1 + .35, w0 + H + .01, w1 + H + .01, vor, mal(s.ton, .85)); wand(b, w0 - 1.3, w1 - 1.3, w0 + .35, w1 + .35, vor, nass);
      /* Wo der Weg anfängt und aufhört, schließt eine Stirnwand mit einer Neigung wie eine Rampe */ const da = (k: number, i: 0 | 1) => { if (k < 0 || k >= n) return false; const j = k * KANTE, a = i ? [kanten[j], kanten[j + 2]] : [kanten[j + 3], kanten[j + 5]], q = i ? [x1, z1] : [x0, z0]; return Math.hypot(a[0] - q[0], a[1] - q[1]) < .1 && kanten[j + 12] > 0 && Math.min(kanten[j + 1] - kanten[j + 6], kanten[j + 4] - kanten[j + 7]) > 3.2; };
      for (const i of [0, 1] as const) if (!da(i ? e + 1 : e - 1, i)) { const w = i ? w1 : w0, k = i ? 1 : -1, h: V3 = [(x1 - x0) / l * k, 0, (z1 - z0) / l * k]; B.face([p(i, -.02, w - 1.3), p(i, b, w - 1.3), p(i, b, w + H), p(i, -.02, w + H)], h, mal(s.ton, .8), [[0, 0], [b / K, 0], [b / K, (H + 1.3) / K], [0, (H + 1.3) / K]]); } }
    else if (stufe > 0) { const g0 = grenz(wo0, w0), g1 = grenz(wo1, w1); wand(0, g0, g1, wo0, wo1, vor, s.ton); wand(0, fuss0, fuss1, g0, g1, vor, nass); } else wand(0, fuss0, fuss1, wo0, wo1, vor, s.ton); }
  return B.idx.length ? { teile: [{ stoff: 'quader', f: B.flat() }], saetze: [], tris: B.idx.length / 3 } : { teile: [], saetze: [], tris: 0 };
}

// Höhen der 3D-Welt: Dächer aus den Höhendaten nehmen, das Gelände an die Strecke anschließen und jedem Weg eine glaubhafte Steigung geben.
// Läuft im Faden der Kacheln und genauso in der Prüfung (scripts/strassen-hoehe.ts), ohne three. Alles, was am Rand einer Kachel gilt, hängt nur von Höhendaten und Strecke ab,
// nie von der Karte dieser einen Kachel: so passen Nachbarn ohne Naht zusammen
import type { Finder, Path } from './worldgeo.ts';
import type { Way } from './worldroads.ts';

export type Kachel = { /** Felder je Seite */ n: number; /** Kantenlänge in Metern */ size: number; /** Ort in Metern zu u, v (0 bis 1) */ X: (u: number) => number; Z: (v: number) => number };
const weich = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

/** Mittelwert im Quadrat mit r Feldern nach jeder Seite, über laufende Summen */
function kasten(q: Float32Array, G: number, r: number): Float32Array {
  if (r < 1) return q; let v = q; for (const [step, along] of [[1, G], [G, 1]]) { const o = new Float32Array(G * G), w = v; for (let k = 0; k < G; k++) { let s = 0, lo = 0, hi = -1; for (let i = 0; i < G; i++) { const a = Math.max(0, i - r), b = Math.min(G - 1, i + r); while (hi < b) s += w[k * along + ++hi * step]; while (lo < a) s -= w[k * along + lo++ * step]; o[k * along + i * step] = s / (b - a + 1); } } v = o; } return v;
}
/** Kleinster oder größter Wert im Quadrat mit r Feldern nach jeder Seite */
function zug(q: Float32Array, G: number, r: number, least: boolean): Float32Array {
  let v = q; const Q = new Int32Array(G), z = least ? 1 : -1; for (const [step, along] of [[1, G], [G, 1]]) { const o = new Float32Array(G * G), w = v; for (let k = 0; k < G; k++) { let h = 0, t = 0; for (let i = 0, j = 0; i < G; i++) { for (; j < G && j <= i + r; j++) { const x = w[k * along + j * step] * z; while (t > h && w[k * along + Q[t - 1] * step] * z >= x) t--; Q[t++] = j; } while (Q[h] < i - r) h++; o[k * along + i * step] = w[k * along + Q[h] * step]; } } v = o; } return v;
}

/** So weit über die Kachel hinaus werden Höhendaten gebraucht, in Metern */
export const umkreis = (size: number) => Math.min(1250, size * .92);
/** Weiter als so viele Meter reicht der Einfluss der Strecke nicht */
const WEIT = 480;

/** Nimmt Dächer aus Höhendaten im Quadrat mit g Feldern je Seite, cell Meter je Feld. B: das Gelände ohne alles, was schmaler ist als gut 200 m. rau: wie sehr es an einer Stelle zappelt, 0 bis 1, so viel zählt dort B statt A.
 *  Erst das Zappeln mitteln, dann abtragen, dann glätten. Was im Mittel über einige hundert Meter dabei verloren geht, kommt gleichmäßig zurück */
export function ohneDaecher(A: Float32Array, g: number, cell: number) {
  const feld = (r: number) => Math.max(1, Math.round(r / cell)), glatt = (q: Float32Array, r: number, mal = 3) => { let v = q; for (let i = 0; i < mal; i++) v = kasten(v, g, feld(r)); return v; };
  const vor = glatt(A, 20, 2), auf = zug(zug(vor, g, feld(105), true), g, feld(105), false), B0 = glatt(auf, 48), rest = glatt(Float32Array.from(vor, (h, i) => h - B0[i]), 105), B = Float32Array.from(B0, (h, i) => h + rest[i]);
  // Wie sehr zappeln die Daten hier, und wie steil ist es im Großen?
  const G60 = glatt(A, 40), lage = kasten(Float32Array.from(A, (h, i) => (h - G60[i]) ** 2), g, feld(80)), rau = (i: number) => { const sx = (G60[i + 1] - G60[i - 1]) / 2 / cell, sz = (G60[i + g] - G60[i - g]) / 2 / cell; return weich(1.2, 3, Math.sqrt(Math.max(0, lage[i]))) * (1 - weich(.2, .38, Math.hypot(sx, sz))); };
  return { B, rau, glatt };
}
/** Geländehöhen im Raster der Kachel mit einem Ring Rand, (n + 3) x (n + 3).
 *  roh: Höhendaten an der Stelle u, v, auch außerhalb der Kachel. dicht: wie eng es bebaut ist, 0 bis 1.
 *  In dichter Stadt messen die Höhendaten Dächer mit und zappeln um zehn Meter und mehr. Dort zählt nur, was breiter ist als ein paar Häuserblöcke; Hügel und gleichmäßige Hänge bleiben. */
export function gelaende(T: Kachel, roh: (u: number, v: number) => number, dicht: (u: number, v: number) => number, path: Path | null) {
  const { n, size, X, Z } = T, cell = size / n, m = Math.floor(umkreis(size) / cell) - 1, g = n + 1 + 2 * m, G = n + 3, A = new Float32Array(g * g);
  for (let b = 0; b < g; b++) for (let a = 0; a < g; a++) A[b * g + a] = roh((a - m) / n, (b - m) / n);
  // Am Kachelrand entscheidet nur, wie sehr die Daten zappeln, denn die Karte des Nachbarn kennt hier niemand
  const { B, rau, glatt } = ohneDaecher(A, g, cell);
  const w = new Float32Array(G * G), hs = new Float32Array(G * G), an = (a: number, b: number) => (b - 1 + m) * g + a - 1 + m;
  for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { const innen = weich(0, 5, Math.min(a - 1, b - 1, G - 2 - a, G - 2 - b)), d = innen > 0 ? weich(.16, .5, dicht((a - 1) / n, (b - 1) / n)) : 0, r = innen < 1 ? rau(an(a, b)) : 0; w[b * G + a] = r + (d - r) * innen; }
  const versatz = path ? anschluss(T, path, [A, B], g, m) : null;
  for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { const i = b * G + a, k = an(a, b); hs[i] = A[k] + (B[k] - A[k]) * w[i]; }
  /** So viel höher oder tiefer liegt das Gelände, damit es zur Strecke passt. Nur für Land */
  const dazu = versatz ? Float32Array.from(hs, (_, i) => { const x = versatz(X((i % G - 1) / n), Z((Math.floor(i / G) - 1) / n)); return x[0] + (x[1] - x[0]) * w[i]; }) : new Float32Array(G * G);
  // Wie steil ist es hier im Großen, über etwa 80 m? So steil darf dann auch ein Weg sein
  const gross = new Float32Array(G * G), H8 = glatt(A, 26, 2), B8 = glatt(B, 26, 1); for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { const i = b * G + a, k = an(a, b); gross[i] = H8[k] + (B8[k] - H8[k]) * w[i]; }
  return { hs, dazu, gross, stadt: w, /** dasselbe an jeder Stelle, auch neben der Kachel: für den Fels */ versatz };
}
/** Strecke und Höhendaten liegen auch nach dem Angleichen im Großen noch um ein paar Meter auseinander. Statt einer Böschung an der Strecke verschiebt sich das Gelände rundum weich mit, um so weiter hinaus, je größer der Unterschied ist */
function anschluss({ n, X, Z }: Kachel, P: Path, F: Float32Array[], g: number, m: number) {
  const x0 = X(0), z0 = Z(0), dx = (X(1) - x0) / n, dz = (Z(1) - z0) / n, an = (q: Float32Array, x: number, z: number) => { const fx = (x - x0) / dx + m, fz = (z - z0) / dz + m, a = Math.floor(fx), b = Math.floor(fz); if (a < 0 || b < 0 || a >= g - 1 || b >= g - 1) return NaN; const s = fx - a, t = fz - b, i = b * g + a; return (q[i] * (1 - s) + q[i + 1] * s) * (1 - t) + (q[i + g] * (1 - s) + q[i + g + 1] * s) * t; };
  const r = Math.max(1, Math.round(75 / P.step)), jede = Math.max(1, Math.round(15 / P.step)), pts: number[] = [], xa = X(-m / n), xb = X(1 + m / n), za = Z(-m / n), zb = Z(1 + m / n), roh = F.map(() => new Float64Array(P.n).fill(NaN));
  for (let i = 0; i < P.n; i++) if (P.x[i] > xa && P.x[i] < xb && P.z[i] > za && P.z[i] < zb) F.forEach((q, k) => { roh[k][i] = P.y[i] - .16 - an(q, P.x[i], P.z[i]); });
  for (let i = 0; i < P.n; i += jede) { if (isNaN(roh[0][i])) continue; const s = F.map(() => 0); let c = 0; for (let k = Math.max(0, i - r); k <= Math.min(P.n - 1, i + r); k++) if (!isNaN(roh[0][k])) { const g2 = 1 - Math.abs(k - i) / (r + 1); c += g2; for (let q = 0; q < F.length; q++) s[q] += roh[q][k] * g2; } pts.push(P.x[i], P.z[i], s[0] / c, s[1] / c); }
  const C = 120, grid = new Map<number, number[]>(), key = (a: number, b: number) => (a + 32768) * 65536 + b + 32768; for (let i = 0; i < pts.length; i += 4) { const k = key(Math.floor(pts[i] / C), Math.floor(pts[i + 1] / C)), l = grid.get(k); if (l) l.push(i); else grid.set(k, [i]); }
  return (x: number, z: number): [number, number] => {
    let s0 = 0, s1 = 0, w0 = 0, w1 = 0, nah = WEIT * WEIT; const a = Math.floor(x / C), b = Math.floor(z / C), q = Math.ceil(WEIT / C);
    for (let u = a - q; u <= a + q; u++) for (let v = b - q; v <= b + q; v++) for (const i of grid.get(key(u, v)) ?? []) { const d2 = (pts[i] - x) ** 2 + (pts[i + 1] - z) ** 2; if (d2 >= WEIT * WEIT) continue; if (d2 < nah) nah = d2; const k = (1 - d2 / (WEIT * WEIT)) ** 2 / (d2 + 900) ** 2, k0 = k * (1.0001 - weich(9, 18, Math.abs(pts[i + 2]))), k1 = k * (1.0001 - weich(9, 18, Math.abs(pts[i + 3]))); s0 += k0 * pts[i + 2]; w0 += k0; s1 += k1 * pts[i + 3]; w1 += k1; }
    if (!w0) return [0, 0]; const d = Math.sqrt(nah), aus = (o: number) => o * (1 - weich(30, Math.min(WEIT, 150 + Math.abs(o) * 45), d)); return [aus(s0 / w0), aus(s1 / w1)];
  };
}

/** Geländehöhe nahe der Strecke: bis r0 knapp unter ihr, in der Stadt praktisch auf gleicher Höhe (dort schließt Pflaster an), dann weich zurück zum Gelände. Die ersten 4 m Unterschied laufen weit aus, das sind meist Fehler der Daten, der Rest endet nah.
 *  Liegen zwei Stücke der Strecke ähnlich nah, etwa in einer Kehre, zählen beide: sonst stünde auf der Mittellinie dazwischen eine Stufe */
export function anStrecke(P: Path, find: Finder, r0: number) {
  const C = 40, W = r0 + 245, grid = new Map<number, number[]>(), key = (a: number, b: number) => (a + 32768) * 65536 + b + 32768; for (let i = 0; i < P.n; i++) { const k = key(Math.floor(P.x[i] / C), Math.floor(P.z[i] / C)), l = grid.get(k); if (l) l.push(i); else grid.set(k, [i]); }
  return (x: number, z: number, boden: number, /** 0 Land, 1 dichte Stadt */ stadt: number) => { const q = find(x, z, W); if (!q) return boden; const d = q.dist, R = d * 1.3 + 4, a0 = Math.floor((x - R) / C), a1 = Math.floor((x + R) / C), b0 = Math.floor((z - R) / C), b1 = Math.floor((z + R) / C); let s = 0, w = 0;
    for (let u = a0; u <= a1; u++) for (let v = b0; v <= b1; v++) for (const i of grid.get(key(u, v)) ?? []) { const e = Math.hypot(P.x[i] - x, P.z[i] - z); if (e >= R) continue; const k = ((R - e) / (R - d)) ** 3; s += P.y[i] * k; w += k; }
    const weg = s / w - .16 + .11 * stadt, h = boden - weg, /* Fällt das Land neben der Strecke tief ab (Preikestolen, Steilküste), bricht es gleich ab statt sanft */ nah = weich(r0, r0 + 45 - 31 * weich(14, 45, -h) * (1 - stadt), d), weit = weich(r0, W, d); /* Der kleine Anteil (bis 4 m) läuft weit aus, alles darüber endet nah. Beide wachsen nie schneller als das Gelände: Das frühere Umschalten zwischen den Reichweiten bei 4 bis 10 m machte aus 7 m Unterschied je Feld bis zu 12 m, eine Stufe quer zum Hang 55 bis 75 m neben der Strecke */ const kl = Math.max(-4, Math.min(4, h)); return weg + kl * weit + (h - kl) * nah; };
}

/** Größte Steigung je Art und größte Änderung der Steigung auf 10 m. Treppen zählen nicht, Brücken auch nicht */
export function grenzen(w: Way): [steigung: number, knick: number, quer: number, halb: number] | null {
  if (w.bridge || w.area || w.sub === 'steps') return null;
  switch (w.cls) {
    case 'motorway': return w.ramp ? [.07, .02, .07, 5] : [.05, .012, .06, 8]; case 'trunk': return [.06, .016, .06, 6]; case 'rail': case 'transit': return [.045, .012, .06, 3];
    case 'primary': case 'secondary': case 'busway': return [.08, .025, .07, 6]; case 'tertiary': return [.09, .03, .08, 5]; case 'minor': return [.13, .04, .1, 4]; case 'service': case 'raceway': return [.14, .05, .12, 3];
    case 'track': return [.18, .07, .2, 2]; case 'path': return w.sub === 'pedestrian' ? [.12, .045, .1, 4] : [.2, .08, .3, 1.5]; default: return null;
  }
}
/** Tiefer als so viele Meter wird für einen Weg nicht eingeschnitten und nicht höher aufgeschüttet */
const MEHR = 9;
export type Strassenhoehen = { T: Kachel; hs: Float32Array; /** Gelände im Großen, dessen Steigung ein Weg haben darf */ gross: Float32Array; ways: Way[]; /** Beweglichkeit je Rasterpunkt: 0 fest (Strecke, Wasser, Baugrund), 1 frei */ frei: Float32Array };
/** Gibt jedem Weg eine glaubhafte Steigung, indem sich das Gelände unter ihm bewegt: Einschnitt und Damm mit weicher Schulter. Kreuzungen passen von selbst, weil es nur eine Höhe je Stelle gibt. Verändert hs */
export function strassenHoehen({ T, hs, gross, ways, frei }: Strassenhoehen) {
  const { n, X, Z } = T, G = n + 3, x0 = X(0), z0 = Z(0), dx = (X(1) - x0) / n, dz = (Z(1) - z0) / n, S = 9, m = frei.slice(), vorher = hs.slice(); for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) if (Math.min(a, b, G - 1 - a, G - 1 - b) <= 1) m[b * G + a] = 0;
  // Proben entlang der Wege: linke obere Ecke des Felds und Lage darin. Bedingungen: höchstens so viel Unterschied zwischen zwei Proben (r) oder höchstens so viel Knick über drei
  const I: number[] = [], U: number[] = [], V: number[] = [], A: number[] = [], B: number[] = [], R: number[] = [], /** 1: Querneigung einer Fahrbahn */ Q: number[] = [], K1: number[] = [], K2: number[] = [], K3: number[] = [], KR: number[] = [], unter = new Uint8Array(G * G);
  const probe = (x: number, z: number) => { const fx = (x - x0) / dx + 1, fz = (z - z0) / dz + 1, a = Math.floor(fx), b = Math.floor(fz); if (a < 1 || b < 1 || a > n || b > n) return -1; const i = b * G + a; I.push(i); U.push(fx - a); V.push(fz - b); return I.length - 1; };
  const hoch = (h: Float32Array, k: number) => { const i = I[k], u = U[k], v = V[k]; return (h[i] * (1 - u) + h[i + 1] * u) * (1 - v) + (h[i + G] * (1 - u) + h[i + G + 1] * u) * v; };
  for (const w of ways) { const g = grenzen(w); if (!g) continue; const [steil, knick, quer, halb] = g, eigen: number[] = [], weg: number[] = []; let d = 0;
    const P = w.pts; let L = 0; for (let i = 0; i + 3 < P.length; i += 2) L += Math.hypot(P[i + 2] - P[i], P[i + 3] - P[i + 1]); if (L < 2) continue; const teile = Math.max(1, Math.round(L / S)), s = L / teile; let naechste = 0;
    for (let i = 0; i + 3 < P.length; i += 2) { const ex = P[i + 2] - P[i], ez = P[i + 3] - P[i + 1], l = Math.hypot(ex, ez) || 1e-9; while (naechste <= d + l + 1e-6 && eigen.length <= teile) { const t = Math.max(0, Math.min(1, (naechste - d) / l)), x = P[i] + ex * t, z = P[i + 1] + ez * t; eigen.push(probe(x, z)); weg.push(naechste); naechste += s;
        if (halb >= 3 && eigen.length % 2) { const nx = -ez / l * halb, nz = ex / l * halb, q1 = probe(x + nx, z + nz), q2 = probe(x - nx, z - nz); if (q1 >= 0 && q2 >= 0) { A.push(q1); B.push(q2); R.push(quer * 2 * halb); Q.push(1); } } } d += l; }
    // So steil, wie das Gelände im Großen entlang des Wegs wirklich ist, darf er immer sein
    const hang = eigen.map((_, k) => { const a = Math.max(0, k - 4), b = Math.min(eigen.length - 1, k + 4); if (b <= a || eigen[a] < 0 || eigen[b] < 0) return 0; return Math.abs(hoch(gross, eigen[b]) - hoch(gross, eigen[a])) / (weg[b] - weg[a]); });
    for (let k = 1; k < eigen.length; k++) { const a = eigen[k - 1], b = eigen[k]; if (a < 0 || b < 0) continue; const darf = Math.max(steil, Math.min(w.cls === 'path' && w.sub !== 'pedestrian' ? .9 : .42, Math.max(hang[k], hang[k - 1]) * 1.08)); A.push(a); B.push(b); R.push(darf * s); Q.push(0); if (k > 1 && eigen[k - 2] >= 0) { K1.push(eigen[k - 2]); K2.push(a); K3.push(b); KR.push(Math.max(knick, darf * .22) * s * s / 10); } }
  }
  if (!I.length) return hs; for (const i of I) unter[i] = unter[i + 1] = unter[i + G] = unter[i + G + 1] = 1;
  // Vom Anfang an gegeneinander ausgleichen, abwechselnd vorwärts und rückwärts. Drei Dinge halten den Ausgleich davon ab, einzelne Ecken hochzutreiben (Florenz, Piazzale Michelangelo: Schachbrett aus Spitzen und Löchern bis 9 m,
  // obwohl jede Bedingung dort nur um Zentimeter verletzt war):
  // 1. Eine Bedingung hebt oder senkt nie einzelne Ecken, sondern eine weiche Kuppe: die vier Ecken ihres Felds, mit 1-2-1 auf die Nachbarn verteilt (4 x 4 Ecken je Probe)
  const ecke = new Int32Array(48), anteil = new Float64Array(48), zug = new Float64Array(48), platz = new Int32Array(G * G); let c = 0;
  const nimm = (k: number, f: number) => { const i = I[k], u = U[k], v = V[k]; for (let r = 0; r < 4; r++) { const bv = r === 1 ? 1 - v : r === 2 ? v : 0, wv = (r === 0 ? 1 - v : r === 1 ? 2 - v : r === 2 ? 1 + v : v) / 4; for (let p = 0; p < 4; p++) { const bu = p === 1 ? 1 - u : p === 2 ? u : 0, wu = (p === 0 ? 1 - u : p === 1 ? 2 - u : p === 2 ? 1 + u : u) / 4, e = i + p - 1 + (r - 1) * G; let j = platz[e]; if (j >= c || ecke[j] !== e) { j = c++; ecke[j] = e; anteil[j] = zug[j] = 0; platz[e] = j; } zug[j] += f * wu * wv; anteil[j] += f * bu * bv; } } };
  // 2. Jede Bedingung gibt bei jedem Schritt ein Stück nach (nach), statt alles vom Gelände zu verlangen. Bedingungen, die sich widersprechen (Steigung gegen Querneigung gegen Knick am Knoten mehrerer Wege, zwei Kehren übereinander, Weg neben
  //    festem Boden), schoben sonst Lauf für Lauf dieselben Ecken weiter gegeneinander, bis die Grenze von 9 m erreicht war. Die Querneigung einer Fahrbahn gibt am wenigsten nach: Die sieht man
  const nachA = new Float32Array(A.length), nachK = new Float32Array(K1.length), WEICH = .06, WEICHQ = .02, WEICHK = .2;
  /** Verschiebt das Gelände und meldet, wie viel die Bedingung selbst nachgibt. -1: nichts beweglich */
  const loese = (zuviel: number, weich: number) => { let q = 0, voll = 0; for (let j = 0; j < c; j++) { const t = anteil[j] * zug[j]; voll += t; q += t * m[ecke[j]]; } if (q < 1e-4) return -1; const nenner = q + weich * voll, l = zuviel / nenner;
    for (let j = 0; j < c; j++) { const e = ecke[j], h = hs[e] - l * zug[j] * m[e], v = vorher[e]; hs[e] = h > v + MEHR ? v + MEHR : h < v - MEHR ? v - MEHR : h; } return Math.abs(zuviel) * weich * voll / nenner; };
  // 3. Dritte Bedingung, ohne Nachgeben: Keine Ecke steht nach allen Seiten über ihre Nachbarn hinaus (Spitze) oder liegt nach allen Seiten darunter (Loch). Gemessen auf den vier Linien durch die Ecke (längs, quer, beide Schrägen) gegen das Mittel
  //    der zwei Gegenüber; erlaubt ist ein Meter oder was das Gelände dort schon vorher hatte. So sieht ein Einschnitt oder Damm nie aus: Der hat entlang des Wegs Nachbarn auf gleicher Höhe. Die Wege richten sich danach, nicht umgekehrt
  const SPITZ = 1, LIN = [1, G, G + 1, G - 1], mass = (h: Float32Array, i: number) => { let auf = Infinity, ab = Infinity; for (let q = 0; q < 4; q++) { const o = LIN[q], t = h[i] - (h[i + o] + h[i - o]) / 2; if (t < auf) auf = t; if (-t < ab) ab = -t; } return auf > 0 ? auf : ab > 0 ? -ab : 0; };
  let rund: number[] = []; /** Ecken, an denen die dritte Bedingung geprüft wird: alles, was sich bewegt haben kann, und die Nachbarn */ const merke = (wo: (i: number) => boolean) => { rund = []; for (let b = 2; b < G - 2; b++) for (let a = 2; a < G - 2; a++) { const i = b * G + a; if (wo(i) || wo(i - 1) || wo(i + 1) || wo(i - G) || wo(i + G) || wo(i - G - 1) || wo(i - G + 1) || wo(i + G - 1) || wo(i + G + 1)) rund.push(i); } };
  const alt = new Float32Array(G * G).fill(NaN), ecken = () => { let groesst = 0; for (let q = 0; q < rund.length; q++) { const i = rund[q], s = mass(hs, i); if (s < SPITZ && s > -SPITZ) continue; if (isNaN(alt[i])) alt[i] = mass(vorher, i); const zu = s > 0 ? s - Math.max(SPITZ, alt[i]) : -s - Math.max(SPITZ, -alt[i]); if (zu <= 0) continue; groesst = Math.max(groesst, zu);
      if (m[i] > 0) { hs[i] -= zu * Math.sign(s); continue; } /* Die Ecke selbst ist fest (Strecke, Wasser, Rand): dann kommen ihr die zwei Gegenüber der Linie entgegen, auf der sie am wenigsten übersteht */ let o = 0, klein = Infinity; for (let k = 0; k < 4; k++) { const t = Math.abs(hs[i] - (hs[i + LIN[k]] + hs[i - LIN[k]]) / 2); if (t < klein && (m[i + LIN[k]] > 0 || m[i - LIN[k]] > 0)) { klein = t; o = LIN[k]; } } if (!o) continue; const beide = m[i + o] > 0 && m[i - o] > 0, hub = zu * Math.sign(s) * (beide ? 1 : 2); if (m[i + o] > 0) hs[i + o] += hub; if (m[i - o] > 0) hs[i - o] += hub; } return groesst; };
  merke(i => unter[i] === 1);
  const LAUF = 90; for (let lauf = 0; lauf < LAUF; lauf++) { let offen = 0; const vor = lauf % 2 === 0;
    for (let q = 0; q < K1.length; q++) { const k = vor ? q : K1.length - 1 - q, v = hoch(hs, K1[k]) - 2 * hoch(hs, K2[k]) + hoch(hs, K3[k]), z = Math.abs(v) - KR[k] - nachK[k]; if (z <= 0) continue; c = 0; nimm(K1[k], 1); nimm(K2[k], -2); nimm(K3[k], 1); const g = loese(z * Math.sign(v), WEICHK); if (g < 0) KR[k] = Infinity; else nachK[k] += g; }
    for (let q = 0; q < A.length; q++) { const k = vor ? q : A.length - 1 - q, v = hoch(hs, B[k]) - hoch(hs, A[k]), z = Math.abs(v) - R[k] - nachA[k]; if (z <= 0) continue; c = 0; nimm(B[k], 1); nimm(A[k], -1); const g = loese(z * Math.sign(v), Q[k] ? WEICHQ : WEICH); if (g < 0) R[k] = Infinity; else { nachA[k] += g; offen = Math.max(offen, z); } }
    ecken(); if (offen < .03 && lauf > 8) break; }
  // Schulter: was sich unter den Wegen bewegt hat, zieht das Gelände daneben weich mit
  const d = Float32Array.from(hs, (h, i) => h - vorher[i]); for (let lauf = 0; lauf < 7; lauf++) { const was = d.slice(); for (let b = 2; b < G - 2; b++) for (let a = 2; a < G - 2; a++) { const i = b * G + a; if (unter[i] || m[i] === 0) continue; d[i] = (was[i - 1] + was[i + 1] + was[i - G] + was[i + G]) / 4 * .93 * m[i]; } } for (let i = 0; i < G * G; i++) if (!unter[i] && m[i] > 0) hs[i] = vorher[i] + d[i];
  // Die Schulter hat Ecken neben den Wegen bewegt: die dritte Bedingung gilt auch dort
  merke(i => hs[i] !== vorher[i]); for (let lauf = 0; lauf < 40 && ecken() > .02; lauf++);
  return hs;
}

/** Punkte des Rasters, die fest bleiben: rund um die Strecke, so weit das Gelände dort genau auf ihrer Höhe liegt */
export function festAn(T: Kachel, find: Finder | null, r0: number, frei: Float32Array) { const { n, X, Z } = T, G = n + 3; if (find) for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { const q = find(X((a - 1) / n), Z((b - 1) / n), r0 + 1); if (q && q.dist <= r0) frei[b * G + a] = 0; } return frei; }

/** Spiegel eines stehenden Gewässers: Seen und Teiche sind in den Höhendaten schon eben. Liegt mindestens die Hälfte der Fläche auf einer Höhe (±0,8 m), gilt diese, auch wenn der Rand am Abfluss tiefer reicht. Sonst NaN, dann fließt das Wasser */
export function stillHoehe(h: number[]): number { if (h.length < 4) return NaN; const s = h.slice().sort((a, b) => a - b); let beste = 0, von = 0; for (let a = 0, b = 0; b < s.length; b++) { while (s[b] - s[a] > 1.6) a++; if (b - a + 1 > beste) { beste = b - a + 1; von = a; } } return beste >= s.length * .5 ? s[von + (beste >> 1)] : NaN; }
/** Wasser klettert keine Wand hinauf. In engen Schluchten liegen Karte und Höhendaten ein paar Meter auseinander, dann steht ein Teil des Flusses auf dem Felshang (Machu Picchu: 90 m). Ein solcher Buckel ist höher als alles
 *  Wasser, das zum Rand der Kachel führt, und steiler als jeder Fluss: Er kommt auf dessen Höhe herunter. Wasserfälle und Flüsse im Gefälle bleiben. Gibt die Zahl der gesenkten Punkte zurück */
export function wasserEben(hs: Float32Array, nass: Uint8Array, G: number, zelle: number): number {
  const um = [-1, 1, -G, G, -G - 1, -G + 1, G - 1, G + 1], weg = um.map((_, k) => (k < 4 ? 1 : Math.SQRT2) * zelle), R = new Float32Array(G * G).fill(-Infinity), E = new Float32Array(G * G).fill(Infinity), rand = new Uint8Array(G * G); let q: number[] = [];
  // Quer zum Fluss ist der Wasserspiegel eben, auch am Rand der Kachel: beide Nachbarn rechnen das aus derselben Reihe
  for (const [von, je] of [[G + 1, 1], [G * (G - 2) + 1, 1], [G + 1, G], [2 * G - 2, G]]) { const v = new Float32Array(G - 2); for (let k = 0; k < G - 2; k++) { const i = von + k * je; v[k] = nass[i] ? Math.min(hs[i], k && nass[i - je] ? v[k - 1] + .04 * zelle : Infinity) : Infinity; } for (let k = G - 4; k >= 0; k--) if (nass[von + k * je] && nass[von + (k + 1) * je]) v[k] = Math.min(v[k], v[k + 1] + .04 * zelle);
    for (let k = 0; k < G - 2; k++) { const i = von + k * je; if (nass[i]) { R[i] = R[i] > -Infinity ? Math.min(R[i], v[k]) : v[k]; rand[i] = 1; q.push(i); } } }
  while (q.length) { const next: number[] = []; for (const i of q) for (const d of um) { const o = i + d; if (o < 0 || o >= G * G || !nass[o] || rand[o]) continue; const r = Math.min(R[i], hs[o]); if (r > R[o]) { R[o] = r; next.push(o); } } q = next; }
  for (let i = 0; i < G * G; i++) if (nass[i]) { E[i] = hs[i]; q.push(i); }
  while (q.length) { const next: number[] = []; for (const i of q) for (let k = 0; k < 8; k++) { const o = i + um[k]; if (o < 0 || o >= G * G || !nass[o]) continue; const e = E[i] + .1 * weg[k]; if (e < E[o] - .01) { E[o] = e; next.push(o); } } q = next; }
  let zahl = 0; for (let i = 0; i < G * G; i++) if (nass[i] && R[i] > -Infinity) { const h = rand[i] ? R[i] : Math.max(R[i], E[i]); if (h < hs[i] - .01) { hs[i] = h; zahl++; } } return zahl;
}

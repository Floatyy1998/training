// Ordnet die Umrisse der Karte, bevor daraus Häuser werden. Die Karte zerlegt manche Gebäude in Teile: dasselbe Grundstück dreimal übereinander, Dächer auf Stützen,
// Stützen, Treppentürme, Schornsteine und Masten. Als eigene Häuser gebaut stünden dort schmale Wohntürme mit Fenstern. Reine Zahlen, läuft im Hintergrund

type Punkt = [number, number];
export type Teil = { outer: Punkt[]; holes: Punkt[][]; /** Punkte je Kachel */ e: number; /** Oberkante und Unterkante in Metern */ h: number; min: number; known: boolean };

const flaeche = (r: Punkt[]) => { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; } return Math.abs(a) / 2; };
const innen = (r: Punkt[], x: number, y: number) => { let ja = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const a = r[i], b = r[j]; if (a[1] > y !== b[1] > y && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) ja = !ja; } return ja; };
/** Liegt q ganz in t? Geprüft werden die Mitte und die Ecken, leicht nach innen gerückt, damit gemeinsame Kanten nicht stören */
const darin = (t: Teil, q: Punkt[], cx: number, cy: number) => {
  const drin = (x: number, y: number) => innen(t.outer, x, y) && !t.holes.some(h => innen(h, x, y)); if (!drin(cx, cy)) return false;
  let ja = 0; for (const p of q) if (drin(p[0] + (cx - p[0]) * .12, p[1] + (cy - p[1]) * .12)) ja++; return ja >= q.length * .8;
};

/** Fasst übereinander gestapelte Teile zu einem Haus zusammen und lässt weg, was in einem größeren Haus steckt oder nur ein Dach auf Stützen ist. seite: Breite der Kachel in Metern */
export function ordne<T extends Teil>(alle: T[], seite: number): T[] {
  const N = 64, feld = new Map<number, number[]>(), weg = new Set<number>(), F = alle.map(t => flaeche(t.outer) / t.e ** 2 * seite * seite), M = alle.map(t => { let x = 0, y = 0; for (const p of t.outer) { x += p[0]; y += p[1]; } return [x / t.outer.length, y / t.outer.length]; });
  alle.forEach((t, i) => { const k = Math.floor(M[i][1] / t.e * N) * N + Math.floor(M[i][0] / t.e * N), l = feld.get(k); l ? l.push(i) : feld.set(k, [i]); });
  // Große zuerst, bei fast gleicher Fläche das, was auf dem Boden steht
  const reihe = alle.map((_, i) => i).sort((a, b) => F[b] - F[a]);
  for (const i of reihe) {
    if (weg.has(i)) continue; const t = alle[i]; let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const p of t.outer) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
    const drin: number[] = [], z = (v: number) => Math.max(0, Math.min(N - 1, Math.floor(v / t.e * N)));
    for (let b = z(y0); b <= z(y1); b++) for (let a = z(x0); a <= z(x1); a++) for (const k of feld.get(b * N + a) ?? []) if (k !== i && !weg.has(k) && F[k] <= F[i] && darin(t, alle[k].outer, M[k][0], M[k][1])) drin.push(k);
    let boden = 0; for (const k of drin) if (alle[k].min <= 2.5) boden += F[k];
    // Ein Obergeschoss, das auf einem kleineren Erdgeschoss sitzt, ist mit ihm zusammen ein Haus
    if (t.min > 2.5 && boden > F[i] * .35) t.min = 0;
    for (const k of drin) if (F[k] > F[i] * .85) { t.h = Math.max(t.h, alle[k].h); t.known ||= alle[k].known; if (alle[k].min <= 2.5) t.min = 0; weg.add(k); }
    // Was unter dem Dach des größeren bleibt, sieht niemand
    if (t.min <= 2.5) for (const k of drin) if (!weg.has(k) && alle[k].h < t.h + 2.5) weg.add(k); else if (!weg.has(k)) alle[k].min = 0;
  }
  // Übrig bleiben schwebende Teile ohne etwas darunter: Vordächer, Dächer auf Stützen, Brücken zwischen Häusern
  return alle.filter((t, i) => !weg.has(i) && !(t.min > 2.5 && (F[i] < 150 || t.h - t.min < 4)));
}

/** Ein schmaler, hoher Grundriss ist ein Schornstein, Mast, Silo oder Treppenturm, nie ein Wohnhaus. Ausnahme sind tiefe schmale Stadthäuser in der Reihe.
 * 'turm': glatter Baukörper ohne Fenster, 'weg': dünner als 4 m, bleibt weg */
export function gestalt(kurz: number, lang: number, h: number, city: number, asien: boolean): 'haus' | 'turm' | 'weg' {
  const schlank = h / Math.max(.5, kurz); if (h < 7 || kurz >= 9 || schlank <= 3.5) return 'haus';
  if (city > .3 && lang >= 8 && lang >= kurz * 1.6 && kurz >= 3 && schlank < (asien ? 9 : 5)) return 'haus';
  return kurz < 4 ? 'weg' : 'turm';
}

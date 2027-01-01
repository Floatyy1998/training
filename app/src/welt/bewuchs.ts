// Was wo am Boden wächst. Die Gegend liefern floraMix() (flora.ts) und sorten() (worldgrass.ts), hier entscheidet der Platz: Wald, Wiese, Acker, Stadtrasen, befestigt, Ufer, kahl.
// Dieselben Regeln prüft tests/welt/flora.test.ts mit einer Liste aus Gegend mal Platz
/** Klasse eines Bildpunkts in der Karte der Bodenarten (n Punkte breit, 4 Bytes je Punkt): 0 gesperrt (Haus, Wasser, Fels, Sand, Flugfeld), 1 Wald, 2 Wiese oder Park, 3 Acker, 4 bebaut, 5 unbekannt.
 *  Der Browser glättet Kanten, an der Grenze zweier Flächen steht darum eine Mischfarbe. Dort gilt die strengste Klasse der acht Nachbarn: gesperrt vor bebaut, und nur wenn ringsum alles offen ist, offenes Land (5). Straßen und Gleise stehen nicht in dieser Karte, sie sperrt eine eigene Maske. In der dichten Stadt (stadt) bleibt jede Mischfarbe gesperrt: dort ist der Rand eines Beets Pflaster, kein Rasen */
export function bodenklasse(d: ArrayLike<number>, n: number, a: number, b: number, stadt = false): number {
  const rein = (x: number, y: number) => { const i = (Math.max(0, Math.min(n - 1, y)) * n + Math.max(0, Math.min(n - 1, x))) * 4, R = d[i], G = d[i + 1], B = d[i + 2]; return R > 200 && B > 200 && G < 90 ? 4 : R > 200 && G < 90 && B < 90 ? 1 : R < 90 && G > 200 && B < 90 ? 2 : R > 200 && G > 200 && B < 90 ? 3 : B > 200 && R < 90 ? 4 : Math.abs(R - 128) < 12 && Math.abs(G - 128) < 12 && Math.abs(B - 128) < 12 ? 5 : /* Alle offenen Farben ergeben zusammen mindestens 255, auch gemischt. Weniger heißt: Schwarz ist dabei */ R + G + B < 250 ? 0 : -1; };
  const k = rein(a, b); if (k >= 0 && k !== 5) return k;
  /* Grün und Magenta oder Gelb und Blau ergeben zur Hälfte gemischt genau das Grau von »unbekannt«. Echtes Grau hat darum mindestens drei graue Nachbarn, an einer geraden Kante sind es nur zwei */
  let bebaut = false, sperre = false, grau = 0; for (let y = -1; y < 2; y++) for (let x = -1; x < 2; x++) { if (!x && !y) continue; const q = rein(a + x, b + y); if (q === 5 && k === 5 && ++grau > 2) return 5; if (!q) sperre = true; if (q === 4) bebaut = true; }
  return stadt || sperre ? 0 : bebaut ? 4 : 5;
}
/** Eine Wehrmauer, auf der die Strecke läuft (worldbahn.ts): Mittellinie mit der Höhe des Belags. b: x0, x1, z0, z1 */
export type Mauer = { x: number[]; z: number[]; y: number[]; breite: number; b: [number, number, number, number] };
/** Aus den Linien der Wahrzeichen nur die Mauern: schmal und lang. Eine Freitreppe oder ein Tor ist keine */
export const mauern = (B: readonly Mauer[]): Mauer[] => B.filter(q => { let l = 0; for (let i = 1; i < q.x.length; i++) l += Math.hypot(q.x[i] - q.x[i - 1], q.z[i] - q.z[i - 1]); return q.breite <= 6 && l >= 100; });
/** Abstand zur Außenkante der nächsten Mauer und die Höhe ihres Belags dort, null ab 30 m */
export function mauerNah(M: readonly Mauer[], x: number, z: number): { d: number; y: number } | null {
  let o: { d: number; y: number } | null = null; for (const q of M) { const w = 30 + q.breite; if (x < q.b[0] - w || x > q.b[1] + w || z < q.b[2] - w || z > q.b[3] + w) continue; for (let i = 1; i < q.x.length; i++) { const ax = q.x[i - 1], az = q.z[i - 1], ex = q.x[i] - ax, ez = q.z[i] - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1e-9))), d = Math.max(0, Math.hypot(ax + ex * t - x, az + ez * t - z) - q.breite); if (d < (o?.d ?? 30)) o = { d, y: q.y[i - 1] + (q.y[i] - q.y[i - 1]) * t }; } }
  return o;
}
/** Wie hoch etwas neben der Mauer höchstens wird, in Metern über seinem Fuß: bis 15 m nur Sträucher (3 m), bis 30 m höchstens zur Mauerkrone (1,5 m über dem Belag), dahinter ohne Grenze.
 *  So hielt man das Vorfeld frei, und der Blick geht über die Kronen am Hang hinweg */
export const mauerhoehe = (m: { d: number; y: number } | null, fuss: number): number => !m || m.d >= 30 ? Infinity : m.d < 15 ? 3 : Math.max(3, m.y + 1.5 - fuss);
export type Platz = 'kahl' | 'wald' | 'wiese' | 'acker' | 'rasen' | 'platz';
/** Kennzahlen eines Orts. k: Klasse der Karte (0 nichts, 1 Wald, 2 Wiese oder Park, 3 Acker, 4 bebaut, 5 unbekannt), ort: wie städtisch (0 Land bis 1 dichte Stadt), schatten: Anteil der Fläche unter Kronen, gruen: das Satellitenbild zeigt Grün, stein: Anteil Pflaster und Kies */
export type Ort = { k: number; ort: number; schatten: number; gruen: boolean; stein: number };
export function platzart(o: Ort): Platz {
  if (o.stein > .3) return 'platz'; if (!o.k) return 'kahl';
  if (o.k === 1 || o.schatten > .55 && o.ort < .3 && o.k !== 4) return 'wald';
  if (o.ort > .12) return o.k === 2 || o.gruen && o.k !== 3 ? 'rasen' : o.k === 3 ? 'acker' : 'platz';
  return o.k === 3 ? 'acker' : o.k === 4 ? o.gruen ? 'rasen' : 'platz' : 'wiese';
}
/** Wie oft hier etwas wachsen darf, verglichen mit dem freien Land der Gegend. Wildes Gras, Blumen und Farn (klein) stehen weder im gemähten Rasen noch in Kies und Pflaster, Büsche dort nur in Beeten im Grünen */
export const WUCHS: Record<Platz, { klein: number; busch: number }> = { kahl: { klein: 0, busch: 0 }, wald: { klein: 1, busch: 1 }, wiese: { klein: 1, busch: 1 }, acker: { klein: .2, busch: .2 }, rasen: { klein: 0, busch: .4 }, platz: { klein: 0, busch: 0 } };
/** Im Schatten des Waldes wachsen Farn und niedriges Kraut, keine Wiesenblumen und kein hohes Gras; auf der Wiese umgekehrt */
export const imSchatten = (art: string) => !/^(blume|trockengras|grasbusch|ichu)$/.test(art);
/** Nummer der Wiesensorte in der Liste von sorten(). grund: was das offene Land der Gegend trägt (0 Wiese, 1 Alm, 3 Steppe, 4 Tundra, 7 Wüste) */
export const WALDBODEN = 8;
export function sorteAn(platz: Platz, grund: number): number { /* Zwischen Häusern wächst nur kurzes Gras, auch in trockenen Gegenden: keine hohen Halme mit Ähren */ return platz === 'rasen' || platz === 'platz' ? grund === 7 ? 7 : 2 : platz === 'wald' && grund !== 3 && grund !== 7 ? WALDBODEN : grund; }
/** Farbe des Bodens unter geschlossenem Kronendach (sRGB), erst Erde mit Nadeln und Laub, dann Moos: das Luftbild zeigt dort nur die Kronen von oben. In den feuchten Tropen dunkler und grüner */
export const waldton = (lat: number, dry: number): [number[], number[]] => Math.abs(lat) < 24 && dry < .3 ? [[56, 52, 34], [48, 60, 30]] : dry > .3 ? [[112, 94, 66], [104, 96, 62]] : [[68, 58, 41], [60, 68, 37]];
/** Gegenden, in deren Städten zwischen den Wegen Rasen liegt. Am Mittelmeer, in Paris, in Japan und in trockenen Ländern sind es Kies und Erde */
export const RASENSTADT = new Set([0, 4, 5, 6, 8, 11, 12, 16]);
/** Braune Erde im Luftbild einer solchen Stadt wird gemähter Rasen: Helligkeit und Zeichnung bleiben, nur der Farbton wechselt. d: Bildpunkte (RGBA), w: Kantenlänge, wo: 0 bis 1 je Ort im Bild (0 lässt alles, wie es ist). Grau (Wege, Kies, Dächer) und Ziegelrot bleiben */
export function stadtrasen(d: Uint8ClampedArray, w: number, wo: (u: number, v: number) => number, /** Wie städtisch es ist, 0 bis 1: dort wird grelles Grün auf den gedämpften Ton gemähten Rasens gebracht (gemessen 110 125 75) */ stadt?: (u: number, v: number) => number): number {
  if (stadt) { const N = 48, m = new Float32Array(N * N); let voll = 0; for (let i = 0; i < N * N; i++) voll = Math.max(voll, m[i] = stadt((i % N + .5) / N, (Math.floor(i / N) + .5) / N)); if (voll > .05) for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const k = m[Math.floor(y / w * N) * N + Math.floor(x / w * N)], o = (y * w + x) * 4, r = d[o], g = d[o + 1], b = d[o + 2]; if (k < .05 || g < 24 || r > g * .88 && b > g * .58 || b > g * .92) continue; const r1 = Math.max(r, g * .88), b1 = Math.max(b, g * .58), l = (.3 * r + .59 * g + .11 * b) / (.3 * r1 + .59 * g + .11 * b1); d[o] += (r1 * l - r) * k; d[o + 1] += (g * l - g) * k; d[o + 2] += (b1 * l - b) * k; } }
  const N = 48, m = new Float32Array(N * N); let n = 0, voll = 0; for (let i = 0; i < N * N; i++) voll = Math.max(voll, m[i] = wo((i % N + .5) / N, (Math.floor(i / N) + .5) / N)); if (voll < .05) return 0;
  for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const k = m[Math.floor(y / w * N) * N + Math.floor(x / w * N)]; if (k < .05) continue; const o = (y * w + x) * 4, r = d[o], g = d[o + 1], b = d[o + 2], hi = Math.max(r, g, b), s = (hi - Math.min(r, g, b)) / (hi || 1); if (hi < 28 || hi > 215 || s < .1 || b > g || r < g * .93 || r > g * 1.34) continue;
    const a = k * Math.min(1, (s - .1) / .1) * Math.min(1, (1.34 - r / g) / .1), l = .3 * r + .59 * g + .11 * b; d[o] += (l * .92 - r) * a; d[o + 1] += (l * 1.13 - g) * a; d[o + 2] += (l * .56 - b) * a; n++; }
  return n;
}

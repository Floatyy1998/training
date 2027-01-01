// Belag der Wege in der Stadt: Ein Platz hat EINEN Belag, auch wenn die Karte Gehlinien darüber zeichnet. Dazu eine kurze Liste nach Ort, wo die Karte den Belag nicht nennt.
// Die Kacheln sagen je Weg nur befestigt oder nicht, bei Flächen gar nichts. Ohne diese Regeln lagen Gehlinien als braune Erdstreifen quer über gepflasterten Plätzen (Hanoi, Salzburg, Rom).
// Reine Rechnung ohne Bildschirm, läuft im Worker und in tests/welt/stadtbodenwege.test.ts

type Rgb = [number, number, number];
/** Die Felder eines Wegs aus worldroads.ts, die hier zählen */
export type Bodenweg = { cls: string; sub: string; unpaved: boolean; paved: boolean; beside?: boolean; town?: boolean; reihe?: boolean; bridge: boolean; area: boolean; pts: Float32Array; holes: number[]; /** Belag aus der Ortsliste: Asphalt oder der Stein der Gasse */ belag?: Belag; /** halbe Breite der Fahrbahn in Metern, wo die Karte eine breite Straße nur als Zufahrt führt */ halb?: number };
export type Belag = 'asphalt' | 'stein';

const STUECK = 5;
/** Teilt einen Weg in Stücke zu höchstens 5 m, fragt je Stück nach und fügt gleiche hintereinander zusammen. null: überall dieselbe Antwort (steht in `eins`) */
function teile<T>(p: Float32Array, frage: (x: number, z: number) => T): { eins: T } | { stuecke: { pts: number[]; wert: T }[] } {
  const S: { pts: number[]; wert: T }[] = [];
  for (let i = 0; i + 3 < p.length; i += 2) { const ax = p[i], az = p[i + 1], ex = p[i + 2] - ax, ez = p[i + 3] - az, n = Math.max(1, Math.ceil(Math.hypot(ex, ez) / STUECK));
    for (let k = 0; k < n; k++) { const wert = frage(ax + ex * (k + .5) / n, az + ez * (k + .5) / n), l = S[S.length - 1], bx = ax + ex * (k + 1) / n, bz = az + ez * (k + 1) / n; if (l && l.wert === wert) { if (k) l.pts.splice(-2); l.pts.push(bx, bz); } else S.push({ pts: [ax + ex * k / n, az + ez * k / n, bx, bz], wert }); } }
  return S.length > 1 ? { stuecke: S } : { eins: S[0]?.wert as T };
}
const lang = (p: ArrayLike<number>) => { let l = 0; for (let i = 2; i + 1 < p.length; i += 2) l += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); return l; };
/** Liegt die Stelle in der Fläche? Löcher zählen nicht dazu */
function innen(w: Bodenweg, x: number, z: number): boolean {
  const p = w.pts, n = p.length / 2, an = [0, ...w.holes, n]; let drin = false;
  for (let r = 0; r + 1 < an.length; r++) for (let i = an[r], j = an[r + 1] - 1; i < an[r + 1]; j = i++) { const zi = p[i * 2 + 1], zj = p[j * 2 + 1]; if (zi > z !== zj > z && x < (p[j * 2] - p[i * 2]) * (z - zi) / (zj - zi) + p[i * 2]) drin = !drin; }
  return drin;
}
/** Ein Platz und die Wege darauf haben denselben Belag. Nennt die Karte für den Platz keinen, gilt der, den die meisten Meter Weg darauf haben: Der Residenzplatz in Salzburg ist Kies, der Ba-Dinh-Platz in Hanoi Beton.
 *  Ändert die Liste selbst; Reihenfolge und Zahl der Flächen bleiben */
export function platzwege(ways: Bodenweg[]): void {
  const F: { w: Bodenweg; k: [number, number, number, number]; lose: number; fest: number }[] = [];
  for (const w of ways) { if (!w.area || w.cls !== 'path' || !/^(pedestrian|footway)$/.test(w.sub)) continue; let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (let i = 0; i + 1 < w.pts.length; i += 2) { a = Math.min(a, w.pts[i]); c = Math.max(c, w.pts[i]); b = Math.min(b, w.pts[i + 1]); d = Math.max(d, w.pts[i + 1]); } F.push({ w, k: [a, b, c, d], lose: 0, fest: 0 }); }
  if (!F.length) return; const an = (x: number, z: number) => { for (let i = 0; i < F.length; i++) { const k = F[i].k; if (x > k[0] && x < k[2] && z > k[1] && z < k[3] && innen(F[i].w, x, z)) return i; } return -1; };
  const plan: [number, number, { pts: ArrayLike<number>; wert: number }[]][] = [];
  for (let n = 0; n < ways.length; n++) { const w = ways[n]; if (w.area || w.bridge || w.cls !== 'path' || !/^(pedestrian|footway|path|cycleway|)$/.test(w.sub)) continue;
    const t = teile(w.pts, an), S = 'eins' in t ? [{ pts: w.pts as ArrayLike<number>, wert: t.eins }] : t.stuecke; if (S.every(s => s.wert < 0)) continue; plan.push([n, S.length, S]);
    for (const s of S) if (s.wert >= 0) { const f = F[s.wert], l = lang(s.pts); if (w.unpaved) f.lose += l; else if (w.paved && !w.beside) f.fest += l; } }
  /* Erst ab 30 m: Ein einzelner Trampelpfad am Rand macht aus einem Platz keinen Kiesplatz */ for (const f of F) if (!f.w.paved && !f.w.unpaved && f.lose > 30 && f.lose > f.fest) f.w.unpaved = true;
  for (const [n, , S] of plan.reverse()) { const w = ways[n]; ways.splice(n, 1, ...S.map(s => ({ ...w, pts: Float32Array.from(s.pts), ...(s.wert < 0 ? {} : { sub: 'pedestrian', unpaved: F[s.wert].w.unpaved, paved: !F[s.wert].w.unpaved, beside: false }) }))); }
}
/** Liegt die Stelle in einer Fläche aus flachen Ringen x, z (erster Ring außen, Rest Löcher)? */
export const imRing = (ringe: number[][], x: number, z: number): boolean => { let d = false; for (const p of ringe) for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) if (p[i + 1] > z !== p[j + 1] > z && x < (p[j] - p[i]) * (z - p[i + 1]) / (p[j + 1] - p[i + 1]) + p[i]) d = !d; return d; };
/** Kleine Löcher in Plätzen (bis 900 m²) sind meist Brunnen oder Denkmäler, deren Umriss die Karte großzügig ausspart. Dort lag blaugrauer Grundbelag mitten im Pflaster (Residenzbrunnen). Der Platz geht jetzt darunter durch, außer im Loch liegt Grün. Liegt ein Becken darin, reicht er bis an dessen Rand */
export function brunnenloecher(ways: Bodenweg[], gruen: (x: number, z: number) => boolean, /** Wasserflächen: je Fläche flache Ringe x, z */ wasser: number[][][]): void {
  const mass = (p: ArrayLike<number>) => { const n = p.length / 2; let F = 0, x = 0, z = 0; for (let i = 0, j = n - 1; i < n; j = i++) { F += p[j * 2] * p[i * 2 + 1] - p[i * 2] * p[j * 2 + 1]; x += p[i * 2] / n; z += p[i * 2 + 1] / n; } return { F: Math.abs(F) / 2, x, z, n }; };
  for (const w of ways) { if (!w.area || !w.holes.length || w.cls !== 'path') continue; const R = [0, ...w.holes, w.pts.length / 2], teil: number[] = [], loch: number[] = []; let neu = false; const dazu = (p: ArrayLike<number>) => { if (teil.length) loch.push(teil.length / 2); for (let i = 0; i < p.length; i++) teil.push(p[i]); };
    for (let r = 0; r + 1 < R.length; r++) { const p = w.pts.slice(R[r] * 2, R[r + 1] * 2); if (!r) { dazu(p); continue; } const { F, x, z, n } = mass(p), ring = [Array.from(p)], becken = F < 900 ? wasser.map(q => q[0]).filter(q => { const m = mass(q); return imRing(ring, m.x, m.z); }) : [], frei = (a: number, b: number) => !gruen(a, b);
      let ok = F < 900 && frei(x, z) && becken.every(q => { const m = mass(q); return m.F < F * .8 && q.every((_, i) => i & 1 || imRing(ring, q[i], q[i + 1])); }) && !(becken.length === 0 && wasser.some(q => imRing(q, x, z))); for (let i = 0; ok && i < n; i += Math.max(1, n >> 2)) ok = frei(x + (p[i * 2] - x) * .6, z + (p[i * 2 + 1] - z) * .6);
      if (!ok) dazu(p); else { neu = true; for (const q of becken) dazu(q); } }
    if (neu) { w.pts = Float32Array.from(teil); w.holes = loch; } }
}
/** Fußwege im Ort sind fest, auch wo wenige Häuser stehen (Ufer, Promenade, breite Straße). Bisher entschied allein, wie viele Häuser im Umkreis stehen: Unter vier Zehnteln galt der Weg als Dorfweg und wurde in Tropenländern rote Erde, sogar wenn die Karte ihn befestigt nennt (Hoan-Kiem-See, Marine Drive).
 *  Fest ist er jetzt, wenn die Karte es sagt und er an einer Straße, einem Platz oder Häusern liegt, oder wenn rundherum ein dichtes Straßennetz ist. Lose bleibt, was die Karte lose nennt, und jeder Weg ohne Angabe im Grünen (Park, Wald) und draußen */
export function festeWege(ways: Bodenweg[], /** Land mit roter Erde (Rules.dirt) */ erde: boolean, stadt: (x: number, z: number) => number, /** Park, Wiese oder Wald laut Karte */ gruen: (x: number, z: number) => boolean): void {
  const C = 30, nahe = new Set<number>(), key = (x: number, z: number) => (Math.floor(x / C) + 40000) * 100000 + Math.floor(z / C) + 40000;
  for (const w of ways) if (w.area ? w.cls === 'path' && !w.unpaved : /^(primary|secondary|tertiary|minor)$/.test(w.cls)) teile(w.pts, (x, z) => { nahe.add(key(x, z)); return 0; });
  const anStrasse = (x: number, z: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (nahe.has(key(x + a * C, z + b * C))) return true; return false; };
  for (const w of ways) { if (w.area || w.reihe || w.unpaved || w.cls !== 'path' || !/^(footway|pedestrian|path)$/.test(w.sub)) continue; const m = (w.pts.length >> 2) * 2, x = w.pts[m], z = w.pts[m + 1], gesagt = w.paved && !w.beside;
    const ort = !!w.town || stadt(x, z) > .06, pfad = w.sub === 'path', /* Pfad: nur, wenn die Karte ihn selbst befestigt nennt (Nymphenburg, Uferweg an der Straße) */ fest = gesagt ? !erde && !pfad || ort || anStrasse(x, z) : !pfad && ort && (w.beside || !!w.town && !gruen(x, z)); if (!fest) continue; if (erde || pfad) w.reihe = true; else w.paved = true; }
}

type Ortsweg = { name: string; /** Breite, Länge */ weg: [number, number][]; /** so weit darum herum, Meter */ r: number; belag: Belag; /** welche Wege */ cls: RegExp; halb?: number };
/** Belag nach Ort, nur wo die Karte ihn nicht in der Kachel hat. Aus OpenStreetMap (Feld surface), Stand Dezember 2026 */
const LISTE: Ortsweg[] = [
  { name: 'Clivo di Venere Felice und Anfang der Via dei Fori Imperiali', weg: [[41.89128, 12.49060], [41.89160, 12.49005], [41.89228, 12.48888]], r: 9, belag: 'asphalt', cls: /^(service|minor)$/, halb: 4.5 },
  { name: 'Via dei Fori Imperiali', weg: [[41.89228, 12.48888], [41.89297, 12.48774]], r: 9, belag: 'stein', cls: /^(service|minor)$/, halb: 5.5 },
  { name: 'Largo Corrado Ricci', weg: [[41.89297, 12.48774], [41.89306, 12.48758]], r: 9, belag: 'asphalt', cls: /^(service|minor)$/, halb: 5.5 },
  { name: 'Via dei Fori Imperiali, Westen', weg: [[41.89306, 12.48758], [41.89371, 12.48636], [41.89510, 12.48392], [41.89545, 12.48340]], r: 9, belag: 'stein', cls: /^(service|minor)$/, halb: 5.5 },
  { name: 'Kreuzung Via del Corso', weg: [[41.89985, 12.48078], [41.90025, 12.48068]], r: 5, belag: 'asphalt', cls: /^(minor|tertiary|secondary)$/ },
  { name: 'Piazza di Tor Sanguigna', weg: [[41.90037, 12.47316], [41.90046, 12.47260]], r: 6, belag: 'asphalt', cls: /^(minor|service)$/ },
];
const nah = (x: number, z: number, p: number[]) => { let m = Infinity; for (let i = 2; i + 1 < p.length; i += 2) { const ax = p[i - 2], az = p[i - 1], ex = p[i] - ax, ez = p[i + 1] - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); m = Math.min(m, Math.hypot(ax + ex * t - x, az + ez * t - z)); } return m; };
/** Trägt den Belag der Ortsliste an den Wegen der Kachel ein. ort: Breite und Länge in Meter der Welt (x nach Osten, z nach Süden). kasten: Kachel in denselben Metern */
export function ortsbelag(ways: Bodenweg[], ort: (lat: number, lon: number) => [number, number], kasten: [number, number, number, number]): void {
  const L = LISTE.map(o => ({ o, p: o.weg.flatMap(q => ort(q[0], q[1])) })).filter(({ p }) => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); c = Math.max(c, p[i]); b = Math.min(b, p[i + 1]); d = Math.max(d, p[i + 1]); } return a < kasten[2] + 20 && c > kasten[0] - 20 && b < kasten[3] + 20 && d > kasten[1] - 20; }); if (!L.length) return;
  for (let n = ways.length - 1; n >= 0; n--) { const w = ways[n]; if (w.area || w.bridge) continue; const K = L.filter(l => l.o.cls.test(w.cls)); if (!K.length) continue;
    const t = teile(w.pts, (x, z) => { let b = -1, m = Infinity; K.forEach((l, i) => { const d = nah(x, z, l.p); if (d < l.o.r && d < m) { m = d; b = i; } }); return b; }), S = 'eins' in t ? [{ pts: w.pts as ArrayLike<number>, wert: t.eins }] : t.stuecke; if (S.every(s => s.wert < 0)) continue;
    ways.splice(n, 1, ...S.map(s => ({ ...w, pts: Float32Array.from(s.pts), ...(s.wert < 0 ? {} : { belag: K[s.wert].o.belag, unpaved: false, paved: true, ...(K[s.wert].o.halb ? { halb: K[s.wert].o.halb } : {}) }) }))); }
}
/** Für specOf in worldroads.ts: der eingetragene Belag geht dem der Gegend vor. asphalt: Nummer und Farbe des Asphalts */
export function mitBelag<T extends { mat: number; kind: number; tint: Rgb; half: number; row: number; wear: number; rail: number }>(s: T | null, w: Bodenweg, stein: [number, Rgb], asphalt: [number, Rgb]): T | null {
  if (!s || !w.belag || w.area || s.rail) return s; const [mat, tint] = w.belag === 'stein' ? stein : asphalt; return { ...s, mat, tint, kind: 0, half: w.halb ?? s.half, row: -1, wear: w.belag === 'stein' ? .25 : .6 };
}

/** Lissabon: Das Wellenmosaik liegt nur auf dem Rossio, alle anderen Plätze sind schlicht weiß (wie LISSABON und ROSSIO in worldroads.ts, dort für die Stufen mit Platzflächen). Für Stufe 0: der Umriss des Rossio, sonst überall null */
export const rossioplatz = (lat: number, lon: number, ort: (lat: number, lon: number) => [number, number]): Bodenweg | null => { if (!(lat > 38.69 && lat < 38.735 && lon > -9.17 && lon < -9.12)) return null; const [x, z] = ort(38.713796, -9.139368); return { cls: 'path', sub: 'pedestrian', bridge: false, area: true, unpaved: false, paved: true, holes: [], pts: Float32Array.from([[-22, -62], [22, -62], [22, 62], [-22, 62]].flatMap(([u, v]) => [x + u * .951 - v * .309, z - u * .309 - v * .951])) }; };
/** Wert der Pflastermaske auf Stufe 0: bis hier liegt der Belag zwischen den Häusern, darüber der Stein der Plätze und Gassen (das Straßennetz mit seinen Steinen fehlt dort). Der Shader trennt beide bei .78 bis .92 */
export const MASKE_BODEN = 180, MASKE_STEIN = 255;
/** Beläge aus Stein, die auf Stufe 0 als Platzstein gelten: Pflaster, Platten, Klinker, Mosaik. Nicht Asphalt, Kies, Schotter, Sand, Holz */
export const platzstein = (mat: number) => mat >= 2 && mat !== 5 && mat !== 7 && mat !== 8 && mat !== 9 && mat !== 11 && mat !== 18 && mat !== 19 && mat !== 20 && mat !== 24 && mat !== 25 && mat !== 30;
/** Legt den Platzstein in die Maske: aus wird, wo die Zeichnung stein (RGBA, Kantenlänge wie die Maske) deckt */
export function steinmaske(maske: Uint8Array, stein: Uint8ClampedArray): void { for (let i = 0; i < maske.length; i++) { const m = Math.min(MASKE_BODEN, maske[i]), k = stein[i * 4 + 3] / 255; maske[i] = Math.round(m + (MASKE_STEIN - m) * k); } }

/** Gegenden mit trockenem Sommer, in denen unbewässertes Land gelbbraun ist und nicht grün: Süd, Nord, West, Ost. Mittelchile (Matorral um Santiago und Valparaíso) */
const SOMMERTROCKEN = [[-36, -28, -72.2, -69.8]];
export const sommertrocken = (lat: number, lon: number) => SOMMERTROCKEN.some(q => lat > q[0] && lat < q[1] && lon > q[2] && lon < q[3]);
/** Wie trocken der Boden an einer Stelle der Kachel ist, 0 bis 1. Ebene Parks in der Stadt werden bewässert und bleiben grün, Hänge nicht. hoch: Höhe in Metern, size: Kante der Kachel in Metern. null: die Gegend ist nicht trocken */
export function trockenhang(lat: number, lon: number, size: number, hoch: (u: number, v: number) => number): ((u: number, v: number) => number) | null {
  if (!sommertrocken(lat, lon)) return null; const N = 48, F = new Float32Array(N * N), R = 70 / size;
  for (let i = 0; i < N * N; i++) { const u = (i % N + .5) / N, v = (Math.floor(i / N) + .5) / N, a = (hoch(Math.min(1, u + R), v) - hoch(Math.max(0, u - R), v)) / ((Math.min(1, u + R) - Math.max(0, u - R)) * size), b = (hoch(u, Math.min(1, v + R)) - hoch(u, Math.max(0, v - R))) / ((Math.min(1, v + R) - Math.max(0, v - R)) * size), t = Math.max(0, Math.min(1, (Math.hypot(a, b) - .05) / .08)); F[i] = t * t * (3 - 2 * t); }
  return (u, v) => { const x = Math.max(0, Math.min(N - 1.001, u * N - .5)), y = Math.max(0, Math.min(N - 1.001, v * N - .5)), a = Math.floor(x), b = Math.floor(y), q = x - a, t = y - b, i = b * N + a; return (F[i] * (1 - q) + F[i + 1] * q) * (1 - t) + (F[i + N] * (1 - q) + F[i + N + 1] * q) * t; };
}
const wurf = (x: number, y: number) => { let h = (Math.imul(x, 0x9E3779B1) ^ Math.imul(y, 0x85EBCA77)) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D) >>> 0; h ^= h >>> 13; return (h & 0xFFFF) / 65535; };
const rausch = (x: number, y: number) => { const a = Math.floor(x), b = Math.floor(y); let q = x - a, t = y - b; q = q * q * (3 - 2 * q); t = t * t * (3 - 2 * t); return (wurf(a, b) * (1 - q) + wurf(a + 1, b) * q) * (1 - t) + (wurf(a, b + 1) * (1 - q) + wurf(a + 1, b + 1) * q) * t; };
/** Macht aus grünen Bildpunkten trockenes Gras und Erde: gelbbraun, dazwischen Flecken in Oliv, wo Büsche ihre Schatten werfen. Grau, Braun und Wasser bleiben. wo: wie trocken (0 bis 1) je Stelle im Bild, meter: Lage der linken oberen Ecke und Kante des Bilds in Metern, damit die Flecken über Kachelgrenzen passen */
export function strohig(d: Uint8ClampedArray, w: number, wo: (u: number, v: number) => number, meter: [number, number, number]): number {
  let n = 0; for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const o = (y * w + x) * 4, r = d[o], g = d[o + 1], b = d[o + 2]; if (!(g > r * .96 && g > b * 1.04)) continue; const u = (x + .5) / w, v = (y + .5) / w, t = wo(u, v); if (t < .02) continue;
    const gruen = Math.min(1, (g / Math.max(r, 1) - .96) / .1) * Math.min(1, (g / Math.max(b, 1) - 1.04) / .1), X = meter[0] + u * meter[2], Z = meter[1] + v * meter[2], f = .6 * rausch(X / 31, Z / 31) + .4 * rausch(X / 9 + 40, Z / 9), busch = Math.max(0, Math.min(1, (f - .56) / .14)), h = Math.max(.82, Math.min(1.16, Math.pow((.3 * r + .59 * g + .11 * b) / 105, .4))) * (.93 + .14 * rausch(X / 4 + 9, Z / 4)), k = t * gruen;
    /* gemessen am Stroh im Hang: 150 131 92, im Oliv: 104 103 66 */ d[o] = r + ((150 - 46 * busch) * h - r) * k; d[o + 1] = g + ((131 - 28 * busch) * h - g) * k; d[o + 2] = b + ((92 - 26 * busch) * h - b) * k; n++; }
  return n;
}

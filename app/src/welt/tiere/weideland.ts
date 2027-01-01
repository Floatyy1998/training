// Wo Weidetiere stehen dürfen, abgelesen an der Karte: nie in der Stadt, nie in Parks, auf Sportplätzen, Friedhöfen, Golfplätzen, in Kleingärten oder an Flughäfen. Ausnahmen in Stadtnähe: Schafe auf breiten Flusswiesen und Deichen, wie an der Elbe in Dresden, und in Peru und Bolivien Lamas und Alpakas auf freiem Land ab 40 m neben dem nächsten Haus, wie bei Sacsayhuamán über Cusco.
// Alles reine Rechnung auf den Kartenkacheln (Zoom 14), gilt also auch für hochgeladene Strecken. Prüfen: tests/welt/weideland.test.ts, über alle Strecken: scripts/checks/weide-check.ts
import type { VectorTile, VectorTileFeature } from '@mapbox/vector-tile';

/** So weit im Umkreis zählt die Bebauung, in Metern */
export const UMKREIS = 600;
/** Raster je Kachel: Felder für die Häuser (rund 100 m) und für die Flächen (rund 13 m) */
const H = 16, G = 128, N = 2 ** 14;
const TABU = 1, SIEDLUNG = 2, WIESE = 4, FLUSS = 8, WASSER = 16, WALD = 32, SCHUTZ = 64, GRUEN = 128;
export type Land = { /** Häuser je Feld */ haus: Uint16Array; /** überbaute Fläche je Feld, 0 bis 1 */ bau: Float32Array; art: Uint8Array; /** Punkte an Häusern, nach Feld geordnet: x, y (0 bis 1 in der Kachel) und Umkreis des Hauses (Anteil der Kachel) */ punkte: Float32Array; /** Wo die Punkte eines Feldes beginnen */ ab: Uint32Array };
const PARK = new Set(['park', 'garden', 'golf_course', 'allotments', 'recreation_ground', 'village_green', 'flowerbed', 'plant_nursery', 'vineyard']);
const BELEGT = new Set(['cemetery', 'pitch', 'playground', 'stadium', 'track', 'school', 'university', 'college', 'kindergarten', 'hospital', 'library', 'zoo', 'theme_park', 'military', 'railway', 'bus_station', 'garages', 'quarry', 'dam', 'retail', 'commercial', 'industrial']);
const WOHNEN = new Set(['residential', 'suburb', 'neighbourhood', 'quarter', 'retail', 'commercial', 'industrial', 'garages', 'university', 'hospital']), OFFEN = new Set(['meadow', 'grass', 'grassland', 'scrub', 'heath', 'wet_meadow', 'marsh']);

/** Fläche ins Raster zeichnen, Löcher bleiben frei */
function fuelle(ziel: Uint8Array, f: VectorTileFeature, bit: number) {
  const ringe = f.loadGeometry(), k = G / f.extent; let lo = G, hi = -1; for (const r of ringe) for (const p of r) { lo = Math.min(lo, p.y * k); hi = Math.max(hi, p.y * k); }
  for (let y = Math.max(0, Math.floor(lo)); y <= Math.min(G - 1, Math.ceil(hi)); y++) { const m = (y + .5) / k, xs: number[] = []; for (const r of ringe) for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const a = r[j], b = r[i]; if ((a.y > m) !== (b.y > m)) xs.push((a.x + (m - a.y) / (b.y - a.y) * (b.x - a.x)) * k); }
    xs.sort((a, b) => a - b); for (let i = 0; i + 1 < xs.length; i += 2) for (let x = Math.max(0, Math.ceil(xs[i] - .5)); x <= Math.min(G - 1, Math.floor(xs[i + 1] - .5)); x++) ziel[y * G + x] |= bit; }
}
/** Linie mit Breite ins Raster zeichnen (Startbahnen) */
function streife(ziel: Uint8Array, f: VectorTileFeature, bit: number, breit: number) {
  const k = G / f.extent; for (const r of f.loadGeometry()) for (let i = 1; i < r.length; i++) { const ax = r[i - 1].x * k, ay = r[i - 1].y * k, bx = r[i].x * k, by = r[i].y * k, n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay)));
    for (let q = 0; q <= n; q++) { const x = ax + (bx - ax) * q / n, y = ay + (by - ay) * q / n; for (let v = Math.max(0, Math.floor(y - breit)); v <= Math.min(G - 1, y + breit); v++) for (let u = Math.max(0, Math.floor(x - breit)); u <= Math.min(G - 1, x + breit); u++) if (Math.hypot(u + .5 - x, v + .5 - y) <= breit) ziel[v * G + u] |= bit; } }
}
/** Liest aus einer Kartenkachel, was für Weidetiere zählt */
export function landkarte(t: VectorTile): Land {
  const haus = new Uint16Array(H * H), bau = new Float32Array(H * H), art = new Uint8Array(G * G), felder: number[][] = Array.from({ length: H * H }, () => []), punkt = (x: number, y: number, r: number) => { if (x >= 0 && y >= 0 && x < 1 && y < 1) felder[Math.floor(y * H) * H + Math.floor(x * H)].push(x, y, r); }, je = (name: string, tu: (f: VectorTileFeature, k: string, s: string) => void) => { const L = t.layers[name]; if (L) for (let i = 0; i < L.length; i++) { const f = L.feature(i); tu(f, String(f.properties.class), String(f.properties.subclass ?? '')); } };
  je('building', f => { if (f.type !== 3) return; for (const r of f.loadGeometry()) { let a = 0, x = 0, y = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { a += r[j].x * r[i].y - r[i].x * r[j].y; x += r[i].x; y += r[i].y; } a /= 2 * f.extent ** 2; x /= r.length * f.extent; y /= r.length * f.extent;
    if (a > 0) { let w = 0; for (const p of r) w = Math.max(w, Math.hypot(p.x / f.extent - x, p.y / f.extent - y)); if (w < .015) punkt(x, y, w); else for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const l = Math.hypot(r[i].x - r[j].x, r[i].y - r[j].y) / f.extent, n = Math.max(1, Math.ceil(l / .005)); for (let q = 0; q < n; q++) punkt((r[j].x + (r[i].x - r[j].x) * q / n) / f.extent, (r[j].y + (r[i].y - r[j].y) * q / n) / f.extent, 0); } } // große Häuser über ihren Umriss
    if (x < 0 || y < 0 || x >= 1 || y >= 1) continue; const q = Math.floor(y * H) * H + Math.floor(x * H); bau[q] += a * H * H; if (a > 0) haus[q]++; } });
  je('landcover', (f, k, s) => { if (f.type !== 3) return; if (PARK.has(s)) fuelle(art, f, GRUEN); else if (k === 'wood') fuelle(art, f, WALD); else if (OFFEN.has(s) || k === 'wetland') fuelle(art, f, WIESE); });
  je('landuse', (f, k) => { if (f.type !== 3) return; if (BELEGT.has(k)) fuelle(art, f, TABU); if (WOHNEN.has(k)) fuelle(art, f, SIEDLUNG); });
  je('park', f => { if (f.type === 3) fuelle(art, f, SCHUTZ); });
  je('water', (f, k) => { if (f.type === 3) fuelle(art, f, k === 'river' ? FLUSS | WASSER : WASSER); });
  je('aeroway', f => { if (f.type === 3) fuelle(art, f, TABU); else if (f.type === 2) streife(art, f, TABU, 8); });
  const ab = new Uint32Array(H * H + 1); felder.forEach((l, i) => { ab[i + 1] = ab[i] + l.length / 3; }); return { haus, bau, art, punkte: Float32Array.from(felder.flat()), ab };
}

/** Bebauung im Umkreis von 600 m. Ändert sich langsam, wer oft fragt, merkt sich das Ergebnis */
export type Dichte = { /** Häuser je km² */ haeuser: number; /** Anteil überbaut, 0 bis 1 */ ueberbaut: number; /** Anteil Wohn- und Gewerbegebiet, 0 bis 1 */ siedlung: number; /** Ein dicht bebautes Stadtviertel liegt höchstens 600 m entfernt */ viertel: boolean; /** Mitten in einer größeren Stadt, auch wenn rundum gerade Wald oder ein See ist */ gross: boolean };
/** Was genau hier ist */
export type Flaeche = { /** Park, Sportplatz, Friedhof und Ähnliches */ tabu: boolean; /** Wohn- oder Gewerbegebiet */ imOrt: boolean; wald: boolean; wasser: boolean; /** breite offene Wiese an einem Fluss */ flusswiese: boolean; /** Offenes Land, das in den Anden als Weide gilt, auch neben der Stadt: Wiese, Buschland, Terrassen, Ruinenfelder. Kein Wohngebiet, kein Stadtpark */ hochland: boolean; /** Abstand zum nächsten Haus in Metern, höchstens 60 */ haus: number };
export type Umfeld = Dichte & Flaeche;
/** Kacheln nach Nummer. undefined: noch nicht da, null: die Karte fehlt */
export type Kacheln = (x: number, y: number) => Land | null | undefined;
export const kachelX = (lon: number) => (lon + 180) / 360 * N, kachelY = (lat: number) => (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * N;
/** Kantenlänge einer Kachel in Metern */
export const kachelBreit = (lat: number) => 40075016.686 * Math.cos(lat * Math.PI / 180) / N;
const flach = (k: Kacheln, x: number, y: number) => { const l = k(Math.floor(x), Math.floor(y)); return l ? l.art[Math.floor((y - Math.floor(y)) * G) * G + Math.floor((x - Math.floor(x)) * G)] : 0; };

/** Zoom der groben Karte für die weitere Umgebung: eine Kachel ist dort rund 13 km breit */
export const GROB = 11;
/** Liegt die Stelle in einer größeren Stadt? Gemessen am Anteil der Wohn- und Gewerbegebiete an Land, 2,5 und 4 km rundum. Städte kommen auf 32 % und mehr, Dörfer und Täler auf höchstens 20 %. g: Kacheln in Zoom 11 */
export function inGrossstadt(g: Kacheln, lat: number, lon: number): boolean | null | undefined {
  const X = kachelX(lon) / 2 ** (14 - GROB), Y = kachelY(lat) / 2 ** (14 - GROB), m = kachelBreit(lat) * 2 ** (14 - GROB), teil: number[] = [];
  for (const R of [2500, 4000]) { let s = 0, n = 0; for (let b = -10; b <= 10; b++) for (let a = -10; a <= 10; a++) { if (a * a + b * b > 100) continue; const x = X + a / 10 * R / m, y = Y + b / 10 * R / m, l = g(Math.floor(x), Math.floor(y)); if (!l) return l; const v = l.art[Math.floor((y - Math.floor(y)) * G) * G + Math.floor((x - Math.floor(x)) * G)]; if (v & WASSER) continue; n++; if (v & SIEDLUNG) s++; } teil.push(s / Math.max(1, n)); }
  return teil[0] > .28 || teil[1] > .38;
}
/** Bebauung rundum. k: Kacheln in Zoom 14, g: in Zoom 11. undefined: eine nötige Kachel ist noch nicht da. null: die Karte fehlt, dann stehen dort keine Tiere */
export function dichte(k: Kacheln, g: Kacheln, lat: number, lon: number): Dichte | null | undefined {
  const X = kachelX(lon), Y = kachelY(lat), m = kachelBreit(lat), R = UMKREIS / m; let fehlt = false, offen = false;
  for (let y = Math.floor(Y - R); y <= Math.floor(Y + R); y++) for (let x = Math.floor(X - R); x <= Math.floor(X + R); x++) { const l = k(x, y); if (l === undefined) offen = true; else if (l === null) fehlt = true; }
  const gross = inGrossstadt(g, lat, lon); if (offen || gross === undefined) return undefined; if (fehlt || gross === null) return null;
  let n = 0, haus = 0, bau = 0; for (let j = Math.floor((Y - R) * H); j <= (Y + R) * H; j++) for (let i = Math.floor((X - R) * H); i <= (X + R) * H; i++) { if (Math.hypot((i + .5) / H - X, (j + .5) / H - Y) > R) continue; const tx = Math.floor(i / H), ty = Math.floor(j / H), l = k(tx, ty); if (!l) continue; const q = (j - ty * H) * H + i - tx * H; n++; haus += l.haus[q]; bau += l.bau[q]; }
  let s = 0, sn = 0; for (let j = -8; j <= 8; j++) for (let i = -8; i <= 8; i++) { if (i * i + j * j > 64) continue; sn++; if (flach(k, X + i / 8 * R, Y + j / 8 * R) & SIEDLUNG) s++; }
  return { haeuser: haus / Math.max(1, n) / (m / H / 1000) ** 2, ueberbaut: bau / Math.max(1, n), siedlung: s / sn, viertel: bisViertel(k, lat, lon, UMKREIS) < UMKREIS, gross };
}
/** Abstand zum nächsten Haus in Metern, höchstens 60 */
export function bisHaus(k: Kacheln, lat: number, lon: number): number {
  const X = kachelX(lon), Y = kachelY(lat), m = kachelBreit(lat), cx = Math.floor(X * H), cy = Math.floor(Y * H); let best = 60;
  for (let j = cy - 1; j <= cy + 1; j++) for (let i = cx - 1; i <= cx + 1; i++) { const tx = Math.floor(i / H), ty = Math.floor(j / H), l = k(tx, ty); if (!l) continue; const q = (j - ty * H) * H + i - tx * H; for (let p = l.ab[q]; p < l.ab[q + 1]; p++) best = Math.min(best, (Math.hypot(l.punkte[p * 3] + tx - X, l.punkte[p * 3 + 1] + ty - Y) - l.punkte[p * 3 + 2]) * m); }
  return Math.max(0, best);
}
export function flaeche(k: Kacheln, lat: number, lon: number): Flaeche {
  const X = kachelX(lon), Y = kachelY(lat), m = kachelBreit(lat), hier = flach(k, X, Y); let wiese = 0, wn = 0, fluss = false;
  // Flusswiese: rundum (120 m) überwiegend offene Wiese und ein Fluss von mindestens 90 m Breite höchstens 350 m entfernt
  if (hier & WIESE) { for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) { if (i * i + j * j > 17) continue; const a = flach(k, X + i * 30 / m, Y + j * 30 / m); wn++; if (a & WIESE && !(a & (TABU | GRUEN | WALD | SIEDLUNG))) wiese++; }
    if (wiese / wn > .55) for (let w = 0; w < 24 && !fluss; w++) for (let d = 30; d <= 350; d += 15) { const f = (e: number) => (flach(k, X + Math.sin(w / 24 * 6.283) * (d + e) / m, Y + Math.cos(w / 24 * 6.283) * (d + e) / m) & FLUSS) > 0; if (f(0) && f(30) && f(60) && f(90)) { fluss = true; break; } } }
  // In Nordamerika steht in Schutzgebieten kein Vieh, in Europa und den Anden sehr wohl
  return { tabu: (hier & (TABU | GRUEN)) > 0 || (hier & SCHUTZ) > 0 && lat > 15 && lon < -50, imOrt: (hier & SIEDLUNG) > 0, wald: (hier & WALD) > 0, wasser: (hier & WASSER) > 0, flusswiese: fluss, hochland: !(hier & (TABU | WASSER)) && (hier & (WIESE | SCHUTZ)) > 0 || !(hier & (TABU | WASSER | GRUEN | SIEDLUNG)), haus: bisHaus(k, lat, lon) };
}
export function umfeld(k: Kacheln, g: Kacheln, lat: number, lon: number): Umfeld | null | undefined { const d = dichte(k, g, lat, lon); return d && { ...d, ...flaeche(k, lat, lon) }; }

/** Ab hier gilt die Umgebung als Stadt: so viele Häuser je km², so viel überbaut oder so viel Wohn- und Gewerbegebiet */
export const STADT = { haeuser: 350, ueberbaut: .07, siedlung: .35 };
/** Was als dicht bebautes Stadtviertel zählt */
export const VIERTEL = { haeuser: 750, ueberbaut: .13 };
export const istStadt = (u: Dichte) => u.viertel || u.gross || u.haeuser > STADT.haeuser || u.ueberbaut > STADT.ueberbaut || u.siedlung > STADT.siedlung;
/** Grenze zwischen Bolivien und Chile, grob: Breite und Länge von Nord nach Süd */
const CHILE = [[-17.5, -69.47], [-18.15, -69.14], [-18.95, -68.95], [-19.28, -68.62], [-20.7, -68.52], [-21.3, -68.18], [-22.83, -67.88]];
/** Peru und Bolivien, grob umrissen, ohne Chile, Argentinien und Ecuador. Ob es hoch genug liegt, prüft worldtiere.ts */
export function peruBolivien(lat: number, lon: number): boolean {
  if (lat > -5 || lon < -81.4 || lon > -64 || lat < (lon < -67.2 ? -22.85 : -22.05)) return false; if (lat > -17.5) return true;
  // Westlich des Dreiländerecks: Peru (Tacna) liegt nördlich der Linie zur Küste bei Arica
  if (lon < -69.47) return lat > -17.5 + (lon + 69.47) * .934; let i = 1; while (i < CHILE.length - 1 && CHILE[i][0] > lat) i++; const [a, b] = [CHILE[i - 1], CHILE[i]];
  return lon > a[1] + (b[1] - a[1]) * Math.min(1, Math.max(0, (lat - a[0]) / (b[0] - a[0])));
}
/** In Peru und Bolivien so weit weg vom nächsten Haus, in Metern */
export const HAUS_AB = 40;
/** Darf eine Tierart hier stehen? null heißt, die Karte fehlt. hochland: in Peru und Bolivien (peruBolivien) */
export function weideErlaubt(u: Umfeld | null, art: string, hochland = false): boolean {
  if (!u) return false; if (hochland && (art === 'lama' || art === 'alpaka')) return u.hochland && u.haus >= HAUS_AB;
  return !u.tabu && !u.imOrt && !u.wasser && (!istStadt(u) || art === 'schaf' && u.flusswiese);
}

/** Abstand zum nächsten Stadtviertel in Metern, höchstens bis weit, sonst Infinity. Ein Stadtviertel ist auf 500 mal 500 m dicht bebaut; ein Dorfkern ist kleiner und zählt nicht */
export function bisViertel(k: Kacheln, lat: number, lon: number, weit = 1500): number {
  const X = kachelX(lon), Y = kachelY(lat), m = kachelBreit(lat), feld = m / H, R = Math.ceil(weit / feld), w = Math.max(1, Math.round(250 / feld)), cx = Math.floor(X * H), cy = Math.floor(Y * H), B = 2 * (R + w) + 1, hs = new Float64Array((B + 1) * (B + 1)), bs = new Float64Array((B + 1) * (B + 1)); let l: Land | null | undefined, lx = -1, ly = -1, best = Infinity;
  // Summen über Rechtecke, damit jedes Fenster nur vier Zugriffe braucht
  for (let j = 0; j < B; j++) { let h = 0, b = 0; for (let i = 0; i < B; i++) { const gx = cx + i - R - w, gy = cy + j - R - w, tx = Math.floor(gx / H), ty = Math.floor(gy / H); if (tx !== lx || ty !== ly) { l = k(tx, ty); lx = tx; ly = ty; } if (l) { const q = (gy - ty * H) * H + gx - tx * H; h += l.haus[q]; b += l.bau[q]; } hs[(j + 1) * (B + 1) + i + 1] = hs[j * (B + 1) + i + 1] + h; bs[(j + 1) * (B + 1) + i + 1] = bs[j * (B + 1) + i + 1] + b; } }
  const n = (2 * w + 1) ** 2, km = n * (feld / 1000) ** 2, summe = (a: Float64Array, i: number, j: number) => { const c = 2 * w + 1, o = B + 1; return a[(j + c) * o + i + c] - a[j * o + i + c] - a[(j + c) * o + i] + a[j * o + i]; };
  for (let j = 0; j <= 2 * R; j++) for (let i = 0; i <= 2 * R; i++) { const d = Math.hypot(cx + i - R + .5 - X * H, cy + j - R + .5 - Y * H) * feld; if (d < best && d <= weit && (summe(hs, i, j) / km > VIERTEL.haeuser || summe(bs, i, j) / n > VIERTEL.ueberbaut)) best = d; }
  return best;
}

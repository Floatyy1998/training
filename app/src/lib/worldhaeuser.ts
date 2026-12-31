// 3D-Welt: Häuser, die in OpenStreetMap fehlen. In vielen Ländern sind dort nur einzelne Häuser eingetragen: der Basar von Kairo stünde in leerer Wüste.
// Die freie Gebäudekarte von Overture ergänzt sie aus Satellitenbildern (Microsoft, Google, ostasiatischer Datensatz). Sie liegt als eine große Datei (PMTiles) im Netz, daraus lädt der Browser nur die paar Stücke, die er braucht.
// Jede Ausgabe steht dort nur 60 Tage. Deshalb wird die neueste jedes Mal nachgeschlagen. Antwortet der Dienst nicht, bleibt es bei den Häusern der Karte.
import { VectorTile, type VectorTileFeature } from '@mapbox/vector-tile';
import { PbfReader } from 'pbf';

export type Ecke = [number, number];
export type Umriss = { outer: Ecke[]; holes: Ecke[][]; /** Punkte je Kachel */ e: number; /** Höhe in Metern, 0 unbekannt */ h: number };

// ---------- Lesen ----------
type Eintrag = { id: number; lauf: number; lang: number; ab: number };
const auspacken = async (b: Uint8Array) => new Uint8Array(await new Response(new Blob([b as BlobPart]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
/** Nummer einer Kachel in der Datei: der Reihe nach entlang einer Hilbert-Kurve */
export function nummer(z: number, x: number, y: number) {
  const n = 2 ** z; let d = 0;
  for (let s = n / 2; s >= 1; s /= 2) { const rx = (x & s) > 0 ? 1 : 0, ry = (y & s) > 0 ? 1 : 0; d += s * s * ((3 * rx) ^ ry); if (!ry) { if (rx) { x = n - 1 - x; y = n - 1 - y; } [x, y] = [y, x]; } }
  return (4 ** z - 1) / 3 + d;
}
/** Liest ein ausgepacktes Verzeichnis */
export function verzeichnis(b: Uint8Array): Eintrag[] {
  let p = 0; const zahl = () => { let r = 0, m = 1; for (;;) { const c = b[p++]; r += (c & 127) * m; if (c < 128) return r; m *= 128; } };
  const n = zahl(), out: Eintrag[] = []; let id = 0;
  for (let i = 0; i < n; i++) out.push({ id: id += zahl(), lauf: 0, lang: 0, ab: 0 }); for (const q of out) q.lauf = zahl(); for (const q of out) q.lang = zahl();
  for (let i = 0; i < n; i++) { const v = zahl(); out[i].ab = v ? v - 1 : i ? out[i - 1].ab + out[i - 1].lang : 0; } return out;
}
export function finde(l: Eintrag[], id: number): Eintrag | null { let a = 0, b = l.length - 1; while (a <= b) { const m = (a + b) >> 1; if (l[m].id > id) b = m - 1; else a = m + 1; } const q = l[b]; return q && (!q.lauf || id - q.id < q.lauf) ? q : null; }

type Datei = { teil: (ab: number, lang: number) => Promise<Uint8Array>; wurzel: Eintrag[]; blatt: number; daten: number };
let datei: Promise<Datei> | null = null; const blaetter = new Map<number, Promise<Eintrag[]>>();
async function oeffne(): Promise<Datei> {
  const k = await (await fetch('https://stac.overturemaps.org/catalog.json')).json() as { latest?: string }; if (!k.latest || !/^[\d.-]+$/.test(k.latest)) throw new Error('keine Ausgabe');
  const url = `https://overturemaps-extras-us-west-2.s3.us-west-2.amazonaws.com/tiles/${k.latest}/buildings.pmtiles`;
  const teil = async (ab: number, lang: number) => { const r = await fetch(url, { headers: { Range: `bytes=${ab}-${ab + lang - 1}` } }); if (r.status !== 206) { await r.body?.cancel(); throw new Error('Gebäudekarte ' + r.status); } return new Uint8Array(await r.arrayBuffer()); };
  const kopf = await teil(0, 16384), v = new DataView(kopf.buffer), u = (o: number) => Number(v.getBigUint64(o, true)); if (kopf[7] !== 3 || kopf[97] !== 2 || kopf[98] !== 2) throw new Error('Gebäudekarte: anderes Format');
  return { teil, wurzel: verzeichnis(await auspacken(kopf.subarray(u(8), u(8) + u(16)))), blatt: u(40), daten: u(56) };
}
/** Wo die Kachel in der Gebäudekarte liegt. null: dort steht nichts */
async function eintrag(z: number, x: number, y: number) {
  const d = await (datei ??= oeffne().catch(e => { datei = null; throw e; })), id = nummer(z, x, y); let l = d.wurzel;
  for (let k = 0; k < 4; k++) { const q = finde(l, id); if (!q) return null; if (q.lauf) return { d, q };
    let b = blaetter.get(q.ab); if (!b) { b = d.teil(d.blatt + q.ab, q.lang).then(auspacken).then(verzeichnis); blaetter.set(q.ab, b); b.catch(() => blaetter.delete(q.ab)); if (blaetter.size > 12) blaetter.delete(blaetter.keys().next().value!); } l = await b; }
  return null;
}
/** Nur die Verzeichnisse der Gebäudekarte holen (drei kleine Stücke), damit die erste Kachel nicht darauf wartet */
export const gebaeudeVor = (z: number, x: number, y: number) => { void eintrag(z, x, y).catch(() => { /* die Kachel versucht es noch einmal */ }); };
/** Eine Kachel (Stufe 14) der Gebäudekarte. Fehler und lange Wartezeit heißen: keine Ergänzung */
export async function gebaeudeKachel(z: number, x: number, y: number, geduld = 7000): Promise<VectorTile | null> {
  const los = async () => { const e = await eintrag(z, x, y); return e && new VectorTile(new PbfReader(await auspacken(await e.d.teil(e.d.daten + e.q.ab, e.q.lang)))); };
  let uhr: ReturnType<typeof setTimeout> | undefined; try { return await Promise.race([los(), new Promise<null>(r => { uhr = setTimeout(() => r(null), geduld); })]); } catch { return null; } finally { clearTimeout(uhr); }
}

// ---------- Formen, alles in Metern innerhalb der Kachel ----------
const flaeche = (r: Ecke[]) => { let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return a / 2; };
const mitte = (r: Ecke[]): Ecke => { let x = 0, y = 0; for (const p of r) { x += p[0]; y += p[1]; } return [x / r.length, y / r.length]; };
const drin = (r: Ecke[], x: number, y: number) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
/** Flächen mit ihren Grenzen: so fällt fast jede Prüfung nach vier Vergleichen weg */
type Feld = { r: Ecke[]; x0: number; x1: number; y0: number; y1: number };
const feldVon = (r: Ecke[]): Feld => { let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const p of r) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); } return { r, x0, x1, y0, y1 }; };
const inEinem = (l: Feld[], x: number, y: number) => { for (const f of l) if (x >= f.x0 && x <= f.x1 && y >= f.y0 && y <= f.y1 && drin(f.r, x, y)) return true; return false; };
/** Kleinstes Rechteck, an einer Kante ausgerichtet: Achse (ux, uy) entlang der langen Seite */
export function rechteck(r: Ecke[]) {
  let best: { ux: number; uy: number; a0: number; a1: number; b0: number; b1: number } | null = null, F = Infinity;
  for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 1) continue; const ux = (q[0] - p[0]) / l, uy = (q[1] - p[1]) / l; let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (const s of r) { const a = s[0] * ux + s[1] * uy, b = s[1] * ux - s[0] * uy; a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b); }
    if ((a1 - a0) * (b1 - b0) < F) { F = (a1 - a0) * (b1 - b0); best = a1 - a0 >= b1 - b0 ? { ux, uy, a0, a1, b0, b1 } : { ux: -uy, uy: ux, a0: b0, a1: b1, b0: -a1, b1: -a0 }; } }
  return best;
}
const eckig = (q: { ux: number; uy: number }, a0: number, a1: number, b0: number, b1: number): Ecke[] => ([[a0, b0], [a1, b0], [a1, b1], [a0, b1]] as Ecke[]).map(([a, b]) => [a * q.ux - b * q.uy, a * q.uy + b * q.ux]);
/** Behält nur, was auf der Seite nx·x + ny·y >= c liegt */
export function halbe(r: Ecke[], nx: number, ny: number, c: number): Ecke[] { const out: Ecke[] = []; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length], a = p[0] * nx + p[1] * ny - c, b = q[0] * nx + q[1] * ny - c; if (a >= 0) out.push(p); if (a >= 0 !== b >= 0) { const t = a / (a - b); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } } return out; }
const zufall = (a: number, b: number) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
/** Umrisse aus Satellitenbildern sind wellig. Fast rechteckige werden zu Rechtecken. Mehrere aneinander gebaute Häuser kommen oft als ein großer Fleck: der wird in Grundstücke geteilt */
export function saeubere(r: Ecke[], teilen: boolean): Ecke[][] {
  const F = Math.abs(flaeche(r)), q = rechteck(r); if (!q || F < 16) return []; const L = q.a1 - q.a0, B = q.b1 - q.b0, voll = F / (L * B);
  if (!teilen || F < 330 || L < 21) { if (voll > .78) { const z = (1 - Math.sqrt(voll)) / 2; return [eckig(q, q.a0 + L * z, q.a1 - L * z, q.b0 + B * z, q.b1 - B * z)]; } return [r]; }
  const m = mitte(r), reihen = B > 25 ? Math.max(2, Math.round(B / 15)) : 1, out: Ecke[][] = [];
  for (let k = 0; k < reihen; k++) { const b0 = q.b0 + B * k / reihen, b1 = q.b0 + B * (k + 1) / reihen, n = Math.max(1, Math.round(L / (10.5 + 5 * zufall(m[0] + k, m[1])))), g = [q.a0]; for (let i = 1; i < n; i++) g.push(q.a0 + L * (i + (zufall(m[0] + i, m[1] + k) - .5) * .42) / n); g.push(q.a1);
    for (let i = 0; i < n; i++) { const [a0, a1] = [g[i], g[i + 1]], zelle = (a1 - a0) * (b1 - b0); let t = halbe(r, q.ux, q.uy, a0); t = halbe(t, -q.ux, -q.uy, -a1); t = halbe(t, -q.uy, q.ux, b0); t = halbe(t, q.uy, -q.ux, -b1); if (t.length < 3) continue; const f = Math.abs(flaeche(t)); if (f < 24) continue;
      if (f > zelle * .86) out.push(eckig(q, a0, a1, b0, b1)); else { const w = rechteck(t); if (!w) continue; const wL = w.a1 - w.a0, wB = w.b1 - w.b0, v = f / (wL * wB), z = (1 - Math.sqrt(v)) / 2; if (v > .5 && wB > 3.2) out.push(eckig(w, w.a0 + wL * z, w.a1 - wL * z, w.b0 + wB * z, w.b1 - wB * z)); } } }
  return out;
}

/** Halbe Breite samt Gehweg, die eine Straße von Häusern frei hält */
const FREI: Record<string, number> = { motorway: 11, trunk: 9, primary: 8, secondary: 6.5, tertiary: 5, minor: 3.6, service: 2.6, path: 1.5, track: 1.8, pedestrian: 2.4, rail: 4, transit: 4 };
type Wege = { d: Float32Array; feld: Map<number, number[]> };
const WF = 40;
function wege(vt: VectorTile, seite: number): Wege { const d: number[] = [], feld = new Map<number, number[]>(), l = vt.layers.transportation; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i), p = f.properties, h = FREI[String(p.class)]; if (f.type !== 2 || !h || p.brunnel === 'tunnel') continue; const k = seite / l.extent;
    for (const g of f.loadGeometry()) for (let j = 1; j < g.length; j++) { const a = g[j - 1], b = g[j], n = d.length / 5; d.push(a.x * k, a.y * k, b.x * k, b.y * k, h); for (let v = Math.floor((Math.min(a.y, b.y) * k - 12) / WF); v <= Math.floor((Math.max(a.y, b.y) * k + 12) / WF); v++) for (let u = Math.floor((Math.min(a.x, b.x) * k - 12) / WF); u <= Math.floor((Math.max(a.x, b.x) * k + 12) / WF); u++) { const q = v * 4096 + u, t = feld.get(q); t ? t.push(n) : feld.set(q, [n]); } } }
  return { d: Float32Array.from(d), feld }; }
/** Schneidet ab, was auf einer Straße stünde: Satellitenbilder liegen oft ein paar Meter daneben. Bleibt zu wenig übrig, fällt das Haus weg */
function anStrassen(r: Ecke[], w: Wege): Ecke[] | null {
  const F0 = Math.abs(flaeche(r)); let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const p of r) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
  const nah = new Set<number>(); for (let v = Math.floor(y0 / WF); v <= Math.floor(y1 / WF); v++) for (let u = Math.floor(x0 / WF); u <= Math.floor(x1 / WF); u++) for (const n of w.feld.get(v * 4096 + u) ?? []) nah.add(n);
  for (const n of nah) { const [ax, ay, bx, by, h] = w.d.subarray(n * 5, n * 5 + 5), l = Math.hypot(bx - ax, by - ay); if (l < .5) continue; const ux = (bx - ax) / l, uy = (by - ay) / l, m = mitte(r), seite = (m[1] - ay) * ux - (m[0] - ax) * uy, s = seite < 0 ? -1 : 1, nx = -uy * s, ny = ux * s, c = ax * nx + ay * ny + h;
    // Betrifft das Stück den Umriss überhaupt? Entlang der Straße muss er neben ihm liegen
    let a0 = Infinity, a1 = -Infinity, tief = Infinity; for (const p of r) { const a = (p[0] - ax) * ux + (p[1] - ay) * uy; a0 = Math.min(a0, a); a1 = Math.max(a1, a); tief = Math.min(tief, p[0] * nx + p[1] * ny - c); } if (tief > -.05 || a1 < 0 || a0 > l) continue;
    r = halbe(r, nx, ny, c); if (r.length < 3 || Math.abs(flaeche(r)) < Math.max(18, F0 * .42)) return null; }
  const q = rechteck(r); return q && q.b1 - q.b0 > 2.8 ? r : null;
}
const polygone = (f: VectorTileFeature, k: number) => { const out: { outer: Ecke[]; holes: Ecke[][] }[] = []; let sinn = 0; for (const g of f.loadGeometry()) { const r = g.slice(0, -1).map(p => [p.x * k, p.y * k] as Ecke); if (r.length < 3) continue; const a = flaeche(r); if (!a) continue; sinn ||= Math.sign(a); if (Math.sign(a) === sinn) out.push({ outer: r, holes: [] }); else out.at(-1)?.holes.push(r); } return out; };

/** Fehlen hier wahrscheinlich Häuser? Viele kleine Straßen, aber kaum bebaute Fläche. Danach entscheiden schwache Geräte, ob sie die Gebäudekarte laden */
export function luecke(vt: VectorTile | null, seite: number): boolean {
  if (!vt) return false; let strasse = 0, haus = 0; const t = vt.layers.transportation, b = vt.layers.building;
  if (t) for (let i = 0; i < t.length; i++) { const f = t.feature(i); if (f.type !== 2 || !/^(minor|service|tertiary|pedestrian)$/.test(String(f.properties.class))) continue; for (const g of f.loadGeometry()) for (let j = 1; j < g.length; j++) strasse += Math.hypot(g[j].x - g[j - 1].x, g[j].y - g[j - 1].y) * seite / t.extent; }
  if (b) for (let i = 0; i < b.length; i++) for (const p of polygone(b.feature(i), seite / b.extent)) haus += Math.abs(flaeche(p.outer));
  // In einem fertig erfassten Ort kommen auf einen Meter kleiner Straße fünfzehn bis dreißig Quadratmeter Haus
  return strasse > 2500 && haus < strasse * 13;
}

/** Steht der Strecke ein Umriss im Weg, dessen Höhe die Karte nicht kennt (dann nennt sie 5 m) oder der niedriger ist? Das ist ein Haus mit Durchgang oder ein freies Dach über dem Weg (Haltestelle, Tankstelle), und nur die Gebäudekarte nennt die Art. Dort laden sie auch schwache Geräte, damit überall dasselbe steht. weg: Punkte der Strecke in Metern in der Kachel, x und y abwechselnd */
export function imWeg(vt: VectorTile | null, seite: number, weg: ArrayLike<number>, /** halbe Breite des Freiraums. Er zählt nur bei kleinen Umrissen, größere müssen wirklich auf der Strecke liegen */ platz: number, /** welche Umrisse zählen */ zaehlt = (p: Record<string, unknown>) => !p.hide_3d && !(Number(p.render_min_height) > 0) && (Number(p.render_height) || 0) <= 5.05): boolean {
  const b = vt?.layers.building, G = 32, feld = new Set<number>(), nr = (x: number, y: number) => (Math.floor(y / G) + 64) * 4096 + Math.floor(x / G) + 64; if (!b) return false;
  for (let i = 0; i < weg.length; i += 2) for (const u of [-1, 0, 1]) for (const v of [-1, 0, 1]) feld.add(nr(weg[i] + u * G, weg[i + 1] + v * G)); if (!feld.size) return false;
  for (let i = 0; i < b.length; i++) { const f = b.feature(i); if (f.type !== 3 || !zaehlt(f.properties)) continue;
    for (const { outer: r } of polygone(f, seite / b.extent)) { let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const q of r) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
      let nah = false; for (let y = y0; !nah && y < y1 + G; y += G) for (let x = x0; !nah && x < x1 + G; x += G) nah = feld.has(nr(Math.min(x, x1), Math.min(y, y1))); const F = Math.abs(flaeche(r)), frei = F <= 250 ? platz : .5; if (!nah || F < 1.5) continue;
      for (let j = 0; j < weg.length; j += 2) { const x = weg[j], y = weg[j + 1]; if (x < x0 - frei || x > x1 + frei || y < y0 - frei || y > y1 + frei) continue; if (drin(r, x, y)) return true;
        for (let k = 0; k < r.length; k++) { const a = r[k], c = r[(k + 1) % r.length], dx = c[0] - a[0], dy = c[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1))); if ((a[0] + dx * t - x) ** 2 + (a[1] + dy * t - y) ** 2 < frei * frei) return true; } } } }
  return false;
}

/** Merkt sich Umrisse und sagt, ob an einer Stelle schon ein Haus steht */
function belegung() {
  const G = 48, feld = new Map<number, Ecke[][]>(), da = (r: Ecke[]) => { let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const p of r) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); } return [Math.floor(x0 / G), Math.floor(x1 / G), Math.floor(y0 / G), Math.floor(y1 / G)]; };
  const nah = function* (r: Ecke[]) { const [a0, a1, b0, b1] = da(r); for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) yield* feld.get(b * 4096 + a) ?? []; };
  return {
    merke(r: Ecke[]) { const [a0, a1, b0, b1] = da(r); for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) { const k = b * 4096 + a, t = feld.get(k); t ? t.push(r) : feld.set(k, [r]); } },
    belegt(r: Ecke[]) { const m = mitte(r); for (const o of nah(r)) { if (drin(o, m[0], m[1])) return true; const n = mitte(o); if (drin(r, n[0], n[1])) return true; let ja = 0; for (const p of r) if (drin(o, p[0] + (m[0] - p[0]) * .08, p[1] + (m[1] - p[1]) * .08)) ja++; if (ja * 2 >= r.length) return true; } return false; },
    /** Streng: Schon eine Ecke im anderen Haus oder eine gekreuzte Kante zählt */
    beruehrt(r: Ecke[]) { const m = mitte(r), k = r.map(p => [p[0] + (m[0] - p[0]) * .1, p[1] + (m[1] - p[1]) * .1] as Ecke); const g = feldVon(k); for (const o of nah(r)) { let ax = Infinity, bx = -Infinity, ay = Infinity, by = -Infinity; for (const p of o) { if (p[0] < ax) ax = p[0]; if (p[0] > bx) bx = p[0]; if (p[1] < ay) ay = p[1]; if (p[1] > by) by = p[1]; } if (bx < g.x0 || ax > g.x1 || by < g.y0 || ay > g.y1) continue; if (drin(o, m[0], m[1])) return true; for (const p of k) if (drin(o, p[0], p[1])) return true; for (const p of o) if (drin(k, p[0], p[1])) return true;
      for (let i = 0; i < k.length; i++) { const a = k[i], b = k[(i + 1) % k.length]; for (let j = 0; j < o.length; j++) { const c = o[j], d = o[(j + 1) % o.length], u = (d[0] - c[0]) * (a[1] - c[1]) - (d[1] - c[1]) * (a[0] - c[0]), v = (d[0] - c[0]) * (b[1] - c[1]) - (d[1] - c[1]) * (b[0] - c[0]), w = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), z = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]); if (u * v < 0 && w * z < 0) return true; } } } return false; },
  };
}

/** Häuser der Gebäudekarte, die in der Karte fehlen. seite: Breite der Kachel in Metern */
export function ergaenze(karte: VectorTile | null, mehr: VectorTile | null, seite: number): Umriss[] {
  const l = mehr?.layers.building; if (!l || !karte) return []; const E = 4096, { merke, belegt } = belegung();
  const h0 = karte.layers.building; if (h0) for (let i = 0; i < h0.length; i++) { const f = h0.feature(i); if (f.type === 3) for (const p of polygone(f, seite / h0.extent)) merke(p.outer); }
  const nass: Feld[] = [], w0 = karte.layers.water; if (w0) for (let i = 0; i < w0.length; i++) { const f = w0.feature(i); if (f.type === 3) for (const p of polygone(f, seite / w0.extent)) nass.push(feldVon(p.outer)); }
  /* NY2: Was der Rechner auf Luftbildern vom Strand für Häuser hält, sind Zelte, Tribünen und Sandflächen. In Ipanema stand so ein Häuserblock von 200 mal 45 m im Sand. Echte Buden am Strand kennt die erste Karte */ const strand: Feld[] = [], s0 = karte.layers.landcover; if (s0) for (let i = 0; i < s0.length; i++) { const f = s0.feature(i); if (f.type === 3 && f.properties.subclass === 'beach') for (const p of polygone(f, seite / s0.extent)) strand.push(feldVon(p.outer)); }
  const gewerbe: Feld[] = [], u0 = karte.layers.landuse; if (u0) for (let i = 0; i < u0.length; i++) { const f = u0.feature(i); if (f.type === 3 && /industrial|commercial|retail|railway/.test(String(f.properties.class))) for (const p of polygone(f, seite / u0.extent)) gewerbe.push(feldVon(p.outer)); }
  const W = wege(karte, seite), out: Umriss[] = [];
  for (let i = 0; i < l.length; i++) { const f = l.feature(i), p = f.properties; if (f.type !== 3 || p['@geometry_source'] === 'OpenStreetMap' || p.is_underground === true) continue;
    // Google nennt, wie sicher ein Haus erkannt wurde: Autos, Zelte und Felsen fallen darunter
    const sicher = /"confidence":(0?\.\d+|1)/.exec(String(p.sources ?? ''))?.[1]; if (sicher && +sicher < .7) continue; const h = Math.max(0, Number(p.height) || (Number(p.num_floors) || 0) * 3.1);
    for (const g of polygone(f, seite / l.extent)) { const m = mitte(g.outer); if (m[0] < 0 || m[1] < 0 || m[0] >= seite || m[1] >= seite || belegt(g.outer) || inEinem(nass, m[0], m[1]) || inEinem(strand, m[0], m[1])) continue;
      for (const t of saeubere(g.outer, !h && !inEinem(gewerbe, m[0], m[1]))) { const r = anStrassen(t, W); if (!r) continue; const k = E / seite; out.push({ outer: r.map(q => [q[0] * k, q[1] * k]), holes: [], e: E, h }); } } }
  return out;
}

/** Betriebe, die es nur in einem Haus gibt */
const IM_HAUS = /^(shop|restaurant|cafe|bar|beer|fast_food|bakery|grocery|clothing_store|alcohol_shop|ice_cream|lodging|art_gallery|butcher|hairdresser|laundry|music|cinema|library|school|town_hall|post|bank|pharmacy|doctors)$/;
/** Wo stehen nach der Karte Häuser, die niemand gezeichnet hat? Der Beleg sind die Adressen: Liegen rundum viele Hausnummern und Läden, aber kaum bebaute Fläche, fehlen dort die Umrisse (Jiufen: 41 Adressen im Umkreis von 55 m und ein leerer Hang).
 *  Auf freiem Feld gibt es keine Adressen, in einem fertig erfassten Ort genug Fläche. Gibt für eine Stelle (Meter in der Kachel) an, ob dort ein Haus hingehört, oder null, wenn die Kachel kaum Adressen hat */
export function adressen(karte: VectorTile | null, da: Umriss[], seite: number): ((x: number, y: number) => boolean) | null {
  if (!karte) return null; const G = 60, R = 55, dort = new Map<number, number[]>(), haus = new Map<number, number[]>(), nr = (x: number, y: number) => (Math.floor(y / G) + 8) * 4096 + Math.floor(x / G) + 8, lege = (m: Map<number, number[]>, x: number, y: number, w: number) => { const k = nr(x, y), l = m.get(k); l ? l.push(x, y, w) : m.set(k, [x, y, w]); };
  const summe = (m: Map<number, number[]>, x: number, y: number, r: number) => { let n = 0; for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const l = m.get(nr(x + u * G, y + v * G)); if (l) for (let i = 0; i < l.length; i += 3) if ((l[i] - x) ** 2 + (l[i + 1] - y) ** 2 < r * r) n += l[i + 2]; } return n; }, gesehen = new Set<number>();
  for (const n of ['housenumber', 'poi']) { const l = karte.layers[n]; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i); if (f.type !== 1 || n === 'poi' && !IM_HAUS.test(String(f.properties.class))) continue; const p = f.loadGeometry()[0]?.[0]; if (!p) continue; const x = p.x / l.extent * seite, y = p.y / l.extent * seite, k = Math.round(y / 3) * 8192 + Math.round(x / 3); /* mehrere Adressen an derselben Tür zählen einmal */ if (!gesehen.has(k)) { gesehen.add(k); lege(dort, x, y, 1); } } }
  if (gesehen.size < 16) return null; for (const u of da) { const k = seite / u.e, r = u.outer.map(p => [p[0] * k, p[1] * k] as Ecke), m = mitte(r); lege(haus, m[0], m[1], Math.abs(flaeche(r))); }
  /* Mitten im Ort heißt: Adressen nach allen vier Seiten. Je Adresse gehören in enger Altstadt mindestens 60 m² Haus */
  return (x, y) => { const n = summe(dort, x, y, R); return n >= 16 && [[1, 1], [1, -1], [-1, 1], [-1, -1]].every(([a, b]) => summe(dort, x + a * 32, y + b * 32, 32) > 0) && summe(haus, x, y, R) < Math.min(n * 60, /* ein Fünftel bebaut ist keine Lücke mehr */ Math.PI * R * R * .2); };
}
/** Häuserzeilen an Gassen und kleinen Straßen, wo beide Gebäudekarten eine Lücke haben. Nur mit Beleg (adressen), nur bis 120 m neben der Strecke und nie auf ihr. weg: Punkte der Strecke in Metern in der Kachel, x und y abwechselnd.
 *  Ein paar einzelne fehlende Häuser sind keine Lücke, sondern Zufall der Zählung: Darunter bleibt alles, wie die Karte es zeigt */
export function hausluecken(karte: VectorTile | null, da: Umriss[], seite: number, weg: ArrayLike<number>): Umriss[] {
  const beleg = weg.length ? adressen(karte, da, seite) : null; if (!beleg) return [];
  const nah = (x: number, y: number) => { for (let i = 0; i < weg.length; i += 2) if ((weg[i] - x) ** 2 + (weg[i + 1] - y) ** 2 < 14400) return true; return false; }, frei = (r: Ecke[]) => { for (let i = 0; i < weg.length; i += 2) { const x = weg[i], y = weg[i + 1]; if (Math.abs(r[0][0] - x) > 40 || Math.abs(r[0][1] - y) > 40) continue; if (drin(r, x, y)) return false; for (let k = 0; k < r.length; k++) { const a = r[k], c = r[(k + 1) % r.length], dx = c[0] - a[0], dy = c[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1))); if ((a[0] + dx * t - x) ** 2 + (a[1] + dy * t - y) ** 2 < 1.7 ** 2) return false; } } return true; };
  const neu = altstadt(karte, da, seite, nah, { beleg, frei }); return neu.length < 30 ? [] : neu;
}

const RUND8 = [0, 1, 2, 3, 4, 5, 6, 7].map(i => [Math.cos(i * Math.PI / 4), Math.sin(i * Math.PI / 4)]);
/** In den Altstädten Nordafrikas und des Nahen Ostens stehen die Häuser Wand an Wand, und die Gassen der Basare sind überdacht. Aus der Luft sind einzelne Häuser dort nicht zu erkennen, deshalb fehlen sie in jeder Karte.
 *  Wo rundum dicht gebaut ist und ein Netz schmaler Gassen liegt, bekommen die Gassen auf beiden Seiten Grundstücke, bis auf Plätze, Grün, Wasser und Friedhöfe */
export function altstadt(karte: VectorTile | null, da: Umriss[], seite: number, /** Liegt die Stelle (Meter in der Kachel) nah genug an der Strecke? */ nah: (x: number, y: number) => boolean = () => true, /** Lücke in beiden Gebäudekarten: Ein Haus entsteht nur, wo eine Adresse ohne Haus liegt (adressen), an Gassen ebenso wie an kleinen Straßen, und weniger tief. frei: Steht der Grundriss weit genug von der Strecke? */ luecke: { beleg: (x: number, y: number) => boolean; frei: (r: Ecke[]) => boolean } | null = null): Umriss[] {
  const t = karte?.layers.transportation; if (!karte || !t) return []; const E = 4096, B = belegung(), W = wege(karte, seite), Z = 24, zelle = seite / Z, bebaut = new Float32Array(Z * Z), gasse = new Float32Array(Z * Z), feld = (x: number, y: number) => Math.max(0, Math.min(Z - 1, Math.floor(y / zelle))) * Z + Math.max(0, Math.min(Z - 1, Math.floor(x / zelle)));
  for (const u of da) { const k = seite / u.e, r = u.outer.map(p => [p[0] * k, p[1] * k] as Ecke), m = mitte(r); B.merke(r); bebaut[feld(m[0], m[1])] += Math.abs(flaeche(r)); }
  type Zug = { x0: number; y0: number; ux: number; uy: number; l: number; h: number }; const zuege: Zug[] = [], frei: Feld[] = [], nass: Feld[] = [], fund: Feld[] = [], k = seite / t.extent;
  for (let i = 0; i < t.length; i++) { const f = t.feature(i), p = f.properties, c = String(p.class); if (f.type === 3) { for (const q of polygone(f, k)) frei.push(feldVon(q.outer)); continue; } if (f.type !== 2 || !/^(path|pedestrian|minor|service)$/.test(c) || p.brunnel === 'bridge' || p.service === 'parking_aisle') continue;
    for (const g of f.loadGeometry()) for (let j = 1; j < g.length; j++) { const x0 = g[j - 1].x * k, y0 = g[j - 1].y * k, dx = g[j].x * k - x0, dy = g[j].y * k - y0, l = Math.hypot(dx, dy); if (l < .3) continue; gasse[feld(x0 + dx / 2, y0 + dy / 2)] += l; if (l > 5) zuege.push({ x0, y0, ux: dx / l, uy: dy / l, l, h: FREI[c] }); } }
  for (const n of ['water', 'park', 'landcover', 'landuse']) { const l = karte.layers[n]; if (l) for (let i = 0; i < l.length; i++) { const f = l.feature(i), c = String(f.properties.class); if (f.type !== 3 || n === 'park' && !/historic|park/.test(c) /* Schutzgebiete umfassen ganze Altstädte, Ausgrabungen bleiben frei */ || n === 'landcover' && !/grass|wood|wetland/.test(c) && /* NY2: kein erfundenes Haus auf dem Strand. In der Wüste liegen dagegen ganze Altstädte auf Sand */ !(luecke && c === 'sand') || n === 'landuse' && !/cemetery|pitch|stadium|playground|track|military|railway|parking|garages|zoo|theme_park/.test(c)) continue; for (const q of polygone(f, seite / l.extent)) (n === 'water' ? nass : c === 'historic' ? fund : frei).push(feldVon(q.outer)); } }
  const rund = (feldwerte: Float32Array, x: number, y: number) => { const a = Math.floor(x / zelle), b = Math.floor(y / zelle); let s = 0, n = 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) if (a + p >= 0 && b + q >= 0 && a + p < Z && b + q < Z) { s += feldwerte[(b + q) * Z + a + p]; n++; } return s / Math.max(1, n) / zelle ** 2; };
  const rundum = (l: Feld[], x: number, y: number, r: number) => inEinem(l, x, y) || RUND8.some(([a, b]) => inEinem(l, x + a * r, y + b * r));
  const out: Umriss[] = [];
  for (const z of zuege) { const mx = z.x0 + z.ux * z.l / 2, my = z.y0 + z.uy * z.l / 2; if (!nah(mx, my) || !luecke && (rund(bebaut, mx, my) < .17 || rund(gasse, mx, my) < .012) || /* Uferpromenaden bleiben frei */ rundum(nass, mx, my, luecke ? 12 : 60)) continue;
    for (const s of [-1, 1]) for (let a = .3, n = 0; a < z.l - 4 && n < 80; n++) { const breit = Math.min(z.l - a, 6.5 + 5 * zufall(z.x0 + a, z.y0 + s)), voll = luecke ? 6 + 3 * zufall(z.y0 - a, z.x0 + s) : 9 + 6 * zufall(z.y0 - a, z.x0 + s); let ok = false;
      if (breit > 4) for (const [tief, ab] of /* an einer Strecke, die neben der Linie der Karte läuft, rückt das Haus ein Stück zurück */ (luecke ? [0, .8, 1.6, 2.4] : [0]).flatMap(ab => [voll, voll * .62, 4.8].map(t => [t, ab]))) { const pt = (u: number, v: number): Ecke => [z.x0 + z.ux * u - z.uy * s * v, z.y0 + z.uy * u + z.ux * s * v], b0 = z.h + .15 + ab, r = [pt(a + .02, b0), pt(a + breit - .02, b0), pt(a + breit - .02, b0 + tief), pt(a + .02, b0 + tief)], m = mitte(r);
        if (m[0] < 0 || m[1] < 0 || m[0] >= seite || m[1] >= seite || inEinem(frei, m[0], m[1]) || inEinem(frei, r[0][0], r[0][1]) || inEinem(frei, r[1][0], r[1][1]) || rundum(fund, m[0], m[1], 16) || luecke && !luecke.beleg(m[0], m[1]) || B.beruehrt(r) || luecke && !luecke.frei(r)) continue; const g = anStrassen(r, W); if (!g || Math.abs(flaeche(g)) < breit * tief * .7) continue;
        B.merke(g); out.push({ outer: g.map(q => [q[0] * E / seite, q[1] * E / seite]), holes: [], e: E, h: 0 }); ok = true; break; }
      a += ok ? breit : 2.5; } }
  return out;
}

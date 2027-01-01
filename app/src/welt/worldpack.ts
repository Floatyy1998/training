// Häuser der 3D-Welt klein verpackt: Ecken als 16-Bit-Zahlen (24 statt 72 Bytes), Fensterbilder als ein Eintrag je Bild (36 statt 312 Bytes).
// Der Worker packt, das Programm auf der Grafikkarte packt aus (LAGE_V, BILD_V). Gemessen wird überall im selben Raster von 1/1024 m ab einem Bezugspunkt
// in ganzen Metern: gemeinsame Ecken zweier Häuser fallen deshalb auf dieselbe Zahl, auch über Blockgrenzen hinweg, und nichts klafft
import type { Raster } from './worldweit.ts';
export type Netzdaten = { pos: ArrayLike<number>; norm: ArrayLike<number>; uv: ArrayLike<number>; col: ArrayLike<number>; aux: ArrayLike<number>; ort: ArrayLike<number>; idx: ArrayLike<number> };
/** wand: flache Wand mit Verwitterung, dach: Dachflächen, zutat: einfache Körper für Gauben und Kamine in der Ferne, bild: Fensterbilder, raster: gleiche Fenster einer Wand in der Weite, ganz: Wände, Dach und Zutaten der gröbsten Fassung in einem einzigen Aufruf */
export type Art = 'wand' | 'dach' | 'zutat' | 'bild' | 'raster' | 'ganz';
/** Ein Zeichenaufruf: Bereich ab, n in den Nummern (bei Bildern in den Einträgen) und Hüllkugel im Block */
export type Bereich = { art: Art; /** Wandart oder Deckung */ m: number; ab: number; n: number; /** Gröbste Fassung: die Abschnitte [ab, n] der Stücke einer Zelle, siehe Block.kaesten */ gruppen?: [number, number][]; kugel: [number, number, number, number]; /** derselbe Bereich in Stücken, für Zellen rund um den Betrachter: Was hinter ihm liegt oder ganz plastisch dasteht, wird nicht gezeichnet */ felder?: Fernfeld[] };
/** wand: Umriss der Fassadenabschnitte (x0, z0, x1, z1), bis zu ihnen misst die Grafikkarte; ring: der äußerste Ring im Feld */
export type Fernfeld = { ab: number; n: number; kugel: Bereich['kugel']; wand: [number, number, number, number]; ring: number };
/** Kantenlänge eines Felds in Metern */
export const FERNFELD = 40;
/** Ab so vielen Dreiecken wird ein Netz geteilt */
export const FELD_AB = 4000;
export type Block = { /** dieselben Häuser in der gröbsten Fassung, für Zellen weit weg vom Betrachter */ weit?: Block; /** Bezugspunkt in ganzen Metern */ u: [number, number, number]; ecken: Int16Array; idx: Uint16Array | Uint32Array; bilder: Int16Array; raster: Int16Array; netze: Bereich[]; /** Umriss in der Welt: x0, y0, z0, x1, y1, z1 */ box: number[]; /** Umriss nur dieses Stücks: Danach wird zwischen voller und gröbster Fassung umgeschaltet. Fehlt: box */ kern?: number[]; /** weitere Stücke derselben Zelle in voller Fassung. Die gröbste Fassung aller Stücke steht gemeinsam in weit */ stuecke?: Block[]; /** Gröbste Fassung: Umriss je Abschnitt. Die ersten `nie` gehören Häusern, denen nie jemand nahe kommt, dann folgen der Block in voller Fassung und seine stuecke der Reihe nach */ kaesten?: number[][]; nie?: number; /** Wände am Weg, hinter denen man nichts sieht, siehe worldschirm.ts */ schirm?: Float32Array };
/** Umriss: x0, y0, z0, x1, y1, z1 */
const umriss = (l: Netzdaten[]) => { const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const { pos } of l) for (let i = 0; i < pos.length; i += 3) for (let c = 0; c < 3; c++) { const v = pos[i + c]; if (v < b[c]) b[c] = v; if (v > b[c + 3]) b[c + 3] = v; } return b; };
/** Ein Stück der gröbsten Fassung */
export type Weitstueck = { netze: { art: Art; m: number; n: Netzdaten }[]; raster: Raster[] };
/** Platz der Dachdeckungen hinter den Wandarten in den Tafeln für 'ganz' */
export const DACHPLATZ = 10, STOFFE = 18;

/** Plastische Wände und Dachzutaten einer Zelle, gleiche Rechnung mit feinerer Abwicklung und allen vier Zahlen der Verwitterung */
export type Naheck = { u: [number, number, number]; ecken: Int16Array; idx: Uint16Array | Uint32Array; netze: { art: 'wand' | 'dach'; m: number; ab: number; n: number }[] };

export const ECKE = 12, BILD = 18, RASTER = 20, NAHECK = 16;
const FARBE = 1.1, klemme = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v;
/** Lage auf einer Achse: Rest in 1/1024 m und Zahl der 64-m-Schritte */
const teile = (d: number): [number, number] => { const q = klemme(Math.round(d * 1024), -16 * 65536, 15 * 65536 + 32767), hi = Math.round(q / 65536); return [klemme(q - hi * 65536, -32767, 32767), hi + 16]; };
const stufe = (c: number) => klemme(Math.round(Math.sqrt(Math.max(0, c) / FARBE) * 254), 0, 254), paar = (a: number, b: number) => stufe(a) + 256 * stufe(b) - 32767;
/** Richtung als Punkt auf dem Oktaeder, 255 x 255 Felder: alle Achsen und Diagonalen sind genau */
const richtung = (x: number, y: number, z: number) => { const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; let a = x / s, b = z / s; if (y < 0) [a, b] = [(1 - Math.abs(b)) * (a < 0 ? -1 : 1), (1 - Math.abs(a)) * (b < 0 ? -1 : 1)]; return Math.round((a + 1) * 127) + 255 * Math.round((b + 1) * 127) - 32767; };

/** Packt die Netze eines Blocks. ort[2] ist der Ring des Hauses, aux[3] der Abstand vom Dachrand (Wand), aux[0] die Art der Fläche (Dach) */
export function packeBlock(netze: { art: Art; m: number; n: Netzdaten }[], weit: Raster[] = [], /** in Felder teilen, wenn Häuser am Weg dabei sind */ teilen = false): Block | null {
  const L = netze.filter(q => q.n.idx.length), box = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; if (!L.length) return null;
  for (const { n: { pos } } of L) for (let i = 0; i < pos.length; i += 3) for (let c = 0; c < 3; c++) { const v = pos[i + c]; if (v < box[c]) box[c] = v; if (v > box[c + 3]) box[c + 3] = v; }
  const u = [0, 1, 2].map(c => Math.round((box[c] + box[c + 3]) / 2)) as Block['u'], fest = L.filter(q => q.art !== 'bild'), bild = L.filter(q => q.art === 'bild');
  const E = fest.reduce((s, q) => s + q.n.pos.length / 3, 0), I = fest.reduce((s, q) => s + q.n.idx.length, 0), ecken = new Int16Array(E * ECKE), idx = E > 65535 ? new Uint32Array(I) : new Uint16Array(I), aus: Bereich[] = []; let e0 = 0, i0 = 0;
  const kugel = (pos: ArrayLike<number>): Bereich['kugel'] => { const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = 0; i < pos.length; i += 3) for (let c = 0; c < 3; c++) { const v = pos[i + c]; if (v < b[c]) b[c] = v; if (v > b[c + 3]) b[c + 3] = v; } const m = [0, 1, 2].map(c => (b[c] + b[c + 3]) / 2); let r = 0; for (let i = 0; i < pos.length; i += 3) r = Math.max(r, (pos[i] - m[0]) ** 2 + (pos[i + 1] - m[1]) ** 2 + (pos[i + 2] - m[2]) ** 2); return [m[0] - u[0], m[1] - u[1], m[2] - u[2], Math.sqrt(r) + .05]; };
  // Geteilt wird nur, was groß und schwer ist: Jedes Feld kostet einen Aufruf. Häuser am Weg (Ring 0 bis 2) und alles dahinter getrennt: Nur die ersten können ganz plastisch dastehen
  const breit = teilen && Math.max(box[3] - box[0], box[5] - box[2]) > FERNFELD * 2, schwer = (dreiecke: number) => breit && dreiecke >= FELD_AB, feldgr = Math.max(FERNFELD, (box[3] - box[0]) / 5, (box[5] - box[2]) / 5);
  /** Verteilt Stücke auf Felder. ecke(k): eine Ecke des Stücks k */
  const verteile = ({ pos, ort }: Netzdaten, zahl: number, ecke: (k: number) => number) => { const je = new Map<string, number[]>(); for (let k = 0; k < zahl; k++) { const e = ecke(k), nah = ort.length > 0 && ort[e * 3 + 2] < 3, s = +nah + ':' + Math.floor((nah ? ort[e * 3] : pos[e * 3]) / feldgr) + ':' + Math.floor((nah ? ort[e * 3 + 1] : pos[e * 3 + 2]) / feldgr), l = je.get(s); l ? l.push(k) : je.set(s, [k]); } return [...je.values()]; };
  const feld = ({ pos, ort }: Netzdaten, ecken: number[], ab: number, zahl: number): Fernfeld => { const w: Fernfeld['wand'] = [1e9, 1e9, -1e9, -1e9], p: number[] = []; let ring = 0; for (const e of ecken) { p.push(pos[e * 3], pos[e * 3 + 1], pos[e * 3 + 2]); const r = ort.length ? Math.min(3, ort[e * 3 + 2]) : 3; ring = Math.max(ring, r); if (r > 2) continue; const x = ort[e * 3], z = ort[e * 3 + 1]; w[0] = Math.min(w[0], x); w[1] = Math.min(w[1], z); w[2] = Math.max(w[2], x); w[3] = Math.max(w[3], z); } return { ab, n: zahl, kugel: kugel(p), wand: w, ring }; };
  const lage = (o: Int16Array, k: number, x: number, y: number, z: number) => { const a = teile(x - u[0]), b = teile(y - u[1]), c = teile(z - u[2]); o[k] = a[0]; o[k + 1] = b[0]; o[k + 2] = c[0]; o[k + 3] = a[1] + 32 * b[1] + 1024 * c[1]; };
  const bezug = (v: number, c: number) => klemme(Math.round((v - u[c]) * 16), -32767, 32767);
  for (const { art, m, n } of fest) {
    const { pos, norm, uv, col, aux, ort } = n, N = pos.length / 3, wand = art === 'wand';
    // Die Abwicklung bleibt nur klein genug, wenn große Werte abgezogen werden, und zwar für jede zusammenhängende Fläche derselbe: sonst risse sie. Wände: Abschnitt von 256 m, er reist mit.
    // Dächer: Vielfache von 512 m, damit Nachbarflächen dieselbe Deckung weiterführen; sehr große Flächen in gröberen Schritten
    const wurzel = Int32Array.from({ length: N }, (_, i) => i), find = (i: number) => { while (wurzel[i] !== i) i = wurzel[i] = wurzel[wurzel[i]]; return i; }; for (let t = 0; t < n.idx.length; t += 3) { const r = find(n.idx[t]); wurzel[find(n.idx[t + 1])] = r; wurzel[find(n.idx[t + 2])] = r; }
    const rand = new Float64Array(N * 4); for (let i = 0; i < N; i++) { rand[i * 4] = rand[i * 4 + 2] = 1e9; rand[i * 4 + 1] = rand[i * 4 + 3] = -1e9; } for (let i = 0; i < N; i++) { const r = find(i) * 4; for (let c = 0; c < 2; c++) { const v = uv[i * 2 + c]; if (v < rand[r + c * 2]) rand[r + c * 2] = v; if (v > rand[r + c * 2 + 1]) rand[r + c * 2 + 1] = v; } }
    for (let i = 0; i < N; i++) {
      const k = (e0 + i) * ECKE, r = find(i) * 4, s = wand ? Math.floor(rand[r] / 256) * 256 : Math.round(rand[r] / 512) * 512, sv = wand ? 0 : Math.round(rand[r + 2] / 512) * 512, grob = !wand && (Math.max(rand[r + 1] - s, s - rand[r]) > 255 || Math.max(rand[r + 3] - sv, sv - rand[r + 2]) > 255), ring = ort.length ? Math.min(3, ort[i * 3 + 2]) : 3; lage(ecken, k, pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
      ecken[k + 4] = richtung(norm[i * 3], norm[i * 3 + 1], norm[i * 3 + 2]); ecken[k + 5] = ring + 4 * (wand ? (s / 256 % 16 + 16) % 16 : 0) + 64 * (wand ? klemme(Math.round(aux[i * 4 + 3] * 8), 0, 511) : aux[i * 4] + (grob ? 8 : 0));
      ecken[k + 6] = ring < 3 ? bezug(ort[i * 3], 0) : 0; ecken[k + 7] = ring < 3 ? bezug(ort[i * 3 + 1], 2) : 0;
      ecken[k + 8] = klemme(Math.round(wand ? (uv[i * 2] - s - 448) * 64 : (uv[i * 2] - s) * (grob ? 32 : 128)), -32767, 32767); ecken[k + 9] = klemme(Math.round(wand ? (uv[i * 2 + 1] - 384) * 64 : (uv[i * 2 + 1] - sv) * (grob ? 32 : 128)), -32767, 32767);
      ecken[k + 10] = paar(col[i * 3], col[i * 3 + 1]); ecken[k + 11] = paar(col[i * 3 + 2], art === 'dach' ? aux[i * 4 + 1] : 0);   // Dach: Nähe zum First
    }
    const b: Bereich = { art, m, ab: i0, n: n.idx.length, kugel: kugel(pos) }; aus.push(b); if (schwer(n.idx.length / 3)) { b.felder = []; let k = i0; for (const l of verteile(n, n.idx.length / 3, t => n.idx[t * 3])) { const e: number[] = [], ab = k; for (const t of l) for (let c = 0; c < 3; c++) { const v = n.idx[t * 3 + c]; e.push(v); idx[k++] = v + e0; } b.felder.push(feld(n, e, ab, k - ab)); } } else for (let t = 0; t < n.idx.length; t++) idx[i0 + t] = n.idx[t] + e0; e0 += N; i0 += n.idx.length;
  }
  // Fensterbilder: senkrechte Parallelogramme A B C D, immer vier Ecken und zwei Dreiecke. Gespeichert werden A, der Weg nach C und der Anstieg von A nach B
  const roh: number[] = []; for (const { m, n } of bild) { const { pos, uv, col, aux, ort } = n, von = roh.length / BILD, felder: Fernfeld[] = [], getrennt = schwer(pos.length / 6);
    for (const l of getrennt ? verteile(n, pos.length / 12, k => k * 4) : [null]) { const ab = roh.length / BILD; for (let nr = 0; nr < (l ? l.length : pos.length / 12); nr++) { const i = (l ? l[nr] : nr) * 4, a = i * 3, c = a + 6, w = Math.max(Math.abs(pos[c] - pos[a]), Math.abs(pos[c + 2] - pos[a + 2])), s = Math.ceil(w / 31), dx = pos[c] - pos[a], dz = pos[c + 2] - pos[a + 2], st = pos[a + 4] - pos[a + 1], h = pos[c + 1] - pos[a + 1] - st, u0 = uv[i * 2], du = uv[i * 2 + 4] - u0, ring = ort.length ? Math.min(3, ort[a + 2]) : 3;
      for (let q = 0; q < Math.max(1, s); q++) { const f = q / Math.max(1, s), g = 1 / Math.max(1, s), o = new Int16Array(4), x0 = pos[a] + dx * f, z0 = pos[a + 2] + dz * f, y0 = pos[a + 1] + st * f; lage(o, 0, x0, y0, z0);
        // Der Weg nach C zählt ab der gerundeten Ecke: benachbarte Bilder treffen sich wieder auf demselben Rasterpunkt
        const R = (v: number, k: number) => Math.round((v - u[k]) * 1024), weg = (v0: number, v1: number, k: number) => klemme(R(v1, k) - R(v0, k), -32767, 32767), U = (v: number) => klemme(Math.round(v * 32767), 0, 32767);
        roh.push(o[0], o[1], o[2], o[3], weg(x0, pos[a] + dx * (f + g), 0), weg(y0, y0 + st * g + h, 1), weg(z0, pos[a + 2] + dz * (f + g), 2), weg(y0, y0 + st * g, 1), ring < 3 ? bezug(ort[a], 0) : 0, ring < 3 ? bezug(ort[a + 1], 2) : 0, ring, paar(col[a], col[a + 1]), U(u0 + du * f), U(uv[i * 2 + 1]), U(u0 + du * (f + g)), U(uv[i * 2 + 5]), paar(col[a + 2], aux[i * 4]), paar(aux[i * 4 + 1], aux[i * 4 + 2])); } }
      if (l) felder.push(feld(n, l.flatMap(k => [k * 4, k * 4 + 1, k * 4 + 2, k * 4 + 3]), ab, roh.length / BILD - ab)); }
    aus.push({ art: 'bild', m, ab: von, n: roh.length / BILD - von, kugel: kugel(pos), ...getrennt && { felder } }); }
  const raster = new Int16Array(weit.length * RASTER), E15 = (v: number) => klemme(Math.round(v * 32767), 0, 32767); if (weit.length) { const rand: number[] = []; weit.forEach((w, i) => { const k = i * RASTER, M = (v: number) => klemme(Math.round(v * 1024), -32767, 32767); lage(raster, k, w.x, w.y, w.z); raster.set([M(w.dx), M(w.h), M(w.dz), w.nx + 64 * w.ny, E15(w.fx), E15(w.fy), paar(w.akz[0], w.akz[1]), paar(w.akz[2], w.wand[0]), ...w.uv.map(E15), paar(w.wand[1], w.wand[2]), 0], k + 4); rand.push(w.x, w.y, w.z, w.x + w.dx, w.y + w.h, w.z + w.dz); }); aus.push({ art: 'raster', m: 0, ab: 0, n: weit.length, kugel: kugel(rand) }); }
  return { u, ecken, idx, bilder: Int16Array.from(roh), raster, netze: aus, box };
}

/** Packt die gröbste Fassung einer Zelle: Wände, Dächer und Zutaten hintereinander in einem Bereich, Stück für Stück. Statt des Hausorts reist die Nummer des Stoffs mit (Wandart oder DACHPLATZ + Deckung) */
export function packeWeit(stuecke: Weitstueck[], nie: number): Block | null {
  const L = stuecke.map(q => ({ ...q, netze: q.netze.filter(w => w.n.idx.length) })), alle = L.flatMap(q => q.netze), b = packeBlock(alle, L.flatMap(q => q.raster)); if (!b) return null;
  let e0 = 0; for (const q of alle) { const N = q.n.pos.length / 3, stoff = Math.min(STOFFE - 1, q.art === 'wand' ? Math.min(DACHPLATZ - 1, q.m) : DACHPLATZ + q.m); for (let i = 0; i < N; i++) b.ecken[(e0 + i) * ECKE + 6] = stoff; e0 += N; }
  const reihe = (n: number[]): [number, number][] => { let ab = 0; return n.map(q => [(ab += q) - q, q]); }, ganz = reihe(L.map(q => q.netze.reduce((s, w) => s + w.n.idx.length, 0))), r = Math.hypot(b.box[3] - b.box[0], b.box[4] - b.box[1], b.box[5] - b.box[2]) / 2 + .6;
  b.netze = [{ art: 'ganz', m: 0, ab: 0, n: b.idx.length, gruppen: ganz, kugel: [(b.box[0] + b.box[3]) / 2 - b.u[0], (b.box[1] + b.box[4]) / 2 - b.u[1], (b.box[2] + b.box[5]) / 2 - b.u[2], r] }, ...b.netze.filter(q => q.art === 'raster').map(q => ({ ...q, gruppen: reihe(L.map(w => w.raster.length)) }))]; b.kaesten = L.map(q => umriss(q.netze.map(w => w.n))); b.nie = nie; return b;
}

/** Packt die plastische Hälfte: 32 statt 72 Bytes je Ecke. Die Abwicklung bleibt auf 1 mm genau, denn hier sind die Flächen klein */
export function packeNahe(netze: { art: 'wand' | 'dach'; m: number; n: Netzdaten }[]): Naheck | null {
  const L = netze.filter(q => q.n.idx.length), b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; if (!L.length) return null; for (const { n: { pos } } of L) for (let i = 0; i < pos.length; i += 3) for (let c = 0; c < 3; c++) { const v = pos[i + c]; if (v < b[c]) b[c] = v; if (v > b[c + 3]) b[c + 3] = v; }
  const u = [0, 1, 2].map(c => Math.round((b[c] + b[c + 3]) / 2)) as Naheck['u'], E = L.reduce((s, q) => s + q.n.pos.length / 3, 0), ecken = new Int16Array(E * NAHECK), I = L.reduce((s, q) => s + q.n.idx.length, 0), idx = E > 65535 ? new Uint32Array(I) : new Uint16Array(I), aus: Naheck['netze'] = [], g = (v: number, m: number) => klemme(Math.round(v * m), -32767, 32767), feld = (v: number, unten: number, oben: number): [number, number] => { const q = Math.round(v * 1024), h = klemme(Math.round(q / 65536), unten, oben); return [klemme(q - h * 65536, -32767, 32767), h - unten]; }; let e0 = 0, i0 = 0;
  for (const { art, m, n } of L) { const { pos, norm, uv, col, aux, ort } = n, N = pos.length / 3;
    for (let i = 0; i < N; i++) { const k = (e0 + i) * NAHECK, a = teile(pos[i * 3] - u[0]), c = teile(pos[i * 3 + 1] - u[1]), d = teile(pos[i * 3 + 2] - u[2]), q = feld(uv[i * 2] - 1984, -31, 32), w = feld(uv[i * 2 + 1] - 192, -4, 3), x = i * 4;
      // Abwicklung: 64 Schritte entlang der Wand (bis 4 km) und 8 in die Höhe (bis 480 m), dazu der Rest in 1/1024 m
      ecken.set([a[0], c[0], d[0], a[1] + 32 * c[1] + 1024 * d[1], richtung(norm[i * 3], norm[i * 3 + 1], norm[i * 3 + 2]), Math.min(3, ort[i * 3 + 2]) + 4 * q[1] + 256 * w[1], ort[i * 3 + 2] < 3 ? g(ort[i * 3] - u[0], 16) : 0, ort[i * 3 + 2] < 3 ? g(ort[i * 3 + 1] - u[2], 16) : 0, q[0], w[0], paar(col[i * 3], col[i * 3 + 1]), paar(col[i * 3 + 2], 0), g(aux[x], 256), g(aux[x + 1], 8192), art === 'wand' ? klemme(Math.floor(aux[x + 2]), 0, 511) * 64 + Math.floor((aux[x + 2] - Math.floor(aux[x + 2])) * 63.99) : 0, g(Math.min(500, aux[x + 3]), 64)], k); }
    for (let t = 0; t < n.idx.length; t++) idx[i0 + t] = n.idx[t] + e0; aus.push({ art, m, ab: i0, n: n.idx.length }); e0 += N; i0 += n.idx.length; }
  return { u, ecken, idx, netze: aus };
}

// ---------- Auspacken auf der Grafikkarte ----------
const RECHNEN = `
float kitN(float v) { return floor(v * 32767.0 + .5); }
vec3 kitLage(vec4 p) { float n = kitN(p.w) + .5; return p.xyz * 31.9990234375 + (vec3(floor(mod(n, 32.0)), floor(mod(n / 32.0, 32.0)), floor(n / 1024.0)) - 16.0) * 64.0; }
vec2 kitZwei(float v) { float n = kitN(v) + 32767.5, h = floor(n / 256.0); vec2 c = vec2(floor(n - h * 256.0), h) / 254.0; return c * c * 1.1; }
vec3 kitBezug(vec2 p, float ring) { return ring > 2.5 ? vec3(1.0e7, 1.0e7, 3.0) : vec3(p * 2047.9375 + modelMatrix[3].xz, ring); }
`;
const NORM = `vec3 kitNorm() { float n = kitN(kitQ.x) + 32767.5, h = floor(n / 255.0); vec2 e = vec2(floor(n - h * 255.0), h) / 127.0 - 1.0; vec3 v = vec3(e.x, 1.0 - abs(e.x) - abs(e.y), e.y); float t = max(-v.y, 0.0); v.x += v.x >= 0.0 ? -t : t; v.z += v.z >= 0.0 ? -t : t; return normalize(v); }
float kitFach(float ab, float bis) { return floor(mod((kitN(kitQ.y) + .5) / ab, bis)); }
`;
/** Kopf für plastische Wände und Dachzutaten: dieselben Namen wie bei LAGE_V, dazu kitAux */
export const NAH_V = `
attribute vec4 kitP; attribute vec4 kitQ; attribute vec4 kitU; attribute vec4 kitZ;${RECHNEN}${NORM}
vec4 kitWetter() { float n = kitN(kitZ.z) + .5; return vec4(kitZ.x * 127.99609375, kitZ.y * 3.9998779296875, floor(n / 64.0) + floor(mod(n, 64.0)) / 64.0, kitZ.w * 511.984375); }
#define kitAux kitWetter()
#define kitHaus kitBezug(kitQ.zw, kitFach(1.0, 4.0))
#define position kitLage(kitP)
#define normal kitNorm()
#define uv (kitU.xy * 31.9990234375 + vec2(kitFach(4.0, 64.0) - 31.0, kitFach(256.0, 8.0) - 4.0) * 64.0 + vec2(1984.0, 192.0))
#define color vec3(kitZwei(kitU.z), kitZwei(kitU.w).x)
`;
/** Kopf für Wände und Dächer: stellt position, normal, uv, color, kitHaus (Bezugspunkt und Ring), kitNr (Abschnitt der Abwicklung) und kitWert (Abstand vom Dachrand oder Art der Dachfläche) bereit */
export const LAGE_V = (wand: boolean) => `
attribute vec4 kitP; attribute vec4 kitQ; attribute vec4 kitU;${RECHNEN}${NORM}#define kitNr kitFach(4.0, 16.0)
#define kitWert ${wand ? 'floor((kitN(kitQ.y) + .5) / 64.0) / 8.0' : 'kitFach(64.0, 8.0)'}
#define kitHaus kitBezug(kitQ.zw, kitFach(1.0, 4.0))
#define position kitLage(kitP)
#define normal kitNorm()
#define uv ${wand ? 'vec2(kitU.x * 511.984375 + 448.0 + 256.0 * kitNr, kitU.y * 511.984375 + 384.0)' : '(kitU.xy * (kitFach(512.0, 2.0) > .5 ? 1023.96875 : 255.9921875))'}
#define color vec3(kitZwei(kitU.z), kitZwei(kitU.w).x)
`;
/** Kopf für die gröbste Fassung (Art 'ganz'), wie LAGE_V für Wände und Dächer zugleich. kitStoff: Nummer des Stoffs, ab DACHPLATZ eine Deckung */
export const GANZ_V = `
attribute vec4 kitP; attribute vec4 kitQ; attribute vec4 kitU;${RECHNEN}${NORM}#define kitStoff kitN(kitQ.z)
#define kitNr kitFach(4.0, 16.0)
#define position kitLage(kitP)
#define normal kitNorm()
#define uv (kitStoff < ${DACHPLATZ}.0 - .5 ? vec2(kitU.x * 511.984375 + 448.0 + 256.0 * kitNr, kitU.y * 511.984375 + 384.0) : kitU.xy * (kitFach(512.0, 2.0) > .5 ? 1023.96875 : 255.9921875))
#define color vec3(kitZwei(kitU.z), kitZwei(kitU.w).x)
`;
/** Kopf für Fensterbilder: kitEcke ist die Ecke im Bild (0 oder 1), alles andere steht einmal je Bild */
export const BILD_V = `
attribute vec2 kitEcke; attribute vec4 kitA; attribute vec4 kitB; attribute vec4 kitC; attribute vec4 kitD; attribute vec2 kitE;${RECHNEN}
#define kitHaus kitBezug(kitC.xy, kitN(kitC.z))
#define position (kitLage(kitA) + vec3(kitB.x * kitEcke.x, kitB.w * kitEcke.x + (kitB.y - kitB.w) * kitEcke.y, kitB.z * kitEcke.x) * 31.9990234375)
#define normal normalize(vec3(-kitB.z, 0.0, kitB.x))
#define uv mix(kitD.xy, kitD.zw, kitEcke)
#define color vec3(kitZwei(kitC.w), kitZwei(kitE.x).x)
#define kitWandton vec3(kitZwei(kitE.x).y, kitZwei(kitE.y))
`;
/** Kopf für Fensterraster in der Weite: kitZelle zählt die Fenster, kitTeil ist der Anteil des Fensters an seinem Feld, kitAus sein Bildausschnitt */
export const RASTER_V = `
attribute vec2 kitEcke; attribute vec4 kitA; attribute vec4 kitB; attribute vec4 kitC; attribute vec4 kitD; attribute vec4 kitE;${RECHNEN}
#define kitZelle (kitEcke * vec2(mod(kitN(kitB.w), 64.0), floor((kitN(kitB.w) + .5) / 64.0)))
#define kitTeil kitC.xy
#define kitAus kitD
#define position (kitLage(kitA) + vec3(kitB.x * kitEcke.x, kitB.y * kitEcke.y, kitB.z * kitEcke.x) * 31.9990234375)
#define normal normalize(vec3(-kitB.z, 0.0, kitB.x))
#define uv kitEcke
#define color vec3(kitZwei(kitC.z), kitZwei(kitC.w).x)
#define kitWandton vec3(kitZwei(kitC.w).y, kitZwei(kitE.x))
`;
/** Dasselbe Auspacken in TypeScript, für die Prüfung */
/** uv bleibt roh: Wände (u + 448) / 64 und (v + 384) / 64, Dächer in Schritten von 1/128 m, bei wert ab 8 von 1/32 m */
export function entpackeEcke(b: Block, i: number) {
  const e = b.ecken, k = i * ECKE, n = e[k + 3], x = [n & 31, n >> 5 & 31, n >> 10], N = e[k + 4] + 32767, f = [N % 255 / 127 - 1, Math.floor(N / 255) / 127 - 1], v = [f[0], 1 - Math.abs(f[0]) - Math.abs(f[1]), f[1]], t = Math.max(-v[1], 0), q = e[k + 5]; v[0] += v[0] >= 0 ? -t : t; v[2] += v[2] >= 0 ? -t : t; const l = Math.hypot(...v), zwei = (c: number) => [(c + 32767 & 255) / 254, (c + 32767 >> 8) / 254].map(w => w * w * FARBE);
  return { pos: [0, 1, 2].map(c => b.u[c] + e[k + c] / 1024 + (x[c] - 16) * 64), norm: v.map(c => c / l), ring: q & 3, nr: q >> 2 & 15, wert: q >> 6, ort: [b.u[0] + e[k + 6] / 16, b.u[2] + e[k + 7] / 16], uv: [e[k + 8], e[k + 9]], col: [...zwei(e[k + 10]), zwei(e[k + 11])[0]] };
}
export function entpackeNah(b: Naheck, i: number) {
  const e = b.ecken, k = i * NAHECK, n = e[k + 3], x = [n & 31, n >> 5 & 31, n >> 10], q = e[k + 5], z = e[k + 14];
  return { pos: [0, 1, 2].map(c => b.u[c] + e[k + c] / 1024 + (x[c] - 16) * 64), ring: q & 3, uv: [e[k + 8] / 1024 + ((q >> 2 & 63) - 31) * 64 + 1984, e[k + 9] / 1024 + ((q >> 8) - 4) * 64 + 192], ort: [b.u[0] + e[k + 6] / 16, b.u[2] + e[k + 7] / 16], aux: [e[k + 12] / 256, e[k + 13] / 8192, Math.floor(z / 64) + z % 64 / 64, e[k + 15] / 64] };
}
export function entpackeBild(b: Block, i: number) {
  const e = b.bilder, k = i * BILD, n = e[k + 3], x = [n & 31, n >> 5 & 31, n >> 10], a = [0, 1, 2].map(c => b.u[c] + e[k + c] / 1024 + (x[c] - 16) * 64), w = (c: number) => e[k + 4 + c] / 1024, punkt = (r: number, o: number) => [a[0] + w(0) * r, a[1] + w(3) * r + (w(1) - w(3)) * o, a[2] + w(2) * r];
  return { ecken: [punkt(0, 0), punkt(1, 0), punkt(1, 1), punkt(0, 1)], uv: [12, 13, 14, 15].map(c => e[k + c] / 32767), ring: e[k + 10] };
}

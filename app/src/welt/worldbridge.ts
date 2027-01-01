// 3D-Welt: Brücken. Wo die Strecke Wasser quert, hebt sich die Fahrbahn und bekommt ein Bauwerk: gemauerte Bögen, Stege, Balken auf Pfeilern oder eine Hängebrücke. Ohne three, damit es überall läuft
import { pose, type Path } from './worldgeo.ts';
import { beam, box, rgb, SCALE, type Builder, type Kit, type Place, type V3 } from './worldmesh.ts';
import type { Style } from './worldstyle.ts';

/** Werte je Punkt in der Meldung des Fadens (Done.banks) */
export const BANK = 14;
/** Was die Kacheln über die Strecke gemeldet haben, je Punkt der Strecke. flags: 1 Wasser unter der Mitte, 2 Brücke laut Karte, 8 Wasser auch links und rechts, 16 hier beginnt Wasser, 32 hier endet es. dl, dr: Abstand zum Wasser links und rechts (99: keins). surf: Belag. edge: je Punkt sechs Werte, wo das Wasser beginnt und endet (Mitte, links, rechts) */
export type Banks = { n: number; known: Uint8Array; flags: Uint8Array; water: Float32Array; raw: Float32Array; dl: Float32Array; dr: Float32Array; surf: Uint8Array; city: Float32Array; edge: Float32Array };
export const banksOf = (n: number): Banks => ({ n, known: new Uint8Array(n), flags: new Uint8Array(n), water: new Float32Array(n), raw: new Float32Array(n), dl: new Float32Array(n).fill(99), dr: new Float32Array(n).fill(99), surf: new Uint8Array(n), city: new Float32Array(n), edge: new Float32Array(n * 6) });
/** Meldung einer Kachel übernehmen. Antwort: erster und letzter betroffener Punkt, oder null */
export function take(b: Banks, rows: Float32Array): [number, number] | null {
  let lo = Infinity, hi = -1;
  for (let k = 0; k + BANK <= rows.length; k += BANK) { const i = rows[k]; if (i < 0 || i >= b.n) continue; b.known[i] = 1; b.flags[i] = rows[k + 1]; b.water[i] = rows[k + 2]; b.raw[i] = rows[k + 3]; b.dl[i] = rows[k + 4]; b.dr[i] = rows[k + 5]; b.surf[i] = rows[k + 6]; b.city[i] = rows[k + 7]; b.edge.set(rows.subarray(k + 8, k + 14), i * 6); lo = Math.min(lo, i); hi = Math.max(hi, i); }
  return hi < 0 ? null : [lo, hi];
}

/** Bauwerke mit eigener Fahrbahn, etwa das Modell einer berühmten Brücke: im Umkreis r Meter entfällt die eingebaute Brücke, die Strecke hebt sich nur auf deck Meter über das Wasser. Wer ein solches Modell lädt, trägt es hier ein */
export type Deck = { lat: number; lon: number; r: number; deck: number; /** Höhe der Lauffläche über dem Wasser entlang der Achse des Modells: [Meter ab der Mitte, Höhe], dazwischen gerade. Gilt genau so, auch auf steilen Treppen */ profil?: [number, number][]; /** Richtung der Achse, Grad im Uhrzeigersinn ab Norden */ nord?: number; /** halbe Breite der Lauffläche, sonst 12 m: Wer daneben am Ufer läuft, bleibt unten */ halb?: number };
/** Höhe der Lauffläche eines Modells über dem Wasser an einem Ort. Knicke sind auf 2 m gerundet, denn die Strecke hat nur alle paar Meter einen Punkt. null: hier liegt das Modell nicht unter der Strecke */
export function deckProfil(q: Deck, lat: number, lon: number): number | null {
  const p = q.profil; if (!p || p.length < 2) return null; const w = (q.nord ?? 0) * Math.PI / 180, e = (lon - q.lon) * 111320 * Math.cos(q.lat * Math.PI / 180), n = (lat - q.lat) * 110540, laengs = e * Math.sin(w) + n * Math.cos(w), quer = e * Math.cos(w) - n * Math.sin(w), A = p[0][0], Z = p[p.length - 1][0];
  if (laengs < A || laengs > Z || Math.abs(quer) > (q.halb ?? 12)) return null;
  const an = (s: number) => { const v = Math.max(A, Math.min(Z, s)); let k = 1; while (k < p.length - 1 && p[k][0] < v) k++; return p[k - 1][1] + (p[k][1] - p[k - 1][1]) * (v - p[k - 1][0]) / (p[k][0] - p[k - 1][0]); };
  const rand = Math.min(1, laengs - A, Z - laengs); let s = 0; for (let i = -4; i <= 4; i++) s += an(laengs + rand * i / 4); return s / 9;
}
export const DECKS: Deck[] = [];
/** Geländer oder Brüstung entlang einer Kante der Brücke. line: Punkte der Kante auf Höhe der Fahrbahn, out: Richtung nach außen je Punkt (x, z). Wer hier eigene Bauteile setzt, etwa Module aus einem Bausatz, gibt true zurück: dann entfällt das eingebaute Geländer */
export type Rail = (sp: Span, line: V3[], out: [number, number][], side: 1 | -1) => boolean;
/** Hier lässt sich das eingebaute Geländer aller Brücken ersetzen */
export const HOOKS: { rail: Rail | null } = { rail: null };
/** Bekannte große Hängebrücken: Farbe des Stahls, Türme aus Stein, Höhe der Fahrbahn über dem Wasser. Solange es kein eigenes Modell gibt, bekommt die eingebaute Brücke wenigstens das richtige Kleid */
const KNOWN: { lat: number; lon: number; paint: string; stone?: boolean; deck?: number }[] = [{ lat: 37.8199, lon: -122.4783, paint: '#b5392b', deck: 67 }, { lat: 40.7061, lon: -73.9969, paint: '#6a6258', stone: true, deck: 41 }, { lat: 47.499, lon: 19.0437, paint: '#5d6a5c', stone: true }];

export type Span = {
  key: string;
  /** Ganze Brücke samt Rampen, in Punkten der Strecke */ a: number; b: number;
  /** Die Ufer: letzter Punkt davor, erster danach. Dazwischen liegt die Fahrbahn auf einer Geraden */ r0: number; r1: number;
  /** Wo das Wasser beginnt und endet, in Metern der Strecke: Mitte, linker Rand, rechter Rand */ w0: number[]; w1: number[];
  /** Ab hier und bis hier ist die Fahrbahn ganz oben, in Metern der Strecke */ from: number; to: number;
  /** Höhe des Wassers, Länge über dem Wasser, wie weit die Fahrbahn gehoben wird, Länge der Rampe */ water: number; len: number; lift: number; ramp: number;
  kind: 'bogen' | 'steg' | 'pfeiler' | 'haenge'; family: 'stone' | 'brick' | 'wood' | 'modern'; quay: Style['quay'];
  yA: number; yB: number; own: Deck | null; /** Höhen aus dem Modell, je Punkt von a bis b */ hoch?: number[]; paint: V3; stoneTowers: boolean; seed: number; venice: boolean;
  /** 1: der Anfang ist noch unbekannt, 2: das Ende, weil die Kachel dort noch fehlt. probe: die Punkte der Strecke, deren Kachel dafür gebraucht wird */ open: number; probe: number[];
};
const smooth = (t: number) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
const rnd = (n: number) => { const v = Math.sin(n * 12.9898) * 43758.5453; return v - Math.floor(v); };

/** Alle Brücken der Strecke aus dem, was die Kacheln bisher gemeldet haben. base: Höhen der Strecke ohne Brücken. styleAt: Bauweise an einem Ort, where: Ort eines Punktes als Breite und Länge */
export function spansOf(p: Path, base: Float32Array, B: Banks, bike: boolean, styleAt: (lat: number, lon: number) => Style, where: (i: number) => [number, number]): Span[] {
  const out: Span[] = [], n = p.n, s = p.step, cross = new Uint8Array(n);
  // Läufe mit Wasser unter der Mitte. Eine Querung ist es nur, wenn auch links und rechts Wasser liegt. Sonst streift die Strecke bloß ein Ufer
  for (let i = 0; i < n; i++) { if (!(B.flags[i] & 1)) continue; let j = i, both = 0 /* Kern L: oder die Karte kennt dort eine Brücke */; while (j + 1 < n && B.flags[j + 1] & 1) j++; for (let k = i; k <= j; k++) both += B.flags[k] & 2 ? n : B.flags[k] & 8 ? 1 : 0; if (both >= Math.max(1, (j - i + 1) * .34)) cross.fill(1, i, j + 1); i = j; }
  const on = (i: number) => cross[i] > 0 || (B.flags[i] & 2) > 0;
  for (let i = 0; i < n; i++) {
    if (!on(i)) continue; let j = i, gap = 0; for (let k = i; k < n; k++) { if (on(k)) { j = k; gap = 0; } else if (!B.known[k] || ++gap > 2) break; }
    let f0 = i, f1 = j; while (f0 <= j && !cross[f0]) f0++; while (f1 >= i && !cross[f1]) f1--;
    if (f0 <= f1) {
      /* Kern L: Beginnt oder endet die ganze Strecke über dem Wasser, gibt es dort kein Ufer: Die Fahrbahn bleibt oben, statt ins Wasser zu laufen */ const open = ((i > 0 ? !B.known[i - 1] : cross[0]) ? 1 : 0) | ((j < n - 1 ? !B.known[j + 1] : cross[n - 1]) ? 2 : 0), r0 = open & 1 ? i : Math.max(0, i - 1), r1 = open & 2 ? j : Math.min(n - 1, j + 1);
      let water = Infinity; for (let k = f0; k <= f1; k++) if (cross[k]) water = Math.min(water, B.water[k]);
      const w0 = B.flags[f0] & 16 ? [0, 1, 2].map(k => f0 * s + B.edge[f0 * 6 + k]) : [0, 0, 0].map(() => (f0 - .5) * s), w1 = B.flags[f1] & 32 ? [0, 1, 2].map(k => f1 * s + B.edge[f1 * 6 + 3 + k]) : [0, 0, 0].map(() => (f1 + .5) * s);
      const len = Math.max(s * .6, w1[0] - w0[0]), mid = Math.round((f0 + f1) / 2), [lat, lon] = where(mid), near = (q: { lat: number; lon: number }, r: number) => Math.hypot((q.lat - lat) * 110540, (q.lon - lon) * 111320 * Math.cos(lat * Math.PI / 180)) < r, style = styleAt(lat, lon), venice = style.name === 'Venedig';
      const own = DECKS.find(q => near(q, q.r)) ?? null, known = KNOWN.find(q => near(q, 1500));
      // Ziegelbögen nur über Grachten und Kanäle. Über Flüsse spannt sich Stein
      let fam = style.bridge ?? 'modern'; if (fam === 'brick' && len > 45 && !venice) fam = 'stone'; if (known) fam = 'modern';
      const masonry = fam === 'stone' || fam === 'brick', kind: Span['kind'] = len >= (masonry ? 700 : 450) ? (open ? 'pfeiler' : 'haenge') : masonry ? 'bogen' : len < 32 ? 'steg' : 'pfeiler', family: Span['family'] = fam === 'wood' && kind !== 'steg' ? 'modern' : fam;
      // So hoch liegt die Fahrbahn in der Mitte über dem Wasser: kleine Bogenbrücken buckeln, damit Boote durchpassen, flache Stege kaum
      const clear = own ? own.deck : known?.deck ?? (kind === 'bogen' ? (len < 60 ? 2.2 + .085 * len : Math.min(13, 7.3 + (len - 60) * .02)) : kind === 'steg' ? 1.7 + .03 * len : kind === 'pfeiler' ? Math.min(12, 4 + len * .02) : 30 + len * .03);
      // Ist ein Ufer noch unbekannt, bleibt die Fahrbahn dorthin auf gleicher Höhe
      const yA = open === 3 ? water : open & 1 ? base[r1] : base[r0], yB = open === 3 ? water : open & 2 ? base[r0] : base[r1];
      let lift = 0; for (let k = f0; k <= f1; k++) lift = Math.max(lift, water + clear - (r1 > r0 ? yA + (yB - yA) * (k - r0) / (r1 - r0) : yA));
      const ramp = Math.max(s, 1.5 * lift / (bike ? .065 : kind === 'bogen' || kind === 'steg' ? .2 : .09)), long = kind === 'pfeiler' || kind === 'haenge', from = long ? Math.min(w0[0], i * s + .7 * ramp) : w0[0], to = long ? Math.max(w1[0], j * s - .7 * ramp) : w1[0];
      const a = open & 1 ? i : Math.max(1, Math.min(r0, Math.floor((from - .7 * ramp) / s) - 1)), b = open & 2 ? j : Math.min(n - 2, Math.max(r1, Math.ceil((to + .7 * ramp) / s) + 1));
      // Kennt das Modell den Verlauf seiner Treppen, läuft die Strecke genau darauf: von der Mitte aus, so weit das Modell reicht
      if (own?.profil) { const h = (k: number) => deckProfil(own, ...where(k)); let m = mid; for (let k = f0; k <= f1; k++) if (h(k) !== null && (h(m) === null || h(k)! > h(m)!)) m = k; if (h(m) !== null) { let u = m, v = m; while (u > 0 && h(u - 1) !== null) u--; while (v < n - 1 && h(v + 1) !== null) v++; out.push({ key: `m${u}-${v}-${water.toFixed(2)}`, a: u, b: v, r0: u, r1: v, w0, w1, from: u * s, to: v * s, water, len, lift: 0, ramp: s, kind, family, quay: style.quay, yA: base[u], yB: base[v], own, hoch: Array.from({ length: v - u + 1 }, (_, k) => water + h(u + k)!), paint: [0, 0, 0], stoneTowers: false, seed: 0, venice, open: 0, probe: [] }); i = Math.max(j, v); continue; } }
      out.push({ key: `${i}-${j}-${f0}-${f1}-${open}`, a, b, r0, r1, w0, w1, from, to, water, len, lift, ramp, kind, family, quay: style.quay, yA, yB, own, paint: rgb(known?.paint ?? ['#5b6670', '#4f6258', '#6a6f78', '#70625a'][Math.floor(rnd(mid) * 4)]), stoneTowers: !!known?.stone, seed: rnd(mid * 3.7 + 1), venice, open, probe: [...(open & 1 && i > 0 ? [i - 1] : []), ...(open & 2 && j < n - 1 ? [j + 1] : [])] });
    }
    i = j;
  }
  return out;
}
const lerpBase = (base: Float32Array, step: number, d: number) => { const u = Math.max(0, Math.min(base.length - 1.0001, d / step)), i = Math.floor(u); return base[i] + (base[i + 1] - base[i]) * (u - i); };
/** Höhe des Bodens unter der Brücke und Höhe ihrer Fahrbahn an der Stelle d */
export function deckAt(sp: Span, base: Float32Array, step: number, d: number) {
  const g = lerpBase(base, step, d), d0 = sp.r0 * step, d1 = sp.r1 * step, flat = d1 > d0 && d >= d0 && d <= d1 ? sp.yA + (sp.yB - sp.yA) * (d - d0) / (d1 - d0) : sp.open & 1 && d < d0 ? sp.yA : sp.open & 2 && d > d1 ? sp.yB : g;
  return { ground: g, y: flat + sp.lift * (sp.open & 1 ? 1 : smooth((d - sp.from + .7 * sp.ramp) / sp.ramp)) * (sp.open & 2 ? 1 : smooth((sp.to + .7 * sp.ramp - d) / sp.ramp)) };
}
/** Die Strecke über alle Brücken heben. base: ihre Höhen ohne Brücken. Wo eine Brücke ins Unbekannte führt, bleibt die Strecke oben, bis die Kachel da ist */
export function relift(p: Path, base: Float32Array, spans: Span[], known: Uint8Array) {
  p.y.set(base);
  for (const sp of spans) {
    if (sp.hoch) { for (let k = sp.a; k <= sp.b; k++) p.y[k] = Math.max(base[k], sp.hoch[k - sp.a]); continue; }
    for (let k = sp.a; k <= sp.b; k++) { const y = deckAt(sp, base, p.step, k * p.step).y; p.y[k] = k > sp.r0 && k < sp.r1 ? y : Math.max(y, base[k]); }
    if (sp.open & 2) for (let k = sp.b + 1, y = p.y[sp.b]; k < p.n && !known[k]; k++) p.y[k] = Math.max(base[k], y);
    if (sp.open & 1) for (let k = sp.a - 1, y = p.y[sp.a]; k >= 0 && !known[k]; k--) p.y[k] = Math.max(base[k], y);
  }
}

/** Weich durch die Punkte der Strecke, damit Geländer und Deckstein auf einer Brücke im Bogen laufen statt alle paar Meter zu knicken */
const weich = (v: Float32Array, n: number, step: number, d: number) => { const u = Math.max(0, Math.min(n - 1.0001, d / step)), i = Math.floor(u), w = u - i, a = v[Math.max(0, i - 1)], b = v[i], c = v[i + 1], e = v[Math.min(n - 1, i + 2)]; return b + .5 * w * (c - a + w * (2 * a - 5 * b + 4 * c - e + w * (3 * (b - c) + e - a))); };
/** Bekommt diese Brücke Stufen? Antwort: von welchem bis zu welchem Punkt der Strecke. Dort entfällt das glatte Band */
export function treppeVon(sp: Span, p: Path, base: Float32Array, bike: boolean): [number, number] | null {
  if (!sp.venice || sp.kind !== 'bogen' || bike || sp.own) return null; const s = p.step, frei = (d: number) => d > sp.w0[0] && d < sp.w1[0] || weich(p.y, p.n, s, d) - lerpBase(base, s, d) > .05;
  let a = sp.a * s, b = sp.b * s; while (a < b && !frei(a)) a += .1; while (b > a && !frei(b)) b -= .1; const k0 = Math.max(0, Math.floor(a / s)), k1 = Math.min(p.n - 1, Math.ceil(b / s)); return k1 > k0 ? [k0, k1] : null;
}
type St = { d: number; x: number; y: number; z: number; hx: number; hz: number; ground: number; /** Unterkante, null: massiv bis zum Boden */ under: number | null; wet: boolean };
const WHITE: V3 = [.7, .68, .63], IRON: V3 = [.05, .05, .055];

/** Eingebautes Geländer zwischen zwei Stellen. kind: Mauer mit Deckstein, Eisengeländer, Holzgeländer, Betonwand mit Holm. plain: ohne Zierrat, für schwache Geräte */
function rail(k: Kit, kind: 'mauer' | 'eisen' | 'holz' | 'beton', A: St, B: St, side: number, c: number, wall: Builder, wallC: number[], cb: Builder, capC: number[], wood: number[], post: boolean, plain: boolean, iron: number[] = IRON, /** wall und cb sind Naturstein in Blöcken */ quader = false) {
  const P = (q: St, off: number, y: number): V3 => [q.x - q.hz * off * side, q.y + y, q.z + q.hx * off * side], out: V3 = [-A.hz * side, 0, A.hx * side], inn: V3 = [-out[0], 0, -out[2]];
  if (kind === 'mauer' || kind === 'beton') {
    const h = kind === 'mauer' ? .92 : .8, t = kind === 'mauer' ? .15 : .12;
    // Naturstein: genau zwei Schichten des Fotos auf die Mauerhöhe, die Fugen laufen mit der Fahrbahn. Jeder Deckstein ist der eine lange Block im Foto, samt Fuge an beiden Enden
    const U = (d: number) => d / SCALE.stone + side * .37, V = (y: number) => .834 - (h - y) / SCALE.stone, lage = (y0: number, y1: number): [number, number][] | undefined => quader ? [[U(A.d), V(y0)], [U(B.d), V(y0)], [U(B.d), V(y1)], [U(A.d), V(y1)]] : undefined, block = (v0: number, v1: number): [number, number][] | undefined => quader ? [[.302, v0], [.763, v0], [.763, v1], [.302, v1]] : undefined;
    wall.face([P(A, c - t, .02), P(B, c - t, .02), P(B, c - t, h), P(A, c - t, h)], inn, wallC, lage(.02, h)); wall.face([P(A, c + t, -.3), P(B, c + t, -.3), P(B, c + t, h), P(A, c + t, h)], out, wallC, lage(-.3, h));
    if (kind === 'mauer' && !plain) { const w = t + .06; cb.face([P(A, c - w, h + .1), P(B, c - w, h + .1), P(B, c + w, h + .1), P(A, c + w, h + .1)], [0, 1, 0], capC, block(.692, .828)); cb.face([P(A, c - w, h), P(B, c - w, h), P(B, c - w, h + .1), P(A, c - w, h + .1)], inn, capC, block(.798, .831)); cb.face([P(A, c + w, h), P(B, c + w, h), P(B, c + w, h + .1), P(A, c + w, h + .1)], out, capC, block(.798, .831)); }
    else { wall.face([P(A, c - t, h), P(B, c - t, h), P(B, c + t, h), P(A, c + t, h)], [0, 1, 0], kind === 'mauer' ? capC : wallC); if (kind === 'beton' && !plain) { beam(k.metal, P(A, c, 1.05), P(B, c, 1.05), .07, .07, [.5, .52, .55]); if (post) beam(k.metal, P(A, c, h), P(A, c, 1.05), .06, .06, [.5, .52, .55]); } }
  } else if (kind === 'eisen') {
    const m = k.metal; beam(m, P(A, c, 1.06), P(B, c, 1.06), .055, .05, iron); beam(m, P(A, c, .16), P(B, c, .16), .03, .03, iron); if (!plain) beam(m, P(A, c, .62), P(B, c, .62), .03, .03, iron); if (post) beam(m, P(A, c, 0), P(A, c, 1.1), .06, .06, iron);
  } else {
    const m = k.trim; beam(m, P(A, c, .98), P(B, c, .98), .11, .08, wood); if (!plain) beam(m, P(A, c, .52), P(B, c, .52), .07, .06, wood); if (post) { beam(m, P(A, c, -.2), P(A, c, 1.1), .13, .13, wood); if (!plain) beam(m, P(A, c, 1.1), P(A, c, 1.16), .17, .17, wood.map(v => v * .7)); }
  }
}

/** Eine Brücke bauen. half: halbe Breite der Fahrbahn. detail: Grafikstufe 0 bis 3, auf 0 nur Fahrbahnträger und schlichte Brüstung. rail ersetzt das eingebaute Geländer (sonst gilt HOOKS.rail) */
export function bridge(k: Kit, p: Path, base: Float32Array, sp: Span, half: number, bike: boolean, o: { rail?: Rail; detail?: number; /** Farbe des Bodens neben der Strecke an Punkt i */ tone?: (i: number) => number[]; /** Pflaster neben der Strecke an Punkt i, 0 bis 1 */ stein?: (i: number, side: number) => number; /** Abstand von der Mitte bis zum Wasser neben Punkt i, 99: keins */ ufer?: (i: number, side: number) => number; /** Hierhin kommt der Boden am Ufer. uv[0] ist sein Anteil Pflaster */ boden?: Builder } = {}) {
  if (sp.own) return;
  const step = p.step, da = sp.a * step, db = sp.b * step, w0 = sp.w0[0], w1 = sp.w1[0], len = sp.len, hw = half + .34, arch = sp.kind === 'bogen', sus = sp.kind === 'haenge', detail = o.detail ?? 2, plain = detail < 1, hook = o.rail ?? HOOKS.rail;
  const ds = (arch ? (len < 150 ? 1 : 1.5) : len < 90 ? 1 : len < 500 ? step : step * 2) * (plain ? 1.5 : 1), N = Math.max(2, Math.ceil((db - da) / ds)), st: St[] = [];
  // Baustoffe und Farben je Bauart
  const brick = sp.family === 'brick', body = arch ? (brick ? k.brick : k.stone) : sp.family === 'wood' ? k.trim : sus ? k.trim : k.concrete, wood: V3 = sp.seed < .35 ? [.62, .1, .05] : [.17, .11, .07];
  const bodyC: number[] = arch ? (brick ? (sp.venice ? [1, .9, .82] : [.95, .9, .86]) : [.62, .77, 1.06].map(v => v * (.9 + sp.seed * .2))) : sp.family === 'wood' ? wood.map(v => v * .8) : sus ? sp.paint : [.72, .72, .72], dark = bodyC.map(v => v * .62), trimB = arch ? (brick ? k.concrete : k.stone) : body, trimC: number[] = arch ? (brick ? WHITE : [.76, .92, 1.2]) : bodyC;
  // Bögen: einer über einen Kanal, sonst viele mit Pfeilern dazwischen
  const bays = arch ? (len < 52 ? 1 : Math.round(len / 26)) : 1, bay = len / bays, pier = arch && bays > 1 ? Math.max(1.3, Math.min(3.6, bay * .15)) : 0, spring = sp.water + (bay < 14 ? .25 : .7), ringW = Math.min(.55, .26 + bay * .012);
  const depth = sus ? Math.min(8, 3 + len * .003) : sp.kind === 'pfeiler' ? Math.min(3, 1.6 + len * .004) : sp.family === 'wood' ? .34 : .42 + len * .012, yAt = (d: number) => deckAt(sp, base, step, d).y;
  for (let i = 0; i <= N; i++) { const d = Math.min(db, da + (db - da) * i / N), q = pose(p, d), g = deckAt(sp, base, step, d).ground, wet = d > w0 && d < w1; q.x = weich(p.x, p.n, step, d); q.y = weich(p.y, p.n, step, d); q.z = weich(p.z, p.n, step, d); let under: number | null = null;
    if (arch && wet) { const bi = Math.min(bays - 1, Math.floor((d - w0) / bay)), x0 = w0 + bi * bay + (bi ? pier / 2 : 0), x1 = w0 + (bi + 1) * bay - (bi < bays - 1 ? pier / 2 : 0), t = (d - (x0 + x1) / 2) / ((x1 - x0) / 2); if (Math.abs(t) < 1) { const crown = Math.min(yAt(x0), yAt(x1), yAt((x0 + x1) / 2)) - (.42 + bay * .018); if (crown > spring + .4) under = Math.min(q.y - .3, spring + (crown - spring) * Math.sqrt(1 - t * t)); } }
    else if (!arch && (wet || q.y - g > 2.6)) under = q.y - depth;
    st.push({ d, x: q.x, y: q.y, z: q.z, hx: q.hx, hz: q.hz, ground: g, under, wet }); }
  const at = (q: St, off: number, y: number): V3 => [q.x - q.hz * off, y, q.z + q.hx * off], low = (q: St) => q.under ?? (q.wet ? sp.water - 1.5 : q.ground - .7);
  // Welche Art Geländer
  const railKind = arch ? (brick && sp.seed > (sp.venice ? .55 : .3) ? 'eisen' : 'mauer') : sp.family === 'wood' ? 'holz' : bike && !sus ? 'beton' : 'eisen', every = railKind === 'holz' ? 1.8 : 2.1, sockel = !plain && treppeVon(sp, p, base, bike) ? .24 : .13, innen = half - .08;
  for (const side of [-1, 1] as const) {
    const line: V3[] = [], outs: [number, number][] = []; for (const q of st) { line.push(at(q, side * (half + .17), q.y)); outs.push([-q.hz * side, q.hx * side]); }
    const own = !!hook?.(sp, line, outs, side), kb = arch ? trimB : body, sichern = (i: number) => i >= 0 && i < N && (Math.max(st[i].y - st[i].ground, st[i + 1].y - st[i + 1].ground) > .3 || st[i].wet || st[i + 1].wet);
    for (let i = 0; i < N; i++) {
      const A = st[i], B = st[i + 1], out: V3 = [-A.hz * side, 0, A.hx * side], inn: V3 = [-out[0], 0, -out[2]], lo = [low(A), low(B)];
      // Seitenwand: bei Bögen die gemauerte Stirn bis zum Bogen hinab, sonst der Träger
      const hoch = Math.max(A.y - A.ground, B.y - B.ground) > .05 || A.wet || B.wet; const frueher = i > 0 && (Math.max(st[i - 1].y - st[i - 1].ground, A.y - A.ground) > .05 || st[i - 1].wet || A.wet), spaeter = i < N - 1 && (Math.max(B.y - B.ground, st[i + 2].y - st[i + 2].ground) > .05 || B.wet || st[i + 2].wet);
      // Wo die Einfassung beginnt und endet, schließt sie eine Stirnfläche bis in den Boden
      if (hoch) for (const [q, d, ist] of [[A, -1, !frueher], [B, 1, !spaeter]] as [St, number, boolean][]) if (ist) kb.face([at(q, side * innen, q.ground - .4), at(q, side * hw, q.ground - .4), at(q, side * hw, q.y + .03), at(q, side * innen, q.y + .03)], [q.hx * d, 0, q.hz * d], arch ? trimC : bodyC);
      if (hoch) body.face([at(A, side * hw, lo[0]), at(B, side * hw, lo[1]), at(B, side * hw, B.y + .02), at(A, side * hw, A.y + .02)], out, bodyC);
      if (arch && !plain) {
        // Heller Bogenring und Gesims auf Höhe der Fahrbahn
        if (A.under !== null && B.under !== null) trimB.face([at(A, side * (hw + .04), A.under), at(B, side * (hw + .04), B.under), at(B, side * (hw + .04), Math.min(B.y - .32, B.under + ringW)), at(A, side * (hw + .04), Math.min(A.y - .32, A.under + ringW))], out, trimC);
        if (A.y - A.ground > .25 || A.wet) { trimB.face([at(A, side * (hw + .07), A.y - .26), at(B, side * (hw + .07), B.y - .26), at(B, side * (hw + .07), B.y - .04), at(A, side * (hw + .07), A.y - .04)], out, trimC); trimB.face([at(A, side * hw, A.y - .26), at(B, side * hw, B.y - .26), at(B, side * (hw + .07), B.y - .26), at(A, side * (hw + .07), A.y - .26)], [0, -1, 0], trimC.map(v => v * .7)); }
      } else if (!arch && A.under !== null && B.under !== null && !sus && !plain) body.face([at(A, side * (hw + .03), A.y - .22), at(B, side * (hw + .03), B.y - .22), at(B, side * (hw + .03), B.y + .1), at(A, side * (hw + .03), A.y + .1)], out, bodyC.map(v => v * 1.08));
      // Geländer nur, wo es etwas zu sichern gibt. Sonst schließt ein schmaler Streifen die Fuge zwischen Fahrbahn und Wand
      const high = sichern(i), auf = high && !sichern(i - 1), zu = high && !sichern(i + 1), sims = railKind === 'mauer' ? 0 : sockel, kerbC = arch ? trimC : bodyC;
      if (high && !own) {
        if (railKind !== 'mauer') { kb.face([at(A, side * innen, A.y + sockel), at(B, side * innen, B.y + sockel), at(B, side * hw, B.y + sockel), at(A, side * hw, A.y + sockel)], [0, 1, 0], kerbC); kb.face([at(A, side * innen, A.y - .1), at(B, side * innen, B.y - .1), at(B, side * innen, B.y + sockel), at(A, side * innen, A.y + sockel)], inn, kerbC); kb.face([at(A, side * hw, A.y), at(B, side * hw, B.y), at(B, side * hw, B.y + sockel), at(A, side * hw, A.y + sockel)], out, kerbC); }
        // Wo das Geländer beginnt und endet, schließen Stirnflächen Sockel und Mauer
        for (const [q, d, da] of [[A, -1, auf], [B, 1, zu]] as [St, number, boolean][]) if (da) { const h = railKind === 'mauer' ? 1.02 : railKind === 'beton' ? .8 + sockel : sockel; kb.face([at(q, side * innen, q.y - .1), at(q, side * hw, q.y - .1), at(q, side * hw, q.y + h), at(q, side * innen, q.y + h)], [q.hx * d, 0, q.hz * d], kerbC); }
        rail(k, railKind, { ...A, y: A.y + sims }, { ...B, y: B.y + sims }, side, half + .17, brick ? k.brick : arch ? k.stone : k.concrete, arch ? bodyC : [.72, .72, .72], trimB, trimC, wood, Math.floor(A.d / every) !== Math.floor(B.d / every) || auf, plain, sus ? sp.paint.map(v => v * .9) : IRON, arch && !brick);
        if (zu && (railKind === 'eisen' || railKind === 'holz')) beam(railKind === 'eisen' ? k.metal : k.trim, at(B, side * (half + .17), B.y + sims), at(B, side * (half + .17), B.y + sims + 1.1), railKind === 'eisen' ? .06 : .13, railKind === 'eisen' ? .06 : .13, railKind === 'eisen' ? sus ? sp.paint.map(v => v * .9) : IRON : wood);
      } else if (hoch) kb.face([at(A, side * innen, A.y + .03), at(B, side * innen, B.y + .03), at(B, side * hw, B.y + .03), at(A, side * hw, A.y + .03)], [0, 1, 0], kerbC);
    }
  }
  // Venedig hat keine Rampen: flache, tiefe Stufen mit hellen Kanten aus istrischem Stein, oben ein Absatz
  const tv = plain ? null : treppeVon(sp, p, base, bike);
  if (tv) { const Y = (d: number) => weich(p.y, p.n, step, d), dd = .05, ra = tv[0] * step, rb = tv[1] * step, tritt = o.boden ?? k.concrete, uv: [number, number][] | undefined = o.boden ? [[1, 0], [1, 0], [1, 0], [1, 0]] : undefined;
    const kanten = [ra]; for (let d = ra, ref = Y(ra); d < rb; d += dd) if (Math.abs(Y(d) - ref) >= .125) { kanten.push(d); ref = Y(d); } if (rb - kanten[kanten.length - 1] > .2 || kanten.length < 2) kanten.push(rb); else kanten[kanten.length - 1] = rb;
    const oben: number[] = []; for (let i = 0; i + 1 < kanten.length; i++) { let y = -Infinity; for (let d = kanten[i]; d < kanten[i + 1]; d += dd) y = Math.max(y, Y(d)); oben.push(Math.max(y, Y(kanten[i + 1])) + .012); }
    const quer = (d: number, y: number): [V3, V3] => { const q = pose(p, d), x = weich(p.x, p.n, step, d), z = weich(p.z, p.n, step, d); return [[x + q.hz * innen, y, z - q.hx * innen], [x - q.hz * innen, y, z + q.hx * innen]]; };
    for (let i = 0; i < oben.length; i++) { const a = kanten[i], b = kanten[i + 1], y = oben[i], vorn = i === 0 || oben[i - 1] < y, hinten = i === oben.length - 1 || oben[i + 1] < y, s = a + (vorn ? .1 : 0), e = b - (hinten ? .1 : 0), n = Math.max(1, Math.ceil(e - s)), kante = WHITE.map(v => v * .92), ton = o.tone?.(Math.round(a / step)) ?? [.42, .42, .4];
      const flach = (u: number, v: number, w: Builder, c: number[], t?: [number, number][]) => { const [l, r] = quer(u, y), [l2, r2] = quer(v, y); w.face([l, r, r2, l2], [0, 1, 0], c, t); };
      if (vorn) flach(a, s, k.concrete, kante); if (hinten) flach(e, b, k.concrete, kante); for (let j = 0; j < n; j++) flach(s + (e - s) * j / n, s + (e - s) * (j + 1) / n, tritt, ton, uv);
      for (const [d, vor, tief, ist] of [[a, -1, i ? oben[i - 1] : Y(a) - .08, vorn], [b, 1, i < oben.length - 1 ? oben[i + 1] : Y(b) - .08, hinten]] as [number, number, number, boolean][]) if (ist) { const q = pose(p, d), [l, r] = quer(d, y), [l2, r2] = quer(d, tief); k.concrete.face([l2, r2, r, l], [q.hx * vor, 0, q.hz * vor], WHITE.map(v => v * .8)); } } }
  const W = half + 2.9;
  /** So weit reicht das Land bei s Metern auf dieser Seite, gemessen von der Mitte */
  const land = (s: number, side: number) => { if (!o.ufer) return W; const u = Math.max(0, Math.min(p.n - 1.001, s / step)), i = Math.floor(u), f = (q: number) => { const d = o.ufer!(q, side); return d > 90 ? W + .6 : d - .1; }; return Math.max(0, Math.min(W, f(i) * (1 - u + i) + f(i + 1) * (u - i))); };
  for (let i = 0; i < N; i++) { const A = st[i], B = st[i + 1];
    // Untersicht, an Pfeilern und Widerlagern schräg hinab
    if (A.under !== null || B.under !== null) body.face([at(A, -hw, low(A)), at(A, hw, low(A)), at(B, hw, low(B)), at(B, -hw, low(B))], [0, -1, 0], dark);
    // Boden unter aufgeständerten Teilen an Land: dort ist das Gelände für die Fahrbahn ausgeschnitten
    if (!arch && A.under !== null && B.under !== null && !A.wet && !B.wet) for (const side of [-1, 1]) { const la = Math.min(land(A.d, side), land(B.d, side)), i = Math.round(A.d / step), t = o.stein?.(i, side) ?? 0; (o.boden ?? k.concrete).face([at(A, 0, A.ground - .12), at(A, side * la, A.ground - .12), at(B, side * la, B.ground - .12), at(B, 0, B.ground - .12)], [0, 1, 0], o.tone?.(i) ?? [.42, .42, .4], o.boden ? [[t, 0], [t, 0], [t, 0], [t, 0]] : undefined); }
  }
  // Ufer unter der Brücke: der Boden zwischen dem letzten Stück Randstreifen und dem Wasser. Er folgt der wirklichen Uferlinie, auch wenn die schräg kreuzt oder der Weg vorher am Kanal entlangläuft. Über Wasser liegt hier nie etwas
  const qb = sp.quay === 'brick' ? k.brick : sp.quay === 'stone' ? k.stone : k.concrete, qc = sp.quay === 'brick' ? [.92, .88, .84] : sp.quay === 'stone' ? [.66, .72, .82] : [.62, .62, .62], bot = sp.water - 1.6, boden = o.boden ?? k.concrete;
  for (const end of [0, 1]) {
    if (sp.open & (end ? 2 : 1)) continue;
    const e = end ? sp.w1 : sp.w0, dir = end ? -1 : 1, s0 = end ? Math.max(e[0], e[1], e[2]) + step + 1 : Math.min(e[0], e[1], e[2]) - step - 1, s1 = end ? Math.min(e[0], e[1], e[2]) : Math.max(e[0], e[1], e[2]), n = Math.min(60, Math.max(4, Math.ceil(Math.abs(s1 - s0) / .7))), punkt = end ? sp.r1 : sp.r0, farbe = o.tone?.(punkt) ?? [.28, .28, .27];
    const pt = (d: number, off: number, y: number): V3 => { const q = pose(p, Math.max(0, Math.min(p.total, d))); return [q.x - q.hz * off, y, q.z + q.hx * off]; }, hoch = (d: number) => lerpBase(base, step, d) - .13;
    for (const side of [-1, 1] as const) { const stein = o.stein?.(punkt, side) ?? 0, uv: [number, number][] = [[stein, 0], [stein, 0], [stein, 0], [stein, 0]], es = e[side < 0 ? 1 : 2];
      // Je Scheibe längs des Wegs: von wo bis wo quer dazu ist Land?
      const quer = (s: number): [number, number] | null => { const g0 = dir * (e[0] - s) + .25, g1 = dir * (e[0] + (es - e[0]) * W / (half + 3) - s) + .25; if (g0 <= 0 && g1 <= 0) return null; let lo = 0, hi = W; if (g0 > 0 && g1 <= 0) hi = W * g0 / (g0 - g1); else if (g0 <= 0) lo = W * -g0 / (g1 - g0); hi = Math.min(hi, land(s, side)); return hi - lo > .05 ? [lo, hi] : null; };
      let A: [number, number] | null = null, sa = s0; for (let i = 0; i <= n; i++) { const sb = s0 + (s1 - s0) * i / n, B2 = quer(sb), q = pose(p, sb), aus: V3 = [-q.hz * side, 0, q.hx * side], vor: V3 = [q.hx * dir, 0, q.hz * dir];
        if (i && A && B2) { const ya = hoch(sa), yb = hoch(sb); boden.face([pt(sa, A[0] * side, ya), pt(sa, A[1] * side, ya), pt(sb, B2[1] * side, yb), pt(sb, B2[0] * side, yb)], [0, 1, 0], farbe, o.boden ? uv : undefined);
          if (A[1] < W - .05 || B2[1] < W - .05) qb.face([pt(sa, A[1] * side, bot), pt(sb, B2[1] * side, bot), pt(sb, B2[1] * side, yb), pt(sa, A[1] * side, ya)], aus, qc);
          if (A[0] > .05 || B2[0] > .05) qb.face([pt(sa, A[0] * side, bot), pt(sb, B2[0] * side, bot), pt(sb, B2[0] * side, yb), pt(sa, A[0] * side, ya)], [vor[0] - aus[0], 0, vor[2] - aus[2]], qc); }
        else if (i && A) { const ya = hoch(sa); qb.face([pt(sa, A[0] * side, bot), pt(sa, A[1] * side, bot), pt(sa, A[1] * side, ya), pt(sa, A[0] * side, ya)], vor, qc); }
        if (i === n && B2) { const yb = hoch(sb); qb.face([pt(sb, B2[0] * side, bot), pt(sb, B2[1] * side, bot), pt(sb, B2[1] * side, yb), pt(sb, B2[0] * side, yb)], vor, qc); }
        A = B2; sa = sb; } }
  }
  // Pfeiler unter Trägern
  if (!arch) { const pitch = sus ? 45 : sp.kind === 'steg' ? (len < 16 ? 0 : len / Math.ceil(len / 14)) : len / Math.max(1, Math.round(len / 34)), t0 = sus ? w0 + len * .17 : 0, t1 = sus ? w1 - len * .17 : 0;
    if (pitch) for (let i = 1; i < N; i++) { const A = st[i]; if (A.under === null || Math.floor((A.d - w0) / pitch) === Math.floor((st[i - 1].d - w0) / pitch) || sus && A.d > t0 - 20 && A.d < t1 + 20 || A.wet && (A.d - w0 < pitch * .5 || w1 - A.d < pitch * .5)) continue;
      const P: Place = { x: A.x, y: 0, z: A.z, ux: A.hx, uz: A.hz }, lw = sp.family === 'wood' ? .16 : Math.max(.5, Math.min(1.5, pitch * .035)), bot = A.wet ? sp.water - 2 : A.ground - 1;
      if (sp.family === 'wood') for (const z of [-hw + .25, hw - .25]) box(k.trim, P, -lw, lw, bot, A.under, z - lw, z + lw, wood.map(v => v * .7));
      else { box(k.concrete, P, -lw, lw, bot, A.under - .5, -hw * .55, hw * .55, [.66, .66, .65]); if (!plain) box(k.concrete, P, -lw * 1.3, lw * 1.3, A.under - .5, A.under, -hw * .9, hw * .9, [.7, .7, .69]); } }
    if (sus) cables(k, p, sp, st, hw, t0, t1, yAt, plain); }
}

/** Hängebrücke: zwei Türme, Tragseile und Hänger */
function cables(k: Kit, p: Path, sp: Span, st: St[], hw: number, t0: number, t1: number, yAt: (d: number) => number, plain: boolean) {
  const main = t1 - t0, Ht = Math.max(24, Math.min(165, main * .118)), c = sp.paint, tb = sp.stoneTowers ? k.stone : k.trim, tc: number[] = sp.stoneTowers ? [.8, .76, .7] : c, off = hw + 1.3, top0 = yAt(t0) + Ht, top1 = yAt(t1) + Ht;
  for (const d of [t0, t1]) { const q = pose(p, d), P: Place = { x: q.x, y: 0, z: q.z, ux: q.hx, uz: q.hz }, y = yAt(d), lx = Math.max(1.5, Ht * (sp.stoneTowers ? .085 : .034)), lz = Math.max(1.2, Ht * (sp.stoneTowers ? .07 : .026));
    // Beine verjüngen sich in drei Stufen, dazwischen Querriegel
    for (const z of [-off, off]) for (const [f0, f1, w] of [[0, .4, 1], [.4, .72, .86], [.72, 1, .72]]) box(tb, P, -lx * w, lx * w, f0 ? y + Ht * f0 : sp.water - 4, y + Ht * f1, z - lz * w, z + lz * w, tc);
    for (const f of sp.stoneTowers ? [.62, .97] : [.34, .58, .8, .975]) box(tb, P, -lx * .55, lx * .55, y + Ht * f - Ht * .035, y + Ht * f + Ht * .035, -off, off, tc);
    box(tb, P, -lx * .7, lx * .7, y - 9, y - 4.5, -off, off, tc);
    if (sp.stoneTowers) box(tb, P, -lx, lx, y + Ht * .97, y + Ht * 1.04, -off - lz, off + lz, tc.map(v => v * 1.08)); }
  // Tragseile: außen gerade zum Anker, in der Mitte als Parabel durchhängend. Hänger alle paar Meter
  const a0 = st[0].d + (t0 - st[0].d) * .12, a1 = st[st.length - 1].d - (st[st.length - 1].d - t1) * .12, thick = Math.max(.28, Math.min(.92, main * .00072)), sag = Ht - 3.5;
  const cableY = (d: number) => d <= t0 ? yAt(a0) + 1.2 + (top0 - yAt(a0) - 1.2) * Math.max(0, (d - a0) / (t0 - a0)) ** 1.25 : d >= t1 ? yAt(a1) + 1.2 + (top1 - yAt(a1) - 1.2) * Math.max(0, (a1 - d) / (a1 - t1)) ** 1.25 : top0 + (top1 - top0) * (d - t0) / main - 4 * sag * ((d - t0) / main) * (1 - (d - t0) / main);
  const n = Math.max(24, Math.min(plain ? 80 : 260, Math.round((a1 - a0) / 9))), cc: number[] = sp.stoneTowers ? [.3, .3, .3] : c;
  for (const side of [-1, 1]) { let prev: V3 | null = null;
    for (let i = 0; i <= n; i++) { const d = a0 + (a1 - a0) * i / n, q = pose(p, d), pt: V3 = [q.x - q.hz * off * side, cableY(d), q.z + q.hx * off * side]; if (prev) beam(k.trim, prev, pt, thick, thick, cc); prev = pt;
      if (!plain && i % 2 === 0 && i && i < n) { const dy = yAt(d); if (pt[1] - dy > 2) beam(k.trim, [q.x - q.hz * off * side, dy - .5, q.z + q.hx * off * side], pt, Math.max(.07, thick * .22), Math.max(.07, thick * .22), cc); } } }
}

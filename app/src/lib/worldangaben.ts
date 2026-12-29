// 3D-Welt: Was die freien Karten über ein einzelnes Haus wirklich wissen: Geschosse, Wandstoff, Farben, Dachform. Reine Rechnung ohne three, läuft im Faden der Kacheln.
// Zwei Quellen: die Farbangabe der Karte, die ohnehin geladen ist (dort steckt oft der Wandstoff darin), und die Gebäudekarte von Overture (worldhaeuser.ts), wo sie geladen wird.
// Wo nichts bekannt ist, kommt überall undefined heraus, und das Haus bleibt genau so, wie es der Bausatz würfelt.
import type { VectorTile, VectorTileFeature } from '@mapbox/vector-tile';
import { KACHELTON } from './kacheltoene.ts';

type Ecke = [number, number];
export type Wandstoff = 'putz' | 'ziegel' | 'stein' | 'beton' | 'glas' | 'blech' | 'holz' | 'fachwerk' | 'lehm';
export type Dachform = 'flach' | 'sattel' | 'walm' | 'krueppelwalm' | 'mansarde' | 'zelt' | 'pult' | 'kuppel' | 'zwiebel' | 'tonne';
export type Dachstoff = 'ziegel' | 'schiefer' | 'blech' | 'kupfer' | 'stroh' | 'gras' | 'beton' | 'glas' | 'pappe' | 'kies' | 'schindel';
/** Farbe in linearem RGB. echt: ein gemessener Farbwert; sonst nur ein Farbwort („rot“), der Ton ist eine Annahme */
export type Ton = { c: number[]; echt: boolean };
export type Angabe = { geschosse?: number; /** Oberkante samt Dach, Unterkante, Dachhöhe in Metern */ hoehe?: number; ab?: number; dachhoehe?: number; wandstoff?: Wandstoff; wandfarbe?: Ton; dachform?: Dachform; dachstoff?: Dachstoff; dachfarbe?: Ton; /** First quer zur langen Seite */ quer?: boolean; /** Wohin ein Pultdach abfällt, Kompassgrad */ dachrichtung?: number; klasse?: string };
/** Ein Teil eines Bauwerks (Turm, Kuppel, Schiff) mit seinem Umriss in Metern in der Kachel */
export type Bauteil = Angabe & { r: Ecke[]; loecher: Ecke[][] };
export type Bauwerk = Angabe & { id: string; r: Ecke[]; teile: Bauteil[] };

// ---------- Farben ----------
const lin = (v: number) => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
export const hexLin = (h: string) => [1, 3, 5].map(i => lin(parseInt(h.slice(i, i + 2), 16) / 255));
/** Heller und dunkler, Grün-Rot, Blau-Gelb nach Augenmaß (OKLab): gleiche Abstände sehen gleich groß aus */
export function lab([r, g, b]: number[]) { const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b); return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]; }
export function ausLab([L, a, b]: number[]) { const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3; return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s].map(v => Math.max(0, Math.min(1, v))); }
export const abstand = (p: number[], q: number[]) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
/** „Rot“ heißt in der Karte #FF0000 oder red. So sieht ein Haus aus, das jemand rot nennt */
const WORTFARBE: Record<string, string> = { white: '#efece4', black: '#45423f', grey: '#9d9c98', lightgrey: '#c4c3be', darkgrey: '#72716e', silver: '#b5b6b6', beige: '#dccfae', cream: '#eadfc2', sand: '#d9c39a', tan: '#c4a67c', yellow: '#e2c888', lightyellow: '#ecdfb4', gold: '#cfa656', orange: '#d39c68', red: '#a8503e', firebrick: '#984236', darkred: '#7c3a32', brick: '#a05c46', salmon: '#d9a08c', pink: '#dbaa9d', brown: '#8a664c', lightbrown: '#b08f6c', darkbrown: '#5e4636', green: '#98a886', darkgreen: '#5e7259', lightgreen: '#b6c4a4', olive: '#8c8a64', blue: '#93a9bd', lightblue: '#b4c6d2', darkblue: '#566a80', turquoise: '#8fb5ae', purple: '#a398b0' };
const ANDERS: Record<string, string> = { gray: 'grey', lightgray: 'lightgrey', darkgray: 'darkgrey', slategray: 'darkgrey', slategrey: 'darkgrey', dimgray: 'darkgrey', dimgrey: 'darkgrey', gainsboro: 'lightgrey', whitesmoke: 'white', snow: 'white', ivory: 'cream', linen: 'cream', oldlace: 'cream', antiquewhite: 'cream', cornsilk: 'cream', bisque: 'sand', wheat: 'sand', moccasin: 'sand', navajowhite: 'sand', sandybrown: 'sand', burlywood: 'tan', khaki: 'lightyellow', lemonchiffon: 'lightyellow', peachpuff: 'salmon', lightsalmon: 'salmon', darksalmon: 'salmon', coral: 'salmon', tomato: 'red', crimson: 'red', indianred: 'firebrick', maroon: 'darkred', darkorange: 'orange', goldenrod: 'gold', ochre: 'gold', chocolate: 'brown', sienna: 'brown', peru: 'lightbrown', saddlebrown: 'brown', darkseagreen: 'green', seagreen: 'darkgreen', forestgreen: 'darkgreen', palegreen: 'lightgreen', lightpink: 'pink', rosybrown: 'pink', cyan: 'turquoise', aqua: 'turquoise', teal: 'turquoise', navy: 'darkblue', royalblue: 'blue', steelblue: 'blue', skyblue: 'lightblue', lightsteelblue: 'lightblue', violet: 'purple', lavender: 'purple', terracotta: 'brick' };
/** Overture schreibt Farbwörter in Farbwerte um. Wer genau diesen Wert trägt, trug ein Wort */
const HEXWORT: Record<string, string> = { ffffff: 'white', '000000': 'black', ff0000: 'red', b22222: 'firebrick', '8b0000': 'darkred', '800000': 'darkred', b03060: 'darkred', a52a2a: 'brown', '8b4513': 'brown', ffff00: 'yellow', ffffe0: 'lightyellow', ffd700: 'gold', ffa500: 'orange', ff8c00: 'orange', ffc0cb: 'pink', fa8072: 'salmon', '008000': 'green', '00ff00': 'green', '006400': 'darkgreen', '2e8b57': 'darkgreen', '90ee90': 'lightgreen', '808000': 'olive', '0000ff': 'blue', '000080': 'darkblue', add8e6: 'lightblue', '87ceeb': 'lightblue', '00ffff': 'turquoise', '00eeee': 'turquoise', '40e0d0': 'turquoise', '008080': 'turquoise', '800080': 'purple', '808080': 'grey', '778899': 'grey', '708090': 'darkgrey', a9a9a9: 'darkgrey', d3d3d3: 'lightgrey', c0c0c0: 'silver', f5f5dc: 'beige', ffe4c4: 'sand', f5deb3: 'sand', d2b48c: 'tan', deb887: 'tan' };
/** Liest „red“, „light_brown“ oder „#EC8859“. undefined: unbrauchbar */
export function farbe(v: unknown): Ton | undefined {
  const s = String(v ?? '').trim().toLowerCase(); let h = /^#[0-9a-f]{6}$/.test(s) ? s.slice(1) : /^#[0-9a-f]{3}$/.test(s) ? s.slice(1).replace(/./g, '$&$&') : ''; const w = h ? HEXWORT[h] : (h = s.replace(/[\s_-]/g, ''), WORTFARBE[h] ? h : ANDERS[h]);
  return w ? { c: hexLin(WORTFARBE[w]), echt: false } : /^[0-9a-f]{6}$/.test(h) && s[0] === '#' ? { c: hexLin('#' + h), echt: true } : undefined;
}

// ---------- Was die Karten nennen ----------
/** Die Karte malt Häuser ohne Farbangabe in der Farbe ihres Wandstoffs: aus diesen Werten wird wieder der Stoff */
const KARTENSTOFF: Record<string, Wandstoff> = { '#bd8161': 'ziegel', '#dadbdb': 'putz', '#d48741': 'holz', '#d3c2b0': 'beton', '#6a7880': 'beton', '#b7b1a6': 'blech', '#b4a995': 'stein', '#5a81a0': 'glas', '#b3b0a9': 'fachwerk', '#9d8b75': 'lehm' };
const STOFFE: Record<string, Wandstoff> = { plaster: 'putz', brick: 'ziegel', stone: 'stein', concrete: 'beton', cement_block: 'beton', glass: 'glas', metal: 'blech', wood: 'holz', timber_framing: 'fachwerk', clay: 'lehm' };
const DACHSTOFFE: Record<string, Dachstoff> = { roof_tiles: 'ziegel', slate: 'schiefer', metal: 'blech', copper: 'kupfer', thatch: 'stroh', grass: 'gras', concrete: 'beton', glass: 'glas', tar_paper: 'pappe', gravel: 'kies', eternit: 'schiefer', wood: 'schindel' };
const FORMEN: Record<string, Dachform> = { flat: 'flach', gabled: 'sattel', saltbox: 'sattel', hipped: 'walm', half_hipped: 'krueppelwalm', mansard: 'mansarde', gambrel: 'mansarde', pyramidal: 'zelt', skillion: 'pult', dome: 'kuppel', onion: 'zwiebel', round: 'tonne' };
/** Angabe aus dem Feld colour der Karte */
export function ausKarte(colour: unknown): Angabe | undefined { const s = String(colour ?? '').toLowerCase(), stoff = KARTENSTOFF[s]; if (stoff) return { wandstoff: stoff }; const c = farbe(s); return c && { wandfarbe: c }; }
const zahl = (v: unknown, von: number, bis: number) => { const n = Number(v); return v !== undefined && n >= von && n <= bis ? n : undefined; };
/** Angaben einer Fläche der Gebäudekarte, geprüft: 20 m hoch mit einem Geschoss ist eine Kirche, kein Haus mit einem Geschoss */
export function ausOverture(p: Record<string, unknown>, /** Bauteile dürfen niedrig sein: ein Sockel von 1,2 m ist kein Haus ohne Höhe */ teil = false): Angabe {
  /* Höhen mit vielen krummen Nachkommastellen hat ein Rechner aus Satellitenbildern geschätzt, meist zu niedrig: das ist kein Wissen */ const a: Angabe = {}, h0 = zahl(p.height, teil ? .2 : 1.5, 900), h = h0 && Math.abs(h0 * 1000 - Math.round(h0 * 1000)) < .02 ? h0 : undefined, ab = zahl(p.min_height, .1, 850) ?? (zahl(p.min_floor, 1, 200) ?? 0) * 3.2, dh = zahl(p.roof_height, .2, 200), n = zahl(p.num_floors, 1, 200);
  if (h && h > ab) a.hoehe = h; if (ab) a.ab = ab; if (dh && (!h || dh <= h - ab + .01)) a.dachhoehe = dh;
  if (n) { /* gezählt wird vom Boden an, auch wenn der Teil erst weiter oben beginnt */ const je = a.hoehe ? (a.hoehe - (a.dachhoehe ?? 0)) / n : 3.2, m = ab ? Math.round(n - ab / je) : Math.round(n); if (je >= 2.1 && je <= 7.5 && m > 0) a.geschosse = m; }
  const w = STOFFE[String(p.facade_material)], f = FORMEN[String(p.roof_shape)], d = DACHSTOFFE[String(p.roof_material)], c = farbe(p.facade_color), dc = farbe(p.roof_color), k = p.class ?? p.subtype; if (w) a.wandstoff = w; if (f) a.dachform = f; if (d) a.dachstoff = d; if (c) a.wandfarbe = c; if (dc) a.dachfarbe = dc; if (p.roof_orientation === 'across') a.quer = true; const ri = zahl(p.roof_direction, 0, 360); if (ri !== undefined) a.dachrichtung = ri; if (k) a.klasse = String(k); return a;
}
/** Weiß diese Angabe etwas, das man am Haus sieht? */
export const nuetzlich = (a: Angabe | undefined | null) => !!a && (a.geschosse !== undefined || a.wandstoff !== undefined || a.wandfarbe !== undefined || a.dachform !== undefined || a.dachstoff !== undefined || a.dachfarbe !== undefined || a.hoehe !== undefined);

// ---------- Welche Angabe gehört zu welchem Haus? ----------
const flaeche = (r: Ecke[]) => { let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return Math.abs(a / 2); };
const drin = (r: Ecke[], x: number, y: number) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
type Kasten = { x0: number; x1: number; y0: number; y1: number };
const kasten = (r: Ecke[]): Kasten => { let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const p of r) { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1]; } return { x0, x1, y0, y1 }; };
function ringe(f: VectorTileFeature, k: number) { const out: { r: Ecke[]; loecher: Ecke[][] }[] = []; let sinn = 0; for (const g of f.loadGeometry()) { const r = g.slice(0, -1).map(p => [p.x * k, p.y * k] as Ecke); if (r.length < 3) continue; let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += r[j][0] * r[i][1] - r[i][0] * r[j][1]; if (!a) continue; sinn ||= Math.sign(a); if (Math.sign(a) === sinn) out.push({ r, loecher: [] }); else out.at(-1)?.loecher.push(r); } return out; }
type Eintrag = Kasten & { r: Ecke[]; f: number; a: Angabe; teil: boolean; haus: string };
const GITTER = 48, RASTER = 7;
export type Angabenkarte = { /** r: Umriss in Metern in der Kachel, h: seine Oberkante laut Karte, falls bekannt. null: nichts bekannt oder nicht sicher dasselbe Haus */ zu: (r: Ecke[], h?: number) => Angabe | null; /** Bauwerke, die in Teilen erfasst sind */ bauwerke: Bauwerk[]; zahl: number };
/** Liest eine Kachel der Gebäudekarte. seite: Breite in Metern */
export function angabenKarte(mehr: VectorTile | null, seite: number): Angabenkarte | null {
  if (!mehr) return null; const feld = new Map<number, Eintrag[]>(), nachId = new Map<string, { a: Angabe; r: Ecke[] }>(), teile = new Map<string, Bauteil[]>(); let n = 0;
  for (const name of ['building', 'building_part']) { const l = mehr.layers[name]; if (!l) continue; const teil = name === 'building_part', k = seite / l.extent;
    for (let i = 0; i < l.length; i++) { const f = l.feature(i), p = f.properties; if (f.type !== 3 || p.is_underground === true) continue; const a = ausOverture(p, teil), hat = p.has_parts === true, haus = (a.hoehe ?? 9) < 1.5 ? { ...a, hoehe: undefined } : a; if (!teil && !hat && !nuetzlich(a) && !a.klasse) continue;
      for (const { r, loecher } of ringe(f, k)) { const b = kasten(r), e: Eintrag = { ...b, r, f: flaeche(r), a: haus, teil, haus: String((teil ? p.building_id : p.id) ?? '') }; n++;
        if (teil) { const t = teile.get(e.haus), q = { ...a, r, loecher }; t ? t.push(q) : teile.set(e.haus, [q]); } else if (!nachId.has(e.haus) || flaeche(nachId.get(e.haus)!.r) < e.f) nachId.set(e.haus, { a, r });
        for (let v = Math.floor(b.y0 / GITTER); v <= Math.floor(b.y1 / GITTER); v++) for (let u = Math.floor(b.x0 / GITTER); u <= Math.floor(b.x1 / GITTER); u++) { const s = v * 4096 + u, t = feld.get(s); t ? t.push(e) : feld.set(s, [e]); } } } }
  const zu = (r: Ecke[], h?: number): Angabe | null => { const b = kasten(r), F = flaeche(r), nah = new Set<Eintrag>(); if (F < 2) return null; for (let v = Math.floor(b.y0 / GITTER); v <= Math.floor(b.y1 / GITTER); v++) for (let u = Math.floor(b.x0 / GITTER); u <= Math.floor(b.x1 / GITTER); u++) for (const e of feld.get(v * 4096 + u) ?? []) { /* deckt schon das Rechteck weniger als die Hälfte ab, ist es ein Nachbar: spart fast jede genaue Prüfung */ const w = Math.min(e.x1, b.x1) - Math.max(e.x0, b.x0), t = Math.min(e.y1, b.y1) - Math.max(e.y0, b.y0); if (w > 0 && t > 0 && w * t > (b.x1 - b.x0) * (b.y1 - b.y0) * .55 && e.f > F * .55) nah.add(e); }
    if (!nah.size) return null; const pt: Ecke[] = []; for (let v = 0; v < RASTER; v++) for (let u = 0; u < RASTER; u++) { const x = b.x0 + (b.x1 - b.x0) * (u + .5) / RASTER, y = b.y0 + (b.y1 - b.y0) * (v + .5) / RASTER; if (drin(r, x, y)) pt.push([x, y]); } if (pt.length < 3) return null;
    // Gleiches Haus heißt: gemeinsame Fläche geteilt durch gesamte Fläche mindestens sechs Zehntel. Liegt das Haus ganz in einem größeren, gelten von dem nur Stoff und Farbe
    let bestT: Eintrag | null = null, wT = .6, bestH: Eintrag | null = null, wH = .6, um: Eintrag | null = null; for (const e of nah) { let ja = 0; for (const q of pt) if (drin(e.r, q[0], q[1])) ja++; const I = ja / pt.length * F, w = I / (F + e.f - I) * (h && e.teil && e.a.hoehe ? 1 - Math.min(.3, Math.abs(e.a.hoehe / h - 1)) : 1) /* Turmgeschosse liegen übereinander auf demselben Grundriss: die Höhe entscheidet */; if (e.teil ? w > wT : w > wH) { if (e.teil) { wT = w; bestT = e; } else { wH = w; bestH = e; } } if (!e.teil && ja >= pt.length * .85 && (!um || e.f < um.f)) um = e; }
    const ganz = bestH?.a, eltern = ganz ?? (bestT && nachId.get(bestT.haus)?.a) ?? um?.a; if (!bestT && !ganz && !um) return null;
    const erbe: Angabe = {}; if (eltern) { if (eltern.wandstoff) erbe.wandstoff = eltern.wandstoff; if (eltern.wandfarbe) erbe.wandfarbe = eltern.wandfarbe; if (eltern.klasse) erbe.klasse = eltern.klasse; if (bestT && eltern.dachstoff) erbe.dachstoff = eltern.dachstoff; if (bestT && eltern.dachfarbe) erbe.dachfarbe = eltern.dachfarbe; }
    // Ein Teil mit eigenem Stoff nimmt nicht die Farbe des Ganzen an: der Turm aus Stein ist nicht rot, weil das Schiff es ist
    if (bestT?.a.wandstoff && !bestT.a.wandfarbe) delete erbe.wandfarbe; if (bestT?.a.wandfarbe && !bestT.a.wandstoff) delete erbe.wandstoff; if (bestT?.a.dachstoff && !bestT.a.dachfarbe) delete erbe.dachfarbe;
    const a: Angabe = { ...erbe, ...(ganz ?? {}), ...(bestT ? bestT.a : {}) }; return nuetzlich(a) || a.klasse ? a : null; };
  const bauwerke: Bauwerk[] = []; for (const [id, t] of teile) { const h = nachId.get(id); if (h) bauwerke.push({ ...h.a, id, r: h.r, teile: t }); } return { zu, bauwerke, zahl: n };
}
/** Beide Quellen zusammen: die Gebäudekarte geht vor, die Karte füllt, was dort fehlt */
export function vereine(a: Angabe | null | undefined, k: Angabe | undefined): Angabe | undefined { if (!a) return k; if (!k) return a; const o = { ...a }; if (!o.wandstoff && k.wandstoff && !o.wandfarbe) o.wandstoff = k.wandstoff; if (!o.wandfarbe && k.wandfarbe && !o.wandstoff) o.wandfarbe = k.wandfarbe; return o; }

// ---------- Vom Wissen zum Bausatz ----------
type Art = { name?: string; kachel: string; farben?: string[]; nur?: string };
type Deckung = { kachel: string; farben?: string[]; formen?: string[] };
type Regelteil = { geschoss: number; erdgeschoss?: number; wand: Art; waende?: Art[]; farben: { wand: string[] }; dach: { form: string; formen?: [string, number][]; neigung: number; kachel: string; farbe?: string; farben?: string[]; kacheln?: Deckung[] } };
export type Kitinfo = { name?: string; regeln: Regelteil; kacheln: Record<string, { c: string } | undefined> };
/** Was das Haussystem an diesem Haus nicht würfeln soll. Reine Zahlen und Namen: geht so auch an andere Fäden */
export type Wunsch = { /** nur diese Wandarten, je mit ihrem Farbton (0: wie der Bausatz würfelt) */ arten?: Record<string, number[] | 0>; form?: 'sattel' | 'giebel' | 'walm' | 'mansarde' | 'flach'; /** Name der Dachkachel */ decke?: string; dachton?: number[] };

const bild = (i: Kitinfo, k: string) => (i.kacheln[k]?.c ?? k).replace(/_c\.webp$/, '');
/** Woraus eine Wandart besteht, aus dem Namen ihres Bildes und ihrem eigenen */
export function stoffVon(name: string, datei: string): Wandstoff {
  if (/klinker|ziegel|_stock|backstein|brique|_ocre|lakhori|_braun|(amsterdam|london)_k_(rot|gelb|neu)$/.test(datei) || name === 'ziegel') return 'ziegel'; if (/kalkstein|sandstein|bruch|feldstein|quader$|_stein$|rustika|inka|granitt|schicht|refends|stone/.test(datei)) return 'stein';
  if (/fachwerk_wand/.test(datei)) return name === 'holz' ? 'holz' : 'fachwerk'; if (/holz|alpen_block|bretter|balken|bambus|panel|ligg|laft|_brett|_lap|matte|planks|nordamerika_wand/.test(datei)) return 'holz'; if (/schiefer/.test(datei)) return 'stein'; if (/lehm|adobe|erde/.test(datei)) return 'lehm';
  if (/concrete|beton|_block$|paneel|kies|_hohl|_neu$/i.test(datei)) return 'beton'; if (/metal|trapez|quer|_well$/i.test(datei)) return name === 'metall' ? 'glas' : 'blech'; return 'putz';
}
export function dachstoffVon(name: string, datei: string): Dachstoff { const s = name + ' ' + datei; return /schiefer/.test(s) ? 'schiefer' : /schindel/.test(s) ? 'schindel' : /stroh|palm/.test(s) ? 'stroh' : /torv/.test(s) ? 'gras' : /blech|well|falz|zink|rost|welle/.test(s) ? 'blech' : /flach|estrich|terrasse/.test(s) ? 'beton' : 'ziegel'; }
/** Der Farbton (Faktor auf das Bild), mit dem eine Fläche dem Gewünschten am nächsten kommt und dabei im Rahmen der Palette bleibt. d: wie weit das Ergebnis noch daneben liegt */
export function tonNah(palette: string[], datei: string, w: Ton): { ton: number[]; d: number } {
  const m = hexLin('#' + (KACHELTON[datei] ?? 'e6e6e6')), roh = palette.map(hexLin), P = roh.map(c => lab(c.map((v, i) => v * m[i]))), ziel = lab(w.c); let k = 0; P.forEach((q, i) => { if (abstand(q, ziel) < abstand(P[k], ziel)) k = i; });
  const buntM = Math.hypot(...lab(m).slice(1)); if (buntM > .022) return { ton: roh[k], d: abstand(P[k], ziel) };   // Sichtziegel, Holz, Naturstein: das Foto bringt seine Farbe mit, gestrichen wird nicht
  // Neutraler Putz: dem Wunsch entgegen, aber nie bunter, heller oder dunkler, als man hier streicht
  const bunt = P.map(q => Math.hypot(q[1], q[2])), hell = P.map(q => q[0]), C = Math.max(.05, Math.min(.13, Math.max(...bunt) + .015)), t = w.echt ? .75 : abstand(P[k], ziel) < .045 ? 0 : .6, z = P[k].map((v, i) => v + (ziel[i] - v) * t); z[0] = Math.max(Math.min(...hell) - .1, Math.min(Math.max(...hell) + .01, z[0])); const c = Math.hypot(z[1], z[2]); if (c > C) { z[1] *= C / c; z[2] *= C / c; }
  return { ton: ausLab(z).map((v, i) => Math.min(1, v / Math.max(.02, m[i]))), d: abstand(z, ziel) };
}
/** So weit darf ein Ton daneben liegen, damit er noch als der genannte gilt */
const NAH = .11;
/** Übersetzt die Angabe in das, was dieser Bausatz kann. undefined: nichts davon passt hierher, das Haus bleibt gewürfelt */
export function wunschFuer(a: Angabe | undefined, i: Kitinfo): Wunsch | undefined {
  if (!a) return undefined; const R = i.regeln, o: Wunsch = {}, D = R.dach, steil = D.neigung > 8;
  const arten = [R.wand, ...(R.waende ?? [])].filter(x => x.nur !== 'eg' && x.name !== undefined || x === R.wand); let l = arten.map(x => ({ n: x.name ?? '', stoff: stoffVon(x.name ?? '', bild(i, x.kachel)), x }));
  if (a.wandstoff) { const w = a.wandstoff, passt = l.filter(q => q.stoff === w || w === 'beton' && q.stoff === 'putz'); /* Kann der Bausatz den Stoff nicht, gilt die Farbe nur für Putz: ein rotes Holzhaus wird nie zum roten Ziegelhaus */ l = passt.length ? passt : a.wandfarbe ? l.filter(q => q.stoff === 'putz') : []; } else if (!a.wandfarbe) l = [];
  if (l.length) { const t = l.map(q => ({ n: q.n, ...(a.wandfarbe ? tonNah(q.x.farben ?? R.farben.wand, bild(i, q.x.kachel), a.wandfarbe) : { ton: 0 as const, d: 0 }) })), d0 = Math.min(...t.map(q => q.d)); const gut = d0 > NAH ? (a.wandstoff ? t.map(q => ({ ...q, ton: 0 as const })) : []) : t.filter(q => q.d <= d0 + .03); if (gut.length && (a.wandstoff || a.wandfarbe) && !(gut.length === arten.length && gut.every(q => q.ton === 0))) o.arten = Object.fromEntries(gut.map(q => [q.n, q.ton])); }
  const f = a.dachform; if (steil) { if (f === 'sattel') o.form = a.quer ? 'giebel' : 'sattel'; else if (f === 'walm' || f === 'zelt' || f === 'krueppelwalm') o.form = 'walm'; else if (f === 'mansarde' && (D.form === 'mansarde' || D.formen?.some(q => q[0] === 'mansarde'))) o.form = 'mansarde'; else if (f === 'flach') o.form = 'flach'; } else if (f === 'flach' && D.form !== 'flach') o.form = 'flach';
  // Dach: erst die Deckung aus demselben Stoff, dann der nächste Ton ihrer Palette. Auf flachen Dächern sieht man beides kaum
  if (steil && o.form !== 'flach' && (a.dachstoff || a.dachfarbe)) { let dl: Deckung[] = [{ kachel: D.kachel, farben: D.farben ?? (D.farbe ? [D.farbe] : undefined) }, ...(D.kacheln ?? [])].filter(k => !k.formen || !o.form || k.formen.includes(o.form)); const w = a.dachstoff === 'kupfer' ? 'blech' : a.dachstoff, st = dl.filter(k => dachstoffVon(k.kachel, bild(i, k.kachel)) === w), fest = w && st.length > 0; if (fest) dl = st;
    if (a.dachfarbe) { const t = dl.map(k => ({ k: k.kachel, ...tonNah(k.farben ?? ['#ffffff'], bild(i, k.kachel), a.dachfarbe!) })).sort((p, q) => p.d - q.d)[0]; if (t && t.d <= NAH) { if (D.kacheln?.length) o.decke = t.k; o.dachton = t.ton; } else if (fest && D.kacheln?.length) o.decke = dl[0].kachel; } else if (fest && D.kacheln?.length) o.decke = dl[0].kachel; }
  return Object.keys(o).length ? o : undefined;
}
/** Flacher als so wird ein Dach nie, auch wenn die Höhe der Karte wenig Platz lässt: 18 Grad unter der Neigung des Bausatzes, mindestens 22 Grad. Gilt auch im Haussystem (flacher in worldkitbau.ts) */
export const neigungMin = (neigung: number) => Math.min(neigung, Math.max(22, neigung - 18));
/** So viel der bekannten Höhe darf höchstens das Dach sein. Sonst wird aus einem breiten Haus eine Hütte mit Riesendach */
const DACHTEIL = .33;
/** Die Karte nennt die Höhe samt Dach. Wie viel davon ist Wand, und wie hoch darf das Dach höchstens werden? Gerechnet wie im Haussystem: halbe Tiefe mal Neigung, höchstens so hoch wie dort erlaubt. dach fehlt: keine Grenze (flaches Dach, Mansarde, Bausatz noch nicht da) */
export function wandUndDach(h: number, R: { geschoss: number; erdgeschoss?: number; dach: Kitinfo['regeln']['dach'] & { hochMax?: number }; haus?: { breite: number[] } } | undefined, ring: ArrayLike<number>, a?: Angabe): { wand: number; dach?: number } {
  const alt = { wand: h - Math.min(3.2, h * .2) }, D = R?.dach; /* Ohne genannte Höhe rechnet die Grundkarte sie aus den Geschossen aus (je 3,66 m): darin steckt kein Dach */ if (!a?.hoehe || !D || D.neigung <= 8 || D.form === 'flach' || D.form === 'mansarde' || a?.dachform === 'flach' || a?.dachform === 'mansarde') return alt;
  // Kleinstes Rechteck um den Umriss, an einer Hauskante ausgerichtet
  const n = ring.length / 2; let F = 0, lang = 0, kurz = 0, klein = Infinity; for (let i = 0; i < n; i++) { const j = (i + 1) % n, dx = ring[j * 2] - ring[i * 2], dz = ring[j * 2 + 1] - ring[i * 2 + 1], l = Math.hypot(dx, dz); F += ring[i * 2] * ring[j * 2 + 1] - ring[j * 2] * ring[i * 2 + 1]; if (l < 1.5) continue; let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity; for (let k = 0; k < n; k++) { const u = (ring[k * 2] * dx + ring[k * 2 + 1] * dz) / l, v = (ring[k * 2 + 1] * dx - ring[k * 2] * dz) / l; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); } const b = u1 - u0, c = v1 - v0; if (b * c < klein) { klein = b * c; lang = Math.max(b, c); kurz = Math.min(b, c); } }
  if (klein === Infinity) return alt; F = Math.abs(F) / 2; const B = R!.haus?.breite, /* Häuserzeilen teilt das Haussystem in Häuser: die Grenze für große Dächer gilt dann je Haus */ zeile = B && lang > Math.min(B[1] * 1.35, Math.max(B[1] * 1.15, B[0] * 1.8)) && F > .78 * klein, je = zeile ? (B[0] + B[1]) / 2 * kurz : F;
  const form = Math.min(D.hochMax ?? (je < 320 ? 10.5 : 7), kurz / 2 * Math.tan(D.neigung * Math.PI / 180)), /* Eine genannte Dachhöhe gilt nur, soweit der Bausatz sie auf diesem Umriss baut: ein großes Dach über mehreren schmalen Teilen senkt sonst jede Wand um das ganze Dach */ sagt = a.dachhoehe && a.dachhoehe < h * .6 ? a.dachhoehe : 0, gilt = sagt > 0 && sagt <= form, /* Auf schmalen Häusern baut der Bausatz nur ein niedriges Dach, dann wird auch nur so viel abgezogen */ dach = gilt ? sagt : sagt ? form : Math.min(DACHTEIL * h, form); let wand = Math.max(2.3, h - dach);
  /* Ginge der Wand dabei ein Geschoss verloren, wird lieber das Dach flacher, höchstens bis zur kleinsten glaubhaften Neigung */ const e = R!.erdgeschoss ?? R!.geschoss, zahl = (w: number) => Math.max(1, Math.round((w - e) / R!.geschoss) + 1), flachste = Math.min(form, kurz / 2 * Math.tan(neigungMin(D.neigung) * Math.PI / 180)); if (!gilt) for (let n = zahl(alt.wand); n > zahl(wand); n--) { const w = e + (n - 1.5) * R!.geschoss + .02; if (h - w >= flachste) { wand = Math.max(wand, w); break; } }
  return { wand, dach: Math.max(1, h - wand) };
}
/** Wandhöhe aus der Zahl der Geschosse, in den Maßen des Bausatzes. h: Höhe, die bisher galt; undefined: Geschosse unbekannt oder unglaubwürdig, es bleibt dabei */
export function geschossHoehe(a: Angabe | undefined, R: { geschoss: number; erdgeschoss?: number }, flach: boolean, /** Dachhöhe aus wandUndDach */ dach?: number): number | undefined {
  const n = a?.geschosse; if (!n) return undefined; const g = R.geschoss, e = R.erdgeschoss ?? g, k = e > 1.75 * g ? 2 : 1 /* Erdgeschoss mit Zwischengeschoss (Paris) */, soll = n <= k ? e * n / k : e + (n - k) * g; if (!a.hoehe) return soll;
  const wand = a.hoehe - (a.ab ?? 0) - (a.dachhoehe ?? (flach ? .6 : dach ?? Math.min(3.2, a.hoehe * .2))); if (wand < 2.3 || Math.abs(wand / soll - 1) > .35) return soll; return n <= k ? wand : Math.max(soll - .4 * g, Math.min(soll + .4 * g, wand));
}
/** Was die Wahl des Bausatzes wissen muss. In Britannien ist ein weißes oder pastellfarbenes Haus immer verputzt, sonst zeigt es Ziegel */
export function fuerWahl(a: Angabe | undefined, gegend: string): { stoff?: Wandstoff; dach?: 'flach' | 'steil'; wohn?: boolean } {
  if (!a) return {}; const f = a.dachform, stoff = a.wandstoff ?? (gegend === 'london' && a.wandfarbe && lab(a.wandfarbe.c)[0] > .78 ? 'putz' : undefined);
  return { ...(stoff ? { stoff } : {}), ...(f === 'flach' ? { dach: 'flach' as const } : f && /^(sattel|walm|krueppelwalm|mansarde|zelt)$/.test(f) ? { dach: 'steil' as const } : {}), ...(wohnhaus(a) ? { wohn: true } : {}) };
}
/** Kein Haus, sondern ein Kleinbau: Überdachung auf Stützen, Kiosk, Toiletten, Garage. Nie Fenster mit Gardinen, nie ein Ladenschild */
export type Kleinart = 'dach' | 'kiosk' | 'klo' | 'schuppen' | /** schlichter Bau in einer Ausgrabungsstätte (worldstaetten.ts) */ 'dienst';
export const kleinart = (klasse: string | undefined): Kleinart | undefined => !klasse ? undefined : /^(roof|carport|shelter|canopy|pavilion)$/.test(klasse) ? 'dach' : /^(kiosk|guardhouse|ticket_office)$/.test(klasse) ? 'kiosk' : klasse === 'toilets' ? 'klo' : /^(garages?|shed|transformer_tower|outbuilding|service)$/.test(klasse) ? 'schuppen' : undefined;
/** Höhen, die keine Karte kennt, aus der Nachbarschaft: Häuser mit bekannter Höhe im Umkreis, deren Grundriss höchstens doppelt oder halb so groß ist. Nahe und gleich große zählen mehr.
 * Karten nennen die Höhe eher bei hohen Häusern. Sind die meisten Nachbarn ohne Angabe, gilt deshalb nicht der mittlere Wert, sondern der am unteren Drittel. Weiß es nebenan niemand, zählt das Viertel (weit).
 * Weiß es auch das Viertel nicht, gilt der mittlere Wert im Umkreis von 300 m, wenn dort jeder Zehnte bekannt ist, und in der Zeile am Meer der mittlere Wert dieser Uferzeile: Strandhäuser sind höher als alles dahinter (Copacabana).
 * undefined: Niemand in der Nähe weiß etwas, oder in der ganzen Kachel sind es keine drei von hundert (Cusco, Boppard; am Meer zählt das nicht). Dann gilt die Vorgabe der Gegend.
 * Gemessen an 10145 versteckten Höhen in 25 Kacheln, die Hälfte bekannt: Fehler in der Mitte 3,0 statt 5,4 m, auf ein Geschoss genau 52 statt 33 % */
/** Umrisse ganzer Bauwerke, die die Karte ausblendet, weil sie deren Einzelteile hat: Zu welchem gehört der Punkt? */
export function bauwerke(l: [number, number][][]): (x: number, z: number) => number | undefined {
  const k = l.map(r => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [x, z] of r) { a = Math.min(a, x); b = Math.min(b, z); c = Math.max(c, x); d = Math.max(d, z); } return [a, b, c, d]; });
  return (x, z) => { for (let n = 0; n < l.length; n++) { const [a, b, c, d] = k[n], r = l[n]; if (x < a || z < b || x > c || z > d) continue; let drin = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > z !== r[j][1] > z && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) drin = !drin; if (drin) return n; } return undefined; };
}
export function schaetzeHoehen(l: { x: number; z: number; /** Grundfläche in m² */ f: number; /** bekannte Höhe */ h?: number; /** Abstand zum Meer, siehe meerAbstand */ meer?: number; /** Nummer des Bauwerks, zu dem dieser Einzelteil gehört */ stueck?: number }[], umkreis = 160, weit = 500, /** so viele Höhen kennt die Karte, Einzelteile mitgezählt */ kennt = 0): (number | undefined)[] {
  // Rathaus, Dom und Palast stehen in der Karte oft als viele Einzelteile. Zusammen zählen sie wie ein einziges Haus (Höhe des mittleren Quadratmeters), sonst wird in Kopenhagen jeder Schuppen im Hof 30 m hoch
  if (l.some(q => q.stueck !== undefined && q.h !== undefined)) { const g = new Map<number, typeof l>(); for (const q of l) if (q.stueck !== undefined && q.h !== undefined) { const t = g.get(q.stueck); if (t) t.push(q); else g.set(q.stueck, [q]); }
    // Ein ganzer Block aus lauter ähnlich hohen Häusern unter einem Umriss ist kein Bauwerk: dort zählt jedes Haus für sich
    for (const [k, t] of g) if (t.reduce((s, q) => s + q.f, 0) > 8000 && Math.max(...t.map(q => q.h!)) <= 2 * Math.min(...t.map(q => q.h!))) g.delete(k);
    const ganz = [...g.values()].map(t => { t.sort((a, b) => a.h! - b.h!); const f = t.reduce((s, q) => s + q.f, 0), nah = t.filter(q => q.meer !== undefined).map(q => q.meer!); let s = 0; return { x: t.reduce((s, q) => s + q.x * q.f, 0) / f, z: t.reduce((s, q) => s + q.z * q.f, 0) / f, f, h: t.find(q => (s += q.f) >= f / 2)!.h, meer: nah.length ? Math.min(...nah) : undefined }; });
    // Die Teile selbst scheiden ganz aus, auch beim Zählen der Häuser ohne Höhe
    const teil = (q: typeof l[number]) => q.stueck !== undefined && q.h !== undefined && g.has(q.stueck), rest = l.filter(q => !teil(q)), r = schaetzeHoehen([...rest.map(q => ({ ...q, stueck: undefined })), ...ganz], umkreis, weit, l.filter(q => q.h !== undefined).length); let n = 0; return l.map(q => teil(q) ? undefined : r[n++]); }
  const bekannt = l.filter(q => q.h !== undefined), genug = Math.max(kennt, bekannt.length) >= Math.max(3, l.length * .03), amMeer = (q: { f: number; meer?: number }) => q.meer !== undefined && q.meer < UFERZEILE && q.f >= 120; if (bekannt.length < 3 || !genug && !l.some(amMeer)) return l.map(() => undefined);
  const feld = new Map<number, number[]>(), Z = umkreis, k = (x: number, z: number) => Math.floor(z / Z) * 8192 + Math.floor(x / Z); l.forEach((q, i) => { const s = k(q.x, q.z), t = feld.get(s); t ? t.push(i) : feld.set(s, [i]); });
  const wahl = (g: [number, number][], teil: number) => { g.sort((a, b) => a[0] - b[0]); const ziel = g.reduce((s, w) => s + w[1], 0) * teil; let s = 0; for (const w of g) { s += w[1]; if (s >= ziel) return w[0]; } return g[g.length - 1][0]; }, gew = (o: { f: number }, q: { f: number }, d: number) => (1.2 - Math.abs(Math.log2(o.f / q.f))) / (15 + d);
  /** Mittlere bekannte Höhe im Umkreis, Häuser bis zum Vierfachen der Größe. Davon muss ein Teil bekannt sein */
  const mitte = (q: typeof l[number], r: number, anteil: number, gilt: (o: typeof l[number]) => boolean) => { const g: number[] = []; let n = 0; /* nur die Felder ringsum: sonst fragt in dichten Städten jedes Haus alle 20.000 anderen */ for (let b = Math.floor((q.z - r) / Z); b <= Math.floor((q.z + r) / Z); b++) for (let a = Math.floor((q.x - r) / Z); a <= Math.floor((q.x + r) / Z); a++) for (const j of feld.get(b * 8192 + a) ?? []) { const o = l[j], dx = o.x - q.x, dz = o.z - q.z; if (o === q || o.f > q.f * 4 || o.f < q.f / 4 || dx * dx + dz * dz > r * r || !gilt(o)) continue; n++; if (o.h !== undefined) g.push(o.h); } if (g.length < 3) return undefined; return g.length < n * anteil ? undefined : g.sort((a, b) => a - b)[g.length >> 1]; };
  const spaeter = (q: typeof l[number]) => q.f < 60 ? undefined : (genug || amMeer(q) ? mitte(q, 300, .1, o => o.f >= 60) : undefined) ?? (amMeer(q) ? mitte(q, 1200, .05, amMeer) : undefined);
  return l.map((q, i) => { if (q.h !== undefined) return undefined; if (!genug) return spaeter(q); const g: [number, number][] = [], hi = q.f * 2, lo = q.f / 2; let stumm = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) for (const j of feld.get(k(q.x + a * Z, q.z + b * Z)) ?? []) { const o = l[j]; if (o.f > hi || o.f < lo || j === i) continue; const dx = o.x - q.x, dz = o.z - q.z, d = dx * dx + dz * dz; if (d > umkreis * umkreis) continue; if (o.h === undefined) { stumm++; continue; } g.push([o.h, gew(o, q, Math.sqrt(d))]); }
    if (g.length > 2 && g.length > (g.length + stumm) * .05) return wahl(g, g.length < stumm ? .33 : .5); if (Math.max(kennt, bekannt.length) < Math.max(5, l.length * .05)) return spaeter(q);
    /* Nebenan weiß es niemand: dann das Viertel */ g.length = 0; for (const o of bekannt) { if (o.f > hi || o.f < lo) continue; const d = Math.hypot(o.x - q.x, o.z - q.z); if (d <= weit) g.push([o.h!, gew(o, q, d)]); } return g.length > 4 ? wahl(g, .33) : spaeter(q); });
}
const AMT = /church|cathedral|chapel|monastery|convent|abbey|basilica|mosque|minaret|temple|shrine|synagogue|religious|town_?hall|city_?hall|courthouse|parliament|bell_tower|campanile/, WOHNTURM = /apartment|residential|dormitory|office|commercial|retail|hotel|house|industrial|hospital|school|transportation/;
/** Rathaus- und Kirchtürme: hohe Teile, aus denen nie ein Hochhaus wird. Entweder nennt die Karte einen Glaubens- oder Amtsbau (auch bei einem anderen Teil desselben Bauwerks), oder der schlanke Teil heißt dort Sehenswürdigkeit (Turm der Westerkerk in Amsterdam), oder ein schlanker Teil ragt weit über ein sonst niedriges Bauwerk. Die Aufsätze echter Wolkenkratzer stehen auf hohen Bauten und zählen nicht: ohne Klasse gilt es nur bis 80 m und über einem Bau unter 30 m */
export function turmteile(l: { f: number; h?: number; stueck?: number; klasse?: string }[]): boolean[] {
  const g = new Map<number, typeof l>(); for (const q of l) if (q.stueck !== undefined && q.h !== undefined) { const t = g.get(q.stueck); if (t) t.push(q); else g.set(q.stueck, [q]); }
  const mitte = new Map([...g].map(([k, t]) => { const s = [...t].sort((a, b) => a.h! - b.h!), F = s.reduce((x, q) => x + q.f, 0); let y = 0; return [k, t.length > 1 ? s.find(q => (y += q.f) >= F / 2)!.h! : Infinity] as const; }));
  return l.map(q => q.h !== undefined && q.h >= 24 && (AMT.test(q.klasse ?? '') || q.stueck !== undefined && q.f < 250 && q.h <= 120 && !WOHNTURM.test(q.klasse ?? '') && (q.klasse === 'entertainment' || g.get(q.stueck)!.some(o => AMT.test(o.klasse ?? '')) || q.h <= 80 && mitte.get(q.stueck)! < Math.min(30, q.h * .7))));
}
/** Strandbuden ohne Angabe (Copacabana): klein, nah am offenen Meer, drei bekannte Kioske oder freie Dächer im Umkreis von 150 m und kein größeres Haus näher als 12 m. An zwölf Küstenorten stimmte das bei 11 von 13 Bauten mit bekannter Höhe. In Benidorm meist nicht, dort nennt die Karte die Höhen aber fast überall selbst.
 * Dazu ohne Kioske daneben: höchstens 12 m vom Sand, und im Umkreis von 120 m steht kein größeres Haus näher am Meer. Das stimmte nur bei 6 von 8. Im Zweifel ist es trotzdem eine Bude: Ein Wohnhaus auf dem Sand wäre der gröbere Fehler */
export function strandbuden(l: { x: number; z: number; f: number; h?: number; meer?: number; klasse?: string }[], /** höchstens 12 m vom Sand */ amSand: (x: number, z: number) => boolean = () => false): boolean[] {
  const nah = l.filter(q => q.meer !== undefined && q.meer < 260), bude = nah.filter(q => q.f < 130 && q.meer! < 200 && ['dach', 'kiosk', 'klo'].includes(kleinart(q.klasse) ?? '')), gross = nah.filter(q => q.f > 150 && !kleinart(q.klasse));
  return l.map(q => q.h === undefined && q.meer !== undefined && q.meer < 299 && q.f >= 12 && q.f <= 130 && !kleinart(q.klasse) && !(q.klasse && /house|residential|apartments|detached|hotel|terrace|bungalow/.test(q.klasse)) && !gross.some(o => Math.hypot(o.x - q.x, o.z - q.z) - (Math.sqrt(o.f) + Math.sqrt(q.f)) / 2 < 12) && (q.meer < 200 && bude.filter(o => Math.hypot(o.x - q.x, o.z - q.z) < 150).length > 2 || amSand(q.x, q.z) && !gross.some(o => o.meer! < q.meer! && Math.hypot(o.x - q.x, o.z - q.z) < 120)));
}
/** Liegt eine Stelle auf dem Sand oder höchstens so weit daneben? */
export function sandNah(vt: VectorTile | null, seite: number, weit = 12): (x: number, y: number) => boolean {
  const w = vt?.layers.landcover, R: [number, number][][] = []; if (w) for (let i = 0; i < w.length; i++) { const f = w.feature(i); if (f.type === 3 && f.properties.class === 'sand') for (const g of f.loadGeometry()) R.push(g.map(p => [p.x / w.extent * seite, p.y / w.extent * seite])); }
  return (x, y) => R.some(r => { let innen = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [ax, ay] = r[j], [bx, by] = r[i], t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2 || 1))); if (Math.hypot(ax + (bx - ax) * t - x, ay + (by - ay) * t - y) <= weit) return true; if (by > y !== ay > y && x < (ax - bx) * (y - by) / (ay - by) + bx) innen = !innen; } return innen; });
}
/** So nah am Meer gehört ein Haus zur Uferzeile */ export const UFERZEILE = 250;
/** Abstand zum offenen Meer in Metern, höchstens weit. Nur die Klasse „ocean": An Fluss und See baut man anders */
export function meerAbstand(vt: VectorTile | null, seite: number, weit = 300): ((x: number, y: number) => number) | null {
  const w = vt?.layers.water; if (!w) return null; let da = false; const feld = new Map<number, number[]>(), nr = (x: number, y: number) => (Math.floor(y / weit) + 8) * 256 + Math.floor(x / weit) + 8;
  for (let i = 0; i < w.length; i++) { const f = w.feature(i); if (f.type !== 3 || f.properties.class !== 'ocean') continue; for (const g of f.loadGeometry()) { const r = g.map(p => [p.x / w.extent * seite, p.y / w.extent * seite] as [number, number]); da = true; for (let j = 1; j < r.length; j++) { const [ax, ay] = r[j - 1], [bx, by] = r[j], n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / 20)); for (let q = 0; q < n; q++) { const x = ax + (bx - ax) * q / n, y = ay + (by - ay) * q / n, k = nr(x, y), l = feld.get(k); l ? l.push(x, y) : feld.set(k, [x, y]); } } } }
  return da ? (x, y) => { let d = weit * weit; for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const l = feld.get(nr(x + u * weit, y + v * weit)); if (l) for (let i = 0; i < l.length; i += 2) { const e = (l[i] - x) ** 2 + (l[i + 1] - y) ** 2; if (e < d) d = e; } } return Math.sqrt(d); } : null;
}
/** Hier wohnt man: keine Schaufenster, keine Hallen */
export const wohnhaus = (a: Angabe | undefined) => !!a?.klasse && /^(house|detached|semidetached_house|terrace|bungalow|cabin|farm|stilt_house|static_caravan)$/.test(a.klasse);

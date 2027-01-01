// Straßenbäume und Alleen der 3D-Welt. Die Karte kennt keine Baumreihen, darum entstehen sie nach Regeln: breite Straßen der Innenstadt bekommen Bäume dicht hinter dem Bordstein,
// Mittelstreifen je nach Breite ein bis vier Reihen, und eine kurze Liste berühmter Alleen sagt, was dort wirklich steht. Läuft im Hintergrund, nur Zahlen, kein three.js.
import { LADENVIERTEL } from './worldkitwahl.ts'; // Laden:
import { ART, bluete, darf } from './flora.ts';

/** Eine Straße in Metern der Welt (x nach Osten, z nach Süden). halb: halbe Fahrbahn, geh: Breite des Gehwegs je Seite, ein: Einbahn (in Richtung der Punkte), schiene: Gleis */
export type Strasse = { pts: ArrayLike<number>; halb: number; geh: number; cls: string; sub: string; ein: boolean; bruecke: boolean; schiene?: boolean };
/** grube: 0 steht im Grünen, 1 Baumscheibe aus Erde, 2 mit Gitterrost */
export type Strassenbaum = { art: number; x: number; z: number; gross: number; grube: 0 | 1 | 2 };
export type AlleeIn = {
  strassen: Strasse[]; /** Stil der Gegend aus worldstyle.ts */ style: number; lat: number; lon: number; /** Höhe über dem Meer in Metern; fehlt sie, gilt das Tiefland */ hoch?: number; /** Länge und Breite in Meter der Welt */ ort: (lat: number, lon: number) => [number, number];
  /** Wie dicht bebaut, 0 bis 1 */ stadt: (x: number, z: number) => number; /** belegt() aus worldroads.ts: 0 frei, 1 Weg oder Platz, 2 Gehweg, 3 Fahrbahn, 4 Kreuzung */ weg: (x: number, z: number, abstand: number) => number;
  /** Steht hier ein Haus? */ haus: (x: number, z: number) => boolean; /** Darf hier ein Baum stehen: in der Kachel, kein Wasser, weg von der Strecke und aus Wahrzeichen heraus */ frei: (x: number, z: number, /** so weit bleibt der Baum vom Rand der Strecke weg, sonst 2,2 m */ rand?: number) => boolean; /** Gassen der Altstadt */ gasse?: (x: number, z: number) => boolean; /** Genaue Entfernung zur ersten Hauswand in dieser Richtung, höchstens weit */ front?: (x: number, z: number, nx: number, nz: number, weit: number) => number; /** Gezeichnetes Wasser, für die Baumreihen an Grachten */ wasser?: (x: number, z: number) => boolean; /** Strand der Karte, für die Palmen an Promenaden der Tropen */ sand?: (x: number, z: number) => boolean;
};

/** Platz in der Zahl für die Größe: 100 mal Baumscheibe plus Größe. forest() in flora.ts liest das wieder heraus */
export const groesse = (b: Strassenbaum) => (b.grube + 1) * 100 + b.gross;

type Reihe = { art: string; /** Abstand der Bäume in der Reihe in Metern */ gap: number; gross: number; grube: 0 | 1 | 2 };
/** Arten je Gegend, Reihenfolge wie STYLES in worldstyle.ts. "art gewicht, …", dann Größe gegenüber dem ausgewachsenen Baum. Kirschen heißen hier immer kirschgruen: Blüte gibt es nur, wo floraMix sie erlaubt */
const STADT: [arten: string, gross: number, grube: 0 | 1 | 2][] = [
  /* 0 Mitteleuropa */ ['linde 5, platane 3', .68, 1], /* 1 Mittelmeer */ ['platane 5, pinie 1', .66, 1], /* 2 Venedig */ ['platane 2, linde 1', .6, 1], /* 3 Kykladen */ ['olive 1', .8, 1], /* 4 Alpen */ ['linde 4, birke 1', .62, 1], /* 5 Nordwesteuropa */ ['platane 5, linde 3', .7, 1],
  /* 6 Norden */ ['linde 4, birke 2', .6, 1], /* 7 Japan */ ['ginkgo 5, platane 2, kirschgruen 2', .62, 1], /* 8 Nordamerika */ ['platane 4, linde 2, eiche 2, ginkgo 1', .62, 1], /* 9 Tropen */ ['kokospalme 3, tropenbaum 2', .62, 1], /* 10 Wüste */ ['dattelpalme 3, ficus 4', .85, 1], /* 11 Welt */ ['platane 3, linde 2', .62, 1],
  /* 12 Ostasien */ ['platane 5, ginkgo 3', .62, 1], /* 13 Lateinamerika */ ['ficus 2, platane 1, jacaranda 2, dattelpalme 1', .58, 1], /* 14 Japan, alte Viertel */ ['ginkgo 3, kirschgruen 3', .58, 1], /* 15 Paris */ ['platane 8, linde 1', .72, 2], /* 16 Osteuropa */ ['linde 5, pappel 1', .64, 1], /* 17 Südostasien */ ['tropenbaum 4, kokospalme 1', .55, 1],
  /* 18 Südasien */ ['ficus 3, tropenbaum 1', .55, 1], /* 19 Afrika */ ['tropenbaum 2, eukalyptus 1', .55, 1], /* 20 Anden */ ['polylepis 1, eukalyptus 1', .6, 1], /* 21 Himalaya */ ['pappel 1', .5, 1],
];
/** Gegenden, in denen Palmen oder andere Arten die Straßen prägen: Süd, Nord, West, Ost, Arten, Größe */
const KUESTE: [s: number, n: number, w: number, o: number, arten: string, gross: number][] = [
  /* Hanoi: unter Drachenapfelbäumen, Khaya und Würgefeigen sind die Straßen fast zu. Der dichte runde Ficus steht für sie */ [20.85, 21.2, 105.7, 105.95, 'ficus 4, tropenbaum 2', .74],
  [18.5, 22.6, -161, -154.5, 'kokospalme 3, tropenbaum 3', .66], [21.4, 25.4, 109.5, 122.2, 'ficus 3, tropenbaum 2', .6], [33.4, 34.4, -118.95, -117.7, 'dattelpalme 5, platane 1', .95], [32.5, 33.3, -117.4, -116.9, 'dattelpalme 3, platane 1', .9], [25, 27.2, -80.6, -79.9, 'kokospalme 4, tropenbaum 1', .68], [43.4, 43.85, 6.6, 7.6, 'dattelpalme 2, platane 3', .75], [-12.35, -11.8, -77.25, -76.8, 'dattelpalme 2, ficus 2', .62],
  [38.6, 38.85, -9.35, -9.05, 'platane 4, jacaranda 3, linde 1', .7], [-35, -34.3, -58.8, -58.1, 'tipa 3, jacaranda 3, platane 4', .7], [19.1, 19.7, -99.4, -98.9, 'jacaranda 3, ficus 2, platane 1', .66], [-26.4, -25.5, 27.8, 28.5, 'jacaranda 5, eukalyptus 1, platane 1', .7],
  [36, 44, -9.6, 4.4, 'platane 6, linde 1', .7], [-23.1, -22.7, -43.8, -43, 'tropenbaum 3, kokospalme 2', .6], [36.5, 38, -6.5, -5.5, 'platane 2, dattelpalme 1', .68], [-34.2, -33.6, 150.8, 151.4, 'platane 4, eukalyptus 1, jacaranda 1', .64], [-38.2, -37.5, 144.6, 145.4, 'platane 5, linde 1', .66], [-44, -10, 112, 154.5, 'eukalyptus 3, platane 2, ficus 1', .64],
];
/** Berühmte Alleen. breit: halbe Breite des Streifens um den Verlauf, in dem die Regel gilt. mitte: Reihen auf dem Mittelstreifen, seite: Reihen je Straßenseite (0 keine, die zweite Reihe steht 6,5 m hinter der ersten) */
type Allee = { name: string; /** für Autos gesperrt und in der Karte nur noch Dienstweg oder Fußgängerstraße: gilt trotzdem als Straße. Die Zahl ist der Abstand der Baumreihe von ihrer Mitte, denn die Karte zeichnet einen Dienstweg viel schmaler, als die Straße ist */ dienst?: number; /** Verlauf als Breite und Länge */ weg: [number, number][]; breit: number; mitte: number; seite: number } & Reihe;
export const ALLEEN: Allee[] = [
  { name: 'Unter den Linden', weg: [[52.51635, 13.3797], [52.51755, 13.3934]], breit: 45, mitte: 4, seite: 0, art: 'linde', gap: 9, gross: .66, grube: 1 },
  { name: 'Champs-Élysées', weg: [[48.8736, 2.2957], [48.8657, 2.3204]], breit: 60, mitte: 0, seite: 2, art: 'platane', gap: 9, gross: .68, grube: 2 },
  /* Rom: Schirmkiefern auf den Grünstreifen neben der Fahrbahn, nach Fotos 12 bis 16 m auseinander */ { name: 'Via dei Fori Imperiali', dienst: 12, /* beginnt erst 150 m hinter dem Kolosseum, sonst stehen die Kronen davor */ weg: [[41.8917, 12.48975], [41.8953, 12.4838]], breit: 22, mitte: 0, seite: 1, art: 'pinie', gap: 14, gross: 1.02, grube: 0 },
  { name: 'Via di San Gregorio', weg: [[41.8893, 12.4904], [41.8847, 12.4884]], breit: 40, mitte: 0, seite: 1, art: 'pinie', gap: 14, gross: 1, grube: 0 },
  { name: 'Via del Circo Massimo', weg: [[41.8885, 12.4822], [41.8841, 12.4879]], breit: 60, mitte: 0, seite: 1, art: 'pinie', gap: 15, gross: 1, grube: 0 },
  { name: 'La Rambla', weg: [[41.3860, 2.1699], [41.3815, 2.1730], [41.3762, 2.1775]], breit: 45, mitte: 2, seite: 0, art: 'platane', gap: 8, gross: .74, grube: 1 },
  { name: 'Passeig de Gràcia', weg: [[41.3882, 2.1691], [41.3969, 2.1583]], breit: 45, mitte: 1, seite: 1, art: 'platane', gap: 8, gross: .74, grube: 1 },
  { name: 'Paseo del Prado', weg: [[40.4192, -3.6933], [40.4150, -3.6945], [40.4086, -3.6927]], breit: 80, mitte: 4, seite: 1, art: 'platane', gap: 9, gross: .78, grube: 0 },
  { name: 'Omotesandō', weg: [[35.6651, 139.7126], [35.6703, 139.7027]], breit: 35, mitte: 0, seite: 1, art: 'linde', gap: 9, gross: .78, grube: 1 },
  { name: 'Ginkgo-Allee am Meiji-Garten', weg: [[35.6718, 139.7210], [35.6751, 139.7194]], breit: 30, mitte: 0, seite: 2, art: 'ginkgo', gap: 9, gross: 1.05, grube: 1 },
  { name: 'Midōsuji', weg: [[34.7008, 135.4998], [34.6658, 135.5013]], breit: 45, mitte: 1, seite: 1, art: 'ginkgo', gap: 9, gross: .8, grube: 1 },
  { name: 'Promenade des Anglais', weg: [[43.6953, 7.2690], [43.6945, 7.2560], [43.6908, 7.2440], [43.6850, 7.2345], [43.6750, 7.2235]], breit: 70, mitte: 1, seite: 1, art: 'dattelpalme', gap: 11, gross: .85, grube: 1 },
  { name: 'Ocean Avenue, Santa Monica', weg: [[34.0262, -118.5096], [34.0086, -118.4918]], breit: 35, mitte: 1, seite: 1, art: 'dattelpalme', gap: 12, gross: 1.3, grube: 0 },
  { name: 'Kurfürstendamm', weg: [[52.5043, 13.3344], [52.5003, 13.3130], [52.4968, 13.2905]], breit: 45, mitte: 2, seite: 1, art: 'platane', gap: 9, gross: .72, grube: 1 },
  { name: 'Wiener Ringstraße', weg: [[48.2022, 16.3720], [48.2031, 16.3680], [48.2047, 16.3628], [48.2078, 16.3590], [48.2110, 16.3602], [48.2140, 16.3625]], breit: 60, mitte: 1, seite: 2, art: 'linde', gap: 8, gross: .74, grube: 1 },
  { name: 'Andrássy út', weg: [[47.5008, 19.0555], [47.5143, 19.0768]], breit: 40, mitte: 1, seite: 2, art: 'linde', gap: 8, gross: .66, grube: 1 },
  { name: 'The Mall', weg: [[51.5063, -.1290], [51.5023, -.1396]], breit: 45, mitte: 0, seite: 2, art: 'platane', gap: 10, gross: .95, grube: 0 },
  { name: 'Paseo de la Reforma', weg: [[19.4243, -99.1755], [19.4353, -99.1487]], breit: 60, mitte: 2, seite: 2, art: 'jacaranda', gap: 10, gross: .95, grube: 0 },
  { name: 'Avenida 9 de Julio', weg: [[-34.5925, -58.3813], [-34.6205, -58.3812]], breit: 75, mitte: 2, seite: 1, art: 'jacaranda', gap: 11, gross: .95, grube: 0 },
];

/** Gegenden mit Grachten: Süd, Nord, West, Ost, Anteil der besetzten Plätze, Abstand in der Reihe, Größe. Dort steht an der Wasserseite der Straße eine Reihe dicht an der Kaimauer. Ulmen haben wir nicht, die Holländische Linde steht für sie */
const GRACHT: [s: number, n: number, w: number, o: number, voll: number, gap: number, gross: number][] = [[50.7, 53.6, 2.5, 7.2, .92, 9.5, .84], [55.6, 55.75, 12.5, 12.68, .45, 11, .7]];
/** Kleine oder spät gepflanzte Arten stehen an der Straße fast ausgewachsen: so groß gegenüber dem vollen Baum */
const ZIEL: Record<string, number> = { ficus: .85, jacaranda: .95, tipa: .85 };
const parse = (s: string) => s.split(',').map(p => p.trim().split(' ')).map(p => [p[0], +p[1]] as [string, number]);
/** Welche Bäume eine gewöhnliche breite Straße hier säumen. r: Zufall von 0 bis 1, für die ganze Straße gleich */
export function strassenart(style: number, lat: number, lon: number, r: number, hoch = 0): Reihe {
  const k = KUESTE.find(q => lat >= q[0] && lat <= q[1] && lon >= q[2] && lon <= q[3]), s = STADT[style] ?? STADT[11], alle = parse(k ? k[4] : s[0]), passt = alle.filter(e => darf(e[0], { lat, lon, high: hoch, arid: style === 10 })), l = passt.length ? passt : parse(style === 21 || hoch > 1400 && Math.abs(lat) > 28 ? 'pappel 1' : Math.abs(lat) < 45 ? 'eukalyptus 1' : 'linde 1'); let q = r * l.reduce((a, b) => a + b[1], 0); const art = (l.find(e => (q -= e[1]) <= 0) ?? l[0])[0], palme = art.endsWith('palme');
  return { art, gap: palme ? 11 : 8.5, gross: (k ? k[5] : s[1]) * (ZIEL[art] ? Math.min(1.6, ZIEL[art] / (k ? k[5] : s[1])) : 1), grube: s[2] };
}

const zufall = (n: number) => { let t = Math.imul(n ^ n >>> 15, 0x2c1b3c6d); t = Math.imul(t ^ t >>> 12, 0x297a2d39); return ((t ^ t >>> 15) >>> 0) / 4294967296; };
/** So weit bleibt eine Kreuzung frei, damit man um die Ecke sieht */
export const ECKE = 15;
const AUTO = /^(trunk|primary|secondary|tertiary|minor)$/;
type Stueck = { s: Strasse; ax: number; az: number; dx: number; dz: number; len: number };
/** Raster zum schnellen Finden von Wegstücken und Punkten */
class Raster<T> { m = new Map<number, T[]>(); c: number; constructor(c: number) { this.c = c; }
  k(a: number, b: number) { return (a + 32768) * 65536 + b + 32768; }
  legen(x0: number, z0: number, x1: number, z1: number, t: T) { const c = this.c; for (let a = Math.floor(Math.min(x0, x1) / c); a <= Math.floor(Math.max(x0, x1) / c); a++) for (let b = Math.floor(Math.min(z0, z1) / c); b <= Math.floor(Math.max(z0, z1) / c); b++) { const k = this.k(a, b), l = this.m.get(k); if (l) l.push(t); else this.m.set(k, [t]); } }
  *nahe(x: number, z: number, r: number): Generator<T> { const c = this.c; for (let a = Math.floor((x - r) / c); a <= Math.floor((x + r) / c); a++) for (let b = Math.floor((z - r) / c); b <= Math.floor((z + r) / c); b++) yield* this.m.get(this.k(a, b)) ?? []; } }

/** Kreuzungen: Punkte, an denen mindestens drei Fahrbahnen zusammenkommen, und Stellen, an denen sich zwei schneiden */
function kreuzungen(st: Stueck[], R: Raster<Stueck>): [number, number][] {
  const out: [number, number][] = [], arme = new Map<string, Set<string>>(), key = (x: number, z: number) => Math.round(x) + ',' + Math.round(z);
  for (const q of st) { const bx = q.ax + q.dx * q.len, bz = q.az + q.dz * q.len; for (const [x, z, s] of [[q.ax, q.az, 1], [bx, bz, -1]] as const) { const k = key(x, z), a = arme.get(k) ?? new Set(); a.add(Math.round(Math.atan2(q.dz * s, q.dx * s) * 8 / Math.PI) + ''); arme.set(k, a); } }
  for (const [k, a] of arme) if (a.size > 2) out.push(k.split(',').map(Number) as [number, number]);
  for (const q of st) for (const p of R.nahe(q.ax + q.dx * q.len / 2, q.az + q.dz * q.len / 2, q.len / 2 + 2)) { if (p === q || p.s === q.s) continue; const d = q.dx * p.dz - q.dz * p.dx; if (Math.abs(d) < .3) continue; const ex = p.ax - q.ax, ez = p.az - q.az, t = (ex * p.dz - ez * p.dx) / d, u = (ex * q.dz - ez * q.dx) / d;
    if (t > 2 && t < q.len - 2 && u > -2 && u < p.len + 2) out.push([q.ax + q.dx * t, q.az + q.dz * t]); } // auch ein Weg, der mitten in einen anderen mündet
  return out;
}

/** Alle Straßenbäume einer Kachel. Die Plätze hängen nur von Ort und Richtung der Straße ab, darum passen die Reihen benachbarter Kacheln zusammen */
export function alleen(I: AlleeIn): Strassenbaum[] {
  const st: Stueck[] = [], R = new Raster<Stueck>(40), gleis = new Raster<Stueck>(40), out: Strassenbaum[] = [], steht = new Raster<Strassenbaum>(12);
  const AL = ALLEEN.filter(a => Math.abs(a.weg[0][0] - I.lat) < .1 && Math.abs(a.weg[0][1] - I.lon) < .15).flatMap(a => a.weg.slice(1).map((e, i) => { const [ax, az] = I.ort(...a.weg[i]), [bx, bz] = I.ort(...e), l = Math.hypot(bx - ax, bz - az) || 1; return { a, ax, az, dx: (bx - ax) / l, dz: (bz - az) / l, l }; }));
  /** Berühmte Allee an dieser Stelle, wenn die Straße in ihrer Richtung läuft */
  const allee = (x: number, z: number, dx: number, dz: number) => AL.find(q => { const t = (x - q.ax) * q.dx + (z - q.az) * q.dz, d = Math.abs((z - q.az) * q.dx - (x - q.ax) * q.dz); return t > -10 && t < q.l + 10 && d < q.a.breit && Math.abs(q.dx * dx + q.dz * dz) > .8; })?.a;
  /** Gesperrte Prachtstraße: zählt nur auf dem Streifen ihrer Allee */ const dienst = (s: Strasse) => { if (!AL.some(q => q.a.dienst) || s.cls !== 'service' && s.sub !== 'pedestrian') return false; const n = s.pts.length, dx = s.pts[n - 2] - s.pts[0], dz = s.pts[n - 1] - s.pts[1], l = Math.hypot(dx, dz) || 1; return !!allee(s.pts[0] + dx / 2, s.pts[1] + dz / 2, dx / l, dz / l)?.dienst; };
  for (const s of I.strassen) { if (!s.schiene && !AUTO.test(s.cls) && !dienst(s)) continue; for (let i = 0; i + 3 < s.pts.length; i += 2) { const ax = s.pts[i], az = s.pts[i + 1], ex = s.pts[i + 2] - ax, ez = s.pts[i + 3] - az, len = Math.hypot(ex, ez); if (len < .5) continue; const q = { s, ax, az, dx: ex / len, dz: ez / len, len }; if (s.schiene) gleis.legen(ax, az, ax + ex, az + ez, q); else { st.push(q); R.legen(ax, az, ax + ex, az + ez, q); } } }
  if (!st.length && !I.sand) return out;
  const ecken = new Raster<[number, number]>(20); for (const e of kreuzungen(st, R)) ecken.legen(e[0], e[1], e[0], e[1], e);
  const abseits = (x: number, z: number, ax: number, az: number, dx: number, dz: number, len: number) => { const t = Math.min(len, Math.max(0, (x - ax) * dx + (z - az) * dz)); return Math.hypot(x - ax - dx * t, z - az - dz * t); };
  /** Setzt einen Baum, wenn der Platz taugt. Sagt, ob er steht oder hier absichtlich einer fehlt */
  const setze = (x: number, z: number, r: Reihe, mitte: boolean, ecke = ECKE, /** gesetzt: Baum an einer Gracht, er darf am Rand der Fahrbahn stehen */ rand?: number, /** alte Viertel in Südostasien: die Hauswand ist schon genau gemessen, der Stamm darf dicht am Bordstein stehen */ dicht = false): boolean => {
    if (!I.frei(x, z, rand) || !dicht && I.haus(x, z)) return false; for (const e of ecken.nahe(x, z, ecke)) if (Math.hypot(e[0] - x, e[1] - z) < ecke) return false; const w = I.weg(x, z, dicht ? .25 : .7); if (w > 2 && (rand === undefined || dicht) || !dicht && I.weg(x, z, 3.5) === 4) return false;
    for (const g of gleis.nahe(x, z, 3)) if (abseits(x, z, g.ax, g.az, g.dx, g.dz, g.len) < 2.6) return false; for (const b of steht.nahe(x, z, 5.5)) if (Math.hypot(b.x - x, b.z - z) < 5.5) return false;
    const h = zufall(Math.round(x * 3) * 7919 + Math.round(z * 3)); if (h < .05) return true; // hier und da fehlt einer
    const b: Strassenbaum = { art: bluete(ART[r.art], I.lat), x, z, gross: r.gross * (.9 + .2 * h), grube: /* an der Gracht reicht das Pflaster bis an die Mauer */ w === 0 && rand === undefined ? 0 : mitte && r.grube === 0 ? 0 : (r.grube || 1) as 1 | 2 }; out.push(b); steht.legen(x, z, x, z, b); return true;
  };
  // Grachten: eine Reihe an der Wasserseite, 1 bis 1,3 m vor der Kaimauer, nicht vor den Aufgängen der Brücken
  const gr = I.wasser && GRACHT.find(g => I.lat >= g[0] && I.lat <= g[1] && I.lon >= g[2] && I.lon <= g[3]); if (gr) {
    const nass = I.wasser!, steg = st.filter(q => q.s.bruecke), zu: Stueck[] = [...st]; for (const s of I.strassen) if (s.sub === 'pedestrian' && !AUTO.test(s.cls)) for (let i = 0; i + 3 < s.pts.length; i += 2) { const ax = s.pts[i], az = s.pts[i + 1], ex = s.pts[i + 2] - ax, ez = s.pts[i + 3] - az, len = Math.hypot(ex, ez); if (len >= .5) (s.bruecke ? steg : zu).push({ s, ax, az, dx: ex / len, dz: ez / len, len }); }
    for (const q of zu) { if (q.s.bruecke || I.stadt(q.ax + q.dx * q.len / 2, q.az + q.dz * q.len / 2) < .2) continue; const vor = q.dx > 0 || q.dx === 0 && q.dz > 0 ? 1 : -1, t0 = (q.ax * q.dx + q.az * q.dz) * vor;
      for (const side of [-1, 1]) for (let t = ((-t0 * vor) % gr[5] + gr[5]) % gr[5]; t < q.len; t += gr[5]) { const mx = q.ax + q.dx * t, mz = q.az + q.dz * t, da = (d: number) => nass(mx - q.dz * side * d, mz + q.dx * side * d); let w = q.s.halb; while (w < q.s.halb + 12 && !da(w)) w += .25; if (w >= q.s.halb + 12 || w < q.s.halb + 1.6 || !da(w + 2.5)) continue;
        let breit = w + 5; while (breit < w + 90 && da(breit)) breit += 5; /* breiter ist es ein Hafen oder ein Strom, keine Gracht */ if (breit >= w + 90) continue;
        // Die gebaute Fahrbahn reicht oft fast bis an die Mauer. Wo dahinter keine 1,5 m Gehweg bleiben, steht der Baum wie in Amsterdam im Streifen der parkenden Autos: Baumscheibe innen am Bordstein, 3,5 m und mehr neben der Mitte
        let f = 0; for (let d = w; d > 2; d -= .1) if (I.weg(mx - q.dz * side * d, mz + q.dx * side * d, 0) > 2) { f = d; break; } const streif = w - f, plaetze = streif >= 1.5 ? [w - Math.min(1.25, streif / 2)] : f >= 4.25 ? [f - .75, f - .1] : [];
        for (const d of plaetze) { const x = mx - q.dz * side * d, z = mz + q.dx * side * d; if (!I.frei(x, z, .9)) continue; /* nicht auf der Fahrbahn einer anderen Straße, die hier quert oder daneben läuft */ let fremd = streif >= 1.5 && I.weg(x, z, .6) > 2; for (const p of R.nahe(x, z, 8)) { const e = abseits(x, z, p.ax, p.az, p.dx, p.dz, p.len); if (e < p.s.halb + .6 && (streif >= 1.5 || e < d - .5)) fremd = true; } if (fremd) continue; if (zufall(Math.round(x * 2) * 5171 + Math.round(z * 2)) < gr[4] && !steg.some(b => abseits(x, z, b.ax, b.az, b.dx, b.dz, b.len) < b.s.halb + 5)) setze(x, z, { art: 'linde', gap: gr[5], gross: gr[6], grube: 1 }, false, 8, .9); break; } } }
  }
  // Strände der Tropen: eine lockere Reihe Palmen im Sand, dicht hinter dem Rand der Promenade oder Straße. An trockenen Küsten sind es Dattelpalmen
  if (I.sand && Math.abs(I.lat) < 26 && (I.hoch ?? 0) < 60) {
    const trocken = I.style === 10 || I.lon < -69 && I.lon > -82 && I.lat < -4, art = trocken ? 'dattelpalme' : 'kokospalme', sand = I.sand;
    for (const s of I.strassen) { if (s.schiene || s.bruecke || !AUTO.test(s.cls) && s.cls !== 'path') continue; for (let i = 0; i + 3 < s.pts.length; i += 2) { const ax = s.pts[i], az = s.pts[i + 1], ex = s.pts[i + 2] - ax, ez = s.pts[i + 3] - az, len = Math.hypot(ex, ez); if (len < 3) continue; const dx = ex / len, dz = ez / len, vor = dx > 0 || dx === 0 && dz > 0 ? 1 : -1, t0 = (ax * dx + az * dz) * vor;
      for (const side of [-1, 1]) for (let t = ((-t0 * vor) % 12 + 12) % 12; t < len; t += 12) { const h = zufall(Math.round((t0 + t * vor) / 12) * 3571 + Math.round((az * dx - ax * dz) * vor / 40)), v = (h * 97 % 1 - .5) * 5, mx = ax + dx * (t + v), mz = az + dz * (t + v), da = (d: number) => sand(mx - dz * side * d, mz + dx * side * d); if (h > .8) continue; let w = s.halb; while (w < s.halb + 14 && !da(w)) w += .5; if (w >= s.halb + 14 || !da(w + 4) || !da(w + 9)) continue;
        const d = w + 1.3 + (h * 31 % 1) * 2.2, x = mx - dz * side * d, z = mz + dx * side * d; let eng = false; for (const b of steht.nahe(x, z, 9)) if (Math.hypot(b.x - x, b.z - z) < 9) eng = true; if (!eng) setze(x, z, { art, gap: 12, gross: trocken ? .8 : .74, grube: 0 }, false, 6); } } }
  }
  // Laden: in der Altstadt von Hanoi (offene Läden, LADENVIERTEL) stehen alte hohe Straßenbäume mit kahlem Stamm weiter auseinander, die Krone über den Ladenschildern
  const LV = LADENVIERTEL.hanoi.filter(b => I.lat > b[0] - .02 && I.lat < b[1] + .02 && I.lon > b[2] - .02 && I.lon < b[3] + .02).map(b => [...I.ort(b[0], b[2]), ...I.ort(b[1], b[3])]), altstadt = (x: number, z: number) => LV.some(([xa, za, xb, zb]) => x >= Math.min(xa, xb) && x <= Math.max(xa, xb) && z >= Math.min(za, zb) && z <= Math.max(za, zb));
  for (const q of st) {
    const mx = q.ax + q.dx * q.len / 2, mz = q.az + q.dz * q.len / 2, ber = allee(mx, mz, q.dx, q.dz); if (q.s.bruecke || /^(living_street|pedestrian)$/.test(q.s.sub) && !ber?.dienst) continue;
    if (ber?.dienst) { /* die zweite Fahrbahn daneben bleibt frei */ const vor = q.dx > 0 || q.dx === 0 && q.dz > 0 ? 1 : -1, t0 = (q.ax * q.dx + q.az * q.dz) * vor, g = ber.gap, o = ber.dienst; for (const side of [-1, 1]) for (let t = (((-t0) * vor) % g + g) % g; t < q.len; t += g) { const x = q.ax + q.dx * t - q.dz * o * side, z = q.az + q.dz * t + q.dx * o * side; let frei = true; for (const p of R.nahe(x, z, o)) if (abseits(x, z, p.ax, p.az, p.dx, p.dz, p.len) < o - 3) { frei = false; break; } if (frei) setze(x, z, ber, false, 8); } continue; }
    const stadt = I.stadt(mx, mz); if (!ber && (stadt < .3 || I.gasse?.(mx, mz))) continue;
    // Eine Straße ist eine Gerade: Richtung und Abstand vom Ursprung sagen, welche. Damit ist ihre Art in jeder Kachel dieselbe
    const vor = q.dx > 0 || q.dx === 0 && q.dz > 0 ? 1 : -1, wi = Math.round(Math.atan2(q.dz * vor, q.dx * vor) * 6), ab = Math.round((q.az * q.dx - q.ax * q.dz) * vor / 60), los = zufall(wi * 977 + ab * 131 + I.style), /* Laden: */ hohe = !ber && altstadt(mx, mz), r: Reihe = ber ?? (hohe ? { art: 'tropenbaum', gap: 20, gross: .78, grube: 1 } : strassenart(I.style, I.lat, I.lon, zufall(wi * 311 + ab * 71 + 5), I.hoch)), breit = q.s.cls === 'primary' || q.s.cls === 'secondary' || q.s.cls === 'trunk' && stadt > .5;
    /* Alte Viertel in Südostasien: schmale Gehwege, trotzdem steht dicht am Bordstein immer wieder ein großer Baum. Hanoi ist dafür berühmt */ const enge = I.style === 17 && stadt > .4 && !ber, hanoi = enge && I.lat > 20.85 && I.lat < 21.2 && I.lon < 106;
    const soll = breit ? .9 : q.s.cls === 'tertiary' ? hanoi ? .9 : .55 : enge && q.s.halb >= 2.2 ? hanoi ? .8 : .35 : q.s.halb >= 2.7 && q.s.geh >= 2 ? .16 : 0;
    // Mittelstreifen: gegenüber läuft eine Einbahn in Gegenrichtung. Nur von einer der beiden aus rechnen
    let strei = 0, seit = 0; if (q.s.ein && (ber || q.s.cls !== 'minor')) for (const p of R.nahe(mx, mz, 45)) { if (p.s === q.s || !p.s.ein || p.dx * q.dx + p.dz * q.dz > -.95) continue; const t = (mx - p.ax) * p.dx + (mz - p.az) * p.dz; if (t < 0 || t > p.len) continue; const d = (p.az + p.dz * t - mz) * q.dx - (p.ax + p.dx * t - mx) * q.dz, w = Math.abs(d) - p.s.halb - q.s.halb; if (w > 2.5 && (!strei || w < strei)) { strei = w; seit = Math.sign(d); } }
    const t0 = (q.ax * q.dx + q.az * q.dz) * vor, schritt = (/** Abstand von der Mitte; mehrere: der erste Platz, der taugt */ off: number | number[], side: number, r2: Reihe, mitte: boolean, versatz = 0) => { const g = r2.gap; for (let t = (((versatz - t0) * vor) % g + g) % g; t < q.len; t += g) for (const o of Array.isArray(off) ? off : [off]) if (setze(q.ax + q.dx * t - q.dz * o * side, q.az + q.dz * t + q.dx * o * side, r2, mitte, enge ? 8 : ECKE)) break; };
    if (strei >= 4 && seit && vor > 0 && (ber ? ber.mitte > 0 : los < soll)) { const rand = ber && strei > 18 ? 3.7 : 2.1, n = ber ? Math.max(1, Math.min(ber.mitte, Math.floor((strei - 2 * rand) / 3.6) + 1)) : strei < 8 ? 1 : strei < 17 ? 2 : strei < 26 ? 3 : 4, a = strei - 2 * rand; for (let i = 0; i < n; i++) schritt(q.s.halb + rand + (n === 1 ? a / 2 : a * (n === 4 ? [0, .27, .73, 1][i] : i / (n - 1))), seit, r, true, i % 2 * r.gap / 2); }
    for (const side of [-1, 1]) { /* Quais der Seine: an der Wasserseite steht immer eine Reihe Platanen. Liegt dort zuerst ein Radweg, rückt sie dahinter */ const kai = I.style === 15 && !!I.wasser && [8, 14, 20, 27, 34, 42].some(d => I.wasser!(mx - q.dz * side * (q.s.halb + d), mz + q.dx * side * (q.s.halb + d)));
      if (strei && side === seit || (ber ? !ber.seite : !kai && los >= soll)) continue; const off = q.s.halb + (enge ? .95 : 1.25);
      // Vor Häusern muss der Gehweg breit genug sein: 4 m hinter dem Bordstein darf noch keine Wand stehen
      if (enge && I.front) { const nx = -q.dz * side, nz = q.dx * side; /* Laden: */ const G = hohe ? 20 : 13; for (let t = ((((side > 0 ? G / 2 : 0) - t0) * vor) % G + G) % G; t < q.len; t += G) { const x = q.ax + q.dx * t, z = q.az + q.dz * t, w = I.front(x, z, nx, nz, 14); /* so nah an der Hauswand wie nötig, aber nicht weiter als 2,6 m hinter dem Bordstein */ for (let d = Math.min(w - .8, q.s.halb + 2.6); d >= q.s.halb + .3; d -= .4) if (setze(x + nx * d, z + nz * d, r, false, 8, .6, true)) break; } continue; }
      const platz = (d: number) => !I.haus(mx - q.dz * side * (q.s.halb + d), mz + q.dx * side * (q.s.halb + d)); if (enge ? !platz(2) || !platz(1.4) : !platz(4) || !platz(3)) continue;
      schritt(kai ? [off, off + 1.6, off + 3.2, off + 4.8, off + 6.4, off + 8] : off, side, enge && !breit ? { ...r, gap: 13 } : r, false, side > 0 ? r.gap / 2 : 0); if (ber && ber.seite > 1 && platz(10.5)) schritt(off + 6.5, side, r, false, side > 0 ? 0 : r.gap / 2); }
  }
  return out;
}

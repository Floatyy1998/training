// Tageszeit der 3D-Welt, Teil 1: reine Rechnung ohne Grafik (Prüfung: tests/welt/worldnacht.test.ts). Das Zeichnen steht in worldnachtlicht.ts.
// Es gibt keine einzige echte Lampe in der Szene. Alle Lampen der Umgebung werden von oben in ein kleines Bild gemalt (Lichtkarte), und jedes beleuchtete Material schlägt dort einmal nach.
// Das kostet je Bildpunkt eine Abfrage, egal ob drei oder dreihundert Laternen in der Nähe stehen, und trifft Straße, Wände, Autos, Bäume und Menschen gleichermaßen

export type Zeit = 'tag' | 'abend' | 'daemmerung' | 'nacht';
export const ZEITEN: readonly { id: Zeit; name: string }[] = [{ id: 'tag', name: 'Tag' }, { id: 'abend', name: 'Abend' }, { id: 'daemmerung', name: 'Dämmerung' }, { id: 'nacht', name: 'Nacht' }];
const KEY = 'welt.zeit';
export const istZeit = (v: unknown): v is Zeit => ZEITEN.some(z => z.id === v);
/** 'auto' folgt der wirklichen Uhrzeit am Startort der Strecke */
export type Zeitwahl = Zeit | 'auto';
export function zeitWahl(): Zeitwahl { try { const v = localStorage.getItem(KEY); return v === 'auto' || istZeit(v) ? v : 'tag'; } catch { return 'tag'; } }
export function setZeitWahl(z: Zeitwahl) { try { if (z === 'tag') localStorage.removeItem(KEY); else localStorage.setItem(KEY, z); } catch { /* privates Fenster */ } }

/** Höhe der Sonne über dem Horizont in Grad, ohne Lichtbrechung (Näherung des US Naval Observatory, auf wenige Hundertstel Grad) */
export function sonnenhoehe(lat: number, lon: number, wann: Date): number {
  const r = Math.PI / 180, n = wann.getTime() / 86400000 + 2440587.5 - 2451545, g = (357.528 + .9856003 * n) * r, l = (280.46 + .9856474 * n + 1.915 * Math.sin(g) + .02 * Math.sin(2 * g)) * r, e = (23.439 - 4e-7 * n) * r;
  const ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)), dek = Math.asin(Math.sin(e) * Math.sin(l)), stunde = (280.46061837 + 360.98564736629 * n + lon) * r - ra;
  return Math.asin(Math.sin(lat * r) * Math.sin(dek) + Math.cos(lat * r) * Math.cos(dek) * Math.cos(stunde)) / r;
}
/** Tag über 6° (darunter ist das Licht schon golden und die ersten Lampen brennen), Abend bis 0°, Dämmerung bis -6° (bürgerliche Dämmerung), darunter Nacht. Morgens gilt dasselbe */
export const zeitZuHoehe = (hoehe: number): Zeit => hoehe > 6 ? 'tag' : hoehe > 0 ? 'abend' : hoehe > -6 ? 'daemmerung' : 'nacht';
export const zeitAmOrt = (lat: number, lon: number, wann: Date): Zeit => zeitZuHoehe(sonnenhoehe(lat, lon, wann));
/** Name für die Anzeige bei "Automatisch": Steigt die Sonne, heißt der Abend Morgen und die Dämmerung Morgendämmerung */
export const zeitnameAmOrt = (lat: number, lon: number, wann: Date): string => { const z = zeitAmOrt(lat, lon, wann), steigt = sonnenhoehe(lat, lon, new Date(wann.getTime() + 6e5)) > sonnenhoehe(lat, lon, wann); return steigt && z === 'abend' ? 'Morgen' : steigt && z === 'daemmerung' ? 'Morgendämmerung' : ZEITEN.find(q => q.id === z)!.name; };

/** nacht: wie dunkel es ist, 0 bis 1. lampen: Stärke der Lampen am Boden. koepfe: Helligkeit der Lampenköpfe. fenster: Anteil der Fenster, in denen Licht brennt, als Faktor auf die Gegend. scheiben: Helligkeit dieser Fenster. flut: Anstrahlung der Wahrzeichen. belichtung: Faktor auf die Kamera. bloom, bloomAt: Leuchten in der Nachbearbeitung (null: wie am Tag). hell: Faktor auf das Himmelslicht (null: wie am Tag nach Wetter) */
export type Zeitwerte = { nacht: number; lampen: number; koepfe: number; fenster: number; scheiben: number; flut: number; belichtung: number; bloom: number | null; bloomAt: number | null; hell: number | null };
const WERTE: Record<Zeit, Zeitwerte> = {
  tag: { nacht: 0, lampen: 0, koepfe: 0, fenster: 0, scheiben: 0, flut: 0, belichtung: 1, bloom: null, bloomAt: null, hell: null },
  abend: { nacht: .3, lampen: .5, koepfe: .55, fenster: .45, scheiben: .6, flut: .25, belichtung: 1.12, bloom: 1.2, bloomAt: 1.1, hell: 1.25 },
  daemmerung: { nacht: .75, lampen: .9, koepfe: .85, fenster: 1, scheiben: .8, flut: .8, belichtung: 1.25, bloom: 1.8, bloomAt: .8, hell: 1.2 },
  nacht: { nacht: 1, lampen: 1, koepfe: 1, fenster: .82, scheiben: .85, flut: 1, belichtung: 1.3, bloom: 2, bloomAt: .7, hell: 1.2 },
};
export const zeitwerte = (z: Zeit): Zeitwerte => WERTE[z];

/** Wie es in den Häusern eines Bausatzes leuchtet: x Anteil heller Wohnungsfenster, y Büro (ganze Geschosse, kühler), z Kühle der Farbe (0 Glühlampe, 1 Leuchtstoffröhre), w Leuchtschilder */
export function fensterart(kit: string): [number, number, number, number] {
  if (/^hochhaus/.test(kit)) return [.34, 1, .55, .5];
  if (/^gewerbe/.test(kit)) return [.2, .7, .7, .5];
  if (/^japan_city/.test(kit)) return [.42, .5, .6, 1];
  if (/^machiya|kyoto|gion/.test(kit)) return [.5, 0, .05, .25];
  if (/^japan/.test(kit)) return [.42, .08, .4, .9];
  if (/^ostasien/.test(kit)) return [.46, .1, .35, .9];
  if (/^(suedostasien|suedasien)/.test(kit)) return [.44, .05, .5, .55];
  if (/^nordamerika/.test(kit)) return [.42, .25, .2, .45];
  if (/^(wueste|himalaya|afrika_land|anden)/.test(kit)) return [.26, 0, .25, .12];
  if (/^(alpen|fachwerk|norden)/.test(kit)) return [.4, 0, .04, .1];
  if (/^venedig/.test(kit)) return [.36, 0, .08, .12];
  return [.42, .06, .12, .2];
}

/** Eine Lampe in einer Liste: x, y, z (Lampenkopf), Farbe r g b, Halbmesser des Kopfs (0: kein sichtbarer Kopf), Licht am Boden (0: keins), Reichweite am Boden in Metern, Höhe über dem Boden */
export const LAMPE = 10;
type Bauart = { /** Lage des Kopfs im Stück: quer, hoch, vor */ ort: [number, number, number]; farbe: [number, number, number]; kopf: number; licht: number; weit: number };
const WARM: [number, number, number] = [1, .62, .3], NATRIUM: [number, number, number] = [1, .5, .16], LED: [number, number, number] = [1, .86, .68], KALT: [number, number, number] = [.82, .93, 1], ROT: [number, number, number] = [1, .2, .06], PAPIER: [number, number, number] = [1, .56, .22];
const BAUART: Record<string, Bauart> = {
  laterne_alt: { ort: [0, 3.95, 0], farbe: WARM, kopf: .17, licht: 1.9, weit: 11 }, laterne_krone: { ort: [0, 3.8, 0], farbe: WARM, kopf: .2, licht: 1.9, weit: 11 }, laterne_mast: { ort: [0, 7.5, 1.5], farbe: LED, kopf: .16, licht: 2.1, weit: 18 }, laterne_holz: { ort: [0, 2.05, 0], farbe: PAPIER, kopf: .15, licht: 1.5, weit: 6.5 },
  haengelampe: { ort: [0, -.4, 0], farbe: LED, kopf: .2, licht: 2, weit: 14 }, lampions: { ort: [0, -.28, 0], farbe: ROT, kopf: .2, licht: .5, weit: 5 }, automat: { ort: [0, 1.25, .42], farbe: KALT, kopf: 0, licht: 1.6, weit: 3.2 }, haltestelle: { ort: [0, 2.2, 0], farbe: KALT, kopf: 0, licht: 1.3, weit: 4 }, stand: { ort: [0, 2.1, .3], farbe: WARM, kopf: .07, licht: 1.4, weit: 4 },
};
/** In Ost- und Südostasien hängen die Straßenlampen an den Strommasten */ const MASTLAMPE: Bauart = { ort: [0, 5.1, .7], farbe: LED, kopf: .13, licht: 1.8, weit: 13 };
/** Halbe Länge, halbe Spur der Scheinwerfer, ihre Höhe, Höhe und halbe Spur der Rücklichter (Maße aus scripts/blender/moebel_autos.py) */ const AUTO: Record<string, [number, number, number, number, number]> = { auto_klein: [1.96, .66, .62, .84, 0.72], auto_kombi: [2.24, .64, .74, .86, 0.76], auto_stufe: [2.26, .6, .7, .86, 0.74], auto_hoch: [2.26, .72, .87, 1.02, 0.78], transporter: [2.56, .78, .79, 1.0, 0.83], kei: [1.66, .59, .78, .84, 0.6] };
/** Jedes siebte Auto am Straßenrand hält nur kurz: Da brennen Abblendlicht und Rücklichter. Vorn ist +z */
export function autolampen(stueck: string, x: number, y: number, z: number, yaw: number): number[] { const a = AUTO[stueck]; if (!a || wuerfel(x, y, z) > .15) return []; const c = Math.cos(yaw), s = Math.sin(yaw), eine = (q: number, h: number, v: number, f: readonly number[], kopf: number, licht: number, weit: number) => [x + q * c + v * s, y + h, z - q * s + v * c, f[0], f[1], f[2], kopf, licht, weit, .8]; return [-1, 1].flatMap(q => [...eine(q * a[1], a[2], a[0] + .03, LED, .055, 0, 0), ...eine(q * a[4], a[3], -a[0] - .03, [1, .04, .015], .045, 0, 0)]).concat(eine(0, a[2], a[0] + 3.2, LED, 0, 1.5, 6.5), eine(0, a[2], -a[0] - .7, [1, .06, .02], 0, .5, 2.4)); }
export const leuchtet = (stueck: string) => stueck in BAUART || stueck === 'mast_beton' || stueck in AUTO;
/** Lampen eines Straßenmöbels an x, y, z, vorn = (sin yaw, cos yaw). stil: Nummer aus worldstyle.ts. In armen und heißen Gegenden hängen noch gelbe Natriumlampen */
export function moebellampe(stueck: string, x: number, y: number, z: number, yaw: number, stil: number): number[] {
  if (stueck in AUTO) return autolampen(stueck, x, y, z, yaw); const b = stueck === 'mast_beton' && [7, 12, 14, 17, 18].includes(stil) ? MASTLAMPE : BAUART[stueck]; if (!b) return []; const c = Math.cos(yaw), s = Math.sin(yaw), f = stueck === 'laterne_mast' && [9, 10, 13, 17, 18, 19, 20, 21].includes(stil) ? NATRIUM : stueck === 'laterne_mast' && [7, 12, 14].includes(stil) ? KALT : b.farbe;
  const eine = (q: number, l: number) => { const [ox, oy, oz] = b.ort; return [x + (ox + q) * c + oz * s, y + oy, z - (ox + q) * s + oz * c, f[0], f[1], f[2], b.kopf, l, b.weit, stueck === 'haengelampe' ? 5.5 : stueck === 'lampions' ? 2.4 : oy]; };
  return stueck === 'lampions' ? [-.95, -.32, .32, .95].flatMap(q => eine(q, b.licht)) : eine(0, b.licht);
}

/** Lampen auf Brücken und Kaimauern: je Form die Mitten der Gläser (quer, hoch, längs) und ihr Halbmesser */
const BRUECKE: Record<string, [number, [number, number, number][]]> = { lampe_schinkel: [.17, [[0, 4.65, 0], [.51, 4.02, .51], [-.51, 4.02, .51], [.51, 4.02, -.51], [-.51, 4.02, -.51]]], lampe_doppel: [.17, [[-.52, 3.25, 0], [.52, 3.25, 0]]], lampe_gas: [.18, [[0, 2.5, 0]]] };
/** lage: je Lampe sieben Zahlen wie in worldbridgebau.ts (x, y, z, Drehung, …) */
export function brueckenlampen(form: string, lage: ArrayLike<number>): number[] { const B = BRUECKE[form] ?? BRUECKE.lampe_gas, aus: number[] = []; for (let i = 0; i + 7 <= lage.length; i += 7) { const c = Math.cos(lage[i + 3]), s = Math.sin(lage[i + 3]); B[1].forEach(([a, h, b], k) => aus.push(lage[i] + a * c + b * s, lage[i + 1] + h, lage[i + 2] - a * s + b * c, WARM[0], WARM[1] + .04, WARM[2] + .06, B[0], k ? 0 : 2, 12, h + 1)); } return aus; }

/** Lampen, Laternen und Leuchtschilder an Häusern (Teile der Bausätze): was sie sind, nach dem Namen des Teils. art: 1 selbst leuchtende Tafel, 2 Lampe */
export function hausteil(name: string, kit: string): { art: 0 | 1 | 2; farbe: [number, number, number]; kopf: number; licht: number; weit: number } | null {
  if (/lampion|chochin|(^|_)laterne/.test(name) && !/dach_|turm/.test(name)) { const rot = /^(ostasien|japan)/.test(kit) && !/machiya|kyoto/.test(kit) || /rot/.test(name); return { art: 2, farbe: rot ? ROT : WARM, kopf: .14, licht: rot ? .8 : 1.1, weit: 5.5 }; }
  if (/(^|_)lampe/.test(name)) return { art: 2, farbe: WARM, kopf: .1, licht: 1.1, weit: 6 };
  if (/schild|ausleger|etage|anbau_hoch|automat|dach_tafel|reklame|neon|leucht/.test(name) && !/schild_nr|fahne/.test(name) && /^(japan|ostasien|hochhaus|gewerbe|nordamerika|suedostasien)/.test(kit)) return { art: 1, farbe: [1, .9, .8], kopf: 0, licht: /tafel/.test(name) ? 0 : .7, weit: 5 };
  return null;
}
/** Hängt die Lampen eines Hausteils an aus. kasten: Umriss des Teils, lage: je Stück 16 Zahlen (Matrix) */
export function hauslampen(H: NonNullable<ReturnType<typeof hausteil>>, kasten: readonly number[], lage: ArrayLike<number>, aus: number[]) {
  if (!H.licht && !H.kopf) return; const [x0, y0, z0, x1, y1, z1] = kasten, mx = (x0 + x1) / 2, my = y0 + (y1 - y0) * .47, mz = H.art === 2 ? z1 - Math.min(.14, (z1 - z0) / 2) : z1 + .1;
  for (let i = 0; i + 16 <= lage.length; i += 16) { const p = (k: number) => lage[i + k] * mx + lage[i + 4 + k] * my + lage[i + 8 + k] * mz + lage[i + 12 + k]; aus.push(p(0), p(1), p(2), ...H.farbe, H.kopf, wuerfel(lage[i + 12], lage[i + 13], lage[i + 14]) < .8 ? H.licht : 0, H.weit, 2.6); }
}
/** Licht aus Läden und Hauseingängen auf dem Gehweg. tueren: je acht Zahlen wie in worldkitbau.ts (x, z, Schwelle, halbe Breite, Schauseite, Laden, Richtung). Nicht jeder Laden hat noch offen, nicht jeder Eingang hat eine Lampe */
export function tuerlampen(tueren: ArrayLike<number>, neon: number): number[] {
  const l: number[] = []; for (let i = 0; i + 7 < tueren.length; i += 8) { const x = tueren[i], z = tueren[i + 1], y = tueren[i + 2], halb = tueren[i + 3], laden = tueren[i + 5] > 0, u = wuerfel(x, y, z); if (!tueren[i + 4] || u > (laden ? .72 : .3)) continue;
    const v = u * 7.31 % 1, kalt = laden && v < neon * .5, f = kalt ? KALT : WARM; l.push(x, y + (laden ? 2.5 : 2.2), z, f[0], f[1], f[2], 0, laden ? 1.1 + v * .9 : .7, laden ? 3.6 + Math.min(2, halb) : 2.8, 2.4); }
  return l;
}
/** Straßenbeleuchtung entlang der Strecke, wo im Ort keine Laterne aus der Karte steht: nur der Lichtfleck, kein Kopf. orte: je vier Zahlen x, y, z, wie städtisch (0 bis 1) */
export function wegelampen(orte: ArrayLike<number>, x: number, z: number, weit: number, echte: number[][]): number[] {
  // Ein Platz ohne Häuser mitten in der Stadt hat trotzdem Laternen: Es zählt die dichteste Bebauung im Umkreis von 90 m
  const l: number[] = [], stadt = (i: number) => { let m = orte[i + 3]; for (const r of [-4, 4]) for (let j = i + r; j >= 0 && j + 3 < orte.length && Math.hypot(orte[j] - orte[i], orte[j + 2] - orte[i + 2]) < 90; j += r) m = Math.max(m, orte[j + 3]); return m; }; for (let i = 0; i + 3 < orte.length; i += 4) { const a = orte[i], b = orte[i + 2], s = Math.hypot(a - x, b - z) > weit ? 0 : stadt(i); if (s < .25 || echte.some(q => Math.hypot(q[0] - a, q[2] - b) < 13)) continue; l.push(a, orte[i + 1] + 4.8, b, WARM[0], WARM[1] + .08, WARM[2] + .12, 0, .55 + .75 * Math.min(1, s), 13, 4.8); } return l;
}
/** Zufallszahl 0 bis 1 aus einem Ort, immer dieselbe */
export const wuerfel = (x: number, y: number, z: number) => { const s = Math.sin(Math.round(x * 2) * 12.9898 + Math.round(y) * 37.719 + Math.round(z * 2) * 78.233) * 43758.5453; return s - Math.floor(s); };

/** Lichtkarte: so viel Licht bedeutet ein volles Feld */
export const KARTE_MAX = 6;
/** Höhe des Lampenkopfs steht im vierten Kanal: so viele Meter umfasst er rund um die Bezugshöhe */
export const KARTE_HOCH = 128;
/** NY2: Viele Lampen auf einem Fleck: Bis KNIE zählt jede voll, darüber nähert sich die Summe weich DECKE, der Farbton bleibt. Ohne das summierten sich am Times Square hundert Leuchttafeln zu weißem Boden */
const KNIE = 2.1, DECKE = 2.6;
/** Malt Lampen in ein quadratisches Bild von oben (n x n Felder, 4 Bytes: Wurzel aus dem Licht in rgb, Höhe des nächsten Lampenkopfs in a). x0, z0: Ecke in Metern, feld: Meter je Feld, hoch: Bezugshöhe.
 *  Licht am Boden unter einer Lampe in der Höhe h fällt mit (1 + d²/h²)^-1,5 ab und endet weich bei der Reichweite */
export function lampenkarte(listen: Iterable<ArrayLike<number>>, n: number, x0: number, z0: number, feld: number, hoch: number, aus = new Uint8Array(n * n * 4), arbeit = new Float32Array(n * n * 4)): Uint8Array {
  arbeit.fill(0); const nah = new Float32Array(n * n).fill(1e9);
  for (const L of listen) for (let i = 0; i + LAMPE <= L.length; i += LAMPE) {
    const staerke = L[i + 7], weit = L[i + 8]; if (staerke <= 0) continue; const u = (L[i] - x0) / feld - .5, v = (L[i + 2] - z0) / feld - .5, r = weit / feld, y = L[i + 1], h2 = Math.max(1.4, L[i + 9]) ** 2, a0 = Math.max(0, Math.ceil(u - r)), a1 = Math.min(n - 1, Math.floor(u + r)), b0 = Math.max(0, Math.ceil(v - r)), b1 = Math.min(n - 1, Math.floor(v + r));
    for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) { const d2 = ((a - u) ** 2 + (b - v) ** 2) * feld * feld, q = 1 - d2 / (weit * weit); if (q <= 0) continue; const e = staerke * q * q / Math.pow(1 + d2 / h2, 1.5), k = b * n + a, o = k * 4; arbeit[o] += e * L[i + 3]; arbeit[o + 1] += e * L[i + 4]; arbeit[o + 2] += e * L[i + 5]; const w = d2 / (staerke + .2); if (w < nah[k]) { nah[k] = w; arbeit[o + 3] = y; } }
  }
  /* NY2: */ for (let o = 0; o < arbeit.length; o += 4) { const m = Math.max(arbeit[o], arbeit[o + 1], arbeit[o + 2]); if (m > KNIE) { const f = (KNIE + (DECKE - KNIE) * (1 - Math.exp((KNIE - m) / (DECKE - KNIE)))) / m; arbeit[o] *= f; arbeit[o + 1] *= f; arbeit[o + 2] *= f; } }
  for (let k = 0; k < n * n; k++) { const o = k * 4; for (let c = 0; c < 3; c++) aus[o + c] = Math.min(255, Math.round(Math.sqrt(Math.min(1, arbeit[o + c] / KARTE_MAX)) * 255)); aus[o + 3] = nah[k] < 1e9 ? Math.max(1, Math.min(255, Math.round((arbeit[o + 3] - hoch) / KARTE_HOCH * 255 + 127.5))) : 0; }
  // Felder ohne Licht übernehmen die Höhe eines Nachbarn: Sonst kippt am Rand jedes Lichtflecks die Höhe zwischen zwei Feldern
  for (let g = 0; g < 2; g++) { const war = aus.slice(); for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) { const o = (b * n + a) * 4 + 3; if (war[o]) continue; const m = Math.max(a ? war[o - 4] : 0, a < n - 1 ? war[o + 4] : 0, b ? war[o - n * 4] : 0, b < n - 1 ? war[o + n * 4] : 0); if (m) aus[o] = m; } }
  return aus;
}

// Angemeldete Lampen: Wer Laternen, Hauslampen oder Schilder aufstellt, meldet sie hier an und beim Wegräumen wieder ab. Tagsüber kostet das nur den Speicher der Zahlen
const QUELLEN = new Map<object, Float32Array>(); let stand = 0;
export const lampenDazu = (wer: object, l: ArrayLike<number>) => { if (l.length) { QUELLEN.set(wer, Float32Array.from(l)); stand++; } };
export const lampenWeg = (wer: object) => { if (QUELLEN.delete(wer)) stand++; };
/** Leben: Lampen fahrender Autos, jedes Bild neu geschrieben von worldverkehrbild.ts, gezeichnet in worldnachtlicht.ts. Je zehn Zahlen: x, y, z, Halbmesser, r, g, b, Kraft, Richtung x und z */ export const FAHRLICHT = { n: 0, max: 200, d: new Float32Array(200 * 10) }; // Leben:
/** Zählt bei jeder Änderung hoch */ export const lampenstand = () => stand;
export const lampenlisten = (): Iterable<Float32Array> => QUELLEN.values();
/** Die nächsten Lampen mit sichtbarem Kopf rund um x, z */
export function koepfeNah(listen: Iterable<ArrayLike<number>>, x: number, z: number, weit: number, hoechstens: number): number[][] {
  const l: [number, number[]][] = []; for (const L of listen) for (let i = 0; i + LAMPE <= L.length; i += LAMPE) { if (L[i + 6] <= 0) continue; const d = Math.hypot(L[i] - x, L[i + 2] - z); if (d < weit) l.push([d, Array.prototype.slice.call(L, i, i + LAMPE) as number[]]); }
  if (l.length > hoechstens) { l.sort((a, b) => a[0] - b[0]); l.length = hoechstens; } return l.map(q => q[1]);
}

// ---------- Programmteile für die Grafikkarte ----------
/** nachtW: 0 = Lampen, Fensteranteil, Helligkeit der Scheiben, Nacht. 1 = Ecke der Karte x, z, 1 / Kantenlänge, Bezugshöhe. 2 = Ort der Figur, Stärke ihres Lichts. 3 = Ort des Fahrradlichts, Stärke. 4 = seine Richtung, Anstrahlung der Wahrzeichen */
export const WERTE_ZAHL = 5;
/** So viele Leuchttafeln spiegeln sich zugleich in der feuchten Straße. nachtR: je drei Vektoren, siehe spiegeln() in worldreklamebild.ts */
export const SPIEGEL = 8;
export const NACHT_KOPF = /* glsl */`
uniform vec4 nachtW[ ${WERTE_ZAHL} ]; uniform vec4 nachtR[ ${SPIEGEL * 3} ]; uniform sampler2D nachtK;
#ifdef NACHT_FLUT
varying float vNachtHoch;
#endif
float nachtZahl( vec3 p ) { p = fract( p * vec3( .1031, .1030, .0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
/** Höhe des nächsten Lampenkopfs über dieser Stelle, 0 ohne Lampe */
float nachtUnter( vec3 p ) { vec2 u = ( p.xz - nachtW[ 1 ].xy ) * nachtW[ 1 ].z; if ( u != clamp( u, 0.0, 1.0 ) ) return 0.0; float a = textureLod( nachtK, u, 0.0 ).a; return a < .002 ? 0.0 : ( a - .5 ) * ${KARTE_HOCH}.0 + nachtW[ 1 ].w - p.y; }
/** Licht hinter einem Fenster. o: Ort des Fensters in der Welt (für alle seine Bildpunkte gleich), q: Lage im Fenster 0 bis 1, art: siehe fensterart */
vec3 nachtFenster( vec3 o, vec2 q, vec4 art ) {
	vec3 c = floor( vec3( o.x + .5, ( o.y + .4 ) / 1.5, o.z + .5 ) ); float h = nachtZahl( c ), t = nachtZahl( c + 17.0 ), eg = step( .8, nachtUnter( o ) ), an = nachtW[ 0 ].y;
	float amt = step( nachtZahl( vec3( floor( o.xz / 26.0 ), floor( o.y / 3.4 ) + 5.0 ) ), .46 * art.y * an ) * step( .14, t ), wohnt = step( h, art.x * an * ( 1.0 + .5 * eg ) * ( 1.0 - .55 * art.y ) );
	if ( amt + wohnt < .5 ) return vec3( .004, .005, .007 ) * nachtW[ 0 ].w;
	float w = fract( t * 7.3 ), g = fract( h * 43.7 ), kuehl = clamp( art.z * 1.5 * w, 0.0, 1.0 );
	vec3 f = mix( mix( vec3( 1.0, .47, .15 ), vec3( 1.0, .68, .36 ), w ), vec3( .9, .96, .94 ), max( kuehl * kuehl, amt * ( .35 + .45 * art.z ) ) );
	float hell = amt > .5 ? .55 + .35 * w : .28 + .95 * t * t + .35 * eg;
	/* Decke hell, Fensterbank dunkel; ein Drittel hat Vorhänge, dann leuchtet der Stoff in Falten; manche nur eine Stehlampe in einer Ecke */
	float bild = .45 + .7 * smoothstep( 0.0, .95, q.y );
	if ( g < .34 ) bild = .62 + .14 * sin( q.x * 46.0 + h * 40.0 ) + .16 * sin( q.x * 21.0 + t * 30.0 ); else if ( g < .56 && amt < .5 ) bild = .16 + 1.3 * exp( - 7.0 * dot( q - vec2( .15 + .7 * w, .35 ), q - vec2( .15 + .7 * w, .35 ) ) );
	return f * hell * bild * nachtW[ 0 ].z * 1.35;
}
/** Spiegelbild der Leuchttafeln im feuchten Asphalt: Der Blick wird am Boden gespiegelt und mit jeder Tafel geschnitten. Je weiter die Tafel weg ist, desto länger und weicher der Streifen. Rauer Asphalt zieht ihn zum Fuß der Tafel hin lang */
float nachtRau( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( nachtZahl( vec3( i, 1.0 ) ), nachtZahl( vec3( i + vec2( 1.0, 0.0 ), 1.0 ) ), f.x ), mix( nachtZahl( vec3( i + vec2( 0.0, 1.0 ), 1.0 ) ), nachtZahl( vec3( i + 1.0, 1.0 ) ), f.x ), f.y ); }
vec3 nachtNass( vec3 p, vec3 n ) {
	vec3 s = p - cameraPosition; float w = length( s ); if ( w > 95.0 ) return vec3( 0.0 ); s /= w;
	float nass = smoothstep( .4, .72, .65 * nachtRau( p.xz * .37 ) + .35 * nachtRau( p.xz * 1.9 + 11.0 ) ), weich = mix( 1.0, .32, nass ), fr = .06 + .94 * pow( clamp( 1.0 + s.y, 0.0, 1.0 ), 5.0 ); vec3 r = normalize( reflect( s, normalize( mix( vec3( 0.0, 1.0, 0.0 ), n, .25 ) ) ) ), l = vec3( 0.0 );
	for ( int i = 0; i < ${SPIEGEL}; i ++ ) { vec4 a = nachtR[ i * 3 ], b = nachtR[ i * 3 + 1 ]; if ( a.w <= 0.0 ) break; float d = dot( r.xz, b.xy ); if ( d > - .02 ) continue; float t = dot( a.xz - p.xz, b.xy ) / d; if ( t < 0.0 || t > 160.0 ) continue;
		vec3 q = p + r * t - a.xyz; float u = abs( dot( q.xz, vec2( b.y, - b.x ) ) ), e = .45 + t * .075 * weich, g = .6 + t * .3 * weich; l += nachtR[ i * 3 + 2 ].rgb * a.w * smoothstep( b.z + e, b.z - e, u ) * ( q.y > 0.0 ? smoothstep( b.w + g, b.w - g, q.y ) : min( 1.0, exp( ( q.y + b.w ) / ( 1.2 + t * .2 * weich ) ) ) ); }
	return l * fr * ( .5 + 1.5 * nass ) * smoothstep( 95.0, 60.0, w );
}
/** Licht aller Lampen an einer Stelle, dazu das Licht um die Figur und vorn am Rad */
vec3 nachtLicht( vec3 p, vec3 n ) {
	vec3 l = vec3( 0.0 ); vec2 u = ( p.xz - nachtW[ 1 ].xy ) * nachtW[ 1 ].z, r = min( u, 1.0 - u ); float rand = smoothstep( 0.0, .1, min( r.x, r.y ) );
	if ( rand > 0.0 ) { vec4 k = textureLod( nachtK, u, 0.0 ); if ( k.a > .002 ) { float d = p.y - ( ( k.a - .5 ) * ${KARTE_HOCH}.0 + nachtW[ 1 ].w ); l = k.rgb * k.rgb * ( ${KARTE_MAX}.0 * nachtW[ 0 ].x * rand * ( d > 0.0 ? exp( - d * 1.3 ) : 1.0 + .5 * smoothstep( - 4.0, - .5, d ) ) * ( .2 + .8 * max( n.y, 0.0 ) + .5 * ( 1.0 - abs( n.y ) ) ) ); } }
	vec3 v = p - nachtW[ 2 ].xyz; float e = dot( v, v ); if ( e < 90.0 ) l += vec3( 1.0, .84, .66 ) * nachtW[ 2 ].w * ( .55 + .45 * n.y ) * pow( 1.0 - e / 90.0, 2.0 ) / ( 1.0 + .3 * e );
	if ( nachtW[ 3 ].w > 0.0 ) { v = p - nachtW[ 3 ].xyz; e = length( v ); if ( e < 60.0 ) { v /= max( e, .1 ); float c = dot( v, nachtW[ 4 ].xyz ); /* Kegel: helle Mitte, deutlicher Rand, ringsum etwas Streulicht. Am Boden streift das Licht, deshalb zählt der Winkel zur Fläche nur zum Teil */ l += vec3( 1.0, .97, .9 ) * nachtW[ 3 ].w * ( smoothstep( .945, .972, c ) * ( .55 + .9 * smoothstep( .97, .998, c ) ) + .07 * smoothstep( .5, .945, c ) ) * ( .3 + .7 * max( 0.0, - dot( n, v ) ) ) * ( 1.0 - e / 60.0 ) / ( 1.0 + .0045 * e * e ) * 1.5; } }
	return l;
}`;
/** Hinter lights_fragment_end jedes beleuchteten Materials. Am Tag bleibt der Zweig zu und das Bild gleicht dem alten Bildpunkt für Bildpunkt */
export const NACHT_ENDE = /* glsl */`
if ( nachtW[ 0 ].w > 0.0 ) {
	vec3 nachtN = ( vec4( geometryNormal, 0.0 ) * viewMatrix ).xyz, nachtP = cameraPosition - ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz;
	reflectedLight.directDiffuse += diffuseColor.rgb * RECIPROCAL_PI * nachtLicht( nachtP, nachtN );
	if ( nachtR[ 0 ].w > 0.0 && nachtN.y > .85 ) reflectedLight.directDiffuse += nachtNass( nachtP, nachtN ) * smoothstep( .85, .95, nachtN.y );
#ifdef NACHT_FLUT
	reflectedLight.directDiffuse += diffuseColor.rgb * vec3( 1.0, .66, .36 ) * ( nachtW[ 4 ].w * ( .22 + .78 * exp( - max( vNachtHoch, 0.0 ) / 13.0 ) ) * ( .1 + .9 * ( 1.0 - max( nachtN.y, 0.0 ) ) ) * ( .74 + .26 * sin( ( nachtP.x + nachtP.z ) * .9 ) * exp( - max( vNachtHoch, 0.0 ) / 9.0 ) ) );
#endif
#ifdef NACHT_SCHEIBE /* Shibuya: Glasfassaden der Wahrzeichen (worldmark.ts). Felder je Kachel, Oberkante und Unterkante der Scheibe im Feld; Läden leuchten alle */
	{ vec4 sA = NACHT_SCHEIBE; /* Bilder liegen mit v nach oben */ vec2 sZ = vec2( vMapUv.x, - vMapUv.y ) * sA.xy, sF = fract( sZ ), sW = max( fwidth( sZ ), vec2( 1e-4 ) ); float sI = mix( step( .04, sF.x ) * step( sF.x, .96 ) * step( sA.z, sF.y ) * step( sF.y, sA.w ), .9 * ( sA.w - sA.z ), smoothstep( .35, .9, max( sW.x, sW.y ) ) ); sZ = floor( sZ );
	totalEmissiveRadiance += sA.x < 4.0 ? diffuseColor.rgb * vec3( 1.0, .9, .74 ) * nachtW[ 0 ].z * 2.4 : sI * nachtFenster( vec3( sZ.x * 3.0 + 1.0, sZ.y * 3.1, sZ.x + 40.0 ), vec2( sF.x, 1.0 - clamp( ( sF.y - sA.z ) / ( sA.w - sA.z ), 0.0, 1.0 ) ), vec4( .42, .7, .6, 0.0 ) ); }
#endif
#ifdef NACHT_KLOTZ
	{ vec2 kZ = floor( vMapUv ), kF = fract( vMapUv ), kW = max( fwidth( vMapUv ), vec2( 1e-4 ) ); float kI = mix( step( .35, kF.x ) * step( kF.x, .65 ) * step( .31, kF.y ) * step( kF.y, .76 ), .135, smoothstep( .35, .9, max( kW.x, kW.y ) ) );
	totalEmissiveRadiance += kI * ( 1.0 - abs( nachtN.y ) ) * nachtFenster( vec3( kZ.x * 3.0 + floor( nachtP.x / 40.0 ) * 7.0, kZ.y * 3.1, floor( nachtP.z / 40.0 ) * 11.0 ), clamp( ( kF - vec2( .35, .31 ) ) / vec2( .3, .45 ), 0.0, 1.0 ), vec4( .4, .12, .3, 0.0 ) ); }
#endif
}`;
/** Leuchtende Fenster der Bausätze (worldkit3.ts). glas: wie sehr der Bildpunkt Glas ist, ort und lage: siehe nachtFenster */
export const NACHT_FENSTER = (glas: string, ort: string, lage: string) => `\n if (nachtW[0].y > 0.0) { float nG = ${glas}; if (nG > .02) totalEmissiveRadiance += nG * nachtFenster(${ort}, ${lage}, nachtKit); }`;

// 3D-Welt: was für ein Gewässer ist das? Reine Rechnung aus Karte, Ort und Höhe, damit der Rhein nicht aussieht wie ein Bergsee.
// Gemessen an Fotos (28.12.): Rhein, Donau, Seine, Elbe graugrün mit 8 bis 23 % Sättigung, Themse und Nil grau bis braun. Türkis sind nur Bergflüsse und Gletscherseen
/** Dieselben Namen wie WaterKind in worldwater.ts, hier eigens aufgezählt, damit diese Datei für sich steht */
export type Wasserart = 'kanal' | 'see' | 'fluss' | 'bergfluss' | 'lehmfluss' | 'meer' | 'hafen' | 'teich' | 'becken' | 'flachsee' | 'stadtsee';

export type Gewaesser = {
  /** Klasse der größten Wasserfläche laut Karte und ihre Größe in m² */ klasse: string; m2: number; /** Flächen der Klasse river zusammen, m² */ flussM2: number; /** Meter Fluss (Mittellinien) in dieser Kachel, die wirklich im Wasser liegen */ nass: number;
  /** Wasser reicht bis an den Rand der Kachel */ rand: boolean; /** Wie städtisch, 0 bis 1 */ stadt: number; /** So weit ist es vom Wasser höchstens bis zum nächsten Ufer, in Metern (uferweite) */ weit?: number;
  /** Hochgebirge oder hoher Norden laut Stil und Höhe: nur für Seen, Madrid liegt auch über 600 m */ gebirge: boolean; stil: number; lat: number; lon: number; /** Höhe über dem Meer */ hoehe: number;
};
/** Gebiete, in denen große Flüsse lehmbraun sind: Süd, West, Nord, Ost */
const BRAUN: [number, number, number, number][] = [[51.2, -.8, 51.8, 1.2] /* Themse */, [41.6, 12.2, 42.1, 12.8] /* Tiber */, [-35, -90, 33, -34] /* Südamerika, Golfküste */, [-35, -18, 32, 52] /* Afrika, Arabien */, [5, 66, 34, 123] /* Indien, Südostasien, Jangtse */, [-11, 95, 8, 130], [29, -97, 42, -88] /* Mississippi */];
/** Gebiete mit klaren, grünen Flüssen aus dem Gebirge, dazu die Höhe, ab der das gilt */
const BERG: [number, number, number, number, number][] = [[45.4, 5.8, 48.3, 15.5, 380] /* Alpen */, [42, -1.5, 43.4, 3, 450] /* Pyrenäen */, [-47, 166, -42, 173, 0] /* Neuseeland, Süden */, [48, -125, 62, -114, 300] /* Rocky Mountains */, [58, 4, 71, 25, 0] /* Norwegen */, [-55, -76, -40, -70, 0] /* Patagonien */, [27, 70, 37, 100, 1000] /* Himalaya */];
const in4 = (q: readonly number[], lat: number, lon: number) => lat >= q[0] && lat <= q[2] && lon >= q[1] && lon <= q[3];

/** Farbe eines Flusses nach Gegend */
export const flussart = (lat: number, lon: number, hoehe: number): Wasserart => BERG.some(q => in4(q, lat, lon) && hoehe >= q[4]) ? 'bergfluss' : hoehe < 900 && BRAUN.some(q => in4(q, lat, lon)) ? 'lehmfluss' : 'fluss';

/** Art der Wasserfläche. Die Karte nennt auch breite Flüsse oft "lake": Läuft die Mittellinie eines Flusses im Wasser und ist die Fläche länger als breit und schmaler als 900 m, ist es ein Fluss */
export function gewaesserart(g: Gewaesser): Wasserart {
  // Das Jadegrün der Kanäle gibt es nur in Venedig (Stil 2)
  if (g.stil === 2) return 'kanal';
  // Ein Fluss, der hier wirklich fließt, geht vor: Weder ein Hafenbecken noch ein Teich daneben bestimmt seine Farbe, auch wenn sie größer sind. Nur Meer und Bergseen zählen nach Fläche
  const hier = g.flussM2 > 0 && g.nass > 100, breit = g.m2 / Math.max(1, g.nass), gross = g.klasse === 'ocean' || g.klasse === 'lake' && g.gebirge;
  if (hier && (!gross || g.flussM2 > g.m2 / 2)) return flussart(g.lat, g.lon, g.hoehe);
  if (g.klasse === 'ocean') return g.stadt > .3 && !((g.weit ?? 0) > OFFEN) ? 'hafen' : 'meer'; if (g.klasse === 'dock') return 'hafen';
  // Kanäle und Grachten außerhalb von Venedig sind dunkel und graugrün wie die Flüsse dort
  if (g.klasse === 'river' || g.klasse === 'lake' && g.nass > 100 && breit > 6 && breit < 900 && g.nass > breit * 1.3) return flussart(g.lat, g.lon, g.hoehe);
  // Klares, türkises Wasser haben nur Seen im Gebirge und im Norden, alle anderen sind trüb und graugrün
  if (g.klasse === 'lake') return g.gebirge || g.m2 > (g.rand ? 1e5 : 3e5) && BERG.some(q => in4(q, g.lat, g.lon) && g.hoehe >= q[4]) ? 'see' : g.m2 < 15000 && !g.rand ? 'teich' : 'flachsee';
  return 'teich';
}

/** Kern: Weiter als das reicht in keinem Hafenbecken das Wasser bis zum nächsten Ufer (Hongkong bis 690 m, Istanbul 825, Brooklyn 948; offenes Meer vor Bondi 1440, Barcelona 1680) */
export const OFFEN = 960;
/** Kern: Größte Entfernung einer Wasserstelle vom Ufer in Metern. ringe: alle Wasserumrisse der Kachel, 0 bis 1; ein Rand der Kachel ist kein Ufer. Ohne Ufer: 1e9 */
export function uferweite(ringe: number[][], meter: number, n = 64): number {
  const d = new Float32Array(n * n).fill(0), wasser = new Uint8Array(n * n); for (let b = 0; b < n; b++) { const v = (b + .5) / n, at: number[] = []; for (const r of ringe) for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > v !== r[j + 1] > v) at.push(r[i] + (r[j] - r[i]) * (v - r[i + 1]) / (r[j + 1] - r[i + 1])); at.sort((p, q) => p - q); for (let q = 0; q + 1 < at.length; q += 2) for (let a = Math.max(0, Math.round(at[q] * n)); a < n && a + .5 < at[q + 1] * n + .5; a++) wasser[b * n + a] = 1; }
  for (let i = 0; i < n * n; i++) d[i] = wasser[i] ? 1e9 : 0; const zieh = (i: number, a: number, b: number, s: number) => { if (a >= 0 && b >= 0 && a < n && b < n && d[b * n + a] + s < d[i]) d[i] = d[b * n + a] + s; };
  for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) { const i = b * n + a; zieh(i, a - 1, b, 1); zieh(i, a, b - 1, 1); zieh(i, a - 1, b - 1, Math.SQRT2); zieh(i, a + 1, b - 1, Math.SQRT2); }
  let m = 0; for (let b = n - 1; b >= 0; b--) for (let a = n - 1; a >= 0; a--) { const i = b * n + a; zieh(i, a + 1, b, 1); zieh(i, a, b + 1, 1); zieh(i, a + 1, b + 1, Math.SQRT2); zieh(i, a - 1, b + 1, Math.SQRT2); m = Math.max(m, d[i]); }
  return m >= 1e8 ? 1e9 : m * meter / n;
}

/** Kern: Kleiner See mitten in einer warmen, feuchten Stadt: Algen färben ihn grün (Hoan Kiem, Foto 96/112/62), die Stufe zum Ufer ist gemauert. klima: aus klima.ts */
export const stadtsee = (m2: number, stadt: number, lat: number, klima: number) => stadt > .25 && m2 < 1e6 && (klima === 1 || klima === 2 || klima === 0 && Math.abs(lat) < 27);
/** Kern: Ein Fluss und ein See in derselben Kachel haben verschiedenes Wasser. Sortiert die Dreiecke der Wasserfelder (je Feld sechs Zahlen, n Felder je Seite) so um, dass die der Seen hinten stehen, und sagt, wo sie beginnen. ringe: Umrisse der Seen, 0 bis 1 über die Kachel. Der Saum am Ufer gehört zum nächsten See, wenn dort kein anderes Wasser liegt (offen) */
export function seenHinten(idx: Uint32Array, n: number, ringe: number[][], offen: (u: number, v: number) => boolean): number {
  const see = new Uint8Array(n * n), drin = (r: number[], u: number, v: number) => { let k = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > v !== r[j + 1] > v && u < (r[j] - r[i]) * (v - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) k = !k; return k; };
  for (const r of ringe) { let a0 = 1, a1 = 0, b0 = 1, b1 = 0; for (let i = 0; i < r.length; i += 2) { a0 = Math.min(a0, r[i]); a1 = Math.max(a1, r[i]); b0 = Math.min(b0, r[i + 1]); b1 = Math.max(b1, r[i + 1]); }
    for (let b = Math.max(0, Math.floor(b0 * n) - 2); b <= Math.min(n - 1, Math.floor(b1 * n) + 2); b++) for (let a = Math.max(0, Math.floor(a0 * n) - 2); a <= Math.min(n - 1, Math.floor(a1 * n) + 2); a++) { let hier = 0, fremd = 0; for (let q = 0; q < 4; q++) for (let p = 0; p < 4; p++) { const u = (a + (p + .5) / 4) / n, v = (b + (q + .5) / 4) / n; if (drin(r, u, v)) hier++; else if (offen(u, v)) fremd++; } const k = b * n + a; if (hier > 0 && hier >= fremd) see[k] = 2; else if (!fremd && !see[k]) see[k] = 1; } }
  // Saum: nur Felder dicht an einem See
  const nah = (k: number) => { if (see[k] === 2) return true; if (!see[k]) return false; const a = k % n, b = (k - a) / n; for (let q = Math.max(0, b - 2); q <= Math.min(n - 1, b + 2); q++) for (let p = Math.max(0, a - 2); p <= Math.min(n - 1, a + 2); p++) if (see[q * n + p] === 2) return true; return false; };
  const vorn: number[] = [], hinten: number[] = []; for (let i = 0; i + 5 < idx.length; i += 6) { const o = idx[i], a = o % (n + 1), b = (o - a) / (n + 1), l = nah(b * n + a) ? hinten : vorn; for (let e = 0; e < 6; e++) l.push(idx[i + e]); }
  idx.set(vorn); idx.set(hinten, vorn.length); return vorn.length;
}

/** Aussehen der Gewässer, die worldwater.ts nicht kennt oder bei denen Farbe und Wellen nicht zu den Fotos passen: Grundart dort und was anders ist. Kleine Kräuselwellen statt meterlanger Wellen */
const LANG: [number, number, number] = [.004, .003, .002];
export const WASSERBILD: Partial<Record<Wasserart, { art: 'fluss' | 'see'; look: { shallow: string; deep: string; bed?: string; stones?: number; clarity?: number; slope?: number; max?: number; wave: [number, number, number]; calm?: number; rough?: [number, number]; swell: [number, number, number]; bank?: string; bank2?: string; bankH?: number; /** Stärke der Spiegelung */ spiegel?: number; /** Häuser und Hügel hinter dem Ufer als Spiegelbild: Steigung des Blicks bis zu ihrer Oberkante */ rise?: number; foam?: [number, number, number]; speed?: number } }>> = {
  fluss: { art: 'fluss', look: { shallow: '#918d72', deep: '#5a6052', wave: [.15, .09, .016], swell: LANG, /* der Rhein war im Bild 30 zu hell */ spiegel: .52 } },
  lehmfluss: { art: 'fluss', look: { shallow: '#94866c', deep: '#6b614f', bed: '#8a7654', stones: .2, clarity: .25, max: 6, /* Schiffe halten den Fluss in Bewegung: Wellen von zwei bis acht Metern, auf 100 m noch zu sehen. Mit .016 lag er wie Asphalt da */ wave: [.17, .13, .025], rough: [.05, .13], swell: [.009, .008, .006], /* Hochhäuser stehen dunkel im Wasser */ rise: .11, /* Huangpu vom Bund: Foto 144/153/166 weit, 127/128/128 nah, vorher 107/107/107 */ spiegel: 1.35, bank: '#4a4a2c', bank2: '#75703f' } },
  bergfluss: { art: 'fluss', look: { shallow: '#7aa595', deep: '#376a62', bed: '#a9a795', stones: 1, clarity: 1.5, slope: .6, max: 4, wave: [.19, .13, .03], calm: 1.5, rough: [.05, .13], swell: [.006, .004, .003], bank: '#33472b', bank2: '#5d6b45', bankH: 11, foam: [.4, .12, 0], speed: 1 } },
  stadtsee: { art: 'see', look: { shallow: '#6a7a40', deep: '#4c5c30', bed: '#5c5a38', stones: 0, clarity: .3, slope: 1.2, max: 3, wave: [.09, .06, .02], calm: 5, rough: [.04, .1], swell: [.004, .003, .002], /* Hoan Kiem: mit voller Spiegelung lag er grau wie das Pflaster daneben */ spiegel: .5, rise: .06, bank: '#3c4a28', bank2: '#66703f', bankH: 8, foam: [0, 0, 0], speed: .5 } },
  flachsee: { art: 'see', look: { shallow: '#77805f', deep: '#33423f', bed: '#87806a', stones: .3, clarity: 1, slope: .4, max: 8, wave: [.14, .1, .05], calm: 6, swell: [.008, .005, .004], bankH: 10, foam: [.2, .05, 0], speed: .7 } },
};

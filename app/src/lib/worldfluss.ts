// 3D-Welt: was für ein Gewässer ist das? Reine Rechnung aus Karte, Ort und Höhe, damit der Rhein nicht aussieht wie ein Bergsee.
// Gemessen an Fotos (28.12.): Rhein, Donau, Seine, Elbe graugrün mit 8 bis 23 % Sättigung, Themse und Nil grau bis braun. Türkis sind nur Bergflüsse und Gletscherseen
/** Dieselben Namen wie WaterKind in worldwater.ts, hier eigens aufgezählt, damit diese Datei für sich steht */
export type Wasserart = 'kanal' | 'see' | 'fluss' | 'bergfluss' | 'lehmfluss' | 'meer' | 'hafen' | 'teich' | 'flachsee';

export type Gewaesser = {
  /** Klasse der größten Wasserfläche laut Karte und ihre Größe in m² */ klasse: string; m2: number; /** Flächen der Klasse river zusammen, m² */ flussM2: number; /** Meter Fluss (Mittellinien) in dieser Kachel, die wirklich im Wasser liegen */ nass: number;
  /** Wasser reicht bis an den Rand der Kachel */ rand: boolean; /** Wie städtisch, 0 bis 1 */ stadt: number;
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
  if (g.klasse === 'ocean') return g.stadt > .3 ? 'hafen' : 'meer'; if (g.klasse === 'dock') return 'hafen';
  // Kanäle und Grachten außerhalb von Venedig sind dunkel und graugrün wie die Flüsse dort
  if (g.klasse === 'river' || g.klasse === 'lake' && g.nass > 100 && breit > 6 && breit < 900 && g.nass > breit * 1.3) return flussart(g.lat, g.lon, g.hoehe);
  // Klares, türkises Wasser haben nur Seen im Gebirge und im Norden, alle anderen sind trüb und graugrün
  if (g.klasse === 'lake') return g.gebirge || g.m2 > (g.rand ? 1e5 : 3e5) && BERG.some(q => in4(q, g.lat, g.lon) && g.hoehe >= q[4]) ? 'see' : g.m2 < 15000 && !g.rand ? 'teich' : 'flachsee';
  return 'teich';
}

/** Aussehen der Gewässer, die worldwater.ts nicht kennt oder bei denen Farbe und Wellen nicht zu den Fotos passen: Grundart dort und was anders ist. Kleine Kräuselwellen statt meterlanger Wellen */
const LANG: [number, number, number] = [.004, .003, .002];
export const WASSERBILD: Partial<Record<Wasserart, { art: 'fluss' | 'see'; look: { shallow: string; deep: string; bed?: string; stones?: number; clarity?: number; slope?: number; max?: number; wave: [number, number, number]; calm?: number; rough?: [number, number]; swell: [number, number, number]; bank?: string; bank2?: string; bankH?: number; /** Stärke der Spiegelung */ spiegel?: number; /** Häuser und Hügel hinter dem Ufer als Spiegelbild: Steigung des Blicks bis zu ihrer Oberkante */ rise?: number; foam?: [number, number, number]; speed?: number } }>> = {
  fluss: { art: 'fluss', look: { shallow: '#918d72', deep: '#5a6052', wave: [.15, .09, .016], swell: LANG, /* der Rhein war im Bild 30 zu hell */ spiegel: .52 } },
  lehmfluss: { art: 'fluss', look: { shallow: '#94866c', deep: '#6b614f', bed: '#8a7654', stones: .2, clarity: .25, max: 6, /* Schiffe halten den Fluss in Bewegung: Wellen von zwei bis acht Metern, auf 100 m noch zu sehen. Mit .016 lag er wie Asphalt da */ wave: [.17, .13, .025], rough: [.05, .13], swell: [.009, .008, .006], /* Hochhäuser stehen dunkel im Wasser */ rise: .11, /* Huangpu vom Bund: Foto 144/153/166 weit, 127/128/128 nah, vorher 107/107/107 */ spiegel: 1.35, bank: '#4a4a2c', bank2: '#75703f' } },
  bergfluss: { art: 'fluss', look: { shallow: '#7aa595', deep: '#376a62', bed: '#a9a795', stones: 1, clarity: 1.5, slope: .6, max: 4, wave: [.19, .13, .03], calm: 1.5, rough: [.05, .13], swell: [.006, .004, .003], bank: '#33472b', bank2: '#5d6b45', bankH: 11, foam: [.4, .12, 0], speed: 1 } },
  flachsee: { art: 'see', look: { shallow: '#77805f', deep: '#33423f', bed: '#87806a', stones: .3, clarity: 1, slope: .4, max: 8, wave: [.14, .1, .05], calm: 6, swell: [.008, .005, .004], bankH: 10, foam: [.2, .05, 0], speed: .7 } },
};

// Welcher Fassaden-Bausatz zu welchem Haus gehört. Reine Daten und Zahlen (ohne three), läuft im Hintergrund.
// Ein neuer Bausatz braucht: einmal `node scripts/bau-index.mjs` und hier eine Zeile in REGELN. Was noch nicht im Verzeichnis steht, wird übersprungen, dann gilt die nächste passende Zeile

import type { Wandstoff } from './worldangaben.ts';
/** Eintrag im Verzeichnis models/bau/index.json. satz: gleiche Bilder, flach: Flachdach, stoffe: woraus die Wände bestehen können, kb: Größe je Grafikstufe */
export type Eintrag = { satz: string; flach: boolean; stoffe?: Wandstoff[]; kb: number[] };
export type Verzeichnis = Record<string, Eintrag>;
export type Gebaeude = {
  lat: number; lon: number; /** Höhe über dem Meer */ hoch: number;
  /** Wandhöhe in Metern, und ob die Karte sie kennt */ h: number; bekannt: boolean;
  /** Grundfläche in m², längere und kürzere Seite des umschließenden Rechtecks */ f: number; lang: number; kurz: number;
  /** Bebauungsdichte rundum, 0 Land bis 1 Innenstadt */ city: number; /** Gewerbe- oder Ladengegend */ com: boolean; /** An einer Fußgängerzone oder Gasse */ alt: boolean;
  /** Abstand zur Strecke in Metern (Mitte der Fahrbahn), 999 für fern */ weg: number; /** feste Zufallszahl des Hauses, 0 bis 1 */ los: number; /** hat einen Innenhof */ hof: boolean; /** Abstand zum nächsten offenen Wasser in Metern, 999 weit weg oder unbekannt */ ufer: number;
  /** Nur wo die Karte es weiß (worldangaben.ts): Wandstoff, Dach flach oder steil, reines Wohnhaus */ stoff?: Wandstoff; dach?: 'flach' | 'steil'; wohn?: boolean;
  /** Liegt in einer Ausgrabung (worldstaetten.ts): Dort steht nie ein Haus aus dem Bausatz */ staette?: boolean;
  /** Turm eines Rathauses oder einer Kirche (turmteile in worldangaben.ts): wird nie ein Hochhaus */ turm?: boolean; /** Steht in einem Stadtpark (worldanlagen.ts) */ park?: boolean;
  /** Wozu das Haus dient, nur wo die Karte es weiß (worldangaben.ts) */ art?: Art; /** Liegt in einem Park, Tempel- oder Museumsgelände oder höchstens 100 m von einem Sakral- oder Kulturbau */ beiStaette?: boolean;
};
export type Art = 'sakral' | 'kultur' | 'amt' | 'bildung' | 'krankenhaus' | 'bahn' | 'sport' | 'burg' | 'gewerbe' | 'handel';
/** Diese Bauten sind nie eine Gewerbehalle und nie ein Glashochhaus */
const WUERDIG = new Set<Art>(['sakral', 'kultur', 'amt', 'bildung', 'krankenhaus', 'bahn', 'burg']), HOCH_ERLAUBT = new Set<Art>(['amt', 'bildung', 'krankenhaus']);
/** Rechteck auf der Karte: Breite von, bis, Länge von, bis */
type Box = [number, number, number, number];
type Von = [number, number];
type Regel = {
  /** gilt in dieser Gegend (Name aus kitAt), '*' überall */ fuer: string; kit: string; wo?: Box[]; nicht?: Box[];
  h?: Von; f?: Von; lang?: Von; kurz?: Von; /** lange durch kurze Seite */ form?: Von; city?: Von; hoch?: Von; weg?: Von; /** Abstand zu Meer oder See */ ufer?: Von; /** true: nur dort, false: gerade dort nicht */ com?: boolean; alt?: boolean; hof?: boolean; /** gilt mit fuer '*' überall außer hier */ ausser?: string[]; /** gilt mit fuer '*' nur hier */ nur?: string[];
  /** nur dieser Anteil der passenden Häuser */ anteil?: number;
  /** Wandhöhe darauf begrenzen (von, bis) */ setze?: Von; /** Begrenzung nur, wenn die Karte die Höhe nicht kennt; bekannte Höhen müssen dann zu h passen */ nurOffen?: boolean;
};

const ISRAEL_ARABIEN: Box[] = [[12, 26.6, 34.6, 60], [26.6, 29, 34.6, 51], [29, 37.4, 34.2, 41], [28.5, 30.1, 46.5, 48.5]];
const LONDON: Box = [51.28, 51.7, -.52, .3], KOREA: Box = [33, 38.7, 125.5, 129.7], TAIWAN: Box[] = [[21.8, 25.5, 119.9, 122.2], [22.1, 22.6, 113.5, 114.5]];
const KYRILLISCH: Box[] = [[41.2, 44.2, 22.4, 28.7], [42.2, 46.2, 18.8, 22.4], [44.3, 56, 27.5, 40.2], [51.2, 56.2, 23.6, 32.8], [36, 78, 40, 180]];
/** Brasilien und Mexiko grob, ohne die Grenzgebiete der Nachbarn, dazu ihre Altstädte */
const BRASILIEN: Box[] = [[-33, 2, -54, -34.5], [-20, -9, -60, -54], [-9, 2, -69, -54]], MEXIKO: Box[] = [[17.8, 22.5, -106, -86.7], [15.6, 17.8, -102, -92.2], [22.5, 25.8, -115, -97], [25.8, 29, -115, -102]];
// Salvador, Rio (Santa Teresa, Lapa, Centro), Ouro Preto, Paraty, Olinda, São Luís, Tiradentes
const BRASILIEN_ALT: Box[] = [[-12.985, -12.965, -38.515, -38.5], [-22.93, -22.895, -43.2, -43.17], [-20.4, -20.375, -43.52, -43.49], [-23.225, -23.21, -44.72, -44.708], [-8.025, -8.005, -34.86, -34.845], [-2.535, -2.52, -44.31, -44.3], [-21.115, -21.105, -44.18, -44.17]];
// Mexiko-Stadt Centro und Coyoacán, Oaxaca, Guanajuato, San Miguel, Puebla, Mérida
const MEXIKO_ALT: Box[] = [[19.425, 19.445, -99.15, -99.125], [19.34, 19.357, -99.172, -99.155], [17.05, 17.075, -96.735, -96.715], [21.01, 21.025, -101.265, -101.245], [20.905, 20.925, -100.755, -100.735], [19.035, 19.05, -98.205, -98.185], [20.955, 20.98, -89.635, -89.61]];
/** Alpen, wo man Deutsch spricht: Oberwallis, Berner Oberland bis Graubünden, Vorarlberg bis zum Wienerwald mit Allgäu und Oberbayern, Südtirol */
const ALPEN_DEUTSCH: Box[] = [[45.97, 46.35, 7.55, 8.1], [46.35, 47.95, 7.55, 8.35], [46.55, 47.95, 8.35, 10.5], [46.4, 46.55, 9.3, 10], [46.75, 47.95, 9.5, 16.3], [46.6, 46.75, 12.5, 16.3], [46.2, 47.1, 10.4, 12.5]];
/** ohne Cortina, Fassatal, Nonstal und Bormio */
const ALPEN_WELSCH: Box[] = [[46.3, 46.62, 11.98, 12.35], [46.3, 46.52, 11.6, 11.9], [46.2, 46.44, 10.4, 11.12], [46.44, 46.6, 10.05, 10.5]];
/** Belebte Einkaufsviertel Japans (Shibuya, Shinjuku, Ginza, Akihabara, Ikebukuro, Ueno, Namba, Umeda, Sakae, Susukino, Tenjin, Sannomiya): hier stehen schmale Geschäftshäuser mit Schildertürmen */
/** Ladenstraßen mit eigenem Bausatz (scripts/blender/ladenzeile.py): Altstadt von Hanoi, Yanaka Ginza in Tokio */ export const LADENVIERTEL: Record<'hanoi' | 'yanaka', Box[]> = { hanoi: [[21.0298, 21.0415, 105.8445, 105.8545]], yanaka: [[35.7272, 35.7284, 139.7636, 139.7674]] };
/** Korea (scripts/blender/korea.py). mitte: Altstadt von Seoul mit Bürotürmen, dort keine Wohnscheiben; hang: Hangviertel von Busan (Dalmaji, Gamcheon, Yeongdo, Choryang, Bosu) mit farbigen Wänden */ export const KOREA_ORTE: Record<'mitte' | 'hang', Box[]> = { mitte: [[37.555, 37.5795, 126.965, 127.02]], hang: [[35.155, 35.17, 129.165, 129.195], [35.088, 35.107, 129, 129.021], [35.07, 35.1, 129.04, 129.075], [35.1, 35.135, 129.01, 129.036]] };
/** Sydney (scripts/blender/australien.py): Strandvororte von Watsons Bay bis Maroubra, Manly, dazu die innere Stadt ohne die Bürotürme */ export const SYDNEY: Record<'strand' | 'stadt', Box[]> = { strand: [[-33.955, -33.835, 151.235, 151.3], [-33.815, -33.77, 151.27, 151.31]], stadt: [[-33.955, -33.8, 151.1, 151.31]] };
/** Bondi: Badeorte und Hafenstädte im Süden Australiens (Newcastle, Wollongong, Perth, Adelaide, Melbourne an der Bucht): nah am Wasser stehen dieselben Ziegel- und Putzhäuser wie in Sydney. Tasmanien und der Norden bleiben beim Holzhaus */ const AUSKUESTE: Box[] = [[-39.3, -28.3, 113, 154]];
const ZENTREN: Box[] = [[35.655, 35.673, 139.694, 139.7125], [35.686, 35.698, 139.692, 139.707], [35.666, 35.678, 139.757, 139.772], [35.695, 35.705, 139.768, 139.776], [35.725, 35.734, 139.704, 139.717], [35.706, 35.714, 139.771, 139.778], [34.66, 34.679, 135.495, 135.508], [34.698, 34.71, 135.49, 135.505], [35.163, 35.176, 136.9, 136.912], [43.052, 43.063, 141.348, 141.36], [33.585, 33.595, 130.394, 130.407], [34.688, 34.697, 135.187, 135.198]];
/** Innsbruck, Hall, Kufstein, Bozen, Brixen, Meran, Sterzing */
/** Französische Alpen samt Aostatal-Rand und welschem Wallis; NICHT_FR: Susatal und Sestriere (Piemont) */
const ALPEN_FR: Box[] = [[43.7, 45.2, 5.2, 6.95], [45.2, 46.5, 5.2, 7.08], [45.95, 46.6, 6.1, 7.55], [45.45, 45.95, 6.8, 7.95]], NICHT_FR: Box[] = [[44.94, 45.13, 6.67, 7.0]];
/** Bayerisches und Allgäuer Alpenvorland: liegt zu tief für die Gegend 'alpen', baut aber wie sie (Bad Tölz, Garmisch, Murnau, Kempten) */
const OBERLAND: Box[] = [[47.4, 47.9, 10.1, 13.1]];
/** Uferfront am Bund in Shanghai, drei Kästen entlang der Biegung, in den Koordinaten der Karte (WGS-84; chinesische Kartendienste liegen dort rund 450 m weiter östlich) */
const BUND: Box[] = [[31.2385, 31.2445, 121.4815, 121.4858], [31.2355, 31.2385, 121.4825, 121.4868], [31.2325, 31.2355, 121.484, 121.4885]];
const ALPEN_STAEDTE: Box[] = [[47.25, 47.29, 11.35, 11.52], [47.57, 47.6, 12.15, 12.19], [46.48, 46.51, 11.32, 11.37], [46.7, 46.73, 11.63, 11.67], [46.66, 46.68, 11.14, 11.18], [46.88, 46.91, 11.42, 11.44]];
/** Hier stehen Häuser wie in Deutschland, aber mit neutralen Schildern: Frankreich, Luxemburg, Westschweiz, Belgien */
const NICHT_DEUTSCH: Box[] = [[42.5, 49.4, -4.8, 7.55], [48.3, 49.05, 7.55, 8.05], [49.4, 51.1, -4.8, 6.1], [49.4, 50.2, 5.7, 6.4]];
const PORTUGAL: Box[] = [[36.9, 39, -9.6, -7.35], [39, 41.1, -9.6, -6.95], [41.1, 42.05, -9.6, -6.4]], SPANIEN: Box[] = [[36, 43.9, -9.4, -1.6], [37.5, 42.5, -1.6, .3], [40.4, 42.45, .3, 3.4], [38.6, 40.1, 1.1, 4.4]];
const NIEDRIG = 7.5, KARIBIK: Box = [10, 27, -86, -59], PAZIFIK: Box[] = [[-28, 20, 141, 180], [-30, 12, -180, -125]];
/** Tschechien, Polen, Slowakei, Ungarn, Slowenien, Kroatien: dieselben Mietshäuser mit neutralen Ladenschildern */
const OSTMITTE: Box[] = [[48.6, 50.9, 14.6, 18.9], [49.3, 50.4, 12.5, 14.6], [49, 54.9, 14.75, 22.5], [45.3, 49.6, 16.9, 22.6], [45.3, 46.6, 13.7, 16.9]];
const TSCHECHIEN: Box[] = [[48.75, 50.5, 14.3, 18.1], [49.4, 50.4, 12.6, 14.3]];
/** Altstädte des Balkans mit vorkragenden weißen Obergeschossen */
const BALKAN: Box[] = [[42.145, 42.155, 24.745, 24.76], [43.075, 43.09, 25.63, 25.66], [41.83, 41.845, 23.48, 23.495], [42.63, 42.645, 24.35, 24.365], [41.52, 41.53, 23.385, 23.4], [42.655, 42.662, 27.725, 27.738], [41.108, 41.118, 20.79, 20.8], [40.7, 40.71, 19.94, 19.955], [40.07, 40.08, 20.13, 20.145], [43.335, 43.342, 17.81, 17.818], [43.857, 43.862, 18.425, 18.436]];
/** Unter den Linden mit Pariser Platz und Museumsinsel: große Steinbauten statt Wohnblöcke */
/** Deutschland neben den Niederlanden: Groningen, Emmen und Enschede bleiben niederländisch */
const WESTEN: Box[] = [[51.2, 51.87, 6.1, 11], [51.87, 52.1, 6.75, 7.05], [51.87, 54.2, 7.05, 11]];
/** Im Krieg zerstörte oder nie fachwerkreiche Innenstädte: dort steht nur noch hier und da ein Fachwerkhaus */
const WENIG_FACHWERK: Box[] = [[50.9, 50.97, 6.9, 7.02], [51.2, 51.62, 6.7, 7.6], [50.09, 50.13, 8.64, 8.72], [51.29, 51.34, 9.46, 9.53], [52.14, 52.165, 9.93, 9.97], [52.25, 52.28, 10.5, 10.55], [52.36, 52.39, 9.71, 9.76], [49.44, 49.465, 11.055, 11.095], [48.76, 48.8, 9.15, 9.2], [49.135, 49.15, 9.21, 9.23], [48.885, 48.9, 8.69, 8.715], [49.785, 49.8, 9.92, 9.945], [49.99, 50.01, 8.26, 8.285], [49.865, 49.88, 8.645, 8.665], [49.48, 49.495, 8.455, 8.48], [47.985, 48, 7.84, 7.86], [52.12, 52.14, 11.62, 11.65], [51.3, 51.4, 12.3, 12.45]];
/** Die Gegenden des Fachwerks. Die Kästen überdecken sich nicht: Was eine Regel mit ihrem Anteil übergeht, bekäme sonst die nächste, und aus 70 % würden 91 */
const FACHWERK: [string, Box[]][] = [
  ['fachwerk_elsass', [[47.4, 48.2, 6.8, 7.58], [48.2, 48.7, 6.8, 7.8], [48.7, 49.05, 6.8, 8.15], [47.5, 50.1, -.6, 5]]],
  ['fachwerk_schiefer', [[50.6, 51.3, 6.2, 8.1], [49.8, 50.35, 6.4, 7.5], [51.72, 51.9, 10.2, 10.6]]],
  ['fachwerk_hessen', [[49.85, 50.6, 7.5, 9.95], [50.6, 51.3, 8.1, 9.95], [49.05, 49.85, 7.4, 8.5]]],
  ['fachwerk_trauf', [[51.3, 53.2, 7.5, 13]]],
  ['fachwerk', [[47.6, 48.3, 7.58, 10.2], [48.3, 48.7, 7.8, 11.8], [48.7, 49.05, 8.15, 11.8], [49.05, 49.85, 8.5, 11.8], [49.85, 51.3, 9.95, 11.8]]],
];
const LINDEN: Box = [52.5065, 52.5235, 13.372, 13.405];
/** Innenstädte: Rechteck, Spielart, Anteil der Neubauten dazwischen */
const KERNE: [Box, string, number][] = [
  /* Berlin */ [[52.47, 52.56, 13.28, 13.48], 'gruenderzeit', .45], /* Hamburg */ [[53.535, 53.595, 9.93, 10.05], 'gruenderzeit_nord', .35], /* Bremen */ [[53.06, 53.095, 8.78, 8.85], 'gruenderzeit_nord', .35], /* Hannover */ [[52.355, 52.395, 9.71, 9.77], 'gruenderzeit_nord', .55],
  /* Leipzig */ [[51.32, 51.36, 12.34, 12.41], 'gruenderzeit', .25], /* Dresden */ [[51.035, 51.075, 13.715, 13.78], 'gruenderzeit', .5], /* Köln */ [[50.92, 50.96, 6.925, 6.98], 'gruenderzeit', .6], /* München */ [[48.115, 48.17, 11.53, 11.605], 'gruenderzeit', .3],
  /* Wien */ [[48.18, 48.235, 16.33, 16.405], 'gruenderzeit', .2], /* Zürich */ [[47.36, 47.395, 8.515, 8.555], 'gruenderzeit', .3], /* Basel */ [[47.545, 47.57, 7.575, 7.61], 'gruenderzeit', .35],
  /* Prag */ [[50.06, 50.11, 14.38, 14.48], 'gruenderzeit_cz', .12], /* Budapest */ [[47.475, 47.525, 19.02, 19.095], 'gruenderzeit_hu', .15], /* Pressburg */ [[48.135, 48.16, 17.09, 17.13], 'gruenderzeit_int', .35], /* Laibach */ [[46.043, 46.06, 14.495, 14.515], 'gruenderzeit_int', .3], /* Zagreb */ [[45.8, 45.82, 15.955, 15.995], 'gruenderzeit_int', .2]];
/** Kennt die Karte die Höhe nicht, wird es Blockhöhe. Buden unter 120 m² bleiben niedrig */
const BLOCK = { f: [120, 1e9] as Von, nurOffen: true, setze: [16.5, 22] as Von };
/** Geschlossene Großstadtblöcke. nord: Klinker an der Küste, alt: barocke Altstadtkerne, neu: Nachkriegsbauten dazwischen */
const gruender = (fuer: string): Regel[] => [
  { fuer, kit: 'gruenderzeit_linden', wo: [LINDEN], h: [9, 40], ...BLOCK, setze: [18, 22.5], anteil: .85 },
  ...([['gruenderzeit_alt_cz', [50.078, 50.095, 14.395, 14.43]], ['gruenderzeit_alt', [48.2, 48.217, 16.36, 16.38]], ['gruenderzeit_alt_hu', [47.487, 47.51, 19.025, 19.058]]] as [string, Box][])/* Die Karte zählt in den Altstädten Dach und Türmchen zur Höhe mit: über 18 m wird die Wand auf vier Geschosse gesetzt, das Dach kommt obendrauf */ .flatMap(([kit, b]): Regel[] => [{ fuer, kit, wo: [b], h: [7, 18], f: [60, 1e9], nurOffen: true, setze: [12, 17], anteil: .92 }, { fuer, kit, wo: [b], h: [18, 28], f: [60, 1e9], setze: [15, 16] }]),
  ...KERNE.flatMap(([b, kit, neu]): Regel[] => [{ fuer, kit: 'gruenderzeit_neu', wo: [b], h: [9, 40], city: [.12, 1], ...BLOCK, anteil: neu }, { fuer, kit, wo: [b], h: [9, 40], city: [.12, 1], ...BLOCK }, { fuer, kit: 'gruenderzeit_neu', wo: [b], h: [0, 9], city: [.12, 1] }]),
  { fuer, kit: 'gruenderzeit_neu', h: [11.5, 40], city: [.42, 1], anteil: .2 }, { fuer, kit: 'gruenderzeit_neu', h: [26, 40] },
  { fuer, kit: 'gruenderzeit_nord', wo: [[52.2, 54.2, 8.3, 10.9]], h: [11.5, 40], city: [.42, 1] }, { fuer, kit: 'gruenderzeit_cz', wo: TSCHECHIEN, h: [11.5, 40], city: [.42, 1] }, { fuer, kit: 'gruenderzeit_hu', wo: [[45.8, 48.1, 16.6, 22.5]], h: [11.5, 40], city: [.42, 1] }, { fuer, kit: 'gruenderzeit_int', wo: OSTMITTE, h: [11.5, 40], city: [.42, 1] }, { fuer, kit: 'gruenderzeit', h: [11.5, 40], city: [.42, 1] }];

/** Finnland ohne Åland */
const FINNLAND: Box[] = [[59.7, 65.8, 20.7, 31.6], [65.8, 70.1, 23.7, 30.1]];

/** Gegenden, in denen hohe Häuser am Meer Strandblöcke sind. Ausgenommen der Nordosten und die Pazifikküste Nordamerikas: Backsteinhäuser an kaltem Hafenwasser */
const STRANDGEGEND = ['lateinamerika', 'kykladen', 'kykladen_stadt', 'wueste', 'afrika', 'tropen', 'nordamerika', 'suedasien', 'suedostasien', 'welt'], KEIN_STRAND: Box[] = [[36, 72, -90, -50], [36, 72, -170, -110], [50, 72, -11, 60]];
/** Diese Bausätze sind niedrige Bauweisen, Altstadt oder Dorf. Ab acht Geschossen wäre das nie das richtige Haus */
const NUR_NIEDRIG = /_dorf|_land$|kolonial|_brasil$|_boca$|_mexiko$|_quito$|_minas$|^lateinamerika(_br)?$|_kap$|_bokaap$|_sanjuan$|^nordamerika(_aus|_sf|_main)?$|^tropen(_palm|_pazifik)?$|_pueblo|_weiss|_amalfi|_ligurien|_provence|_toskana|^mittelmeer_stein$|^kykladen_stein$|_medina$|^anden|^kykladen$|^welt(_kalt|_warm|_flach)?$|^fachwerk|_alt$|_hoian$|_bali$|^gewerbe_(hof|markt)$|^gewerbe$/;
/** Von oben nach unten: die erste Zeile, die passt und deren Bausatz da ist, gilt */
export const REGELN: Regel[] = [
  // ---- Hochhauszeile am Meer (Copacabana, Miami, Tel Aviv, Benidorm), überall wo es warm ist, auch auf hochgeladenen Strecken: helle Wohn- und Hotelblöcke mit Balkonen. An der Riviera und in Barcelona sind sieben Geschosse noch Altbau
  /* Brasiliens Strandblöcke (Copacabana, Ipanema, Recife): eigene Spielart, steht vor dem allgemeinen Strandblock */ { fuer: '*', nur: ['lateinamerika'], kit: 'hochhaus_strand_br', wo: BRASILIEN, h: [24, 60], ufer: [0, 299] },
  { fuer: '*', nur: STRANDGEGEND, kit: 'hochhaus_strand', h: [24, 60], ufer: [0, 299], nicht: KEIN_STRAND }, { fuer: '*', nur: ['mittelmeer'], kit: 'hochhaus_strand', h: [27, 60], ufer: [0, 299] },
  // ---- Bund in Shanghai: europäischer Stein der 1920er, auch wo die Häuser zehn Geschosse haben (steht vor den Hochhäusern)
  { fuer: '*', nur: ['ostasien'], kit: 'gruenderzeit_int', wo: BUND, h: [12, 60] },
  // ---- Korea: weiße Wohnscheiben mit Nummer statt Bürotürmen; Türme über 110 m und die Altstadt von Seoul bleiben Hochhäuser
  { fuer: '*', nur: ['ostasien'], kit: 'korea_apt', wo: [KOREA], nicht: KOREA_ORTE.mitte, h: [24, 110], f: [180, 1e9], anteil: .88 },
  // ---- überall
  { fuer: '*', kit: 'hochhaus', h: [40, 999], ausser: ['osteuropa'] }, { fuer: '*', kit: 'hochhaus', h: [30, 40], com: true, city: [.45, 1], anteil: .7, nicht: ZENTREN },
  { fuer: '*', kit: 'gewerbe_hof', f: [900, 3000], kurz: [14, 999], h: [0, 9], city: [0, .12], hof: false, setze: [4.5, 6.5], nurOffen: true },
  { fuer: '*', kit: 'gewerbe_markt', f: [900, 1e9], kurz: [14, 999], h: [0, 12], com: true, city: [0, .5], hof: false, anteil: .55, setze: [5, 7], nurOffen: true },
  { fuer: '*', kit: 'gewerbe_alt', f: [2500, 1e9], kurz: [14, 999], h: [0, 16], city: [.35, .75], hof: false, anteil: .33, setze: [9, 12], nurOffen: true },
  { fuer: '*', kit: 'gewerbe', f: [1200, 1e9], kurz: [16, 999], h: [0, 16], city: [0, .6], hof: false, setze: [7, 11], nurOffen: true },
  { fuer: '*', kit: 'alpen_stadt', wo: ALPEN_STAEDTE, h: [7.5, 25], city: [.35, 1] },
  // ---- Japan
  /* Yanaka Ginza: die Kachel richtet sich nach ihrer Mitte und zählt den Westteil der Gasse zu Tokio statt zu den alten Vierteln. Darum steht die Regel bei beiden */ { fuer: 'japan', kit: 'japan_ginza', wo: LADENVIERTEL.yanaka, weg: [0, 18], h: [0, 17], f: [0, 1500], setze: [5.4, 6.4] },
  { fuer: 'japan', kit: 'japan_city', wo: ZENTREN, h: [5, 40], nurOffen: true, /* sechs bis zwölf Geschosse */ setze: [21, 38] }, { fuer: 'japan', kit: 'japan_city', h: [10.5, 40], city: [.45, 1], com: true, nurOffen: true, setze: [12, 24] }, { fuer: 'japan', kit: 'japan_city', h: [16, 40], city: [.6, 1], anteil: .5 },
  { fuer: 'japan', kit: 'japan_haus', h: [0, NIEDRIG], f: [0, 170], lang: [0, 17], setze: [5.4, 9.5], /* keine Holzhäuser an der Kreuzung von Shibuya */ nicht: ZENTREN },
  /* Wohngassen in Tokio: die Karte kennt dort fast keine Höhen, geschätzt wären es 11 m und damit nie ein Wohnhaus. Kleine Grundrisse außerhalb der Zentren werden zur Hälfte Wohnhäuser; Nakamise bleibt Ladenstraße */ { fuer: 'japan', kit: 'japan_haus', h: [0, NIEDRIG], f: [0, 110], lang: [0, 14], nurOffen: true, anteil: .5, nicht: [...ZENTREN, [35.709, 35.716, 139.793, 139.799]], setze: [5.4, 9.5] },
  /* Yanaka Ginza: nur die Häuser direkt an der Einkaufsgasse, die Wohngassen dahinter behalten ihre Bausätze */ { fuer: 'machiya', kit: 'japan_ginza', wo: LADENVIERTEL.yanaka, weg: [0, 18], h: [0, 17], f: [0, 1500], setze: [5.4, 6.4] },
  { fuer: 'machiya', kit: 'machiya_mauer', kurz: [0, 2.2], lang: [6, 999], setze: [2.3, 2.3] },
  { fuer: 'machiya', kit: 'machiya_kura', f: [25, 70], form: [1, 1.6], h: [0, 7.5], weg: [16, 999], anteil: .17, setze: [4.6, 6] },
  { fuer: 'machiya', kit: 'machiya', h: [0, 7.9], f: [0, 650], setze: [5, 7.2] }, { fuer: 'machiya', kit: 'machiya', h: [7.9, 9.5], f: [0, 650], setze: [5.6, 7.2], anteil: .96 }, { fuer: 'machiya', kit: 'japan_haus', h: [0, 9], f: [0, 220], lang: [0, 20], setze: [5.4, 9] }, { fuer: 'machiya', kit: 'japan' },
  // ---- Ostasien: die alten Sätze nur für niedrige Häuser
  { fuer: 'ostasien', kit: 'ostasien_jiufen', wo: [[25, 25.16, 121.8, 121.9]], h: [0, 9.2] }, /* Hongkong und Macau: eigener Satz statt Taiwan */ { fuer: 'ostasien', kit: 'ostasien_hongkong', wo: [[22.1, 22.6, 113.5, 114.5]] },
  { fuer: 'ostasien', kit: 'ostasien_taiwan', wo: TAIWAN }, /* Hanok nur in den alten Vierteln (Bukchon, Jeonju, Gyeongju, Hahoe) und auf dem Land, nicht jede Garage in Busan */ { fuer: 'ostasien', kit: 'ostasien_hanok', wo: [[37.572, 37.59, 126.968, 126.993], [35.81, 35.82, 127.146, 127.158], [35.828, 35.843, 129.205, 129.222], [36.535, 36.542, 128.51, 128.522]], h: [0, 5.6], f: [0, 500], setze: [3.1, 3.1] }, { fuer: 'ostasien', kit: 'ostasien_hanok', wo: [KOREA], h: [0, 4.6], f: [0, 260], city: [0, .15] }, /* Korea: Hangviertel, Läden mit Schildern, sonst Villa-Häuser (3 bis 6 Geschosse); ostasien_korea nur noch für den Rest */ { fuer: 'ostasien', kit: 'korea_hang', wo: KOREA_ORTE.hang, h: [0, 10], f: [0, 260], com: false, anteil: .75 }, { fuer: 'ostasien', kit: 'korea_laden', wo: [KOREA], com: true, h: [0, 40], f: [0, 1400] }, { fuer: 'ostasien', kit: 'korea_laden', wo: [KOREA], city: [.5, 1], weg: [0, 14], h: [0, 40], f: [0, 1400], anteil: .6 }, /* ab sieben Geschossen Geschäftshaus statt Villa */ { fuer: 'ostasien', kit: 'korea_laden', wo: [KOREA], h: [21, 40], f: [0, 1800] }, { fuer: 'ostasien', kit: 'korea_villa', wo: [KOREA], h: [0, 21], f: [0, 1800] },
  /* Auffangzeile: passt der Hochhaus-Satz nicht mehr in die Kachel, käme sonst der allgemeine Satz mit chinesischen Schildern */ { fuer: 'ostasien', kit: 'korea_apt', wo: [KOREA], h: [40, 999] }, { fuer: 'ostasien', kit: 'korea_laden', wo: [KOREA] },
  { fuer: 'ostasien', kit: 'ostasien_korea', wo: [KOREA] },
  /* Altstädte in Jiangnan (Suzhou, Zhouzhuang, Tongli, Wuzhen, Xitang, Hongcun, Hefang-Straße): die Karte kennt dort kaum Höhen, geschätzt würden Wohnblöcke daraus */ { fuer: 'ostasien', kit: 'ostasien_jiangnan', wo: [[31.29, 31.338, 120.605, 120.645], [31.112, 31.1225, 120.84, 120.853], [31.155, 31.1675, 120.705, 120.725], [30.738, 30.7545, 120.473, 120.495], [30.94, 30.9525, 120.88, 120.9], [30, 30.0105, 117.978, 117.99], [30.237, 30.2455, 120.158, 120.175]], h: [0, 9], f: [0, 900], setze: [3.4, 6.6], nurOffen: true },
  { fuer: 'ostasien', kit: 'ostasien_jiangnan', wo: [[24, 34, 105, 123]], h: [0, 8], f: [0, 600] }, { fuer: 'ostasien', kit: 'ostasien_hutong', wo: [[34, 44, 97, 126]], h: [0, 7.2], f: [0, 900], setze: [3, 5.6], nurOffen: true },
  // ---- Südostasien
  /* Altstadt von Hanoi: Röhrenhäuser mit offenen Läden */ { fuer: 'suedostasien', kit: 'suedostasien_hanoi', wo: LADENVIERTEL.hanoi, h: [0, 24], f: [0, 900], setze: [7, 17.4] },
  { fuer: 'suedostasien', kit: 'suedostasien_hoian', wo: [[15.86, 15.9, 108.3, 108.35], [19.87, 19.91, 102.12, 102.16]], h: [0, 9], setze: [3.6, 7.2] },
  { fuer: 'suedostasien', kit: 'suedostasien_alt', wo: [[1.27, 1.32, 103.83, 103.87], [5.4, 5.43, 100.32, 100.35], [2.18, 2.21, 102.23, 102.26], [7.87, 7.9, 98.37, 98.4]], h: [0, 13] },
  { fuer: 'suedostasien', kit: 'suedostasien_bali', wo: [[-9, -7.9, 114.4, 115.8]], h: [0, 8] }, { fuer: 'suedostasien', kit: 'suedostasien_dorf', city: [0, .22], h: [0, 6.5], f: [0, 260] },
  { fuer: 'suedostasien', kit: 'suedostasien_th', wo: [[5.6, 20.5, 97.3, 102.3], [14, 18.5, 102.3, 105.6], [10.4, 14.7, 102.3, 106.2]] }, { fuer: 'suedostasien', kit: 'suedostasien_vn', wo: [[8.4, 23.4, 104, 110]] },
  // ---- Südasien: Altstädte, Rajasthan und die Südwestküste bauen eigen, Dörfer niedrig
  { fuer: 'suedasien', kit: 'suedasien_rosa', wo: [[26.905, 26.94, 75.805, 75.845]], h: [0, 16] }, { fuer: 'suedasien', kit: 'suedasien_sandstein', wo: [[26.88, 26.93, 70.88, 70.94]], h: [0, 14] }, { fuer: 'suedasien', kit: 'suedasien_sandstein', wo: [[24.5, 28.2, 69.5, 74.6]], h: [0, 10], anteil: .5 },
  { fuer: 'suedasien', kit: 'suedasien_haveli_la', wo: [[31.572, 31.594, 74.302, 74.332], [23.01, 23.045, 72.575, 72.605]], h: [0, 16] }, { fuer: 'suedasien', kit: 'suedasien_haveli', wo: [[25.28, 25.335, 82.985, 83.02], [28.64, 28.665, 77.215, 77.245], [24.565, 24.595, 73.67, 73.7], [27.165, 27.19, 78, 78.03]], h: [0, 16] },
  { fuer: 'suedasien', kit: 'suedasien_kueste', wo: [[14.9, 15.8, 73.6, 74.3], [8.2, 12.8, 74.8, 77.2], [5.9, 9.9, 79.6, 81.9]], h: [0, 9], anteil: .75 },
  { fuer: 'suedasien', kit: 'suedasien_dorf_blech', wo: [[20.5, 28.2, 88, 97], [5.9, 9.9, 79.6, 81.9], [26.3, 27.4, 82, 88.2]], city: [0, .3], h: [0, 5.5], setze: [2.8, 4] }, { fuer: 'suedasien', kit: 'suedasien_dorf', city: [0, .3], h: [0, 5.5], setze: [2.8, 4] },
  { fuer: 'suedasien', kit: 'suedasien_la', wo: [[5, 19, 72, 88], [20.5, 26.7, 88, 92.7], [23.5, 37, 60.8, 74.5]] },
  // ---- Himalaya
  { fuer: 'himalaya', kit: 'himalaya_bhutan', wo: [[26.6, 28.4, 88.75, 92.2]], h: [0, 22] }, { fuer: 'himalaya', kit: 'himalaya_lodge', wo: [[26.4, 30.4, 80, 88.75], [29, 33.4, 75.5, 81]], h: [0, 11] },
  { fuer: 'himalaya_stadt', kit: 'himalaya_newar', wo: [[27.665, 27.68, 85.415, 85.44], [27.665, 27.682, 85.315, 85.335], [27.698, 27.712, 85.3, 85.316]], h: [0, 11.5] }, { fuer: 'himalaya_stadt', kit: 'himalaya_newar', alt: true, h: [0, 10], anteil: .5 },
  // ---- Karibik und Pazifik
  { fuer: 'tropen', kit: 'tropen_sanjuan', wo: [[18.46, 18.472, -66.125, -66.1], [18.465, 18.482, -69.893, -69.878], [23.125, 23.147, -82.385, -82.345], [21.795, 21.81, -79.995, -79.975]], h: [0, 16] }, { fuer: 'tropen', kit: 'tropen_kolonial', wo: [[12.1, 12.115, -68.945, -68.925], [13.09, 13.105, -59.625, -59.605], [17.74, 17.752, -64.712, -64.698]], h: [0, 14] },
  { fuer: 'tropen', kit: 'tropen_kolonial', wo: [KARIBIK], alt: true, city: [.35, 1], h: [5.6, 13], anteil: .6 }, { fuer: 'tropen', kit: 'tropen_palm', wo: PAZIFIK, city: [0, .12], h: [0, 5.2], f: [0, 140], anteil: .22, setze: [3, 4] }, { fuer: 'tropen', kit: 'tropen_pazifik', wo: PAZIFIK, city: [0, .35], h: [0, 5.2], f: [0, 260], setze: [3, 4.4] },
  { fuer: 'tropen', kit: 'tropen_beton', h: [7.8, 40] }, { fuer: 'tropen', kit: 'tropen_beton', f: [260, 1e9] }, { fuer: 'tropen', kit: 'tropen_beton', city: [.25, 1], anteil: .6 }, { fuer: 'tropen', kit: 'tropen_beton', anteil: .25 },
  // ---- Wüste, Nordafrika, Naher Osten
  // Gizeh: Kairo ist rohe Ziegel zwischen Betonrahmen, fünf bis elf Geschosse. Die Karte nennt dort fast nie eine Höhe
  { fuer: 'wueste', kit: 'wueste', wo: [[29.9, 30.16, 31.13, 31.36]], f: [55, 1500], nurOffen: true, anteil: .88, setze: [16, 34] },
  { fuer: 'wueste', kit: 'nordamerika', wo: [[24, 50, -130, -95]] }, { fuer: 'wueste', kit: 'nordamerika_aus', wo: [[-48, -10, 110, 180]] },
  { fuer: 'wueste', kit: 'wueste_weiss', wo: [[30, 37.6, 8.4, 11.6], [30.5, 33.6, 11.6, 25]] }, { fuer: 'wueste', kit: 'wueste_medina', wo: [[15, 37.4, -18, 8.4]], setze: [3.4, 9.5] },
  { fuer: 'wueste', kit: 'wueste_stein', wo: ISRAEL_ARABIEN }, { fuer: 'wueste', kit: 'wueste_dorf', wo: [[10, 27, 24, 36]], city: [0, .35], h: [0, 9.5], setze: [3.2, 7] },
  // ---- Afrika
  { fuer: 'afrika', kit: 'afrika_bokaap', wo: [[-33.925, -33.918, 18.411, 18.418]], h: [0, 10] }, { fuer: 'afrika', kit: 'afrika_kap', wo: [[-36, -22, 10, 52]], h: [0, 14] },
  { fuer: 'afrika', kit: 'afrika_dorf', f: [0, 45], form: [1, 1.4], city: [0, .2], setze: [2.4, 3.2] }, { fuer: 'afrika', kit: 'afrika_land', city: [0, .22], h: [0, 9], setze: [2.8, 5] }, { fuer: 'afrika', kit: 'afrika_stadt', h: [9, 40] },
  // ---- Großbritannien und Irland
  { fuer: 'london', kit: 'london_laden', com: true, weg: [0, 40], h: [0, 18], f: [0, 900], anteil: .75 },
  { fuer: 'london', kit: 'london_stuck', wo: [[51.483, 51.517, -.22, -.145], [50.81, 50.85, -.2, -.1], [51.88, 51.92, -2.11, -2.04]] }, { fuer: 'london', kit: 'london', wo: [[51.49, 51.56, -.18, -.07], [53.33, 53.36, -6.27, -6.235]] },
  { fuer: 'london', kit: 'london_gelb', wo: [LONDON] }, { fuer: 'london', kit: 'london_rot', wo: [[54.5, 54.7, -6.05, -5.8]] }, { fuer: 'london', kit: 'london_irland', wo: [[51.3, 55.45, -10.8, -5.9]] },
  { fuer: 'london', kit: 'london_schott', wo: [[55.3, 61, -9, 0]] }, { fuer: 'london', kit: 'london_dorf', city: [0, .28], h: [0, 9] }, { fuer: 'london', kit: 'london_rot' },
  // ---- Benelux, Küste bis Dänemark
  /* Rotterdam ist fast ganz nach 1945 gebaut */ { fuer: 'amsterdam', kit: 'amsterdam_neu', wo: [[51.85, 51.98, 4.35, 4.6]], h: [0, 40] },
  { fuer: 'amsterdam', kit: 'amsterdam_lager', wo: [[52.36, 52.39, 4.87, 4.93], [53.53, 53.55, 9.97, 10.01]], h: [11, 25], f: [260, 4000], anteil: .35 },
  ...gruender('amsterdam').map(r => ({ ...r, wo: r.wo ?? WESTEN })), { fuer: 'amsterdam', kit: 'amsterdam_nord_laden', wo: [[54.5, 58, 7.5, 15.2]], com: true, weg: [0, 40], h: [0, 16], anteil: .7 },
  /* In Einkaufsstraßen fehlt das Kennzeichen für Läden oft */ { fuer: 'amsterdam', kit: 'amsterdam_nord_laden', wo: [[54.5, 58, 7.5, 15.2]], city: [.7, 1], weg: [0, 15], h: [0, 16], anteil: .3 },
  { fuer: 'amsterdam', kit: 'amsterdam_nord', wo: [[54.5, 58, 7.5, 15.2]] }, { fuer: 'amsterdam', kit: 'amsterdam_neu', city: [.2, 1], wo: [[52.6, 54.5, 8, 11]], h: [0, 40], f: [300, 1e9] },
  /* Celle und der Süden der Heide: Fachwerk statt Backsteingiebel */ { fuer: 'amsterdam', kit: 'fachwerk_trauf', wo: [[52.6, 53.15, 9.2, 10.95]], alt: true, h: [0, 13], f: [0, 220], lang: [0, 17], anteil: .7 }, { fuer: 'amsterdam', kit: 'fachwerk_trauf', wo: [[52.6, 53.15, 9.2, 10.95]], city: [0, .32], h: [0, 9.5], f: [0, 220], lang: [0, 17], anteil: .16 },
  { fuer: 'amsterdam', kit: 'amsterdam_hanse', wo: [[52.6, 54.8, 7.2, 14.5]], city: [.3, 1], h: [0, 18] }, /* Flandern: gleiche Giebel, niederländische Schilder */ { fuer: 'amsterdam', kit: 'amsterdam_bruegge', wo: [[50.7, 51.35, 2.5, 5.9]], city: [.3, 1], h: [0, 18] }, { fuer: 'amsterdam', kit: 'mitteleuropa', wo: [...WESTEN, [54.2, 54.8, 7.05, 11]] },
  { fuer: 'amsterdam', kit: 'amsterdam_laden', com: true, weg: [0, 40], h: [0, 18], f: [0, 700], anteil: .7 }, { fuer: 'amsterdam', kit: 'amsterdam_laden', city: [.7, 1], weg: [0, 15], h: [0, 18], f: [0, 700], anteil: .3 }, { fuer: 'amsterdam', kit: 'amsterdam_neu', city: [0, .45] },
  // ---- Mitteleuropa: Fachwerk nur an Gassen im Ortskern und einzeln in Dörfern
  ...FACHWERK.flatMap(([kit, wo]): Regel[] => [
    { fuer: 'mitteleuropa', kit, wo, nicht: WENIG_FACHWERK, alt: true, h: [0, 13], f: [0, 220], lang: [0, 17], anteil: .7 }, { fuer: 'mitteleuropa', kit, wo, nicht: WENIG_FACHWERK, city: [0, .32], h: [0, 9.5], f: [0, 220], lang: [0, 17], anteil: .16 },
    ...WENIG_FACHWERK.filter(([a, b, c, d]) => wo.some(w => (a + b) / 2 >= w[0] && (a + b) / 2 <= w[1] && (c + d) / 2 >= w[2] && (c + d) / 2 <= w[3])).map((k): Regel => ({ fuer: 'mitteleuropa', kit, wo: [k], alt: true, h: [0, 13], f: [0, 220], lang: [0, 17], anteil: .12 }))]),
  /* Talorte der französischen Alpen unter der Höhengrenze der Alpen-Gegend (Le Bourg-d'Oisans, Saint-Jean-de-Maurienne, Sallanches): ab 450 m, nicht die Großstädte */ { fuer: 'mitteleuropa', kit: 'alpen_fr_stadt', wo: ALPEN_FR, nicht: NICHT_FR, h: [9.5, 25], hoch: [450, 9000], city: [0, .75] }, { fuer: 'mitteleuropa', kit: 'alpen_fr', wo: ALPEN_FR, nicht: NICHT_FR, h: [0, 9.5], hoch: [450, 9000], city: [0, .75] },
  { fuer: 'mitteleuropa', kit: 'alpen_markt', wo: OBERLAND, city: [.25, 1], h: [7.5, 14], anteil: .6 }, { fuer: 'mitteleuropa', kit: 'alpen', wo: OBERLAND, city: [0, .45], h: [0, 9.5] },
  { fuer: 'mitteleuropa', kit: 'paris', wo: [[42.5, 51, -4.8, 6]], h: [15, 30], city: [.5, 1] }, { fuer: 'mitteleuropa', kit: 'paris_alt', wo: [[45.5, 51, -4.8, 6]], city: [.4, 1], h: [0, 15] },
  // In Frankreich sehen die Häuser anders aus, nur das Elsass gehört dazu
  ...gruender('mitteleuropa').map(r => ({ ...r, nicht: [...(r.nicht ?? []), [42.3, 49.4, -5, 7]] as Box[] })),
  { fuer: 'mitteleuropa', kit: 'mitteleuropa_neutral', wo: [...OSTMITTE, ...NICHT_DEUTSCH] },
  // ---- Alpen: Holzhäuser nur bis drei Geschosse, darüber das Tiroler Stadthaus
  { fuer: 'alpen', kit: 'mitteleuropa', h: [25, 40] }, { fuer: 'alpen', kit: 'alpen_fr_stadt', wo: ALPEN_FR, nicht: NICHT_FR, h: [9.5, 25] }, { fuer: 'alpen', kit: 'alpen_fr', wo: ALPEN_FR, nicht: NICHT_FR, h: [0, 9.5] },
  // Marktstraße in Oberbayern und im Allgäu (Bad Tölz, Mittenwald, Garmisch, Füssen): breiter Giebel zur Straße, gemalte Rahmen
  { fuer: 'alpen', kit: 'alpen_markt', wo: OBERLAND, city: [.25, 1], h: [7.5, 14], anteil: .6 }, { fuer: 'alpen', kit: 'alpen_markt', wo: ALPEN_DEUTSCH, nicht: ALPEN_WELSCH, city: [.25, 1], h: [7.5, 14], anteil: .35 },
  { fuer: 'alpen', kit: 'alpen_stadt', wo: ALPEN_DEUTSCH, nicht: ALPEN_WELSCH, h: [9.5, 25] }, { fuer: 'alpen', kit: 'alpen_stadt_west', h: [9.5, 25] },
  { fuer: 'alpen', kit: 'alpen', wo: ALPEN_DEUTSCH, nicht: ALPEN_WELSCH }, { fuer: 'alpen', kit: 'alpen_west' },
  // ---- Venedig: Paläste am Kanal, Burano bunt
  { fuer: 'venedig', kit: 'venedig_burano', wo: [[45.48, 45.491, 12.405, 12.424]], h: [3, 9.5], setze: [4.8, 8] }, { fuer: 'venedig', kit: 'venedig_palazzo', h: [9.5, 26], f: [170, 1e9], ufer: [0, 14.5] },
  // ---- Paris
  { fuer: 'paris', kit: 'paris_alt', h: [0, 14.5] }, { fuer: 'paris', kit: 'paris_alt', alt: true, h: [0, 19], anteil: .5 }, { fuer: 'paris', kit: 'paris_brique', f: [500, 1e9], h: [15, 40], anteil: .18 },
  // ---- Mittelmeer
  { fuer: 'mittelmeer', kit: 'mittelmeer_azulejo', wo: PORTUGAL, city: [.3, 1], h: [6, 40] },
  // Gekalkte Dörfer: Ibiza und Ostuni mit flachem Dach, Andalusien, Alentejo und Algarve mit Ziegeln
  { fuer: 'mittelmeer', kit: 'mittelmeer_weiss', wo: [[38.6, 39.15, 1.1, 1.65], [40.6, 40.95, 17.1, 17.75]], h: [0, 13] }, { fuer: 'mittelmeer', kit: 'mittelmeer_pueblo', wo: [[36, 38.2, -7.5, -1.7], [36.9, 39.3, -9, -6.95]], h: [0, 9.5], city: [0, .55] }, { fuer: 'mittelmeer', kit: 'mittelmeer_pueblo', wo: [[36, 38.2, -7.5, -1.7]], alt: true, h: [0, 9.5] },
  { fuer: 'mittelmeer', kit: 'mittelmeer_spanien', wo: SPANIEN, nicht: PORTUGAL, city: [.32, 1] }, { fuer: 'mittelmeer', kit: 'mittelmeer_spanien', wo: SPANIEN, nicht: PORTUGAL, h: [9.5, 40] }, { fuer: 'mittelmeer', kit: 'mittelmeer_ligurien', wo: [[43.7, 44.5, 7.3, 10], [40.5, 40.75, 14.2, 14.8]], h: [0, 18] },
  { fuer: 'mittelmeer', kit: 'mittelmeer_stein', wo: [[42, 45.6, 13.4, 19.6], [43.2, 44.6, 4, 7.2], [39.2, 40, 2.3, 3.5], [42.3, 44, 10.5, 13]], h: [0, 9.5], city: [0, .5], anteil: .65 }, { fuer: 'mittelmeer', kit: 'mittelmeer_dorf', city: [0, .32], h: [0, 9.5] },
  { fuer: 'mittelmeer', kit: 'mittelmeer_flach', wo: [[35, 38.3, -7.5, -1], [36, 41.2, 19.8, 30], [36.5, 38.4, 12, 15.8], [39.8, 41.9, 15.8, 18.6], [35.7, 36.2, 14, 14.7]] },
  // ---- Griechenland und Zypern
  { fuer: 'kykladen', kit: 'kykladen_neoklassisch', wo: [[37.435, 37.452, 24.935, 24.952], [36.61, 36.62, 27.83, 27.842]], h: [0, 13] }, { fuer: 'kykladen', kit: 'kykladen_stadt', h: [10, 40] },
  { fuer: 'kykladen_stadt', kit: 'kykladen_neoklassisch', wo: [[37.968, 37.9775, 23.722, 23.735], [37.56, 37.57, 22.79, 22.805], [35.514, 35.52, 24.012, 24.024], [39.618, 39.628, 19.915, 19.93]], h: [0, 13] }, { fuer: 'kykladen_stadt', kit: 'kykladen_pelion', wo: [[39.2, 39.6, 22.9, 23.4], [39.75, 40.1, 20.55, 21.25]], h: [0, 9.5] },
  { fuer: 'kykladen_stadt', kit: 'kykladen_stein', city: [0, .35], h: [0, 8.5], f: [0, 260] },
  // ---- Norden
  { fuer: 'norden', kit: 'norden_stadt_finnland', wo: FINNLAND, city: [.4, 1], h: [9.5, 40] }, { fuer: 'norden', kit: 'norden_stadt_finnland', wo: FINNLAND, h: [11, 40] },
  { fuer: 'norden', kit: 'norden_brygge', wo: [[60.39, 60.405, 5.31, 5.335], [63.42, 63.435, 10.395, 10.41]], h: [0, 14] }, { fuer: 'norden', kit: 'norden_stadt', city: [.4, 1], h: [9.5, 40] }, { fuer: 'norden', kit: 'norden_stadt', h: [11, 40] },
  { fuer: 'norden', kit: 'norden_kueste', wo: [[64.8, 71.3, 10.5, 31.5], [58.2, 62.5, 4.4, 5.6], [58, 59.2, 11, 11.6]], ufer: [0, 90], h: [0, 7.5], f: [0, 150], anteil: .7, setze: [3.3, 7.2] },
  { fuer: 'norden', kit: 'norden_torv', wo: [[61.3, 62.5, -7.8, -6.2], [60, 70, 5, 14]], city: [0, .08], h: [0, 5.5], f: [0, 120], anteil: .35 }, { fuer: 'norden', kit: 'norden_island', wo: [[63, 67, -25, -13]] }, { fuer: 'norden', kit: 'norden_finnland', wo: FINNLAND }, { fuer: 'norden', kit: 'norden_blech', wo: [[65, 72, 11, 32]] }, { fuer: 'norden', kit: 'norden_schweden', wo: [[59, 65, 12.2, 20.6], [55.2, 59, 11.2, 19.4], [61, 63, 12.2, 13]] },
  // ---- Osteuropa
  { fuer: 'osteuropa', kit: 'osteuropa_balkan', wo: BALKAN, h: [0, 9.5], setze: [5.2, 8.8] }, { fuer: 'osteuropa', kit: 'osteuropa_balkan', wo: [[39.6, 43.9, 19, 28.6]], city: [0, .3], h: [0, 9.5], f: [0, 260], setze: [5.2, 7.8], anteil: .8 }, { fuer: 'osteuropa', kit: 'osteuropa_dorf', h: [0, NIEDRIG], f: [0, 250], setze: [2.8, 5.8] }, ...(['osteuropa_platte_kyr', 'osteuropa_platte'].flatMap((kit, i): Regel[] => { const wo = i ? undefined : KYRILLISCH; return [{ fuer: 'osteuropa', kit, wo, h: [23, 52], com: false }, { fuer: 'osteuropa', kit, wo, h: [11, 40], lang: [28, 999], kurz: [9, 17], hof: false }]; })), { fuer: 'osteuropa', kit: 'hochhaus', h: [40, 999] }, { fuer: 'osteuropa', kit: 'osteuropa_kyr', wo: KYRILLISCH },
  // ---- Nordamerika, Australien, Neuseeland, Hawaii
  /* Sydney: Strandpavillons, Ladenzeilen mit Vordach, Federation- und Art-déco-Blöcke unter roten Ziegeln statt Holzhäusern */ { fuer: 'nordamerika', kit: 'australien_pavillon', wo: SYDNEY.strand, ufer: [0, 160], h: [0, 8], f: [260, 1e9] }, { fuer: 'nordamerika', kit: 'australien_laden', wo: SYDNEY.stadt, com: true, h: [0, 15], f: [0, 1500], weg: [0, 40] },
  { fuer: 'nordamerika', kit: 'australien_haus', wo: SYDNEY.stadt, h: [0, 6.6], f: [0, 420] }, { fuer: 'nordamerika', kit: 'australien_fed', wo: SYDNEY.stadt, h: [0, 13], anteil: .45 }, { fuer: 'nordamerika', kit: 'australien_deco', wo: SYDNEY.stadt, h: [0, 30] },
  /* Bondi: übrige Küste */ { fuer: 'nordamerika', kit: 'australien_laden', wo: AUSKUESTE, ufer: [0, 299], com: true, h: [0, 15], f: [0, 1500], weg: [0, 40] }, { fuer: 'nordamerika', kit: 'australien_haus', wo: AUSKUESTE, ufer: [0, 299], h: [0, 6.6], f: [0, 420], anteil: .8 }, { fuer: 'nordamerika', kit: 'australien_fed', wo: AUSKUESTE, ufer: [0, 299], h: [6, 13], anteil: .5 }, { fuer: 'nordamerika', kit: 'australien_deco', wo: AUSKUESTE, ufer: [0, 299], h: [6, 24] },
  { fuer: 'nordamerika', kit: 'nordamerika_aus', wo: [[-48, -10, 110, 180], [18.5, 22.6, -161, -154.5]], h: [0, 11] },
  { fuer: 'nordamerika', kit: 'nordamerika_stadt', wo: [[40.55, 40.92, -74.1, -73.7], [42.3, 42.41, -71.16, -71], [39.9, 40.05, -75.25, -75.1], [38.85, 38.95, -77.08, -76.95], [41.8, 41.95, -87.72, -87.6]], h: [6.5, 40], weg: [6, 999] },
  { fuer: 'nordamerika', kit: 'nordamerika_main', com: true, city: [.25, 1], h: [0, 16], weg: [0, 60] }, { fuer: 'nordamerika', kit: 'nordamerika_sf', wo: [[36, 51, -125, -121]], city: [.3, 1], h: [5, 18] },
  { fuer: 'nordamerika', kit: 'nordamerika_stadt', h: [10.5, 40], weg: [6, 999] }, { fuer: 'nordamerika', kit: 'nordamerika_main', h: [10.5, 40] }, { fuer: 'nordamerika', kit: 'nordamerika_main', f: [600, 1e9], city: [.3, 1] },
  // ---- Lateinamerika. La Boca: rund um den Caminito alles bunt, im übrigen Hafenviertel die Hälfte
  { fuer: 'lateinamerika', kit: 'lateinamerika_boca', wo: [[-34.643, -34.633, -58.368, -58.357]], h: [0, 9], setze: [4, 7.5], nurOffen: true }, { fuer: 'lateinamerika', kit: 'lateinamerika_boca', wo: [[-34.645, -34.63, -58.37, -58.35]], h: [0, 9], setze: [4, 7.5], nurOffen: true, anteil: .5 },
  { fuer: 'lateinamerika', kit: 'lateinamerika_stadt', wo: [[-34.68, -34.53, -58.5, -58.34], [-34.93, -34.86, -56.22, -56.12]], h: [8, 22], city: [.45, 1] },
  /* Ouro Preto, Paraty, Tiradentes: weiße Wände, farbiges Holz. Steht vor der allgemeinen Altstadt Brasiliens */ { fuer: 'lateinamerika', kit: 'lateinamerika_minas', wo: [[-20.392, -20.378, -43.515, -43.494], [-23.225, -23.21, -44.72, -44.708], [-21.115, -21.105, -44.184, -44.17]], h: [0, 12], setze: [3.6, 7.5], nurOffen: true },
  { fuer: 'lateinamerika', kit: 'lateinamerika_brasil', wo: BRASILIEN_ALT, h: [0, 12], setze: [4, 8.5], nurOffen: true }, { fuer: 'lateinamerika', kit: 'lateinamerika_br_block', wo: BRASILIEN, h: [16, 40] }, { fuer: 'lateinamerika', kit: 'lateinamerika_br', wo: BRASILIEN },
  { fuer: 'lateinamerika', kit: 'lateinamerika_mexiko', wo: MEXIKO_ALT, h: [0, 14], setze: [4.6, 9], nurOffen: true }, { fuer: 'lateinamerika', kit: 'lateinamerika_mexiko', wo: MEXIKO, city: [.3, 1], h: [0, 9], anteil: .7 },
  // Kolonialstädte mit Holzbalkonen: Cartagena, Lima Centro, Altstadt von Montevideo, Antigua Guatemala
  /* Popayán: vier von fünf Häusern weiß */ { fuer: 'lateinamerika', kit: 'lateinamerika_quito', wo: [[2.437, 2.447, -76.611, -76.601]], h: [0, 11.5] },
  { fuer: 'lateinamerika', kit: 'lateinamerika_kolonial', wo: [[10.41, 10.435, -75.56, -75.53], [-12.06, -12.035, -77.05, -77.02], [-34.912, -34.9, -56.22, -56.195], [14.55, 14.565, -90.74, -90.725]], h: [0, 11.5] },
  { fuer: 'lateinamerika', kit: 'lateinamerika_block', h: [16, 40] },
  // ---- Anden (über 2300 m). Farbiger Stuck in Bogotá, Quito, Cuenca; Kalkweiß auf Inkamauer in Cusco, Ayacucho, Potosí, Sucre; Heiliges Tal; Dörfer. Alles Übrige (La Paz, El Alto, Außenviertel) sind Ziegel- und Betonstädte
  { fuer: 'anden', kit: 'anden_mauer', kurz: [0, 2.5], lang: [5, 999] },
  /* Quito, Cuenca: weiße Altstadt. Fehlt der Bausatz noch, greift die Zeile darunter */ { fuer: 'anden', kit: 'lateinamerika_quito', wo: [[-.23, -.21, -78.52, -78.505], [-2.905, -2.89, -79.015, -78.995]], h: [0, 11.5] },
  { fuer: 'anden', kit: 'lateinamerika_kolonial', wo: [[4.59, 4.605, -74.08, -74.065], [-.23, -.21, -78.52, -78.505], [-2.905, -2.89, -79.015, -78.995]], h: [0, 11.5] },
  /* Cusco: Gassen, in denen beide Seiten ganz aus Inkamauer sind (Hatun Rumiyoc, Loreto) */ { fuer: 'anden', kit: 'anden_inka', wo: [[-13.5163, -13.5156, -71.9767, -71.9755], [-13.5184, -13.5171, -71.9780, -71.9771]], h: [0, 11.5], setze: [4.4, 8], nurOffen: true },
  { fuer: 'anden', kit: 'anden', wo: [[-13.527, -13.505, -71.99, -71.965], [-13.17, -13.15, -74.235, -74.215], [-19.6, -19.575, -65.765, -65.745], [-19.055, -19.04, -65.27, -65.25]], h: [0, 11.5], setze: [4.4, 8], nurOffen: true },
  { fuer: 'anden', kit: 'anden_tal', wo: [[-13.45, -13.2, -72.3, -71.8]], h: [0, 9], setze: [3, 6.2], nurOffen: true }, { fuer: 'anden', kit: 'anden_dorf', city: [0, .28], h: [0, 7], setze: [2.7, 5], nurOffen: true },
  { fuer: 'anden', kit: 'lateinamerika_block', h: [16, 40] }, { fuer: 'anden', kit: 'lateinamerika' },
  // ---- alles Übrige
  { fuer: 'welt', kit: 'welt_block', h: [15, 40] }, { fuer: 'welt', kit: 'welt_block', h: [12, 40], f: [500, 1e9] }, { fuer: 'welt', kit: 'welt_kalt', hoch: [2800, 9000] }, { fuer: 'welt', kit: 'welt_warm', wo: [[-30, 30, -180, 180]] },
  { fuer: 'welt', kit: 'welt_kalt', wo: [[55, 84, -180, 180], [-60, -50, -180, 180]] }, { fuer: 'welt', kit: 'welt_kalt', hoch: [1800, 9000] }, { fuer: 'welt', kit: 'welt_dorf', h: [0, NIEDRIG], f: [0, 220], city: [0, .4] }, { fuer: 'welt', kit: 'welt_flach', anteil: .34 },
];
/** Fehlt der Bausatz einer Gegend noch, springen diese ein, danach immer 'welt' */
const ERSATZ: Record<string, string[]> = { kykladen: ['mittelmeer'], kykladen_stadt: ['mittelmeer'], himalaya_stadt: ['suedasien'], gruenderzeit: ['mitteleuropa'], norden: ['welt_kalt'], osteuropa: ['welt'], himalaya: ['welt'], tropen: ['lateinamerika'], suedasien: ['welt'], anden: ['lateinamerika'], machiya: ['japan'], paris: ['mitteleuropa'], venedig: ['mittelmeer'], london: ['amsterdam'], amsterdam: ['mitteleuropa'], alpen: ['mitteleuropa'] };

/** Bekannter Wandstoff: Bausätze derselben Gegend, die ihn können, auch wo die Regeln oben sie nicht vorsehen. Nie der Bausatz einer anderen Baukultur, nur weil dort derselbe Stein vorkommt */
type Stoffregel = { fuer: string; stoff: Wandstoff[]; kit: string; wo?: Box[]; /** hier nicht */ ausser?: Box[]; h?: Von };
const DEUTSCHLAND_NORD: Box[] = [...WESTEN, [51.2, 54.2, 11, 14.7], [54.2, 54.9, 8.3, 14.5]];
const STOFFREGELN: Stoffregel[] = [
  { fuer: 'london', stoff: ['putz'], kit: 'london_irland', wo: [[51.3, 55.45, -10.8, -5.9]] }, { fuer: 'london', stoff: ['putz'], kit: 'london_stuck', h: [6, 40] }, { fuer: 'london', stoff: ['ziegel'], kit: 'london_gelb', wo: [LONDON] }, { fuer: 'london', stoff: ['ziegel'], kit: 'london_rot' },
  /* Steinhäuser: schottische Mietshäuser nur in Schottland. In London ist Stein heller Portlandstein oder Stuck, sonst in England (Bath) helle Steinreihen */ { fuer: 'london', stoff: ['stein'], kit: 'london_stuck', wo: [LONDON] }, { fuer: 'london', stoff: ['stein'], kit: 'london_dorf', h: [0, 8.5], ausser: [LONDON] }, { fuer: 'london', stoff: ['stein'], kit: 'london_schott', h: [8.5, 40], wo: [[55.3, 61, -9, 0]] }, { fuer: 'london', stoff: ['stein'], kit: 'london_stuck', h: [8.5, 40] },
  ...FACHWERK.flatMap(([kit, wo]): Stoffregel[] => ['mitteleuropa', 'amsterdam'].map(fuer => ({ fuer, stoff: ['fachwerk'], kit, wo, h: [0, 17] }))), { fuer: 'amsterdam', stoff: ['fachwerk'], kit: 'fachwerk_trauf', wo: DEUTSCHLAND_NORD, h: [0, 17] }, { fuer: 'mitteleuropa', stoff: ['fachwerk'], kit: 'fachwerk', wo: [[47.3, 51.3, 7.5, 13.9]], h: [0, 17] },
  { fuer: 'mitteleuropa', stoff: ['ziegel'], kit: 'gruenderzeit_nord', wo: DEUTSCHLAND_NORD, h: [9.5, 30] }, { fuer: 'mitteleuropa', stoff: ['stein', 'ziegel'], kit: 'gruenderzeit', wo: [[47, 55, 5.8, 18]], h: [11, 30] },
  { fuer: 'paris', stoff: ['ziegel'], kit: 'paris_brique', h: [12, 40] }, { fuer: 'mittelmeer', stoff: ['stein'], kit: 'mittelmeer_stein', h: [0, 10] }, { fuer: 'osteuropa', stoff: ['holz'], kit: 'osteuropa_dorf', h: [0, 8.5] },
  { fuer: 'norden', stoff: ['putz', 'stein', 'ziegel', 'beton'], kit: 'norden_stadt_finnland', wo: FINNLAND, h: [7, 40] }, { fuer: 'norden', stoff: ['putz', 'stein', 'ziegel', 'beton'], kit: 'norden_stadt', h: [7, 40] },
  { fuer: 'nordamerika', stoff: ['ziegel', 'stein'], kit: 'nordamerika_stadt', h: [6, 40] }, { fuer: 'nordamerika', stoff: ['holz'], kit: 'nordamerika', h: [0, 11] },
];
/** Diese verkaufen im Erdgeschoss oder sind Hallen: nichts für ein Haus, das die Karte Wohnhaus nennt */
/** Gegenden, in denen ein hoher Museums-, Kirchen- oder Amtsbau in Stein steht, und Gegenden, in denen der Block Lateinamerikas nichts verloren hat */
const STEIN_WEST = /^(nordamerika|london|mitteleuropa|gruenderzeit|osteuropa|paris|amsterdam|norden)/, KUEHL = /^(nordamerika|london|mitteleuropa|gruenderzeit|osteuropa|paris|amsterdam|norden|alpen|japan|machiya|ostasien|fachwerk)/;
const HANDEL = /_laden$|_main$|_markt$|^gewerbe|^japan_city$|^hochhaus$/;
const inBox = (b: Box, lat: number, lon: number) => lat >= b[0] && lat < b[1] && lon >= b[2] && lon < b[3];
/** Einkaufsviertel in Japan (Shibuya, Shinjuku, Ginza, Akihabara, Namba …): Geschäftshäuser Wand an Wand */
export const imZentrum = (lat: number, lon: number) => ZENTREN.some(b => inBox(b, lat, lon));
const im = (v: Von | undefined, x: number) => !v || x >= v[0] && x < v[1];
export type Wahl = { kit: string; /** Wandhöhe, vom Bausatz begrenzt */ h: number };
/** Die Zahl, mit der eine Regel mit Anteil würfelt. Sie hängt am Namen der Regel (Gegend, Bausatz, die wievielte davon) und nicht an ihrem Platz in der Liste: Sonst würfelte jede neue Zeile die halbe Welt neu aus.
 *  Die Regeln vom 28.12.2026 behalten ihre alten Zahlen, neue bekommen eine aus ihrem Namen. Hier nichts ändern oder nachtragen */
const ALTWURF: Record<string, number> = { '*|hochhaus|1': 5, '*|gewerbe_markt|0': 7, '*|gewerbe_alt|0': 8, 'japan|japan_city|2': 13, 'japan|japan_haus|1': 15, 'machiya|machiya_kura|0': 17, 'machiya|machiya|1': 19, 'suedasien|suedasien_sandstein|1': 39, 'suedasien|suedasien_kueste|0': 42, 'himalaya_stadt|himalaya_newar|1': 49, 'tropen|tropen_kolonial|1': 52, 'tropen|tropen_palm|0': 53, 'tropen|tropen_beton|2': 57, 'tropen|tropen_beton|3': 58, 'london|london_laden|0': 70, 'amsterdam|amsterdam_lager|0': 80, 'amsterdam|gruenderzeit_linden|0': 81, 'amsterdam|gruenderzeit_alt_cz|0': 82, 'amsterdam|gruenderzeit_alt|0': 84, 'amsterdam|gruenderzeit_alt_hu|0': 86, 'amsterdam|gruenderzeit_neu|0': 88, 'amsterdam|gruenderzeit_neu|2': 91, 'amsterdam|gruenderzeit_neu|4': 94, 'amsterdam|gruenderzeit_neu|6': 97, 'amsterdam|gruenderzeit_neu|8': 100, 'amsterdam|gruenderzeit_neu|10': 103, 'amsterdam|gruenderzeit_neu|12': 106, 'amsterdam|gruenderzeit_neu|14': 109, 'amsterdam|gruenderzeit_neu|16': 112, 'amsterdam|gruenderzeit_neu|18': 115, 'amsterdam|gruenderzeit_neu|20': 118, 'amsterdam|gruenderzeit_neu|22': 121, 'amsterdam|gruenderzeit_neu|24': 124, 'amsterdam|gruenderzeit_neu|26': 127, 'amsterdam|gruenderzeit_neu|28': 130, 'amsterdam|gruenderzeit_neu|30': 133, 'amsterdam|gruenderzeit_neu|32': 136, 'amsterdam|amsterdam_nord_laden|0': 143, 'amsterdam|amsterdam_nord_laden|1': 144, 'amsterdam|fachwerk_trauf|0': 147, 'amsterdam|fachwerk_trauf|1': 148, 'amsterdam|amsterdam_laden|0': 152, 'amsterdam|amsterdam_laden|1': 153, 'mitteleuropa|fachwerk_elsass|0': 155, 'mitteleuropa|fachwerk_elsass|1': 156, 'mitteleuropa|fachwerk_schiefer|0': 157, 'mitteleuropa|fachwerk_schiefer|1': 158, 'mitteleuropa|fachwerk_schiefer|2': 159, 'mitteleuropa|fachwerk_hessen|0': 160, 'mitteleuropa|fachwerk_hessen|1': 161, 'mitteleuropa|fachwerk_hessen|2': 162, 'mitteleuropa|fachwerk_hessen|3': 163, 'mitteleuropa|fachwerk_hessen|4': 164, 'mitteleuropa|fachwerk_hessen|5': 165, 'mitteleuropa|fachwerk_trauf|0': 166, 'mitteleuropa|fachwerk_trauf|1': 167, 'mitteleuropa|fachwerk_trauf|2': 168, 'mitteleuropa|fachwerk_trauf|3': 169, 'mitteleuropa|fachwerk_trauf|4': 170, 'mitteleuropa|fachwerk_trauf|5': 171, 'mitteleuropa|fachwerk_trauf|6': 172, 'mitteleuropa|fachwerk_trauf|7': 173, 'mitteleuropa|fachwerk|0': 174, 'mitteleuropa|fachwerk|1': 175, 'mitteleuropa|fachwerk|2': 176, 'mitteleuropa|fachwerk|3': 177, 'mitteleuropa|fachwerk|4': 178, 'mitteleuropa|fachwerk|5': 179, 'mitteleuropa|fachwerk|6': 180, 'mitteleuropa|fachwerk|7': 181, 'mitteleuropa|alpen_markt|0': 184, 'mitteleuropa|gruenderzeit_linden|0': 188, 'mitteleuropa|gruenderzeit_alt_cz|0': 189, 'mitteleuropa|gruenderzeit_alt|0': 191, 'mitteleuropa|gruenderzeit_alt_hu|0': 193, 'mitteleuropa|gruenderzeit_neu|0': 195, 'mitteleuropa|gruenderzeit_neu|2': 198, 'mitteleuropa|gruenderzeit_neu|4': 201, 'mitteleuropa|gruenderzeit_neu|6': 204, 'mitteleuropa|gruenderzeit_neu|8': 207, 'mitteleuropa|gruenderzeit_neu|10': 210, 'mitteleuropa|gruenderzeit_neu|12': 213, 'mitteleuropa|gruenderzeit_neu|14': 216, 'mitteleuropa|gruenderzeit_neu|16': 219, 'mitteleuropa|gruenderzeit_neu|18': 222, 'mitteleuropa|gruenderzeit_neu|20': 225, 'mitteleuropa|gruenderzeit_neu|22': 228, 'mitteleuropa|gruenderzeit_neu|24': 231, 'mitteleuropa|gruenderzeit_neu|26': 234, 'mitteleuropa|gruenderzeit_neu|28': 237, 'mitteleuropa|gruenderzeit_neu|30': 240, 'mitteleuropa|gruenderzeit_neu|32': 243, 'alpen|alpen_markt|0': 254, 'alpen|alpen_markt|1': 255, 'paris|paris_alt|1': 263, 'paris|paris_brique|0': 264, 'mittelmeer|mittelmeer_stein|0': 272, 'norden|norden_kueste|0': 285, 'norden|norden_torv|0': 286, 'osteuropa|osteuropa_balkan|1': 292, 'lateinamerika|lateinamerika_boca|1': 308, 'lateinamerika|lateinamerika_mexiko|1': 315, 'welt|welt_flach|0': 335 };
export const WURF: number[] = (() => { const zahl = new Map<string, number>(); return REGELN.map(r => { const k = r.fuer + '|' + r.kit, n = zahl.get(k) ?? 0, name = k + '|' + n; zahl.set(k, n + 1); let h = 7; for (let c = 0; c < name.length; c++) h = (h * 31 + name.charCodeAt(c)) % 9973; return ALTWURF[name] ?? h; }); })();
// NY2: Manhattan, Hoboken und Brooklyn zwischen Heights und Dumbo: nie ein Holzhaus. Eigene kleine Wahl statt Zeilen in REGELN, weil dort die Zeilen für alle Gegenden zuerst greifen und das Holzhaus der Gegend immer als letzter Ausweg anhängt.
/** Rechtecke im schrägen Raster der Insel. haus: ganz Manhattan und die Ziegelviertel gegenüber. glas: Midtown um Times Square, Park Avenue und Rockefeller Center, Finanzviertel, Hudson Yards. loft: SoHo und Tribeca, Meatpacking, Ladies' Mile. turm: Garment District mit seinen steinernen Werkstatttürmen */
export const NEWYORK: Record<'haus' | 'glas' | 'loft' | 'turm', Box[]> = {
  haus: [[40.7, 40.728, -74.02, -73.971], [40.728, 40.76, -74.0125, -73.965], [40.76, 40.79, -74.004, -73.938], [40.79, 40.82, -73.982, -73.928], [40.82, 40.88, -73.962, -73.915], /* Hoboken */ [40.73, 40.76, -74.045, -74.018], /* Brooklyn */ [40.683, 40.706, -74.004, -73.975]],
  glas: [[40.7525, 40.7655, -73.9925, -73.966], [40.7485, 40.7525, -73.985, -73.968], [40.7025, 40.7135, -74.017, -74.004], [40.7515, 40.7568, -74.0065, -73.9975]],
  loft: [[40.7135, 40.7285, -74.0115, -73.9915], [40.7385, 40.7425, -74.0095, -74.003], [40.7365, 40.7465, -73.997, -73.986]],
  turm: [[40.7465, 40.7525, -73.9965, -73.984]],
};
/** Der beste Bausatz zuerst, dahinter Ausweichplätze aus anderen Bildsätzen (auf Stufe 0 sind es nur zwei je Kachel). null: hier gelten die Regeln oben */
function newYork(g: Gebaeude, basis: string, da: Verzeichnis): Wahl[] | null {
  if (basis !== 'nordamerika' || !NEWYORK.haus.some(b => inBox(b, g.lat, g.lon)) || !da.nordamerika_stadt) return null;
  const in_ = (n: 'glas' | 'loft' | 'turm') => NEWYORK[n].some(b => inBox(b, g.lat, g.lon)), u = (g.los * 71.37 + .7) % 1, glas = in_('glas'), loft = in_('loft'), turm = in_('turm'), l: string[] = [];
  /* Museum, Kirche, Amt: Stein statt Glas, niedrig Ziegel */ const ernst = g.turm || !!g.art && WUERDIG.has(g.art); if (ernst) { if (g.h >= 40 && g.art && HOCH_ERLAUBT.has(g.art) && !g.turm) l.push('hochhaus_ny'); else if (g.h >= 25 || g.h >= 13 && g.f > 900) l.push('gruenderzeit_int'); l.push('nordamerika_stadt', 'gruenderzeit_int'); }
  else if (g.h >= 40) l.push(...(u < (g.h >= 130 ? .8 : glas ? .62 : .22) ? ['hochhaus', 'hochhaus_ny'] : ['hochhaus_ny', 'hochhaus']), 'nordamerika_stadt');
  else if (g.h >= 25) l.push(...(loft && u < .5 ? ['nordamerika_loft'] : !glas && !turm && u < .35 ? ['nordamerika_stadt'] : glas && u < .35 ? ['hochhaus'] : []), 'hochhaus_ny', 'nordamerika_stadt');
  /* In Midtown sind auch die Sockel der Schilder und die alten Theaterbauten Stein und Beton */ else if ((glas || turm) && g.h >= 16 && g.f > 260) l.push('hochhaus_ny', 'nordamerika_stadt');
  /* Dicht an der Strecke (High Line zwischen den Häusern) wäre für die Freitreppe kein Platz; eingeschossig ist es ein Laden */ else if (g.weg < 6 || g.h < 6.5 && !g.wohn) l.push(loft ? 'nordamerika_loft' : 'nordamerika_main', 'nordamerika_stadt');
  else l.push(...(loft && u < .7 || turm && u < .4 ? ['nordamerika_loft'] : g.com && !g.wohn && u < .3 ? ['nordamerika_main'] : []), 'nordamerika_stadt');
  const aus: Wahl[] = []; for (const kit of [...l, 'nordamerika_stadt', 'nordamerika_main', ...(ernst ? [] : ['hochhaus_ny'])]) if (da[kit] && !aus.some(o => o.kit === kit)) aus.push({ kit, h: g.park && !g.bekannt ? Math.min(g.h, 6) : g.bekannt ? g.h : Math.max(g.h, 9) });
  return aus;
}
// NY2 Ende
// Korea2: Anfang. Altstadt von Seoul (Bukchon, Samcheong, Insadong, Jongno) und Haeundae in Busan. Eigene kleine Wahl wie bei New York: Die Karte kennt dort fast keine Höhen, geschätzt wurden aus Hanok und Ladenzeilen Wohnscheiben.
/** hanok: Viertel mit [Rechteck, Anteil der kleinen Häuser ohne bekannte Höhe, die Hanok werden]; Anteile nach Straßenfotos geschätzt. mitte: hier steht nie eine Wohnscheibe. busan: Haeundae bis Suyeong. blau: Marine City und Centum City, dort Glastürme schon ab 60 m */
export const KOREA2: { hanok: [Box, number][]; palast: Box[]; mitte: Box; busan: Box; blau: Box[] } = {
  hanok: [[[37.5768, 37.5905, 126.9822, 126.9895], .85], [[37.5765, 37.592, 126.9787, 126.9822], .6], [[37.5725, 37.5768, 126.9868, 126.9915], .7], [[37.5715, 37.5768, 126.9815, 126.9868], .42]],
  /* Gyeongbokgung, Changdeokgung mit Changgyeonggung, Jongmyo, Unhyeongung: Nebenbauten im Palast sind Hallen mit Ziegeldach, nie Mietshäuser mit Läden */ palast: [[37.5759, 37.5832, 126.9742, 126.9793], [37.5776, 37.5845, 126.989, 126.9965], [37.5735, 37.5776, 126.9925, 126.9965], [37.5752, 37.5765, 126.9867, 126.9877]],
  mitte: [37.555, 37.592, 126.965, 127.02], busan: [35.145, 35.18, 129.105, 129.19], blau: [[35.152, 35.1612, 129.138, 129.1535], [35.165, 35.18, 129.12, 129.137]],
};
function korea2(g: Gebaeude, da: Verzeichnis): Wahl[] | null {
  if (da.ostasien_hanok && !g.turm && g.f <= 900 && !(g.bekannt && g.h > 12) && KOREA2.palast.some(b => inBox(b, g.lat, g.lon))) return ['ostasien_hanok', 'korea_villa'].filter(k => da[k]).map(kit => ({ kit, h: g.f > 260 ? 3.9 : 3.1 }));
  const S = inBox(KOREA2.mitte, g.lat, g.lon); if (!S && !inBox(KOREA2.busan, g.lat, g.lon) || !da.korea_laden || g.turm || g.park || g.art && WUERDIG.has(g.art) && (g.art === 'sakral' || g.h < 24)) return null;
  const u = (g.los * 53.17 + .31) % 1, v = (g.los * 17.71 + .13) % 1, laden = g.com || g.city > .5 && g.weg < 14, l: [string, number][] = []; let h = g.h;
  if (S) {
    const viertel = KOREA2.hanok.find(([b]) => inBox(b, g.lat, g.lon)), klein = g.f <= 260 && g.kurz <= 17;
    if (viertel && (g.bekannt ? g.h <= 5.6 && g.f <= 500 : g.h <= 5.6 && g.f <= 500 || klein && u < viertel[1])) l.push(['ostasien_hanok', 3.1]);
    /* Ohne Höhe in der Karte: in den alten Vierteln zwei bis vier Geschosse, sonst bis sechs, erst große Grundrisse sind Bürohäuser */
    if (!g.bekannt) h = g.f < 700 ? Math.min(h, (viertel ? 7 : 10) + (viertel ? 6.5 : 9) * v) : Math.min(h, 45);
    if (h >= 55 && (/* direkt am Weg bleibt das Bürohaus mit Läden und Schildern */ g.weg > 45 && u < (h >= 90 ? .97 : h >= 60 ? .85 : .5) || /* die Glastürme hinter dem Eckturm Dongsipjagak */ inBox([37.574, 37.5765, 126.978, 126.9815], g.lat, g.lon))) l.push(['hochhaus_korea', h]);
    if (h >= 30 || h >= 20 && g.f >= 420) l.push(['korea_buero', h]);
    else l.push([laden ? 'korea_laden' : u < .3 ? 'korea_laden' : 'korea_villa', h]);
  } else {
    /* Haeundae: Glastürme in Blau, dazwischen weiße Wohnscheiben und Hotels; schmale Häuser ohne Höhe sind Fischlokale und Motels, keine Nadeln von 55 m */
    if (!g.bekannt && g.art === 'kultur' && g.f < 900) h = 6.4; /* Pavillons am Strand, etwa das Meeresaquarium */ else if (!g.bekannt && g.f < 420 && h > 21) h = 8 + 13 * v; const blau = KOREA2.blau.some(b => inBox(b, g.lat, g.lon));
    if (h >= 110 || h >= 60 && (blau || u < .4) || h >= 36 && (blau ? u < .6 : u > .55 && /* Strandfront von Haeundae */ g.lat < 35.1625 && g.lon > 129.153)) l.push(['hochhaus_korea', h]);
    if (h < 24) return /* Hang von Dalmaji: bunte Häuser nach den Regeln oben */ h < 10 && KOREA_ORTE.hang.some(b => inBox(b, g.lat, g.lon)) ? null : [...(laden || u < .5 ? ['korea_laden', 'korea_villa'] : ['korea_villa', 'korea_laden'])].filter(k => da[k]).map(kit => ({ kit, h }));
    l.push(['korea_apt', h]);
  }
  for (const k of ['korea_buero', 'korea_laden', 'korea_villa']) if (k !== 'korea_buero' || h >= 24) l.push([k, h]);
  const aus: Wahl[] = []; for (const [kit, hoehe] of l) if (da[kit] && !aus.some(o => o.kit === kit)) aus.push({ kit, h: hoehe }); return aus;
}
// Korea2: Ende
// Salzburg2: Anfang. Altstadt von Salzburg an beiden Ufern (Mirabell, Linzer Gasse, Getreidegasse, Residenz, Kaiviertel, Nonntal). Eigene kleine Wahl wie bei New York: Nach den Regeln oben stehen hier fünf Bausätze aus drei Bildsätzen, und auf Stufe 0 bleiben davon Bauernhäuser mit bunten Läden und Ziegeldächer übrig.
/** Bürgerhäuser an Inn und Salzach: glatter blasser Putz, niedriges dunkles Dach. Nur zwei Bildsätze, darum sieht Stufe 0 dieselben Häuser wie Stufe 1 */
export const SALZBURG: Box = [47.7935, 47.8066, 13.034, 13.0585];
/** Die vier Kacheln, in denen die Altstadt liegt. Rundum gilt dieselbe kleine Wahl: Ein dritter Bildsatz aus den Vororten nähme der Altstadt sonst auf Stufe 0 ihren Platz weg */
const SALZBURG_KACHELN: Box = [47.7836, 47.8133, 13.0298, 13.0738];
function salzburg2(g: Gebaeude, da: Verzeichnis): Wahl[] | null {
  if (!inBox(SALZBURG_KACHELN, g.lat, g.lon) || !da.gruenderzeit_sbg) return null;
  const alt = inBox(SALZBURG, g.lat, g.lon), u = (g.los * 41.93 + .17) % 1, klein = g.f < 70 || !alt && (g.h < 9.5 || g.f < 260) || g.h < 6.5 && g.f < 260 || g.h < 9 && g.f < 240 && g.city < .3, l = klein ? ['mitteleuropa_neutral', 'gruenderzeit_sbg'] : u < (alt ? .07 : .55) && !g.art || g.h >= 25 && !g.turm && !(g.art && WUERDIG.has(g.art)) ? ['gruenderzeit_neu', 'gruenderzeit_sbg', 'mitteleuropa_neutral'] : ['gruenderzeit_sbg', 'mitteleuropa_neutral'];
  /* Ohne Höhe in der Karte: in der Altstadt drei bis fünf Geschosse, Schuppen und Parkbauten bleiben niedrig */ const h = g.bekannt ? g.h : g.park ? Math.min(g.h, 6) : klein || !alt ? g.h : Math.max(g.h, 11 + 5 * ((g.los * 17.71 + .13) % 1));
  return l.filter(k => da[k]).map(kit => ({ kit, h }));
}
// Salzburg2: Ende
// Madrid2: Anfang. Marokko: flache Häuser aus rotem Stampflehm, keine Türme. Über der Medina von Marrakesch steht nur die Koutoubia
/** Der Kasten von wueste_medina in REGELN, und die Altstadt von Marrakesch innerhalb der Stadtmauer */
export const MAGHREB: Box = [15, 37.4, -18, 8.4], MARRAKESCH: Box = [31.612, 31.6445, -8.0005, -7.9715];
/** Haushöhe ohne Angabe in der Karte: ein bis zwei Geschosse und Brüstung. Der Wert für Wüstenstädte (bis 21 m) machte aus 4 bis 6 m breiten Häusern glatte Schäfte. pick: Zufall 0 bis 1 */
export const medinaHoehe = (lat: number, lon: number, bekannt: boolean, pick: number, h: number) => bekannt || !inBox(MAGHREB, lat, lon) || h <= 4 ? h : Math.min(h, 4 + 5 * pick);
function marrakesch(g: Gebaeude, da: Verzeichnis): Wahl[] | null {
  if (!inBox(MARRAKESCH, g.lat, g.lon) || !da.wueste_medina) return null; /* auch mit bekannter Höhe: Hotels und Museen der Altstadt haben höchstens drei Geschosse */ const h = g.bekannt ? Math.max(3.4, Math.min(11.5, g.h)) : medinaHoehe(g.lat, g.lon, false, g.los, Math.max(g.h, 4 + 5 * g.los));
  return ['wueste_medina', 'wueste_dorf'].filter(k => da[k]).map(kit => ({ kit, h }));
}
/** Der Retiro in Madrid. Ohne Angabe in der Karte sind seine Häuser Pavillons und Büchereien (Casa de Vacas), keine Wohnblöcke mit fünf Geschossen */
export const RETIRO: Box = [40.4093, 40.4193, -3.6876, -3.6781];
const imRetiro = (g: Gebaeude): Gebaeude => g.bekannt || g.h <= 6.6 || !inBox(RETIRO, g.lat, g.lon) ? g : { ...g, h: 4.4 + 2.2 * g.los };
// Madrid2: Ende
// Tuerkei: Anfang. Istanbul und die ganze Türkei (scripts/blender/tuerkei.py). Eigene kleine Wahl wie bei New York: Das Land liegt in vier Gegenden (Mittelmeer, Kykladen, Osteuropa, Wüste), und deren Häuser tragen italienische, griechische oder kyrillische Schilder. Alle fünf Spielarten teilen einen Bildsatz, darum stehen auf Stufe 0 dieselben Häuser wie auf Stufe 1
/** Umriss des Landes in Rechtecken, ohne Lesbos, Chios, Samos, Kos, Rhodos, Bulgarien, Georgien, Armenien, Syrien. Schmale Streifen an der Grenze fehlen */
const TUERKEI: Box[] = [[40.75, 41.95, 26.6, 29.3], [41.62, 41.72, 26.5, 26.6], [39.45, 40.75, 26.05, 28.4], [38.65, 39.45, 26.65, 28.4], [38, 38.65, 26.24, 28.4], [37.82, 38, 26.9, 28.4], [37.3, 37.82, 27.1, 28.4], [36.93, 37.3, 27.2, 28.4], [36.69, 36.93, 27.36, 28.4], [36.47, 36.69, 28, 28.4],
  [36, 37.1, 28.4, 36.2], [35.95, 36.65, 35.8, 36.5], [36.85, 37.1, 36.2, 38], [37.1, 39.9, 28.4, 42.3], [37.25, 39.9, 42.3, 44], [39.9, 41.2, 28.4, 43.45], [41.2, 42.15, 28.7, 41.4], [41.2, 41.45, 41.4, 42.9]], KASTELLORIZO: Box = [36.1, 36.16, 29.54, 29.63];
/** Viertel mit eigener Bauweise. stein: Beyoğlu samt Galata, Karaköy und Taksim; Sirkeci und Eminönü; Kadıköy, Alsancak in Izmir, Ulus in Ankara. holz: Sultanahmet, Süleymaniye und Zeyrek, Kuzguncuk, die Holzstädte Anatoliens. balat: Balat und Fener. han: Großer Basar, Ägyptischer Basar mit Tahtakale, Kemeraltı in Izmir, Koza Han in Bursa. bruch: Dörfer aus Naturstein in Kappadokien, Mardin, Alaçatı. weiss: Bodrum, hier gelten die weißen Häuser der Ägäis weiter */
export const TUERKEI_ORTE: Record<'stein' | 'holz' | 'balat' | 'han' | 'bruch' | 'weiss', Box[]> = {
  stein: [[41.0203, 41.046, 28.9655, 28.992], [41.0095, 41.0185, 28.9725, 28.983], [41.0125, 41.0185, 28.964, 28.9725], [40.985, 40.995, 29.022, 29.032], [38.427, 38.443, 27.135, 27.152], [39.938, 39.946, 32.852, 32.862]],
  holz: [[40.999, 41.0095, 28.9695, 28.985], [41.0125, 41.0215, 28.9545, 28.964], [41.0285, 41.0385, 29.024, 29.036], [41.243, 41.256, 32.68, 32.7], [40.165, 40.18, 31.9, 31.93], [39.762, 39.768, 30.518, 30.528], [40.648, 40.656, 35.826, 35.84], [39.935, 39.943, 32.862, 32.87], [36.881, 36.888, 30.701, 30.71], [40.17, 40.18, 29.168, 29.176]],
  balat: [[41.0265, 41.0385, 28.9405, 28.9545]],
  han: [[41.0082, 41.0125, 28.9635, 28.9712], [41.0155, 41.0175, 28.9685, 28.9722], [38.417, 38.423, 27.129, 27.136], [40.183, 40.1855, 29.06, 29.066]],
  bruch: [[38.58, 38.68, 34.78, 34.95], [37.305, 37.32, 40.725, 40.75], [38.275, 38.29, 26.365, 26.385]], weiss: [[36.95, 37.14, 27.2, 27.6]],
};
export const inTuerkei = (lat: number, lon: number) => TUERKEI.some(b => inBox(b, lat, lon)) && !inBox(KASTELLORIZO, lat, lon);
function tuerkei(g: Gebaeude, da: Verzeichnis): Wahl[] | null {
  if (!da.tuerkei_beton || !inTuerkei(g.lat, g.lon)) return null; const in_ = (n: keyof typeof TUERKEI_ORTE) => TUERKEI_ORTE[n].some(b => inBox(b, g.lat, g.lon)); if (in_('weiss') && g.h < 25) return null;
  const u = (g.los * 61.73 + .23) % 1, v = (g.los * 17.71 + .13) % 1, ernst = g.turm || !!g.art && WUERDIG.has(g.art), l: [string, number][] = []; let h = g.h;
  const fest = (a: number, b: number) => { if (!g.bekannt) h = Math.min(Math.max(g.h, a), a + (b - a) * v); };
  /* Hochhäuser in Levent oder Ankara; Wohntürme bis 40 m bleiben Beton mit Balkonen */ if (g.h >= 40 && !g.turm && (!ernst || HOCH_ERLAUBT.has(g.art!))) l.push(['hochhaus', h]);
  /* Hallen am Stadtrand */ else if (!ernst && !g.beiStaette && !g.wohn && !g.hof && g.f >= 1200 && g.kurz >= 16 && g.city < .4 && g.h < 16) l.push(['gewerbe', g.bekannt ? h : 7 + 4 * v]);
  else if (g.h >= 25) l.push(ernst ? ['tuerkei_stein', h] : ['tuerkei_beton', h]);
  else if (in_('han') && g.h < 14 && u < .8) { fest(7.4, 9); l.push(['tuerkei_han', h]); }
  else if (in_('balat') && !ernst) { if (g.h < 14.5 && g.f < 260 && u < .8) { if (u < .56) { fest(8.4, 11); l.push(['tuerkei_balat', h]); } else { fest(6.4, 9.6); l.push(['tuerkei_holz', h]); } } }
  /* Über drei Geschossen ist in Sultanahmet ein Haus aus Stein oder Beton, meist ein Hotel */ else if (in_('holz') && !ernst && (g.bekannt ? g.h < 11.5 : g.f < 420) && u < .74) { fest(6.4, 9.6); l.push(['tuerkei_holz', h]); }
  else if (in_('bruch') && g.h < 10 && !ernst) l.push(['mittelmeer_stein', h]);
  if (!l.length) { const alt = in_('stein'), neben = in_('holz') || in_('balat') || in_('han');
    /* Dörfer und Vorstadthäuser */ if (!ernst && !alt && !neben && g.h < NIEDRIG && g.city < .35 && g.f < 260 && u < .7) l.push(['mittelmeer_dorf_tr', h]);
    else if (alt ? ernst || u < .8 || g.f > 420 : neben ? ernst || u < .5 : ernst && g.h < 25 && g.f < 2500 && u < .5) l.push(['tuerkei_stein', h]);
    /* Große Häuser in Sirkeci und Beyoğlu sind Kontorhäuser und Hans aus Stein (f > 420). Im Kern jeder Stadt steht hier und da ein Haus von 1920 */ else l.push([!ernst && g.city > .75 && g.h < 14 && u > .93 ? 'tuerkei_stein' : 'tuerkei_beton', h]); }
  if (g.stoff === 'holz' && g.h < 13 && !ernst) l.unshift(['tuerkei_holz', h]);
  const aus: Wahl[] = []; for (const [kit, hoehe] of [...l, ['tuerkei_beton', h], ['tuerkei_stein', h]] as [string, number][]) if (da[kit] && !aus.some(o => o.kit === kit)) aus.push({ kit, h: g.park && !g.bekannt ? Math.min(hoehe, 6) : hoehe }); return aus;
}
// Tuerkei: Ende
/** Alle Bausätze, die zu diesem Haus passen, der beste zuerst. basis: Gegend laut kitAt. Jede Regel würfelt mit eigener Zahl, bleibt aber für dasselbe Haus gleich */
export function wahl(g: Gebaeude, basis: string, da: Verzeichnis): Wahl[] {
  if (g.staette) return [];
  /* NY2: */ const ny = newYork(g, basis, da); if (ny) return ny; /* Salzburg2: */ const sb = salzburg2(g, da); if (sb) return sb; /* Tuerkei: */ const tr = tuerkei(g, da); if (tr) return tr; /* Madrid2: */ const mk = marrakesch(g, da); if (mk) return mk; g = imRetiro(g); /* Korea2: */ if (basis === 'ostasien') { const k2 = korea2(g, da); if (k2) return k2; }
  const out: Wahl[] = [], nimm = (kit: string, h: number) => { if (da[kit] && !out.some(o => o.kit === kit)) out.push({ kit, h }); }, form = g.lang / Math.max(.1, g.kurz);
  const durch = (gegend: string) => {
    REGELN.forEach((r, i) => {
      if (r.fuer !== gegend || !da[r.kit] || r.ausser?.includes(basis) || r.nur && !r.nur.includes(basis)) return;
      if (!(r.nurOffen && !g.bekannt) && !im(r.h, g.h)) return;
      if (!im(r.f, g.f) || !im(r.lang, g.lang) || !im(r.kurz, g.kurz) || !im(r.form, form) || !im(r.city, Math.min(.9999, g.city)) || !im(r.hoch, g.hoch) || !im(r.weg, g.weg) || !im(r.ufer, g.ufer) || r.com !== undefined && r.com !== g.com || r.alt && !g.alt || r.hof === false && g.hof) return;
      if (r.wo && !r.wo.some(b => inBox(b, g.lat, g.lon)) || r.nicht?.some(b => inBox(b, g.lat, g.lon))) return;
      if (r.anteil !== undefined && (g.los * 97.13 + WURF[i] * .618) % 1 >= r.anteil) return;
      const s = r.setze; nimm(r.kit, !s || r.nurOffen && g.bekannt ? g.h : g.bekannt ? Math.max(s[0], Math.min(s[1], g.h)) : s[0] + (s[1] - s[0]) * g.los);
    });
  };
  durch('*'); let eigene = 0; for (const b of [basis, ...ERSATZ[basis] ?? [], 'welt']) { durch(b); nimm(b, g.h); eigene ||= out.length; }
  // Tempel, Museum, Amt, Schule, Klinik, Bahnhof und Burg, dazu alles ohne Gewerbeangabe im Tempel- oder Museumsgelände: nie Halle; mit Angabe auch nie Glasturm (Ämter, Schulen und Kliniken ab 40 m dürfen Hochhaus sein). Die Nähe allein lässt Türme stehen
  if (g.art ? WUERDIG.has(g.art) : g.beiStaette) { const ok = (o: Wahl) => !o.kit.startsWith('gewerbe') && (!o.kit.startsWith('hochhaus') || !g.art || g.h >= 40 && HOCH_ERLAUBT.has(g.art)); if (out.some(ok)) { eigene -= out.slice(0, eigene).filter(o => !ok(o)).length; const bleibt = out.filter(ok); out.length = 0; out.push(...bleibt); } }
  /* Im Stadtpark ohne bekannte Höhe: höchstens zwei Geschosse. An 94 Parkbauten bis 500 m² ohne Zweck in der Karte liegt die Mitte der bekannten Höhen bei 4 bis 8 m. Die kleinen sind schon vorher Pavillons (worldanlagen.ts) */ if (g.park && !g.bekannt) for (const o of out) o.h = Math.min(o.h, 6);
  // Rathaus- und Kirchtürme behalten die Bauweise ihrer Gegend, bis ein Turm aus models/typ dort steht
  if (g.turm) return out.filter(o => !o.kit.startsWith('hochhaus'));
  // Ab acht Geschossen nie eine niedrige Bauweise: erst der hohe Bausatz der Gegend, sonst der neutrale Wohnblock
  if (g.h >= 25 && NUR_NIEDRIG.test(out[0]?.kit ?? '')) { const k = out.findIndex((o, i) => i < eigene && !NUR_NIEDRIG.test(o.kit)); if (k > 0) out.unshift(...out.splice(k, 1)); else for (const kit of [...(g.art && WUERDIG.has(g.art) && STEIN_WEST.test(basis) ? ['gruenderzeit_int'] : []), ...(KUEHL.test(basis) ? [] : ['lateinamerika_block']), 'welt_block']) if (da[kit]) { const j = out.findIndex(o => o.kit === kit); if (j >= 0) out.splice(j, 1); out.unshift({ kit, h: g.h }); break; } return out; }
  if (!g.stoff && !g.dach && !g.wohn) return out;
  // Die Karte weiß mehr: unter den Bausätzen dieser Gegend kommt nach vorn, was dazu passt. Hallen und Hochhäuser bleiben, was sie sind
  if (g.h >= 25 || !g.wohn && out[0]?.kit.startsWith('gewerbe')) return out;
  const hier = out.slice(0, eigene), rest = out.slice(eigene), kann = (kit: string) => !!g.stoff && !!da[kit]?.stoffe?.includes(g.stoff);
  if (g.stoff && !kann(hier[0]?.kit)) for (const r of STOFFREGELN) if (r.fuer === basis && r.stoff.includes(g.stoff) && kann(r.kit) && im(r.h, g.h) && (!r.wo || r.wo.some(b => inBox(b, g.lat, g.lon))) && !r.ausser?.some(b => inBox(b, g.lat, g.lon))) { const k = hier.findIndex(o => o.kit === r.kit); hier.splice(k < 0 ? hier.length : k, k < 0 ? 0 : 1); hier.unshift({ kit: r.kit, h: g.h }); break; }
  const note = (w: Wahl) => (kann(w.kit) ? 4 : 0) + (g.dach && da[w.kit].flach === (g.dach === 'flach') ? 2 : 0) - (g.wohn && HANDEL.test(w.kit) ? 5 : 0), zahl = new Map(hier.map((w, i) => [w, note(w) - i * .01]));
  return [...hier.sort((a, b) => zahl.get(b)! - zahl.get(a)!), ...rest.filter(w => !hier.some(q => q.kit === w.kit))];
}

/** Höchstens so viele Bildsätze je Kachel und Grafikstufe: Jeder kostet Download und Speicher. Seltenes weicht auf das aus, was dort schon steht */
export const SAETZE = [2, 3, 3, 4];
/** Entscheidet je Haus. Die Antwort hängt nur an den Häusern der Kachel selbst, nicht daran, welche Kacheln vorher dran waren: Sonst stünden bei jedem Lauf und in jedem Faden andere Häuser da. An sechs Strecken gemessen öffnet das nicht mehr Bildsätze als eine Liste über die ganze Strecke */
export function auswahl(da: Verzeichnis, tier: number) {
  const max = SAETZE[tier] ?? 4;
  /** liste: je Haus die passenden Bausätze und sein Gewicht (nahe Häuser zählen mehr). basis: Gegend, ihr Bildsatz ist immer dabei. Antwort: je Haus die Wahl oder null, wenn es gar keinen Bausatz gibt */
  return (liste: { w: Wahl[]; gewicht: number }[], basis: string): (Wahl | null)[] => {
    const offen = new Set<string>(), want = new Map<string, number>(), zahl = new Map<string, number>(), oben = (m: Map<string, number>) => [...m].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1));
    let sum = 0; for (const l of liste) if (l.w[0]) { const s = da[l.w[0].kit].satz; want.set(s, (want.get(s) ?? 0) + l.gewicht * /* steht nur im Ortskern und prägt ihn: Auf Stufe 0 bliebe sonst kein Platz dafür */ (/^fachwerk/.test(s) ? 2 : s === 'ostasien_hanok' ? 4 : 1)); sum += l.gewicht; }
    /* NY2: Der Bildsatz der Gegend belegt nur dann einen Platz, wenn hier die Hälfte der Häuser ihn überhaupt haben darf (in Manhattan darf es keines) */ if (da[basis] && liste.filter(l => l.w.some(q => q.kit === basis)).length * 2 >= liste.length) offen.add(da[basis].satz);
    for (const [s, n] of oben(want)) if (offen.size === 0 || offen.size < max && (n > 24 && n > sum * .05 || n > 150)) offen.add(s);
    /* Kern N: Einzelne Türme sieht man über die ganze Stadt. Ist noch Platz, bekommen sie den Bildsatz der Hochhäuser, sonst standen am Berliner Tor in Hamburg 87 m hohe Klinkerhäuser mit Giebel. Kern O: auch ein einzelner */ const turm = (l: { w: Wahl[] }) => l.w[0]?.kit === 'hochhaus' && l.w[0].h >= 50; if (offen.size < max && !offen.has('hochhaus') && liste.some(turm)) offen.add('hochhaus');
    /* Kern O: Ist kein Platz mehr, bekommt ein Turm wenigstens ein flaches Dach aus einem offenen Bildsatz statt eines Giebels in 60 m Höhe */ const flachdach = offen.has('hochhaus') ? undefined : Object.keys(da).filter(k => offen.has(da[k].satz) && da[k].flach && !NUR_NIEDRIG.test(k) && !k.startsWith('gewerbe')).sort()[0];
    const aus = liste.map(l => { let t = l.w.find(q => offen.has(da[q.kit].satz)); /* Kern O */ if (t && flachdach && turm(l) && !da[t.kit].flach) t = { kit: l.w.find(q => offen.has(da[q.kit].satz) && da[q.kit].flach && !NUR_NIEDRIG.test(q.kit) && !q.kit.startsWith('gewerbe'))?.kit ?? flachdach, h: l.w[0].h }; if (t) zahl.set(t.kit, (zahl.get(t.kit) ?? 0) + l.gewicht); return t ?? null; }), viel = oben(zahl)[0]?.[0];
    /* Passt nichts von dem, was offen ist, nimmt das Haus, was hier am häufigsten steht */
    return aus.map((t, i) => t ?? (liste[i].w[0] ? viel ? { kit: viel, h: Math.min(liste[i].w[0].h, 30) } : liste[i].w[0] : null));
  };
}

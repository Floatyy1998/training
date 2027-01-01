// Bauweise je Gegend der 3D-Welt: Farben, Dächer, Fenster und übliche Höhen, damit Häuser und Boden zum Ort passen

export type Style = {
  name: string;
  /** Kennung des Fassaden-Bausatzes dieser Gegend. Nordwesteuropa teilt sich in zwei: siehe kitAt */
  kit: string;
  /** Farben der Wände und der Dächer */
  walls: string[]; roofs: string[];
  /** Anteil der Häuser mit Fensterläden, und deren Farben */
  shut: number; shutters: string[];
  /** Farben der Fensterrahmen */
  frames: string[];
  /** Fenster in Metern: Breite, Höhe, Höhe der Brüstung, Abstand von Fenster zu Fenster */
  win: [number, number, number, number];
  /** Heller Rahmen aus Stein oder Holz rund ums Fenster */
  surround: boolean;
  /** Höhe des Dachs als Anteil der Hausbreite, und Überstand in Metern */
  rise: number; over: number;
  /** Anteil kleiner Häuser mit flachem Dach: auf dem Land, in der Stadt */
  flat: [number, number];
  /** Anteil der Häuser aus Ziegel, und der Häuser mit Holz im obersten Geschoss */
  brick: number; wood: number;
  /** Übliche Höhe in Metern, wenn die Karte keine kennt: auf dem Land von, bis, in der Stadt von, bis */
  h: [number, number, number, number];
  /** Anteil der Bürofassaden an größeren Häusern: sonst, im Geschäftsviertel */
  office: [number, number];
  /** Farbe des befestigten Bodens zwischen den Häusern, und wie viel davon in der Stadt befestigt ist */
  ground: string; paved: number;
  /** Anteil der Häuser mit Schornstein */
  chimney: number;
  /** Gassen und Fußwege aus Steinplatten statt Asphalt */
  stone?: boolean;
  /** Ufermauern in der Stadt: Naturstein, Ziegel oder Beton */
  quay?: 'stone' | 'brick' | 'concrete';
  /** Kleine Brücken: gemauerte Bögen aus Stein oder Ziegel, Holzstege oder flache Stege aus Beton mit Geländer */
  bridge?: 'stone' | 'brick' | 'wood' | 'modern';
};

const WHITE = ['#f3f1ea', '#f3f1ea', '#e9e4d8'], CLAY = ['#a9654b', '#b37353', '#9b5b45', '#b97f5e', '#a56a52'];

export const STYLES: Style[] = [
  { name: 'Mitteleuropa', kit: 'mitteleuropa', walls: ['#e2d6c2', '#d9c7a8', '#e6dccb', '#cdb99a', '#d8b89c', '#c9a183', '#e8e0d2', '#bfb5a4', '#d6c3b0', '#c7b7a2', '#e6d8a8', '#efece4'], roofs: ['#8a5a4a', '#74564a', '#4f5966', '#5d6571', '#7b6b5b', '#93665a', '#9a5340'], shut: .35, shutters: ['#56705e', '#6b4a36', '#4c5f78', '#7d3b34', '#3f4a44', '#8b8f86'], frames: [...WHITE, '#3b3e44', '#5a4636'], win: [1.25, 1.45, .95, 3.4], surround: false, rise: .36, over: .55, flat: [0, .05], brick: .05, wood: 0, h: [6.5, 9, 12.5, 19], office: [0, .7], ground: '#8f8d88', paved: .6, chimney: .7 },
  { name: 'Mittelmeer', kit: 'mittelmeer', walls: ['#e3c896', '#d9b377', '#e8d3a6', '#d6a06c', '#cf8f66', '#e2b9a0', '#efe2c6', '#c98a5f', '#e6cfae', '#d4b48a', '#f0e6d2', '#c9785a'], roofs: CLAY, shut: .75, shutters: ['#3f5a44', '#4a3a2c', '#5a6f5c', '#2f4a3a', '#6b4a36', '#7a8f7c'], frames: ['#f3f1ea', '#5a4636', '#e9e4d8'], win: [1, 1.7, .85, 3], surround: false, rise: .2, over: .3, flat: [.05, .1], brick: 0, wood: 0, h: [6, 9.5, 11, 18], office: [0, .5], ground: '#a29e96', paved: .85, chimney: .3, stone: true },
  { name: 'Venedig', kit: 'venedig', walls: ['#d9a06a', '#c9704f', '#e0b98a', '#d98f6e', '#e8cfa0', '#c4634a', '#e3bfa6', '#b9553f', '#efdcb8', '#d6a98a', '#cc8f5a', '#e6c8b4'], roofs: ['#a5613f', '#9a5a3f', '#b06a48', '#8f543c'], shut: .85, shutters: ['#2f4a38', '#3a5744', '#4a3a2c', '#27402f', '#5a4636'], frames: ['#efe9dc', '#5a4636'], win: [.95, 1.85, .8, 2.7], surround: true, rise: .16, over: .25, flat: [0, 0], brick: 0, wood: 0, h: [9, 13, 12, 18], office: [0, 0], ground: '#9b978f', paved: 1, chimney: .45, stone: true },
  { name: 'Kykladen', kit: 'kykladen', walls: ['#f6f5f1', '#f2f1ec', '#faf9f6', '#efeee8', '#f4f0e6'], roofs: ['#e9e8e2', '#dfe0dc'], shut: .7, shutters: ['#2f5f9a', '#3a6fae', '#2a4f86', '#4a86c0', '#6a5a4a'], frames: ['#2f5f9a', '#f3f1ea', '#3a6fae'], win: [.9, 1.25, 1, 3.4], surround: false, rise: .1, over: .2, flat: [.92, .95], brick: 0, wood: 0, h: [3.5, 6.5, 5, 8.5], office: [0, 0], ground: '#b8b4aa', paved: .85, chimney: .15, stone: true },
  { name: 'Alpen', kit: 'alpen', walls: ['#efe9dc', '#e8e0cf', '#f3efe6', '#e3d6bd', '#d9cbb0', '#ece4d4'], roofs: ['#5a4a3f', '#4f4a47', '#6b5a4c', '#575d63', '#7a6654'], shut: .75, shutters: ['#3f5a44', '#6b4a36', '#7d3b34', '#4a3a2c'], frames: ['#5a4636', '#f3f1ea', '#6b4f3a'], win: [1.05, 1.25, 1, 3.2], surround: false, rise: .3, over: 1.1, flat: [0, .02], brick: 0, wood: .65, h: [6.5, 9.5, 9, 14], office: [0, .2], ground: '#8f8d88', paved: .4, chimney: .6 },
  { name: 'Nordwesteuropa', kit: 'amsterdam', walls: ['#e8e4da', '#d9d2c2', '#cfc6b4', '#e6dccb', '#bfb5a4', '#d8d0c0'], roofs: ['#4a4f57', '#555b63', '#5d544f', '#6b4f45', '#3f444b', '#7a5648'], shut: .03, shutters: ['#3f4a44', '#2f3f58'], frames: WHITE, win: [1.1, 1.6, .9, 3.1], surround: false, rise: .34, over: .35, flat: [.02, .1], brick: .6, wood: 0, h: [6, 8.5, 10, 17], office: [.05, .7], ground: '#8a8986', paved: .6, chimney: .9 },
  { name: 'Norden', kit: 'norden', walls: ['#a33a2c', '#b5483a', '#e6c86a', '#efe9dc', '#f3f1ea', '#6f8fa6', '#d9d2c2', '#8f3a2e', '#c9a04a', '#5a6f7c'], roofs: ['#3f444b', '#4a4f57', '#6b4f45', '#8a5a4a', '#2f3338'], shut: 0, shutters: ['#f3f1ea'], frames: ['#f6f5f1'], win: [1.15, 1.35, .95, 3.3], surround: true, rise: .33, over: .45, flat: [0, .1], brick: 0, wood: 0, h: [5.5, 8, 12, 19], office: [0, .6], ground: '#8a8986', paved: .5, chimney: .6 },
  { name: 'Japan', kit: 'japan', walls: ['#e9e6de', '#d9d6cc', '#cfc9bb', '#bdb8ac', '#e3dccb', '#a9a59b', '#f1efe9', '#8d8a84', '#c9bfa8', '#6f6a64', '#d6cfc0', '#b3a893'], roofs: ['#3f444b', '#4a4f57', '#5a5f66', '#35393f', '#6b6f75', '#4f5966', '#5d544f'], shut: 0, shutters: ['#3b3e44'], frames: ['#3b3e44', '#8b8f96', '#5a5f66', '#f3f1ea'], win: [1.6, 1.15, 1, 3.6], surround: false, rise: .2, over: .7, flat: [.3, .65], brick: 0, wood: .08, h: [6, 8.5, 8, 15], office: [.35, .85], ground: '#8b8b8d', paved: 1, chimney: 0 },
  { name: 'Nordamerika', kit: 'nordamerika', walls: ['#e8e6e0', '#d9d6cc', '#c9c2b0', '#a9b3b8', '#8fa0a8', '#d6cfc0', '#b9a98f', '#e6dccb', '#9a8f80', '#c7b7a2', '#7d8a8f'], roofs: ['#4a4f57', '#5d544f', '#3f444b', '#6b5a4c', '#575d63'], shut: .25, shutters: ['#2f3f58', '#3f4a44', '#5a3a28', '#1f2a33'], frames: WHITE, win: [1.05, 1.5, .9, 3.4], surround: false, rise: .25, over: .45, flat: [.03, .6], brick: .3, wood: 0, h: [4.5, 7.5, 10, 22], office: [.4, .85], ground: '#8a8a8c', paved: .7, chimney: .25 },
  { name: 'Tropen', kit: 'tropen', walls: ['#e9e2cf', '#d9cfae', '#cfd8c8', '#e6c9a0', '#b9d0d6', '#efe6d2', '#d6b48a', '#c9c2b0', '#e0a98a', '#a9c4b0'], roofs: ['#8a4a3a', '#6f7478', '#9a5a45', '#5a6f66', '#7a3f33', '#8f8a80'], shut: .15, shutters: ['#5a4636', '#3f5a44'], frames: ['#f3f1ea', '#5a4636', '#3b3e44'], win: [1.1, 1.25, 1, 3.5], surround: false, rise: .18, over: .7, flat: [.25, .6], brick: 0, wood: 0, h: [3.5, 6.5, 6, 14], office: [.2, .6], ground: '#93908a', paved: .6, chimney: 0 },
  { name: 'Wüste', kit: 'wueste', walls: ['#e6d6b4', '#dcc8a0', '#efe7d4', '#d2bb92', '#e9dec4', '#cdb38a', '#f3eee2', '#b56f52', '#a8654a', '#c4b49b', '#bd7d5d'], roofs: ['#d2bb92', '#c4b49b', '#e6d6b4'], shut: 0, shutters: ['#5a4636'], frames: ['#5a4636', '#3b3e44', '#e9e4d8'], win: [.95, 1.15, 1.15, 3.4], surround: false, rise: 0, over: 0, flat: [1, 1], brick: 0, wood: 0, h: [4, 8, 8, 16], office: [.1, .5], ground: '#b3a78f', paved: .7, chimney: 0 },
  { name: 'Welt', kit: 'welt', walls: ['#e2d6c2', '#d9c7a8', '#e6dccb', '#cdb99a', '#e8e0d2', '#bfb5a4', '#d6c3b0', '#c7b7a2', '#d9d6cc'], roofs: ['#8a5a4a', '#74564a', '#4f5966', '#5d6571', '#7b6b5b'], shut: .1, shutters: ['#56705e', '#6b4a36', '#3f4a44'], frames: [...WHITE, '#3b3e44'], win: [1.2, 1.4, .95, 3.4], surround: false, rise: .28, over: .5, flat: [.2, .5], brick: .1, wood: 0, h: [5, 8, 9, 16], office: [.2, .7], ground: '#8f8d88', paved: .6, chimney: .3 },
  { name: 'Ostasien', kit: 'ostasien', walls: ['#d9d6cc', '#cfc9bb', '#e3dccb', '#bdb8ac', '#c9b8a8', '#a9a59b', '#e6ded0', '#b3a08f', '#d6c3b0', '#9a958c'], roofs: ['#5a5f66', '#4a4f57', '#6b5a4c', '#7a4a3c', '#3f444b'], shut: 0, shutters: ['#3b3e44'], frames: ['#8b8f96', '#3b3e44', '#f3f1ea'], win: [1.5, 1.3, .95, 3.5], surround: false, rise: .2, over: .5, flat: [.5, .85], brick: 0, wood: 0, h: [6, 10, 14, 26], office: [.45, .85], ground: '#8d8c8a', paved: 1, chimney: 0 },
  { name: 'Lateinamerika', kit: 'lateinamerika', walls: ['#e8d9b0', '#e6b85a', '#d9785a', '#7fa8c0', '#efe6d2', '#c9d6a0', '#e09a7a', '#f3efe6', '#b56f52', '#8fb5a0', '#d6c3a0', '#c96a5a'], roofs: ['#a9654b', '#9b5b45', '#8f8a80', '#b37353'], shut: .1, shutters: ['#5a4636', '#2f5f9a'], frames: ['#5a4636', '#f3f1ea', '#3b3e44'], win: [1, 1.35, 1, 3.3], surround: false, rise: .18, over: .4, flat: [.6, .8], brick: 0, wood: 0, h: [3.5, 7, 7, 16], office: [.2, .6], ground: '#98958e', paved: .8, chimney: 0 },
  { name: 'Japan, alte Viertel', kit: 'machiya', walls: ['#4a3628', '#5a4030', '#3f2e24', '#6b4a36', '#ece8dc', '#e3dccb', '#c9a878', '#54392b', '#463226'], roofs: ['#4a4f57', '#555b63', '#3f444b', '#5a5f66'], shut: 0, shutters: ['#2f241d'], frames: ['#2f241d', '#3b2c24', '#4a3628'], win: [1.7, 1.2, .9, 3.2], surround: false, rise: .22, over: .9, flat: [0, .1], brick: 0, wood: 0, h: [5.5, 7.5, 6, 9], office: [.1, .6], ground: '#8d8c8a', paved: .9, chimney: 0, stone: true },
  { name: 'Paris', kit: 'paris', walls: ['#e6dcc6', '#dfd3ba', '#ece4d2', '#d6c9ae', '#e9dfca', '#f0e9da'], roofs: ['#6b727a', '#5d646c', '#7a8189', '#4f555c'], shut: .3, shutters: ['#e9e6de', '#8b9096', '#6f7f8f'], frames: WHITE, win: [1.05, 1.9, .65, 2.6], surround: true, rise: .3, over: .15, flat: [0, .05], brick: 0, wood: 0, h: [7, 10, 18, 23], office: [0, .5], ground: '#8f8e8b', paved: 1, chimney: .9, stone: true },
  { name: 'Osteuropa', kit: 'osteuropa', walls: ['#e6d8a8', '#d9c98f', '#e8e0d2', '#cfd8c0', '#e3c6b0', '#d6d0c4', '#bfc6cc', '#efe6c8', '#c9b99a', '#b9b3a8'], roofs: ['#6b6f75', '#5a5f66', '#7a4a3c', '#4f5966', '#8a5a4a', '#575d63'], shut: .05, shutters: ['#56705e', '#6b4a36'], frames: [...WHITE, '#5a4636'], win: [1.2, 1.5, .9, 3.3], surround: false, rise: .3, over: .4, flat: [.05, .45], brick: .12, wood: 0, h: [5, 7.5, 13, 24], office: [.3, .7], ground: '#8c8b88', paved: .6, chimney: .5 },
  { name: 'Südostasien', kit: 'suedostasien', walls: ['#efe6d2', '#e6d0a0', '#cfe0d0', '#b9d6dc', '#e9c9b0', '#f3efe6', '#d9cfae', '#e0b08a', '#c9d6a0', '#d6c3b0'], roofs: ['#8a4a3a', '#9a5a45', '#6f7478', '#7a3f33', '#5a6f66', '#b06a48'], shut: .15, shutters: ['#5a4636', '#3f5a44', '#2f5f7a'], frames: ['#f3f1ea', '#5a4636', '#3b3e44'], win: [1.1, 1.4, .95, 3.2], surround: false, rise: .2, over: .7, flat: [.3, .65], brick: 0, wood: 0, h: [4, 7, 9, 16], office: [.25, .7], ground: '#8f8d89', paved: .9, chimney: 0 },
  { name: 'Südasien', kit: 'suedasien', walls: ['#efe6d2', '#e6c86a', '#e3a0a8', '#8fb8d6', '#f3efe6', '#c9d6a0', '#e0a070', '#d6cfc0', '#b9d0c0', '#e9d9b0', '#c98a6a'], roofs: ['#b9b3a8', '#a9a399', '#c9c2b0'], shut: .05, shutters: ['#5a4636'], frames: ['#5a4636', '#3b3e44', '#f3f1ea'], win: [1, 1.3, 1, 3.3], surround: false, rise: .12, over: .3, flat: [.85, .95], brick: 0, wood: 0, h: [3.5, 7, 8, 16], office: [.2, .6], ground: '#96938c', paved: .8, chimney: 0 },
  { name: 'Afrika', kit: 'afrika', walls: ['#d9c7a0', '#c9a67a', '#e6dccb', '#b98a62', '#efe6d2', '#a9785a', '#d6c3a0', '#cfc6b4', '#c4a484', '#e0cfa8'], roofs: ['#8a8f93', '#7a5a48', '#9a9ea2', '#8f5a45', '#6f7478', '#a3654d'], shut: .03, shutters: ['#5a4636'], frames: ['#5a4636', '#3b3e44', '#e9e4d8'], win: [.95, 1.15, 1.05, 3.5], surround: false, rise: .16, over: .5, flat: [.25, .5], brick: 0, wood: 0, h: [3, 5, 6, 14], office: [.2, .6], ground: '#9a948a', paved: .5, chimney: 0 },
  { name: 'Anden', kit: 'anden', walls: ['#b5705a', '#a8654a', '#c98a6a', '#d9c7a0', '#e6dccb', '#9a5a45', '#bd7d5d', '#efe6d2', '#c4a484'], roofs: ['#8a8f93', '#a9654b', '#9a9ea2', '#8f5a45'], shut: 0, shutters: ['#5a4636'], frames: ['#3b3e44', '#5a4636'], win: [1, 1.2, 1.05, 3.4], surround: false, rise: .14, over: .3, flat: [.6, .8], brick: 0, wood: 0, h: [3.5, 6.5, 5.8, 10.5], office: [.1, .4], ground: '#958f86', paved: .7, chimney: 0 },
  { name: 'Himalaya', kit: 'himalaya', walls: ['#efeae0', '#e6dccb', '#d9c7a8', '#f3efe6', '#b5705a', '#c9a67a'], roofs: ['#7a3f33', '#8a8f93', '#5d544f', '#6b2f2a'], shut: 0, shutters: ['#6b2f2a'], frames: ['#6b2f2a', '#3b2c24', '#7d3b34'], win: [1, 1.25, 1, 3.3], surround: false, rise: .14, over: .6, flat: [.7, .8], brick: 0, wood: 0, h: [4, 8, 7, 13], office: [0, .3], ground: '#94908a', paved: .5, chimney: 0 },
];
// Ufer und Brücken je Gegend. Ohne Angabe: Beton und flache Stege
for (const i of [0, 1, 3, 4, 6, 10, 14, 15, 16, 18, 20, 21]) STYLES[i].quay = 'stone'; for (const i of [2, 5]) STYLES[i].quay = 'brick';
for (const i of [0, 1, 3, 4, 6, 10, 15, 16, 18, 20, 21]) STYLES[i].bridge = 'stone'; for (const i of [2, 5]) STYLES[i].bridge = 'brick'; STYLES[14].bridge = 'wood';
/** Nummer der Bauweise für trockene, heiße Gegenden */
export const DRY = 10;

/** Alte Viertel in Japan mit Holzhäusern: Kyoto, Nara, Yanaka in Tokio, Kamakura, Takayama, Kanazawa, Nikko, Miyajima */
const OLD_JAPAN = [[34.93, 35.08, 135.7, 135.83], [34.66, 34.7, 135.8, 135.86], [35.718, 35.735, 139.758, 139.776], [35.3, 35.34, 139.53, 139.57], [36.13, 36.15, 137.25, 137.27], [36.55, 36.58, 136.64, 136.67], [36.74, 36.76, 139.59, 139.62], [34.28, 34.31, 132.3, 132.34]];

/** Welche Bauweise gilt an diesem Ort? Jede Stelle der Welt bekommt eine. high: Höhe über dem Meer, arid: der Boden ist laut Satellitenbild trocken und rötlich */
export function styleOf(lat: number, lon: number, high = 0, arid = false): number {
  const box = (a0: number, a1: number, o0: number, o1: number) => lat >= a0 && lat < a1 && lon >= o0 && lon < o1;
  if (box(45.39, 45.5, 12.29, 12.44)) return 2;
  if (box(35.8, 38.2, 24, 28.4)) return 3;
  if (OLD_JAPAN.some(b => box(b[0], b[1], b[2], b[3]))) return 14;
  if (box(48.8, 48.91, 2.24, 2.43)) return 15;
  // Hawaii baut wie Nordamerika, auch auf rötlicher Lava
  if (box(18.5, 22.6, -161, -154.5)) return 8;
  if (high > 800 && (box(43.9, 47.9, 5.5, 15.6) || box(42.3, 43.3, -2, 3.2))) return 4;
  if (high > 1500 && box(26.5, 37, 72, 99)) return 21;
  if (high > 2300 && box(-35, 12, -82, -60)) return 20;
  // Nordafrika, Naher Osten, Arabien, Iran
  if (box(10, 37.4, -18, 11.6) && !(lon < 0 && lat > 35.95) || box(12, 34.3, 11.6, 36) || box(12, 38.5, 36, 63)) return DRY;
  if (box(35, 44.7, -10, 36) || high < 500 && (box(44.7, 46.1, 7.5, 13.9) || box(42, 45.6, 13.4, 19.6))) return 1;
  if (box(55.4, 72, 4.5, 28) || box(60.5, 71, 28, 32) || box(60, 84, -75, -10)) return 6;
  // Britische Inseln, Benelux, Niederrhein und die deutsche Küste bis Dänemark. Harz und Weserbergland gehören schon zu Mitteleuropa
  if (box(49.9, 61, -11, 1.9) || /* Flandern */ box(50.75, 51.2, 2.5, 5.9) || box(51.2, 55.4, 1.9, 7.2) || box(52.6, 55.4, 7.2, 11)) return 5;
  if (box(35, 72, -25, 22.5)) return 0;
  if (box(35, 72, 22.5, 60) || box(44, 78, 60, 180) || box(36, 56, 46, 90)) return 16;
  if (box(30, 46, 129.7, 146.5) || box(24, 30, 122.9, 131.5)) return 7;
  if (box(21.8, 25.5, 119.9, 122.2) || box(21.4, 23.4, 109.5, 117.5)) return 12;
  if (box(-11, 23.4, 92, 141)) return 17;
  if (box(18, 49, 97, 135)) return 12;
  if (box(5, 37, 60, 97)) return 18;
  // Karibik samt Bahamas, aber ohne das Festland Mittel- und Südamerikas
  if (box(17, 27, -85, -59) && !(lon < -79.9 && lat > 24.3) || box(11.9, 17, -72.5, -59) || box(10, 11.4, -61.95, -60.4)) return 9;
  // Pazifikinseln, ohne die Osterinsel
  if (box(-28, 12, -180, -125)) return 9;
  // Florida, Golfküste und Südtexas gehören zu den USA, Baja California und Sonora zu Mexiko
  if (box(24.3, 30, -88, -79.9) || box(27.5, 30, -99.4, -88) || box(25.9, 27.5, -98.3, -96.9)) return 8;
  if (lat >= 30 && lon >= -117.2 && lon < -114.8 && lat < 32.535 + (lon + 117.12) * .078 || box(30, 31.3, -114.8, -106.4)) return arid ? DRY : 13;
  if (lon < -30) return lat >= 30 ? arid ? DRY : 8 : 13;
  if (box(-10, 20, 141, 180) || box(-25, -10, 155, 180)) return 9;
  if (box(-48, -10, 110, 180)) return arid ? DRY : 8;
  if (arid) return DRY;
  if (box(-36, 16, -18, 52)) return 19;
  return Math.abs(lat) < 24 ? 9 : 11;
}

/** Welcher Fassaden-Bausatz an diesem Ort gilt. Wie STYLES[style].kit, nur dass Großbritannien und Irland eigene Reihenhäuser bekommen und Kopenhagen die Giebelhäuser von Amsterdam */
export function kitAt(lat: number, lon: number, style = styleOf(lat, lon)): string {
  // Kopenhagen baut wie Amsterdam: schmale hohe Giebelhäuser am Wasser
  if (lat >= 55.55 && lat < 55.8 && lon >= 12.3 && lon < 12.75) return 'amsterdam';
  // Festland, Kreta und Westküste Griechenlands und Zypern: Betonhäuser mit umlaufenden Balkonen und Steindörfer statt italienischer Fronten
  if (style === 1 && (lat >= 34.7 && lat < 41.2 && lon >= 19.3 && lon < 26.4 || lat >= 34.4 && lat < 35.8 && lon >= 32.2 && lon < 34.7) && !(lat > 39.75 && lon < 20.3)) return 'kykladen_stadt';
  // Bulgarien, Rumäniens Süden, Serbien, Nordmazedonien, Kosovo, Bosnien und Innerer Balkan bauen wie Osteuropa, nur die Küsten wie das Mittelmeer
  { const b = (a0: number, a1: number, o0: number, o1: number) => lat >= a0 && lat < a1 && lon >= o0 && lon < o1; if (style === 1 && (b(41.3, 43.7, 22.4, 28.7) || b(43.6, 44.7, 20, 29.7) || b(40.85, 43.7, 20, 22.4) || b(39.65, 42.6, 19.75, 20.6) || b(43.3, 45.2, 17.7, 20))) return 'osteuropa'; }
  // Kathmandutal und Pokhara
  if (lat >= 27.55 && lat < 28.3 && lon >= 83.85 && lon < 85.6 && (style === 18 || style === 21)) return 'himalaya_stadt';
  return style === 5 && lat >= 49.9 && lat < 61 && lon >= -11 && lon < 1.9 ? 'london' : STYLES[style].kit;
}

/** Echte Wüste: Hier bleibt trockener Boden kahl, statt als Steppe Gras zu tragen. Sahara und Arabien, Innerasien, die Küste Perus und die Atacama, Namib, das Innere Australiens, der Südwesten Nordamerikas */
export function desert(lat: number, lon: number): boolean {
  const box = (a0: number, a1: number, o0: number, o1: number) => lat >= a0 && lat < a1 && lon >= o0 && lon < o1;
  return box(15, 34, -17, 62) || box(36, 46, 52, 68) || box(36, 45, 76, 108) || box(-18, -5, -82, -74.4) || box(-28, -18, -72, -68.5) || box(-30, -17, 11, 20) || box(-32, -19, 115, 142) || box(27, 38, -118, -108);
}

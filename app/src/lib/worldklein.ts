// 3D-Welt: Kleinbauten. Hütte, Schuppen, Garage, Unterstand, Pavillon, Marktstand, Kiosk, Toilette, Trafo, Wartehaus, Carport, Scheune, Kapelle statt eines grauen Kastens mit Lamellen.
// WELCHES Teil sagt kleinWahl (Zweck laut Karte, Größe, Umgebung), WORAUS es ist sagt kleidFuer (Weltgegend). Die Formen kommen aus scripts/blender/klein.py (models/klein), alle teilen sich einen Atlas.
// Reine Rechnung ohne three, läuft im Faden der Kacheln. Gezeichnet wird mit worldbauteile3.ts als Stoff „klein“: ein Aufruf je Kachel.
import type { VectorTile } from '@mapbox/vector-tile';
import { weltdatei } from './weltquelle.ts';
import { hole } from './adresse.ts';
import { entpacke } from './entpacken.ts';
import { hexLin, type Kleinart } from './worldangaben.ts';
import { kasten, type Kasten } from './worldtyp.ts';
import type { Gegend } from './worldtypwahl.ts';
import { lageFuer, type Ergebnis, type Lagen, type Umfeld } from './worldbauteile.ts';

type P2 = [number, number];
export type Teilname = 'huette' | 'schuppen' | 'garage' | 'unterstand' | 'pavillon' | 'stand' | 'kiosk' | 'klo' | 'trafo' | 'trafoturm' | 'warte' | 'carport' | 'scheune' | 'kapelle';
type Kopf = { ecken: number; flaechen: number; slots: string[]; zellen: Record<string, [number, number]>; raster: [number, number, number]; teile: Record<string, { nenn: [number, number, number, number]; /** je Stufe: erste Fläche, Zahl, erste Ecke, Zahl, Dreiecke */ stufen: [number, number, number, number, number][] }> };
export type Satz = Kopf & { k: Int16Array; b: Uint8Array; n: Uint8Array };

// ---------- Laden ----------
let SATZ: Promise<Satz | null> = Promise.resolve(null);
export function oeffne(kopf: Kopf, d: ArrayBuffer): Satz { const e = kopf.ecken; return { ...kopf, k: new Int16Array(d, 0, e * 9), b: new Uint8Array(d, e * 18, e * 2), n: new Uint8Array(d, e * 20, kopf.flaechen) }; }
/** Einmal je Faden: base ist die Adresse der App */
export function kleinStart(base: string) {
  const w = weltdatei('models/klein/', base), hol = (f: string) => hole(w + f).then(r => { if (!r.ok) throw new Error(f); return r; });
  SATZ = Promise.all([hol('klein.json').then(r => r.json() as Promise<Kopf>), hol('klein.bin').then(r => r.arrayBuffer()).then(entpacke)]).then(([k, d]) => oeffne(k, d)).catch(() => null);
}
export const kleinSatz = () => SATZ;

// ---------- Umgebung ----------
export type Grund = { wald: boolean; park: boolean; wohnen: boolean; sand: boolean };
/** Was die Karte an einer Stelle der Kachel (u, v von 0 bis 1) als Fläche kennt. Liest erst bei der ersten Frage */
export function grundKarte(vt: VectorTile | null | undefined): (u: number, v: number) => Grund {
  type F = { a: keyof Grund; r: P2[][]; k: [number, number, number, number] }; let l: F[] | null = null;
  const lies = () => { const out: F[] = [], nimm = (name: string, art: (p: Record<string, unknown>) => keyof Grund | null) => { const e = vt?.layers[name]; if (e) for (let i = 0; i < e.length; i++) { const f = e.feature(i), a = f.type === 3 ? art(f.properties) : null; if (!a) continue; const k: F['k'] = [9, 9, -9, -9], r = f.loadGeometry().map(g => g.map(q => { const p: P2 = [q.x / e.extent, q.y / e.extent]; k[0] = Math.min(k[0], p[0]); k[1] = Math.min(k[1], p[1]); k[2] = Math.max(k[2], p[0]); k[3] = Math.max(k[3], p[1]); return p; })); out.push({ a, r, k }); } };
    nimm('landcover', p => p.class === 'wood' ? 'wald' : p.class === 'sand' ? 'sand' : null); nimm('park', () => 'park'); nimm('landcover', p => /^(park|garden|recreation_ground|village_green)$/.test(String(p.subclass)) ? 'park' : null); nimm('landuse', p => /^(residential|suburb|neighbourhood|quarter|commercial|retail|industrial)$/.test(String(p.class)) ? 'wohnen' : null); return out; };
  return (u, v) => { l ??= lies(); const g: Grund = { wald: false, park: false, wohnen: false, sand: false }; for (const f of l) { if (g[f.a] || u < f.k[0] || v < f.k[1] || u > f.k[2] || v > f.k[3]) continue; let c = false; for (const r of f.r) for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > v !== r[j][1] > v && u < (r[j][0] - r[i][0]) * (v - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; if (c) g[f.a] = true; } return g; };
}

// ---------- Wahl ----------
export type Frage = Grund & { /** class der Gebäudekarte */ klasse?: string; /** Vermutung des Hausteils (worldangaben.ts): Strandbude, Pavillon im Park */ art?: Kleinart; /** Grundfläche in m², lange und kurze Seite */ f: number; lang: number; kurz: number; /** Höhe laut Karte */ h?: number; gegend: Gegend; /** Bebauung ringsum, 0 Land bis 1 Innenstadt */ city: number; /** steht für sich */ lose: boolean; /** Abstand zur Strecke */ weg: number; los: number; /** trocken wie eine Wüste */ wueste?: boolean; /** Meter über dem Meer */ hoch?: number };
/** Hier sind kleine Umrisse ohne Angabe meist Wohnhäuser */
const ENG: Partial<Record<Gegend, 1>> = { vietnam: 1, nepal: 1, suedasien: 1, kambodscha: 1, thailand: 1, suedostasien: 1, bali: 1, china: 1, korea: 1, taiwan: 1, westafrika: 1, ostafrika: 1, maghreb: 1, nahost: 1, persien: 1, tuerkei: 1, lateinamerika: 1 };
const CHRISTLICH: Partial<Record<Gegend, 1>> = { skandinavien: 1, britannien: 1, nordseekueste: 1, osteuropa: 1, griechenland: 1, iberien: 1, italien: 1, bayern: 1, frankreich: 1, ungarn: 1, tschechien: 1, mitteleuropa: 1, lateinamerika: 1, nordamerika: 1 };
const MARKT: Partial<Record<Gegend, 1>> = { nahost: 1, maghreb: 1, persien: 1, suedasien: 1, nepal: 1, westafrika: 1, ostafrika: 1, kambodscha: 1, vietnam: 1, thailand: 1, suedostasien: 1, bali: 1 };
/** So groß darf ein Umriss ohne jede Angabe höchstens sein, um ein Nebenbau zu heißen */ export const OHNE_BIS = 24;
/** Lohnt die Frage überhaupt? Spart in dichten Städten die Prüfung jedes Hauses */ export const vielleicht = (klasse: string | undefined, art: Kleinart | undefined, f: number) => art !== undefined || f <= OHNE_BIS || f <= 700 && !!klasse && /^(hut|cabin|allotment_house|beach_hut|cottage|shed|outbuilding|barn|farm_auxiliary|stable|cowshed|sty|boathouse|garages?|carport|shelter|pavilion|roof|canopy|kiosk|guardhouse|ticket_office|toilets|transformer_tower|service|chapel|wayside_shrine|shrine)$/.test(klasse);
/** Welches Teil steht hier? null: kein Kleinbau, es bleibt das Haus der Karte (oder das freie Dach aus worldbauteile.ts) */
export function kleinWahl(q: Frage): Teilname | null {
  const k = q.klasse ?? '', { f, lang, kurz, los } = q, natur = (q.wald || q.park || q.sand || q.city < .12) && !(q.wohnen && !q.wald && !q.park), fast = lang / Math.max(.5, kurz) < 1.4, markt = !!MARKT[q.gegend] || q.wueste;
  if (f < 3 || kurz < 1.1) return null;
  /** offener Bau mit Bank */ const offen = (): Teilname => fast && kurz >= 2.4 ? 'pavillon' : 'unterstand', nebenbau = (): Teilname | null => f < 45 || kurz < 4.4 ? kurz > 6 ? 'scheune' : 'schuppen' : kurz <= 17 && lang <= 45 ? 'scheune' : null;
  if (/^(hut|cabin|allotment_house|beach_hut|cottage)$/.test(k)) return f > 110 || (q.h ?? 0) > 6.5 ? null : f < 9 || kurz < 2.3 ? 'schuppen' : 'huette';
  if (/^(shed|outbuilding)$/.test(k)) return nebenbau();
  if (/^(barn|farm_auxiliary|stable|cowshed|sty|boathouse)$/.test(k)) return kurz >= 3.6 ? kurz <= 17 && lang <= 45 ? 'scheune' : null : 'schuppen';
  if (/^garages?$/.test(k)) return kurz > 9 || lang > 60 ? null : 'garage';
  if (k === 'carport') return f <= 110 ? 'carport' : null;
  if (/^(shelter|pavilion)$/.test(k)) return f > 110 || kurz > 9 ? null : q.weg < 14 && f < 18 && kurz < 2.6 && !q.wald && !q.park && !markt ? 'warte' : offen();
  if (/^(roof|canopy)$/.test(k)) return f > 110 || kurz > 9 ? null : markt && f > 6 && f < 50 && q.art !== undefined && natur ? 'stand' : natur && !(q.wohnen && !q.park) ? offen() : f < 18 && kurz < 2.6 && q.weg < 16 ? 'warte' : 'carport';
  if (/^(kiosk|guardhouse|ticket_office)$/.test(k)) return markt && f < 60 && kurz > 1.8 ? 'stand' : f <= 48 && kurz <= 7 ? 'kiosk' : f <= 110 ? 'huette' : null;
  if (k === 'toilets') return f <= 120 && kurz <= 9 ? f < 7 || kurz < 2 ? 'trafo' : 'klo' : null;
  if (k === 'transformer_tower') return kurz < 6 ? 'trafoturm' : null;
  if (k === 'service') return f < 30 && (q.h ?? 0) > 5.5 ? 'trafoturm' : f < 36 ? 'trafo' : f < 90 && kurz <= 9 ? 'garage' : null;
  if (/^(chapel|wayside_shrine)$/.test(k)) return CHRISTLICH[q.gegend] && f <= (k === 'chapel' ? 14 : 30) && kurz >= 1.4 ? 'kapelle' : null;
  if (k === 'shrine') return q.gegend === 'japan' && f <= 24 && kurz >= 1.4 ? 'kapelle' : null;
  if (/^(retail|commercial|entertainment)$/.test(k)) return q.art !== undefined && natur && f <= 60 ? markt ? 'stand' : f <= 48 ? 'kiosk' : 'huette' : null;
  if (k && q.art === undefined) return null;
  // Ab hier nennt die Karte keinen Zweck
  if (q.art !== undefined) { /* klein, für sich, auf Sand, Platz oder im Park */ if (f > 110 || kurz > 12) return null; /* Dörfer in Schutzgebieten (Aguas Calientes, Sajama): Dort wohnt man auch auf 30 m² */ if (!k && ENG[q.gegend] && q.wohnen && !q.sand && !q.wueste) return null; /* Hochland: Hirtenhütten, keine Buden und Pavillons */ if ((q.hoch ?? 0) > 2200) return f < 9 || kurz < 2.3 ? 'schuppen' : f <= 60 ? 'huette' : null; if (q.sand && !q.wueste) return markt || los < .4 ? 'stand' : 'kiosk'; if (markt) return los < .88 ? 'stand' : f < 40 ? 'huette' : 'unterstand'; if (f > 60) return q.wald || los < .5 ? 'huette' : 'unterstand'; if (natur) return f < 7 ? 'schuppen' : /* Rasthäuschen (Azumaya, Jeongja, Liangting) */ /^(japan|korea|taiwan|china)$/.test(q.gegend) && los < .85 ? offen() : fast && los < .45 ? 'pavillon' : los < .7 ? 'schuppen' : f >= 9 ? 'huette' : 'schuppen'; return 'kiosk'; }
  if (f > OHNE_BIS || (q.h ?? 0) > 4.4 || q.city > .45 || !q.wald && !q.park && (ENG[q.gegend] || q.wueste)) return null;
  if (q.wald || q.park) return f < 6 && !q.wald ? 'trafo' : 'schuppen';
  if (q.wohnen || q.city > .15) return kurz >= 2.3 && f >= 11 ? 'garage' : 'schuppen';
  return 'schuppen';
}

// ---------- Woraus ----------
type Ton = [string, ...string[]]; /** Stoff im Atlas und Farben zur Auswahl */
type Kleid = { wand: Ton; giebel?: Ton; sockel: Ton; dach: Ton; holz: Ton; tuer: Ton; lack: Ton; unter?: Ton; tuch?: Ton; /** gemauerte Bauten: Garage, Toilette, Trafo */ mauer: Ton; /** Neigung des Dachs */ steig: number };
const HOLZ: Ton = ['holz', '#66503b', '#584433', '#776149'], KISTE: Ton = ['bretter', '#66503b', '#54402f', '#776450'];
const K = (o: Partial<Kleid> & Pick<Kleid, 'wand' | 'sockel' | 'dach' | 'mauer'>): Kleid => ({ holz: HOLZ, tuer: KISTE, lack: ['glatt', '#3c5541', '#5e3a2a', '#6b5a45'], steig: .6, ...o });
export const KLEIDER = {
  alpen: K({ wand: ['block', '#6b4a33', '#7d5b40', '#574030'], giebel: ['bretter', '#66482f', '#765439', '#523c2c'], sockel: ['bruch', '#98917f', '#8a857a'], dach: ['schindel', '#81796d', '#6f675c', '#8d8579'], holz: ['holz', '#5c422e', '#6d5038'], tuer: ['bretter', '#5b402c', '#6b4c35'], lack: ['glatt', '#3f5a3c', '#6e2a22', '#5b4230'], mauer: ['putz', '#e2dccd', '#d9d0bb'], steig: .42 }),
  mitte: K({ wand: ['bretter', '#705740', '#5e4a38', '#857a69'], sockel: ['quader', '#a8956f', '#9a8c74'], dach: ['pappe', '#53544f', '#4b4844'], mauer: ['putz', '#d9d1bf', '#cfc4aa', '#dedacd', '#c9c2b2'], steig: .62 }),
  elbe: K({ wand: ['bretter', '#705740', '#5e4a38', '#7a6450'], sockel: ['quader', '#b09a70', '#a18b63'], dach: ['schiefer', '#5f6266', '#56585b'], mauer: ['quader', '#b8a276', '#ad9870'], steig: .7 }),
  nord: K({ wand: ['stuelp', '#82321f', '#82321f', '#b89a5c', '#8d8b84'], sockel: ['bruch', '#8a8884'], dach: ['pappe', '#4b4a48', '#3f4040'], holz: ['holz', '#d3cec1', '#c9c3b4'], tuer: ['bretter', '#d0cabb', '#3f5145'], lack: ['glatt', '#e0dccf', '#d4cfc2'], mauer: ['stuelp', '#82321f', '#cbbf9f'], steig: .7 }),
  insel: K({ wand: ['bruch', '#928a7b', '#857d6e'], giebel: ['bruch', '#928a7b', '#857d6e'], sockel: ['bruch', '#7f786b'], dach: ['schiefer', '#5d6167', '#53575d'], lack: ['glatt', '#38503f', '#2f4256', '#d9d4c6'], mauer: ['bruch', '#978f80', '#8c8373'], steig: .8 }),
  sued: K({ wand: ['bruch', '#b9a98b', '#ab9a7b'], giebel: ['bruch', '#b9a98b', '#ab9a7b'], sockel: ['bruch', '#a39478'], dach: ['hohl', '#a86a4b', '#9c6246', '#b57d5c'], lack: ['glatt', '#4b6b75', '#54694c', '#6b5038'], mauer: ['putz', '#e0d2b4', '#d8c39c', '#e6ddc8'], steig: .36 }),
  aegaeis: K({ wand: ['putz', '#e9e6dd', '#e2ddd0'], giebel: ['putz', '#e9e6dd', '#e2ddd0'], sockel: ['feld', '#a39b8b'], dach: ['hohl', '#a86a4b', '#9c6246'], lack: ['glatt', '#33628a', '#3f7280', '#5a7050'], mauer: ['putz', '#ebe8e0', '#e4dfd2'], steig: .34 }),
  ost: K({ wand: ['bretter', '#7c6a53', '#6a5842', '#8c8272'], giebel: ['stuelp', '#8f7f66', '#6f8a92', '#7e9375'], sockel: ['bruch', '#8f897d'], dach: ['welle', '#8c9092', '#7d5a4a'], lack: ['glatt', '#4d7a8c', '#5f8261', '#d8d3c4'], mauer: ['putz', '#d6ccb4', '#cbbd9d'], steig: .7 }),
  japan: K({ wand: ['bretter', '#4b3f35', '#5d4b3b', '#6d5945'], giebel: ['putz', '#d8d2c3', '#cdc5b2'], sockel: ['beton', '#a5a298'], dach: ['kawara', '#5c6067', '#53565c'], holz: ['holz', '#58453a', '#4a3b30', '#6d5642'], tuer: ['bretter', '#57463a', '#6b5644'], lack: ['glatt', '#5a4636', '#4b3c30'], mauer: ['putz', '#dcd7ca', '#cfc8b7'], steig: .48 }),
  china: K({ wand: ['putz', '#d5cebf', '#c9c1b0'], sockel: ['quader', '#928f88'], dach: ['kawara', '#63645f', '#585a58'], holz: ['holz', '#7a3a2b', '#6a4a35'], tuer: ['bretter', '#743728', '#5f4532'], lack: ['glatt', '#7a3527', '#5c4636'], mauer: ['putz', '#d5cebf', '#c7bfae'], steig: .5 }),
  tropen: K({ wand: ['matte', '#a5865a', '#967a52', '#b29468'], sockel: ['feld', '#8c867b'], dach: ['stroh', '#8a7450', '#7c6847', '#97815b'], holz: ['bambus', '#a5895a', '#8f754b'], tuer: ['bretter', '#7c6145', '#8a6f4f'], lack: ['glatt', '#4c7f7c', '#7a5c3e', '#6f8a55'], tuch: ['tuch', '#b8532f', '#3f7f8c', '#c79a3a'], mauer: ['putz', '#dcd3bf', '#c9d0c4'], steig: .9 }),
  himalaya: K({ wand: ['bruch', '#8f887c', '#a1988a'], giebel: ['bretter', '#6d5946', '#7d6a55'], sockel: ['bruch', '#7f796f'], dach: ['welle', '#6f8596', '#8b8f90', '#5d7a68'], lack: ['glatt', '#2f5d86', '#7a2f28', '#3f6b4c'], tuch: ['tuch', '#8c3a30', '#365f8a', '#c08a2f'], mauer: ['bruch', '#978f82', '#a59c8d'], steig: .5 }),
  indien: K({ wand: ['putz', '#cfb48a', '#c2cdc4', '#d4a97c'], sockel: ['beton', '#9a958a'], dach: ['welle', '#8f8f8a', '#8a6350'], lack: ['glatt', '#3d6f8c', '#4c7a5a', '#a8562f'], tuch: ['tuch', '#c4622d', '#3f7f6c', '#b8902f'], mauer: ['putz', '#d2bb93', '#c9c9b8'], steig: .32 }),
  wueste: K({ wand: ['adobe', '#b8946c', '#ab8660', '#c4a17a'], giebel: ['adobe', '#b8946c', '#ab8660', '#c4a17a'], sockel: ['feld', '#b39a7a'], dach: ['adobe', '#ab8a65', '#b99a74'], holz: ['holz', '#8b6d4c', '#7a5e41'], tuer: ['bretter', '#7f6246', '#8d7154'], lack: ['glatt', '#3f6d7c', '#5c7a68', '#7a5c3e'], tuch: ['tuch', '#7a5a44', '#a3512f', '#8b7558'], mauer: ['adobe', '#c1a07a', '#b39068'], steig: .14 }),
  petra: K({ wand: ['quader', '#bd9078', '#b0836b', '#c49c84'], giebel: ['quader', '#bd9078', '#b0836b', '#c49c84'], sockel: ['feld', '#b08a72'], dach: ['stroh', '#a08360', '#947754'], holz: ['holz', '#8b6d4c', '#7a5e41'], tuer: ['bretter', '#7f6246', '#8d7154'], lack: ['glatt', '#7a5c3e', '#5c6f68'], tuch: ['tuch', '#6e5140', '#93452f', '#8b7055'], mauer: ['quader', '#bd9078', '#b0836b'], steig: .14 }),
  afrika: K({ wand: ['adobe', '#a87c55', '#986d48', '#b88f68'], giebel: ['adobe', '#a87c55', '#986d48', '#b88f68'], sockel: ['adobe', '#8a6344'], dach: ['stroh', '#8d784e', '#7d6943', '#9a865c'], lack: ['glatt', '#3f6f86', '#6f8a4c', '#a8562f'], tuch: ['tuch', '#b8532f', '#3f7f6c', '#c79a3a'], mauer: ['putz', '#d6bf96', '#c7ab80'], steig: .9 }),
  anden: K({ wand: ['adobe', '#9b7450', '#a8835d', '#8b6748'], giebel: ['adobe', '#9b7450', '#a8835d', '#8b6748'], sockel: ['feld', '#8f8778', '#857d70'], dach: ['stroh', '#8b774c', '#7a6841', '#98855a'], holz: ['holz', '#6e553c', '#7d6347'], lack: ['glatt', '#3b6684', '#48694a', '#75402e'], tuch: ['tuch', '#a3352f', '#c2662d', '#35687f'], mauer: ['adobe', '#a8835d', '#b8946c'], steig: .85 }),
  latein: K({ wand: ['putz', '#d9c39a', '#c9886a', '#a9bcae'], giebel: ['putz', '#d9c39a', '#c9886a', '#a9bcae'], sockel: ['feld', '#968d7e'], dach: ['hohl', '#a4644a', '#935a42'], lack: ['glatt', '#3b6684', '#4c6f4a', '#7a4a30'], tuch: ['tuch', '#a3352f', '#c2862d', '#35687f'], mauer: ['putz', '#dbcaa5', '#c9d0c4', '#d3a586'], steig: .42 }),
  amerika: K({ wand: ['block', '#7d5839', '#8d6a47', '#6a4b34'], giebel: ['bretter', '#765336', '#856343', '#64472f'], sockel: ['feld', '#8f897e', '#827b70'], dach: ['schindel', '#6e655a', '#5c564e', '#7c7266'], lack: ['glatt', '#2f4a3a', '#5e2f25', '#4a4036'], mauer: ['stuelp', '#8c7a60', '#6f7a68', '#cfc8b6'], steig: .66 }),
  busch: K({ wand: ['welle', '#a8aaa5', '#9aa39c', '#b3a994'], giebel: ['welle', '#a8aaa5', '#9aa39c', '#b3a994'], sockel: ['beton', '#a09b90'], dach: ['welle', '#8c4030', '#8f9594', '#5d6f62'], lack: ['glatt', '#e0dccf', '#4f6a5a'], mauer: ['stuelp', '#d9d2bf', '#b9c2b8'], steig: .4 }),
} satisfies Record<string, Kleid>;
export type Kleidname = keyof typeof KLEIDER;
const NACH: Partial<Record<Gegend, Kleidname>> = { japan: 'japan', korea: 'china', taiwan: 'china', china: 'china', bali: 'tropen', vietnam: 'tropen', kambodscha: 'tropen', thailand: 'tropen', suedostasien: 'tropen', nepal: 'himalaya', suedasien: 'indien', tuerkei: 'sued', persien: 'wueste', westafrika: 'afrika', maghreb: 'wueste', nahost: 'wueste', ostafrika: 'afrika', suedafrika: 'busch', lateinamerika: 'latein', nordamerika: 'amerika', australien: 'busch', skandinavien: 'nord', britannien: 'insel', osteuropa: 'ost', griechenland: 'aegaeis', iberien: 'sued', italien: 'sued' };
/** Die Tracht einer Gegend. hoch: Meter über dem Meer */
export function kleidFuer(lat: number, lon: number, hoch: number, g: Gegend): Kleidname {
  const in_ = (a: number, b: number, c: number, d: number) => lat > a && lat < b && lon > c && lon < d;
  if (in_(29.9, 30.7, 35.2, 35.7)) return 'petra';
  /* Alpen samt bayerischem Oberland, Pyrenäen in der Höhe */ if (in_(45.2, 48, 5.6, 16.3) && (hoch > 800 || in_(47.25, 47.8, 9.5, 13.2) || in_(46.2, 47.5, 7.2, 14.5) && hoch > 500) || in_(43.8, 45.3, 5.6, 7.8) && hoch > 900 || in_(42.3, 43.2, -1.5, 3) && hoch > 900) return 'alpen';
  /* Hochanden */ if (g === 'lateinamerika' && lon < -62 && lon > -80 && lat < 12 && hoch > 2300) return 'anden';
  if (g === 'lateinamerika' && lat < 23.5 && lat > -20 && hoch < 400 && lon > -90) return 'tropen';
  /* Ladakh, Bhutan, Tibet */ if (hoch > 2200 && in_(26, 37, 73, 104)) return 'himalaya';
  /* Hawaii und die Südsee */ if (Math.abs(lat) < 24 && (lon < -130 || lon > 141) && !(g === 'australien' && lat < -10.8 && lon < 154)) return 'tropen';
  /* Sächsische Schweiz, Pfälzerwald: gelber Sandstein */ if (in_(50.8, 51.1, 13.8, 14.5) || in_(49, 49.5, 7.6, 8.15)) return 'elbe';
  return NACH[g] ?? 'mitte';
}
/** Mittlere Helligkeit der Zellen im Atlas (MITTE in klein.py): Eckfarbe = Ton durch diesen Wert */ export const MITTE = .35;
type Farbe = [number, number, number]; const FEST: Record<string, Ton> = { boden: ['beton', '#a8a498'], metall: ['glatt', '#8a8e8d'], dunkel: ['glatt', '#17140f'], schild: ['bretter', '#a88d60'], b1: ['glatt', '#8f3a30'], b2: ['glatt', '#bf9440'], b3: ['glatt', '#3a5f82'], b4: ['glatt', '#56724c'], b5: ['glatt', '#dcd7c9'] };
/** Stoff und Farbe je Fläche eines Teils: [Zelle, Breite, Farbe] in der Reihenfolge der slots, null: Fläche weglassen */
export function stoffe(teil: Teilname, name: Kleidname, los: number, satz: Pick<Kopf, 'slots' | 'zellen'>, stadt = false): ([number, number, Farbe] | null)[] {
  const D: Kleid = KLEIDER[name], w = (n: number) => { const s = Math.sin((los + 1.37) * (n * 91.7 + 12.9)) * 43758.5453; return s - Math.floor(s); }, eins = w(1), massiv = teil === 'garage' || teil === 'klo' || teil === 'trafo' || teil === 'trafoturm' || teil === 'kapelle' && name !== 'japan', holzdach = D.dach[0] === 'stroh' && (teil === 'garage' || teil === 'trafo' || teil === 'warte');
  /* In der Stadt sind auch Hütten und Kioske gestrichen */ const ZIEGEL: Ton = D.dach[0] === 'pappe' ? ['biber', '#94503a', '#86483a'] : D.dach;
  const slot = (s: string): Ton | null => { switch (s) {
    case 'wand': return massiv ? D.mauer : teil === 'kiosk' && stadt ? ['bretter', '#4c6350', '#6b3f30', '#c4b795', '#4d6470'] : teil === 'pavillon' ? D.holz : teil === 'stand' && /^(matte|bretter)$/.test(D.wand[0]) ? ['matte', '#a5865a', '#967a52'] : teil === 'scheune' && D.wand[0] === 'matte' ? ['bretter', '#7c6145', '#8a6f4f'] : D.wand;
    case 'giebel': return massiv ? teil === 'klo' && D.giebel?.[0] === 'bretter' ? D.giebel : D.mauer : teil === 'schuppen' ? D.wand : D.giebel ?? D.wand;
    case 'sockel': return D.sockel;
    case 'dach': return holzdach || /^(garage|trafo|warte|carport)$/.test(teil) ? ['pappe', '#6c6b67', '#5b5a56'] : /^(kapelle|trafoturm|klo|scheune)$/.test(teil) ? ZIEGEL : D.dach;
    case 'unter': return ['bretter', ...D.tuer.slice(1)] as Ton;
    case 'holz': return D.holz; case 'tuer': return D.tuer;
    case 'lack': return teil === 'trafo' || teil === 'trafoturm' ? ['glatt', '#4d5b4c', '#6d706c', '#5a4a3c'] : teil === 'warte' ? stadt ? ['glatt', '#93a3a6', '#8a9a97'] : ['bretter', ...D.tuer.slice(1)] as Ton : teil === 'kiosk' && stadt ? ['glatt', '#3f5a48', '#7a3a2c', '#e0d9c6', '#40566a'] : D.lack;
    case 'tuch': return D.tuch ?? ['tuch', '#a8482f', '#4a7a5c', '#b8a27a'];
    case 'tor': return ['tor', '#d8d5cb', '#8a7a66', '#a9aca8', '#6a5440', '#5c6f63'];
    case 'kreuz': return name === 'japan' ? null : ['glatt', '#3b3a38'];
    case 'glas': return ['glas', ''];
    case 'metall': return teil === 'garage' ? ['glatt', '#a9a69c', '#8d8b84', '#6b6965'] : FEST.metall;
    default: return FEST[s] ?? D.holz; } };
  return satz.slots.map((s, i) => { const t = slot(s); if (!t) return null; const [zelle, breite] = satz.zellen[t[0]] ?? satz.zellen.glatt; if (!t[1]) return [zelle, breite, [1, 1, 1]]; /* Wand und Giebel wählen dieselbe Nummer, der Rest für sich */ const wahl = s === 'wand' || s === 'giebel' ? eins : w(i + 3), c = hexLin(t[1 + Math.floor(wahl * (t.length - 1))]), hell = .92 + .16 * w(i + 40); return [zelle, breite, c.map(v => v * hell / MITTE) as Farbe]; });
}

// ---------- Aufstellen ----------
/** Teile, die mit einer schmalen Seite nach vorn stehen dürfen; reihe: ein Joch ist so breit */
const STIRN: Partial<Record<Teilname, 1>> = { kapelle: 1 }, JOCH = 3.1;
/** Kleinste und größte halbe Länge und Tiefe, Wandhöhe von bis */
const MASSE: Record<Teilname, [number, number, number, number, number, number]> = { huette: [1.7, 6.5, 1.3, 4.6, 2.25, 3.4], schuppen: [.8, 4.5, .7, 3, 1.95, 2.5], garage: [1.3, 2.1, 1.6, 4.5, 2.3, 2.9], unterstand: [1.4, 6, .95, 4, 2.2, 2.8], pavillon: [1.2, 4.5, 1.2, 4.2, 2.3, 2.9], stand: [1.2, 4.5, 1.1, 3.4, 2.1, 2.6], kiosk: [1.1, 4.2, .95, 3.2, 2.45, 2.8], klo: [1.6, 7, 1.1, 4.5, 2.4, 3], trafo: [.75, 3.2, .7, 2.8, 2.1, 2.8], trafoturm: [1.1, 2.3, 1.1, 2.3, 5.5, 10], warte: [1.2, 3.8, .7, 1.4, 2.3, 2.5], carport: [1.2, 6, 1.2, 4.2, 2.2, 2.7], scheune: [2.4, 23, 1.8, 8.5, 2.9, 5], kapelle: [.9, 2.8, .75, 2.2, 2.35, 3.1] };
/** Bis zu diesem Abstand von der Strecke steht die nahe und die mittlere Form, je Grafikstufe */ export const WEIT: [number, number][] = [[26, 80], [55, 170], [100, 280], [140, 400]];
const klemme = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
export type Bauplatz = { teil: Teilname; kleid: Kleidname; los: number; /** Wandhöhe samt Dach laut Karte */ hoehe?: number; stadt?: boolean };
/** Setzt ein Teil auf seinen Umriss in der Welt. null: der Umriss taugt nicht. Leere ringe: er läge auf der Strecke, dann steht hier nichts */
export function baueKleinbau(satz: Satz, p: Bauplatz, umriss: P2[], U: Pick<Umfeld, 'boden' | 'weg' | 'frei' | 'stufe'>, G: Lagen): Ergebnis | null {
  const T = satz.teile[p.teil], k0 = kasten(umriss); if (!T || !k0) return null; const M = MASSE[p.teil]; let A = 0; for (let i = 0, j = umriss.length - 1; i < umriss.length; j = i++) A += umriss[j][0] * umriss[i][1] - umriss[i][0] * umriss[j][1]; A = Math.abs(A / 2);
  /* Verwinkelte Umrisse: ein Rechteck gleicher Fläche */ const voll = Math.min(1, Math.sqrt(A / (k0.l * k0.b) / .85)), k: Kasten = { ...k0, l: k0.l * voll, b: k0.b * voll };
  /* Achse x des Teils (lange Seite) und Reihe. Eine Garage steht mit dem Tor an der kurzen Seite, eine breite Zeile hat mehrere Tore an der langen */ let laengs = k.l / 2, tief = k.b / 2, ux = k.ux, uz = k.uz, zahl = 1; const quer = () => { [laengs, tief] = [tief, laengs]; [ux, uz] = [-uz, ux]; };
  if (p.teil === 'garage') { if (k.b < 4.6 && k.l < 9.5) quer(); zahl = Math.max(1, Math.round(laengs * 2 / JOCH)); laengs /= zahl; }
  const X = klemme(laengs, M[0], M[1]), Y = klemme(tief, M[2], M[3]), stirn = !!STIRN[p.teil], X0 = X * zahl;
  /* Vorn ist, wo die Strecke liegt: Seite -y des Teils (Kapelle +x). In der Welt zeigt x nach Osten und z nach Süden */
  { const vx = stirn ? ux : -uz, vz = stirn ? uz : ux, w = (stirn ? X0 : Y) + 1.5, a = U.weg(k.x + vx * w, k.z + vz * w), b = U.weg(k.x - vx * w, k.z - vz * w); if (b < a - .05 || a >= 900 && p.los < .5) { ux = -ux; uz = -uz; } }
  /* Ecke x, y des Teils in der Welt: y des Teils zeigt nach hinten */ const hx = uz, hz = -ux; let cx = k.x, cz = k.z;
  const rand = p.teil === 'huette' || p.teil === 'scheune' ? .55 : p.teil === 'kiosk' ? .5 : .3, eng = (x: number, z: number) => { for (const a of [-1, -.5, 0, .5, 1]) for (const b of [-1, 0, 1]) if ((a % 1 === 0 || b) && U.weg(x + ux * a * (X0 + rand) + hx * b * (Y + rand), z + uz * a * (X0 + rand) + hz * b * (Y + rand)) < U.frei) return true; return false; };
  if (eng(cx, cz)) { const q = .5, gx = U.weg(cx + q, cz) - U.weg(cx - q, cz), gz = U.weg(cx, cz + q) - U.weg(cx, cz - q), gl = Math.hypot(gx, gz); let gut = false; if (gl > .1) for (let t = .3; t <= 3.6 && !gut; t += .3) if (!eng(k.x + gx / gl * t, k.z + gz / gl * t)) { cx = k.x + gx / gl * t; cz = k.z + gz / gl * t; gut = true; } if (!gut) return { ringe: [], hoch: 0, teile: 0 }; }
  const ort = (a: number, b: number): P2 => [cx + ux * a + hx * b, cz + uz * a + hz * b], ring = [ort(-X0, -Y), ort(X0, -Y), ort(X0, Y), ort(-X0, Y)]; let y0 = Infinity, y1 = -Infinity, nah = U.weg(cx, cz); for (const q of [...ring, ort(0, 0), ort(0, -Y), ort(0, Y)]) { const y = U.boden(q[0], q[1]); y0 = Math.min(y0, y); y1 = Math.max(y1, y); nah = Math.min(nah, U.weg(q[0], q[1])); }
  /* Am Hang steht der Boden so hoch wie an der Tür, geschlossene Bauten graben sich hinten ein. Offene stehen auf der höchsten Stelle, sonst wüchse der Hang durch die Bank */
  const offen = /^(unterstand|pavillon|stand|warte|carport)$/.test(p.teil), vorn = stirn ? ort(X0 + .3, 0) : ort(0, -Y - .3), oben = offen ? y1 : klemme(U.boden(vorn[0], vorn[1]) + .04, (y0 + y1) / 2, y1), st = T.stufen[nah < WEIT[U.stufe][0] ? 0 : nah < WEIT[U.stufe][1] ? 1 : 2];
  const D = KLEIDER[p.kleid], S = p.teil === 'schuppen' ? klemme(.32 / Y, .06, .22) : p.teil === 'garage' || p.teil === 'carport' || p.teil === 'trafo' || p.teil === 'warte' || p.teil === 'stand' ? 0 : p.teil === 'kapelle' ? klemme(D.steig * 1.4, .5, 1.05) : p.teil === 'trafoturm' ? .9 : p.teil === 'kiosk' ? klemme(D.steig * .7, .25, .55) : p.teil === 'pavillon' ? klemme(D.steig, .4, .9) : D.steig, N = T.nenn;
  const H = p.hoehe && p.hoehe !== 5 ? klemme(p.hoehe - (S > .1 && p.teil !== 'schuppen' ? Y * S * .8 : .2), M[4], M[5]) : p.teil === 'scheune' ? klemme(2.4 + Y * .28, M[4], M[5]) : klemme(N[2] + (p.los * 7 % 1 - .4) * .25, M[4], M[5]), stoff = stoffe(p.teil, p.kleid, p.los, satz, p.stadt), L = lageFuer(G, 'klein'), fuss = y0 - oben - .35;
  /* Halbe Länge höchstens so klein wie die Tiefe: sonst kehrt sich der First des Walmdachs um */ const XX = p.teil === 'pavillon' || p.teil === 'kiosk' || p.teil === 'trafoturm' ? Math.max(X, Y) : X, versatz = Math.floor(p.los * 97) / 7, e: [number, number, number][] = [[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]];
  for (let r = 0; r < zahl; r++) { const mx = zahl > 1 ? (2 * r + 1 - zahl) * X : 0; let v = st[2];
    for (let q = st[0]; q < st[0] + st[1]; q++) { const n = satz.n[q], merk = satz.b[v * 2 + 1], s = stoff[merk & 31]; if (!s) { v += n; continue; }
      for (let i = 0; i < n; i++) { const o = (v + i) * 9, K_ = satz.k; e[i][0] = (K_[o] * XX + K_[o + 1] * Y) / 8000 + K_[o + 2] / 1000; e[i][1] = K_[o + 3] * Y / 8000 + K_[o + 4] / 1000; e[i][2] = K_[o + 8] === -30000 && !K_[o + 5] ? fuss : (K_[o + 5] * H + K_[o + 6] * Y * S + K_[o + 7] * S) / 8000 + K_[o + 8] / 1000; }
      /* Normale aus den ersten drei Ecken, dazu Richtung U und V der Bildlage */ const [a, b, c] = e, a0 = b[0] - a[0], a1 = b[1] - a[1], a2 = b[2] - a[2], b0 = c[0] - a[0], b1 = c[1] - a[1], b2 = c[2] - a[2]; let nx = a1 * b2 - a2 * b1, ny = a2 * b0 - a0 * b2, nz = a0 * b1 - a1 * b0; const nl = Math.hypot(nx, ny, nz); if (nl < 1e-7) { v += n; continue; } nx /= nl; ny /= nl; nz /= nl;
      const [zelle, breite, farbe] = s, passt = merk & 64 || !breite; let tx = 1, ty = 0, tz = 0; if (merk & 32) { const l = Math.hypot(a0, a1, a2) || 1; tx = a0 / l; ty = a1 / l; tz = a2 / l; } else if (Math.abs(nz) < .96) { const l = Math.hypot(nx, ny); tx = -ny / l; ty = nx / l; } const sx = ny * tz - nz * ty, sy = nz * tx - nx * tz, sz = nx * ty - ny * tx, je = 1 / (breite || 1);
      const N3: [number, number, number] = [ux * nx + hx * ny, nz, uz * nx + hz * ny];
      const pos: [number, number, number][] = [], uv: P2[] = [], ton: number[][] = []; for (let i = 0; i < n; i++) { const [x, y, z] = e[i], w = ort(x + mx, y), ao = satz.b[(v + i) * 2] / 255; pos.push([w[0], oben + z, w[1]]); uv.push(passt ? [i === 0 || i === 3 ? .004 : .996, zelle * 64 + (i < 2 ? .004 : .996)] : [(x * tx + y * ty + z * tz) * je + versatz, zelle * 64 + 24 + (x * sx + y * sy + z * sz) * je]); ton.push([farbe[0] * ao, farbe[1] * ao, farbe[2] * ao]); }
      /* Aus dem Teil (x rechts, y hinten, z oben) in die Welt bleibt der Drehsinn erhalten */ L.ecken(pos, N3, uv, ton); v += n; } }
  return { ringe: [ring], hoch: H + Y * S, teile: 1 };
}

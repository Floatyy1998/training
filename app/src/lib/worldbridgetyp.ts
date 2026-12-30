// 3D-Welt: Welche Bauart hat eine Brücke? Berühmte stehen einzeln in BEKANNT, alle anderen richten sich nach Gegend, Weg und Weite. Nur Zahlen, ohne three
import { rgb, type V3 } from './worldmesh.ts';
import type { Fachwerk } from './worldbridgestahl.ts';

export type Typ = {
  id: string; /** bogen: gemauerte Bögen, balken: ebene Platte auf Pfeilern */ art: 'bogen' | 'balken';
  /** quader glatt und sauber, alt mit dunklen und hellen Steinen, beton */ stoff: 'quader' | 'alt' | 'beton' | 'ziegel'; ton: V3; /** Gesims, Abdeckung und Bogenring */ hell: V3;
  /** übliche Weite einer Öffnung, wenn die Karte keine Pfeiler zeigt; Pfeilhöhe zur Weite; Dicke im Scheitel: fest und je Meter Weite */ weite: number; pfeil: number; scheitel: [number, number]; pfeilerDick: number;
  /** Höhe einer Steinlage, sonst 60 cm. Wie stark helle und dunkle Stellen entlang der Brücke wechseln, sonst 1. Ton der Brüstung, sonst wie die Wand */ lage?: number; russ?: number; bruestTon?: V3;
  /** Kragsteine unter dem Gesims: Breite, Höhe, Abstand */ konsole?: { b: number; h: number; alle: number };
  /** So hoch muss der Bogen über dem Wasser mindestens stehen, sonst 4,5 m */ luft?: number; /** Eisenbahnbrücke mit Stahlfachwerk über den Gleisen. Davor und dahinter gemauerte Bögen */ fachwerk?: Fachwerk;
  bruest: 'voll' | 'guss' | 'stahl'; /** Form der Geländerfelder, sonst nach bruest */ gelaender?: string; hoch: number; dick: number; /** Gesims: Vorsprung, Höhe */ sims: [number, number]; /** Höhe des Bogenrings, 0: keiner */ ring: number;
  /** Vorkopf im Wasser: Höhe über dem Kämpfer, Höhe der Haube, höchstens so weit vor der Wand */ nase?: { hoch: number; kappe: number; vor: number; stufen?: boolean; /** feste Form, unabhängig vom Umriss der Karte */ form?: 'eckig' };
  /** Pfeiler reicht rund bis oben und trägt eine Ausbuchtung: Anteil der Pfeilerdicke, Vorsprung */ bucht?: { b: number; v: number };
  /** schmale Mauervorlage über dem Vorkopf: Breite, Vorsprung */ vorlage?: { b: number; v: number };
  figur?: { formen: string[]; ton: V3; /** Sockel über der Fahrbahn: Breite, Tiefe, Höhe */ sockel: [number, number, number]; /** untere Hälfte bis zur Brüstung */ fuss: V3; stein: V3; /** Mitte so weit vor der Kante */ vor: number; gross: number };
  lampe?: { form: string; alle: number; /** auf Pfeilern der Brüstung statt daneben */ auf: boolean };
  /** Steigung am Ende durch die Wölbung der Fahrbahn */ buckel: number;
  /** Pfeiler an bekannten Orten statt aus der Karte: Breite, Länge, Dicke, halbe Lücke in der Brüstung (dort steht ein Turm) */ fest?: [lat: number, lon: number, dick: number, frei: number][]; /** Höhe der Fahrbahn über dem Meer an bekannten Orten, dazwischen gerade */ hoehen?: [lat: number, lon: number, y: number][];
  /** Weiten der Öffnungen von West nach Ost, wenn die Karte die Pfeiler nicht zeigt: Es zählt nur ihr Verhältnis */ joche?: number[];
  /** Bögen aus Stahl oder Guss unter der Fahrbahn: Zahl der Rippen, Höhe einer Rippe, Abstand der Stützen darauf. ab: nur Öffnungen ab dieser Weite, die übrigen sind gemauert */ rippen?: { zahl: number; hoch: number; feld: number; ton: V3; ab?: number };
  /** Bogen aus Fachwerk an beiden Kanten, der in der Mitte über die Fahrbahn steigt und an den Ufern in halben Bögen ausläuft: Höhe über und unter der Fahrbahn, Abstand der Gurte, Abstand der Hänger */ schwung?: { ueber: number; unter: number; tief: number; feld: number; ton: V3 };
  /** Farbe des Stahlträgers unter der Fahrbahn; Pfeiler und Widerlager bleiben aus Stein */ traeger?: V3; /** Geländer zwischen Fahrbahn und Gehweg */ innen?: string;
  /** Belag der Fahrbahn, falls anders als im Netz (Nummer in MATS), und Ton */ belag?: { mat: number; ton: V3; geh?: number; gehTon?: V3 };
};
const GRAU = rgb('#b9b4a8'), T = (o: Partial<Typ> & { id: string }): Typ => ({ art: 'bogen', stoff: 'quader', ton: rgb('#d9cdb4'), hell: rgb('#e2d8c2'), weite: 14, pfeil: .28, scheitel: [.55, .022], pfeilerDick: .16, bruest: 'voll', hoch: 1.02, dick: .4, sims: [.22, .3], ring: .6, nase: { hoch: .8, kappe: .9, vor: 3 }, buckel: .018, ...o });

/** Sandsteinbrücke, wie sie in Mitteleuropa üblich ist */
export const STEIN = T({ id: 'stein' });
/** Kleine Stadtbrücke über einen Kanal: flacher Bogen, Eisengeländer */
export const KANAL = T({ id: 'kanal', bruest: 'stahl', weite: 18, pfeil: .14, hoch: 1.05, dick: .3, ring: .5 });
/** Grachtenbrücke in Holland und Flandern: drei flache Bögen aus Ziegeln, helle Deckplatten, schlankes Eisengeländer, Fahrbahn gewölbt */
export const GRACHT = T({ id: 'gracht', stoff: 'ziegel', ton: rgb('#c9b3a6'), hell: rgb('#a9a59b'), bruest: 'stahl', weite: 8.5, pfeil: .17, scheitel: [.4, .018], pfeilerDick: .13, hoch: 1, dick: .34, sims: [.08, .24], ring: .4, luft: 1.2, nase: { hoch: .25, kappe: .3, vor: .7 }, buckel: .035 });
/** Eisenbahnbrücke mit drei Stahlbögen aus Fachwerk, Gehwege außen neben den Bögen. Maße nach Fotos: Pfeil .165, Gurte in der Mitte 4,4 m auseinander, am Pfeiler 8 m hoch */
export const STAHLBOGEN = T({ id: 'stahlbogen', art: 'balken', stoff: 'quader', ton: rgb('#a3988a'), hell: rgb('#8d9488'), weite: 120, pfeil: 0, scheitel: [1.9, 0], pfeilerDick: .04, bruest: 'stahl', gelaender: 'stahl_hell', hoch: 1.15, dick: .14, sims: [.1, .3], ring: .75, nase: { hoch: .1, kappe: .15, vor: 6 }, buckel: .006, fachwerk: { gurt: 'bogen', pfeil: .165, tief: 4.4, tor: 8, feld: 6, ton: rgb('#8f998a'), rand: .72 } });
const HOHENZOLLERN = T({ ...STAHLBOGEN, id: 'hohenzollern', fachwerk: { ...STAHLBOGEN.fachwerk!, felder: [118.88, 167.75, 122.56] } });
/** Dasselbe mit geradem Obergurt, die übliche Fachwerkbrücke */
export const STAHLKASTEN = T({ ...STAHLBOGEN, id: 'stahlkasten', weite: 60, fachwerk: { gurt: 'gerade', pfeil: .1, tief: 0, tor: 0, feld: 7, ton: rgb('#7f8a86'), rand: 1 } });
/** Betonplatte auf Pfeilern mit Stahlgeländer */
export const PLATTE = T({ id: 'platte', art: 'balken', stoff: 'beton', ton: GRAU, hell: rgb('#c4c0b6'), weite: 26, pfeil: 0, scheitel: [.35, .038], pfeilerDick: .05, bruest: 'stahl', hoch: 1.1, dick: .3, sims: [.12, .35], ring: 0, nase: undefined, buckel: .012 });

/** Lange Straßenbrücke über einen Fluss: Balken mit weiten Feldern, dafür höher */
export const STROM = T({ ...PLATTE, id: 'strom', weite: 62, scheitel: [.6, .032], pfeilerDick: .045 });
/** Köln, Deutzer Brücke: flacher Stahlträger in drei Feldern, grün gestrichen. Zahl der Felder und Farbe aus dem Gedächtnis, nicht nachgemessen */
export const DEUTZ = T({ ...PLATTE, id: 'deutz', weite: 146, scheitel: [1.4, .013], pfeilerDick: .03, traeger: rgb('#6b9079') });
export const SCHLOSS = T({ id: 'schlossbruecke', stoff: 'quader', ton: rgb('#b9a698'), hell: rgb('#c4b2a4'), weite: 13, pfeil: .2, scheitel: [.5, .018], bruest: 'guss', hoch: 1.28, dick: .34, sims: [.16, .26], ring: 1.45, nase: { hoch: .75, kappe: .95, vor: 2.6, form: 'eckig' }, vorlage: { b: 3, v: 1.15 },
  figur: { formen: ['gruppe1', 'gruppe2'], ton: rgb('#dcd8d0'), sockel: [2.5, 2.3, 4.1], fuss: rgb('#7d5c52'), stein: rgb('#c9c9c8'), vor: .15, gross: 1 }, lampe: { form: 'schinkel', alle: 0, auf: false }, buckel: .02 });
export const AUGUSTUS = T({ id: 'augustusbruecke', stoff: 'alt', ton: rgb('#d2c2b1'), hell: rgb('#94897c'), bruestTon: rgb('#a3978a'), lage: .42, russ: .7, konsole: { b: .7, h: .62, alle: 1.55 }, weite: 26, pfeil: .27, scheitel: [.7, .02], bruest: 'voll', hoch: 1.0, dick: .5, sims: [.42, .42], ring: .85, nase: { hoch: 1.6, kappe: .5, vor: 5, stufen: true }, bucht: { b: .92, v: 2.6 },
  lampe: { form: 'doppel', alle: 24, auf: true }, buckel: .02, belag: { mat: 3, ton: [1, 1, .98], geh: 4, gehTon: [1.02, .95, .86] } });
export const KARL = T({ id: 'karlsbruecke', stoff: 'alt', ton: rgb('#bdb2a5'), hell: rgb('#a59d93'), lage: .46, russ: .5, weite: 21, pfeil: .34, scheitel: [.8, .02], bruest: 'voll', hoch: 1.12, dick: .5, sims: [0, 0], ring: .75, nase: { hoch: 2.6, kappe: 2.1, vor: 8 }, vorlage: { b: 4.2, v: 1. },
  figur: { formen: ['heiliger1', 'heiliger2', 'heiliger3', 'heiliger4'], ton: rgb('#93846f'), sockel: [2.3, 1.5, 2.1], fuss: rgb('#aca193'), stein: rgb('#b6a994'), vor: .35, gross: 1 }, lampe: { form: 'gas', alle: 0, auf: true }, buckel: .012, belag: { mat: 3, ton: [.96, .95, .93] } });

/** Tower Bridge: Türme, Ketten und Pfeiler kommen als Wahrzeichen (mark_towerbridge.py), hier nur Fahrbahn, Träger und Brüstung. Höhen: Mitte 11,0 m, an den Türmen 10,6 m, an den Widerlagern 9,6 m über dem Meer */
export const TOWER = T({ id: 'towerbridge', art: 'balken', ton: rgb('#b3a18c'), hell: rgb('#2f5e92'), weite: 80, pfeil: 0, scheitel: [1.25, 0], bruest: 'stahl', gelaender: 'tower', innen: 'gitter_tuerkis', traeger: rgb('#28527f'), hoch: 1.25, dick: .3, sims: [.14, .42], ring: 0, nase: undefined, buckel: 0,
  fest: [[51.5043771, -.0761371, 9, 4.8], [51.5051759, -.0755924, 21.2, 10.8], [51.5058556, -.0751288, 21.2, 10.8], [51.5066544, -.0745842, 9, 4.8]],
  hoehen: [[51.5042384, -.0762317, 9.3], [51.5043771, -.0761371, 9.6], [51.5050853, -.0756542, 10.6], [51.5052665, -.0755307, 10.6], [51.5055157, -.0753606, 11], [51.505765, -.0751905, 10.6], [51.5059462, -.075067, 10.6], [51.5066544, -.0745842, 9.6], [51.506857, -.0744459, 9.3]] });
// ---------- Paris: die Brücken über die Seine, von West nach Ost. Weiten und Pfeilhöhen nach den bekannten Maßen, Farben nach Fotos ----------
const KALK = rgb('#c9bda5'), KALKHELL = rgb('#d6ccb6'), SEINE = T({ id: 'seine', ton: KALK, hell: KALKHELL, lage: .5, russ: .8, weite: 28, pfeil: .13, scheitel: [.85, .012], pfeilerDick: .13, hoch: 1, dick: .42, sims: [.34, .4], ring: .95, konsole: { b: .4, h: .4, alle: 1.1 }, nase: { hoch: .9, kappe: 1, vor: 3 }, buckel: .02, lampe: { form: 'gas', alle: 28, auf: true } });
const STAHL_P = (o: Partial<Typ> & { id: string }): Typ => T({ ...SEINE, konsole: undefined, bruest: 'stahl', hoch: 1.1, dick: .16, sims: [.12, .32], ring: 0, lampe: undefined, ...o });
const HOLZ = { mat: 30, ton: [1, 1, 1] as V3, geh: 30, gehTon: [1, 1, 1] as V3 };
export const IENA = T({ ...SEINE, id: 'iena', joche: [28, 28, 28, 28, 28], pfeil: .118 });
export const DEBILLY = STAHL_P({ id: 'debilly', art: 'balken', joche: [22.5, 75, 22.5], pfeil: 0, scheitel: [.75, 0], pfeilerDick: .06, traeger: rgb('#b9bcae'), hell: rgb('#c3c6b8'), gelaender: 'stahl_hell', nase: { hoch: .4, kappe: .5, vor: 1.6 }, buckel: .03, belag: HOLZ, schwung: { ueber: 8.2, unter: 5.4, tief: 1.5, feld: 3.4, ton: rgb('#c6c9bb') } });
const ALMA = T({ ...PLATTE, id: 'alma', stoff: 'quader', ton: KALK, hell: rgb('#9fa596'), joche: [31.5, 110], scheitel: [1.9, .006], pfeilerDick: .06, traeger: rgb('#8f9788') });
const INVALIDES = T({ ...SEINE, id: 'invalides', joche: [34, 36, 36, 34], pfeil: .11 });
const ALEXANDRE = STAHL_P({ id: 'alexandre', joche: [107.5], pfeil: .058, scheitel: [1.15, 0], bruest: 'guss', hoch: 1.05, dick: .3, traeger: rgb('#b7b6a6'), hell: rgb('#c8c6b6'), rippen: { zahl: 9, hoch: .95, feld: 3.6, ton: rgb('#aeb0a2') }, lampe: { form: 'schinkel', alle: 24, auf: false },
  figur: { formen: ['gruppe1', 'gruppe2'], ton: rgb('#c79a3e'), sockel: [4.2, 4.2, 13.5], fuss: KALK, stein: KALKHELL, vor: -1.2, gross: 1.5 } });
const CONCORDE = T({ ...SEINE, id: 'concorde', joche: [25, 28, 31, 28, 25], pfeil: .125, vorlage: { b: 2.2, v: 1 }, lampe: { form: 'schinkel', alle: 26, auf: false } });
const SENGHOR = STAHL_P({ id: 'senghor', joche: [106], pfeil: .1, scheitel: [.9, 0], traeger: rgb('#5d5a52'), hell: rgb('#6d6a60'), rippen: { zahl: 4, hoch: .8, feld: 5.3, ton: rgb('#5f5c54') }, belag: HOLZ });
export const ROYAL = T({ ...SEINE, id: 'royal', lage: .46, russ: 1, joche: [20.6, 22, 23.5, 22, 20.6], pfeil: .33, konsole: undefined, sims: [.2, .3], nase: { hoch: .5, kappe: 1.9, vor: 4 }, buckel: .035, lampe: { form: 'gas', alle: 22, auf: true } });
const CARROUSEL = T({ ...SEINE, id: 'carrousel', joche: [36, 42, 36], pfeil: .14, konsole: undefined, lampe: undefined });
const ARTS = STAHL_P({ id: 'arts', joche: [22, 22, 22, 22, 22, 22, 22], pfeil: .17, scheitel: [.55, 0], pfeilerDick: .1, traeger: rgb('#3f4a45'), hell: rgb('#46514c'), rippen: { zahl: 5, hoch: .4, feld: 2.4, ton: rgb('#434e49') }, belag: HOLZ });
const NEUF = T({ ...SEINE, id: 'pontneuf', stoff: 'alt', lage: .42, russ: 1, weite: 16, pfeil: .4, scheitel: [.8, .02], konsole: { b: .45, h: .75, alle: .95 }, sims: [.45, .45], ring: .8, bucht: { b: .92, v: 2.6 }, nase: { hoch: 1.4, kappe: 1.2, vor: 5 }, buckel: .03, lampe: { form: 'gas', alle: 0, auf: true } });
const CHANGE = T({ ...SEINE, id: 'change', joche: [31.6, 31.6, 31.6], pfeil: .19 }), MICHEL = T({ ...SEINE, id: 'stmichel', joche: [17.2, 17.2, 17.2], pfeil: .22 }), PETIT = T({ ...SEINE, id: 'petitpont', joche: [31], pfeil: .13 });
const NOTREDAME = T({ ...SEINE, id: 'pontnotredame', pfeil: .13, traeger: rgb('#8b9a8c'), rippen: { zahl: 7, hoch: .9, feld: 4, ton: rgb('#87968a'), ab: 38 } }), ARCOLE = STAHL_P({ id: 'arcole', joche: [80], pfeil: .077, scheitel: [1, 0], traeger: rgb('#7d8a80'), hell: rgb('#8d998f'), rippen: { zahl: 7, hoch: .9, feld: 4, ton: rgb('#77847a') } });
/** Breite, Länge, Umkreis in Metern, Bauart. Die Mitte der Brücke liegt darin */
const PARIS: [number, number, number, Typ][] = [[48.85987, 2.29215, 90, IENA], [48.86256, 2.29693, 80, DEBILLY], [48.86347, 2.302, 80, ALMA], [48.86357, 2.31028, 70, INVALIDES], [48.86367, 2.31355, 80, ALEXANDRE], [48.86341, 2.31948, 90, CONCORDE], [48.8618, 2.3249, 130, SENGHOR], [48.8601, 2.3299, 80, ROYAL], [48.8594, 2.33273, 80, CARROUSEL], [48.85846, 2.33758, 90, ARTS], [48.85778, 2.3419, 60, NEUF], [48.85653, 2.34082, 60, NEUF], [48.85667, 2.34696, 60, CHANGE], [48.8541, 2.34455, 45, MICHEL], [48.85331, 2.34695, 45, PETIT], [48.85617, 2.34864, 55, NOTREDAME], [48.85555, 2.35051, 60, ARCOLE]];
/** Rom, Engelsbrücke: Travertin, durchbrochene Brüstung aus dicken Pfosten mit Eisengittern dazwischen. Die Engel stehen als Wahrzeichen darauf (mark_rom5.py) */
export const ANGELO = T({ ...STEIN, id: 'santangelo', ton: rgb('#cdbfa3'), hell: rgb('#d9ceb6'), bruest: 'stahl', gelaender: 'travertin', hoch: 1.16, dick: .46 });
/** Breite, Länge, Umkreis in Metern, Bauart. Die Mitte der Brücke liegt darin */
const BEKANNT: [number, number, number, Typ][] = [...PARIS, [52.51750, 13.39857, 40, SCHLOSS], [51.05490, 13.73900, 230, AUGUSTUS], [50.08650, 14.41050, 160, KARL], [51.50552, -.07536, 90, TOWER], [50.93630, 6.96500, 220, DEUTZ], [41.90180, 12.46647, 75, ANGELO]];
/** Eisenbahnbrücken mit Fachwerk über den Gleisen: Köln Hohenzollernbrücke, Wien Nordbahnbrücke, Tokio Tobu-Bahn über den Sumida */
const BAHN: [number, number, number, Typ][] = [[50.94140, 6.96530, 330, HOHENZOLLERN], [48.24380, 16.38924, 500, STAHLKASTEN], [35.71150, 139.79990, 200, STAHLKASTEN]];

export type Lage = { lat: number; lon: number; stil: number; L: number; B: number; /** hat Fahrbahnen, Gleise einer Eisenbahn, nur Fußwege */ auto: boolean; bahn: boolean; /** Pfeiler laut Karte mit Vorköpfen */ koepfe: number; /** Anteil über Wasser */ nass: number };
/** Holland, Flandern und Kopenhagen: Dort gibt es keine Täler. Liegt der Wasserspiegel laut Höhendaten viele Meter unter der Straße, sind das Dächer, die mitgemessen wurden */
/** Gegenden, in denen alte Stadtbrücken aus Stein sind */
const ALT = new Set([0, 1, 4, 5, 15, 16]);
export function typVon(q: Lage): Typ {
  for (const [la, lo, r, t] of BEKANNT) if (Math.hypot((q.lat - la) * 111320, (q.lon - lo) * 111320 * Math.cos(la * Math.PI / 180)) < r && q.L > 30 && !q.bahn) return t;
  if (q.bahn) for (const [la, lo, r, t] of BAHN) if (Math.hypot((q.lat - la) * 111320, (q.lon - lo) * 111320 * Math.cos(la * Math.PI / 180)) < r && q.L > 90) return t;
  if (q.stil === 5 && q.lat > 50.7 && q.lat < 53.6 && q.lon > 2.5 && q.lon < 7.2 && !q.bahn && q.L < 60 && q.nass > .3) return GRACHT;
  if (ALT.has(q.stil) && !q.bahn && q.koepfe > 0 && q.nass > .3 && q.L / (q.koepfe + 1) < 34) return STEIN;
  if (ALT.has(q.stil) && !q.bahn && q.auto && q.L < 34 && q.nass > .3) return KANAL;
  if (q.auto && !q.bahn && q.L > 150 && q.nass > .45) return STROM;
  return PLATTE;
}

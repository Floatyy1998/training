// Die Auswahl der Bautypen: welches Modell aus models/typ steht für class/subclass der Karte in welcher Weltgegend? Nur Tabellen und reine Rechnung, ohne three (läuft im Faden der Kacheln).
// So kommt ein neuer Bautyp in die Welt: scripts/blender/typ_<gegend>.py backen und einspielen. Heißt er wie in scratchpad/wahrzeichen/typen.md, steht er sofort überall, wo die Karte ihn nennt.
// Fehlt ein Modell noch, nimmt ERSATZ den nächsten Verwandten; steht dort nichts, bleibt das Haus der Karte. Die Regeln stammen aus typen.md, Abschnitt 2 und 3 (Zählung über alle Strecken).
import { styleOf } from './worldstyle.ts';

const box = (lat: number, lon: number, a: number, b: number, c: number, d: number) => lat >= a && lat <= b && lon >= c && lon <= d;
export type Gegend = 'japan' | 'korea' | 'taiwan' | 'china' | 'bali' | 'vietnam' | 'kambodscha' | 'thailand' | 'suedostasien' | 'nepal' | 'suedasien' | 'tuerkei' | 'persien' | 'westafrika' | 'maghreb' | 'nahost' | 'ostafrika' | 'suedafrika' | 'lateinamerika' | 'nordamerika' | 'australien'
  | 'skandinavien' | 'britannien' | 'nordseekueste' | 'osteuropa' | 'griechenland' | 'iberien' | 'italien' | 'bayern' | 'frankreich' | 'ungarn' | 'tschechien' | 'mitteleuropa';
/** Weltgegend für Glaubensbauten, Burgen und Türme, feiner als die Bauweisen: Bayern und Hamburg bauen gleiche Häuser, aber andere Kirchen. Der erste Treffer gilt */
export function gegend(lat: number, lon: number, high = 0): Gegend {
  const s = styleOf(lat, lon, high), b = (a: number, c: number, d: number, e: number) => box(lat, lon, a, c, d, e);
  if (s === 7 || s === 14) return 'japan';
  if (b(33, 39, 124, 130)) return 'korea';
  if (b(21.8, 25.5, 119.9, 122.2)) return 'taiwan';
  if (s === 12) return 'china';
  if (b(-9, -8, 114.4, 115.8)) return 'bali';
  if (b(15, 24, 104.4, 110) || b(8, 15, 105.5, 110)) return 'vietnam';
  if (b(10, 15, 102, 108)) return 'kambodscha';
  if (b(5, 21, 97, 106)) return 'thailand';
  if (s === 17) return 'suedostasien';
  if (b(26, 31, 80, 89)) return 'nepal';
  if (s === 18 || s === 21) return 'suedasien';
  if (b(35.8, 42.2, 26, 45)) return 'tuerkei';
  if (b(29.5, 45, 44.5, 75) && !(lat < 31 && lon < 48.5) && !(lon > 66 && lat < 37)) return 'persien';
  if (b(9, 18, -17.5, 15)) return 'westafrika';
  if (s === 10) return lon < 12 ? 'maghreb' : 'nahost';
  if (s === 19) return lat > -12 ? 'ostafrika' : 'suedafrika';
  if (b(-36, -22, 14, 33)) return 'suedafrika';
  if (s === 13 || s === 20) return b(18, 23, -161, -154) ? 'nordamerika' : 'lateinamerika';
  if (s === 8) return lon > 100 ? 'australien' : 'nordamerika';
  if (s === 6) return 'skandinavien';
  if (b(49.9, 61, -11, 1.9)) return 'britannien';
  if (s === 5) return 'nordseekueste';
  if (s === 16) return 'osteuropa';
  if (s === 3 || b(34.5, 42, 19, 26.5)) return 'griechenland';
  if (b(35.9, 43.8, -9.6, 4.4) && !(lat > 42.9 && lon > -1.8 && lon < 3.3)) return 'iberien';
  if (b(36.5, 47.1, 6.6, 18.6) && !(lat > 45.8 && lon < 7.1) && !(lat > 46.4 && lon > 10.4 && lon < 12.5) && (s === 1 || s === 2 || lat < 46.56 && lon > 8.4 || lat < 46.1 && lon > 7.5)) return 'italien';
  if (b(46.2, 49.3, 9.5, 17.2)) return 'bayern';
  if (b(42.3, 51.1, -5, 8.2) && !(lon > 6 && lat > 45.8 && lat < 47.9) && !(lat > 49.4 && lon > 6.3) && !(lat > 47.5 && lon > 7.5) && !(lat > 50.35 && lon > 3.25) && !(lat > 49.45 && lon > 5.75)) return 'frankreich';
  if (b(46.7, 48.6, 16.1, 22.9)) return 'ungarn';
  if (b(48.5, 51.1, 12.1, 18.9) && !(lat > 50.7 && lon < 14.3)) return 'tschechien';
  return 'mitteleuropa';
}
type Je = Partial<Record<Gegend, string>>;
/** Gewöhnliche Kirche je Gegend, sonst kirche_modern */
export const KIRCHE: Je = { mitteleuropa: 'kirche_spitzturm', bayern: 'kirche_zwiebel', tschechien: 'kirche_barock', ungarn: 'kirche_barock', osteuropa: 'kirche_orthodox', italien: 'kirche_campanile', iberien: 'kirche_iberisch', frankreich: 'kirche_frankreich', britannien: 'kirche_england', nordseekueste: 'kirche_backstein', skandinavien: 'kirche_nordisch', griechenland: 'kirche_orthodox', tuerkei: 'kirche_orthodox', lateinamerika: 'kirche_kolonial', nordamerika: 'kirche_nordamerika', australien: 'kirche_nordamerika', suedafrika: 'kirche_nordamerika' };
const DOME: Je = { lateinamerika: 'kathedrale_kolonial', iberien: 'kathedrale_kolonial', italien: 'kathedrale_italien', griechenland: 'kirche_orthodox', mitteleuropa: 'kathedrale_gotisch', bayern: 'kathedrale_gotisch', tschechien: 'kathedrale_gotisch', ungarn: 'kathedrale_gotisch', osteuropa: 'kathedrale_gotisch', frankreich: 'kathedrale_gotisch', nordseekueste: 'kathedrale_gotisch', skandinavien: 'kathedrale_gotisch' };
const MOSCHEE: Je = { china: 'moschee_china', persien: 'moschee_persisch', westafrika: 'moschee_westafrika', maghreb: 'moschee_maghreb', nahost: 'moschee_arabisch', ostafrika: 'moschee_ostafrika', nepal: 'moschee_suedasien', suedasien: 'moschee_suedasien', tuerkei: 'moschee_osmanisch', osteuropa: 'moschee_osmanisch', griechenland: 'moschee_osmanisch', ungarn: 'moschee_osmanisch', bali: 'moschee_suedostasien', vietnam: 'moschee_suedostasien', kambodscha: 'moschee_suedostasien', thailand: 'moschee_suedostasien', suedostasien: 'moschee_suedostasien' };
const BUDDHA: Je = { japan: 'tempel_japan', korea: 'tempel_korea', taiwan: 'tempel_taiwan', bali: 'tempel_bali', vietnam: 'tempel_vietnam', kambodscha: 'wat_khmer', thailand: 'wat_thai', nepal: 'tempel_nepal', suedasien: 'tempel_buddh_suedasien', china: 'tempel_china', suedostasien: 'tempel_china' };
const HINDU: Je = { bali: 'tempel_bali', kambodscha: 'wat_khmer', nepal: 'tempel_nepal', thailand: 'tempel_hindu_sued', suedostasien: 'tempel_hindu_sued', ostafrika: 'tempel_hindu_sued', suedafrika: 'tempel_hindu_sued' };
/** Übliche Religion, wenn die Karte keine nennt; sonst christlich */
const ÜBLICH: Je = { thailand: 'buddhist', kambodscha: 'buddhist', vietnam: 'buddhist', china: 'buddhist', korea: 'buddhist', taiwan: 'taoist', nepal: 'hindu', bali: 'hindu', nahost: 'muslim', maghreb: 'muslim', tuerkei: 'muslim', persien: 'muslim', westafrika: 'muslim', japan: 'shinto', suedasien: '?', suedostasien: '?', ostafrika: '?' };
/** Gibt es einen Bautyp (noch) nicht, nimmt die Welt den ähnlichsten, der Reihe nach. Steht hier nichts, bleibt das Haus der Karte */
const ERSATZ: Record<string, string[]> = {
  kirche_barock: ['kirche_zwiebel'], kirche_frankreich: ['kirche_romanisch'], kirche_backstein: ['kirche_spitzturm'], kirche_nordisch: ['kirche_spitzturm'], kirche_kolonial: ['kirche_iberisch'], kirche_iberisch: ['kirche_kolonial'], kirche_england: ['kirche_romanisch'], kirche_russisch: ['kirche_orthodox'], kirche_koptisch: ['kirche_orthodox'],
  kathedrale_neugotik: ['kathedrale_gotisch'], kathedrale_kolonial: ['kirche_kolonial'], kathedrale_italien: ['kirche_campanile'], kapelle_griechisch: ['kirche_orthodox'],
  moschee_modern: ['moschee_osmanisch', 'moschee_arabisch'], moschee_suedostasien: ['moschee_modern', 'moschee_osmanisch'], moschee_ostafrika: ['moschee_arabisch'], moschee_persisch: ['moschee_suedasien'], moschee_suedasien: ['moschee_persisch'],
  tempel_taiwan: ['tempel_china'], tempel_vietnam: ['tempel_china'], tempel_korea: ['tempel_china'], tempel_buddh_westen: ['tempel_china'], wat_anlage: ['wat_thai'], schrein: ['tempel_japan'], buddha_klein_japan: ['schrein_klein'], tempel_hindu_sued: ['tempel_hindu_nord'], tempel_hindu_nord: ['tempel_hindu_sued'],
  burgruine: ['ruine'], festung: ['burg'], ehrentor_china: ['tor_ostasien'], glockenturm_ostasien: ['tor_ostasien'], pagode_china: ['pagode_japan'], pagode_japan: ['pagode_china'], chedi: ['stupa'], stupa: ['chedi'], denkmal_gross: ['obelisk'] };
export const ersatz = (t: string): string[] => [t, ...(ERSATZ[t] ?? [])];
/** Steht frei auf seinem Punkt (kein Kartenhaus darunter), nur nah am Weg gezeigt */
export const FREI = /^(standbild|brunnen|obelisk|bildstock|wegkreuz|gipfelkreuz|gedenkstein|denkmal_klein|denkmal_gross|kriegerdenkmal|schrein_klein|buddha_klein_japan|chedi|stupa|grabmal)$/;
/** Türme und Tore: Höhe aus der Karte, mit Durchfahrt, wenn die Strecke hindurchführt (turmStelle in worldtyp.ts) */
export const TURM = /^(wehrturm|turm_|stadttor|glockenturm$|uhrturm|minarett)/;
export const HOCHGOTIK = /^kirche_(spitzturm|frankreich|backstein|nordisch|england)$/;
/** Hier standen im Mittelalter Türme aus Quadern mit steilem Schieferdach; südlich davon Türme mit Zinnen oder flachem Zeltdach */
const NORDISCH = /^(mitteleuropa|bayern|tschechien|ungarn|frankreich|nordseekueste|skandinavien|osteuropa|britannien)$/, SÜDEN = /^(italien|iberien|griechenland)$/;
/** Türme und Tore der Fundstellen nach Gegend und Maß: kurz, lang Seiten in m, ecken Zahl der Ecken im Umriss, h Höhe (0 unbekannt). '': kein passendes Modell, das Haus der Karte bleibt */
export function turmart(typ: string, g: Gegend, name: string, kurz: number, lang: number, ecken: number, h: number): string {
  const nord = NORDISCH.test(g), süd = SÜDEN.test(g); if (kurz < 3.5 || kurz > 17 || lang > kurz * 1.9) return '';
  if (typ === 'glockenturm' || typ === 'uhrturm') return süd ? 'turm_campanile' : nord && kurz >= 6 ? 'turm_gotisch' : '';
  if (typ === 'stadttor') return nord && (h >= 26 || kurz >= 9.5 && /most|brück|bridge|věž|brána/i.test(name)) ? 'turm_gotisch' : nord || süd ? 'stadttor' : '';
  if (typ !== 'wehrturm' && typ !== 'turm_sonst') return typ; if (/^(japan|china|korea|taiwan|vietnam|thailand|bali|kambodscha|suedostasien|nepal)$/.test(g)) return '';
  return ecken >= 10 ? 'wehrturm_rund' : nord && (h >= 30 || kurz >= 9.5 && h >= 22) ? 'turm_gotisch' : 'wehrturm_eckig';
}
/** Hoher schmaler Bau in einer Altstadt Europas, den die Karte nicht benennt: ein Stadtturm, nie ein Hochhaus und nie ein glatter Schaft. kurz, lang: Seiten in Metern. null: ein gewöhnliches Haus */
export function altturm(g: Gegend, kurz: number, lang: number, h: number, alt: boolean, ecken: number): string | null {
  if (!alt || !(NORDISCH.test(g) || SÜDEN.test(g)) || kurz < 4 || kurz > 16 || lang > kurz * 1.7 || h < 17 || h > 110 || h / kurz < 2.3) return null;
  return ecken >= 10 && kurz > 5 ? 'wehrturm_rund' : SÜDEN.test(g) ? 'turm_campanile' : 'turm_gotisch';
}
const KAPELLE = /kapelle|chapel|cappell|capilla|ermita|kaplica|kaple|capela|oratori/i, DOM = /\b(dom|kathedrale|cathedral|cathédrale|catedral|cattedrale|duomo|münster|minster)\b/i, ORTHODOX = /orthodox|ortodox|ortodoks|pravoslav|ορθόδοξ|άγιος|αγία|православ|собор|храм|церк|cerkiew|ne[vw]sk[iy]|невск|\brusse\b|russisch|russian church|sveti|sfântul/i;
/** Bautyp einer Kirche aus Name, Gegend und Grundfläche (m²) */
export function kirchentyp(name: string, g: Gegend, A: number): string {
  if (KAPELLE.test(name) || A > 0 && A < 130) return g === 'griechenland' ? 'kapelle_griechisch' : 'kapelle';
  if (ORTHODOX.test(name)) return 'kirche_orthodox';
  if (DOM.test(name) || A > 2800) return DOME[g] ?? 'kathedrale_neugotik';
  return KIRCHE[g] ?? 'kirche_modern';
}
/** Namen, die sagen, was ein Punkt ist (Klassen attraction, monument, castle): der erste Treffer gilt */
const WORTE: [RegExp, string | ((g: Gegend) => string)][] = [
  [/leuchtturm|lighthouse|\bphare\b|\bfaro\b|\bfarol\b|vuurtoren|灯台|燈塔/i, 'leuchtturm'],
  [/windmühle|windmill|\bmolen\b|moulin à vent|molino de viento|moinho|mulino a vento/i, g => /iberien|griechenland|italien|maghreb|tuerkei/.test(g) ? 'windmuehle_mittelmeer' : 'windmuehle_hollaendisch'],
  [/wasserturm|water tower|château d'eau|watertoren/i, 'wasserturm'], [/鳥居|\btorii\b/i, 'torii'], [/pagode|pagoda|塔$/i, g => /thailand|kambodscha/.test(g) ? 'chedi' : g === 'japan' ? 'pagode_japan' : 'pagode_china'], [/obelisk|obelisco|obélisque/i, 'obelisk'],
  [/kriegerdenkmal|war memorial|monument aux morts|caduti/i, 'kriegerdenkmal'], [/brunnen|fountain|fontaine|fontana|\bfuente\b|\bfonte\b|kašna/i, 'brunnen'], [/campanile|glockenturm|bell tower|beffroi|belfort\b/i, 'glockenturm'], [/uhrturm|clock tower|torre dell'orologio|tour de l'horloge/i, 'uhrturm'],
  [/stadttor|city gate|\bporta\b|\bpuerta\b|\bbrama\b|\bbrána\b|門$|门$|문$/i, g => /japan|china|korea|taiwan|vietnam/.test(g) ? 'tor_ostasien' : 'stadttor'], [/(?<!fernseh|funk|tv |aussichts)turm\b|\btower\b|\btorre\b|\btoren\b|\bvěž\b/i, 'wehrturm'], [/denkmal|statue|monumento a|monument à|memorial to/i, 'standbild']];
/** Bautyp aus der Ebene poi der Kartenkacheln, für Strecken ohne Fundstellen. A: Grundfläche des Hauses darunter in m², 0 ohne Haus. '': kein Modell */
export function typAusKarte(klasse: string, sub: string | undefined, name: string, g: Gegend, A: number): string {
  if (klasse === 'place_of_worship') { const r = sub || (ÜBLICH[g] ?? 'christian');
    return r === 'christian' ? kirchentyp(name, g, A) : r === 'muslim' ? MOSCHEE[g] ?? 'moschee_modern' : r === 'shinto' ? A < 25 ? 'schrein_klein' : 'schrein' : r === 'buddhist' ? g === 'japan' && A < 25 ? 'buddha_klein_japan' : BUDDHA[g] ?? 'tempel_buddh_westen' : r === 'hindu' ? HINDU[g] ?? 'tempel_hindu_nord' : /taoist|chinese_folk|confucian/.test(r) ? g === 'taiwan' ? 'tempel_taiwan' : g === 'vietnam' ? 'tempel_vietnam' : 'tempel_china' : r === 'jewish' ? 'synagoge' : r === 'sikh' ? 'gurdwara' : 'kultstaette_sonst'; }
  if (klasse === 'castle' && sub === 'ruins') return /burg|castle|château/i.test(name) ? 'burgruine' : 'ruine';
  if (klasse === 'castle') { if (g === 'japan' || /城/.test(name)) return 'burg_japan'; if (/ruin|rovine/i.test(name)) return 'burgruine'; if (/festung|\bfort\b|fortress|\bforte\b|fuerte|zitadelle|citadel|kastell|bastion/i.test(name)) return 'festung'; if (/schloss|palais|palast|palace|palazzo|palacio|château|zámek|kastély|residenz|manor|villa/i.test(name)) return 'schloss'; }
  if (/^(castle|monument|attraction)$/.test(klasse)) for (const [w, t] of WORTE) if (w.test(name)) return typeof t === 'string' ? t : t(g);
  return klasse === 'castle' ? 'burg' : '';
}

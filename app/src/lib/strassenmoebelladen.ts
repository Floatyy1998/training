// Belebte Ladenstraßen in Asien: Was vor einer Hausfront steht und an ihr hängt (Garküche, Ware, Mopeds, Schilder, Markisen).
// Läuft im Worker und wird von strassenmoebel.ts gerufen. Jede Front bekommt aus ihrem Ort immer dasselbe Geschäft, auch wenn die Kachel neu gebaut wird.
import type { Linie } from './worldleben.ts';

/** Stücke aus dem Buch strasse.* (scripts/blender/moebel_strasse.py), dazu die Kutsche mit eigenem Buch */
export const SCHILD_V = ['schild_pho', 'schild_cafe', 'schild_mode', 'schild_taphoa', 'schild_schuhe', 'schild_moped'] as const, HOCH_V = ['hoch_pho', 'hoch_hotel', 'hoch_apotheke', 'hoch_bier', 'hoch_nem'] as const, SCHILD_J = ['schild_yaoya', 'schild_sozai', 'schild_ocha', 'schild_sakana'] as const, HOCH_J = ['hoch_sake', 'hoch_kissa', 'hoch_hana'] as const, FAHNEN = ['fahne1', 'fahne2', 'fahne3'] as const, MARKISEN = ['markise', 'markise_rot', 'markise_blau'] as const;
export const STRASSE = ['moped', 'moped_korb', 'scooter', 'cyclo', 'blumenrad', 'haendlerin', 'kueche', 'niedertisch', 'niedertisch2', 'kleider', 'hausrat', 'kartons', 'vitrine', 'regal', ...MARKISEN, 'plane', ...SCHILD_V, ...HOCH_V, ...SCHILD_J, ...HOCH_J, ...FAHNEN] as const;
export type Strassenstueck = typeof STRASSE[number];
/** Hängt an der Wand oder ist ein Schild: Niemand geht darum herum */ export const HAENGT = /^(markise|plane|schild_|hoch_)/;

export type Ort = { x: number; z: number; tx: number; tz: number; h: number; f: number; l: number; r: number };
type Art = Strassenstueck | 'roller' | 'auslage' | 'hocker' | 'topf' | 'rad' | 'rad_frei' | 'automat' | 'kasten' | 'mensch';
export type Ladenwelt = {
  von: number; bis: number; /** In der engen Ladenstraße reicht die Ware bis an den Laufweg selbst, ohne den Saum daneben: so breit ist er */ rand: number; /** Linie ist zu Fuß, ohne Autos */ zuFuss: boolean; /** Laden: hier haben die Häuser selbst offene Läden mit Schild, Vordach und Ware (LADENVIERTEL in worldkitwahl.ts). Davor stehen dann nur Mopeds, niedrige Tische, Automaten und Leute */ eigen?: boolean; land: 'vietnam' | 'asien' | 'japan';
  ort(d: number): Ort; weg(d: number): boolean; kreuzung(o: Ort, weit: number): boolean; punkt(o: Ort, q: number, v?: number): readonly [number, number];
  /** Hauswand auf einer Seite: Abstand zur Mitte der Straße und Neigung gegen sie */ wand(o: Ort, s: number, breit: number, von: number, bis: number): { q: number; dreh: number } | null;
  mass(t: Art): { b: number; t: number }; zuf(x: number, z: number, n?: number): number;
  /** Stellt ein geprüftes Stück hin */ setze(t: Art, x: number, z: number, yaw: number, s: number, eng?: number): boolean;
  /** Hängt etwas auf: Höhe über dem Boden */ haenge(t: Strassenstueck, x: number, z: number, yaw: number, hoch: number): void;
};
type Laden = { /** von der Wand nach vorn: Stück, Versatz längs, Abstand zur Wand */ steht: [Art, number, number][]; schild?: Strassenstueck; quer?: Strassenstueck; markise?: number };
const V_LAEDEN: [number, Laden][] = [
  [3, { steht: [['kueche', -.5, .05], ['niedertisch', -1, .95], ['niedertisch2', .9, 1.0]], schild: 'schild_pho', quer: 'hoch_pho', markise: .7 }], [2, { steht: [['niedertisch2', -1, .25], ['niedertisch2', .95, .3], ['hocker', 0, 1.8]], schild: 'schild_cafe', quer: 'hoch_bier', markise: .8 }],
  [3, { steht: [['kleider', -.95, .1], ['kleider', 1.05, .1]], schild: 'schild_mode', markise: .5 }], [2.6, { steht: [['hausrat', -.7, .05], ['kartons', 1.45, .05]], schild: 'schild_taphoa', markise: .6 }], [2, { steht: [['kartons', -.9, .05], ['auslage', 1.1, .1]], schild: 'schild_schuhe', markise: .6 }],
  [2, { steht: [['moped', -1.3, .1], ['scooter', -.5, .1], ['moped', .3, .1], ['hausrat', 1.9, .05]], schild: 'schild_moped' }], [2, { steht: [['auslage', -1, .1], ['auslage', .9, .1], ['haendlerin', 0, 1]], schild: 'schild_taphoa', quer: 'hoch_nem', markise: .8 }],
  [1.4, { steht: [['moped', -1.2, .1], ['moped_korb', -.4, .1], ['scooter', .4, .1], ['moped', 1.2, .1]], quer: 'hoch_hotel' }], [1, { steht: [['topf', -1.2, .1], ['topf', 1.2, .1], ['scooter', 0, .1]], quer: 'hoch_apotheke' }], [1, { steht: [['cyclo', 0, .3]], quer: 'hoch_hotel', markise: .5 }], [.8, { steht: [['blumenrad', -.3, .4], ['topf', 1.4, .1]], markise: .6 }]];
const J_LAEDEN: [number, Laden][] = [
  [3, { steht: [['vitrine', 0, .06], ['fahne1', 1.45, .15]], schild: 'schild_sozai', markise: .8 }], [3, { steht: [['auslage', -.95, .06], ['auslage', .95, .06], ['fahne2', 2.05, .1]], schild: 'schild_yaoya', markise: .9 }], [2, { steht: [['vitrine', -.4, .06], ['topf', 1.2, .08]], schild: 'schild_sakana', markise: .7 }],
  [2, { steht: [['kartons', -.6, .06], ['fahne3', .9, .1], ['topf', 1.5, .08]], schild: 'schild_ocha', quer: 'hoch_kissa', markise: .5 }], [1.6, { steht: [['automat', -.7, .04], ['rad', .9, .04]], quer: 'hoch_sake' }], [1.6, { steht: [['topf', -1.2, .08], ['topf', -.5, .08], ['topf', .3, .08], ['kasten', 1.2, .08]], quer: 'hoch_hana', markise: .8 }], [1.2, { steht: [['rad', -.95, .04], ['kleider', 1, .06]], markise: .7 }]];
/** Andere Orte in Südostasien: dieselbe Ware, aber keine vietnamesischen Schilder */
const nimm = (l: [number, Laden][], u: number) => { let r = u * l.reduce((a, q) => a + q[0], 0); for (const [g, e] of l) if ((r -= g) <= 0) return e; return l[0][1]; };

// Laden: was in den eigenen Ladenvierteln schon zum Haus gehört
const AM_HAUS = /^(kueche|kleider|hausrat|kartons|vitrine|regal|auslage|topf|kasten|fahne\d)$/;
/** Belegt die Häuserzeile auf beiden Seiten einer Straße. Gibt zurück, wie viele Fronten etwas bekamen */
export function ladenzeile(W: Ladenwelt): number {
  const japan = W.land === 'japan', liste = japan ? J_LAEDEN : V_LAEDEN, dichte = W.land === 'asien' ? .5 : japan ? .95 : .92; let n = 0;
  for (const s of [1, -1]) { let vor: Laden | null = null; for (let d = W.von + 2.2; d < W.bis - 1.8;) {
    const o = W.ort(d), fu = W.zuf(Math.round(o.x / 2), Math.round(o.z / 2), 201 + s), breit = 4 + 1.1 * fu; if (W.weg(d) || W.kreuzung(o, japan ? 1.5 : 3.4)) { d += 1.5; continue; }
    const w = s > 0 ? o.r : o.l, wo = (b: number) => W.wand(o, s, b, Math.max(.3, o.h + Math.max(0, w) - 1.6), o.h + Math.max(0, w) + (japan ? 9 : 7)), voll = wo(2.8), h = voll ?? wo(1.6); if (!h) { d += 1.3; continue; }
    if (W.zuf(Math.round(o.x), Math.round(o.z), 203) > dichte) { d += breit; continue; }
    let L = nimm(liste, W.zuf(Math.round(o.x), Math.round(o.z), 205 + s)); if (L === vor) L = nimm(liste, W.zuf(Math.round(o.x), Math.round(o.z), 209 + s)); vor = L;
    const nx = o.tz * s, nz = -o.tx * s, yaw = Math.atan2(nx, nz) + s * h.dreh, steil = Math.tan(h.dreh); /* yaw zeigt von der Wand zur Straße */
    /** Platz vor der Wand bis zum Bordstein und bis zum Laufweg der Strecke. Ein Streifen zum Gehen bleibt frei */ const tief = h.q - Math.max(W.zuFuss ? 0 : o.h, o.f - (japan ? W.rand : 0)) - (o.f > o.h ? .02 : W.zuFuss ? .9 : .62), an = (v: number, ab: number) => W.punkt(o, s * (h.q + v * steil * 1 - ab), v);
    /** Steht hinter dieser Stelle wirklich die Wand? An einer Hausecke oder einem Rücksprung stünde das Stück sonst frei im Raum */ const wandDort = (v: number, b: number) => { const e = Math.abs(v) < .3 && b < 1.8 ? h : W.wand(W.ort(d + v), s, b, Math.max(.3, h.q - 1.2), h.q + 1); return !!e && Math.abs(e.q - h.q - v * steil) < .3 && Math.abs(e.dreh - h.dreh) < .3; }; let da = 0; /* Laden: die Ware der Häuser steht bis 95 cm vor der Wand, alles andere davor */ const vorn0 = W.eigen ? .95 : 0; let vorn = .1 + vorn0;
    for (const [t, v0, ab0] of L.steht) { if (W.eigen && AM_HAUS.test(t)) continue; /* Laden: */ const ab = ab0 + (t === 'automat' ? 0 : vorn0), m = W.mass(t), quer = /^(moped|moped_korb|scooter)$/.test(t), v = v0 * (breit / 4.6), tt = m.t; if (!wandDort(v, Math.min(m.b, 1.8))) continue; if (ab + tt > tief + .02) { /* zu schmal: Mopeds stehen dann längs an der Wand, Tische entfallen, Ware liegt auf einem schmalen Regal */ if (quer && m.b + .1 + vorn0 < tief && Math.abs(v0) < .6) { const [x, z] = an(v, .1 + vorn0 + m.b / 2); if (W.setze(t, x, z, yaw + Math.PI / 2 * (fu < .5 ? 1 : -1), s)) da++; } else if (!quer && !/^(fahne|topf|automat|rad|niedertisch|hocker|cyclo|haendlerin|blumenrad)/.test(t)) { const e = W.mass('regal'); if (e.t + .05 <= tief + .02 + (o.f > o.h ? 0 : .2)) { const [x, z] = an(v, .05 + e.t / 2); if (W.setze('regal', x, z, yaw, s)) da++; } } continue; }
      const [x, z] = an(v, ab + tt / 2), um = quer ? (W.zuf(x, z, 211) < .75 ? 0 : Math.PI) + (W.zuf(x, z, 212) - .5) * .22 : /topf|automat|vitrine|kueche|auslage|kleider|rad|kasten/.test(t) ? 0 : (W.zuf(x, z, 213) - .5) * .3; if (W.setze(t, x, z, yaw + um, s, quer ? .02 : undefined)) { da++; if (Math.abs(v) < 1.6) vorn = Math.max(vorn, ab + tt); } }
    // Kunden vor der Ware, daneben oder in der Tür, wer verkauft
    { const wer = W.zuf(Math.round(o.x), Math.round(o.z), 221 + s); if (wer < .8) for (let k = 0; k < (wer < .3 ? 2 : 1); k++) for (const ab of W.eigen ? [vorn + .34] : [vorn + .34, .3]) { if (ab + .2 > tief + .3) continue; const v = (W.zuf(o.x, o.z, 223 + k) - .5) * breit * .75, [x, z] = an(v, ab); if (W.setze('mensch', x, z, yaw + (ab > .3 ? Math.PI : 0) + (W.zuf(x, z, 225) - .5) * 1.1, s, .3)) break; } }
    // Breiter Gehweg: Außen am Bordstein parken Mopeds dicht an dicht, dazwischen bleibt ein Weg
    if (!japan && !W.zuFuss && W.zuf(Math.round(o.x), Math.round(o.z), 227 + s) < .78) { const m = W.mass('moped'), aussen = tief + .5, quer = aussen - m.t - vorn > .85, laengs = !quer && aussen - m.b - vorn > .8; if (quer || laengs) { const je = quer ? .68 : 2.02, ab = aussen - (quer ? m.t : m.b) / 2, zahl = Math.floor((breit - .5) / je), dreh2 = (W.zuf(o.x, o.z, 228) < .5 ? 0 : Math.PI) + (laengs ? Math.PI / 2 : 0); for (let k = 0; k < zahl; k++) { const [x, z] = an((k - (zahl - 1) / 2) * je, ab); const u = W.zuf(x, z, 229); if (u > .86) continue; if (W.setze(u < .34 ? 'moped' : u < .46 ? 'moped_korb' : u < .7 ? 'scooter' : 'roller', x, z, yaw + dreh2 + (W.zuf(x, z, 230) - .5) * (quer ? .2 : .1), s, .02)) da++; } } }
    // Schilder und Markise hängen über dem Gehweg, nie über dem Laufweg der Strecke
    const uM = W.zuf(Math.round(o.x), Math.round(o.z), 215 + s), text = W.land !== 'asien', luft = h.q - o.f; if (!W.eigen /* Laden: */ && voll && L.markise && uM < L.markise && luft > 1.25) { const t = !japan && W.zuf(o.x, o.z, 216) < .3 && luft > 2 ? 'plane' as const : MARKISEN[Math.floor(W.zuf(o.x, o.z, 217) * 3)], [x, z] = an(0, .04); W.haenge(t, x, z, yaw, t === 'plane' ? 2.5 : 2.36); }
    if (!W.eigen /* Laden: */ && voll && text && L.schild) { const [x, z] = an(0, .05); W.haenge(L.schild, x, z, yaw, 3.18); } if (!W.eigen && text && L.quer) { const v0 = (W.zuf(o.x, o.z, 218) < .5 ? -1 : 1) * breit * .4, v = wandDort(v0, .4) ? v0 : 0, [x, z] = an(v, .04); W.haenge(L.quer, x, z, yaw, 3.25 + (L.schild ? .75 : 0) + .4 * W.zuf(o.x, o.z, 219)); }
    if (da) n++; d += breit; } }
  return n;
}

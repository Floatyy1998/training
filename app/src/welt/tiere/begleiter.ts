// Begleittier in der 3D-Welt: ein Tier geht an der Leine neben der Person oder läuft neben dem Rad mit.
// Das Tier hat seine eigene Stelle auf dem Weg (vor: Meter vor der Person, rel: Meter neben ihr, rechts positiv) und läuft darum Kurven und Hänge selbst aus.
// Ist neben der Person kein Platz (Gasse, Brücke, Tor, andere Leute), geht es vor ihr her, nie hinter ihr: Dort liefe es zwischen Kamera und Person und füllte das Bild. Reicht auch das nicht, wird es ausgeblendet, statt durch Wände zu laufen.
// Einbau: b = begleiter(text, sport, { tier }); near.add(b.root); je Bild NACH figur.update: b.update(dt, …). Alles rechnet im Raum von root.parent, derselbe wie der der Figur
import { BufferAttribute, BufferGeometry, CatmullRomCurve3, CylinderGeometry, Group, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, Quaternion, TorusGeometry, TubeGeometry, Vector3 } from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type { Figure } from '../avatar';
import { Seil, lotAuf, leine, type Kapsel, type Leine, type Wand } from '../leine.ts';
import { liesTier, modell, type Begleittier, type Haustier } from '../../lib/tierwahl.ts';
import type { Tier as Modell, TierPlan } from './tiere';
import type { Tier as Stufe } from '../worldtier';

const klemm = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x, V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z);
/** Halbe Breite einer Person zu Fuß und auf dem Rad (Lenker und Ellbogen) */
export const PERSON = { run: .3, bike: .3 } as const;
const NICHTS = [0, 0] as const;
/** So weit hinter der Person sitzt die Kamera „Hinten“ (World.tsx) */ export const KAMERA = { run: 3.96, bike: 4.6 } as const;
/** Kern L: So viele Meter zur Seite versetzt geht ein Tier, wenn es vor der Person geht: genau so weit, dass die Kamera hinter der Person sein halbes Hinterteil neben ihr sieht. Genau davor verdeckte sie es ganz. Der Hund am Rad bleibt damit auch auf der Seite des Federarms, sonst fiele ihm die Leine beim Zurückkommen über den Rücken. Auf sehr schmalem Weg wird es weniger (seite und update) */
export const vornSeit = (art: Haustier, sport: 'run' | 'bike') => PERSON[sport] * (1 + vornAb(sport === 'bike', TIERMASS[art].laenge, art === 'giraffe' || art === 'elefant') / KAMERA[sport]);

type Mass = { /** Mitte des Tiers vor der Person, zu Fuß und am Rad */ vor: [number, number]; /** Luft zwischen Person und Tier */ luft: [number, number]; /** Längste Leine zu Fuß und am Rad */ leine: [number, number]; /** Von der Mitte bis zur Vorderkante dessen, was der Person im Weg wäre */ front: number; /** Wohin die Faust geht: seitlich, hoch, vor */ faust: [number, number, number]; /** Band oder Strick: halbe Breite und Dicke */ dick: [number, number]; acc: number; an: string[] };
/** Maße aus dem Modell, damit jede Rasse passt */
export function mass(art: Haustier, m: TierPlan['masse']): Mass { // vor ist so gewählt, dass das Tier neben der Person und etwas vor ihr geht, sein Hinterteil etwa auf ihrer Höhe: Die Kamera steht nur 4,6 m hinter ihr, was dahinter geht, füllt das Bild
  const L = m.laenge;
  if (art === 'hund') return { vor: [.2 + .3 * L, .1 + .2 * L], luft: [.16, .2], leine: [2.3, 1.35], front: L * .5 + .05, faust: [.27, .93, .2], dick: [.009, .0022], acc: 3.2, an: ['halsband'] };
  if (art === 'lama') return { vor: [.6, .65], luft: [.2, .32], leine: [2.9, 3.4], front: L * .5 + .25, faust: [.28, 1.02, .24], dick: [.0075, .0068], acc: 2, an: ['halfter', 'halsband'] };
  if (art === 'giraffe') return { vor: [1.1, 1.15], luft: [.36, .5], leine: [6.6, 6.6], front: 1.05, faust: [.3, 1.14, .28], dick: [.0095, .0085], acc: 1.4, an: ['halfter', 'halsband'] };
  return { vor: [1.6, 1.7], luft: [.42, .55], leine: [4.4, 4.4], front: L * .5, faust: [.31, 1.02, .22], dick: [.012, .011], acc: 1.2, an: ['halsband', 'halfter'] };
}

/** So weit vor der Person geht die Mitte des Tiers, wenn neben ihr kein Platz ist. laenge: Länge des Tiers */
const vornAb = (bike: boolean, laenge: number, gross: boolean) => (bike ? 1.55 : .75) + laenge / 2 + (gross ? .6 : 0);

/** Belegter Platz eines anderen auf dem Weg, von der eigenen Person aus gesehen */
export type Belegt = { voraus: number; /** Abstand von der Wegmitte, rechts positiv */ seite: number; /** halbe Breite */ halb: number; /** halbe Länge */ lang: number };
export type Lage = {
  figur: Pick<Figure, 'root' | 'halt' | 'hand'>;
  /** Tempo der Person in m/s */ v: number;
  /** Punkt auf dem Weg: Meter vor der Person, Meter neben der Wegmitte (rechts positiv), mit Geländehöhe */ weg: (voraus: number, seite: number, ziel: Vector3) => Vector3;
  /** Abstand der Person von der Wegmitte, rechts positiv */ seite: number;
  /** Kern L: So weit darf das Tier links und rechts über den Wegrand hinaus treten, weil dort offene Wiese liegt (0: Mauer, Wasser, Baum, Stadt) */ saum?: (voraus: number) => readonly [number, number];
  /** Freier Platz links und rechts der Wegmitte in m */ frei: (voraus: number) => readonly [number, number];
  /** Lichte Höhe über dem Weg, z. B. unter einem Tor oder Ast */ hoch?: (voraus: number) => number;
  /** Andere Personen und deren Tiere in der Nähe, siehe belegt() */ andere?: readonly Belegt[];
  /** Steht man auf einer Wiese? Dann wird in der Pause gegrast */ wiese?: boolean;
  /** Genaue Geländehöhe, falls bekannt. Ohne Angabe wird sie aus weg abgeleitet */ boden?: ((x: number, z: number) => number) | null;
  /** Wie lange die Person schon steht, wird sonst selbst gezählt */ pause?: number;
};
export type Platzierung = 'neben' | 'vorn';
/** Was von der Kamera wirklich zu sehen ist. fov in Grad, hoch: Teil der Bildhöhe, um den das Bild nach oben geschoben ist, rand: Teil der Breite, den eine Tafel links verdeckt */ export type Bild = { fov: number; aspect: number; hoch?: number; rand?: number };
export type Begleiter = {
  root: Group; /** false: Modell nicht geladen, es kommt kein Tier */ ready: Promise<boolean>; readonly tier: Begleittier;
  update(dt: number, l: Lage): void;
  /** Wo die Person gehen soll, damit rechts das Tier Platz hat. soll: üblicher Abstand von der Wegmitte. frei wie in Lage, v: Tempo. Schaut selbst voraus und bis hinter das Tier zurück */ seite(soll: number, frei: Lage['frei'], v: number): number;
  /** Platz, den das Paar rechts der Person braucht, in m (0, solange nichts geladen ist) */ readonly breite: number;
  /** Was das Tier gerade auf dem Weg belegt, für die anderen: voraus zählt ab der eigenen Person */ readonly platz: Belegt | null;
  /** Kamera: dreht pos um die Person, bis das Tier sie nicht mehr verdeckt und die Kamera nicht im Tier steckt. person: Fußpunkt. Mit blick (Zielpunkt der Kamera, wird mitgeändert) und bild rückt sie bei Lama, Giraffe und Elefant so weit zurück, bis Person und Tier ganz im Bild sind. Vor der Prüfung auf Häuser aufrufen */ kamera(pos: Vector3, person: Vector3, blick?: Vector3, bild?: Bild): void;
  /** Letzte Sicherung nach dem weichen Nachziehen: schiebt die Kamera aus dem Tier heraus */ raus(eye: Vector3): void;
  set(o: { tier?: Stufe }): void; dispose(): void;
  /** Nur zum Prüfen */ readonly pruef: { modus: Platzierung; hand: 1 | -1; vor: number; rel: number; leine: number; sehne: number; tiefe: number; tempo: number; zustand: string; sicht: number; x: number; z: number; yaw: number };
};

/** Übliche Maße je Art, solange das Modell noch nicht geladen ist. Hund: Schäferhund, die größte Rasse */
export const TIERMASS: Record<Haustier, { breite: number; laenge: number }> = { hund: { breite: .3, laenge: 1.32 }, lama: { breite: .56, laenge: 1.68 }, giraffe: { breite: .72, laenge: 3.12 }, elefant: { breite: 1.77, laenge: 4.4 } };
/** Umriss eines Tiers an der Leine, von seiner Person aus gesehen: ein Rechteck auf dem Weg, in Metern. Für alle, die Platz lassen müssen (Passanten, andere Läufer und Radler).
 * seite: Mitte des Tiers quer zur Person, rechts positiv. voraus: Mitte längs, nach vorn positiv. halb und lang: halbe Breite und halbe Länge.
 * vorn: Lage auf schmalem Weg, das Tier geht dann vor der Person, um vornSeit nach rechts versetzt. links: zu Fuß kann das Tier auch links gehen. Ohne Maße aus dem Modell gelten die üblichen der Art.
 * Wo das Tier in diesem Augenblick wirklich ist, sagt Begleiter.platz (seite dort ab der Wegmitte) */
export function umriss(art: Haustier, sport: 'run' | 'bike', m: { breite: number; laenge: number } = TIERMASS[art], vorn = false, links = false): Belegt {
  const M = mass(art, m as TierPlan['masse']), J = sport === 'bike' ? 1 : 0, halb = m.breite / 2, lang = m.laenge / 2;
  return vorn ? { voraus: vornAb(sport === 'bike', m.laenge, art === 'giraffe' || art === 'elefant'), seite: vornSeit(art, sport), halb, lang } : { voraus: M.vor[J], seite: (links ? -1 : 1) * (PERSON[sport] + M.luft[J] + halb), halb, lang };
}
/** Person und Tier zusammen als ein Rechteck, von der Person aus gesehen: So behandeln andere das Paar wie einen einzigen, breiteren Läufer */
export function paarUmriss(art: Haustier, sport: 'run' | 'bike', m: { breite: number; laenge: number } = TIERMASS[art], vorn = false, links = false): Belegt {
  const u = umriss(art, sport, m, vorn, links), ph = PERSON[sport], pl = sport === 'bike' ? .9 : .35, x0 = Math.min(-ph, u.seite - u.halb), x1 = Math.max(ph, u.seite + u.halb), z0 = Math.min(-pl, u.voraus - u.lang), z1 = Math.max(pl, u.voraus + u.lang);
  return { voraus: (z0 + z1) / 2, seite: (x0 + x1) / 2, halb: (x1 - x0) / 2, lang: (z1 - z0) / 2 };
}

/** Federarm an der Sattelstütze: Schelle, Rohr nach rechts hinten, Schraubenfeder, Öse. Im Raum der Figur, für die rechte Seite */
export const ARM = { an: V(0, .8, -.27), ende: V(-.5, .63, -.5) };
/** Beim Hund hält der Federarm die Leine, damit sie nicht am Lenker zieht. Lama, Giraffe und Elefant führt die rechte Hand am Bremsgriff: Vom Halfter hoch oben zum Sattel liefe der Strick quer über Bein und Hinterrad. Hier tritt er unten außen aus der Faust */
const LENKER = V(-.03, -.03, 0);
let ARMFORM: { stahl: BufferGeometry; schwarz: BufferGeometry } | null = null;
function armform() {
  if (ARMFORM) return ARMFORM; const roh = (g: BufferGeometry) => { const h = g.index ? g.toNonIndexed() : g; h.deleteAttribute('uv'); return h; }, A = ARM.an, E = ARM.ende, k1 = V(-.1, .79, -.38), k2 = V(-.3, .71, -.5);
  const rohr = new TubeGeometry(new CatmullRomCurve3([A, V(-.03, .8, -.31), k1, k2]), 18, .0085, 8), dir = E.clone().sub(k2).normalize(), s = V(0, 1, 0).cross(dir).normalize(), u = dir.clone().cross(s), lang = k2.distanceTo(E) - .02, pts: Vector3[] = [];
  for (let i = 0; i <= 150; i++) { const t = i / 150, a = t * Math.PI * 2 * 15; pts.push(k2.clone().addScaledVector(dir, t * lang).addScaledVector(s, Math.cos(a) * .0125).addScaledVector(u, Math.sin(a) * .0125)); }
  const feder = new TubeGeometry(new CatmullRomCurve3(pts), 190, .0024, 5), oese = new TorusGeometry(.014, .003, 6, 14); oese.translate(E.x, E.y, E.z); const schelle = new CylinderGeometry(.0215, .0215, .034, 14); schelle.rotateX(-.2); schelle.translate(A.x, A.y, A.z); const kappe = new CylinderGeometry(.014, .014, .03, 12); kappe.applyQuaternion(new Quaternion().setFromUnitVectors(V(0, 1, 0), dir)); kappe.translate(k2.x, k2.y, k2.z);
  return ARMFORM = { stahl: mergeGeometries([roh(feder), roh(oese)])!, schwarz: mergeGeometries([roh(rohr), roh(schelle), roh(kappe)])! };
}

/** Körperteile, denen Leine und Kamera ausweichen: Knochen von, bis, Radius und Absenkung als Anteil der Breite. Abgemessen an den Netzen: der Rumpf reicht unter den Knochen weiter als über ihnen */
const KOERPER: Record<Haustier, [string, string, number, number?][]> = {
  hund: [['Becken', 'Brust', .4], ['Becken', 'Brust', .4, .36], ['Brust', 'Hals1', .48, .04], ['Brust', 'Hals1', .44, .4], ['Hals1', 'Hals2', .37], ['Hals2', 'Kopf', .28], ['OberarmL', 'MittelhandL', .13], ['OberarmR', 'MittelhandR', .13], ['OberschenkelL', 'MittelfussL', .13], ['OberschenkelR', 'MittelfussR', .13]],
  lama: [['Becken', 'Brust', .42, .18], ['Brust', 'Hals1', .4, .18], ['Hals1', 'Kopf', .19], ['OberarmL', 'ZehenVL', .1], ['OberarmR', 'ZehenVR', .1], ['OberschenkelL', 'ZehenHL', .1], ['OberschenkelR', 'ZehenHR', .1]],
  giraffe: [['Becken', 'Brust', .5, .25], ['Brust', 'Hals1', .5, .35], ['Hals1', 'Kopf', .21], ['OberarmL', 'UnterarmL', .16], ['UnterarmL', 'MittelhandL', .13], ['MittelhandL', 'ZehenVL', .1], ['OberarmR', 'UnterarmR', .16], ['UnterarmR', 'MittelhandR', .13], ['MittelhandR', 'ZehenVR', .1], ['OberschenkelL', 'ZehenHL', .12], ['OberschenkelR', 'ZehenHR', .12]],
  elefant: [['Becken', 'Brust', .5, .1], ['Brust', 'Hals1', .4, .17], ['Hals1', 'Kopf', .34], ['Kopf', 'Ruessel3', .17], ['Ruessel3', 'Ruessel7', .11], ['Ruessel7', 'Ruessel10', .07], ['OberarmL', 'UnterarmL', .15], ['UnterarmL', 'MittelhandL', .12], ['MittelhandL', 'ZehenVL', .12], ['OberarmR', 'UnterarmR', .15], ['UnterarmR', 'MittelhandR', .12], ['MittelhandR', 'ZehenVR', .12], ['OberschenkelL', 'ZehenHL', .15], ['OberschenkelR', 'ZehenHR', .15]],
};
/** Abstand zwischen Blickstrecke und Körperteil, grob über 11 Punkte und dann nachgestellt */
function streckeZu(k: Kapsel, a: Vector3, b: Vector3): number {
  const dx = k.b.x - k.a.x, dy = k.b.y - k.a.y, dz = k.b.z - k.a.z, l = dx * dx + dy * dy + dz * dz || 1e-9; let best = 1e9, bu = 0; const D = (u: number) => { const x = a.x + (b.x - a.x) * u, y = a.y + (b.y - a.y) * u, z = a.z + (b.z - a.z) * u, t = klemm(((x - k.a.x) * dx + (y - k.a.y) * dy + (z - k.a.z) * dz) / l, 0, 1); return Math.hypot(x - k.a.x - dx * t, y - k.a.y - dy * t, z - k.a.z - dz * t); };
  for (let i = 0; i <= 10; i++) { const d = D(i / 10); if (d < best) { best = d; bu = i / 10; } } for (let s = .05; s > .004; s *= .5) for (const u of [bu - s, bu + s]) if (u >= 0 && u <= 1) { const d = D(u); if (d < best) { best = d; bu = u; } } return best;
}

/** Belegter Platz anderer Personen und ihrer Tiere, aus Sicht der eigenen Person. d: Meter auf der Strecke. Tiere mit kleinerer Nummer haben Vorrang, sonst weichen sich zwei gegenseitig aus */
export function belegt(ich: { d: number; nr: number }, andere: readonly { d: number; seite: number; sport: 'run' | 'bike'; nr: number; platz?: Belegt | null }[]): Belegt[] {
  const out: Belegt[] = []; for (const o of andere) { if (o.nr === ich.nr || Math.abs(o.d - ich.d) > 60) continue; out.push({ voraus: o.d - ich.d, seite: o.seite, halb: PERSON[o.sport], lang: o.sport === 'bike' ? .9 : .35 }); if (o.platz && o.nr < ich.nr) out.push({ ...o.platz, voraus: o.platz.voraus + o.d - ich.d }); } return out;
}

export type Bereit = { t: Modell; plan: Pick<TierPlan, 'masse'>; an: string };
const STIMMUNG = ['Umsehen', 'Stehen', 'Schnuppern', 'Umsehen'] as const;

/** Führt ein geladenes Tier. Getrennt vom Laden, damit es sich ohne Browser prüfen lässt */
export function fuehre(tier: Begleittier, sport: 'run' | 'bike', X: Bereit, seil: Seil, seed = 1) {
  const { t, plan, an } = X, M = mass(tier.art, plan.masse), B = plan.masse.breite, bike = sport === 'bike', J = bike ? 1 : 0, halb = PERSON[sport], hoehe = plan.masse.hoehe, tiefste = plan.masse.hoeheGesenkt ?? hoehe, neben = halb + M.luft[J] + B / 2, hund = tier.art === 'hund', gross = tier.art === 'giraffe' || tier.art === 'elefant', vornVor = vornAb(bike, plan.masse.laenge, gross), leineVorn = M.leine[J] + (gross ? 1.8 : hund && bike ? 2.4 : 0) /* Am Rad läuft der Hund auf schmalem Weg an längerer Leine voraus */, aufDauer = ((plan as { gang?: { posen?: { Liegen?: { dauer?: number } } } }).gang?.posen?.Liegen?.dauer ?? 1.6) + .1;
  let seilHand: number = -1;
  const s = { /** Kern L: Seite, auf der das Tier vor der Person zu sehen ist: 1 rechts, -1 links; schatten: wo der Blick der Kamera über die Person hinweg den Weg neben dem Tier trifft, quer zur Wegmitte */ quer: 1, schatten: 0, modus: 'neben' as Platzierung, bleib: 0, hand: -1 as 1 | -1, vor: M.vor[J], rel: neben, /** wirklicher Abstand quer, nach allen Wänden */ x: neben, relV: 0, seitV: 0, tempo: 0, yaw: 0, steh: 0, auf: 0, zustand: '' as string, uhr: seed * 7.3 % 20, sicht: 1, wechsel: 0, neu: true, leine: 0, seite: 0, handU: 0, wandU: 0, /** so weit steht die Figur neben dem gemeldeten Ort auf der Strecke */ ab: 0, /** so viele Meter musste das Tier zuletzt herangeholt werden, weil die Leine sonst zu lang wäre */ kurz: 0, /** Giraffe und Elefant gehen auf schmalem Weg ohne Strick voraus: Von hinten liefe er durch ihren Leib */ los: false, knoten: -1, blickT: 2, schnupper: 12 + seed % 9 };
  const p = V(), q = V(), r = V(), hx = V(), hier = V(), alt = V(), faust = V(), hand = V(), zug = V(), band = V(), kopf = V(), griff = { seite: -1 as 1 | -1, ziel: V(-M.faust[0], M.faust[1], M.faust[2]), stark: 1 }, st = [-.5, -.25, 0, .25, .5].map(k => ({ z: k * Math.max(plan.masse.laenge, .5), y: 0 })), kaps: Kapsel[] = KOERPER[tier.art].map(k => ({ a: V(), b: V(), r: k[2] * B })), leib: Kapsel[] = (bike ? [.33, .08, .33, .17, .07] : [.1, .15]).map(r => ({ a: V(), b: V(), r })), alle = [...kaps, ...leib], /** Für das Seil etwas dicker: Es bleibt gut 2 cm von Fell und Körper weg */ seilKaps: Kapsel[] = alle.map((k, i) => ({ a: k.a, b: k.b, r: k.r + (i >= kaps.length ? 0 : tier.art === 'elefant' && i > 2 && i < 6 ? .05 : .018) })); // nur am Tier: Um die Person herum würde der Strick sonst nach einer Kehrtwende zu lang // der Rüssel schwingt: Dort hält der Strick 5 cm Abstand, sonst streift er ihn zwischen zwei Bildern
  const versatz = vornSeit(tier.art, sport); const wand: Wand = { nx: 0, nz: 1, d: 0 }; let quer = 0, cosY = 1, sinY = 0, genau: ((x: number, z: number) => number) | null = null;
  const boden = (x: number, z: number) => { const u = (x - p.x) * sinY + (z - p.z) * cosY, w = (x - p.x) * -cosY + (z - p.z) * sinY; let i = 0; while (i < 3 && u > st[i + 1].z) i++; const f = (u - st[i].z) / (st[i + 1].z - st[i].z); return st[i].y + (st[i + 1].y - st[i].y) * f + quer * w; }; t.boden = (x, z) => genau ? genau(x, z) : boden(x, z);
  const laut = (a: number, b: number) => Math.sin(s.uhr * a + seed) * .6 + Math.sin(s.uhr * b + seed * 2.1) * .4;

  /** Passt das Tier auf den nächsten Metern neben die Person? h: -1 rechts, 1 links */
  const passt = (l: Lage, h: 1 | -1, weit: number, luft: number): boolean => {
    /* Immer ab dem Platz neben der Person und Meter für Meter: Sonst sah die Prüfung von vorn eine Engstelle nicht, die sie von der Seite gleich darauf fand, und das Tier sprang hin und her */ const a0 = Math.min(M.vor[J] - plan.masse.laenge / 2, s.neu ? 9 : s.vor - plan.masse.laenge / 2), ende = Math.max(M.vor[J], s.neu ? -9 : s.vor) + weit, n = klemm(Math.ceil(ende - a0), 1, 40), breit = neben + B / 2 + luft; for (let i = 0; i <= n; i++) {
      const a = a0 + (ende - a0) * i / n, [li, re] = l.frei(a), mein = h < 0 ? re : li, dein = h < 0 ? li : re, ich = -h * l.seite; // Platz auf der Tierseite, auf der anderen, und wo die Person geht (zur Tierseite positiv)
      if (mein + Math.max(0, dein - halb - .1) < breit || (i === 0 && ich + breit - .1 > mein)) return false; if (l.hoch && l.hoch(a) < tiefste + .1) return false;
      if (!hund) { const x = l.seite - h * neben; l.weg(a - .6, x, q); l.weg(a + .6, x, r); if (Math.hypot(r.x - q.x, r.z - q.z) < .45) return false; } } // In sehr engen Kehren kommt ein großes Tier innen nicht mit
    const x = l.seite - h * neben; for (const o of l.andere ?? []) if (Math.abs(o.voraus - M.vor[J]) < o.lang + plan.masse.laenge * .5 + .5 + Math.min(4, l.v * .6) && Math.abs(o.seite - x) < o.halb + B / 2 + luft) return false; return true; };

  /** Wo die Person gehen soll, damit das Tier Platz hat: neben ihr, und vor ihr auf seiner Seite. Kern L: Vor ihr weicht sie dafür zur anderen Seite aus, bis 6 cm an den Rand */
  const seite = (soll: number, frei: Lage['frei'], v: number): number => { let links = 99, rechts = 99; const bis = Math.max(4, v * 2.5) + Math.max(0, s.vor + plan.masse.laenge / 2) /* Das Tier ist vor der Person an der Engstelle */; for (let a = s.sicht > .1 ? Math.min(0, s.vor - plan.masse.laenge / 2) : 0; a < bis + 1; a += 1) { const [x, y] = frei(Math.min(a, bis)); links = Math.min(links, x); rechts = Math.min(rechts, y); } const li = -Math.max(0, links - .45), re = Math.max(li, rechts - .45); if (s.modus === 'vorn') { const eng = B / 2 + .06 + versatz, l = -Math.max(0, links - halb - .06), r = Math.max(l, rechts - halb - .06); if (s.quer < 0) return klemm(Math.max(soll, eng - links), l, r); return klemm(Math.min(soll, rechts - eng), l, Math.max(l, Math.min(r, rechts - (neben + B / 2 + .08)))); } return klemm(soll, li, Math.max(li, Math.min(re, rechts - (neben + B / 2 + .08)))); };

  /** Die Welt zeichnet die Person nicht immer dort, wo die Strecke sie meldet: In einer engen Reihe rückt sie um mehrere Meter nach hinten. Das Tier richtet sich nach der Figur, sonst spannt sich die Leine über die ganze Lücke. So viele Meter steht die Figur vor (+) oder hinter (-) dem gemeldeten Ort */
  const versetzt = (l: Lage): number => { const o = l.figur.root.position; let ab = 0; for (let i = 0; i < 6; i++) { l.weg(ab - .4, l.seite, q); l.weg(ab + .4, l.seite, r); hx.subVectors(r, q).setY(0); const n = hx.length(); if (n < 1e-4) break; l.weg(ab, l.seite, q); const e = ((o.x - q.x) * hx.x + (o.z - q.z) * hx.z) / n; ab += e; if (Math.abs(e) < .01) break; } return Math.abs(ab) > .03 ? ab : 0; };
  const fern = {} as Lage;

  function update(dt0: number, l0: Lage) {
    let l = l0; const ab = versetzt(l0); if (ab) { Object.assign(fern, l0); fern.weg = (a, x, z) => l0.weg(a + ab, x, z); fern.frei = a => l0.frei(a + ab); fern.saum = l0.saum ? a => l0.saum!(a + ab) : undefined; fern.hoch = l0.hoch ? a => l0.hoch!(a + ab) : undefined; fern.andere = l0.andere?.map(o => ({ ...o, voraus: o.voraus - ab })); l = fern; } s.ab = ab;
    const dt = Math.min(dt0, .1), v = Math.max(0, l.v), steht = v < .15; s.uhr += dt; s.steh = steht ? l.pause ?? s.steh + dt : 0; if (s.neu) s.seite = l.seite;
    // ---- Neben oder vor der Person ----
    const schnell = gross ? (bike ? 1.1 : .7) + .05 * v : (bike ? 1.5 : .9) + .06 * v, querV = gross ? .3 + .08 * v : .45 + .12 * v, dauer = Math.abs(vornVor - M.vor[J]) / schnell + neben / querV + (gross ? 2 : 1.1) + schnell / M.acc * .5, weit = v * dauer + 2; s.wechsel -= dt; s.bleib -= dt; let frei = s.vor - plan.masse.laenge / 2 > (bike ? .92 : .3);
    if (s.modus === 'neben') { if (!passt(l, s.hand, weit, s.bleib > 0 ? -.12 : .02) /* frisch zurück neben der Person: ein paar Sekunden bleibt es dort, solange es nicht deutlich zu eng wird */) { s.modus = 'vorn'; s.wechsel = klemm(14 / Math.max(v, .5), 4, 10); /* vorn bleiben, bis der Weg ein gutes Stück breit ist: In Gassen mit Ecken alle paar Meter wechselte es sonst ständig */ } }
    else if (s.wechsel <= 0 || s.neu) for (const h of (bike || tier.art === 'elefant' ? [-1] : [-1, 1]) as (1 | -1)[]) if ((h === s.hand || frei) && passt(l, h, weit + Math.max(v * 6, 12), .2)) { s.hand = h; s.modus = 'neben'; s.bleib = 3; break; }
    if (s.neu) frei = s.modus === 'vorn'; // Erscheint es gleich vor der Person, steht es vom ersten Bild an dort
    // Sind dort schon andere, rückt es weiter vor
    let voraus = vornVor; if (s.modus === 'vorn') for (const o of l.andere ?? []) if (o.voraus > .8 && Math.abs(o.seite - l.seite) < o.halb + B / 2 && Math.abs(o.voraus - voraus) < o.lang + plan.masse.laenge / 2 + .3) voraus = Math.min(vornVor + (gross ? .9 : M.leine[J] * .3), o.voraus + o.lang + plan.masse.laenge / 2 + .4);
    const zielRel = -s.hand * neben, daneben = Math.sign(s.rel) === -s.hand && Math.abs(s.rel) > neben - .06; let zv = s.modus === 'vorn' ? voraus : daneben || !frei ? M.vor[J] : Math.max(voraus - .1, s.vor), zr = s.modus === 'vorn' && frei ? s.quer * versatz : s.modus === 'neben' && (frei || daneben) ? zielRel : (Math.sign(s.rel) || -s.hand) * neben;
    // Engstellen voraus: rechtzeitig in die Mitte rücken
    { let li = 99, re = 99, sl = 99, sr = 99; for (let a = s.vor - plan.masse.laenge / 2, e = s.vor + plan.masse.laenge / 2 + Math.max(2, v * 2); a <= e; a += 1) { const f = l.frei(a), w = l.saum?.(a) ?? NICHTS; li = Math.min(li, f[0]); re = Math.min(re, f[1]); sl = Math.min(sl, f[0] + w[0]); sr = Math.min(sr, f[1] + w[1]); }
      if (s.modus !== 'vorn') { s.quer = -s.hand; s.schatten = l.seite; }
      else if (sl + sr > B + .1 && frei) { /* Kern L: Auf gebogenem Weg liegt „vor der Person“ woanders als „hinter ihr im Blick“. Darum zählt der Strahl von der Kamera über die Person */ const o = l.figur.root.position; l.weg(-KAMERA[sport], l.seite * .5, q); hx.subVectors(o, q).setY(0); const n = hx.length(); if (n > 1) { hx.divideScalar(n); l.weg(s.vor - .2, 0, r); l.weg(s.vor + .2, 0, p); const wx = p.x - r.x, wz = p.z - r.z, wl = Math.hypot(wx, wz) || 1, mx = (p.x + r.x) / 2, mz = (p.z + r.z) / 2, quer = (mx - q.x) * -hx.z + (mz - q.z) * hx.x, cos = Math.max(.5, Math.abs((wx * hx.x + wz * hx.z) / wl)); s.schatten += (klemm(-quer / cos, -1.5, 1.5) - s.schatten) * (s.neu ? 1 : 1 - Math.exp(-dt * 1.5)); }
        const a = -sl + B / 2 + .06, b = sr - B / 2 - .06, x = (h: number) => klemm(s.schatten + h * (versatz + .12), a, b), gut = (h: number) => (x(h) - s.schatten) * h; if (!bike && tier.art !== 'elefant' && gut(s.quer) < versatz * .75 && gut(-s.quer) > gut(s.quer) + .15) s.quer = -s.quer; zr = x(s.quer) - l.seite; } }
    if (s.modus === 'neben') { zv += laut(.23, .61) * (bike ? .04 : hund ? .16 : .1); zr += Math.sign(zr) * (.035 + laut(.31, .47) * .035); }
    // ---- Aufstehen, bevor es losgeht ----
    if (!steht && (s.zustand === 'Sitzen' || s.zustand === 'Liegen')) s.auf = s.zustand === 'Liegen' ? aufDauer : .55; if (s.auf > 0) s.auf -= dt; const haelt = s.auf > 0;
    // ---- Längs: nie rückwärts, sanft beschleunigt ----
    const e = zv - s.vor; const soll = steht && Math.abs(e) < .5 ? 0 : klemm(e * 1.3, -Math.min(v, schnell), schnell * (steht ? .9 : 1.25)), da = M.acc * dt * (steht ? 2.5 : 1); s.relV = haelt ? -v : Math.max(s.relV + klemm(soll - s.relV, -da, da), -v); s.vor += s.relV * dt;
    if (s.modus === 'neben' && !frei) { const tief = M.vor[J] - M.leine[J] + (bike ? .35 : .5); if (s.vor < tief) s.relV = Math.max(s.relV, Math.min(schnell, (tief - s.vor) * 4)); } // nie von einem Bild zum nächsten versetzen: Es holt auf
    const va = v + s.relV;
    // ---- Quer: nur im Gehen, höchstens schräg ----
    const qm = Math.min(querV, (gross ? .35 : .5) * va), qa = (gross ? 1.1 : 4) * dt, qk = va > .12 ? klemm((zr - s.rel) * (gross ? 1.2 : 1.8), -qm, qm) : 0; s.seitV = va > .12 ? s.seitV + klemm(qk - s.seitV, -qa, qa) : 0; s.rel += s.seitV * dt; if (s.neu) { s.vor = zv; s.rel = zr; s.relV = s.seitV = 0; }
    // ---- Enge und niedrige Stellen ----
    let li = 99, re = 99, sli = 99, sre = 99, decke = 99; for (const k of [-.5, -.25, 0, .25, .5]) { const a = s.vor + k * plan.masse.laenge, w = l.frei(a), m = l.saum?.(a) ?? NICHTS; li = Math.min(li, w[0]); re = Math.min(re, w[1]); sli = Math.min(sli, w[0] + m[0]); sre = Math.min(sre, w[1] + m[1]); if (l.hoch) decke = Math.min(decke, l.hoch(a), l.hoch(a + 1.5 + v)); }
    /* Kern L: Auf offener Wiese darf ein breites Tier über den Wegrand hinaus treten, sonst verschwände der Elefant auf jedem Pfad */ const eng = s.modus === 'vorn' ? sli + sre : li + re; /* Hund und Lama zwängen sich durch, statt zu verschwinden: Ausgeblendet wird erst, wenn kaum mehr als die halbe Breite frei ist */ const knapp = B * (gross ? .96 : .6); s.sicht = s.neu ? +(eng >= knapp && decke >= tiefste) : klemm(s.sicht + (eng < knapp || decke < tiefste ? -dt : dt) / .5, 0, 1); t.senken = decke < hoehe + .25 ? 1 : 0; t.sichtbar = s.sicht;
    if (l.saum && s.modus === 'vorn') { let sl = 99, sr = 99; for (const k of [-.5, 0, .5]) { const a = s.vor + k * plan.masse.laenge, w = l.frei(a), m = l.saum(a); sl = Math.min(sl, w[0] + m[0]); sr = Math.min(sr, w[1] + m[1]); } li = Math.max(li, sl); re = Math.max(re, sr); }
    let x = l.seite + s.rel; if (eng > B + .1) x = klemm(x, -li + B / 2 + .04, re - B / 2 - .04); if (!frei) { const d = x - l.seite, m = halb + B / 2 + .02; if (Math.abs(d) < m) x = l.seite + (Math.sign(s.rel) || -s.hand) * m; } s.x = x - l.seite;
    // ---- Lage, Richtung, Boden ----
    const L2 = Math.max(.3, plan.masse.laenge * .3); l.weg(s.vor - L2, x, q); l.weg(s.vor + L2, x, r); hx.subVectors(r, q).setY(0); const lang = hx.length(), kurve = klemm(lang / (2 * L2), .3, 2); if (lang > .02) hx.divideScalar(lang); else hx.set(Math.sin(s.yaw), 0, Math.cos(s.yaw)); const richtung = Math.atan2(hx.x, hx.z);
    l.weg(s.vor, x, p); const sprung = !s.neu && p.distanceTo(t.root.position) > .6 + (v + 4) * dt; /* Wende von einem Bild zum nächsten: Tier und Seil sofort richtig herum */ const dSeite = dt > 0 ? klemm((l.seite - s.seite) / dt, -2, 2) : 0; s.seite = l.seite; const seitlich = va > .1 ? s.seitV + dSeite * .8 : 0, ang = richtung - klemm(Math.atan2(seitlich, Math.max(va, .6)), -.55, .55), dy = Math.atan2(Math.sin(ang - s.yaw), Math.cos(ang - s.yaw)); // nach rechts heißt: kleinerer Winkel
    s.yaw += s.neu || sprung ? dy : klemm(dy * (1 - Math.exp(-dt * 7)), -2.6 * dt, 2.6 * dt); sinY = Math.sin(s.yaw); cosY = Math.cos(s.yaw); for (const k of st) k.y = l.weg(s.vor + k.z, x, q).y; quer = klemm((l.weg(s.vor, x + .3, q).y - l.weg(s.vor, x - .3, r).y) / .6, -.5, .5); genau = l.boden ?? null; if (genau) p.y = genau(p.x, p.z);
    t.root.position.copy(p); t.root.rotation.y = s.yaw; s.tempo = Math.hypot(va * kurve, seitlich); if (va < .1) s.tempo = 0;
    // ---- Was es tut ----
    const F = l.figur, fr = F.root; kopf.set(0, 1.55, 0).applyQuaternion(fr.quaternion).add(fr.position); let z: string | undefined; const ruht = s.tempo === 0;
    if (ruht) { if (hund) z = s.steh < (bike ? 5 : 2.5) ? 'Stehen' : s.steh > 75 && !bike ? 'Liegen' : 'Sitzen'; else if (!l.wiese) { z = STIMMUNG[Math.floor((s.uhr + seed) / 6) % 4]; if (z === 'Umsehen' && tier.art === 'elefant') z = 'Stehen'; } } // beim Umsehen schwingt der Rüssel bis zur Person
    else if (hund && !bike && v < 1.9 && v > .3 && s.modus === 'neben') { s.schnupper -= dt; if (s.schnupper < 0) { z = 'Schnuppern'; if (s.schnupper < -2.6) s.schnupper = 22 + (Math.sin(s.uhr * 7) + 1) * 12; } }
    if (haelt) z = 'Stehen'; s.blickT -= dt; if (s.blickT < -2.4) s.blickT = (ruht ? 5 : 14) + (Math.sin(s.uhr * 5 + seed) + 1) * 5; t.blick = s.blickT < 0 && tier.art !== 'elefant' && z !== 'Schnuppern' && s.modus === 'neben' ? kopf : null; s.zustand = z ?? ''; t.update(dt0, haelt ? 0 : s.tempo, z as never);
    // ---- Hand und Leine ----
    s.los = gross && s.vor > M.vor[J] + .6; if (s.los) seil.loslassen();
    const hin = s.modus === 'vorn' && frei ? 1 : 0; s.handU += klemm(hin - s.handU, -dt * 2, dt * 2); griff.seite = s.hand; griff.ziel.set(s.hand * (M.faust[0] + .03 * s.handU), M.faust[1] - .06 * s.handU + (steht ? 0 : Math.sin(s.uhr * 5.1) * .008), M.faust[2] + .08 * s.handU); if (!bike) F.halt(s.sicht > .3 && !s.los ? griff : null);
    hier.copy(fr.position); const andere = s.hand !== seilHand; seilHand = s.hand; /* Wechselt die Hand, hängt der Strick neu: sonst liegt er um den Bauch der Person */ if (s.neu || sprung || andere || hier.distanceTo(alt) > .6 + (v + 4) * dt) seil.loslassen(); else seil.schieben(hier.x - alt.x, hier.y - alt.y, hier.z - alt.z); alt.copy(hier); (!bike ? F.hand(griff.seite, faust) : hund ? faust.copy(ARM.ende) : F.hand(-1, faust).add(LENKER)).applyQuaternion(fr.quaternion).add(fr.position); hand.copy(faust);
    t.anker(an, band); if (tier.art === 'elefant') { s.knoten = s.hand; /* Der Knoten bleibt immer auf der Seite der Person, er springt und gleitet nie. Geht der Elefant vor ihr, hält er sich einen halben Meter zur Seite (versatz), und der Strick läuft an seiner Flanke nach vorn */ band.x -= cosY * .55 * s.knoten + sinY * .1; band.z += sinY * .55 * s.knoten - cosY * .1; band.y += .7; } // am Elefanten sitzt der Strick außen am Halsband, unter dem Ohr: Er kommt von hinten an der Flanke entlang, weiter vorn liefe er durch Brust und Bein
    if (!bike) { zug.subVectors(band, hand).normalize(); zug.y -= .8; zug.normalize(); faust.copy(hand).addScaledVector(zug, GRIFF - .015); } // Die Hand hält die Schlaufe am Ende, das Band beginnt darunter
    KOERPER[tier.art].forEach((k, i) => { t.knochen(k[0], kaps[i].a); t.knochen(k[1], kaps[i].b); if (k[3]) { kaps[i].a.y -= k[3] * B; kaps[i].b.y -= k[3] * B; } });
    if (bike) { leib[0].a.set(0, .34, -.52); leib[0].b.set(0, .34, -.48); leib[1].a.set(-.13, .9, -.25); leib[1].b.set(-.13, .35, -.05); leib[2].a.set(0, .34, .51); leib[2].b.set(0, .34, .55); leib[3].a.set(0, .95, -.22); leib[3].b.set(0, 1.32, .12); leib[4].a.set(-.18, 1.32, .1); leib[4].b.set(-.24, 1.12, .28); } /* Räder, Bein, Rumpf, Oberarm */ else { leib[0].a.set(0, .92, 0); leib[0].b.set(0, .15, 0); leib[1].a.set(0, 1, 0); leib[1].b.set(0, 1.4, .03); } for (const c of leib) { c.a.applyQuaternion(fr.quaternion).add(fr.position); c.b.applyQuaternion(fr.quaternion).add(fr.position); }
    /* Nie länger als die Leine ist: Reicht sie nicht, rückt das Tier in seiner Laufrichtung an die Hand heran, ehe sich der Strick spannt */ s.kurz = 0; { const wx = band.x - faust.x, wy = band.y - faust.y, wz = band.z - faust.z, w2 = wx * wx + wy * wy + wz * wz, max = leineVorn - .02; if (w2 > max * max) { const a = wx * sinY + wz * cosY, dis = a * a - (w2 - max * max), k = dis > 0 ? -a + Math.sign(a) * Math.sqrt(dis) : -a; s.kurz = k; s.vor += k; if (Math.sign(s.relV) !== Math.sign(k)) s.relV = 0; const kx = sinY * k, kz = cosY * k; t.root.position.x += kx; t.root.position.z += kz; p.x += kx; p.z += kz; band.x += kx; band.z += kz; for (const o of kaps) { o.a.x += kx; o.a.z += kz; o.b.x += kx; o.b.z += kz; } } }
    const c = faust.distanceTo(band), sollL = Math.min(/* Beim Zurückfallen neben die Person wird die Leine erst dort wieder kurz, sonst strafft sie sich mit einem Ruck */ s.vor > M.vor[J] + .25 ? leineVorn : M.leine[J], c * (hund && !bike ? 1.06 : tier.art === 'giraffe' ? 1.075 : gross ? 1.045 : 1.07) + (tier.art === 'giraffe' ? .1 : bike ? .05 : gross || hund ? .08 : .12)); s.leine = klemm(s.leine + (sollL - s.leine) * (s.neu ? 1 : 1 - Math.exp(-dt * 12)), c * 1.012, c * 1.3); // nie viel länger als nötig, auch nicht nach einem Sprung
    const luft = Math.min(7, v * v * .022); if (tier.art === 'elefant') { s.wandU = s.neu ? hin : s.wandU + klemm(hin - s.wandU, -dt * 1.2, dt * 1.2); const u = s.wandU, k = Math.sign(s.knoten) || -1, ax = sinY * (1 - u) - cosY * k * u, az = cosY * (1 - u) + sinY * k * u, al = Math.hypot(ax, az), nx = ax / al, nz = az / al, m = t.root.position.x * nx + t.root.position.z * nz; wand.nx = nx; wand.nz = nz; wand.d = Math.min(faust.x * nx + faust.z * nz, band.x * nx + band.z * nz, m + .27 + (1 - u) * 4) - (.1 - .07 * u); } // Neben der Person hängt der Strick vor den Vorderbeinen, nie dahinter. Geht der Elefant vor ihr, läuft er auf der Seite des Knotens an der Flanke entlang. Die Grenze dreht in knapp einer Sekunde von der einen Lage in die andere, sie springt nicht
    
    { const z = !hund ? .018 : s.modus === 'vorn' ? .018 : 0; for (let i = 0; i < kaps.length; i++) { seilKaps[i].r = kaps[i].r + (tier.art === 'elefant' && i > 2 && i < 6 ? .05 : z); if (tier.art === 'elefant' && i < 3) seilKaps[i].r = Math.min(seilKaps[i].r, Math.max(.02, lotAuf(kaps[i], band.x, band.y, band.z, q) - .025)); } } // Neben der Person kommt die Leine von oben und liegt am Nacken des Hundes an, vor ihr hält sie Abstand. Beim Elefanten sitzt der Knoten tief in den Kugeln von Brust und Hals: Für das Seil reichen sie nur bis an ihn heran, sonst drücken sie die letzten Seilpunkte vom Knoten weg, und die zucken
    seil.schritt(dt, faust, band, s.leine, Math.min(fr.position.y, boden(band.x, band.z)), seilKaps, -Math.sin(richtung) * luft, -Math.cos(richtung) * luft, tier.art === 'elefant' ? wand : null); s.neu = false;
  }

  // ---- Kamera ----
  const imTier = (o: Vector3, luft: number) => { for (const k of kaps) if (streckeZu(k, o, o) < k.r + luft) return true; return false; }, k1 = V(), k2 = V(), vers = V(), ziel = V(), mitte = V(), schau = V(), rechts = V(), auf = V(), schauZiel = V(), best = { a: 0, h: 0, f: 1 };
  /** Verdeckt das Tier Kopf oder Brust, von o aus gesehen, oder steckt o im Tier? */
  const zu = (o: Vector3, m: Vector3) => { if (imTier(o, .45)) return true; k1.set(m.x, m.y + 1.6, m.z); k2.set(m.x, m.y + 1.15, m.z); for (const k of kaps) if (streckeZu(k, o, k1) < k.r + .06 || streckeZu(k, o, k2) < k.r + .06) return true; return false; };
  const drehe = (pos: Vector3, m: Vector3, a: number, h: number, o: Vector3, f = 1) => { const dx = pos.x - m.x, dy = pos.y - m.y - 1.2, dz = pos.z - m.z, l = Math.hypot(dx, dz) || 1e-6, w = Math.atan2(dx, dz) + a, L = Math.hypot(l, dy) * f, n = klemm(Math.atan2(dy, l) + h, -1.2, 1.35); return o.set(m.x + Math.sin(w) * Math.cos(n) * L, m.y + 1.2 + Math.sin(n) * L, m.z + Math.cos(w) * Math.cos(n) * L); };
  /** Liegen Person und Tier ganz im Bild, wenn die Kamera in o steht und nach z schaut? */
  const imBild = (o: Vector3, z: Vector3, m: Vector3, tx: number, ty: number, ob: number) => {
    schau.subVectors(z, o).normalize(); rechts.set(-schau.z, 0, schau.x).normalize(); auf.crossVectors(rechts, schau); const sx = Math.hypot(1, tx), sy = Math.hypot(1, ty); const drin = (x: number, y: number, w: number, r: number) => { const dx = x - o.x, dy = y - o.y, dz = w - o.z, t = dx * schau.x + dy * schau.y + dz * schau.z; return t > .3 && Math.abs(dx * rechts.x + dz * rechts.z) + r * sx < t * tx && (h => h + r * sy < t * ob && r * sy - h < t * ty)(dx * auf.x + dy * auf.y + dz * auf.z); };
    if (!drin(m.x, m.y + .12, m.z, .12) || !drin(m.x, m.y + 1.62, m.z, .16)) return false; for (const k of kaps) if (!drin(k.a.x, k.a.y, k.a.z, k.r) || !drin(k.b.x, k.b.y, k.b.z, k.r)) return false; return true; };
  function kamera(pos: Vector3, m: Vector3, breit: number, blick?: Vector3, bild?: Bild) {
    if (s.sicht < .3 || Math.hypot(pos.x - m.x, pos.z - m.z) < 1.2) { best.a = best.h = 0; best.f = 1; return; } let kost = 1e9, ba = 0, bh = 0, bf = 1, bw = 0; const rahmen = gross || tier.art === 'lama' && !!bild;
    if (!rahmen) { for (const h of [0, .15, .3, .5, .7, .9, 1.1]) for (const a of [0, .18, -.18, .36, -.36, .55, -.55, .8, -.8, 1.1, -1.1, 1.5, -1.5]) { const k = Math.abs(a) * (breit < 4 ? 2.2 : .9) + h * 1.05 + (Math.abs(a - best.a) + Math.abs(h - best.h)) * .35; if (k >= kost || zu(drehe(pos, m, a, h, vers), m)) continue; kost = k; ba = a; bh = h; } }
    else { // Lama und große Tiere: neben der Person zurück und höher, bis beide ganz im Bild sind
      const ty = Math.tan(((bild?.fov ?? 48) / 2 - 2) * Math.PI / 180), tx = ty * (bild?.aspect ?? 1.6) * (1 - (bild?.rand ?? 0)), ob = ty * (1 - 2 * (bild?.hoch ?? 0)); ziel.copy(blick ?? vers.set(m.x, m.y + 1.2, m.z)); mitte.set(0, 0, 0); let lo = 1e9, hi = -1e9; for (const k of kaps) { mitte.x += (k.a.x + k.b.x) / 2; mitte.z += (k.a.z + k.b.z) / 2; lo = Math.min(lo, k.a.y - k.r, k.b.y - k.r); hi = Math.max(hi, k.a.y + k.r, k.b.y + k.r); } mitte.set((mitte.x / kaps.length + m.x) / 2, (Math.min(lo, m.y) + Math.max(hi, m.y + 1.8)) / 2, (mitte.z / kaps.length + m.z) / 2);
      const weg = (o: Vector3, w: number) => { const l = o.distanceTo(ziel); return k2.subVectors(mitte, o).normalize().multiplyScalar(l * w).addScaledVector(k1.subVectors(ziel, o), 1 - w).add(o); };
      for (const f of [1, 1.2, 1.4, 1.65, 1.9, 2.2, 2.5, 2.9, 3.4]) for (const h of [0, .08, .16, .26, .4]) for (const a of [0, .15, -.15, .32, -.32, .55, -.55]) for (const w of !blick ? [0] : [0, .5, 1]) {
        const k = Math.abs(a) * (breit < 4 ? 2.2 : .9) + h * .8 + Math.abs(Math.log(f)) * .7 + w * .15 + (Math.abs(a - best.a) + Math.abs(h - best.h) + Math.abs(f - best.f) * .5) * .3; if (k >= kost) continue; drehe(pos, m, a, h, vers, f); if (!imBild(vers, schauZiel.copy(weg(vers, blick ? w : 1)), m, tx, ty, ob)) continue; if (zu(vers, m)) continue; kost = k; ba = a; bh = h; bf = f; bw = w; } }
    if (kost > 1e8) { ba = best.a; bh = gross ? .5 : 1.1; bf = gross ? 2.2 : best.f; } best.a = ba; best.h = bh; best.f = bf; if (ba || bh || bf !== 1) pos.copy(drehe(pos, m, ba, bh, vers, bf)); if (blick && bw) { const l = pos.distanceTo(blick); k2.subVectors(mitte, pos).normalize().multiplyScalar(l * bw); blick.sub(pos).multiplyScalar(1 - bw).add(k2).add(pos); } }
  function raus(eye: Vector3) { if (s.sicht < .3) return; for (let i = 0; i < 3; i++) for (const k of kaps) { const dx = k.b.x - k.a.x, dy = k.b.y - k.a.y, dz = k.b.z - k.a.z, u = klemm(((eye.x - k.a.x) * dx + (eye.y - k.a.y) * dy + (eye.z - k.a.z) * dz) / (dx * dx + dy * dy + dz * dz || 1e-9), 0, 1), x = eye.x - k.a.x - dx * u, y = eye.y - k.a.y - dy * u, z = eye.z - k.a.z - dz * u, d = Math.hypot(x, y, z), r0 = k.r + .3; if (d < r0) { const f = d > 1e-4 ? (r0 - d) / d : 0; eye.x += x * f; eye.y += d > 1e-4 ? y * f : r0; eye.z += z * f; } } }
  return { update, seite, kamera, raus, zu, s, M, leineVorn, kaps, alle, faust, hand, zug, band, neben, vornVor, get platz(): Belegt { return { voraus: s.vor, seite: s.seite + s.x, halb: B / 2, lang: plan.masse.laenge / 2 }; } };
}

/** Handschlaufe: quer zur Hand und in Zugrichtung, in m. Beginnt und endet dort, wo das Band ansetzt */
const GRIFF = .105, SCHLAUFE = [[.001, GRIFF], [.004, .086], [.024, .056], [.042, .024], [.045, .004], [.034, -.005], [.012, -.006], [-.012, -.006], [-.034, -.005], [-.045, .004], [-.042, .024], [-.024, .056], [-.004, .086], [-.001, GRIFF]] as const;

/** Weicher Bodenschatten für die Stufen 0 und 1, in denen das Tier selbst keinen wirft. Ohne ihn schwebt es über dem Weg */
let FLECK: BufferGeometry | null = null;
const fleck = () => {
  if (FLECK) return FLECK; const n = 22, ringe = [[.38, .82], [.7, .34], [1, 0]], pos = [0, 0, 0], col = [0, 0, 0, 1], idx: number[] = [];
  ringe.forEach(([r, a], k) => { for (let i = 0; i < n; i++) { const w = i / n * Math.PI * 2, c = 1 + k * n + i, d = 1 + k * n + (i + 1) % n; pos.push(Math.cos(w) * r, 0, Math.sin(w) * r); col.push(0, 0, 0, a); if (!k) idx.push(0, d, c); else idx.push(c - n, d - n, d, c - n, d, c); } });
  FLECK = new BufferGeometry(); FLECK.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); FLECK.setAttribute('color', new BufferAttribute(new Float32Array(col), 4)); FLECK.setIndex(idx); return FLECK;
};
/** text: Textform aus tierwahl.ts (Live-Daten, Einstellungen) oder fertig gelesen. null bei Unbekanntem: dann kommt kein Tier */
export function begleiter(text: string | Begleittier | null | undefined, sport: 'run' | 'bike', o: { tier: Stufe; seed?: number }): Begleiter | null {
  const tier = typeof text === 'string' ? liesTier(text) : text ?? null; if (!tier) return null;
  const root = new Group(), w = modell(tier), seil = new Seil(sport === 'bike' && tier.art === 'hund' ? 9 : 17), arm = new Group(), muell: { dispose(): void }[] = [], stoff = (c: string, roughness: number, metalness = 0) => { const m = new MeshStandardMaterial({ color: c, roughness, metalness }); muell.push(m); return m; }; root.name = 'begleiter'; root.visible = false;
  let stufe = o.tier, tot = false, f: ReturnType<typeof fuehre> | null = null, t: Modell | null = null, B = 0, L: Leine | null = null, schlaufe: Leine | null = null, letzte: Pick<Figure, 'halt'> | null = null, breit = 9; const d = new Vector3(), e = new Vector3(), ring = { p: new Float32Array(SCHLAUFE.length * 3) };
  const dunkel = new MeshBasicMaterial({ color: '#000000', vertexColors: true, transparent: true, opacity: .34, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), schatten = new Mesh(fleck(), dunkel), lage = new Matrix4(), hoch = new Vector3(); muell.push(dunkel); schatten.renderOrder = 1; schatten.matrixAutoUpdate = false; schatten.name = 'begleiter-schatten'; let halbL = .5, halbB = .2; root.add(schatten);
  /** Legt den Fleck unter das Tier, der Neigung des Bodens nach */
  const werfen = (T: Modell, sicht: number) => {
    schatten.visible = stufe < 2 && sicht > .35; for (const x of [L, schlaufe]) if (x) x.mesh.castShadow = stufe > 1; // sonst läge der Schatten der Leine allein auf dem Weg
    if (!schatten.visible) return; const o = T.root.position, s = Math.sin(T.root.rotation.y), c = Math.cos(T.root.rotation.y), h = (u: number, w: number) => T.boden?.(o.x + s * u + c * w, o.z + c * u - s * w) ?? o.y;
    const v = h(halbL, 0), z = h(-halbL, 0), a = h(0, halbB), b = h(0, -halbB); d.set(c * halbB, (a - b) / 2, -s * halbB); e.set(s * halbL, (v - z) / 2, c * halbL); hoch.crossVectors(e, d).normalize(); schatten.matrix.copy(lage.makeBasis(d, hoch, e)).setPosition(o.x, (v + z + a + b) / 4 + .025, o.z);
  };
  if (sport === 'bike' && tier.art === 'hund') { const g = armform(); for (const [geo, m] of [[g.stahl, stoff('#c3c8d0', .32, .75)], [g.schwarz, stoff('#15171c', .5, .15)]] as const) { const x = new Mesh(geo, m); x.castShadow = true; arm.add(x); } root.add(arm); }
  /** Modell holen und das Tier samt Leine anlegen. Klappt es nicht, gibt es auch keine Leine */ let uhr: ReturnType<typeof setTimeout> | undefined;
  const holen = () => import('./tiere.ts').then(m => m.ladeTier(w.art, stufe)).then(art => {
    if (tot) return false; const plan = art.plan, M = mass(tier.art, plan.masse), an = M.an.find(a => a in plan.anker) ?? Object.keys(plan.anker)[0], zub = [an, 'halsband', 'halfter'].filter(z => plan.zubehoer?.[z]).slice(0, 1); B = plan.masse.breite; halbL = plan.masse.laenge * .56; halbB = B * .95;
    t = art.neu({ variante: w.variante, seed: o.seed ?? 1, zubehoer: zub, band: tier.band, tier: stufe }); f = fuehre(tier, sport, { t, plan, an }, seil, o.seed ?? 1); L = leine(tier.band, M.dick[0], M.dick[1], seil.n, stufe > 1 ? 3 : 2, stufe > 1 ? 8 : 5); root.add(t.root, L.mesh);
    if (sport === 'run') { schlaufe = leine(tier.band, M.dick[0], Math.min(M.dick[1], .004), SCHLAUFE.length, stufe > 1 ? 2 : 1, stufe > 1 ? 6 : 4); root.add(schlaufe.mesh); } root.visible = true; return true;
  });
  /** Noch einmal versuchen, ohne Meldung und ohne dass etwas darauf wartet: nach 5, 15 und 45 s */ const wieder = (n: number) => { if (tot || n > 2) return; uhr = setTimeout(() => { if (!tot) holen().catch(() => wieder(n + 1)); }, 5000 * 3 ** n); };
  const ready = holen().catch(e => { console.warn('Begleittier', w.art, e); wieder(0); return false; });
  return {
    root, ready, tier,
    update(dt, l) {
      if (!f || !L) return; letzte = l.figur; f.update(dt, l); const [a, b] = l.frei(0); breit = a + b;
      // Leine, Schlaufe und Schattenfleck gibt es nur, solange das Tier selbst gezeichnet wird
      const da = !!t?.gesehen, an = da && f.s.sicht > .5 && !f.s.los; if (t) werfen(t, da ? f.s.sicht : 0); L.mesh.visible = an; if (!da) l.figur.halt(null);
      if (sport === 'bike') { arm.position.copy(l.figur.root.position); arm.quaternion.copy(l.figur.root.quaternion); }
      if (!schlaufe) { if (an) L.zeichnen(seil); } else { schlaufe.mesh.visible = an; if (an) { const z = f.zug, h = f.hand; d.set(1, 0, 0).applyQuaternion(l.figur.root.quaternion); d.addScaledVector(z, -d.dot(z)).normalize(); e.crossVectors(d, z); SCHLAUFE.forEach(([x, y], i) => { ring.p[i * 3] = h.x + d.x * x + z.x * y; ring.p[i * 3 + 1] = h.y + d.y * x + z.y * y; ring.p[i * 3 + 2] = h.z + d.z * x + z.z * y; }); schlaufe.zeichnen(ring, e); L.zeichnen(seil, e); } }
    },
    seite(soll, frei, v) { if (f) return f.seite(soll, frei, v); /* Solange das Tier noch lädt: nur im Weg bleiben */ let links = 99, rechts = 99; const bis = Math.max(4, v * 2.5); for (let a = 0; a < bis + 1; a += 1) { const [x, y] = frei(Math.min(a, bis)); links = Math.min(links, x); rechts = Math.min(rechts, y); } const l = -Math.max(0, links - .45), r = Math.max(l, rechts - .45); return klemm(soll, l, r); },
    get breite() { return f ? f.neben + B / 2 + .08 : 0; }, get platz() { return f && f.s.sicht > .1 ? f.platz : null; },
    kamera(pos, m, blick, bild) { f?.kamera(pos, m, breit, blick, bild); }, raus(eye) { f?.raus(eye); },
    set(x) { if (x.tier !== undefined) { stufe = x.tier; t?.set({ tier: stufe }); } },
    dispose() { tot = true; clearTimeout(uhr); letzte?.halt(null); t?.dispose(); L?.dispose(); schlaufe?.dispose(); muell.forEach(x => x.dispose()); root.removeFromParent(); },
    get pruef() { return { modus: f?.s.modus ?? 'neben', hand: f?.s.hand ?? -1, vor: f?.s.vor ?? 0, rel: f?.s.rel ?? 0, leine: f?.s.leine ?? 0, sehne: f ? f.faust.distanceTo(f.band) : 0, tiefe: f ? seil.tiefe(f.alle) : 0, tempo: f?.s.tempo ?? 0, zustand: t?.zustand ?? '', sicht: f?.s.sicht ?? 0, x: t?.root.position.x ?? 0, z: t?.root.position.z ?? 0, yaw: f?.s.yaw ?? 0 }; },
  };
}

/** Für den Einbau: weg() zu einer Strecke aus worldgeo.ts. Über Anfang und Ende hinaus geht es gerade weiter */
export function wegAuf(pose: (d: number) => { x: number; y: number; z: number; hx: number; hz: number; slope: number }, d: number, total: number, hoch = .07): Lage['weg'] { return (voraus, seite, ziel) => { const u = d + voraus, w = klemm(u, 0, total), q = pose(w), e = u - w; return ziel.set(q.x - q.hz * seite + q.hx * e, q.y + hoch + q.slope * e, q.z + q.hx * seite + q.hz * e); }; }

// Körper und Bewegung aller Vierbeiner der 3D-Welt (Lama, Alpaka, Hund, Giraffe, Elefant, Weidetiere). Reine Rechnung ohne Bild, läuft auch in Tests.
// Es gibt keine gespeicherten Bewegungen: Jeder Fuß wird auf den Boden gesetzt und bleibt dort stehen, bis er wieder abhebt. Deshalb rutscht kein Fuß,
// egal wie schnell das Tier läuft, ob es wendet oder am Hang steht. Die Knochen der Beine werden daraus in jedem Bild neu gerechnet.
// Achsen: +z vorn, +x links, +y oben, Meter. Alle Drehungen sind Abweichungen von der Ruhelage (stehendes Tier) im Raum des Tiers.
// Winkel in Grad um die Querachse: positiv heißt Nase nach unten, Bein nach hinten.
import { Quaternion, Vector3 } from 'three';

export type Gang = 'Schritt' | 'Trab' | 'Galopp';
export type Zustand = 'Stehen' | 'Grasen' | 'Umsehen' | 'Liegen' | 'Schnuppern' | 'Sitzen' | Gang;
type V3 = [number, number, number];

/** Ein Gang. Fehlt einer, wird der nächstlangsamere mit größerer Schrittlänge genommen */
export type GangWerte = {
  /** Ab diesem Tempo in m/s */ ab: number;
  /** Übliches Tempo in m/s und Takt (volle Schrittfolgen je Sekunde) bei diesem Tempo */ v: number; takt: number;
  /** Anteil der Schrittfolge, den ein Fuß am Boden steht (0..1) */ stand: number;
  /** Wie viel der Rumpf für weite Schritte tiefer geht: 0 = Beine bleiben fast gestreckt, Vorgabe 0,62 */ senk?: number;
  /** Wann jedes Bein aufsetzt, als Anteil der Schrittfolge: hinten links, vorn links, hinten rechts, vorn rechts */ versatz: [number, number, number, number];
  /** Wie hoch die Füße gehoben werden, vorn und hinten, in m */ hub: [number, number];
  /** Wie weit Vorderfußwurzel und Sprunggelenk dabei zusätzlich einknicken, in Grad */ beuge: [number, number];
  /** Rumpf: auf und ab in m, Nicken, Rollen, Gieren und Biegen des Rückens in Grad. mal: wie oft je Schrittfolge er auf und ab geht (Schritt und Trab 2, Galopp 1) */
  rumpf: { hub: number; nick: number; roll: number; gier: number; ruecken: number; mal: 1 | 2; phase?: number };
  /** Mitnicken des Halses in Grad */ hals: number;
};
/** Haltung des Halses. winkel: Nicken je Halsknochen und zuletzt für den Kopf. maul: Zielhöhe des Mauls über dem Boden in m, dann wird die Stärke der Winkel danach gesucht. tief: Absenken der Schultern in m */
export type HalsHaltung = { winkel: number[]; maul?: number; brust?: number; tief?: number; kauen?: boolean };
/** Haltung ohne Schritte (Liegen, Sitzen). tief: Absenken vorn und hinten in m. Winkel gegenüber der Ruhelage im Raum des Tiers: vorn und hinten je fünf (Schulter oder 0, dann Bein von oben nach unten) */
export type RuheHaltung = { tief: [number, number]; vorn?: V3 | number[]; hinten?: number[]; spreiz?: [number, number]; hals?: number[]; schwanz?: number[]; dauer?: number };
/** Knochenkette mit eigener Bewegung: Schwanz, Ohr, Rüssel, großes Elefantenohr. Winkel je Knochen als [Nicken, Gieren, Rollen] */
export type Kette = {
  knochen: string[]; /** Grundhaltung */ ruhe?: V3[];
  /** Sanftes Schwingen: Ausschlag als [Nicken, Gieren, Rollen], Takt in 1/s, welle: Verzögerung von Knochen zu Knochen im Bogenmaß */ schwing?: { winkel: V3; takt: number; welle?: number };
  /** Wie stark die Kette der Bewegung des Tiers nachhinkt, 0 steif bis 1 schlaff */ weich?: number;
  /** Kurzes Zucken in zufälligen Abständen (Ohr dreht sich, Schwanz schlägt) */ zucken?: { winkel: V3; alle: number; dauer: number };
  /** Andere Grundhaltung in bestimmten Zuständen und Gängen, wird weich eingeblendet */ bei?: Partial<Record<Zustand, V3[]>>;
};
/** Bewegungsplan, steht im JSON unter "gang" */
export type GangPlan = {
  gaenge: Partial<Record<Gang, GangWerte>> & { Schritt: GangWerte };
  /** Echte Höchstgeschwindigkeit in m/s, nur zur Auskunft */ vmax: number;
  /** Höchster Takt (Schrittfolgen je Sekunde): darüber wachsen nur noch die Schritte */ taktMax: number;
  /** Längster Weg eines Fußes am Boden, als Vielfaches der Beinlänge (Vorgabe 0,95) */ weite?: number;
  /** Kleinster Standanteil. Elefant 0,26: so bleibt immer ein Fuß am Boden */ standMin?: number;
  /** Länge der Sohle von der Zehenspitze bis zur Ferse in m, nur bei langen Sohlen nötig */ sohle?: number;
  hals: { Grasen?: HalsHaltung; Schnuppern?: HalsHaltung; /** Hals gesenkt für niedrige Durchgänge */ senken?: HalsHaltung; /** größte Drehung beim Umsehen in Grad */ umsehen?: number };
  posen?: Partial<Record<'Liegen' | 'Sitzen', RuheHaltung>>;
  ketten?: Kette[];
  /** Haltungen, von denen der seed eine wählt: hals in Grad gegen das Modell, ohr als Nicken des Ohransatzes in Grad */ haltung?: { hals: number[]; ohr?: number[] };
  /** Punkt am Maul in der Ruhelage */ maul: V3;
  /** Zehenspitze (Punkt, um den der Fuß abrollt) vorn und hinten links in der Ruhelage; y ist 0 */ spitze: { vorn: V3; hinten: V3 };
  /** Wie lange das Tier im Mittel bei einer Beschäftigung bleibt und wie gern es sie tut, wenn niemand etwas vorgibt */ musse?: Partial<Record<'Stehen' | 'Grasen' | 'Umsehen' | 'Schnuppern', number>>;
};
/** Knochen in der Ruhelage. parent: Nummer des Elternknochens oder -1. rest: Lage im Raum des Tiers */
export type Skelett = { name: string[]; parent: number[]; rest: Vector3[] };

const RAD = Math.PI / 180, TAU = Math.PI * 2, X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), Z = new Vector3(0, 0, 1);
const clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v, frac = (v: number) => v - Math.floor(v), smooth = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }, wrap = (a: number) => a - TAU * Math.round(a / TAU);
const q1 = new Quaternion(), q2 = new Quaternion(), qh = new Quaternion(), va = new Vector3(), vb = new Vector3(), vc = new Vector3(), vd = new Vector3();
/** Drehung erst Nicken, dann Gieren, dann Rollen (Grad) */
const euler = (out: Quaternion, nick: number, gier: number, roll: number) => { out.setFromAxisAngle(Y, gier * RAD); if (nick) out.multiply(qh.setFromAxisAngle(X, nick * RAD)); if (roll) out.multiply(qh.setFromAxisAngle(Z, roll * RAD)); return out; };

/** Ein Bein: Knochen von oben nach unten, Längen und Ruhewinkel in der Ebene des Beins (0 = senkrecht nach unten, positiv = nach vorn) */
type Bein = { vorn: boolean; seite: number; oben: number; b: [number, number, number, number]; l: [number, number, number]; th: [number, number, number]; sinn: number; lang: number; spitze: Vector3; fessel: Vector3; min: number };
/** Zustand eines Fußes. Alle Lagen im Raum, in dem auch das Tier steht (Elternraum von root) */
type Fuss = { x: number; y: number; z: number; yaw: number; steht: boolean; s: number; ax: number; ay: number; az: number; ayaw: number; dauer: number; /** setzt außer der Reihe nach */ eigen: boolean; roll: number };

export type Leib = {
  /** Lage im Elternraum; setzt der Aufrufer vor update */ x: number; y: number; z: number; yaw: number; readonly groesse: number;
  /** Geländehöhe im Elternraum. Ohne Angabe ist der Boden eben auf Höhe y */ boden: ((x: number, z: number) => number) | null;
  /** Wohin das Tier schaut (Elternraum), oder null */ blick: Vector3 | null;
  /** Hals senken, 0 bis 1 */ senken: number;
  update(dt: number, v: number, zustand?: Zustand): void;
  /** Lage je Knochen als 3 x 4 Zahlen (zeilenweise), im Raum des Tiers, bezogen auf die Ruhelage der Ecken */ readonly out: Float32Array;
  /** Punkt aus der Ruhelage an einem Knochen, jetzt im Raum des Tiers */ punkt(knochen: number, rest: Vector3, ziel: Vector3): Vector3;
  readonly zustand: Zustand; readonly gang: Gang | null;
  /** Für Messungen: Füße (hinten links, vorn links, hinten rechts, vorn rechts) */ readonly fuesse: readonly Readonly<Fuss>[]; readonly beine: readonly Readonly<Bein>[];
  neu(): void;
};

const FOLGE = [['Oberschenkel', 'Unterschenkel', 'Mittelfuss', 'ZehenH'], ['Oberarm', 'Unterarm', 'Mittelhand', 'ZehenV']] as const;

export function leib(plan: GangPlan, sk: Skelett, o: { seed?: number; groesse?: number } = {}): Leib {
  const n = sk.name.length, at = new Map(sk.name.map((k, i) => [k, i])), ix = (k: string) => at.get(k) ?? -1, need = (k: string) => { const i = ix(k); if (i < 0) throw new Error('Knochen fehlt: ' + k); return i; };
  const G = o.groesse ?? 1, out = new Float32Array(n * 12), Q = sk.name.map(() => new Quaternion()), P = sk.rest.map(r => r.clone()), done = new Uint8Array(n);
  let rs = ((o.seed ?? 1) * 2654435761) >>> 0; const rnd = () => { rs = (rs + 0x6D2B79F5) >>> 0; let t = rs; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const becken = need('Becken'), ruecken = ix('Ruecken'), brust = need('Brust'), hals: number[] = []; for (let i = 1; ix('Hals' + i) >= 0; i++) hals.push(ix('Hals' + i)); const kopf = need('Kopf'), kiefer = ix('Kiefer'), neck = [...hals, kopf];
  const maulRest = new Vector3(...plan.maul), hz = Math.abs(Math.sin((o.seed ?? 1) * 57.31 + 1.7) * 9973) % 1, HA = plan.haltung, hw = HA ? Math.min(HA.hals.length - 1, Math.floor(hz * HA.hals.length)) : 0, trag = (HA ? HA.hals[hw] : 0) + Math.sin((o.seed ?? 1) * 91.17 + 2.3) * (HA ? 3 : 6), ohrN = HA?.ohr?.[Math.min(HA.ohr.length - 1, Math.floor(((hz * 7.3) % 1) * HA.ohr.length))] ?? 0; // mit plan.haltung wählt der seed eine von mehreren Hals- und Ohrhaltungen, sonst wie bisher: eigene Haltung: der Hals steht bis 6 Grad steiler oder flacher als im Modell, der Kopf bleibt dabei fast waagrecht
  // Beine in der Reihenfolge hinten links, vorn links, hinten rechts, vorn rechts
  const beine: Bein[] = [[0, 1], [1, 1], [0, -1], [1, -1]].map(([v, s]) => {
    const e = s > 0 ? 'L' : 'R', b = FOLGE[v].map(k => need(k + e)) as Bein['b'], r = b.map(i => sk.rest[i]), ang = (i: number) => Math.atan2(r[i + 1].z - r[i].z, r[i].y - r[i + 1].y), sp = new Vector3(...(v ? plan.spitze.vorn : plan.spitze.hinten)); sp.x = Math.abs(sp.x) * s;
    const l = [0, 1, 2].map(i => Math.hypot(r[i + 1].y - r[i].y, r[i + 1].z - r[i].z)) as Bein['l'], th = [ang(0), ang(1), ang(2)] as Bein['th'], sinn = v ? 1 : -1;
    // Das oberste Gelenk lässt sich strecken, bis nur noch ein kleiner Knick bleibt
    return { vorn: !!v, seite: s, oben: v ? ix('Schulter' + e) : -1, b, l, th, sinn, lang: r[0].y, spitze: sp, fessel: r[3], min: Math.min(0, .16 - Math.abs(th[1] - th[0])) };
  });
  const radstand = Math.max(.1, sk.rest[beine[1].b[0]].z - sk.rest[beine[0].b[0]].z), lang = Math.min(beine[0].lang, beine[1].lang);
  const F: Fuss[] = beine.map(() => ({ x: 0, y: 0, z: 0, yaw: 0, steht: true, s: 0, ax: 0, ay: 0, az: 0, ayaw: 0, dauer: .4, eigen: false, roll: 0 }));

  // ---------- Zustand ----------
  let clock = rnd() * 50, phase = rnd(), vs = 0, turn = 0, first = true, lx = 0, lz = 0, lyaw = 0, odoX = 0, odoZ = 0, gang: Gang | null = null, now: Zustand = 'Stehen', laufen = 0;
  const cur = { senk: .62, stand: .62, versatz: [0, .1, .5, .6], hub: [.1, .1], beuge: [0, 0], y: 0, nick: 0, roll: 0, gier: 0, ruecken: 0, mal: 2 as number, eins: 0, ph: 0, hals: 0 };
  const w = { Grasen: 0, Schnuppern: 0, Umsehen: 0, Liegen: 0, Sitzen: 0, senken: 0 }; let blickY = 0, blickN = 0, zielY = 0, zielN = 0, naechst = 0, musse: Zustand = 'Stehen', musseT = 0, kaut = 0, kautT = 0, lehn = 0, lehnZ = 0, lehnT = 0;
  const pit = { p: 0, r: 0, y: 0 }; let tempo = 0;
  const ketten = (plan.ketten ?? []).map(k => ({ k, b: k.knochen.map(ix).filter(i => i >= 0), a: k.knochen.map(() => [0, 0, 0]), av: k.knochen.map(() => [0, 0, 0]), z: 1 + rnd() * (k.zucken?.alle ?? 5), zt: -1, zs: 1, ph: rnd() * TAU, bei: {} as Record<string, number>, ohr: /^Ohr/.test(k.knochen[0]) ? ohrN : 0 }));
  let ax = 0, az = 0, ay = 0, pvx = 0, pvz = 0, pvy = 0, pyaw = 0; // Beschleunigung, der die schlaffen Ketten nachhinken

  const L: Leib = { x: 0, y: 0, z: 0, yaw: 0, groesse: G, boden: null, blick: null, senken: 0, out, fuesse: F, beine, update, neu() { first = true; }, get zustand() { return now; }, get gang() { return gang; },
    punkt: (i, rest, to) => to.subVectors(rest, sk.rest[i]).applyQuaternion(Q[i]).add(P[i]) };
  const ground = (x: number, z: number) => L.boden ? L.boden(x + L.x - odoX, z + L.z - odoZ) : L.y; // odo läuft auf einem Laufband weiter, während das Tier auf der Stelle bleibt
  /** Fußpunkt der Ruhelage, wenn das Tier bei (x, z) mit Blick yaw steht */
  const home = (b: Bein, x: number, z: number, yaw: number, dz: number, to: Vector3) => { const c = Math.cos(yaw), s = Math.sin(yaw), px = b.spitze.x * G, pz = b.spitze.z * G + dz; return to.set(x + px * c + pz * s, 0, z - px * s + pz * c); };
  function plant() { beine.forEach((b, i) => { const f = F[i], h = home(b, odoX, odoZ, L.yaw, 0, va); f.x = h.x; f.z = h.z; f.y = ground(h.x, h.z); f.yaw = L.yaw; f.steht = true; f.s = 0; f.roll = 0; }); }

  // ---------- Schritte ----------
  function werte(v: number): GangWerte { // Gang nach Tempo, mit etwas Trägheit beim Zurückschalten
    const g = plan.gaenge, list: Gang[] = ['Galopp', 'Trab', 'Schritt'];
    for (const k of list) { const w = g[k]; if (w && (k === 'Schritt' || v >= w.ab * (gang === k || (k === 'Trab' && gang === 'Galopp') ? .86 : 1))) { gang = k; return w; } } gang = 'Schritt'; return g.Schritt;
  }
  function schritte(dt: number, v: number) {
    for (const f of F) if (f.steht) { if (L.boden) f.y = ground(f.x, f.z); else if (v <= .04 || Math.abs(f.y - L.y) > .6 * lang * G) f.y += (L.y - f.y) * Math.min(1, dt * 6); }
    const dreht = Math.abs(turn) > .3, geht = v > .04 || dreht; // auch wer sich auf der Stelle dreht, geht dabei
    const spanne = (plan.weite ?? .95) * lang * G; laufen += ((geht ? 1 : 0) - laufen) * Math.min(1, dt * 5);
    if (geht) {
      const g = werte(v), vt = Math.max(v, Math.min(Math.abs(turn), 2) * radstand * G * .55), k = Math.min(1, dt * 5), kk = Math.min(1, dt * 3.4), vz = v / G; let takt = g.takt * Math.pow(vt / G / g.v, vt / G < g.v ? .55 : .4) / Math.sqrt(G); takt = clamp(takt, g.takt * .3, plan.taktMax / Math.sqrt(G));
      // Der Weg eines Fußes am Boden ist durch die Beinlänge begrenzt: wird das Tier schneller, steht er kürzer und die Schritte werden länger
      // Am Hang reicht das Bein weniger weit, also steht der Fuß dort kürzer
      const r0 = radstand * G * .5, steil = L.boden ? Math.abs(ground(odoX + Math.sin(L.yaw) * r0, odoZ + Math.cos(L.yaw) * r0) - ground(odoX - Math.sin(L.yaw) * r0, odoZ - Math.cos(L.yaw) * r0)) / (2 * r0) : 0;
      const weit = spanne * (1 - 1.1 * Math.min(.3, steil)); let st = g.stand;
      // Beim Drehen auf der Stelle wandert der Fuß seitlich unter dem Körper weg, dorthin reicht das Bein nicht einmal halb so weit
      const drehen = Math.abs(turn) * radstand * G * 2 / weit, eng = Math.max(v / weit, drehen); if (st * eng / takt > 1) st = takt / eng;
      // Dabei bleiben immer mindestens zwei Füße am Boden, lieber werden die Schritte schneller
      const sm = Math.max(plan.standMin ?? .03, drehen > v / weit ? .52 : 0); if (st < sm) { st = sm; takt = eng * sm; }
      cur.stand += (st - cur.stand) * Math.min(1, dt * 9); const se = g.senk ?? .62; cur.senk += (se + Math.max(0, .62 - se) * Math.min(1, steil / .14) - cur.senk) * k; // am Hang braucht das talseitige Bein mehr Weg
      for (let i = 0; i < 4; i++) cur.versatz[i] = frac(cur.versatz[i] + wrap((g.versatz[i] - cur.versatz[i]) * TAU) / TAU * k);
      for (let i = 0; i < 2; i++) { cur.hub[i] += (g.hub[i] - cur.hub[i]) * k; cur.beuge[i] += (g.beuge[i] - cur.beuge[i]) * k; }
      const r = g.rumpf, stark = clamp(vz / g.v, .35, 1.25); cur.y += (r.hub * stark - cur.y) * kk; cur.nick += (r.nick * stark - cur.nick) * kk; cur.roll += (r.roll * stark - cur.roll) * kk; cur.gier += (r.gier * stark - cur.gier) * kk; cur.ruecken += (r.ruecken * stark - cur.ruecken) * kk; cur.hals += (g.hals * stark - cur.hals) * kk; cur.eins += ((r.mal === 1 ? 1 : 0) - cur.eins) * kk; cur.ph += wrap(((r.phase ?? 0) - cur.ph) * TAU) / TAU * kk;
      tempo = takt; phase = frac(phase + takt * dt);
      beine.forEach((b, i) => { const f = F[i], p = frac(phase - cur.versatz[i]), B = cur.stand;
        if (f.steht) { const h = home(b, odoX, odoZ, L.yaw, 0, va), off = Math.hypot(f.x - h.x, f.z - h.z);
          if (p >= B && p < B + (1 - B) * .6) heben(f, 0); else if (off > spanne * .6) { heben(f, p < B * .4 ? Math.min(.45, (1 - B) / takt) : (1 - p + (1 - p < (1 - B) * .3 ? 1 : 0)) / takt); f.eigen = true; }
          // Oben: zu weit weg, also außer der Reihe nachsetzen. Der Fuß landet dann genau zu seiner Zeit, sonst käme er nie wieder in die Beinfolge
          else if (p < B) f.roll = p > B * .72 ? smooth((p - B * .72) / (B * .28)) * 30 * Math.min(1, vz / g.v) : 0; }
        // Der Fuß landet dort, wo er in der Mitte seiner Standzeit genau unter seinem Gelenk ist, auch in Kurven
        if (!f.steht) { const s = f.eigen ? f.s + dt / f.dauer : p < B ? 1 : (p - B) / (1 - B); f.s = Math.min(1, Math.max(f.s, s)); const rest = (1 - f.s) * (f.eigen ? f.dauer : (1 - B) / takt), tm = rest + B / takt * .5, yw = L.yaw + turn * tm * .5;
          const h = home(b, odoX + Math.sin(yw) * v * tm, odoZ + Math.cos(yw) * v * tm, L.yaw + turn * tm, 0, va), hx = h.x, hz = h.z, yaw = L.yaw + turn * tm; schwung(f, b, hx, hz, yaw, cur.hub[b.vorn ? 0 : 1] * G, clamp(vz / g.v, .4, 1)); if (f.s >= 1) setzen(f, hx, hz, yaw); } });
    } else {
      gang = null; tempo = 0; for (const k of ['y', 'nick', 'roll', 'gier', 'ruecken', 'hals'] as const) cur[k] *= Math.exp(-dt * 6);
      // Stehen: Wer mit einem Fuß noch in der Luft ist, setzt ihn ab; wer schief steht, tritt mit einem Fuß nach dem anderen zurecht
      let luft = 0, weitest = 0; F.forEach((f, i) => { if (!f.steht) luft++; else { const h = home(beine[i], odoX, odoZ, L.yaw, 0, va); weitest = Math.max(weitest, Math.hypot(f.x - h.x, f.z - h.z)); } });
      const darf = weitest > .22 * lang * G ? 2 : 1; // steht es sehr schief, dürfen zwei Füße über Kreuz zugleich nachsetzen
      beine.forEach((b, i) => { const f = F[i], h = home(b, odoX, odoZ, L.yaw, 0, va), hx = h.x, hz = h.z, off = Math.hypot(f.x - hx, f.z - hz);
        if (!f.steht) { f.s = Math.min(1, f.s + dt / (darf > 1 ? Math.min(f.dauer, .28) : f.dauer)); schwung(f, b, hx, hz, L.yaw, .06 * lang * G, .5); if (f.s >= 1) setzen(f, hx, hz, L.yaw); return; }
        f.roll += (0 - f.roll) * Math.min(1, dt * 8);
        if (luft < darf && F[(i + 2) % 4].steht && F[i ^ 1].steht && off >= weitest * (darf > 1 ? .55 : .999) && w.Liegen < .02 && w.Sitzen < .02 && (off > .07 * lang * G || Math.abs(wrap(f.yaw - L.yaw)) > .3)) { heben(f, .3 + .12 * Math.sqrt(G * lang)); luft++; } });
    }
  }
  function heben(f: Fuss, dauer: number) { f.steht = false; f.eigen = false; f.s = 0; f.ax = f.x; f.ay = f.y; f.az = f.z; f.ayaw = f.yaw; f.dauer = dauer || .4; }
  function setzen(f: Fuss, x: number, z: number, yaw: number) { f.steht = true; f.s = 0; f.x = x; f.z = z; f.y = ground(x, z); f.yaw = yaw; f.roll = 0; }
  /** Fuß in der Luft: löst sich langsam, ist in der Mitte am schnellsten, setzt sanft auf */
  function schwung(f: Fuss, b: Bein, x: number, z: number, yaw: number, hub: number, ab: number) {
    const s = f.s, e = smooth(s), gy = ground(x, z); f.x = f.ax + (x - f.ax) * e; f.z = f.az + (z - f.az) * e; f.y = f.ay + (gy - f.ay) * e + hub * Math.pow(Math.sin(Math.PI * Math.pow(s, b.vorn ? .82 : .9)), 1.3); f.yaw = f.ayaw + wrap(yaw - f.ayaw) * e;
    f.roll = s < .3 ? 30 + 28 * Math.sin(s / .3 * Math.PI / 2) : 58 * (1 - smooth((s - .3) / .55)) - 7 * Math.sin(Math.PI * clamp((s - .7) / .3, 0, 1)); f.roll *= ab;
    if (f.roll < 0) f.y += (plan.sohle ?? 0) * G * Math.sin(-f.roll * RAD); // lange Sohle: Zeigt die Fußspitze nach oben, hebt sich der Fuß so weit, dass die Ferse nicht in den Boden taucht
  }

  // ---------- Bein rechnen ----------
  const sol = { d: 0, psi: 0 };
  /** Form des Beins bei der Beugung k: Abstand Hüfte bis Fessel und Richtung der Fessel gegenüber dem ersten Glied */
  function form(b: Bein, k: number, extra: number) { const r1 = b.th[1] - b.th[0] + b.sinn * k, r2 = b.th[2] - b.th[1] - b.sinn * (extra + (b.vorn ? 0 : Math.max(-.35, k * .85))), a = r1 + r2, u = b.l[0] + b.l[1] * Math.cos(r1) + b.l[2] * Math.cos(a), v = b.l[1] * Math.sin(r1) + b.l[2] * Math.sin(a); sol.d = Math.hypot(u, v); sol.psi = Math.atan2(v, u); return sol; }
  const N = new Vector3(), D = new Vector3(), FW = new Vector3(), QN = new Quaternion(), T = new Vector3(), H = new Vector3(), FE = new Vector3(), QF = new Quaternion();
  const lage = (i: number, to: Vector3) => { const p = sk.parent[i]; return p < 0 ? to.copy(P[i]) : to.subVectors(sk.rest[i], sk.rest[p]).applyQuaternion(Q[p]).add(P[p]); };
  function bein(b: Bein, f: Fuss, pose: number[] | undefined, spreiz: number, pw: number) {
    const top = b.vorn ? Q[brust] : Q[becken], c = Math.cos(L.yaw), s = Math.sin(L.yaw), dx = (f.x - odoX) / G, dz = (f.z - odoZ) / G; T.set(dx * c - dz * s, (f.y - L.y) / G, dx * s + dz * c); FW.copy(Z).applyQuaternion(top);
    // Fuß: Blickrichtung beim Aufsetzen, Neigung des Bodens, Abrollen über die Zehenspitze
    const h = .12 * G, gz = L.boden ? Math.atan2(ground(f.x + Math.sin(f.yaw) * h, f.z + Math.cos(f.yaw) * h) - ground(f.x - Math.sin(f.yaw) * h, f.z - Math.cos(f.yaw) * h), 2 * h) : 0; euler(QF, f.roll - gz / RAD * (f.steht ? 1 : .5), wrap(f.yaw - L.yaw) / RAD, 0);
    FE.subVectors(b.fessel, b.spitze).applyQuaternion(QF).add(T);
    // Schulterblatt gleitet mit dem Bein vor und zurück
    if (b.oben >= 0) { lage(b.oben, P[b.oben]); const g = clamp((T.z - b.spitze.z) / b.lang, -.7, .7); Q[b.oben].copy(top).multiply(qh.setFromAxisAngle(X, -g * .42)); done[b.oben] = 1; }
    lage(b.b[0], H); P[b.b[0]].copy(H);
    const extra = (f.steht ? 0 : Math.pow(Math.sin(Math.PI * Math.pow(f.s, .7)), 1.2)) * cur.beuge[b.vorn ? 0 : 1] * RAD * (laufen > .3 ? 1 : .35); vd.copy(FE);
    for (let it = 0; it < 3; it++) {
      va.subVectors(vd, H); const want = va.length(); N.crossVectors(FW, va).normalize(); D.crossVectors(N, FW);
      let lo = b.min, hi = 2.2; if (form(b, lo, extra).d <= want) hi = lo; else for (let i = 0; i < 15; i++) { const m = (lo + hi) / 2; if (form(b, m, extra).d > want) lo = m; else hi = m; }
      const k = hi, psi = form(b, k, extra).psi, dir = Math.atan2(va.dot(FW), va.dot(D)), t1 = dir - psi, t2 = t1 + b.th[1] - b.th[0] + b.sinn * k, t3 = t2 + b.th[2] - b.th[1] - b.sinn * (extra + (b.vorn ? 0 : Math.max(-.35, k * .85)));
      basis(QN, N, D, FW); const th = [t1, t2, t3]; for (let j = 0; j < 3; j++) { Q[b.b[j]].copy(QN).multiply(qh.setFromAxisAngle(X, b.th[j] - th[j])); lage(b.b[j + 1], P[b.b[j + 1]]); done[b.b[j]] = 1; }
      vb.subVectors(FE, P[b.b[3]]); if (vb.lengthSq() < 1e-8) break; vd.add(vb); }
    // Reicht das Bein nicht ganz, zeigt der Fuß weiter auf seinen Punkt am Boden: die Ferse hebt sich, die Spitze bleibt stehen
    va.subVectors(b.spitze, b.fessel).applyQuaternion(QF).normalize(); vb.subVectors(T, P[b.b[3]]); if (vb.lengthSq() > 1e-6) { vb.normalize(); q1.setFromUnitVectors(va, vb); QF.premultiply(q1); }
    Q[b.b[3]].copy(QF); done[b.b[3]] = 1;
    if (pw > .001 && pose) { const chain = [b.oben, ...b.b]; for (let j = 0; j < 5; j++) if (chain[j] >= 0) { euler(q1, pose[j] ?? 0, 0, j ? spreiz * b.seite : 0); q2.copy(top).multiply(q1); Q[chain[j]].slerp(q2, pw); } for (let j = b.oben >= 0 ? 0 : 1; j < 5; j++) lage(chain[j], P[chain[j]]); }
  }
  const basis = (() => { const m = [0, 0, 0, 0, 0, 0, 0, 0, 0]; return (q: Quaternion, nx: Vector3, d: Vector3, f: Vector3) => { // Spalten: links, oben (= -d), vorn
    m[0] = nx.x; m[1] = -d.x; m[2] = f.x; m[3] = nx.y; m[4] = -d.y; m[5] = f.y; m[6] = nx.z; m[7] = -d.z; m[8] = f.z; const t = m[0] + m[4] + m[8];
    if (t > 0) { const s = .5 / Math.sqrt(t + 1); q.set((m[7] - m[5]) * s, (m[2] - m[6]) * s, (m[3] - m[1]) * s, .25 / s); } else if (m[0] > m[4] && m[0] > m[8]) { const s = 2 * Math.sqrt(1 + m[0] - m[4] - m[8]); q.set(.25 * s, (m[1] + m[3]) / s, (m[2] + m[6]) / s, (m[7] - m[5]) / s); } else if (m[4] > m[8]) { const s = 2 * Math.sqrt(1 + m[4] - m[0] - m[8]); q.set((m[1] + m[3]) / s, .25 * s, (m[5] + m[7]) / s, (m[2] - m[6]) / s); } else { const s = 2 * Math.sqrt(1 + m[8] - m[0] - m[4]); q.set((m[2] + m[6]) / s, (m[5] + m[7]) / s, .25 * s, (m[3] - m[1]) / s); }
    return q.normalize(); }; })();

  // ---------- Hals ----------
  const nickt = new Float32Array(neck.length), giert = new Float32Array(neck.length), nz = neck.length;
  function halsSetzen() { for (let i = 0; i < nz; i++) { const b = neck[i], p = i ? neck[i - 1] : brust; Q[b].copy(Q[p]).multiply(euler(q1, nickt[i], giert[i], 0)); lage(b, P[b]); } }
  function maulHoehe() { halsSetzen(); return vc.subVectors(maulRest, sk.rest[kopf]).applyQuaternion(Q[kopf]).add(P[kopf]).y; }
  /** Winkel einer Haltung dazugeben. Mit Zielhöhe wird die Stärke so gesucht, dass das Maul genau dort ist */
  function haltung(h: HalsHaltung | undefined, g: number) {
    if (!h || g < .001) return; const base = Float32Array.from(nickt); let t = 1;
    if (h.maul !== undefined) { const c = Math.cos(L.yaw), s = Math.sin(L.yaw), zz = (P[brust].z + .35 * lang) * G, soll = h.maul + (L.boden ? (ground(odoX + s * zz, odoZ + c * zz) - L.y) / G : 0); let lo = 0, hi = 1.45; for (let i = 0; i < 9; i++) { t = (lo + hi) / 2; for (let j = 0; j < nz; j++) nickt[j] = base[j] + (h.winkel[j] ?? 0) * t; if (maulHoehe() > soll) lo = t; else hi = t; } }
    for (let j = 0; j < nz; j++) nickt[j] = base[j] + (h.winkel[j] ?? 0) * t * g;
  }

  function update(dt: number, v: number, soll?: Zustand) {
    dt = clamp(dt, 0, .1); clock += dt; if (first) { first = false; odoX = L.x; odoZ = L.z; lx = L.x; lz = L.z; lyaw = L.yaw; vs = v; plant(); }
    // Weg seit dem letzten Bild. Bleibt das Tier auf der Stelle, obwohl es laufen soll (Laufband, Werkstatt), wird der Weg aus dem Tempo gerechnet
    const mx = L.x - lx, mz = L.z - lz, dy = wrap(L.yaw - lyaw), weg = Math.hypot(mx, mz); lx = L.x; lz = L.z; lyaw = L.yaw;
    if (weg > 1.5 + v * dt * 4) { odoX += mx; odoZ += mz; plant(); } // versetzt, nicht gelaufen
    else if (v > .04 && weg < v * dt * .1) { odoX += Math.sin(L.yaw) * v * dt; odoZ += Math.cos(L.yaw) * v * dt; } else { odoX += mx; odoZ += mz; }
    vs += (v - vs) * Math.min(1, dt * 7); if (v < .04 && vs < .12) vs = 0; turn += ((dt > 0 ? dy / dt : 0) - turn) * Math.min(1, dt * 8);
    // Was das Tier tut
    const ruht = vs <= .04; musseT -= dt; if (musseT <= 0) { const m = plan.musse ?? { Stehen: 5, Umsehen: 3 }; let sum = 0; for (const x of Object.values(m)) sum += x ?? 0; let r = rnd() * sum; musse = 'Stehen'; for (const [k, x] of Object.entries(m)) if ((r -= x ?? 0) <= 0) { musse = k as Zustand; break; } musseT = 4 + rnd() * 9; }
    now = soll && !(soll === 'Schritt' || soll === 'Trab' || soll === 'Galopp') ? soll : ruht ? (soll ? 'Stehen' : musse) : gang ?? 'Schritt'; if (!ruht && (now === 'Liegen' || now === 'Sitzen')) now = gang ?? 'Schritt';
    if (now === 'Liegen' && !plan.posen?.Liegen) now = 'Stehen'; if (now === 'Sitzen' && !plan.posen?.Sitzen) now = plan.posen?.Liegen ? 'Liegen' : 'Stehen';
    const auf = (k: keyof typeof w, on: boolean, sec: number) => { w[k] = clamp(w[k] + (on ? dt : -dt) / sec, 0, 1); }; const D1 = plan.posen?.Liegen?.dauer ?? 2.4, D2 = plan.posen?.Sitzen?.dauer ?? .9;
    auf('Grasen', now === 'Grasen', 1.3); auf('Schnuppern', now === 'Schnuppern', .8); auf('Umsehen', now === 'Umsehen', .7); auf('Liegen', now === 'Liegen', D1); auf('Sitzen', now === 'Sitzen', D2); w.senken += (clamp(L.senken, 0, 1) - w.senken) * Math.min(1, dt * 3);
    schritte(dt, vs);
    // ---- Rumpf ----
    let gv = 0, gh = 0, gl = 0, gr = 0; beine.forEach((b, i) => { const f = F[i], y = f.steht ? f.y : ground(f.x, f.z); if (b.vorn) gv += y / 2; else gh += y / 2; if (b.seite > 0) gl += y / 2; else gr += y / 2; }); const kb = first ? 1 : Math.min(1, dt * 10);
    pit.y += (((gv + gh) / 2 - L.y) / G - pit.y) * kb; pit.p += (Math.atan2(gh - gv, radstand * G) * .8 - pit.p) * kb; pit.r += (Math.atan2(gl - gr, Math.abs(beine[0].spitze.x - beine[2].spitze.x) * G || 1) * .35 - pit.r) * kb;
    const p2 = (phase - cur.ph) * TAU, eins = cur.eins, sw = laufen * (1 - Math.max(w.Liegen, w.Sitzen)), lz2 = plan.posen?.Liegen, sz = plan.posen?.Sitzen;
    lehnT -= dt; if (lehnT <= 0) { lehnZ = (rnd() * 2 - 1) * .022; lehnT = 3 + rnd() * 7; } lehn += (lehnZ - lehn) * Math.min(1, dt * .9); const atem = Math.sin(clock * 1.7) * .0022 * lang;
    const lv = smooth(w.Liegen / .62), lh = smooth((w.Liegen - .3) / .7), sh = smooth(w.Sitzen), gk = smooth(w.Grasen), sk1 = smooth(w.Schnuppern), se = w.senken;
    const tv = (lz2 ? lz2.tief[0] * lv : 0) + (sz ? sz.tief[0] * sh : 0) + (plan.hals.Grasen?.tief ?? 0) * gk + (plan.hals.Schnuppern?.tief ?? 0) * sk1 + (plan.hals.senken?.tief ?? 0) * se, th = (lz2 ? lz2.tief[1] * lh : 0) + (sz ? sz.tief[1] * sh : 0);
    // Weite Schritte brauchen einen tieferen Rumpf, sonst wären die Beine zu kurz
    const weite = tempo > 0 ? Math.min(vs * cur.stand / tempo / G, 1.1 * lang) / 2 : 0, sink = (lang - Math.sqrt(Math.max(.01, lang * lang - weite * weite))) * cur.senk * laufen;
    const hub = (-Math.cos(2 * p2) * (1 - eins) + Math.cos(p2) * eins) * cur.y * sw, nick = Math.sin(p2 + (eins > .5 ? 0 : p2)) * cur.nick * sw, bieg = Math.cos(p2 + .6) * cur.ruecken * sw;
    const zv = sk.rest[beine[1].b[0]].z, zb = sk.rest[becken].z, kipp = Math.atan2(tv - th, radstand); // vorn und hinten verschieden tief ergibt eine Neigung
    euler(Q[becken], (pit.p + kipp) / RAD + nick - bieg * .5, Math.sin(p2) * cur.gier * sw, pit.r / RAD + Math.sin(p2 + .5) * cur.roll * sw + lehn * 30 * (1 - sw)); done.fill(0); done[becken] = 1;
    // Geneigt wird um den Beckenknochen. Das Gelände gilt in der Mitte zwischen den Beinen, das Absenken genau an Hüfte und Schulter
    P[becken].copy(sk.rest[becken]); P[becken].y += pit.y + hub + atem - sink - th + Math.sin(pit.p) * (zv - radstand / 2 - zb) + Math.sin(kipp) * (zv - radstand - zb); P[becken].x += lehn * (1 - sw) + Math.sin(p2 + .5) * cur.roll * .0016 * sw;
    if (ruecken >= 0) { Q[ruecken].copy(Q[becken]).multiply(euler(q1, bieg, -Math.sin(p2) * cur.gier * sw, -Math.sin(p2 + .5) * cur.roll * .6 * sw)); lage(ruecken, P[ruecken]); done[ruecken] = 1; }
    const bp = sk.parent[brust]; Q[brust].copy(Q[bp]).multiply(euler(q1, -bieg * .4 + (plan.hals.Grasen?.brust ?? 0) * gk + (plan.hals.Schnuppern?.brust ?? 0) * sk1 + (plan.hals.senken?.brust ?? 0) * se, -Math.sin(p2) * cur.gier * .5 * sw, -Math.sin(p2 + .5) * cur.roll * .8 * sw)); lage(brust, P[brust]); done[brust] = 1;
    // ---- Hals und Kopf ----
    naechst -= dt; if (naechst <= 0) { const frei = now === 'Umsehen'; zielY = (rnd() * 2 - 1) * (frei ? plan.hals.umsehen ?? 75 : 14); if (frei && Math.abs(zielY) < 25) zielY *= 2.4; zielN = (rnd() * 2 - 1) * (frei ? 9 : 4); naechst = frei ? 1.4 + rnd() * 2.6 : 2 + rnd() * 5; }
    let ty = zielY * (now === 'Umsehen' ? 1 : 1 - gk) * (sw > .5 ? .5 : 1), tn = zielN; if (now !== 'Umsehen' && Math.abs(ty) > 16) ty = Math.sign(ty) * 16;
    if (L.blick && !gk) { const c = Math.cos(L.yaw), s = Math.sin(L.yaw), bx = L.blick.x - L.x, bz = L.blick.z - L.z, lxx = bx * c - bz * s, lzz = bx * s + bz * c, a = Math.atan2(lxx, lzz - P[brust].z * G) / RAD; if (Math.abs(a) < 135) { ty = clamp(a, -110, 110); tn = clamp(-Math.atan2(L.blick.y - (L.y + P[kopf].y * G), Math.hypot(lxx, lzz)) / RAD, -20, 25); } }
    const kopfTempo = Math.min(1, dt * 3.2); blickY += (ty - blickY) * kopfTempo; blickN += (tn - blickN) * kopfTempo;
    // Der Hals gleicht das Schaukeln des Rumpfs aus: der Kopf bleibt ruhig
    const rumpfN = (pit.p + kipp) / RAD * .75 + nick * .8, lh2 = lz2?.hals, sh2 = sz?.hals;
    for (let i = 0; i < nz; i++) { const last = i === nz - 1, a = last ? .45 : .55 / Math.max(1, nz - 1); giert[i] = blickY * a; nickt[i] = (last ? blickN - trag * .8 : (trag - rumpfN) / Math.max(1, nz - 1)) + Math.sin((eins > .5 ? 1 : 2) * p2 + 1.1 + i * .25) * cur.hals * sw * (last ? -.9 : 1.9 / Math.max(1, nz - 1)) + (lh2?.[i] ?? 0) * lh + (sh2?.[i] ?? 0) * sh; }
    haltung(plan.hals.senken, se * (1 - gk)); haltung(plan.hals.Schnuppern, sk1 * (1 - gk)); haltung(plan.hals.Grasen, gk); halsSetzen(); for (const b of neck) done[b] = 1;
    // Kauen in Schüben, seitlich mahlend
    kautT -= dt; if (kautT <= 0) { kaut = kaut ? 0 : rnd() < .7 || gk > .5 ? 1 : 0; kautT = kaut ? 4 + rnd() * 9 : 2 + rnd() * 6; }
    if (kiefer >= 0) { const m = plan.hals.Grasen?.kauen === false ? 0 : kaut * (sw > .5 ? .2 : 1), a = clock * TAU * 1.25; Q[kiefer].copy(Q[kopf]).multiply(euler(q1, (.5 + .5 * Math.sin(a)) * 4.5 * m, Math.cos(a) * 3.2 * m, 0)); lage(kiefer, P[kiefer]); done[kiefer] = 1; }
    // ---- Beine ----
    beine.forEach((b, i) => { const a = b.vorn ? lv : lh, p = b.vorn ? lz2?.vorn : lz2?.hinten, a2 = sh, p5 = b.vorn ? sz?.vorn : sz?.hinten; if (a2 > .001 && p5) bein(b, F[i], p5, sz?.spreiz?.[b.vorn ? 0 : 1] ?? 0, a2 * a2); else bein(b, F[i], p, lz2?.spreiz?.[b.vorn ? 0 : 1] ?? 0, a * a); });
    // ---- Ketten: Schwanz, Ohren, Rüssel ----
    if (dt > 0) { const vx = Math.sin(L.yaw) * vs, vz2 = Math.cos(L.yaw) * vs, vy = (P[brust].y - pvy) / dt; ax += (((vx - pvx) / dt) * Math.cos(L.yaw) - ((vz2 - pvz) / dt) * Math.sin(L.yaw) - ax) * .3; az += (((vx - pvx) / dt) * Math.sin(L.yaw) + ((vz2 - pvz) / dt) * Math.cos(L.yaw) - az) * .3; ay += (vy - ay) * .4; pvx = vx; pvz = vz2; pvy = P[brust].y; pyaw = turn; }
    for (const c of ketten) { const k = c.k, soft = k.weich ?? 0; c.z -= dt; if (k.zucken && c.z <= 0 && c.zt < 0) { c.zt = 0; c.zs = rnd() < .5 ? -1 : 1; } if (c.zt >= 0) { c.zt += dt / (k.zucken?.dauer ?? .3); if (c.zt >= 1) { c.zt = -1; c.z = (k.zucken?.alle ?? 5) * (.35 + rnd() * 1.3); } }
      for (const z in k.bei) c.bei[z] = clamp((c.bei[z] ?? 0) + (now === z ? dt : -dt) * 1.8, 0, 1);
      c.b.forEach((b, i) => { const r = k.ruhe?.[i], s = k.schwing, zz = c.zt >= 0 ? Math.sin(Math.PI * c.zt) : 0, a = c.a[i], av = c.av[i], osc = s ? Math.sin(clock * TAU * s.takt + c.ph - i * (s.welle ?? .5)) : 0, osc2 = s ? Math.sin(clock * TAU * s.takt * .73 + c.ph * 2 - i * (s.welle ?? .5)) : 0;
        for (let e = 0; e < 3; e++) { let t = (r?.[e] ?? 0) + (e === 0 && i === 0 ? c.ohr : 0); for (const z in k.bei) { const g = smooth(c.bei[z]); if (g > 0) t += ((k.bei as Record<string, V3[]>)[z][i]?.[e] ?? r?.[e] ?? 0) * g - t * g; } if (s) t += s.winkel[e] * (e === 1 ? osc2 : osc); if (k.zucken) t += k.zucken.winkel[e] * zz * (e ? c.zs : 1);
          if (soft > 0) { const push = e === 0 ? (az * 1.1 + ay * 2.2) : e === 1 ? -pyaw * 10 : -ax * 1.1, kF = 90 * (1.15 - soft), dF = 7; av[e] += ((t - a[e]) * kF - av[e] * dF + push * soft * 26) * dt; a[e] = clamp(a[e] + av[e] * dt, t - 45, t + 45); } else a[e] = t; }
        Q[b].copy(Q[sk.parent[b]]).multiply(euler(q1, a[0], a[1], a[2])); lage(b, P[b]); done[b] = 1; }); }
    for (let i = 0; i < n; i++) if (!done[i]) { const p = sk.parent[i]; if (p >= 0) { Q[i].copy(Q[p]); lage(i, P[i]); } else Q[i].copy(Q[becken]); }
    schreiben();
  }
  function schreiben() { for (let i = 0; i < n; i++) { const { x, y, z, w } = Q[i], r = sk.rest[i], p = P[i], k = i * 12, xx = x * x * 2, yy = y * y * 2, zz = z * z * 2, xy = x * y * 2, xz = x * z * 2, yz = y * z * 2, wx = w * x * 2, wy = w * y * 2, wz = w * z * 2;
    const a = 1 - yy - zz, b = xy - wz, c = xz + wy, d = xy + wz, e = 1 - xx - zz, f = yz - wx, g = xz - wy, h = yz + wx, m = 1 - xx - yy;
    out[k] = a; out[k + 1] = b; out[k + 2] = c; out[k + 3] = p.x - a * r.x - b * r.y - c * r.z; out[k + 4] = d; out[k + 5] = e; out[k + 6] = f; out[k + 7] = p.y - d * r.x - e * r.y - f * r.z; out[k + 8] = g; out[k + 9] = h; out[k + 10] = m; out[k + 11] = p.z - g * r.x - h * r.y - m * r.z; } }
  return L;
}

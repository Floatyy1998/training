// Einfache Hausblöcke aus dem Umriss der Karte, in den Wand- und Dachfarben der Gegend. Sie brauchen keinen Bausatz und stehen sofort da, damit eine Stadt nie leer ist,
// auch nicht für Sekunden. Sobald die echten Häuser einer Kachel stehen, verschwinden sie. Bis dahin stecken sie ein Stück kleiner in ihnen, so flimmert nichts.
// Jeder Block trägt das Dach seines Bausatzes (DACH in kacheltoene.ts): Sattel, Walm, Mansarde oder flach mit Brüstung, mit Überstand an der Traufe
import earcut from 'earcut';
import type { Builder, V3 } from './worldmesh';

/** So weit bleibt ein Block hinter der Wand und unter dem Dach des echten Hauses zurück, in Metern */
export const INNEN = .45;
/** Ein Fenster des Musters, in Metern: Breite und Höhe */
const FELD_B = 3.2, FELD_H = 3.1;
/** Dunkler wird keine Wand (Helligkeit der Farbe, linear): Auf der Schattenseite stand ein Block aus dunklem Holz sonst fast schwarz da (Gion, gemessen 23 von 255) */
export const WAND_MIN = .3;
/** Fester Zufall von 0 bis 1 aus einer Zahl */ const wuerfel = (v: number) => { const s = Math.sin(v * 12.9898) * 43758.5453; return s - Math.floor(s); };
const flaeche = (p: number[][]) => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
const hell = (c: number[]) => .2126 * c[0] + .7152 * c[1] + .0722 * c[2], mal = (c: number[], f: number) => c.map(v => v * f);
/** Wandfarbe, mindestens so hell wie WAND_MIN. Der Farbton bleibt */
export function wandton(c: number[]): number[] { const l = hell(c); if (l >= WAND_MIN) return c; const f = WAND_MIN / Math.max(l, .03), rest = WAND_MIN - l * f; return c.map(v => Math.min(1, v * f + rest)); }
/** Umriss, Ecke für Ecke versetzt: um > 0 nach innen, um < 0 nach außen. Ohne Prüfung, ob er sich dabei überschlägt */
function versetze(p: [number, number][], um: number): [number, number][] {
  const s = Math.sign(flaeche(p)) || 1, n = p.length;
  return p.map((b, i): [number, number] => { const a = p[(i + n - 1) % n], c = p[(i + 1) % n], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, l2 = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1, nx1 = -(b[1] - a[1]) / l1 * s, nz1 = (b[0] - a[0]) / l1 * s, nx2 = -(c[1] - b[1]) / l2 * s, nz2 = (c[0] - b[0]) / l2 * s, k = um / Math.max(.45, 1 + nx1 * nx2 + nz1 * nz2); return [b[0] + (nx1 + nx2) * k, b[1] + (nz1 + nz2) * k]; });
}
/** Umriss, ringsum nach innen gerückt. Winzige Häuser bleiben, wie sie sind */
export function schrumpfe(p: [number, number][], um: number): [number, number][] {
  const A = flaeche(p), s = Math.sign(A) || 1, n = p.length; let lang = 0; for (let i = 0; i < n; i++) lang += Math.hypot(p[(i + 1) % n][0] - p[i][0], p[(i + 1) % n][1] - p[i][1]); if (Math.abs(A) < lang * um * 1.5) return p;
  const q = versetze(p, um), B = flaeche(q); return Math.sign(B) === s && Math.abs(B) < Math.abs(A) && Math.abs(B) > Math.abs(A) * .3 ? q : p;
}
export type Klotzhaus = { plan: [number, number][]; loecher?: [number, number][][]; /** Fuß der Wände und First oder Dachkante in Metern */ y0: number; y1: number;
  /** Achsen und Maße des kleinsten Rechtecks. Fehlt es, gibt es kein Dach mit First */ box?: { ar: number; ux: number; uz: number; u0: number; u1: number; v0: number; v1: number } | null; /** Dachhöhe als Anteil der Hausbreite, 0 für flach. Gilt nur, wenn form fehlt */ steil: number; wand: number[]; dach: number[];
  /** Dach des Bausatzes (DACH in kacheltoene.ts): 'sattel', 'giebel', 'walm', 'fusswalm', 'mansarde' oder 'flach'. Fehlt die Form, entscheidet wie früher nur steil: Satteldach auf schmalem Rechteck, sonst eine glatte Platte */ form?: string; /** Neigung in Grad */ neigung?: number; /** Überstand an der Traufe in Metern */ ueber?: number };
/** Ein Stück Wand: Abschnitt einer Kante mit eigener Farbe und Traufhöhe */
type Stueck = { /** Nummer der Kante und Lage der Enden darauf, 0 bis 1 */ k: number; a0: number; a1: number; /** so viel tiefer liegt die Traufe */ ab: number; farbe: number[]; u0: number; u1: number };
/** Baut einen Block. Gibt zurück, ob er ein Satteldach bekam */
export function klotz(B: Builder, h: Klotzhaus): boolean {
  const b = h.box, ecke = (u: number, v: number): [number, number] => [b!.ux * u - b!.uz * v, b!.uz * u + b!.ux * v], eng = h.plan.length > 40 && b ? null : schrumpfe(h.plan, INNEN);
  const plan = eng ?? (b ? [ecke(b.u0, b.v0), ecke(b.u1, b.v0), ecke(b.u1, b.v1), ecke(b.u0, b.v1)] : h.plan), A = flaeche(plan), kurz = b ? Math.min(b.u1 - b.u0, b.v1 - b.v0) : 99, recht = !!b && kurz < 16 && !h.loecher?.length && Math.abs(flaeche(h.plan)) > b.ar * .8;
  const wand = h.form ? wandton(h.wand) : h.wand, grad = (h.neigung ?? 0) * Math.PI / 180, ganz = h.y1 - h.y0, halb = Math.max(.5, kurz / 2 - INNEN), glatt: [number, number] = [.02, .02], g4: [number, number][] = [glatt, glatt, glatt, glatt], g3 = g4.slice(0, 3);
  // Welches Dach? Schmale Rechtecke bekommen einen First, alles andere ein Dach, das ringsum zur Mitte ansteigt und oben flach endet
  let art: 'sattel' | 'walm' | 'ring' | 'mansarde' | 'bruestung' | 'platt' = !h.form ? recht && h.steil > 0 ? 'sattel' : 'platt' : h.form === 'mansarde' ? 'mansarde' : h.form === 'flach' || !(grad > .01) ? 'bruestung' : recht ? h.form === 'walm' || h.form === 'fusswalm' ? 'walm' : 'sattel' : 'ring';
  let dh = 0, ein = 0, innen: [number, number][] = plan;
  if (art === 'sattel' || art === 'walm') dh = h.form ? Math.min(halb * Math.tan(grad), ganz * .42) : Math.min(kurz * h.steil, ganz * .4);
  else if (art === 'ring' || art === 'mansarde') {
    dh = art === 'mansarde' ? Math.min(2.5, ganz * .35) : 0; ein = art === 'mansarde' ? dh * .364 : h.loecher?.length ? 1.5 : Math.max(1.5, Math.min(3, .3 * (b ? kurz : Math.sqrt(Math.abs(A)) * .7)));
    innen = schrumpfe(plan, ein); if (innen === plan && art === 'ring' && ein > 1.5) { ein = 1.5; innen = schrumpfe(plan, ein); }
    if (innen === plan) { art = 'platt'; dh = 0; } else if (art === 'ring') dh = Math.min(ein * Math.tan(grad), ganz * .42);
  } else if (art === 'bruestung') { innen = schrumpfe(plan, .3); if (innen === plan) art = 'platt'; }
  const oben = h.y1 - INNEN - dh, t = art === 'ring' || art === 'mansarde' ? dh / ein : art === 'sattel' || art === 'walm' ? dh / halb : 0, /** Überstand der Traufe vor der Wand des Blocks. Das echte Haus steht INNEN weiter außen und hat denselben Überstand */ aus = h.form && (art === 'sattel' || art === 'walm' || art === 'ring') ? Math.max(0, Math.min(1.4, INNEN + (h.ueber ?? 0) - .12)) : 0, trauf = oben - aus * t, unten = mal(h.dach, .5);
  /** Zeilen wechseln die Traufhöhe nur, wo das Dach dem Umriss folgt */ const senken = art === 'ring' || art === 'mansarde' || art === 'bruestung', deckel = art === 'bruestung' ? oben - .75 : oben + (art === 'ring' || art === 'mansarde' ? dh : 0);
  /** Höhe der Wand eines Stücks: bis unter das Dach, das dort beginnt */ const kopf = (ab: number) => art === 'ring' || art === 'mansarde' ? trauf - ab + aus / (aus + ein) * (oben + dh - trauf + ab) : oben - ab;
  const stuecke = (r: [number, number][], zeile: boolean): Stueck[] => { const l0: Stueck[] = []; let u = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < .05) continue; const n = Math.max(1, Math.round(l / FELD_B)), u1 = l < 1.6 ? 0 : n;
      /* Eine lange Zeile, die die Karte als einen Umriss führt, zerfällt alle 12 bis 20 m in Abschnitte: jeder etwas heller oder dunkler (8 %) und mit eigener Traufhöhe (bis 60 cm tiefer). Sonst stünde am Fluss eine Fabrik von 300 m statt einer Häuserzeile */ const teile = l > 26 && u1 ? Math.round(l / (13 + 6 * wuerfel(p[0] * .37 + p[1] * .91))) : 1;
      for (let j = 0, k0 = 0; j < teile; j++) { const k1 = j === teile - 1 ? n : Math.round(n * (j + 1) / teile); if (k1 <= k0 && teile > 1) continue; const z = wuerfel(p[0] * 7.3 + p[1] * 3.1 + j * 12.7), w = wuerfel(p[0] * 1.9 - p[1] * 5.3 + j * 4.1), f = .92 + .16 * z;
        l0.push({ k: i, a0: teile > 1 ? k0 / n : 0, a1: teile > 1 ? k1 / n : 1, ab: teile > 1 && zeile && senken ? .6 * wuerfel(p[0] * 3.3 + p[1] * 8.7 + j * 2.9) : 0, farbe: teile > 1 ? [wand[0] * f, wand[1] * f * (.98 + .04 * w), wand[2] * f * (.95 + .1 * w)] : wand, u0: u1 ? u + u1 * (teile > 1 ? k0 / n : 0) : -1, u1: u1 ? u + u1 * (teile > 1 ? k1 / n : 1) : -1 }); k0 = k1; }
      u += u1; } return l0; };
  const auf = (r: [number, number][], s: Stueck, a: number, y: number): V3 => { const p = r[s.k], q = r[(s.k + 1) % r.length]; return [p[0] + (q[0] - p[0]) * a, y, p[1] + (q[1] - p[1]) * a]; }, raus = (r: [number, number][], s: Stueck, dreh: number): V3 => { const p = r[s.k], q = r[(s.k + 1) % r.length]; return [(q[1] - p[1]) * dreh, 0, -(q[0] - p[0]) * dreh]; };
  const waende = (r: [number, number][], L: Stueck[], dreh: number, bis: (ab: number) => number) => { const hoch = Math.max(1, Math.round((oben - h.y0) / FELD_H)); for (const s of L) { const y = bis(s.ab), v = hoch * (y - h.y0) / Math.max(.5, oben - h.y0); B.face([auf(r, s, s.a0, h.y0), auf(r, s, s.a1, h.y0), auf(r, s, s.a1, y), auf(r, s, s.a0, y)], raus(r, s, dreh), s.farbe, s.u0 >= 0 ? [[s.u0, 0], [s.u1, 0], [s.u1, v], [s.u0, v]] : g4); } };
  const dreh = Math.sign(A) || 1, L = stuecke(plan, true); waende(plan, L, dreh, kopf);
  for (const r of h.loecher ?? []) waende(r, stuecke(r, false), -(Math.sign(flaeche(r)) || 1), () => art === 'bruestung' ? oben : deckel);
  const P = (u: number, v: number, y: number): V3 => { const [x, z] = ecke(u, v); return [x, y, z]; }, n3 = (u: number, v: number, w: number): V3 => { const [x, z] = ecke(u, v); return [x, w, z]; };
  if (art === 'sattel' || art === 'walm') { const i = INNEN, U0 = b!.u0 + i, U1 = b!.u1 - i, V0 = b!.v0 + i, V1 = b!.v1 - i, laengs = U1 - U0 >= V1 - V0, y = oben + dh, o = aus;
    if (art === 'sattel') { const m = laengs ? (V0 + V1) / 2 : (U0 + U1) / 2;
      if (laengs) { B.face([P(U0, V0 - o, trauf), P(U1, V0 - o, trauf), P(U1, m, y), P(U0, m, y)], n3(0, -1, 1), h.dach, g4); B.face([P(U0, V1 + o, trauf), P(U1, V1 + o, trauf), P(U1, m, y), P(U0, m, y)], n3(0, 1, 1), h.dach, g4); B.face([P(U0, V0, oben), P(U0, V1, oben), P(U0, m, y)], n3(-1, 0, 0), wand, g3); B.face([P(U1, V0, oben), P(U1, V1, oben), P(U1, m, y)], n3(1, 0, 0), wand, g3);
        if (o > 0) { B.face([P(U0, V0, trauf), P(U1, V0, trauf), P(U1, V0 - o, trauf), P(U0, V0 - o, trauf)], [0, -1, 0], unten, g4); B.face([P(U0, V1, trauf), P(U1, V1, trauf), P(U1, V1 + o, trauf), P(U0, V1 + o, trauf)], [0, -1, 0], unten, g4); } }
      else { B.face([P(U0 - o, V0, trauf), P(U0 - o, V1, trauf), P(m, V1, y), P(m, V0, y)], n3(-1, 0, 1), h.dach, g4); B.face([P(U1 + o, V0, trauf), P(U1 + o, V1, trauf), P(m, V1, y), P(m, V0, y)], n3(1, 0, 1), h.dach, g4); B.face([P(U0, V0, oben), P(U1, V0, oben), P(m, V0, y)], n3(0, -1, 0), wand, g3); B.face([P(U0, V1, oben), P(U1, V1, oben), P(m, V1, y)], n3(0, 1, 0), wand, g3);
        if (o > 0) { B.face([P(U0, V0, trauf), P(U0, V1, trauf), P(U0 - o, V1, trauf), P(U0 - o, V0, trauf)], [0, -1, 0], unten, g4); B.face([P(U1, V0, trauf), P(U1, V1, trauf), P(U1 + o, V1, trauf), P(U1 + o, V0, trauf)], [0, -1, 0], unten, g4); } } }
    else { /* Walm: First längs der langen Seite, an beiden Enden um die halbe Breite eingerückt. Ein Quadrat wird zur Pyramide */ const hb = (laengs ? V1 - V0 : U1 - U0) / 2, a0 = laengs ? U0 : V0, a1 = laengs ? U1 : V1, c0 = laengs ? V0 : U0, c1 = laengs ? V1 : U1, f0 = Math.min(a0 + hb, (a0 + a1) / 2), f1 = Math.max(a1 - hb, (a0 + a1) / 2), m = (c0 + c1) / 2, Q = (a: number, c: number, yy: number) => laengs ? P(a, c, yy) : P(c, a, yy), N = (a: number, c: number, w: number) => laengs ? n3(a, c, w) : n3(c, a, w);
      B.face([Q(a0 - o, c0 - o, trauf), Q(a1 + o, c0 - o, trauf), Q(f1, m, y), Q(f0, m, y)], N(0, -1, 1), h.dach, g4); B.face([Q(a0 - o, c1 + o, trauf), Q(a1 + o, c1 + o, trauf), Q(f1, m, y), Q(f0, m, y)], N(0, 1, 1), h.dach, g4); B.face([Q(a0 - o, c0 - o, trauf), Q(a0 - o, c1 + o, trauf), Q(f0, m, y)], N(-1, 0, 1), h.dach, g3); B.face([Q(a1 + o, c0 - o, trauf), Q(a1 + o, c1 + o, trauf), Q(f1, m, y)], N(1, 0, 1), h.dach, g3);
      if (o > 0) for (const [p0, p1, q0, q1] of [[[a0, c0], [a1, c0], [a1 + o, c0 - o], [a0 - o, c0 - o]], [[a1, c0], [a1, c1], [a1 + o, c1 + o], [a1 + o, c0 - o]], [[a1, c1], [a0, c1], [a0 - o, c1 + o], [a1 + o, c1 + o]], [[a0, c1], [a0, c0], [a0 - o, c0 - o], [a0 - o, c1 + o]]]) B.face([Q(p0[0], p0[1], trauf), Q(p1[0], p1[1], trauf), Q(q0[0], q0[1], trauf), Q(q1[0], q1[1], trauf)], [0, -1, 0], unten, g4); } }
  if (art === 'ring' || art === 'mansarde') { /* Dach ringsum: von der Traufe vor der Wand hinauf zum eingerückten Umriss, oben flach. Jedes Stück der Zeile hat seine Traufhöhe, dazwischen schließt ein kleines Dreieck */
    const E = aus > 0 ? versetze(plan, -aus) : plan, yI = oben + dh, mitte = (s: Stueck): V3 => auf(plan, s, (s.a0 + s.a1) / 2, 0);
    for (let j = 0; j < L.length; j++) { const s = L[j], ye = trauf - s.ab, nr = raus(plan, s, dreh), lang = Math.hypot(nr[0], nr[2]) || 1;
      B.face([auf(E, s, s.a0, ye), auf(E, s, s.a1, ye), auf(innen, s, s.a1, yI), auf(innen, s, s.a0, yI)], [nr[0] / lang, .6, nr[2] / lang], h.dach, g4); if (aus > 0) B.face([auf(plan, s, s.a0, ye), auf(plan, s, s.a1, ye), auf(E, s, s.a1, ye), auf(E, s, s.a0, ye)], [0, -1, 0], unten, g4);
      const v = L[(j + 1) % L.length]; if (L.length > 1 && Math.abs(v.ab - s.ab) > .01) { /* Stufe zum nächsten Stück, von der tieferen Seite aus zu sehen */ const tief = v.ab > s.ab ? v : s, m = mitte(tief), e0 = auf(E, s, s.a1, trauf - s.ab), e1 = auf(E, s, s.a1, trauf - v.ab), hin: V3 = [m[0] - e0[0], 0, m[2] - e0[2]]; B.face([e0, e1, auf(innen, s, s.a1, yI)], hin, h.dach, g3); if (aus > 0) { const w0 = auf(plan, s, s.a1, trauf - s.ab), w1 = auf(plan, s, s.a1, trauf - v.ab); B.face([w0, e0, e1, w1], hin, wand, g4); } } }
  }
  if (art === 'bruestung') { /* Flachdach hinter einer Brüstung: Die Wand läuft 30 bis 75 cm über das Dach hinaus, oben und innen etwas dunkler */ const rand = mal(wand, .82), schatten = mal(wand, .66);
    for (let j = 0; j < L.length; j++) { const s = L[j], y = oben - s.ab, nr = raus(plan, s, dreh); B.face([auf(plan, s, s.a0, y), auf(plan, s, s.a1, y), auf(innen, s, s.a1, y), auf(innen, s, s.a0, y)], [0, 1, 0], rand, g4); B.face([auf(innen, s, s.a0, deckel), auf(innen, s, s.a1, deckel), auf(innen, s, s.a1, y), auf(innen, s, s.a0, y)], [-nr[0], 0, -nr[2]], schatten, g4);
      const v = L[(j + 1) % L.length]; if (L.length > 1 && Math.abs(v.ab - s.ab) > .01) { const tief = v.ab > s.ab ? v : s, m = auf(plan, tief, (tief.a0 + tief.a1) / 2, 0), w0 = auf(plan, s, s.a1, oben - s.ab), hin: V3 = [m[0] - w0[0], 0, m[2] - w0[2]]; B.face([w0, auf(innen, s, s.a1, oben - s.ab), auf(innen, s, s.a1, oben - v.ab), auf(plan, s, s.a1, oben - v.ab)], hin, rand, g4); } } }
  // Deckel: die flache Mitte des Dachs. Unter einem First nur, wo der Umriss über das Rechteck hinausgeht
  if (!(art === 'sattel' || art === 'walm') || Math.abs(A) > (b!.u1 - b!.u0 - 2 * INNEN) * (b!.v1 - b!.v0 - 2 * INNEN) * 1.02) { const aussen = art === 'ring' || art === 'mansarde' ? innen : plan, ringe = [aussen, ...h.loecher ?? []], fl = ringe.flat(2), lo: number[] = []; let k = 0; for (const r of ringe) { if (k) lo.push(k); k += r.length; }
    const tr = earcut(fl, lo.length ? lo : undefined), y = art === 'sattel' || art === 'walm' ? oben : deckel, farbe = art === 'mansarde' ? mal(h.dach, 1.12) : h.dach; for (let i = 0; i < tr.length; i += 3) B.face([tr[i], tr[i + 1], tr[i + 2]].map((q): V3 => [fl[q * 2], y, fl[q * 2 + 1]]), [0, 1, 0], farbe, g3); }
  return art === 'sattel';
}
/** Ein Fensterfeld als Bild (Graustufen, 64 mal 64): helle Wand mit einem Fenster als weichem, etwas dunklerem Feld. Nie ein schwarzes Loch: Die Blöcke stehen nur Sekunden, sollen aber wie Häuser im Dunst wirken, nicht wie Bunker. Unten links ist Wand, dort sitzen Dächer und Giebel */
export function fensterfeld(n = 64): Uint8Array { const d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = (x + .5) / n, v = (y + .5) / n, rahmen = u > .31 && u < .69 && v > .27 && v < .8, glas = u > .35 && u < .65 && v > .31 && v < .76 && Math.abs(u - .5) > .015, w = glas ? 152 : rahmen ? 238 : 232; d.set([w, w, glas ? 160 : w, 255], (y * n + x) * 4); } return d; }

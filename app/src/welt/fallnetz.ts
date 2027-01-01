// Netze der Wasserfälle (worldfall.ts), ohne three und ohne Browser, damit Tests sie nachrechnen können.
// fall je Punkt, Wasser: Meter quer, Sekunden seit der Kante, Anteil der Fallhöhe, Deckung (0 am Saum). Gischt: Ecke -1 bis 1, Zufall, Deckkraft. Becken: Meter längs, Meter quer, Schaum, 1.
import type { Fall } from './faelle.ts';

export type Falle = { pos: Float32Array; fall: Float32Array; idx: Uint32Array; /** nur Gischt: Drift, Steighöhe, Größe, Durchläufe je Sekunde */ karte?: Float32Array; /** so weit ragt die Gischt über ihre Punkte hinaus */ weit?: number };
/** Fußpunkte des Wassers, um den Ort des Falls: x, y, z, Breite */
export type Fuss = [number, number, number, number][];
type Ort = (lat: number, lon: number) => [number, number];
type Boden = (x: number, z: number) => number | null | undefined;
const G = 9.81, /** so schnell fällt zerstäubtes Wasser höchstens (m/s) */ VMAX = 26;
/** Sekunden für d Meter freien Fall aus v0 */
const dauer = (d: number, v0: number) => { const v = Math.sqrt(v0 * v0 + 2 * G * d); return v <= VMAX ? (v - v0) / G : (VMAX - v0) / G + (d - (VMAX * VMAX - v0 * v0) / (2 * G)) / VMAX; };
const zufall = (i: number, k: number) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
/** Weiches Rauschen entlang einer Länge, -1 bis 1 */
const welle = (s: number, k: number) => { const i = Math.floor(s), f = s - i, t = f * f * (3 - 2 * f); return (zufall(i, k) * (1 - t) + zufall(i + 1, k) * t) * 2 - 1; };

const gitter = (spalten: number, reihen: number, weg?: (s: number) => boolean) => { const l: number[] = []; for (let s = 0; s + 1 < spalten; s++) { if (weg?.(s)) continue; for (let r = 0; r + 1 < reihen; r++) { const a = s * reihen + r, b = a + reihen; l.push(a, a + 1, b, b, a + 1, b + 1); } } return Uint32Array.from(l); };

/** Freier Fall über eine Kante. Die Linie läuft so, dass das Wasser rechts von ihr hinunterfällt */
export function netzKante(e: Fall, ort: Ort, tier: number, boden: Boden): { wasser: Falle; fuss: Fuss } | null {
  const roh = e.kante!.map(([la, lo, m]) => [...ort(la, lo), m ?? 1] as [number, number, number]), schritt = [14, 7, 5, 4][tier] * (e.fein ?? 1), P: [number, number, number][] = [roh[0]];
  for (let i = 1; i < roh.length; i++) { const a = roh[i - 1], b = roh[i], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / schritt)); for (let k = 1; k <= n; k++) P.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, a[2] + (b[2] - a[2]) * k / n]); }
  const R = [10, 13, 16, 18][tier], n = P.length, pos = new Float32Array(n * R * 3), fall = new Float32Array(n * R * 4), fuss: Fuss = [], wurf = e.wurf ?? 6; let s = 0, naechster = 0;
  for (let i = 0; i < n; i++) {
    if (i) s += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
    // Die Richtung kommt aus einem längeren Stück der Kante, sonst faltet sich der Vorhang an jeder Ecke
    const w = Math.max(1, Math.round(18 / schritt)), a = P[Math.max(0, i - w)], b = P[Math.min(n - 1, i + w)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
    const oben = e.oben ?? boden(P[i][0], P[i][1]); if (oben == null) return null; const y0 = oben + (e.ueber ?? .12), H = y0 - (e.unten ?? 0), rippe = 1.6 * welle(s / 17, 1) + .8 * welle(s / 6, 2), schub = Math.max(.5, wurf + rippe * Math.min(1, wurf / 5));
    // Wo die Kante etwas höher steht, bleibt der Fels frei: Der Vorhang zerfällt in einzelne Fälle
    const w1 = welle(s / 46, 21) + .45 * welle(s / 17, 22), l1 = Math.min(1, Math.max(0, (w1 - .12) / .3)), luecke = (e.luecken ?? 0) * l1 * l1 * (3 - 2 * l1);
    for (let r = 0; r < R; r++) { const o = i * R + r, /* zwei Reihen noch auf dem Fluss (glattes, dunkles Wasser vor der Kante), die dritte an der Kante, danach dichter oben als unten */ d = r < 3 ? 0 : H * ((r - 2) / (R - 3)) ** 2, vor = r === 0 ? -34 : r === 1 ? -9 : .4 + schub * Math.sqrt(d / H);
      pos[o * 3] = P[i][0] + nx * vor; pos[o * 3 + 1] = y0 - d - (r === 2 ? .1 : 0) + (r < 2 ? .12 : 0); pos[o * 3 + 2] = P[i][1] + nz * vor;
      fall[o * 4] = s; fall[o * 4 + 1] = r === 0 ? -9 : r === 1 ? -3 : dauer(d, 2); fall[o * 4 + 2] = r < 3 ? 0 : d / H; fall[o * 4 + 3] = P[i][2] * (r < 3 ? 1 : 1 - luecke) * Math.min(1, i / 1.5, (n - 1 - i) / 1.5) * (r === 0 ? 0 : 1); }
    if (s >= naechster && P[i][2] > .2) { fuss.push([P[i][0] + nx * (schub + 3), y0 - H, P[i][1] + nz * (schub + 3), e.gischt?.abstand ?? 20]); naechster = s + (e.gischt?.abstand ?? 20) * (tier ? 1 : 2.2); }
  }
  return { wasser: { pos, fall, idx: gitter(n, R, i => P[i][2] <= .02 && P[i + 1][2] <= .02) }, fuss };
}

/** Wasser, das am gezeichneten Hang herunterläuft. Linie von oben nach unten, je Punkt die Breite. Folgt dem Gelände Punkt für Punkt, an steilen Stellen fällt es frei darüber hinweg */
export function netzLauf(e: Fall, ort: Ort, tier: number, boden: Boden, /** so weit steht das Wasser vor dem Hang (m). Auf dem groben Gelände der Ferne mehr, sonst versinkt es in dessen Dreiecken */ luft = .55): { wasser: Falle; fuss: Fuss; /** nasser Fels unter und neben dem Wasser */ fels: Falle } | null {
  const L = e.lauf!.map(([la, lo, b]) => [...ort(la, lo), b] as [number, number, number]), T: { x: number; z: number; b: number; y: number; dx: number; dz: number }[] = [];
  for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l)); for (let k = i === 1 ? 0 : 1; k <= n; k++) { const t = k / n, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t, y = boden(x, z); if (y == null) return null; T.push({ x, z, y, b: a[2] + (b[2] - a[2]) * t, dx: (b[0] - a[0]) / (l || 1), dz: (b[1] - a[1]) / (l || 1) }); } }
  // Wasser fließt nie bergauf: Kleine Gegenhänge des groben Geländes gleicht der tiefste Wert davor aus
  for (let i = 1; i < T.length; i++) T[i].y = Math.min(T[i].y, T[i - 1].y); const H = T[0].y - T[T.length - 1].y; if (H < 4) return null;
  const weg = [0]; for (let i = 1; i < T.length; i++) weg.push(weg[i - 1] + Math.hypot(1, T[i].y - T[i - 1].y)); const lang = weg[weg.length - 1], R = Math.min([22, 44, 60, 70][tier], Math.max(6, Math.round(lang / [9, 5, 4, 3][tier]))), Q = tier ? 7 : 5;
  const pos = new Float32Array(Q * R * 3), fall = new Float32Array(Q * R * 4), fpos = new Float32Array(Q * R * 3), ffall = new Float32Array(Q * R * 4), fuss: Fuss = []; let zeit = 0, frei = 0, vor = T[0].y;
  for (let r = 0, j = 0; r < R; r++) { const ziel = lang * r / (R - 1); while (j + 1 < T.length - 1 && weg[j + 1] < ziel) j++; const f = Math.min(1, Math.max(0, (ziel - weg[j]) / (weg[j + 1] - weg[j] || 1))), a = T[j], b = T[j + 1], M = (k: 'x' | 'y' | 'z' | 'b' | 'dx' | 'dz') => a[k] + (b[k] - a[k]) * f, x = M('x'), z = M('z'), y = M('y'), dx = M('dx'), dz = M('dz'), steil = Math.min(6, a.y - b.y);
    // Freier Fall beginnt neu, wo der Hang flacher als 45 Grad ist: Dort schlägt das Wasser auf und stäubt
    const h = vor - y; vor = y; if (steil > 1) frei += h; else { if (frei > 9) fuss.push([x, y + 1, z, M('b')]); frei = 0; } const v = Math.min(VMAX * .8, Math.sqrt(16 + 2 * G * frei * .7)); if (r) zeit += lang / (R - 1) / v;
    const breit = M('b') * (1 + .22 * welle(ziel / 13, 5)), quer = e.schwung ? welle(ziel / 40, 7) * e.schwung : 0, heb = luft * Math.hypot(1, steil);
    for (let q = 0; q < Q; q++) { const u = q / (Q - 1) * 2 - 1, s = u * breit / 2 + quer, px = x - dz * s, pz = z + dx * s, o = q * R + r, g = boden(px, pz) ?? y;
      // Neben der Mitte zählt der höhere von Hang und Wasserspiegel, höchstens aber ein paar Meter: Sonst kröche das Wasser seitlich die Rinne hinauf
      pos[o * 3] = px; pos[o * 3 + 1] = Math.max(y, Math.min(g, y + 2.5 + steil * 2)) + heb * (1 - .35 * u * u); pos[o * 3 + 2] = pz;
      // Der nasse Fels reicht weiter als das Wasser, unregelmäßig breit, und liegt dicht auf dem Hang
      const fb = breit * .5 + 3.5 + 2.5 * welle(ziel / 9 + (u > 0 ? 50 : 0), 11), fs = u * fb + quer, fx = x - dz * fs, fz = z + dx * fs, fg = boden(fx, fz) ?? y; fpos[o * 3] = fx; fpos[o * 3 + 1] = Math.max(Math.min(y, fg + 4), Math.min(fg, y + 2.5 + steil * 2)) + heb * .45; fpos[o * 3 + 2] = fz;
      ffall[o * 4] = fs + 40; ffall[o * 4 + 1] = ziel; ffall[o * 4 + 2] = Math.min(1, steil / 1.2); ffall[o * 4 + 3] = (1 - u * u) * Math.min(1, r / 1.5, (R - 1 - r) / 1.5 + .25);
      fall[o * 4] = s + 40; fall[o * 4 + 1] = zeit + .2; fall[o * 4 + 2] = Math.min(1, frei / 120); fall[o * 4 + 3] = (1 - Math.abs(u) ** 3) * Math.min(1, r / 1.2 + .3); } }
  const E = T[T.length - 1]; fuss.push([E.x, E.y + 1, E.z, E.b * 1.5]); return { wasser: { pos, fall, idx: gitter(Q, R) }, fuss, fels: { pos: fpos, fall: ffall, idx: gitter(Q, R) } };
}

/** Achse einer Wand: Ursprung (erster Punkt von lauf), Richtung talwärts, Richtung entlang der Wand */
const achse = (e: Fall, ort: Ort) => { const l = e.lauf!, a = ort(l[0][0], l[0][1]), b = ort(l[l.length - 1][0], l[l.length - 1][1]), w = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, dx = (b[0] - a[0]) / w, dz = (b[1] - a[1]) / w; return { a, dx, dz, an: (s: number, u: number): [number, number] => [a[0] + dx * u - dz * s, a[1] + dz * u + dx * s] }; };
const sanft = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Schnitt der Wand an der Stelle s: Fuß (Abstand, Höhe), Oberkante (Abstand, Höhe) */
const schnitt = (e: Fall, s: number) => { const P = e.wand!.profil; let i = 0; while (i + 2 < P.length && P[i + 1][0] < s) i++; const f = Math.min(1, Math.max(0, (s - P[i][0]) / (P[i + 1][0] - P[i][0]))), g = (k: number) => P[i][k] + (P[i + 1][k] - P[i][k]) * f; return [g(1), g(2), g(3), g(4)]; };
/** So weit laufen die Enden der Wand in den Hang aus (m) */ const SAUM = 75;
/** Vorderkante der Wand in Metern talwärts, an der Stelle s in der Höhe y. Pfeiler und Rinnen, darin Absätze; hinter dem Wasser eine flache, glatte Nische */
const vorn = (e: Fall, s: number, y: number) => { const P = e.wand!.profil, [uf, yf, uo, yo] = schnitt(e, s), rand = Math.min(s - P[0][0], P[P.length - 1][0] - s), f = sanft(0, SAUM, rand), t = Math.min(1, Math.max(0, (y - yf) / (yo - yf))), k = 1 - Math.exp(-((s / 26) ** 2));
  const form = (/* Orte 4: ohne Fall kräftigere Pfeiler, sonst hängt die lange Wand wie ein Vorhang da */ e.trocken ? 15 * welle(s / 83, 41) : 0) + 9 * welle(s / 47, 31) + 4.5 * welle(s / 17 + y / 260, 32) + 1.8 * welle(s / 6.5, 33), y2 = y + 9 * welle(s / 60, 34), absatz = 3.2 * welle(y2 / 27, 35) + 1.5 * welle(y2 / 9.5 + s / 90, 36), schutt = 16 * (1 - sanft(0, .13, t)), /* Wer der Strecke folgt, schaut die Wand entlang: Vor dem Wasser weicht sie zurück, dahinter steht sie vor, sonst verdeckt der nächste Pfeiler den Fall */ schraeg = (e.wand!.dreh ?? 0) * Math.tanh(s / 40) * Math.exp(-((s / 170) ** 2));
  const wand = uf + schraeg - (e.wand!.lehne ?? .07) * (y - yf) + (form * (.25 + .75 * k) + absatz * (.35 + .65 * k)) + schutt * (.6 + .4 * welle(s / 21, 37)) - 5 * (1 - k), hang = uf + (uo - uf) * t - 14 * (1 - f); return hang + (wand - hang) * f; };
/** Senkrechte Felswand vor dem zu flachen Hang. fall je Punkt: Meter entlang, Höhe, Grün (Absatz, Rand oben) 0 bis 1, Nässe 0 bis 1 */
export function netzWand(e: Fall, ort: Ort, tier: number, /** Auf dem groben Gelände der Ferne rückt die Wand so weit vor, dass kein Hang vor ihr steht */ boden?: Boden): { fels: Falle; vor: number } {
  const A = achse(e, ort), P = e.wand!.profil, s0 = P[0][0], lang = P[P.length - 1][0] - s0, N = Math.round(lang / [11, 7, 5, 4][tier]) + 1, R = [20, 34, 46, 56][tier], D = 3, Z = R + D, pos = new Float32Array(N * Z * 3), fall = new Float32Array(N * Z * 4); let vor = 0;
  if (boden) for (let i = 2; i < 11; i++) for (const t of [.3, .45, .6]) { const s = s0 + lang * i / 12, [, yf, , yo] = schnitt(e, s), y = yf + (yo - yf) * t; for (let q = 130; q > vor; q -= 10) { const h = boden(...A.an(s, vorn(e, s, y) + q)); if (h != null && h > y) { vor = q; break; } } }
  for (let i = 0; i < N; i++) { const s = s0 + lang * i / (N - 1), [, yf, uo, yo0] = schnitt(e, s), yo = yo0 + 4 * welle(s / 23, 38) + (e.trocken ? (24 * welle(s / 150, 39) + 11 * welle(s / 52, 40)) * sanft(0, SAUM, Math.min(s - s0, s0 + lang - s)) : 0), rand = Math.min(s - s0, s0 + lang - s), f = sanft(0, SAUM, rand);
    for (let r = 0; r < Z; r++) { const o = i * Z + r, t = Math.min(1, r / (R - 1)), y = r < R ? yf - 14 + (yo - yf + 14) * t : yo + (r - R + 1) * 1.5 - (r === Z - 1 ? 9 : 0), kante = vorn(e, s, yo) - 2, u = (r < R ? vorn(e, s, y) - 2.5 * sanft(.965, 1, t) : kante + (uo - 6 - kante) * (r - R + 1) / D) + vor * f, p = A.an(s, u); pos.set([p[0], y, p[1]], o * 3);
      const steil = r < R && r ? (vorn(e, s, y - 5) - vorn(e, s, y + 5)) / 10 : 0; fall.set([s, y, r >= R ? 1 : Math.max(sanft(.94, 1, t), .75 * sanft(.35, .9, steil), .8 * (1 - f), .8 * (1 - sanft(.02, .14, t))), e.trocken ? 0 : Math.exp(-((s / (5 + 7 * (1 - t))) ** 2))], o * 4); } }
  return { fels: { pos, fall, idx: gitter(N, Z) }, vor };
}
/** Hoher Fall frei vor seiner Wand: schmal an der Kante, unten als Schleier. lauf gibt nur die Breite oben und unten */
export function netzSturz(e: Fall, ort: Ort, tier: number, vor = 0): { wasser: Falle; fuss: Fuss; oben: [number, number, number]; unten: [number, number, number] } {
  const A = achse(e, ort), [, yf, , yo] = schnitt(e, 0), l = e.lauf!, b0 = l[0][2], b1 = l[l.length - 1][2], Q = tier ? 9 : 5, R = [16, 30, 40, 48][tier], y0 = yo + .6, H = y0 - yf - 1, rim = vorn(e, 0, yo) + vor, pos = new Float32Array(Q * R * 3), fall = new Float32Array(Q * R * 4); let quer0 = 0;
  // Freie Bahn: überall mindestens 1,5 m vor dem Fels
  const bahn = (d: number) => { const y = y0 - d; let u = rim + .5 + 15 * Math.sqrt(d / H); for (const s of [-7, -3.5, 0, 3.5, 7]) for (const k of [-5, 0, 5]) u = Math.max(u, vorn(e, s, Math.max(yf, Math.min(yo, y + k))) + vor + 1.5); return u; };
  for (let r = 0; r < R; r++) { const d = r < 2 ? 0 : H * ((r - 1) / (R - 2)) ** 1.35, t = d / H, u = r === 0 ? rim - 26 : bahn(d), b = b0 + (b1 - b0) * t ** .6, quer = (e.schwung ?? 0) * 2.5 * welle(d / 90, 7) * t; quer0 = quer;
    for (let q = 0; q < Q; q++) { const v = q / (Q - 1) * 2 - 1, s = v * b / 2 + quer, o = q * R + r, p = A.an(s, u - 1.2 * t * v * v); pos.set([p[0], y0 - d + (r ? 0 : 1), p[1]], o * 3); fall.set([s * (b0 + 9) / (b + 9) + 40, r ? dauer(d, 2) : -6, t, (1 - Math.abs(v) ** 3) * (r ? 1 : .2)], o * 4); } }
  const F = A.an(quer0, bahn(H) + 2), O = A.an(0, rim); return { wasser: { pos, fall, idx: gitter(Q, R) }, fuss: [[F[0], yf + 1, F[1], b1 * 1.5]], oben: [O[0], yo, O[1]], unten: [F[0], yf, F[1]] };
}

/** Gischt: Karten, die sich zur Kamera drehen, steigen und vergehen */
export function netzGischt(e: Fall, fuss: Fuss, tier: number): Falle | null {
  const g = e.gischt; if (!g || !fuss.length) return null; const je = tier ? g.je : Math.max(1, Math.round(g.je / 2)), n = fuss.length * je, pos = new Float32Array(n * 12), fall = new Float32Array(n * 16), karte = new Float32Array(n * 16), idx = new Uint32Array(n * 6);
  fuss.forEach(([x, y, z, b], i) => { for (let k = 0; k < je; k++) { const c = i * je + k, a = zufall(c, 1), w = zufall(c, 2) * 6.283, gr = g.gross * (.7 + .6 * zufall(c, 3)), /* Jede dritte Karte steigt weit hinauf, die anderen bleiben am Fuß */ hoch = k % 3 === 2 ? g.hoch : g.hoch * (.2 + .3 * zufall(c, 4)), px = x + Math.cos(w) * b * .5 * zufall(c, 5), pz = z + Math.sin(w) * b * .5 * zufall(c, 5);
    for (let q = 0; q < 4; q++) { const o = c * 4 + q; pos.set([px, y + gr * .25, pz], o * 3); fall.set([q === 1 || q === 2 ? 1 : -1, q > 1 ? 1 : -1, a, g.dicht * (k % 3 === 2 ? .7 : 1)], o * 4); karte.set([g.wind ?? 0, hoch, gr, /* ganze Durchläufe in 48 s */ Math.max(3, Math.round(48 / (4 + hoch / 5))) / 48], o * 4); }
    idx.set([0, 1, 2, 0, 2, 3].map(q => c * 4 + q), c * 6); } });
  return { pos, fall, idx, karte, weit: g.gross * 1.5 + g.hoch };
}

/** Schäumendes Wasser zwischen dem Fuß des Vorhangs und der Wand gegenüber */
export function netzBecken(e: Fall, ort: Ort, tier: number): Falle {
  const K = e.kante!.map(q => ort(q[0], q[1])), W = e.becken!.gegen.map(q => ort(q[0], q[1])), y = e.becken!.y, N = [40, 90, 120, 140][tier], R = 4;
  const an = (l: [number, number][]) => { const w = [0]; for (let i = 1; i < l.length; i++) w.push(w[i - 1] + Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1])); return (t: number): [number, number, number] => { const s = t * w[w.length - 1]; let i = 0; while (i + 2 < l.length && w[i + 1] < s) i++; const f = (s - w[i]) / (w[i + 1] - w[i] || 1); return [l[i][0] + (l[i + 1][0] - l[i][0]) * f, l[i][1] + (l[i + 1][1] - l[i][1]) * f, s]; }; };
  const a = an(K), b = an(W), pos = new Float32Array(N * R * 3), fall = new Float32Array(N * R * 4); for (let i = 0; i < N; i++) { const A = a(i / (N - 1)), B = b(i / (N - 1)), l = Math.hypot(B[0] - A[0], B[1] - A[1]); for (let r = 0; r < R; r++) { const t = r / (R - 1), o = i * R + r; pos.set([A[0] + (B[0] - A[0]) * t, y, A[1] + (B[1] - A[1]) * t], o * 3); fall.set([A[2] * (1 - t) + B[2] * t, l * t, 1 - .62 * t, 1], o * 4); } }
  return { pos, fall, idx: gitter(N, R) };
}

/** Umrisse ohne Wald: der Streifen am Wasser selbst und eine Schneise vom Fuß zur Strecke, wenn die nah genug liegt. pts: Punkte der Strecke [Breite, Länge]. Ergebnis wie im Register [Länge, Breite] */
export function freieRinge(e: Fall, pts: [number, number][]): [number, number][][] {
  const l = e.lauf; if (!l || l.length < 2) return []; const kz = 110950, kx = 111320 * Math.cos(e.lat * Math.PI / 180), P = l.map(p => [p[1] * kx, p[0] * kz, p[2]]), out: [number, number][][] = [];
  // Wo die Felswand steht, wächst nichts durch sie hindurch: Streifen von der Oberkante bis kurz vor den Fuß, in Stücken
  if (e.wand) { const A = achse(e, (la, lo) => [lo * kx, -la * kz]), W = e.wand.profil; for (let i = 0; i + 1 < W.length; i++) out.push(([[W[i], 3, -8], [W[i + 1], 3, -8], [W[i + 1], 1, 20], [W[i], 1, 20]] as [number[], number, number][]).map(([q, k, m]) => { const [x, z] = A.an(q[0], q[k] + m); return [+(x / kx).toFixed(6), +(-z / kz).toFixed(6)] as [number, number]; })); }
  if (e.trocken) return out;
  const ring = (a: number[], b: number[], wa: number, wb: number) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d, ny = (b[0] - a[0]) / d; out.push([[a, wa], [b, wb], [b, -wb], [a, -wa]].map(([q, w]) => { const c = q as number[], m = w as number; return [+((c[0] + nx * m) / kx).toFixed(6), +((c[1] + ny * m) / kz).toFixed(6)] as [number, number]; })); };
  for (let i = 1; i < P.length; i++) ring(P[i - 1], P[i], P[i - 1][2] / 2 + 8, P[i][2] / 2 + 8);
  const F = P[P.length - 1]; let best: number[] | null = null, d = 140; for (const [la, lo] of pts) { const q = [lo * kx, la * kz], e2 = Math.hypot(q[0] - F[0], q[1] - F[1]); if (e2 < d) { d = e2; best = q; } } if (best) ring(F, best, F[2] / 2 + 9, 24);
  // Schmale Schneise in Blickrichtung: Nur die Bäume auf den ersten 170 m verdecken einen hohen Fall, dazu die am Fuß
  for (const [la, lo] of e.blick ?? []) { const q = [lo * kx, la * kz], M = P[P.length >> 1], l = Math.hypot(M[0] - q[0], M[1] - q[1]), t = Math.min(1, 170 / l); ring(q, [q[0] + (M[0] - q[0]) * t, q[1] + (M[1] - q[1]) * t], 5, 17); const u = Math.max(0, 1 - 70 / l); if (u > t) ring([q[0] + (M[0] - q[0]) * u, q[1] + (M[1] - q[1]) * u], M, 20, 14); } return out;
}

// Häuser in der Weite: Die Figur bleibt auf der Strecke, an vielen Häusern kommt also nie jemand näher als einige hundert Meter vorbei. Dort ist ein Fenster drei bis fünf Bildpunkte breit.
// Diese Häuser behalten Umriss, Wände, Farben und Dachform, aber Gesimse, Ziegelkanten und Kamine fallen weg, und die Fenster einer Wand werden zu Rastern: ein Eintrag für alle gleichen Reihen statt eines Bildes je Fenster.
// Gebaut wird erst das ganze Haus, danach gekürzt: so stimmt es in Farbe, Höhe und Fensterzahl mit den Bausätzen überein
import type { Bauwerk, Haus, Netz, Plan } from './worldkitbau.ts';

/** Weiter weg von der Strecke (Meter) gibt es Häuser nur in der gröbsten Fassung, je Grafikstufe. Unter 120 m misst der Worker nicht. Sie stehen hinter den vorderen Reihen und wechseln nie die Fassung, darum darf die Grenze näher liegen als FERNAB */
export const WEIT = [120, 120, 150, 330];
/** So weit weg vom Betrachter (Meter) stehen die Häuser einer Zelle in der gröbsten Fassung (ganzKurz), je Grafikstufe. Umgeschaltet wird je Zelle in blick(), worldkit3.ts */
export const FERNAB = [120, 160, 220, 280];
/** Ein Raster gleicher Fenster: Ecke links unten der Reihe, Weg nach rechts (x, z) und Höhe über alles, Bildausschnitt, Zahl nebeneinander und übereinander, Anteil des Fensters an seinem Feld, Akzent- und Wandfarbe */
export type Raster = { x: number; y: number; z: number; dx: number; dz: number; h: number; uv: number[]; nx: number; ny: number; fx: number; fy: number; akz: number[]; wand: number[] };

const OEFFNUNG = new Set(['eg', 'og', 'dg']);
/** Welche Bilder Fenster, Türen und ganze Wandfelder sind, erkannt an ihrem Platz im Bild */
const felder = new WeakMap<Plan, number[][]>(), fensterfelder = (p: Plan) => { let l = felder.get(p); if (!l) felder.set(p, l = p.T.filter(t => t.flach && OEFFNUNG.has(t.rolle)).map(t => t.flach!)); return l; };

/** Netz ohne die Dreiecke, die `gilt` ablehnt, und ohne die Ecken, die dann keiner mehr braucht */
function uebernimm(von: Netz, nach: Netz, gilt?: (a: number, b: number, c: number) => boolean, /** erst ab dieser Nummer */ ab = 0) {
  const neu = new Map<number, number>(), hol = (i: number) => { let k = neu.get(i); if (k === undefined) { k = nach.p(von.pos[i * 3], von.pos[i * 3 + 1], von.pos[i * 3 + 2], von.norm[i * 3], von.norm[i * 3 + 1], von.norm[i * 3 + 2], von.uv[i * 2], von.uv[i * 2 + 1], [von.col[i * 3], von.col[i * 3 + 1], von.col[i * 3 + 2]], [von.aux[i * 4], von.aux[i * 4 + 1], von.aux[i * 4 + 2], von.aux[i * 4 + 3]]); neu.set(i, k); } return k; };
  for (let t = ab; t < von.idx.length; t += 3) { const [a, b, c] = [von.idx[t], von.idx[t + 1], von.idx[t + 2]]; if (!gilt || gilt(a, b, c)) nach.idx.push(hol(a), hol(b), hol(c)); }
}
const haeufig = <X>(l: X[], schl: (x: X) => string): X => { const m = new Map<string, { n: number; x: X }>(); let best: { n: number; x: X } | null = null; for (const x of l) { const k = schl(x), e = m.get(k) ?? { n: 0, x }; e.n++; m.set(k, e); if (!best || e.n > best.n) best = e; } return best!.x; };

/** Fasst die Fensterbilder eines Hauses zu Rastern zusammen */
export function rastern(p: Plan, flach: Netz, /** erst ab dieser Ecke */ ab0 = 0, /** gröbste Fassung: ungefähr gleich breite Reihen einer Wand werden ein einziges Raster mit gleichmäßigen Geschossen, Einzelnes unter 3 m² entfällt */ grob = false): Raster[] {
  type Fenster = { u: number; y: number; w: number; h: number; uv: number[]; akz: number[]; wand: number[] }; const F = fensterfelder(p), waende = new Map<string, { ux: number; uz: number; ab: number; l: Fenster[] }>(), { pos, uv, col, aux } = flach;
  for (let i = ab0; i < pos.length / 3; i += 4) { if (aux[i * 4 + 3] === 1) continue; /* Brüstung eines fernen Balkons, siehe korb() */
    const a = i * 3, c = a + 6, dx = pos[c] - pos[a], dz = pos[c + 2] - pos[a + 2], w = Math.hypot(dx, dz), h = pos[c + 1] - pos[a + 1]; if (w < .3 || h < .3) continue; const mu = (uv[i * 2] + uv[i * 2 + 4]) / 2, mv = (uv[i * 2 + 1] + uv[i * 2 + 5]) / 2; if (!F.some(f => mu > f[0] && mu < f[2] && mv > Math.min(f[1], f[3]) && mv < Math.max(f[1], f[3]))) continue;
    // Die Wand: Richtung und Abstand vom Ursprung, auf einen halben Meter genau, denn manche Fenster sitzen etwas weiter vorn
    const ux = dx / w, uz = dz / w, ab = pos[a] * uz - pos[a + 2] * ux, k = Math.round(Math.atan2(uz, ux) * 40) + ':' + Math.round(ab * 2); let q = waende.get(k); if (!q) waende.set(k, q = { ux, uz, ab, l: [] }); if (Math.abs(ab) > Math.abs(q.ab)) q.ab = ab;
    q.l.push({ u: pos[a] * ux + pos[a + 2] * uz + w / 2, y: pos[a + 1], w, h, uv: [uv[i * 2], uv[i * 2 + 1], uv[i * 2 + 4], uv[i * 2 + 5]], akz: [col[a], col[a + 1], col[a + 2]], wand: [aux[i * 4], aux[i * 4 + 1], aux[i * 4 + 2]] }); }
  const aus: Raster[] = [];
  for (const { ux, uz, ab, l } of waende.values()) {
    // Reihen: was auf einer Höhe liegt. In einer Reihe gilt für alle das häufigste Bild und der mittlere Abstand; nur an großen Lücken wird geteilt
    l.sort((a, b) => a.y + a.h / 2 - b.y - b.h / 2 || a.u - b.u); type Reihe = { u: number; s: number; n: number; y: number; w: number; h: number; f: Fenster }; const reihen: Reihe[] = [];
    for (let i = 0; i < l.length;) { let j = i; const m = l[i].y + l[i].h / 2, r: Fenster[] = []; while (j < l.length && l[j].y + l[j].h / 2 < m + .8) r.push(l[j++]); i = j; r.sort((a, b) => a.u - b.u); const luecken = r.slice(1).map((q, k) => q.u - r[k].u).sort((a, b) => a - b), mitte = luecken[luecken.length >> 1] ?? 0;
      for (let a = 0; a < r.length;) { let b = a + 1; while (b < r.length && r[b].u - r[b - 1].u < mitte * 1.8 + .5) b++; const g = r.slice(a, b), n = g.length, w = g.reduce((s, q) => s + q.w, 0) / n, s = n > 1 ? (g[n - 1].u - g[0].u) / (n - 1) : w; if (s < w * .55) { /* übereinander gesetzte Bilder: das größte zählt */ const q = g.reduce((x, y) => y.w * y.h > x.w * x.h ? y : x); reihen.push({ u: q.u, s: q.w, n: 1, y: q.y, w: q.w, h: q.h, f: q }); } else { const f = haeufig(g, q => q.uv.join()); reihen.push({ u: g[0].u, s: Math.max(s, w), n, y: f.y, w, h: f.h, f }); } a = b; } }
    const breit = (r: Reihe) => (r.n - 1) * r.s + r.w, mitte = (r: Reihe) => r.u + (r.n - 1) * r.s / 2; if (grob) reihen.sort((a, b) => b.n * b.w * b.h - a.n * a.w * a.h);
    // Gleich gebaute Reihen übereinander werden ein Raster
    const fertig = new Set<Reihe>(); for (const r of reihen) { if (fertig.has(r)) continue; fertig.add(r); const stapel = [r]; let sy = 0;
      if (grob) { if (r !== reihen[0] && r.n * r.w * r.h < 3) continue; const B = breit(r); for (const q of reihen) if (!fertig.has(q) && Math.abs(mitte(q) - mitte(r)) < B * .15 + .3 && breit(q) > B * .6 && breit(q) < B * 1.25 + .3 && stapel.every(o => Math.abs(o.y - q.y) > r.h * .9)) stapel.push(q); stapel.sort((a, b) => a.y - b.y);
        // Nur der gleichmäßige Teil des Stapels um die größte Reihe
        let a = stapel.indexOf(r), b = a; const d = (i: number) => stapel[i + 1].y - stapel[i].y, erst = Math.min(a > 0 ? d(a - 1) : 9, b < stapel.length - 1 ? d(b) : 9); while (a > 0 && Math.abs(d(a - 1) - erst) < 1.1) a--; while (b < stapel.length - 1 && Math.abs(d(b) - erst) < 1.1) b++; stapel.splice(b + 1); stapel.splice(0, a); for (const q of stapel) fertig.add(q);
        /* gleich viel Fensterfläche wie vorher */ const h = stapel.reduce((s, q) => s + q.h, 0) / stapel.length, F = stapel.reduce((s, q) => s + q.n * q.w * q.h, 0); r.w = Math.min(r.s, F / (r.n * stapel.length * h)); r.h = h; }
      else for (const q of reihen) { if (fertig.has(q) || q.n !== r.n || Math.abs(q.u - r.u) > .35 || Math.abs(q.s - r.s) > .25 || Math.abs(q.w - r.w) > .35 || Math.abs(q.h - r.h) > .5) continue; const d = q.y - stapel[stapel.length - 1].y; if (d < r.h * .9 || sy && Math.abs(d - sy) > .35) continue; if (!sy) { if (d > 6) continue; sy = d; } stapel.push(q); fertig.add(q); }
      const ny = stapel.length, f = haeufig(stapel, q => q.f.uv.join()).f, y0 = stapel[0].y, dy = ny > 1 ? (stapel[ny - 1].y - y0) / (ny - 1) : r.h, weit = Math.max(1, Math.floor(30 / r.s)), hoch = Math.max(1, Math.floor(30 / dy));
      for (let a = 0; a < r.n; a += weit) for (let b = 0; b < ny; b += hoch) { const nx = Math.min(weit, r.n - a), nh = Math.min(hoch, ny - b), u = r.u - r.w / 2 + a * r.s; aus.push({ x: u * ux + ab * uz, z: u * uz - ab * ux, y: y0 + b * dy, dx: ux * r.s * nx, dz: uz * r.s * nx, h: dy * nh, uv: f.uv, nx, ny: nh, fx: Math.min(1, r.w / r.s), fy: Math.min(1, r.h / dy), akz: f.akz, wand: f.wand }); } }
  }
  return aus;
}

/** Fläche eines Dreiecks */
const flaeche = (n: Netz, a: number, b: number, c: number) => { const P = (v: number, k: number) => n.pos[v * 3 + k], u = [0, 1, 2].map(k => P(b, k) - P(a, k)), v = [0, 1, 2].map(k => P(c, k) - P(a, k)); return Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2; };

/** Wo die Netze eines Bauwerks gerade enden: was danach dazukommt, gehört zum nächsten Haus */
export type Stand = { wand: number[]; dach: number[]; zutat: number[]; bild: number };
export const standVon = (o: Bauwerk): Stand => ({ wand: [o.wandFern, ...o.waende.map(w => w.fern)].map(n => n.idx.length), dach: o.daecher.map(d => d.immer.idx.length), zutat: o.daecher.map(d => d.fern.idx.length), bild: o.flach.pos.length / 3 });
/** Stück einer Wand: von u0 bis u1 entlang der Wand, von y0 bis y1 hoch. t: Dreieck statt Rechteck, als u, y, u, y, u, y. uv und rand (Abstand vom Dachrand) gelten oben links; f: Fläche, aus der Farbe und Bild stammen */
type Stueck = { u0: number; u1: number; y0: number; y1: number; t?: number[]; i: number[]; m: number; col: number[]; u: number; v: number; rand: number; f: number };
type Ebene = { dx: number; dz: number; ab: number; l: Stueck[] };
let SICHT: Float32Array | null = null;
/** Die Strecke, von der aus die Häuser gesehen werden (Weltkoordinaten): Was von keiner Stelle aus zu sehen ist, lässt ganzKurz weg. Ohne Aufruf bleibt alles. Der Faden ruft das einmal je Strecke */
export function setzeSicht(p: { n: number; step: number; x: ArrayLike<number>; y: ArrayLike<number>; z: ArrayLike<number> } | null) { if (!p) { SICHT = null; return; } const s = Math.max(1, Math.round(60 / p.step)), l: number[] = []; for (let i = 0; i < p.n - 1; i += s) l.push(p.x[i], p.y[i], p.z[i]); l.push(p.x[p.n - 1], p.y[p.n - 1], p.z[p.n - 1]); SICHT = Float32Array.from(l); }
/** Sieht man von der Strecke auf die Vorderseite einer Ebene mit der Normalen n durch den Punkt q? Die Kamera entfernt sich bis 140 m vom Weg und steigt bis 230 m darüber (Drohne, ganz herausgezoomt). Stellen unter 120 m zählen nicht, von dort zeigt sich die volle Fassung, solche über 6 km auch nicht */
const blicke = (H: Haus): ((nx: number, ny: number, nz: number, x: number, y: number, z: number) => boolean) => { const S = SICHT; if (!S) return () => true; const l: number[] = [], hx = H.ring[0], hz = H.ring[1]; for (let i = 0; i < S.length; i += 3) { const d = Math.hypot(S[i] - hx, S[i + 2] - hz); if (d > 60 && d < 6000) l.push(S[i], S[i + 1], S[i + 2]); }
  return (nx, ny, nz, x, y, z) => { if (!l.length) return true; const w = Math.hypot(nx, nz) * 140 + Math.max(0, ny) * 230; for (let i = 0; i < l.length; i += 3) if ((l[i] - x) * nx + (l[i + 1] - y) * ny + (l[i + 2] - z) * nz > -w) return true; return false; }; };
/** Gröbste Fassung für Häuser, die der Betrachter nur aus der Weite sieht: je Hauswand ein Rechteck statt eines je Geschoss, Wandart und Sockelstück, keine Wand, die ein Nachbar ganz verdeckt, nur die Dachflächen und keine Zutaten.
 *  Nimmt aus `von` alles ab dem Stand `ab` (ein Haus oder eine Zeile) und legt es in `w` */
export function ganzKurz(p: Plan, H: Haus, von: Bauwerk, ab: Stand, w: Bauwerk) {
  const ebenen: Ebene[] = [], netze = [von.wandFern, ...von.waende.map(q => q.fern)], ziel = [w.wandFern, ...w.waende.map(q => q.fern)];
  netze.forEach((n, m) => { const { pos, idx, norm } = n; for (let t = ab.wand[m]; t < idx.length; t += 3) {
    const a = idx[t], b = idx[t + 1], c = idx[t + 2], nl = Math.hypot(norm[a * 3], norm[a * 3 + 2]); if (Math.abs(norm[a * 3 + 1]) > .3 || nl < .5) { if (flaeche(n, a, b, c) > 2) uebernimm(n, ziel[m], (x, y, z) => x === a && y === b && z === c, t); continue; }
    const nx = norm[a * 3] / nl, nz = norm[a * 3 + 2] / nl, dx = nz, dz = -nx, U = (i: number) => pos[i * 3] * dx + pos[i * 3 + 2] * dz, Y = (i: number) => pos[i * 3 + 1], d = pos[a * 3] * nx + pos[a * 3 + 2] * nz; let e = ebenen.find(q => q.dx * dx + q.dz * dz > .9995 && Math.abs(pos[a * 3] * -q.dz + pos[a * 3 + 2] * q.dx - q.ab) < .14); if (!e) ebenen.push(e = { dx, dz, ab: d, l: [] });
    // Zwei Dreiecke, die ein aufrechtes Rechteck ergeben: so baut viereck() in worldkitbau.ts
    const D = idx[t + 5], eck = idx[t + 3] === a && idx[t + 4] === c && Math.abs(Y(a) - Y(b)) < .02 && Math.abs(Y(c) - Y(D)) < .02 && Math.abs(U(a) - U(D)) < .02 && Math.abs(U(b) - U(c)) < .02, us = eck ? [U(a), U(b)] : [U(a), U(b), U(c)], ys = eck ? [Y(a), Y(c)] : [Y(a), Y(b), Y(c)], u0 = Math.min(...us), u1 = Math.max(...us), y0 = Math.min(...ys), y1 = Math.max(...ys), o = eck ? D : a;
    if (eck) t += 3; if (u1 - u0 < .05 || y1 - y0 < .05) continue; const k = eck && U(a) > U(b) ? c : o; e.l.push({ u0, u1, y0, y1, t: eck ? undefined : [U(a), Y(a), U(b), Y(b), U(c), Y(c)], i: [a, b, c], m, col: [n.col[k * 3], n.col[k * 3 + 1], n.col[k * 3 + 2]], u: n.uv[k * 2], v: n.uv[k * 2 + 1], rand: n.aux[k * 4 + 3], f: (u1 - u0) * (y1 - y0) }); } });
  /** Was größer ist, gibt Farbe und Bild */
  const zusammen = (a: Stueck, b: Stueck): Stueck => { const g = b.f > a.f ? b : a, u0 = Math.min(a.u0, b.u0), y1 = Math.max(a.y1, b.y1); return { ...g, u0, u1: Math.max(a.u1, b.u1), y0: Math.min(a.y0, b.y0), y1, u: g.u + u0 - g.u0, v: g.v + y1 - g.y1, rand: Math.max(0, g.rand - y1 + g.y1), f: a.f + b.f }; };
  for (const e of ebenen) {
    const R = e.l.filter(q => !q.t).sort((a, b) => b.f - a.f); /** Stehen direkt unter a Stücke fast auf ganzer Breite? Dann ist es der Mauerfuß, sonst sind es die Pfeiler eines Laubengangs, und dazwischen bleibt es offen (der Sockelstreifen tiefer unten zählt nicht mit) */ const voll = (a: Stueck) => R.reduce((s, b) => s + (b !== a && Math.abs(b.y1 - a.y0) < .12 && b.u0 > a.u0 - .12 && b.u1 < a.u1 + .12 ? b.u1 - b.u0 : 0), 0) > (a.u1 - a.u0) * .8;
    let neu = true; while (neu) { neu = false; for (let i = 0; i < R.length; i++) for (let k = i + 1; k < R.length; k++) { const a = R[i], b = R[k];
      const drin = b.u0 > a.u0 - .12 && b.u1 < a.u1 + .12, gleich = drin && a.u0 > b.u0 - .12 && a.u1 < b.u1 + .12, unten = Math.abs(b.y1 - a.y0) < .12, oben = Math.abs(b.y0 - a.y1) < .12, fuss = drin && (b.y1 <= a.y0 + .12 && b.y1 > a.y0 - 4 && voll(a) || b.y0 >= a.y0 - .1 && b.y1 <= a.y1 + .1) /* Sockelstück am Hang oder ein Feld in der Wand */, neben = Math.abs(a.y0 - b.y0) < .4 && Math.abs(a.y1 - b.y1) < .1 && a.m === b.m && (Math.abs(a.u1 - b.u0) < .1 || Math.abs(b.u1 - a.u0) < .1) && a.col.every((v, c) => Math.abs(v - b.col[c]) < .02);
      if (gleich && (unten || oben) || fuss || neben) { const u = !gleich && fuss ? { ...a, y0: Math.min(a.y0, b.y0) } : zusammen(a, b); R[i] = u; R.splice(k, 1); k--; neu = true; } } }
    e.l = [...R, ...e.l.filter(q => q.t)]; }
  // Verdeckt ist, was ganz hinter einem Nachbarn liegt: einem Haus derselben Zeile (Wand gegen Wand) oder einem anderen Haus der Karte (H.anbei). Bis zu 30 cm darüber sind auf diese Entfernung unter einem Bildpunkt
  const inDrei = (t: number[], u: number, y: number) => { let s = 0; for (let k = 0; k < 6; k += 2) { const m = (k + 2) % 6, q = (t[m] - t[k]) * (y - t[k + 1]) - (t[m + 1] - t[k + 1]) * (u - t[k]); if (Math.abs(q) > .02) { if (s && Math.sign(q) !== s) return false; s = Math.sign(q); } } return true; };
  const proben = (q: Stueck): number[][] => { if (q.t) { const x = (q.t[0] + q.t[2] + q.t[4]) / 3, y = (q.t[1] + q.t[3] + q.t[5]) / 3; return [[x, y], ...[0, 2, 4].map(k => [q.t![k] + (x - q.t![k]) * .1, q.t![k + 1] + (y - q.t![k + 1]) * .1 - .15])]; } const b = Math.min(.2, (q.u1 - q.u0) * .2), us = [q.u0 + b, (q.u0 + q.u1) / 2, q.u1 - b]; return us.flatMap(u => [[u, q.y1 - .3], [u, (q.y0 + q.y1) / 2]]); };
  const A = H.anbei ?? [], AH = H.anbeiH ?? [], sicht = blicke(H);
  /* Was dahinter liegt, ist vom Weg aus nicht zu sehen (worldschirm.ts) */ if (w.schirm) for (const e of ebenen) for (const q of e.l) if (!q.t && q.u1 - q.u0 > 1 && q.y1 - q.y0 > 2.2 && q.y0 < H.y + 4) w.schirm.push(e.dx * q.u0 - e.dz * e.ab, e.dz * q.u0 + e.dx * e.ab, e.dx * q.u1 - e.dz * e.ab, e.dz * q.u1 + e.dx * e.ab, q.y1);
  for (const e of ebenen) { const nx = -e.dz, nz = e.dx; if (!sicht(nx, 0, nz, nx * e.ab, 0, nz * e.ab)) continue; const gegen = ebenen.filter(q => q.dx * e.dx + q.dz * e.dz < -.998 && Math.abs(q.ab + e.ab) < .4);
    /* Nachbarn aus der Karte: u-Achse ihrer Kante, Wandkrone, Dachsteigung */ const nachbarn: ((u: number) => number)[] = []; for (let k = 0; k < A.length; k += 4) { const l = Math.hypot(A[k + 2] - A[k], A[k + 3] - A[k + 1]) || 1, ex = (A[k + 2] - A[k]) / l, ez = (A[k + 3] - A[k + 1]) / l, s = ex * e.dx + ez * e.dz; if (Math.abs(s) < .985 || Math.abs((A[k] * nx + A[k + 1] * nz) - e.ab) > .5) continue; const u0 = A[k] * e.dx + A[k + 1] * e.dz, [t, st, v0, v1] = AH.slice(k, k + 4); nachbarn.push(u => { const x = (u - u0) * Math.sign(s); return x < v0 - .1 || x > v1 + .1 ? -1e9 : t + Math.min(7, Math.max(0, Math.min(x - v0, v1 - x)) * st); }); }
    for (const q of e.l) { /* Splitter unter einem halben Quadratmeter: auf diese Entfernung zwei Bildpunkte, aber jedes fünfte Dreieck */ if (q.f < (q.t ? 1 : .5)) continue; if ((gegen.length || nachbarn.length) && proben(q).every(([u, y]) => nachbarn.some(f => y < f(u)) || gegen.some(g => g.l.some(o => o.t ? inDrei(o.t, -u, y) : -u > o.u0 - .1 && -u < o.u1 + .1 && y > o.y0 - .1 && y < o.y1 + .1)))) continue; const Z = ziel[q.m];
      if (q.t) { const n = netze[q.m]; uebernimm(n, Z, (a, b, c) => a === q.i[0] && b === q.i[1] && c === q.i[2], n.idx.indexOf(q.i[0]) - n.idx.indexOf(q.i[0]) % 3); continue; }
      const P = (u: number, y: number) => Z.p(e.dx * u + nx * e.ab, y, e.dz * u + nz * e.ab, nx, 0, nz, q.u + u - q.u0, q.v + y - q.y1, q.col, [0, -1, 0, q.rand + q.y1 - y]), i = P(q.u0, q.y0); P(q.u1, q.y0); P(q.u1, q.y1); P(q.u0, q.y1); Z.idx.push(i, i + 1, i + 2, i, i + 2, i + 3); } }
  von.daecher.forEach((d, i) => { const n = d.immer; uebernimm(n, w.daecher[i].immer, (a, b, c) => n.norm[a * 3 + 1] > .04 && flaeche(n, a, b, c) > (n.aux[a * 4] === 0 ? 2 : 4) && sicht(n.norm[a * 3], n.norm[a * 3 + 1], n.norm[a * 3 + 2], n.pos[a * 3], n.pos[a * 3 + 1], n.pos[a * 3 + 2]), ab.dach[i]); uebernimm(d.fern, w.daecher[i].fern, (a, b, c) => flaeche(d.fern, a, b, c) > 2.5, ab.zutat[i]); });
  w.raster.push(...rastern(p, von.flach, ab.bild, true).filter(q => { const l = Math.hypot(q.dx, q.dz) || 1; return sicht(-q.dz / l, 0, q.dx / l, q.x, 0, q.z); }));
}

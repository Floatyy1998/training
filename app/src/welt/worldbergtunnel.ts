// 3D-Welt, Tunnel und Lawinengalerien der Passstraßen: Röhre mit Portalen aus Mauerwerk, Galerie mit Stützen auf der Talseite, darüber wieder Hang. Innen wird es zur Mitte hin dunkel.
// Lage, Länge und Art aus OpenStreetMap (© OpenStreetMap-Mitwirkende, ODbL, abgerufen 29.12.2026). Die offene Seite einer Galerie steht dort nur am Timmelsjoch, sonst ist es die tiefere Seite im Gelände. Die freien Kacheln unterscheiden Tunnel und Galerie nicht, darum diese Tafel.
import type { Frame, Path } from './worldgeo.ts';

/** Breite und Länge mal 1e5 von Anfang und Ende, Länge in Metern, offene Seite in dieser Richtung (0 links, 1 rechts, -1: Tunnel), Name */
const TAFEL: [number, number, number, number, number, -1 | 0 | 1, string][] = [
  [4522126, 630397, 4522200, 630374, 99, 1, 'Arcellaz'],
  [4521166, 630684, 4521614, 630596, 504, -1, 'Grand Tunnel'],
  [4521687, 630580, 4521840, 630575, 179, -1, 'Combe Soudan'],
  [4691392, 1104141, 4691097, 1104134, 341, 0, 'Klammgalerie'],
  [4691097, 1104134, 4690932, 1104189, 192, 0, ''],
  [4690558, 1103985, 4690381, 1103918, 213, 0, 'Hohe Leitenlehnergalerie'],
  [4690932, 1104189, 4690628, 1104006, 366, 0, 'Leckgalerie'],
  [4662162, 830635, 4662471, 830555, 366, -1, ''],
  [4661338, 830777, 4661466, 830717, 152, -1, ''],
  [4668389, 824624, 4668410, 824501, 97, -1, ''],
  [4667516, 825579, 4667694, 825472, 214, -1, ''],
  [4667765, 825422, 4667787, 825394, 32, -1, ''],
  [4666091, 827700, 4666200, 827589, 189, -1, ''],
  [4664287, 830170, 4664340, 830164, 59, -1, ''],
  [4658139, 833308, 4658226, 833290, 98, -1, ''],
  [4650046, 1292561, 4650135, 1292488, 113, -1, ''],
  [4649930, 1292597, 4649991, 1292597, 68, -1, ''],
  [4520288, 630070, 4520302, 630366, 243, -1, ''],
  [4509092, 606544, 4509050, 606539, 49, -1, ''],
  [4648577, 1178240, 4648613, 1178264, 44, -1, ''],
  [4656969, 1052650, 4656790, 1052320, 347, 0, ''],
  [4649827, 1292429, 4649910, 1292579, 147, -1, ''],
  [4659812, 1055522, 4659790, 1055512, 25, -1, ''],
  [4633131, 1048914, 4632740, 1048947, 440, -1, ''],
  [4667551, 825475, 4667519, 825483, 37, -1, ''],
];
/** Ein Bauwerk an der Strecke: von Punkt a bis Punkt b. offen: Seite mit Stützen (0 links, 1 rechts), null beim Tunnel */
export type Rohr = { a: number; b: number; offen: 0 | 1 | null; name: string };

/** Sucht heraus, durch welche Tunnel und Galerien die Strecke läuft: beide Enden dicht am Weg und dazwischen etwa die Länge des Bauwerks. Wo der Radweg außen herum führt, stimmt die Länge nicht */
export function rohre(P: Path, f: Frame): Rohr[] {
  const out: Rohr[] = []; for (const [la1, lo1, la2, lo2, lang, seite, name] of TAFEL) { const nah = (la: number, lo: number) => { const x = (lo / 1e5 - f.lon0) * f.kx, z = -(la / 1e5 - f.lat0) * f.kz, l: number[] = []; if (Math.abs(x) > 4e4 || Math.abs(z) > 4e4) return l; let d0 = Infinity; for (let i = 0; i < P.n; i++) { const d = Math.hypot(P.x[i] - x, P.z[i] - z); if (d < 13) { if (l.length && i - l[l.length - 1] < 8) { if (d < d0) { l[l.length - 1] = i; d0 = d; } } else { l.push(i); d0 = d; } } } return l; };
    const A = nah(la1, lo1); if (!A.length) continue; const B = nah(la2, lo2); let best = 9 + lang * .12, p: [number, number] | null = null; for (const a of A) for (const b of B) { const e = Math.abs(Math.abs(b - a) * P.step - lang); if (e < best) { best = e; p = [a, b]; } } if (!p || p[0] === p[1]) continue;
    const um = p[0] > p[1]; out.push({ a: Math.min(...p), b: Math.max(...p), offen: seite < 0 ? null : (um ? 1 - seite : seite) as 0 | 1, name }); }
  out.sort((p, q) => p.a - q.a); /* Galerien, die aneinander stoßen, sind ein Bauwerk */ for (let k = 0; k + 1 < out.length;) { const p = out[k], q = out[k + 1]; if (p.offen === q.offen && q.a - p.b <= 5) { p.b = Math.max(p.b, q.b); p.name ||= q.name; out.splice(k + 1, 1); } else k++; } return out;
}
/** Vor folgeBoden: Über einem Tunnel zählt nicht der Berg, sondern die Gerade von Portal zu Portal, sonst steigt der Weg schon davor an */
export function rohrBoden(h: Float32Array | Float64Array | number[], n: number, step: number, R: Rohr[]): void { const w = Math.max(1, Math.round(9 / step)); for (const { a, b, offen } of R) { if (offen !== null) continue; const u = Math.max(0, a - w), v = Math.min(n - 1, b + w), y0 = h[u], y1 = h[v]; if (isFinite(y0) && isFinite(y1)) for (let i = u; i <= v; i++) h[i] = y0 + (y1 - y0) * (i - u) / (v - u); } }
/** Im Tunnel kennt niemand die Höhe der Fahrbahn: Die Höhendaten zeigen den Berg darüber, der Weg stieg dort mit bis zu 28 %. Es gilt die Gerade von Portal zu Portal, an den Enden weich angeschlossen */
export function rohrEben(P: Path, R: Rohr[]): void {
  const w = Math.max(1, Math.round(12 / P.step)); for (const { a, b, offen } of R) { if (offen !== null) continue; const u = Math.max(0, a - w), v = Math.min(P.n - 1, b + w), y0 = P.y[u], y1 = P.y[v]; for (let i = u; i <= v; i++) P.y[i] = y0 + (y1 - y0) * (i - u) / (v - u);
    const p = Math.max(0, u - w), q = Math.min(P.n - 1, v + w), alt = P.y.slice(p, q + 1); for (let i = p + 1; i < q; i++) { const r = Math.min(3, i - p, q - i); let s = 0; for (let k = -r; k <= r; k++) s += alt[i - p + k]; P.y[i] = s / (2 * r + 1); } }
}

type V3 = [number, number, number]; type Feld = [number, number, number, number];
type Netz = { vier: (a: V3, b: V3, c: V3, d: V3, f: Feld, t: V3) => void };
export type RohrUmfeld = { P: Path; half: (i: number, seite: number) => number; boden: (x: number, z: number) => number | null; /** Meter bis zur Fahrbahn eines anderen Asts */ platz?: ArrayLike<number>; stufe: number; beton: Feld; asphalt: Feld; stein: (i: number) => Feld; hang: Feld; weiss: Feld };
/** Lichte Höhe am Scheitel. Echt sind am Zoncolan nur 2,5 m, dort stieße die Kamera hinter dem Rad an die Decke */
const SCHEITEL = 5.1, WAND = 3.1, DACH = .75, RAND = 18;

/** Baut den Teil eines Bauwerks zwischen den Punkten von und bis. false: das Gelände daneben ist noch nicht geladen */
export function rohrNetz(N: Netz, R: Rohr, von: number, bis: number, U: RohrUmfeld): boolean {
  const { P, stufe: T } = U, a = Math.max(R.a, von), b = Math.min(R.b, bis); if (a >= b) return true; const rad = (i: number): [number, number] => { const p = Math.max(0, i - 1), q = Math.min(P.n - 1, i + 1), x = P.x[q] - P.x[p], z = P.z[q] - P.z[p], l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
  /** Ort quer zur Straße, rechts positiv, h über der Fahrbahn, v Meter weiter vorn */ const ort = (i: number, q: number, h: number, v = 0): V3 => { const [hx, hz] = rad(i); return [P.x[i] - hz * q + hx * v, P.y[i] + h, P.z[i] + hx * q + hz * v]; };
  /** Fläche, die zu einem Punkt hin zeigt */ const zu = (p: [V3, V3, V3, V3], k: V3, f: Feld, c: V3) => { const [A, B, C, D] = p, ux = C[0] - A[0], uy = C[1] - A[1], uz = C[2] - A[2], vx = D[0] - B[0], vy = D[1] - B[1], vz = D[2] - B[2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, m = (k[0] - (A[0] + C[0]) / 2) * nx + (k[1] - (A[1] + C[1]) / 2) * ny + (k[2] - (A[2] + C[2]) / 2) * nz; if (m >= 0) N.vier(A, B, C, D, f, c); else N.vier(B, A, D, C, f, c); };
  const offen = R.offen, gal = offen !== null, so = offen === 1 ? 1 : -1, W = (i: number, s: number) => U.half(i, s > 0 ? 1 : 0) + .6, decke = gal ? 4.7 : SCHEITEL, dach = decke + DACH;
  /** So weit nach außen reicht der Hang über dem Bauwerk, vor dem anderen Ast einer Kehre ist Schluss */ const weit = (i: number, s: number) => { const p = U.platz?.[i * 2 + (s > 0 ? 1 : 0)] ?? 99, w = W(i, s); return Math.max(w + .4, Math.min(RAND, U.half(i, s > 0 ? 1 : 0) + p - .4)); };
  let fehlt = false; const grund = (i: number, q: number) => { const [x, , z] = ort(i, q, 0), y = U.boden(x, z); if (y === null) { fehlt = true; return 0; } return y - P.y[i]; };
  /** Oberkante des Hangs über dem Bauwerk, über der Fahrbahn */ const oben = (i: number, q: number): number => { const l = weit(i, -1), r = weit(i, 1), gl = grund(i, -l), gr = grund(i, r), mitte = (x: number) => { const t = Math.max(0, Math.min(1, (x + l) / (l + r))), h = gl + (gr - gl) * t; /* Ein Dach aus Erde, kein Turm: über tiefen Tunneln schließt der Hang nur so weit an, wie er neben dem Portal ansteht */ return Math.max(dach + .1, Math.min(h, dach + 9)); }, s = q < 0 ? -1 : 1, w = W(i, s) + .4, e = s < 0 ? l : r, m = Math.abs(q); if (gal && s === so) return m <= w + .1 ? dach : dach - .1; if (m <= w || e <= w + .3) return gal ? dach + .25 : mitte(q); const t = Math.min(1, (m - w) / (e - w)), rand = s < 0 ? gl : gr, hw = gal ? dach + .25 : mitte(s * w); return Math.max(hw + (rand - hw) * t, m >= e - .1 ? rand - .15 : grund(i, q) + .15); };
  /** Wie hell es an Punkt i ist: am Portal Tageslicht, nach 25 m nur noch Lampen */ const licht = (i: number) => { const t = Math.min(i - R.a, R.b - i) * P.step; if (gal) return .62 + .3 * Math.exp(-t / 14); const lampe = Math.abs((i - R.a) % 8 - 4) * P.step; return (T ? .27 : .15) + .7 * Math.exp(-t / 9) + (t > 10 ? (T ? .3 : .16) * Math.exp(-((12 - lampe) ** 2) / 22) : 0); };
  /** Im Schatten kommt nur blaues Himmelslicht an, im Tunnel leuchten aber warme Lampen: dorthin verschoben */ const ton = (c: V3, k: number): V3 => { const w = T && !gal ? Math.max(0, .9 - k) * .5 : 0; return [c[0] * k * (1 + w), c[1] * k, c[2] * k * (1 - w)]; }, BETON: V3 = [.74, .73, .7], STEIN: V3 = [.98, .97, .94];
  /** Querschnitt der Röhre von links unten nach rechts unten: quer, hoch */ const form = (i: number): [number, number][] => { const l = W(i, -1), r = W(i, 1); return [[-l, .2], [-l, WAND], [-l * .8, 4.25], [-l * .4, 4.95], [0, SCHEITEL], [r * .4, 4.95], [r * .8, 4.25], [r, WAND], [r, .2]]; };
  const teil = (f: Feld, i: number, n: number): Feld => { const w = (f[2] - f[0]) / n, k = ((i % n) + n) % n; return [f[0] + w * k, f[1], f[0] + w * (k + 1), f[3]]; };
  for (let i = a; i < b; i++) { const j = i + 1, m0 = ort(i, 0, 2.2), k0 = licht(i), k1 = licht(j), k = (k0 + k1) / 2, bf = teil(U.beton, i, 4);
    // Fahrbahn, Mittellinie und Bankette
    const hl = U.half(i, 0), hr = U.half(i, 1), jl = U.half(j, 0), jr = U.half(j, 1); /* Die Karte lässt die Straße im Tunnel weg: Das Band der Strecke darunter hätte dort den Belag des nächsten Feldwegs */ { const af = teil(U.asphalt, i, 2); zu([ort(i, -hl, .078), ort(j, -jl, .078), ort(j, jr, .078), ort(i, hr, .078)], m0, af, ton([1, 1, 1], .35 + k * .65)); const rand = hl + hr > 5; if (rand) for (const s of [-1, 1]) { const a0 = s * ((s < 0 ? hl : hr) - .14), b0 = s * ((s < 0 ? hl : hr) - .26), a1 = s * ((s < 0 ? jl : jr) - .14), b1 = s * ((s < 0 ? jl : jr) - .26); zu([ort(i, a0, .086), ort(j, a1, .086), ort(j, b1, .086), ort(i, b0, .086)], m0, U.weiss, ton([.8, .8, .77], .25 + k * .75)); } if (rand && i % 4 < 2) zu([ort(i, -.06, .086), ort(j, -.06, .086), ort(j, .06, .086), ort(i, .06, .086)], m0, U.weiss, ton([.8, .8, .77], .25 + k * .75)); }
    for (const s of [-1, 1]) { const h0 = s < 0 ? hl : hr, h1 = s < 0 ? jl : jr; zu([ort(i, s * h0, 0), ort(j, s * h1, 0), ort(j, s * h1, .2), ort(i, s * h0, .2)], m0, bf, ton(BETON, k * .7)); zu([ort(i, s * h0, .2), ort(j, s * h1, .2), ort(j, s * W(j, s), .2), ort(i, s * W(i, s), .2)], m0, bf, ton(BETON, k * .85)); }
    if (!gal) { const p = form(i), q = form(j); for (let e = 0; e + 1 < p.length; e++) { if (T === 0 && (e === 3 || e === 4)) { if (e === 3) zu([ort(i, ...p[3]), ort(j, ...q[3]), ort(j, ...q[5]), ort(i, ...p[5])], m0, bf, ton(BETON, k * .8)); continue; } zu([ort(i, ...p[e]), ort(j, ...q[e]), ort(j, ...q[e + 1]), ort(i, ...p[e + 1])], m0, bf, ton(BETON, k * (e === 0 || e === 7 ? 1 : .85))); }
      /* Leuchte unter dem Scheitel, alle 24 m */ if ((i - R.a) % 8 === 0 && i > R.a + 2 && i < R.b - 2) zu([ort(i, -.16, SCHEITEL - .16), ort(i, -.16, SCHEITEL - .16, 1.5), ort(i, .16, SCHEITEL - .16, 1.5), ort(i, .16, SCHEITEL - .16)], m0, U.weiss, T ? [22, 20, 16] : [5, 4.7, 4]); }
    else { const sb = -so, wb = W(i, sb), vb = W(j, sb), wo = W(i, so), vo = W(j, so), aussen = ort(i, so * (wo + 9), 2); zu([ort(i, sb * wb, .2), ort(j, sb * vb, .2), ort(j, sb * vb, decke), ort(i, sb * wb, decke)], m0, U.stein(i), ton(STEIN, k * .8)); zu([ort(i, sb * wb, decke), ort(j, sb * vb, decke), ort(j, so * (vo + .4), decke), ort(i, so * (wo + .4), decke)], m0, bf, ton(BETON, k * .75));
      zu([ort(i, so * (wo + .4), decke), ort(j, so * (vo + .4), decke), ort(j, so * (vo + .4), dach), ort(i, so * (wo + .4), dach)], aussen, bf, BETON); /* Brüstung */ const fuss = (n: number, w: number) => Math.min(-.3, Math.max(-6, grund(n, so * (w + .5)))) - .5, f0 = fuss(i, wo), f1 = fuss(j, vo); zu([ort(i, so * wo, 0), ort(j, so * vo, 0), ort(j, so * vo, .95), ort(i, so * wo, .95)], m0, bf, ton(BETON, .8)); zu([ort(i, so * wo, .95), ort(j, so * vo, .95), ort(j, so * (vo + .35), .95), ort(i, so * (wo + .35), .95)], ort(i, so * wo, 5), bf, BETON); zu([ort(i, so * (wo + .35), f0), ort(j, so * (vo + .35), f1), ort(j, so * (vo + .35), .95), ort(i, so * (wo + .35), .95)], aussen, U.stein(i), STEIN);
      /* Stützen alle 6 m */ if ((i - R.a) % 2 === 0) { const q0 = so * (wo - .05), q1 = so * (wo + .4), v = .28, kern = ort(i, (q0 + q1) / 2, 2.8), s4 = (x0: number, v0: number, x1: number, v1: number) => { const p = [ort(i, x0, .95, v0), ort(i, x1, .95, v1), ort(i, x1, decke, v1), ort(i, x0, decke, v0)] as [V3, V3, V3, V3], mx = (p[0][0] + p[1][0]) / 2, mz = (p[0][2] + p[1][2]) / 2; zu(p, [mx * 2 - kern[0], kern[1], mz * 2 - kern[2]], teil(U.beton, i, 8), ton(BETON, .92)); }; s4(q0, -v, q0, v); s4(q0, -v, q1, -v); s4(q0, v, q1, v); s4(q1, -v, q1, v); } } }
  // Hang über dem Bauwerk, alle 6 m ein Querschnitt
  const schnitte: number[] = []; for (let i = a; i < b; i += 2) schnitte.push(i); schnitte.push(b); const quer = (i: number) => { const l = -weit(i, -1), r = weit(i, 1), wl = -(W(i, -1) + .4), wr = W(i, 1) + .4, q = [l, (l + wl) / 2, wl, 0, wr, (wr + r) / 2, r]; return gal ? so > 0 ? [l, (l + wl) / 2, wl, wr] : [wl, wr, (wr + r) / 2, r] : q; };
  for (let s = 0; s + 1 < schnitte.length; s++) { const i = schnitte[s], j = schnitte[s + 1], p = quer(i), q = quer(j), himmel = ort(i, 0, 400); for (let e = 0; e + 1 < p.length; e++) { if (p[e + 1] - p[e] < .05 && q[e + 1] - q[e] < .05) continue; const c = .82 + .3 * (Math.sin(i * 12.9898 + e * 78.233) * .5 + .5); zu([ort(i, p[e], oben(i, p[e])), ort(j, q[e], oben(j, q[e])), ort(j, q[e + 1], oben(j, q[e + 1])), ort(i, p[e + 1], oben(i, p[e + 1]))], himmel, teil(U.hang, i * 3 + e, 2), [c, c, c]); } }
  // Portale
  for (const [i, v] of [[R.a, -1], [R.b, 1]] as const) { if (i < von || i > bis || i === von && i === R.b || i === bis && i === R.a) continue; const blick = ort(i, 0, 3, v * 60), st = U.stein(i), F = (p: [V3, V3, V3, V3], c: V3 = STEIN, f: Feld = st) => zu(p, blick, f, c), vorn = v * .35, l = -weit(i, -1), r = weit(i, 1), wl = -W(i, -1), wr = W(i, 1), krone = (q: number) => Math.max(oben(i, q) + .5, Math.abs(q) < Math.max(-wl, wr) + 1.4 ? dach + .55 : -9), fuss = (q: number) => Math.min(0, Math.max(-7, grund(i, q))) - .6;
    const streifen = (q0: number, q1: number, n: number) => { for (let e = 0; e < n; e++) { const x0 = q0 + (q1 - q0) * e / n, x1 = q0 + (q1 - q0) * (e + 1) / n, h0 = krone(x0), h1 = krone(x1); if (Math.abs(x1 - x0) < .05) continue; F([ort(i, x0, fuss(x0), vorn), ort(i, x1, fuss(x1), vorn), ort(i, x1, h1, vorn), ort(i, x0, h0, vorn)], STEIN, U.stein(i + e * 7 + (q0 < 0 ? 0 : 31))); zu([ort(i, x0, h0, vorn), ort(i, x1, h1, vorn), ort(i, x1, h1, -v * .4), ort(i, x0, h0, -v * .4)], ort(i, x0, 200), st, ton(STEIN, 1.12)); } };
    if (!gal || so > 0) streifen(l, wl, 3); if (!gal || so < 0) streifen(wr, r, 3); const p: [number, number][] = gal ? [[wl, decke], [0, decke], [wr, decke]] : form(i).slice(1, -1); for (let e = 0; e + 1 < p.length; e++) { const [x0, h0] = p[e], [x1, h1] = p[e + 1], k0 = gal ? dach + .3 : krone(x0), k1 = gal ? dach + .3 : krone(x1); F([ort(i, x0, h0, vorn), ort(i, x1, h1, vorn), ort(i, x1, k1, vorn), ort(i, x0, k0, vorn)], gal ? BETON : STEIN, gal ? U.beton : U.stein(i + 13 + e)); zu([ort(i, x0, k0, vorn), ort(i, x1, k1, vorn), ort(i, x1, k1, -v * .4), ort(i, x0, k0, -v * .4)], ort(i, x0, 200), st, ton(STEIN, 1.12)); /* Laibung */ zu([ort(i, x0, h0, vorn), ort(i, x1, h1, vorn), ort(i, x1, h1), ort(i, x0, h0)], ort(i, 0, 2), st, ton(STEIN, .8));
      /* Kranz aus helleren Steinen */ if (!gal && T > 0) { const g = (x: number, h: number): [number, number] => [x * 1.13, h + (h > WAND + .1 ? .5 : 0)]; F([ort(i, x0, h0, vorn + v * .08), ort(i, x1, h1, vorn + v * .08), ort(i, ...g(x1, h1), vorn + v * .08), ort(i, ...g(x0, h0), vorn + v * .08)], [1.25, 1.24, 1.2], U.stein(i + 50 + e)); } }
    for (const x of gal ? [so > 0 ? wl : wr] : [wl, wr]) zu([ort(i, x, -.2, vorn), ort(i, x, -.2), ort(i, x, gal ? decke : WAND), ort(i, x, gal ? decke : WAND, vorn)], ort(i, 0, 2), st, ton(STEIN, .8)); }
  return !fehlt;
}

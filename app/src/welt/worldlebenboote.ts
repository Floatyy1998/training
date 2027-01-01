// Wo Boote festgemacht sind: der wirklichen Uferlinie entlang, längs zur Mauer, auf dem Wasserspiegel. Dazu die Pfähle daneben.
// Läuft im Worker, einmal je naher Kachel, und braucht weder three.js noch Browser. Jede Stelle wird am ganzen Umriss geprüft: Ufer, Brücken, Häuser, andere Boote, freie Durchfahrt.
import { hindernisse, type Linie } from './worldleben.ts';

/** Die ersten vier und die Pfähle sind Möbel (strassenmoebel.ts), die übrigen zeichnet worldlife.ts, weil sie auch fahren */
export const BOOTE = ['boot_offen', 'boot_plane', 'boot_ruder', 'hausboot', 'pfahl', 'bricola', 'palina', 'gondel', 'segelboot', 'flachboot', 'ruderboot', 'motorboot'] as const;
export type Boot = typeof BOOTE[number];
/** Länge und Breite in Metern */
export const BOOTMASS: Record<Boot, [number, number]> = { boot_offen: [5.9, 2], boot_plane: [5.7, 1.98], boot_ruder: [5.3, 1.38], hausboot: [15.8, 4.3], pfahl: [.22, .22], bricola: [.9, .9], palina: [.16, .16], gondel: [10.9, 1.46], segelboot: [7.7, 2.56], flachboot: [8.7, 1.74], ruderboot: [4.3, 1.5], motorboot: [5.9, 2.1] };
/** Zahlen je Boot: Art, x, y (Wasserspiegel), z, Drehung (Bug zeigt nach sin, cos), Zufall 0 bis 1 */
export const LIEGT = 6;
const PFAHL = 4, IST_BOOT = (t: number) => t < PFAHL || t > 6;

/** ein, beid: Meter Ufer je Boot, wenn nur eine Seite Platz hat und wenn auf beiden welche liegen. frei: so breit bleibt die Durchfahrt. haus: Anteil Hausboote ab 16 m Breite. pfahl: Anteil der Liegeplätze mit Pfahl. natur: Meter je Boot am unbefestigten Ufer */
export type Hafenplan = { ein: number; beid: number; frei: number; arten: [Boot, number][]; haus?: number; pfahl?: number; natur?: number };
export function hafenplan(stil: number, lat: number, lon: number): Hafenplan {
  const in_ = (a0: number, a1: number, o0: number, o1: number) => lat >= a0 && lat < a1 && lon >= o0 && lon < o1;
  if (stil === 2) return { ein: 5.6, beid: 8, frei: 1.7, /* auch abseits der Gondelstände liegt hier und da eine einzelne an ihren Pfählen */ arten: [['boot_offen', 4], ['boot_plane', 4], ['boot_ruder', 3], ['gondel', 1.3]], pfahl: .5 };
  if (in_(51.3, 53.6, 3.3, 7.2)) return { ein: 11, beid: 19, frei: 3.5, arten: [['boot_offen', 5], ['boot_plane', 3], ['boot_ruder', 1]], haus: .1, natur: 90 };
  if (in_(53.4, 53.7, 9.7, 10.3)) return { ein: 80, beid: 160, frei: 6, arten: [['boot_offen', 2], ['boot_plane', 1]], pfahl: .3, natur: 200 };
  if (in_(55.55, 55.8, 12.3, 12.8)) return { ein: 14, beid: 24, frei: 4, arten: [['boot_offen', 4], ['boot_plane', 2], ['segelboot', 3], ['boot_ruder', 1]], haus: .1, natur: 90 };
  if ([7, 12, 14].includes(stil)) return { ein: 60, beid: 110, frei: 4, arten: [['flachboot', 3], ['ruderboot', 2]], natur: 220 };
  if ([9, 17, 18, 19].includes(stil)) return { ein: 40, beid: 70, frei: 4, arten: [['ruderboot', 3], ['boot_ruder', 2]], natur: 140 };
  if (stil === 1 || stil === 3) return { ein: 28, beid: 50, frei: 4, arten: [['boot_offen', 3], ['boot_ruder', 2], ['boot_plane', 1]], natur: 200 };
  return { ein: 60, beid: 110, frei: 5, arten: [['boot_ruder', 2], ['boot_offen', 2], ['boot_plane', 1]], natur: 200 };
}
/** Hier warten in Venedig Gondeln: Rialto, Molo am Markusplatz, Bacino Orseolo, Santa Maria del Giglio, Bahnhof, San Tomà */
export const GONDELN: [number, number][] = [[45.4379, 12.3357], [45.4329, 12.3392], [45.4346, 12.3366], [45.4319, 12.3331], [45.4408, 12.3228], [45.4347, 12.3292]];

/** Kern: Zierbecken, auf denen nie ein Boot liegt: Mitte (Breite, Länge) und halbe Ausdehnung in Metern nach Norden und Osten. Reflecting Pool in Washington */
export const OHNE_BOOTE: [number, number, number, number][] = [[38.8893, -77.0447, 45, 345]];

export type Liegevorgabe = {
  stil: number; lat: number; lon: number; /** Kachel: x0, z0, x1, z1 */ rand: [number, number, number, number]; /** Wasserflächen: je Fläche ihre Ringe, erster außen, x, z hintereinander */ ufer: number[][][];
  linien: Linie[]; haeuser: ArrayLike<number>[]; strecke(x: number, z: number, r: number): number | null; stadt(x: number, z: number): number; nass(x: number, z: number): boolean; spiegel?(x: number, z: number): number;
  /** Ort auf der Erde in Metern der Welt */ ort?(lat: number, lon: number): [number, number];
};
const zuf = (x: number, z: number, n = 0) => { let h = Math.imul(Math.round(x * 8) + 7919 * n, 374761393) ^ Math.imul(Math.round(z * 8) - 104729 * n, 668265263); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };

/** Liegt eine Stelle im Wasser? Gerechnet am genauen Umriss, nicht am groben Bild */
export function wasserfeld(ufer: number[][][]): (x: number, z: number) => boolean {
  const H = 5, zeilen = new Map<number, number[]>(), K: number[] = []; ufer.forEach((f, nr) => { for (const r of f) { const n = r.length >> 1; for (let i = 0, j = n - 1; i < n; j = i++) { const az = r[j * 2 + 1], bz = r[i * 2 + 1]; if (az === bz) continue; const o = K.length; K.push(r[j * 2], az, r[i * 2], bz, nr); for (let q = Math.floor(Math.min(az, bz) / H); q <= Math.floor(Math.max(az, bz) / H); q++) { const l = zeilen.get(q); if (l) l.push(o); else zeilen.set(q, [o]); } } } });
  return (x, z) => { const l = zeilen.get(Math.floor(z / H)); if (!l) return false; let nr = -1, c = false; for (const o of l) { if (K[o + 4] !== nr) { if (c) return true; nr = K[o + 4]; } const az = K[o + 1], bz = K[o + 3]; if (az > z !== bz > z && x < (K[o + 2] - K[o]) * (z - az) / (bz - az) + K[o]) c = !c; } return c; };
}

/** Umriss eines Boots als Prüfpunkte, höchstens 40 cm auseinander. luft: ringsum so viel größer, lang: vorn und hinten zusätzlich */
export function bootsumriss(t: number, x: number, z: number, yaw: number, luft = 0, lang = 0): [number, number][] {
  const [l, b] = BOOTMASS[BOOTE[t]], a = b / 2 + luft, v = l / 2 + luft + lang, s = Math.sin(yaw), c = Math.cos(yaw), n = Math.ceil(v * 2 / .4), out: [number, number][] = [], dazu = (u: number, w: number) => out.push([x + u * c + w * s, z - u * s + w * c]);
  for (let i = 0; i <= n; i++) { const w = -v + 2 * v * i / n; dazu(-a, w); dazu(a, w); dazu(0, w); if (b > 2.4) { dazu(-a / 2, w); dazu(a / 2, w); } } return out;
}
/** Raster über die Liegeplätze: Ist hier im Abstand luft kein Boot? */
export function bootsfeld(B: Float32Array): (x: number, z: number, luft?: number) => boolean {
  const Z = 12, m = new Map<number, number[]>(), k = (a: number, b: number) => (a + 40000) * 80001 + b + 40000; for (let i = 0; i < B.length; i += LIEGT) { const r = Math.hypot(...BOOTMASS[BOOTE[B[i]]]) / 2 + 1.5; for (let a = Math.floor((B[i + 1] - r) / Z); a <= Math.floor((B[i + 1] + r) / Z); a++) for (let b = Math.floor((B[i + 3] - r) / Z); b <= Math.floor((B[i + 3] + r) / Z); b++) { const q = k(a, b), l = m.get(q); if (l) l.push(i); else m.set(q, [i]); } }
  return (x, z, luft = 0) => { for (const i of m.get(k(Math.floor(x / Z), Math.floor(z / Z))) ?? []) { const [l, b] = BOOTMASS[BOOTE[B[i]]], dx = x - B[i + 1], dz = z - B[i + 3], s = Math.sin(B[i + 4]), c = Math.cos(B[i + 4]); if (Math.abs(dx * c - dz * s) < b / 2 + luft && Math.abs(dx * s + dz * c) < l / 2 + luft) return false; } return true; };
}

/** Bis hierhin von der Strecke liegen Boote. Weiter weg sieht man sie nur über offenes Wasser */
const WEIT = 170;
export function liegeplaetze(I: Liegevorgabe): Float32Array {
  const P = hafenplan(I.stil, I.lat, I.lon), [x0, z0, x1, z1] = I.rand, aus: number[] = []; if (!I.ufer.length) return new Float32Array(0);
  /* Kern: */ const leer = OHNE_BOOTE.filter(q => I.ort && Math.abs(q[0] - I.lat) < .1 && Math.abs(q[1] - I.lon) < .1).map(q => [...I.ort!(q[0], q[1]), q[2], q[3]]);
  const nass = wasserfeld(I.ufer), haus = hindernisse(I.haeuser);
  // Uferkanten im Raster, nur echte: auf der einen Seite Wasser, auf der anderen Land. Wo zwei Wasserflächen aneinander stoßen, ist kein Ufer
  const kanten: number[][] = []; for (const f of I.ufer) for (const r of f) { const n = r.length >> 1; for (let i = 0; i < n; i++) { const j = (i + 1) % n, ax = r[i * 2], az = r[i * 2 + 1], bx = r[j * 2], bz = r[j * 2 + 1], l = Math.hypot(bx - ax, bz - az); if (l < .05 || Math.max(ax, bx) < x0 - 30 || Math.min(ax, bx) > x1 + 30 || Math.max(az, bz) < z0 - 30 || Math.min(az, bz) > z1 + 30) continue; const mx = (ax + bx) / 2, mz = (az + bz) / 2, nx = -(bz - az) / l * .15, nz = (bx - ax) / l * .15 /* auch ein dünner Steg ist ein Ufer */; if (nass(mx + nx, mz + nz) && nass(mx - nx, mz - nz)) continue; kanten.push([ax, az, bx, bz]); } }
  const abstand = hindernisse(kanten.map(k => [k[0], k[1], k[2], k[3], k[0], k[1]]));
  // Brücken und Stege, auch die der Strecke selbst: darunter liegt nichts
  const bruecken: number[][] = []; for (const L of I.linien) if (L.w.bridge) for (let i = 1; i < L.v.length; i++) { const a = L.v[i - 1], b = L.v[i]; bruecken.push([a.x, a.z, b.x, b.z, Math.max(a.h + Math.max(a.l, a.r), b.h + Math.max(b.l, b.r), 1.2)]); }
  const unterBruecke = (nah: number[][], x: number, z: number, luft: number) => nah.some(([ax, az, bx, bz, h]) => { if (x < Math.min(ax, bx) - h - luft || x > Math.max(ax, bx) + h + luft || z < Math.min(az, bz) - h - luft || z > Math.max(az, bz) + h + luft) return false; const ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); return Math.hypot(ax + ex * t - x, az + ez * t - z) < h + luft; });
  /** Sieht man die Stelle von der Strecke aus? */
  const zuSehen = (x: number, z: number, d: number) => { if (d < 35) return true; /* Kanäle sieht man meist längs, von einer Brücke aus */ const w = (a: number, b: number) => I.strecke(x + a, z + b, WEIT + 5) ?? WEIT + 5, gx = w(1, 0) - w(-1, 0), gz = w(0, 1) - w(0, -1), l = Math.hypot(gx, gz); if (l < .4) return d < 40; for (const dreh of [0, -.12, .12]) { const cx = (gx * Math.cos(dreh) - gz * Math.sin(dreh)) / l, cz = (gx * Math.sin(dreh) + gz * Math.cos(dreh)) / l; let frei = true; for (let t = 2; t < d - 2 && frei; t += 2) frei = haus(x - cx * t, z - cz * t, 0); if (frei) return true; } return false; };
  const setz = new Map<number, number[]>(), Z = 18, key = (a: number, b: number) => (a + 40000) * 80001 + b + 40000;
  /** Ist der Umriss frei? luft: Abstand zu anderen Booten längs */
  const platz = (t: number, x: number, z: number, yaw: number) => {
    const R = BOOTMASS[BOOTE[t]][0] / 2 + .5; if (x - R < x0 || x + R > x1 || z - R < z0 || z + R > z1 || !I.nass(x, z) || leer.some(q => Math.abs(x - q[0]) < q[3] && Math.abs(z - q[1]) < q[2])) return false; const U = bootsumriss(t, x, z, yaw);
    /* erst grob, dann jeder Punkt: Die meisten Stellen scheiden schon an wenigen Punkten aus */ for (const schritt of [7, 1]) for (let i = 0; i < U.length; i += schritt) { const [a, b] = U[i]; if (!nass(a, b) || !abstand(a, b, .3) || !haus(a, b, .15)) return false; }
    const Q = R + 1.6, nah = bruecken.filter(([ax, az, bx, bz, h]) => x > Math.min(ax, bx) - h - Q && x < Math.max(ax, bx) + h + Q && z > Math.min(az, bz) - h - Q && z < Math.max(az, bz) + h + Q);
    for (const [a, b] of bootsumriss(t, x, z, yaw, .2, .8)) if (nah.length && unterBruecke(nah, a, b, .5) || I.strecke(a, b, .9) !== null) return false;
    const [l, b] = BOOTMASS[BOOTE[t]], g = Math.floor(x / Z), h = Math.floor(z / Z), s = Math.sin(yaw), c = Math.cos(yaw); for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) for (const i of setz.get(key(g + u, h + v)) ?? []) { const [l2, b2] = BOOTMASS[BOOTE[aus[i]]], S2 = Math.sin(aus[i + 4]), C2 = Math.cos(aus[i + 4]), dx = x - aus[i + 1], dz = z - aus[i + 3]; /* zwei Rechtecke: getrennt, sobald eine Achse sie trennt */ const co = Math.abs(s * S2 + c * C2), si = Math.abs(s * C2 - c * S2), trennt = (e: number, r1: number, r2: number) => Math.abs(e) > r1 + r2 + .12; if (!(trennt(dx * c - dz * s, b / 2, b2 / 2 * co + l2 / 2 * si) || trennt(dx * s + dz * c, l / 2, l2 / 2 * co + b2 / 2 * si) || trennt(dx * C2 - dz * S2, b2 / 2, b / 2 * co + l / 2 * si) || trennt(dx * S2 + dz * C2, l2 / 2, l / 2 * co + b / 2 * si))) return false; }
    return true; };
  const leg = (t: number, x: number, z: number, yaw: number) => { const i = aus.length, q = key(Math.floor(x / Z), Math.floor(z / Z)), l = setz.get(q); if (l) l.push(i); else setz.set(q, [i]); aus.push(t, x, I.spiegel?.(x, z) ?? 0, z, yaw, zuf(x, z, 3)); };
  const wahl = (l: [Boot, number][], u: number) => { let r = u * l.reduce((a, q) => a + q[1], 0); for (const [t, g] of l) if ((r -= g) <= 0) return BOOTE.indexOf(t); return BOOTE.indexOf(l[0][0]); };
  const gondeln = I.stil === 2 && I.ort ? GONDELN.map(([a, b]) => ({ p: I.ort!(a, b), n: 0 })) : [];

  I.ufer.forEach((f, fl) => f.forEach((r, ri) => { const n = r.length >> 1; if (n < 3) return; const cum = [0]; for (let i = 0; i < n; i++) { const j = (i + 1) % n; cum.push(cum[i] + Math.hypot(r[j * 2] - r[i * 2], r[j * 2 + 1] - r[i * 2 + 1])); } const lang = cum[n]; if (lang < 14) return;
    let k = 0; const at = (s: number): [number, number] => { while (k > 0 && cum[k] > s) k--; while (k < n - 1 && cum[k + 1] < s) k++; const j = (k + 1) % n, t = (s - cum[k]) / (cum[k + 1] - cum[k] || 1); return [r[k * 2] + (r[j * 2] - r[k * 2]) * t, r[k * 2 + 1] + (r[j * 2 + 1] - r[k * 2 + 1]) * t]; };
    for (let s = 2 + zuf(r[0], r[1], fl + ri) * 5; s < lang - 4;) { const A = at(s); if (A[0] < x0 - 2 || A[0] > x1 + 2 || A[1] < z0 - 2 || A[1] > z1 + 2) { s += 6; continue; } const dA = I.strecke(A[0], A[1], WEIT); if (dA === null) { s += 10; continue; }
      const hart = I.stadt(A[0], A[1]) > .3, rein = hart ? .12 + .28 : 1.6, u = zuf(A[0], A[1], 1); let t = wahl(P.arten, zuf(A[0], A[1], 2)); if (!hart && !P.natur) { s += 6; continue; }
      const nah = gondeln.find(g => g.n < 3 && Math.hypot(g.p[0] - A[0], g.p[1] - A[1]) < 55); if (nah) t = BOOTE.indexOf('gondel');
      /** Stelle für ein Boot der Art t ab hier: Mitte, Richtung, freie Breite davor. null, wo das Ufer krumm ist */
      const stelle = (t: number) => { const [l, b] = BOOTMASS[BOOTE[t]]; if (s + l > lang) return null; const B = at(s + l), d = Math.hypot(B[0] - A[0], B[1] - A[1]); if (d < l * .96) return null; const tx = (B[0] - A[0]) / d, tz = (B[1] - A[1]) / d, mx = (A[0] + B[0]) / 2, mz = (A[1] + B[1]) / 2; let nx = -tz, nz = tx, vor = 0, zur = 0; if (!nass(mx + nx * 1.3, mz + nz * 1.3)) { nx = -nx; nz = -nz; if (!nass(mx + nx * 1.3, mz + nz * 1.3)) return null; } if (nass(mx - nx * 1.3, mz - nz * 1.3)) return null;
        for (let q = 0; q <= l; q += .5) { const p = at(s + q), o = (p[0] - A[0]) * nx + (p[1] - A[1]) * nz; vor = Math.max(vor, o); zur = Math.min(zur, o); } if (vor - zur > .7) return null; const o = vor + rein + b / 2, x = mx + nx * o, z = mz + nz * o; let frei = 45; for (const e of [-.5, 0, .5]) { let q = 0; const px = x + tx * l * e + nx * b / 2, pz = z + tz * l * e + nz * b / 2; while (q < frei && nass(px + nx * (q + .4), pz + nz * (q + .4))) q += .4; frei = Math.min(frei, q); } return { x, z, tx, tz, nx, nz, frei, breit: frei + b + rein + vor }; };
      const schmal = BOOTE.indexOf('boot_ruder'), darf = !nah && P.arten.some(q => q[0] === 'boot_ruder'); let S = stelle(t); /* Wo das breite Boot nicht hinpasst, liegt ein schmales */ if ((!S || S.frei < P.frei) && darf) { S = stelle(schmal); t = schmal; } if (!S) { s += 1; continue; }
      if (S.breit > 16 && P.haus && !nah && zuf(A[0], A[1], 5) < P.haus) { const H = stelle(3); if (H && H.frei > 8) { S = H; t = 3; } }
      // Schmale Kanäle haben nur auf einer Seite Boote, immer auf derselben. Dazwischen bleibt die Durchfahrt frei
      const beide = S.breit > 2 * 2 + P.frei + 1.6; if (S.frei < P.frei || !beide && S.nx * .82 + S.nz * .57 < 0) { s += 2; continue; }
      const [l, b] = BOOTMASS[BOOTE[t]], je = !hart ? P.natur! : beide ? P.beid : P.ein, gruppe = .55 + .9 * zuf(Math.floor(A[0] / 26), Math.floor(A[1] / 26), 9), p = nah ? .7 : t === 3 ? 1 : 2.4 / Math.max(.9, je - l - 1 + 2.4) * gruppe; if (u > p) { s += 2.4; continue; }
      const schief = (zuf(A[0], A[1], 6) < .5 ? Math.PI : 0) + (t === 3 ? 0 : (zuf(A[0], A[1], 7) - .5) * .03); let yaw = Math.atan2(S.tx, S.tz) + schief; if (dA > 35 && !zuSehen(S.x, S.z, dA)) { s += 1.6; continue; } if (!platz(t, S.x, S.z, yaw)) { const R = darf && t !== schmal && t !== 3 ? stelle(schmal) : null; const y2 = R ? Math.atan2(R.tx, R.tz) + schief : 0; if (!R || R.frei < P.frei || !platz(schmal, R.x, R.z, y2)) { s += 1; continue; } S = R; t = schmal; yaw = y2; }
      leg(t, S.x, S.z, yaw); if (nah) nah.n++; s += BOOTMASS[BOOTE[t]][0] + .5 + zuf(A[0], A[1], 8) * 1.1;
      // Ein Pfahl an der Außenseite hält das Boot von der Mauer weg, an breiten Kanälen steht dort ein gestreifter oder ein Dreibein
      const gondel = BOOTE[t] === 'gondel'; if (P.pfahl && t !== 3 && (gondel || zuf(S.x, S.z, 10) < P.pfahl)) { const w = zuf(S.x, S.z, 11), art = gondel ? 'palina' : I.stil === 2 && S.frei > 12 ? w < .2 ? 'bricola' : w < .55 ? 'palina' : 'pfahl' : 'pfahl', q = BOOTE.indexOf(art), g = b / 2 + BOOTMASS[art][1] / 2 + .16, e = (zuf(S.x, S.z, 12) < .5 ? 1 : -1) * l * .34, x = S.x + S.nx * g + S.tx * e, z = S.z + S.nz * g + S.tz * e; if (S.frei - g > P.frei - .3 && platz(q, x, z, yaw)) leg(q, x, z, yaw); }
    } }));
  return Float32Array.from(aus);
}
/** Nur die Boote, ohne Pfähle */
export const istBoot = IST_BOOT;

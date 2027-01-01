// Fels der 3D-Welt: jeder Ort der Erde hat ein Gestein, die Strecke bleibt frei, und zwischen zwei Kacheln klafft nichts
import assert from 'node:assert/strict';
import { test } from 'node:test';
import classics from '../../src/lib/classics.json' with { type: 'json' };
import { decode } from '../../src/lib/geo.ts';
import { frameOf, pathOf } from '../../src/welt/worldgeo.ts';
import { ausschneiden, engen, ENGNAME, felsArt, feiner, felsen, GESTEIN, gipfel, hangweg, hangzug, kegelkarst, randGerade, SCHUTT, schichten, wegboden, wegbodenAn, wegFlaeche, WEGRAND, type FelsJob, type FelsNetz } from '../../src/welt/worldfels.ts';
import type { Finder, Path } from '../../src/welt/worldgeo.ts';
import type { Tier } from '../../src/welt/worldtier.ts';

test('Jeder Ort der Erde hat ein Gestein', () => {
  const alle = new Set<string>(Object.keys(GESTEIN));
  for (let lat = -90; lat <= 90; lat += 1.5) for (let lon = -180; lon <= 180; lon += 1.5) for (const h of [-400, 0, 900, 2500, 6000]) { const a = felsArt(lat, lon, h); assert.ok(alle.has(a.name) && a.moos >= 0 && a.moos <= 1, `${lat} ${lon} ${h}`); }
  assert.equal(felsArt(30.3, 35.45 + 360, 900).name, 'rotsand', 'Länge über 180 Grad');
});

test('Bekannte Orte haben ihr Gestein', () => {
  const orte: [string, number, number, number, string][] = [['Petra', 30.329, 35.444, 950, 'rotsand'], ['Wadi Rum', 29.57, 35.42, 950, 'wadirum'], ['Monument Valley', 36.98, -110.1, 1600, 'canyon'], ['Grand Canyon', 36.06, -112.14, 2100, 'canyon'], ['Uluru', -25.34, 131.03, 500, 'uluru'], ['Drei Zinnen', 46.618, 12.302, 2400, 'dolomit'], ['Verdon', 43.75, 6.33, 900, 'kalk'], ['Mallorca', 39.85, 2.8, 500, 'kalk'], ['Guilin', 24.95, 110.45, 150, 'karst'], ['Halong', 20.9, 107.05, 20, 'karst'], ['Zhangjiajie', 29.32, 110.43, 1000, 'quarz'],
    ['Yosemite', 37.74, -119.57, 1200, 'granit'], ['Rio', -22.95, -43.17, 100, 'glocke'], ['Seoul', 37.66, 126.98, 300, 'granit'], ['Preikestolen', 58.986, 6.19, 500, 'schild'], ['Island', 63.53, -19.51, 60, 'basalt'], ['Hawaii', 19.42, -155.29, 1200, 'basalt'], ['Teneriffa', 28.27, -16.64, 2000, 'basalt'], ['Jeju', 33.24, 126.43, 30, 'saeulen'], ['Giant’s Causeway', 55.24, -6.51, 5, 'saeulen'], ['Alpe d’Huez', 45.09, 6.07, 1500, 'gneis'], ['Stilfser Joch', 46.53, 10.45, 2500, 'gneis'], ['Everest', 27.98, 86.92, 5300, 'gneis'],
    ['Dover', 51.13, 1.34, 90, 'kreide'], ['Étretat', 49.71, .2, 70, 'kreide'], ['Kappadokien', 38.64, 34.83, 1200, 'tuff'], ['Lössplateau', 36.6, 109.5, 1100, 'loess'], ['Gizeh', 29.977, 31.13, 60, 'nubisch'], ['Palccoyo', -13.95, -71.2, 4900, 'bunt'], ['Vinicunca', -13.87, -71.3, 5000, 'bunt'], ['Purmamarca', -23.75, -65.5, 2300, 'bunt'], ['Tafelberg', -33.96, 18.4, 900, 'tafelberg'], ['Tassili', 25.5, 9, 1500, 'rotsand'], ['Vercors', 44.9, 5.5, 1300, 'kalk'], ['Tibesti', 20.5, 18, 1500, 'wueste']];
  const falsch = orte.filter(([, a, b, h, n]) => felsArt(a, b, h).name !== n).map(([o, a, b, h, n]) => `${o}: ${felsArt(a, b, h).name} statt ${n}`); assert.deepEqual(falsch, []);
});

test('Schichten sind vollständig und die Absätze steigen nur', () => {
  for (const a of Object.values(GESTEIN)) { const s = schichten(a); assert.equal(s.bild.length, s.breit * s.hoch * 4); assert.ok(s.hart.every(v => v >= -1.001 && v <= 1.001), a.name); for (let i = 1; i < s.treppe.length; i++) assert.ok(s.treppe[i] >= s.treppe[i - 1] - 1e-6, a.name); assert.ok(s.treppe[256] < 32, a.name + ' springt zu weit zurück'); }
});

// ---------- Eine erfundene Gegend: Strecke nach Osten durch eine Schlucht, Felsflächen und Klippen zu beiden Seiten ----------
const HALB = 3.5, LANG = 1200, wegZ = (x: number) => Math.sin(x / 90) * 14;
const P = (() => { const n = LANG / 2 + 1, x = new Float64Array(n), y = new Float64Array(n), z = new Float64Array(n), hx = new Float64Array(n), hz = new Float64Array(n); for (let i = 0; i < n; i++) { x[i] = i * 2 - LANG / 2; z[i] = wegZ(x[i]); y[i] = 100 + x[i] * .02; const s = Math.cos(x[i] / 90) * 14 / 90, l = Math.hypot(1, s); hx[i] = 1 / l; hz[i] = s / l; } return { n, step: 2, total: LANG, x, y, z, hx, hz } as unknown as Path; })();
const abstand = (x: number, z: number) => { let d = Infinity; for (let i = 1; i < P.n; i++) { const ex = P.x[i] - P.x[i - 1], ez = P.z[i] - P.z[i - 1], t = Math.max(0, Math.min(1, ((x - P.x[i - 1]) * ex + (z - P.z[i - 1]) * ez) / (ex * ex + ez * ez))); d = Math.min(d, Math.hypot(x - P.x[i - 1] - ex * t, z - P.z[i - 1] - ez * t)); } return d; };
const find = ((x: number, z: number, r: number) => { let b = -1, d = r; for (let i = 0; i < P.n; i++) { const q = Math.hypot(P.x[i] - x, P.z[i] - z); if (q < d) { d = q; b = i; } } return b < 0 ? null : { i: b, dist: d }; }) as unknown as Finder;
const land = (x: number, z: number) => { const d = Math.max(0, Math.abs(z - wegZ(x)) - 12); return 100 + x * .02 + Math.min(60, d * .55); };
const linie = (o: number, um: boolean) => { const l: number[] = []; for (let x = -LANG / 2; x <= LANG / 2; x += 12) l.push(x, wegZ(x) + o); if (!um) return l; const r: number[] = []; for (let i = l.length - 2; i >= 0; i -= 2) r.push(l[i], l[i + 1]); return r; };
const GR = 256, NN = 64;
const job = (tier: Tier, x0: number, art = GESTEIN.rotsand): FelsJob => { const G = NN + 3, xs: number[] = [], zs: number[] = [], hs = new Float32Array(G * G); for (let i = 0; i < G; i++) { xs[i] = x0 + (i - 1) * GR / NN; zs[i] = -GR / 2 + (i - 1) * GR / NN; } for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) hs[b * G + a] = land(xs[a], zs[b]);
  return { art, tier, x0, x1: x0 + GR, z0: -GR / 2, z1: GR / 2, G, xs, zs, hs, roh: land, fels: [[[-600, -120, 600, -120, 600, -40, -600, -40]], [[-600, 40, 600, 40, 600, 120, -600, 120]]], klippen: [linie(5, true), linie(-5, false)], wege: [], frei: [], P, find, half: HALB }; };
const NETZE = new Map<string, FelsNetz[]>(), netze = (tier: Tier, x0: number, name: keyof typeof GESTEIN = 'rotsand') => { const k = tier + ':' + x0 + ':' + name; let v = NETZE.get(k); if (!v) NETZE.set(k, v = felsen(job(tier, x0, GESTEIN[name]))?.netze() ?? []); return v; };

test('Sparsam und Mittel bauen keine Netze, Hoch und Ultra schon', () => { assert.equal(netze(0, 0).length, 0); assert.equal(netze(1, 0).length, 0); assert.ok(netze(2, 0).length > 0); assert.ok(netze(3, 0).length > 0); });

test('Neben der Strecke steht nie Fels', () => {
  for (const name of ['rotsand', 'dolomit', 'saeulen', 'quarz'] as const) for (const tier of [2, 3] as const) { let naechste = Infinity, n = 0; for (const m of netze(tier, 0, name)) for (let i = 0; i < m.pos.length; i += 3) { n++; if (Math.abs(m.pos[i + 2] - wegZ(m.pos[i])) > 14 /* weiter weg ist es nie das nächste */ || m.pos[i + 1] < land(m.pos[i], m.pos[i + 2]) - .3) continue; naechste = Math.min(naechste, abstand(m.pos[i], m.pos[i + 2])); }
    assert.ok(n > 1000, name + ' hat kaum Fels'); assert.ok(naechste >= HALB + 1, `${name} Stufe ${tier}: Fels ${naechste.toFixed(2)} m neben der Mitte, frei sein muss ${HALB + 1}`); }
});

test('Zwischen zwei Kacheln klafft kein Spalt', () => {
  for (const [tier, name] of [[2, 'rotsand'], [3, 'rotsand'], [3, 'quarz']] as const) { const X = 256, kante = (ns: FelsNetz[]) => { const aus = new Map<string, number>(); for (const m of ns) { const ort = (i: number) => [0, 1, 2].map(q => Math.round(m.pos[i * 3 + q] * 200)).join(','); for (let t = 0; t < m.idx.length; t += 3) for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) { const u = m.idx[t + a], v = m.idx[t + b]; if (Math.abs(m.pos[u * 3] - X) > m.zelle * 1.01 || Math.abs(m.pos[v * 3] - X) > m.zelle * 1.01) continue; const k = [ort(u), ort(v)].sort().join('|'); aus.set(k, (aus.get(k) ?? 0) + 1); } } return aus; };
    const L = kante(netze(tier, 0, name)), R = kante(netze(tier, X, name)); let offen = 0, treu = 0; const h = (k: string) => { const [a, b] = k.split('|').map(q => q.split(',').map(v => +v / 200)); return Math.min(a[1] - land(a[0], a[2]), b[1] - land(b[0], b[2])); };
    // Eine Kante, die links nur ein Dreieck hat, liegt auf der Grenze: rechts muss dieselbe Kante stehen. Unter dem Boden darf es offen sein
    for (const [k, n] of L) if (n === 1 && h(k) > .2) { if (R.has(k)) treu++; else { const [a, b] = k.split('|').map(q => +q.split(',')[0] / 200); if (Math.min(a, b) >= X - .01) offen++; } }
    assert.ok(treu > 20, `${name} Stufe ${tier}: nur ${treu} gemeinsame Kanten`); assert.ok(offen <= treu * .02, `${name} Stufe ${tier}: ${offen} offene Kanten bei ${treu} gemeinsamen`); }
});

test('Freie Pfeiler ragen hoch über den Hang', () => { let hoch = 0; for (const m of netze(3, 0, 'quarz')) for (let i = 0; i < m.pos.length; i += 3) hoch = Math.max(hoch, m.pos[i + 1] - land(m.pos[i], m.pos[i + 2])); assert.ok(hoch > 45, 'höchster Pfeiler ' + hoch.toFixed(0) + ' m'); });

test('Netze sind gültig und kennen nur Fels und Schutt', () => {
  for (const m of netze(3, 0)) { const n = m.pos.length / 3; assert.ok(m.pos.every(Number.isFinite)); assert.ok(m.idx.every(i => i < n)); for (let i = 0; i < n; i++) assert.ok(m.fels[i * 4] === 255 || m.fels[i * 4] === SCHUTT); }
  assert.ok(netze(3, 0).some(m => m.fels.some((v, i) => i % 4 === 0 && v === SCHUTT)), 'am Fuß der Wände liegt Schutt');
});

test('Der Siq in Petra ist eng und hoch, davor und danach ist es offen', () => {
  const c = (classics as { id: string; pts: string }[]).find(q => q.id === 'petra')!, track = decode(c.pts), F = frameOf(track), W = pathOf(track, F), RAD = Math.PI / 180, lx = (u: number) => (u * 360 - 180 - F.lon0) * F.kx, lz = (v: number) => -(Math.atan(Math.sinh(Math.PI * (1 - 2 * v))) / RAD - F.lat0) * F.kz;
  const l = engen(W, lx, lz); assert.equal(l.length, 1); const e = l[0]; let lang = 0; for (let i = 4; i < e.length; i += 4) { lang += Math.hypot(e[i] - e[i - 4], e[i + 1] - e[i - 3]); assert.ok(e[i + 2] >= 2.5 && e[i + 2] <= 8, 'halbe Breite ' + e[i + 2]); assert.ok(e[i + 3] <= 85); }
  assert.ok(lang > 1050 && lang < 1300, 'Länge ' + lang); assert.ok(e.filter((_, i) => i % 4 === 3).some(h => h > 70));
});
test('Zwischen den Wänden einer Enge bleibt der Weg frei', () => {
  const eng: number[] = []; for (let i = 0; i < P.n; i++) if (P.x[i] > 40 && P.x[i] < 220) eng.push(P.x[i], P.z[i], 3, 50);
  const R = felsen({ ...job(3, 0), fels: [], klippen: [], roh: () => 100, hs: new Float32Array((NN + 3) ** 2).fill(102), eng: [eng] })!, ns = R.netze(); let naechste = 99, hoch = 0; for (const m of ns) for (let i = 0; i < m.pos.length; i += 3) { if (m.pos[i + 1] < 102.2) continue; const d = Math.abs(m.pos[i + 2] - wegZ(m.pos[i])) > 14 ? 14 : abstand(m.pos[i], m.pos[i + 2]); naechste = Math.min(naechste, d); if (d < 12) hoch = Math.max(hoch, m.pos[i + 1] - 102); }
  assert.ok(naechste >= HALB + 1, 'Fels ' + naechste.toFixed(2) + ' m neben der Mitte'); assert.ok(naechste < HALB + 4, 'zu weit: ' + naechste); assert.ok(hoch > 25, 'Wand nur ' + hoch.toFixed(0) + ' m');
  const s = R.schlucht(); assert.equal(s.frei.length, s.nr.length * 2); assert.ok(s.nr.length > 10 && s.frei.some(v => v < 9));
});
test('Gipfel erreichen die Höhe der Karte, an der Strecke und am Rand ihres Umkreises ändert sich nichts', () => {
  const berg = (x: number, z: number) => 100 + Math.max(0, 500 - Math.hypot(x, z - 600) * .9), fern = (() => null) as unknown as Finder;
  for (const name of ['dolomit', 'granit', 'schiefer'] as const) { const g = gipfel(GESTEIN[name], berg, [0, 600, 750], 400, fern)!; assert.ok(g, name); assert.ok(Math.abs(g(0, 600, berg(0, 600)) - 750) < 1, name + ' Höhe ' + g(0, 600, berg(0, 600)));
    for (let w = 0; w < 6.28; w += .1) for (const d of [0, 40, 120, 250, 380, 401, 900]) { const x = Math.cos(w) * d, z = 600 + Math.sin(w) * d, h = berg(x, z), y = g(x, z, h); assert.ok(y >= h && y <= 751, `${name} ${d} m: ${h} wird ${y}`); if (d > 400) assert.equal(y, h); }
    const nah = gipfel(GESTEIN[name], berg, [0, 600, 750], 400, (() => ({ i: 0, dist: 28 })) as unknown as Finder)!; assert.equal(nah(0, 600, berg(0, 600)), berg(0, 600), 'an der Strecke bleibt das Gelände'); }
  assert.equal(gipfel(GESTEIN.dolomit, () => 500, [0, 0, 560], 400, fern), null, 'flaches Land bekommt keinen Zacken');
  assert.equal(gipfel(GESTEIN.dolomit, berg, [0, 600, 603], 400, fern), null, 'stimmt die Höhe schon, bleibt alles');
});

test('Karsttürme werden steil und rund, ihr Fuß, die Strecke und der Kachelrand bleiben', () => {
  const kegel = (x: number, z: number) => 100 + 180 * Math.exp(-((x - 300) ** 2 + z ** 2) / 2 / 110 ** 2), fern = (() => null) as unknown as Finder, a = kegelkarst(GESTEIN.karst, kegel, -600, -800, 400, 800, fern)!, b = kegelkarst(GESTEIN.karst, kegel, 400, -800, 1400, 800, fern)!; assert.ok(a != null && b != null);
  const auf = (x: number, z: number) => a(x, z, kegel(x, z)), steil = (f: (x: number, z: number) => number) => { let s = 0; for (let x = 0; x < 300; x += 5) s = Math.max(s, (f(x + 5, 0) - f(x, 0)) / 5); return s; };
  assert.ok(steil(auf) > steil(kegel) * 1.4, 'steiler: ' + steil(kegel).toFixed(2) + ' wird ' + steil(auf).toFixed(2)); assert.ok(Math.abs(auf(-400, 0) - 100) < .5, 'die Ebene bleibt'); assert.ok(auf(300, 0) >= 280 && auf(300, 0) < 310, 'Kuppe ' + auf(300, 0));
  for (let z = -300; z <= 300; z += 13) assert.ok(Math.abs(a(400, z, kegel(400, z)) - b(400, z, kegel(400, z))) < 1e-3, 'Rand bei ' + z);
  const nah = kegelkarst(GESTEIN.karst, kegel, -600, -800, 400, 800, (() => ({ i: 0, dist: 28 })) as unknown as Finder)!; assert.equal(nah(200, 0, kegel(200, 0)), kegel(200, 0)); assert.equal(kegelkarst(GESTEIN.granit, kegel, -600, -800, 400, 800, fern), null); assert.equal(kegelkarst(GESTEIN.karst, () => 5, -600, -800, 400, 800, fern), null);
});
test('Das feine Raster am Berg passt am Rand zum groben Nachbarn und lässt die Strecke in Ruhe', () => {
  const n = 32, G = n + 3, c = 16, h = (x: number, z: number) => 80 * Math.sin(x / 70) + 60 * Math.cos(z / 55) + x * .3, grob = new Float32Array(G * G); for (let i = 0; i < G * G; i++) grob[i] = h((i % G - 1) * c, (Math.floor(i / G) - 1) * c);
  const N = n * 2, M = N + 3, fein = feiner(n, grob), an = (a: number, b: number) => fein[b * M + a]; for (let b = 1; b <= n + 1; b++) for (let a = 1; a <= n + 1; a++) assert.ok(Math.abs(an(a * 2 - 1, b * 2 - 1) - grob[b * G + a]) < 1e-3);
  // Dazwischen rund: näher an der wahren Form als die Gerade
  let g0 = 0, g1 = 0; for (let b = 21; b < 43; b++) for (let a = 22; a < 43; a += 2) { const w = h((a - 1) * c / 2, (b - 1) * c / 2), u = (a - 1) / 2 + .5; g0 += Math.abs(an(a, b) - w); if (b % 2) g1 += Math.abs((grob[((b - 1) / 2 + 1) * G + Math.floor(u)] + grob[((b - 1) / 2 + 1) * G + Math.floor(u) + 1]) / 2 - w); } assert.ok(g0 / 2 < g1 * .5, `rund ${g0} gerade ${g1}`);
  randGerade(N, fein); for (const o of [1, N + 1]) for (let i = 1; i <= N + 1; i++) { const u = (i - 1) / 2 + 1, A = Math.floor(u), s = u - A, q = (o - 1) / 2 + 1, w = grob[q * G + A] * (1 - s) + (s ? grob[q * G + A + 1] * s : 0); assert.ok(Math.abs(fein[o * M + i] - w) < 1e-3, 'Rand ' + i); }
  assert.ok(hangweg(P, (x, z) => z * .5, () => true)); assert.ok(!hangweg(P, (x, z) => z * .1, () => true));
});

test('Am Hang ist nur der Weg eben, der Boden schließt überall an und passt über den Kachelrand', () => {
  // Zwei Kehren am Hang: 14 m auseinander, die obere gut 5 m höher
  const n = 160, x = Float64Array.from({ length: n }, (_, i) => i < 75 ? i * 3 : i < 85 ? 225 + 7 * Math.sin((i - 75) / 10 * Math.PI) : 225 - (i - 85) * 3), z = Float64Array.from({ length: n }, (_, i) => i < 75 ? 0 : i < 85 ? 7 - 7 * Math.cos((i - 75) / 10 * Math.PI) : 14), y = Float64Array.from({ length: n }, (_, i) => 100 + i * .06), W = { ...P, n, x, y, z } as unknown as typeof P;
  const nah = (px: number, pz: number) => { let d = 1e9, h = 0; for (let i = 1; i < n; i++) { const ex = x[i] - x[i - 1], ez = z[i] - z[i - 1], t = Math.max(0, Math.min(1, ((px - x[i - 1]) * ex + (pz - z[i - 1]) * ez) / (ex * ex + ez * ez || 1))), e = Math.hypot(px - x[i - 1] - ex * t, pz - z[i - 1] - ez * t); if (e < d) { d = e; h = y[i - 1] + (y[i] - y[i - 1]) * t; } } return { d, h }; };
  const finde = ((px: number, pz: number, r: number) => { let b = 0, d = 1e9; for (let i = 0; i < n; i++) { const e = Math.hypot(x[i] - px, z[i] - pz); if (e < d) { d = e; b = i; } } return d < r ? { i: b, dist: d } : null; }) as unknown as Finder, roh = (px: number, pz: number) => 97 + pz * .6 + px * .02, zug = hangzug(W, finde, roh, () => true), land = (px: number, pz: number) => zug(px, pz, roh(px, pz));
  // Das Land geht durch den Weg und behält seine Neigung
  assert.ok(Math.abs(land(60, 0) - (y[20] - .16)) < .6); assert.ok(Math.abs((land(60, -30) - land(60, -20)) / -10 - .6) < .12);
  const job = { P: W, gut: () => true, halb: () => 1.5, land, x0: -50, x1: 300, z0: -60, z1: 80 }, B = wegboden(job)!; let unter = 0;
  for (let a = 0; a < 400; a++) { const px = (a * 37 % 2200) / 10, pz = (a * 91 % 380) / 10 - 12, q = nah(px, pz), h = wegbodenAn(B, px, pz); if (q.d < WEGRAND + 1) assert.ok(h === h, 'Loch bei ' + px + ' ' + pz); if (q.d < 1.2) { unter++; assert.ok(h < q.h - .02, 'Boden über dem Weg: ' + (h - q.h)); assert.ok(h > q.h - .6); } if (q.d > WEGRAND && q.d < WEGRAND + 1) assert.ok(h < land(px, pz) + .05 && h > land(px, pz) - .4); } assert.ok(unter > 20);
  // Zwei Kacheln nebeneinander: dieselben Punkte haben dieselbe Höhe, und zusammen fehlt nichts
  const L = wegboden({ ...job, x1: 100 })!, R = wegboden({ ...job, x0: 100 })!; assert.equal(L.idx.length + R.idx.length, B.idx.length); for (let pz = -9; pz < 22; pz += 1.5) { const p = wegbodenAn(L, 99.75, pz), q = wegbodenAn(R, 99.75, pz), s = wegbodenAn(B, 99.75, pz); if (p === p && q === q) assert.ok(Math.abs(p - q) < 1e-3 && Math.abs(p - s) < 1e-3); }
  assert.equal(wegboden({ ...job, gut: () => false }), null);
});

test('Unter Fahrbahn und Gehweg am Hang sticht der Boden nirgends durch', () => {
  // Straße mit 13 cm hohem Gehweg, quer am Hang, mit Knicken in der Steigung und einer Kurve
  const n = 80, x = new Float64Array(n), y = new Float64Array(n), z = new Float64Array(n); for (let i = 0; i < n; i++) { x[i] = i * 3; z[i] = Math.sin(i / 14) * 12; y[i] = 50 + (i < 30 ? i * .3 : i < 50 ? 9 - (i - 30) * .24 : 4.2 + (i - 50) * .1); }
  const Q = { n, step: 3, total: n * 3, x, y, z } as unknown as Path, fuss = (px: number, pz: number) => { let d = 1e9, h = 0; for (let i = 1; i < n; i++) { const ex = x[i] - x[i - 1], ez = z[i] - z[i - 1], s = Math.max(0, Math.min(1, ((px - x[i - 1]) * ex + (pz - z[i - 1]) * ez) / (ex * ex + ez * ez))), q = Math.hypot(px - x[i - 1] - ex * s, pz - z[i - 1] - ez * s); if (q < d) { d = q; h = y[i - 1] + (y[i] - y[i - 1]) * s; } } return { d, h }; };
  const land = (px: number, pz: number) => { const q = fuss(px, 0); return q.h + (pz - Math.sin(px / 42) * 12) * .55; }, belag = (px: number, pz: number) => { const q = fuss(px, pz); return q.d < 3 ? q.h : q.d < 4.8 ? q.h + .13 : NaN; };
  for (const rand of [undefined, () => 16]) { const B = wegboden({ P: Q, gut: () => true, halb: () => 4.8, land, belag, rand, x0: 0, x1: 230, z0: -60, z1: 60 })!; let schlecht = 0, m = 0, weit = 0; for (let i = 0; i < B.idx.length; i += 3) for (let u = 0; u <= 4; u++) for (let v = 0; v + u <= 4; v++) { const w = [1 - (u + v) / 4, u / 4, v / 4], p = [0, 1, 2].map(c => w.reduce((s, k, j) => s + k * B.pos[B.idx[i + j] * 3 + c], 0)), g = belag(p[0], p[2]); weit = Math.max(weit, fuss(p[0], p[2]).d); if (g !== g) continue; m++; if (p[1] > g + .005) schlecht++; }
    assert.ok(m > 5000); assert.ok(schlecht < m * .002, schlecht + ' von ' + m + ' Stellen über dem Belag'); assert.ok(rand ? weit > 16 : weit > 10 && weit < 16, 'reicht ' + weit.toFixed(1) + ' m weit'); }
  // Den Belag kennt nur die eigene Kachel. An der Grenze liegt der Boden trotzdem auf beiden Seiten gleich hoch
  const job = { P: Q, gut: () => true, halb: () => 4.8, land, z0: -60, z1: 60 }, L = wegboden({ ...job, x0: 0, x1: 100, belag: (px, pz) => px <= 100 ? belag(px, pz) - .06 : NaN })!, R = wegboden({ ...job, x0: 100, x1: 230, belag: (px, pz) => px >= 100 ? belag(px, pz) - .06 : NaN })!; let c = 0; for (let pz = -21; pz < 30; pz += 1.5) { const p = wegbodenAn(L, 99.75, pz), q = wegbodenAn(R, 99.75, pz); if (p !== p || q !== q) continue; c++; assert.ok(Math.abs(p - q) < 1e-3, 'Stufe am Kachelrand bei ' + pz + ': ' + (p - q).toFixed(3)); } assert.ok(c > 10);
});

test('Namen von Engen', () => { for (const n of ['Al-Siq', 'As-Siq', 'Partnachklamm', 'Samaria Gorge', 'Antelope Canyon']) assert.ok(ENGNAME.test(n), n); for (const n of ['Sequoia Trail', 'Klammerweg', 'Hauptstraße', 'Gorgeous Path']) assert.ok(!ENGNAME.test(n), n); });
test('Böschungen liegen nie auf dem Wegboden, und am Kachelrand hängt eine Schürze', () => {
  // Zwei Dreiecke, 20 m lang, quer über einen Weg entlang x = 10, dessen Boden 4 m weit reicht
  const b = { pos: Float32Array.from([0, 5, 0, 20, 5, 0, 20, 5, 20, 0, 5, 20]), norm: Float32Array.from([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), idx: Uint32Array.from([0, 2, 1, 0, 3, 2]) };
  const flaeche = () => { let f = 0; for (let i = 0; i < b.idx.length; i += 3) { const [p, q, r] = [0, 1, 2].map(k => b.idx[i + k] * 3); f += Math.abs((b.pos[q] - b.pos[p]) * (b.pos[r + 2] - b.pos[p + 2]) - (b.pos[r] - b.pos[p]) * (b.pos[q + 2] - b.pos[p + 2])) / 2; } return f; };
  assert.equal(flaeche(), 400); ausschneiden(b, (x, _z, r) => Math.abs(x - 10) < 4 + r, x => Math.abs(x - 10) < 4); const rest = flaeche(); assert.ok(rest > 225 && rest < 260, 'Rest ' + rest);
  for (let i = 0; i < b.idx.length; i += 3) { const x = (b.pos[b.idx[i] * 3] + b.pos[b.idx[i + 1] * 3] + b.pos[b.idx[i + 2] * 3]) / 3; assert.ok(Math.abs(x - 10) > 3.4, 'Dreieck über dem Weg bei ' + x); }
  const n = wegFlaeche([b, null], { x0: 0, x1: 100, z0: -50, z1: 50, u: x => x / 100, v: z => z / 100 })!; assert.ok(n.pos.length > b.pos.length && n.pos.length / 3 === n.uv.length / 2 && n.norm.length === n.pos.length / 3 * 4); assert.ok(Math.max(...n.idx) < n.pos.length / 3);
  let tief = 0; for (let i = b.pos.length; i < n.pos.length; i += 3) { assert.ok(n.pos[i] < 1.6 && Math.abs(n.pos[i + 1] - 4.2) < 1e-4); tief++; } assert.ok(tief >= 2);
});
test('An Brücken wird Boden nur abgetragen, nie aufgeschüttet', () => {
  const n = 41, P = { step: 3, n, total: 120, x: new Float32Array(n), y: new Float32Array(n).fill(10), z: Float32Array.from({ length: n }, (_, i) => i * 3) } as unknown as Path, land = (_x: number, z: number) => z < 60 ? 0 : 16;
  const baue = (nurAb?: (i: number) => boolean) => wegboden({ P, gut: () => true, halb: () => 2, land, nurAb, x0: -40, x1: 40, z0: 0, z1: 120 })!, alt = baue(), neu = baue(() => true);
  assert.ok(wegbodenAn(alt, 0, 30) > 9 && wegbodenAn(neu, 0, 30) < 1, 'unter der Brücke bleibt das Tal'); assert.ok(wegbodenAn(neu, 0, 90) < 10, 'der Hang wird abgetragen');
  const wie = baue(() => false); for (let i = 0; i < alt.y.length; i++) assert.ok(Object.is(alt.y[i], wie.y[i]));
});
test('Rand gerade am Steilhang: Der Rand bleibt die Gerade, und keine Ecke dahinter steht danach weiter über als vorher', () => {
  const n = 64, G = n + 3, c = 7.4, rnd = (a: number, b: number) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); }, h = (a: number, b: number) => a * c * 1.6 + b * c * .7 + 26 * Math.sin(a / 2.3 + b / 3.1) + 9 * rnd(a, b), q = new Float32Array(G * G); for (let i = 0; i < G * G; i++) q[i] = h(i % G, Math.floor(i / G));
  const mass = (f: Float32Array, i: number) => { let auf = 1e9, ab = 1e9; for (const o of [1, G, G + 1, G - 1]) { const d = f[i] - (f[i + o] + f[i - o]) / 2; if (d < auf) auf = d; if (-d < ab) ab = -d; } return auf >= 1.5 ? auf : ab >= 1.5 ? -ab : 0; }, neu = (f: Float32Array) => { let z = 0; for (let b = 2; b <= n; b++) for (let a = 2; a <= n; a++) { const i = b * G + a; if (mass(f, i) && !mass(q, i)) z++; } return z; };
  // Nur gerade gezogen, wie bisher: Dann stehen Ecken neben dem Rand über. Sonst prüfte dieser Test nichts
  const nur = q.slice(); for (const o of [1, n + 1]) for (let i = 2; i <= n; i += 2) { nur[o * G + i] = (nur[o * G + i - 1] + nur[o * G + i + 1]) / 2; nur[i * G + o] = (nur[(i - 1) * G + o] + nur[(i + 1) * G + o]) / 2; } assert.ok(neu(nur) >= 5, `nur gerade: ${neu(nur)} neue Ecken`);
  const f = randGerade(n, q.slice()); assert.equal(neu(f), 0);
  // Der Rand ist genau derselbe wie beim bloßen Geradeziehen, außen herum und tiefer in der Kachel ändert sich nichts
  let rand = 0, innen = 0, bewegt = 0; for (let b = 0; b < G; b++) for (let a = 0; a < G; a++) { const i = b * G + a, r = Math.min(a, b, n + 2 - a, n + 2 - b); if (r <= 1) { rand++; assert.equal(f[i], nur[i], `Rand ${a}/${b}`); } else if (r > 5) { innen++; assert.equal(f[i], q[i], `innen ${a}/${b}`); } else if (f[i] !== q[i]) bewegt++; }
  assert.ok(rand > 500 && innen > 2500 && bewegt > 0 && bewegt < 400, `${rand} ${innen} ${bewegt}`);
  // Wo nichts übersteht, bleibt alles, wie es ist; Lücken (kein Wasser) bleiben Lücken
  const flach = Float32Array.from({ length: G * G }, (_, i) => (i % G) * .4 + Math.floor(i / G) * .2), g = randGerade(n, flach.slice()); for (let b = 2; b <= n; b++) for (let a = 2; a <= n; a++) assert.equal(g[b * G + a], flach[b * G + a]);
  const luecke = q.slice(); for (let i = 0; i < G * G; i += 3) luecke[i] = NaN; const l = randGerade(n, luecke.slice()); for (let b = 2; b <= n; b++) for (let a = 2; a <= n; a++) { const i = b * G + a; assert.ok(Object.is(l[i], luecke[i]), `Lücke ${a}/${b}`); } });
test('Hang an der Strecke: Zwischen zwei Ästen mit verschiedenem Versatz entsteht kein Grat, und das Land geht weiter durch beide', () => {
  const m = 100, n = 2 * m, roh = (px: number, pz: number) => 100 + pz * .3 + px * .02; let geprueft = 0;
  for (const [ab, grenze] of [[24, 1.5], [40, 1], [70, .5]]) { const x = Float64Array.from({ length: n }, (_, i) => i < m ? i * 3 : (n - 1 - i) * 3), z = Float64Array.from({ length: n }, (_, i) => i < m ? 0 : ab), y = Float64Array.from({ length: n }, (_, i) => roh(x[i], z[i]) + .16 + (i < m ? 6 : -6)), W = { ...P, n, x, y, z } as unknown as typeof P;
    const finde = ((px: number, pz: number, r: number) => { let b = 0, d = 1e9; for (let i = 0; i < n; i++) { const e = Math.hypot(x[i] - px, z[i] - pz); if (e < d) { d = e; b = i; } } return d < r ? { i: b, dist: d } : null; }) as unknown as Finder, zug = hangzug(W, finde, roh, () => true), o = (px: number, pz: number) => zug(px, pz, roh(px, pz)) - roh(px, pz);
    // an jedem Ast genau der Versatz des Wegs, in der Mitte das Mittel
    assert.ok(Math.abs(o(150, 0) - 6) < .01 && Math.abs(o(150, ab) + 6) < .01, `Äste ${ab} m: ${o(150, 0)} und ${o(150, ab)}`); assert.ok(Math.abs(o(150, ab / 2)) < .01);
    // dazwischen fällt das Land stetig und ohne Ecke: Abweichung vom Mittel der Nachbarn 2,4 m davor und dahinter
    let ecke = 0, vor = o(150, 0); for (let pz = 2.4; pz < ab - 2.4; pz += .6) { const e = Math.abs(o(150, pz) - (o(150, pz - 2.4) + o(150, pz + 2.4)) / 2); if (e > ecke) ecke = e; } for (let pz = .6; pz <= ab; pz += .6) { const h = o(150, pz); assert.ok(h <= vor + 1e-6, 'steigt wieder bei ' + pz); vor = h; geprueft++; }
    assert.ok(ecke < grenze, `Äste ${ab} m auseinander: Ecke ${ecke.toFixed(2)} m, erlaubt ${grenze}`); }
  assert.ok(geprueft > 200);
});

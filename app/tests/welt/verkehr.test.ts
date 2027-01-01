// Verkehr und Gedränge der 3D-Welt: Autos fahren auf der richtigen Seite, halten an Rot, hintereinander und vor Menschen. Fußgänger gehen in Schüben, wenn alle Autos Rot haben
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { getHeapStatistics } from 'node:v8';
import { ampellicht } from '../../src/welt/worldampel.ts';
import { GEHT, gehzeit, menge, WARTET } from '../../src/welt/worldlebenmenge.ts';
import type { Linie } from '../../src/welt/worldleben.ts';
import { fahrgrund, merkeGrund } from '../../src/welt/fahrgrund.ts';
import { aufFahrbahn, HALT, SPURZAHL, spurlagen, UEBERWEG, verkehrsnetz, type Verkehrsvorgabe } from '../../src/welt/worldverkehr.ts';
import { ERSATZ, fuhrpark, GEGENDEN, schwarmgegend, waehle } from '../../src/welt/worldverkehrart.ts';
import { fluss, type Umwelt } from '../../src/welt/worldverkehrfluss.ts';
import { radfarbe } from '../../src/welt/strassenmoebelstoff.ts';
import { zebra } from '../../src/welt/worldverkehrzebra.ts';

const linie = (pts: number[], half: number, cls = 'secondary'): Linie => { let d = 0; return { w: { cls, sub: '', service: '', unpaved: false, paved: true, town: true, bridge: false, area: false, pts, holes: [] }, s: { half, kind: 0, walk: 2.4, rail: 0 }, car: true, foot: false, skip: false, near: true, v: Array.from({ length: pts.length / 2 }, (_, i) => { if (i) d += Math.hypot(pts[i * 2] - pts[i * 2 - 2], pts[i * 2 + 1] - pts[i * 2 - 1]); return { x: pts[i * 2], z: pts[i * 2 + 1], h: half, d }; }) } as unknown as Linie; };
/** Straße entlang x bei z = 0, der Nutzer läuft bei z = 30 daneben und quert bei x = 80. Ampel und Überweg bei x = 0 */
const ort = (mehr: Partial<Verkehrsvorgabe> = {}): Verkehrsvorgabe => ({ linien: [linie([-150, 0, 150, 0], 3.6)], rand: [-150, -100, 150, 100], links: false, band: 1.2, steht: () => true, nass: () => false, hoch: () => 5, strecke: (x, z, r) => { const d = Math.min(Math.abs(z - 30), Math.abs(x - 80)); return d < r ? d : null; }, belegt: () => 0, stadt: () => 1,
  ampel: [-4, 5, 4.4, -Math.PI / 2, 0, 0, 4, 5, -4.4, Math.PI / 2, 0, 0], feste: [[0, 3.8, 0, -3.8, 8, 7]], ...mehr });
const mittel = (N: ReturnType<typeof verkehrsnetz>, k: number) => { const [a, n] = N.spuren.subarray(k * SPURZAHL, k * SPURZAHL + 2), P = N.punkte, e = (a + n - 1) * 3; return { vor: Math.sign(P[e] - P[a * 3]), z: P[(a + (n >> 1)) * 3 + 2] }; };
const umwelt = (x: Partial<Umwelt> = {}): Umwelt => ({ uhr: 0, max: 20, weit: 150, sichtbar: () => false, laeufer: [], menschen: [], menschenzahl: 0, belegt: () => false, ...x }), art = () => ({ name: 'auto_klein', lang: 4, halb: .87, zug: 1.5, eile: 1 }), mitte = { x: 0, z: 30, hx: 0, hz: 1 };

test('Rechtsverkehr und Linksverkehr: jede Spur liegt auf ihrer Seite', () => {
  for (const links of [false, true]) { const N = verkehrsnetz(ort({ links })); assert.ok(N.spuren.length / SPURZAHL >= 2); for (let k = 0; k < N.spuren.length / SPURZAHL; k++) { const m = mittel(N, k); /* nach +x fahrend liegt rechts bei +z */ assert.equal(Math.sign(m.z), m.vor * (links ? -1 : 1), 'Spur ' + k); } }
  assert.deepEqual(spurlagen(3.6, true, false).map(s => s[1]), [1, 1]); assert.equal(spurlagen(2, false, false).length, 1);
});
test('Liegt ein Ort auf einer Fahrbahn: gleiche Antwort wie der Vergleich mit jeder Straße, ohne Abfall', () => {
  let saat = 7; const z = () => (saat = saat * 16807 % 2147483647) / 2147483647, L = Array.from({ length: 300 }, () => { let x = z() * 900, y = z() * 900; return linie(Array.from({ length: 2 + Math.floor(z() * 9) }, () => [x += z() * 80 - 40, y += z() * 80 - 40]).flat(), 1.5 + z() * 6); }), auf = aufFahrbahn(L);
  const langsam = (x: number, y: number) => L.some(q => q.v.some((o, i) => { if (!i) return false; const p = q.v[i - 1], ex = o.x - p.x, ez = o.z - p.z, t = Math.max(0, Math.min(1, ((x - p.x) * ex + (y - p.z) * ez) / (ex * ex + ez * ez || 1))); return Math.hypot(p.x + ex * t - x, p.z + ez * t - y) < p.h + (o.h - p.h) * t + .1; }));
  let ja = 0; for (let i = 0; i < 6000; i++) { const x = z() * 960 - 30, y = z() * 960 - 30, a = auf(x, y); assert.equal(a, langsam(x, y), x + ' ' + y); if (a) ja++; } assert.ok(ja > 500 && ja < 5500, 'Probe trifft beides: ' + ja);
  const abfall = () => (getHeapStatistics() as unknown as { total_allocated_bytes?: number }).total_allocated_bytes ?? 0; let n = 0; for (let i = 0; i < 2e5; i++) if (auf(i % 960, i * 7 % 960)) n++; const vor = abfall(); for (let i = 0; i < 1e5; i++) if (auf(i % 960, i * 7 % 960)) n++; const mb = (abfall() - vor) / 1e6; assert.ok(mb < 20, mb.toFixed(1) + ' MB Abfall für 100000 Fragen (' + n + ')');
});
test('Vor Ampel und Strecke gibt es Haltelinien, unbefahrbar bleibt unbefahren', () => {
  const N = verkehrsnetz(ort()), arten = new Set<number>(), takte = new Set<number>(); for (let i = 0; i < N.halte.length; i += HALT) { arten.add(N.halte[i + 5]); if (!N.halte[i + 5]) takte.add(N.halte[i + 2]); } assert.deepEqual([...arten].sort(), [0, 1]); assert.deepEqual([...takte], [0]);
  assert.equal(verkehrsnetz(ort({ linien: [linie([-150, 0, 150, 0], 3.6, 'service')] })).spuren.length, 0); assert.equal(verkehrsnetz(ort({ steht: () => false })).spuren.length, 0);
});
test('Autos halten an Rot, fahren bei Grün, berühren sich nicht und springen nicht', () => {
  const N = verkehrsnetz(ort()), F = fluss({ art }); F.dazu({}, N); let rotUeber = 0, ueber = 0; const alt = new Map<number, number>();
  for (let t = 0; t < 180; t += 1 / 30) { F.schritt(1 / 30, mitte, umwelt({ uhr: t })); const rot = ampellicht(t, 0, 0) === 0 && ampellicht(t - 2, 0, 0) === 0;
    for (const f of F.da) { const v = alt.get(f.nr); if (v !== undefined) { assert.ok(Math.abs(f.x - v) < 1.2, 'Sprung'); if (Math.sign(v) !== Math.sign(f.x) && Math.abs(f.x) < 2) { ueber++; if (rot) rotUeber++; } } alt.set(f.nr, f.x); for (const g of F.da) if (g !== f && g.fade > .5 && f.fade > .5 && Math.abs(g.z - f.z) < 1) assert.ok(Math.abs(g.x - f.x) > 3.9, `Auto auf Auto bei ${f.x.toFixed(1)}`); } }
  assert.ok(ueber > 8, 'es fährt niemand: ' + ueber); assert.equal(rotUeber, 0);
});
test('Vor Menschen und vor dem Läufer halten die Autos, auf dem Überweg fährt keines los', () => {
  const N = verkehrsnetz(ort({ ampel: [] })), F = fluss({ art }); F.dazu({}, N); const leute = [-40, 1.8, -40, -1.8]; for (let t = 0; t < 60; t += 1 / 30) { F.schritt(1 / 30, mitte, umwelt({ uhr: t, menschen: leute, menschenzahl: t > 4 ? 2 : 0, laeufer: [{ x: 80, z: 0, v: 3, spur: [80, -4, 80, 0, 80, 4] }], belegt: () => true }));
    if (t > 12) for (const f of F.da) { if (f.v < .05) continue; assert.ok(Math.abs(f.x + 40) > 2, 'durch Menschen'); assert.ok(Math.abs(f.x - 80) > 2, 'durch den Läufer'); assert.ok(Math.abs(f.x) > 1.5, 'über den belegten Überweg'); } }
  assert.ok(F.da.some(f => f.v < .05));
});
test('Alle gehen zusammen: gemeinsames Rot, warten, Schub auf dem Zebrastreifen, vor dem Ende sind alle drüben', () => {
  const ampel = ort().ampel as number[], N = verkehrsnetz(ort({ ampel: ampel.map((v, i) => i % 6 === 4 ? 2 : v) })); assert.equal(N.ueberwege.length / UEBERWEG, 1); let lang = 0; for (let t = 0; t < 66; t += .5) if (gehzeit(t, 2, 0) > 0) { lang += .5; assert.equal(ampellicht(t, 2, 0), 0); assert.equal(ampellicht(t, 3, 0), 0); } assert.ok(lang > 20 && lang < 45, 'Grün für Fußgänger ' + lang);
  const M = menge({ neu: () => true }), auge = { x: 0, z: 30, y: 7, fx: 0, fz: -1 }; M.dazu({}, N); let meist = 0, warten = 0; for (let t = 34; t < 200; t += 1 / 30) { M.schritt(1 / 30, t, auge, [], 120, 90); const g = M.leute.filter(p => p.art === GEHT && p.s > .5 && p.s < p.W.weg.lang - .5); meist = Math.max(meist, g.length); warten = Math.max(warten, M.leute.filter(p => p.art === WARTET).length); for (const p of g) assert.ok(Math.abs(p.x) < 5.2, 'neben dem Streifen: ' + p.x); if (t > 40 && gehzeit(t, 2, 0) === 0 && gehzeit(t - 1.5, 2, 0) === 0) assert.equal(g.length, 0, 'bei Rot auf der Straße, ' + t.toFixed(1)); }
  assert.ok(meist > 20 && warten > 30, `${meist} gehen, ${warten} warten`); assert.equal(zebra(N).length, 0, 'von Hand gesetzte Überwege haben schon Streifen');
});
test('Auch über eine sehr breite Straße geht jede Runde jemand, sonst sammeln sich dort alle und fehlen anderswo', () => {
  const N = verkehrsnetz(ort({ linien: [linie([-150, 0, 150, 0], 19)], ampel: [-4, 5, 20, -Math.PI / 2, 0, 0, 4, 5, -20, Math.PI / 2, 0, 0], feste: [[0, 19.2, 0, -19.2, 8, 7]] })), M = menge({ neu: () => true }), auge = { x: 0, z: 45, y: 7, fx: 0, fz: -1 }; M.dazu({}, N); const schub: number[] = []; for (let t = 0; t < 330; t += 1 / 30) { M.schritt(1 / 30, t, auge, [], 120, 90); const r = Math.floor(t / 66); schub[r] = Math.max(schub[r] ?? 0, M.leute.filter(p => p.art === GEHT && p.s > 2).length); }
  for (const n of schub.slice(1)) assert.ok(n > 12, 'Schübe: ' + schub.join(', '));
});
test('Gemalte Zebrastreifen liegen an Ampeln zwischen den Bordsteinen', () => { const Z = zebra(verkehrsnetz(ort({ feste: [] }))); assert.ok(Z.length / 12 >= 5); for (let i = 0; i < Z.length; i += 3) { assert.ok(Math.abs(Z[i + 2]) < 3.6); assert.ok(Math.abs(Z[i + 1] - 5) < .06); } });
test('Jede Gegend hat ihre Fahrzeuge, alle Netze gibt es', () => {
  const netze = new Set(['moebel', 'moped', 'verkehr'].flatMap(b => Object.keys(JSON.parse(readFileSync(new URL(`../../public/models/moebel/${b}.json`, import.meta.url), 'utf8')).netze))); for (const G of GEGENDEN) for (const f of G.fuhren) assert.ok(netze.has(f.name), f.name); for (const f of schwarmgegend(21, 105.8)!.fuhren) assert.ok(netze.has(f.name), f.name); for (const e of Object.values(ERSATZ)) assert.ok(netze.has(e));
  const hat = (lat: number, lon: number, gegend: string, ...n: string[]) => { const G = fuhrpark(lat, lon); assert.equal(G.name, gegend); for (const q of n) assert.ok(G.fuhren.some(f => f.name === q), gegend + ' ohne ' + q); };
  hat(35.66, 139.7, 'japan', 'kei', 'taxi_japan'); hat(40.75, -74, 'newyork', 'taxi', 'taxi_hoch'); hat(51.5, -.12, 'london', 'taxi_london', 'doppelstock'); hat(13.75, 100.49, 'thailand', 'tuktuk'); hat(30.04, 31.26, 'aegypten', 'auto_alt', 'minibus'); hat(21.03, 105.85, 'suedostasien', 'mo_mann1'); hat(52.52, 13.38, 'deutschland', 'taxi'); hat(48.85, 2.35, 'europa', 'taxi');
  for (const G of GEGENDEN) for (let u = 0; u < 1; u += .01) { const f = waehle(G.fuhren, u, false, false); assert.ok(f && !f.gross); const m = waehle(G.fuhren, u, true, true); if (m) assert.ok(m.name.startsWith('mo_') || !G.fuhren.some(q => q.name.startsWith('mo_'))); }
});
test('Fahrzeuge bleiben klein genug: nah höchstens 5000, fern höchstens 800 Dreiecke', () => { const N = JSON.parse(readFileSync(new URL('../../public/models/moebel/verkehr.json', import.meta.url), 'utf8')).netze as Record<string, { m: number; lo: number[]; hi: number[] }[]>; for (const [n, l] of Object.entries(N)) { assert.equal(l.length, 3); assert.ok(l[0].m / 3 <= 5000, n + ' ' + l[0].m / 3); assert.ok(l[2].m / 3 <= 800, n + ' fern'); assert.ok(Math.abs(l[0].lo[2]) < .03 || Math.abs(l[0].lo[1]) < .03, n + ' steht nicht auf dem Boden'); } });
// ---------- Räder auf dem Boden, keine Schlangen, drehende Räder ----------
test('Jedes Rad steht auf der Fahrbahn, auch über Kuppen, Senken und Hängen; über eine Falte fährt keiner', () => {
  const huegel = (x: number, z: number) => 5 + 1.6 * Math.sin(x / 14) + .05 * z, art2 = (n: number) => n % 3 ? { name: 'auto_kombi', lang: 4.6, halb: .9, zug: 1.5, eile: 1, achse: [1.42, -1.34] as const } : { name: 'bus', lang: 11, halb: 1.3, zug: 1, eile: 1, achse: [2.88, -2.6] as const };
  const N = verkehrsnetz(ort({ hoch: huegel })); let nr = 0; const F = fluss({ art: () => art2(nr++) }); F.dazu({}, N); let am = 0, n = 0; for (let t = 0; t < 60; t += 1 / 30) { F.schritt(1 / 30, mitte, umwelt({ uhr: t })); for (const f of F.da) for (const a of f.art.achse!) for (const q of [-.72, .72]) { const l = Math.hypot(f.hx, f.hz), x = f.x + f.hx * a - f.hz / l * q, z = f.z + f.hz * a + f.hx / l * q; am = Math.max(am, Math.abs(f.y + f.hy * a + f.kipp * q - huegel(x, z))); n++; } } assert.ok(n > 2000, 'niemand fährt'); assert.ok(am < .05, `Rad ${(am * 100).toFixed(1)} cm neben dem Boden`);
  // 90 cm tiefe Falte quer über die Straße bei x = 40: dort beginnt, endet und fährt keine Spur
  const falte = (x: number) => 5 - .9 * Math.max(0, 1 - Math.abs(x - 40) / 4), M = verkehrsnetz(ort({ hoch: falte })); for (let i = 0; i < M.spuren.length; i += SPURZAHL) for (let k = M.spuren[i]; k < M.spuren[i] + M.spuren[i + 1]; k++) if (Math.abs(M.punkte[k * 3 + 2]) < 3.6) assert.ok(Math.abs(M.punkte[k * 3] - 40) > 3, 'Spur in der Falte'); assert.ok(M.spuren.length > 0); const G = fluss({ art }); G.dazu({}, M); for (let t = 0; t < 40; t += 1 / 30) { G.schritt(1 / 30, mitte, umwelt({ uhr: t })); for (const f of G.da) assert.ok(Math.abs(f.x - 40) > 2 || Math.abs(f.z) > 3.6, 'fährt durch die Falte'); }
});
test('Kein Dauerstau: höchstens ein Wagen je 50 m Spur, fahrend mindestens 8 m Luft', () => {
  const N = verkehrsnetz(ort({ ampel: [] })), F = fluss({ art }); F.dazu({}, N); let eng = 0, paare = 0; for (let t = 0; t < 90; t += 1 / 30) { F.schritt(1 / 30, mitte, umwelt({ uhr: t, max: 46, sichtbar: () => true })); const lang = F.bahnen().reduce((s, B) => s + B.lang, 0); assert.ok(F.da.length <= Math.ceil(lang / 50) + 2, `${F.da.length} Wagen auf ${lang.toFixed(0)} m`); if (t > 8) for (const f of F.da) for (const g of F.da) if (g !== f && g.B === f.B && g.s > f.s && f.v > 4 && g.v > 4) { paare++; if (g.s - f.s - 4 < 7.5) eng++; } } assert.ok(eng <= paare * .02, `${eng} von ${paare} Paaren zu dicht`);
});
test('Räder: Winkel und Deckkraft passen in eine Farbzahl, jedes Fahrzeug kennt seine Achsen', () => {
  for (const f of [0, .2, .5, 1]) for (const w of [0, 1, 3.3, 6.28]) { const a = Math.fround(radfarbe(f, w)), q = a - 2, k = Math.floor(q / 8); assert.ok(a > 1.5); assert.ok(Math.abs(k / 63 - f) < .009 && Math.abs(q - k * 8 - w) < .001); }
  for (const b of ['moebel', 'verkehr', 'moped']) { const j = JSON.parse(readFileSync(new URL(`../../public/models/moebel/${b}.json`, import.meta.url), 'utf8')) as { netze: Record<string, unknown>; raeder?: Record<string, [number, number, number][]> }; for (const n of Object.keys(j.netze)) if (/^(auto_|taxi|transporter$|kei$|minibus|bus$|doppelstock|tuktuk|mo_)/.test(n)) { const A = j.raeder?.[n]; assert.ok(A?.length === 2, `${n}: keine Räder, scripts/moebel-raeder.mjs laufen lassen`); for (const [y, , r] of A) assert.ok(Math.abs(y - r) < .02 && r > .2 && r < .55, n); } }
});
test('Fahrgrund: ohne gebaute Fahrbahn zählt das gezeichnete Dreieck, auf ihr die Fahrbahn', () => {
  const eck = [0, 0, 0, 0, 0, 0, 0, 0, 1.8], pos = new Float32Array(27); for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) pos.set([i * 10, eck[j * 3 + i], j * 10], (j * 3 + i) * 3);
  const vier = (x: number, z: number) => { const a = Math.min(1, Math.floor(x / 10)), b = Math.min(1, Math.floor(z / 10)), s = x / 10 - a, t = z / 10 - b, h = (i: number, j: number) => eck[j * 3 + i]; return (h(a, b) * (1 - s) + h(a + 1, b) * s) * (1 - t) + (h(a, b + 1) * (1 - s) + h(a + 1, b + 1) * s) * t; };
  const netz = [{ kind: 0, pos: Float32Array.of(12, 0, 12, 12, 0, 19, 19, 0, 12, 0, 0, 0, 0, 0, 5, 5, 0, 0), idx: Uint32Array.of(3, 4, 5) }]; merkeGrund({ n: 2, pos }, netz); const G = fahrgrund([0, 0, 20, 20], vier);
  assert.ok(Math.abs(vier(15, 15) - .45) < 1e-9); assert.ok(Math.abs(G.hoch(15, 15)) < 1e-6); assert.ok(Math.abs(G.hoch(18, 18) - 1.08) < 1e-6); assert.ok(G.sicher(15, 15));
  assert.equal(G.hoch(1, 1), 0); assert.ok(G.sicher(1, 1)); assert.equal(fahrgrund([5, 5, 25, 25], vier).hoch(8, 8), vier(8, 8), 'fremde Kachel: alles wie bisher');
  /* Im Browser sind die Flächen schon an die Seite übergeben, wenn das Leben rechnet */ const spaet = [{ kind: 0, pos: Float32Array.of(12, 0, 12, 12, 0, 19, 19, 0, 12), idx: Uint32Array.of(0, 1, 2) }]; merkeGrund({ n: 2, pos }, spaet); structuredClone(spaet, { transfer: [spaet[0].pos.buffer, spaet[0].idx.buffer] }); assert.equal(spaet[0].pos.length, 0); assert.equal(fahrgrund([0, 0, 20, 20], vier).hoch(14, 14), vier(14, 14), 'Fahrbahn auch nach der Übergabe bekannt');
});

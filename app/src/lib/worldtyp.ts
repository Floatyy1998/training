// Stellt Bautypen (models/typ) auf: Kirchen, Tempel, Türme, Torii bekommen statt eines Kartenhauses ein Modell. WELCHES Modell, sagt worldtypwahl.ts.
// Fundstellen kommen aus models/typ/orte (je Gradfeld, aus den vollen OpenStreetMap-Daten) und für alles andere aus der Ebene poi der Kacheln.
// Regeln und Zählung: scratchpad/wahrzeichen/typen.md. Läuft im Faden der Kacheln, ohne three.
import { weltdatei } from './weltquelle.ts';
import { darin, type Flaeche, type Place } from './worldgrund.ts';
import { ersatz, HOCHGOTIK, KIRCHE } from './worldtypwahl.ts';
import { hole } from './adresse.ts';
export { gegend, typAusKarte, turmart, altturm, FREI, TURM } from './worldtypwahl.ts'; import type { Gegend } from './worldtypwahl.ts';

type P2 = [number, number];
/** Eine Fundstelle: Bautyp und Lage in der Kachel (u, v von 0 bis 1). mass: Länge und Breite aus den Kartendaten, 0 unbekannt */
export type Fund = { typ: string; u: number; v: number; l: number; b: number; r: number; name: string; /** Höhe in Metern, 0 unbekannt */ h?: number };
type Mass = { b: number; t: number; h: number };
type Zeile = [string, number, number, number, number, number, number];
const RAD = Math.PI / 180;

let WURZEL = '', MASSE: Promise<Map<string, Mass>> = Promise.resolve(new Map()), FELDER: Promise<Set<string>> = Promise.resolve(new Set()); const GELESEN = new Map<string, Promise<Zeile[]>>();
const hol = <T,>(datei: string, leer: T): Promise<T> => hole(WURZEL + datei).then(r => r.ok ? r.json() as Promise<T> : leer).catch(() => leer);
/** Einmal je Faden: base ist die Adresse der App */
export function typStart(base: string) {
  WURZEL = weltdatei('models/typ/', base); GELESEN.clear();
  MASSE = hol<(Mass & { id: string })[]>('index.json', []).then(l => new Map(l.filter(e => e.b && e.t).map(e => [e.id, { b: e.b, t: e.t, h: e.h }])));
  FELDER = hol<string[]>('orte/index.json', []).then(l => new Set(l)); STELLEN = hol<string[]>('stellen/index.json', []).then(l => new Set(l)); FESTE.clear();
}
export const typMasse = () => MASSE;
const feldName = (la: number, lo: number) => (la < 0 ? 'S' : 'N') + String(Math.abs(la)).padStart(2, '0') + (lo < 0 ? 'W' : 'E') + String(Math.abs(lo)).padStart(3, '0');
/** Fundstellen in der Kachel x, y der Stufe mit N Spalten, mit etwas Rand (ein Umriss kann über die Kante reichen) */
export async function funde(x: number, y: number, N: number): Promise<Fund[]> {
  const la = (v: number) => Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + v) / N))) / RAD, lo = (u: number) => (x + u) / N * 360 - 180, R = .04, da = await FELDER, out: Fund[] = [], a0 = Math.floor(la(1 + R)), a1 = Math.floor(la(-R)), o0 = Math.floor(lo(-R)), o1 = Math.floor(lo(1 + R));
  for (let a = a0; a <= a1; a++) for (let o = o0; o <= o1; o++) { const k = feldName(a, o); if (!da.has(k)) continue; let q = GELESEN.get(k); if (!q) GELESEN.set(k, q = hol<Zeile[]>(`orte/${k}.json`, []));
    for (const [typ, lat, lon, l, b, r, h] of await q) { const u = (lon + 180) / 360 * N - x, v = (1 - Math.asinh(Math.tan(lat * RAD)) / Math.PI) / 2 * N - y; if (u > -R && u < 1 + R && v > -R && v < 1 + R) out.push({ typ, u, v, l, b, r, name: '', h }); } }
  return out;
}
/** Feste Plätze (models/typ/stellen, erzeugt von scratchpad/mark/stellen.mjs): Reihen, die in keiner Karte einzeln stehen, etwa die Sphingen von Luxor oder die Säulen von Karnak. k: Kompassrichtung der Vorderseite, h: Höhe in Metern, 0 Nennmaß, ab: Fuß so viele Meter über dem Gelände */
export type Fest = { typ: string; u: number; v: number; k: number; h: number; ab: number; /** Angkor: Fuß in Metern über dem Meer, wo der Platz auf einem Modell liegt */ y?: number };
let STELLEN: Promise<Set<string>> = Promise.resolve(new Set()); const FESTE = new Map<string, Promise<[string, number, number, number, number?, number?, number?][]>>();
export async function feste(x: number, y: number, N: number): Promise<Fest[]> {
  const da = await STELLEN, out: Fest[] = []; if (!da.size) return out; const la = (v: number) => Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + v) / N))) / RAD, lo = (u: number) => (x + u) / N * 360 - 180;
  for (let a = Math.floor(la(1)); a <= Math.floor(la(0)); a++) for (let o = Math.floor(lo(0)); o <= Math.floor(lo(1)); o++) { const k = feldName(a, o); if (!da.has(k)) continue; let q = FESTE.get(k); if (!q) FESTE.set(k, q = hol<[string, number, number, number, number?, number?, number?][]>(`stellen/${k}.json`, []));
    for (const [typ, lat, lon, komp, h = 0, ab = 0, hoehe] of await q) { const u = (lon + 180) / 360 * N - x, v = (1 - Math.asinh(Math.tan(lat * RAD)) / Math.PI) / 2 * N - y; if (u >= 0 && u < 1 && v >= 0 && v < 1) out.push({ typ, u, v, k: komp, h, ab, y: hoehe }); } }
  return out;
}
const innen = (r: P2[], x: number, z: number) => { let k = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > z !== r[j][1] > z && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) k = !k; return k; };
/** Zu welchem Haus gehört welche Fundstelle? Der Umriss, in dem sie liegt, sonst der nächste große in 14 m */
export function ordneZu<T extends { outer: P2[]; e: number; u: number; v: number }>(haeuser: T[], fund: Fund[], size: number, flaeche: (r: P2[]) => number): Map<T, Fund> {
  const out = new Map<T, Fund>();
  for (const f of fund) { let best: T | null = null, wert = 0; for (const h of haeuser) { const d = Math.hypot(h.u - f.u, h.v - f.v) * size; if (d > 90) continue; const A = Math.abs(flaeche(h.outer)) * (size / h.e) ** 2, w = innen(h.outer, f.u * h.e, f.v * h.e) ? 1e6 + A : d < 14 && A > 60 ? A / (3 + d) : 0; if (w > wert) { wert = w; best = h; } }
    if (best && (!out.has(best) || out.get(best)!.l < f.l)) out.set(best, f); }
  return out;
}
export type Kasten = { /** Mitte */ x: number; z: number; /** Richtung der langen Seite */ ux: number; uz: number; l: number; b: number };
/** Kleinstes Rechteck um einen Umriss, an einer seiner Kanten ausgerichtet */
export function kasten(plan: P2[]): Kasten | null {
  let best: Kasten | null = null, ar = Infinity;
  for (let i = 0; i < plan.length; i++) { const a = plan[i], c = plan[(i + 1) % plan.length], s = Math.hypot(c[0] - a[0], c[1] - a[1]); if (s < 1.5) continue; const ux = (c[0] - a[0]) / s, uz = (c[1] - a[1]) / s; let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
    for (const [x, z] of plan) { const u = x * ux + z * uz, v = z * ux - x * uz; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    if ((u1 - u0) * (v1 - v0) >= ar) continue; ar = (u1 - u0) * (v1 - v0); const um = (u0 + u1) / 2, vm = (v0 + v1) / 2, x = um * ux - vm * uz, z = um * uz + vm * ux; best = u1 - u0 >= v1 - v0 ? { x, z, ux, uz, l: u1 - u0, b: v1 - v0 } : { x, z, ux: -uz, uz: ux, l: v1 - v0, b: u1 - u0 }; }
  return best;
}
/** Kirchen führt die Karte oft in Stücken: Schiff, Chor, jeder Turm und jeder Turmteil ein eigener Umriss (Saint-Sulpice: zehn). Alle Umrisse eines Heiligtums, die sich berühren, überdecken oder höchstens luecke Meter auseinander liegen, sind EIN Bau und bekommen zusammen EIN Modell. plaene: Umrisse in Metern. Zurück: je Gruppe die Nummern der Umrisse, die größte Gruppe zuerst; auch ein einzelner Umriss ist eine Gruppe */
export function sakralGruppen(plaene: P2[][], luecke = 8): number[][] {
  const vater = plaene.map((_, i) => i), wurzel = (i: number): number => vater[i] === i ? i : vater[i] = wurzel(vater[i]);
  const K = plaene.map(r => { const k = [Infinity, Infinity, -Infinity, -Infinity]; for (const [x, z] of r) { k[0] = Math.min(k[0], x); k[1] = Math.min(k[1], z); k[2] = Math.max(k[2], x); k[3] = Math.max(k[3], z); } return k; });
  const zurKante = (r: P2[], x: number, z: number) => { let d = Infinity; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [ax, az] = r[j], [bx, bz] = r[i], l = (bx - ax) ** 2 + (bz - az) ** 2 || 1, t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / l)); d = Math.min(d, Math.hypot(ax + (bx - ax) * t - x, az + (bz - az) * t - z)); } return d; };
  const nah = (A: P2[], B: P2[]) => A.some(([x, z]) => innen(B, x, z) || zurKante(B, x, z) <= luecke) || B.some(([x, z]) => innen(A, x, z) || zurKante(A, x, z) <= luecke);
  for (let i = 0; i < plaene.length; i++) for (let j = i + 1; j < plaene.length; j++) { const a = K[i], b = K[j]; if (a[0] - b[2] > luecke || b[0] - a[2] > luecke || a[1] - b[3] > luecke || b[1] - a[3] > luecke || wurzel(i) === wurzel(j) || !nah(plaene[i], plaene[j])) continue; vater[wurzel(j)] = wurzel(i); }
  const m = new Map<number, number[]>(); for (let i = 0; i < plaene.length; i++) { const w = wurzel(i), l = m.get(w); if (l) l.push(i); else m.set(w, [i]); }
  const fl = (r: P2[]) => { let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return Math.abs(s) / 2; }, gr = (g: number[]) => g.reduce((s, i) => s + fl(plaene[i]), 0);
  return [...m.values()].sort((a, b) => gr(b) - gr(a));
}
/** Das Rechteck um alle Stücke einer Gruppe: ausgerichtet am größten Stück (dem Schiff), weit genug für alle Ecken */
export function gruppenKasten(plaene: P2[][]): Kasten | null {
  const fl = (r: P2[]) => { let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return Math.abs(s); }, k = [...plaene].sort((a, b) => fl(b) - fl(a)).map(kasten).find(Boolean); if (!k) return null;
  const { ux, uz } = k; let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity; for (const r of plaene) for (const [x, z] of r) { const u = x * ux + z * uz, v = z * ux - x * uz; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
  const um = (u0 + u1) / 2, vm = (v0 + v1) / 2, x = um * ux - vm * uz, z = um * uz + vm * ux; return u1 - u0 >= v1 - v0 ? { x, z, ux, uz, l: u1 - u0, b: v1 - v0 } : { x, z, ux: -uz, uz: ux, l: v1 - v0, b: u1 - u0 };
}
/** Was die Stücke einer Kirche über ihre Gestalt sagen. Runde Stücke (ab zehn Ecken, etwa kreisförmig) sind in der Karte Tambour oder runder Turmaufsatz: zwei davon an EINEM Ende beiderseits der Längsachse = 'klassisch'
 * (Säulenfront zwischen zwei Türmen, Saint-Sulpice), eines um die Mitte der Achse = 'kuppel'. Türme gotischer Kirchen sind eckig, eine runde Apsis liegt am Ende auf der Achse: beide lösen nichts aus */
export function kirchenform(plaene: P2[][], k: Kasten | null): '' | 'kuppel' | 'klassisch' {
  if (!k || k.l < 28) return ''; const rund: { a: number; c: number; d: number }[] = [];
  for (const r0 of plaene) { const r = r0.length > 1 && r0[0][0] === r0[r0.length - 1][0] && r0[0][1] === r0[r0.length - 1][1] ? r0.slice(0, -1) : r0; if (r.length < 10) continue; let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity, A = 0;
    for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [x, z] = r[i], u = (x - k.x) * k.ux + (z - k.z) * k.uz, v = (z - k.z) * k.ux - (x - k.x) * k.uz; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); A += r[j][0] * z - x * r[j][1]; }
    const du = u1 - u0, dv = v1 - v0, voll = Math.abs(A) / 2 / (du * dv || 1); if (Math.max(du, dv) > Math.min(du, dv) * 1.3 || voll < .66 || voll > .9) continue; rund.push({ a: (u0 + u1) / k.l, c: (v0 + v1) / k.b, d: (du + dv) / 2 }); }
  const t = rund.filter(q => q.d >= 5 && q.d <= 15 && Math.abs(q.a) > .6 && Math.abs(q.c) > .3); if (t.some(p => t.some(q => p.a * q.a > 0 && p.c * q.c < 0))) return 'klassisch';
  return rund.some(q => q.d >= 9 && q.d <= 40 && Math.abs(q.a) < .6 && Math.abs(q.c) < .3) ? 'kuppel' : '';
}
/** Wählt das Modell, das zu Fund, Gegend und Größe passt; null: es bleibt beim Haus der Karte */
export function waehleTyp(f: Fund, k: Kasten, g: Gegend, masse: Map<string, Mass>, form: '' | 'kuppel' | 'klassisch' = ''): string | null {
  const erster = (t: string) => ersatz(t).find(q => masse.has(q)) ?? null; if (!/^(kirche|kathedrale|kapelle)/.test(f.typ)) { const t = erster(f.typ), m = t && masse.get(t); return !m || k.l > m.t * 2.1 || k.l < m.t * .4 || k.b > m.b * 2.4 ? null : t; } const kirche = KIRCHE[g] ?? 'kirche_modern'; let typ = f.typ;
  if (typ === 'kapelle' && (k.l > 14.5 || k.b > 10)) typ = kirche;
  if (/^kathedrale/.test(typ) && k.l < 50) typ = kirche;
  if (HOCHGOTIK.test(typ) && k.l > 56 && k.b > 23 && masse.has('kathedrale_gotisch')) typ = 'kathedrale_gotisch';
  if (form && /^(kirche|kathedrale)_/.test(typ) && !/orthodox|russisch|koptisch/.test(typ) && masse.has('kirche_' + form)) typ = 'kirche_' + form;  // die Stücke zeigen Kuppel oder runde Doppeltürme (kirchenform)
  let da = erster(typ); if (!da && /^kathedrale/.test(typ)) da = erster(kirche); if (!da) return null;
  const m = masse.get(da)!; if (k.l < m.t * .42 && k.l < 14.5 && masse.has('kapelle') && g !== 'griechenland') da = 'kapelle';
  return da;
}
type Suche = (x: number, z: number, r: number) => { dist: number; i: number } | null;
/** Stellt den Bau auf seinen Umriss: Chor nach Osten, Größe nach dem Rechteck, von der Strecke weggerückt (frei: so viele Meter bleiben zu ihrer Mitte). null: passt nicht neben den Weg */
export function stelle(typ: string, k: Kasten, m: Mass, frei: number, find: Suche, weg: (i: number) => P2, hoch: (x: number, z: number) => number): { place: Place; ring: P2[] } | null {
  let { x, z, ux, uz } = k; if (ux < 0) { ux = -ux; uz = -uz; }
  const lim = (v: number) => Math.max(.6, Math.min(1.6, v)); let l = m.t * lim(k.l / m.t), b = m.b * lim(k.b / m.b), nah = Infinity;
  const punkt = (a: number, c: number): P2 => [x + ux * a * l / 2 - uz * c * b / 2, z + uz * a * l / 2 + ux * c * b / 2];
  if (ux < .35) { const [A, B] = [punkt(1, 0), punkt(-1, 0)].map(p => find(p[0], p[1], 120)?.dist ?? 120); if (A < B) { ux = -ux; uz = -uz; } }  // Längsachse Nord-Süd: der Eingang zeigt zur Strecke
  for (let q = 0; q < 12; q++) { nah = Infinity; let i = -1; const na = Math.ceil(l / 4), nb = Math.ceil(b / 4); for (let e = 0; e <= na; e++) for (let c = 0; c <= nb; c++) { if (e && c && e < na && c < nb && (e + c) % 2) continue; const p = punkt(e / na * 2 - 1, c / nb * 2 - 1), f = find(p[0], p[1], 40); if (f && f.dist < nah) { nah = f.dist; i = f.i; } }
    if (nah >= frei) break; const [wx, wz] = weg(i); let dx = x - wx, dz = z - wz; const s = Math.hypot(dx, dz) || 1, r = Math.min(1.2, frei - nah + .1); dx /= s; dz /= s; x += dx * r; z += dz * r; l *= .965; b *= .965; }
  if (nah < frei || Math.hypot(x - k.x, z - k.z) > Math.max(6, k.b * .45)) return null;
  const ring = ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as P2[]).map(q => punkt(q[0], q[1])); let lo = Infinity, hi = -Infinity; for (const [a, c] of [[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [0, 0]]) { const p = punkt(a * .96, c * .96), y = hoch(p[0], p[1]); lo = Math.min(lo, y); hi = Math.max(hi, y); }
  return { place: { typ, x, y: Math.min(hi, lo + 1.4), z, yaw: Math.atan2(-ux, -uz), w: b, d: l }, ring };
}
/** Torii: quer über den Weg, zu dem es gehört. wege: Linienzüge der Kachel in Metern; liegt die Strecke darunter, steht es mittig auf ihr und ist breiter als sie */
export function torii(x: number, z: number, breit: number, half: number, find: Suche, weg: (i: number) => P2, n: number, wege: ArrayLike<number>[], hoch: (x: number, z: number) => number): Place | null {
  const f = find(x, z, 30); let ux = 0, uz = 0, w = Math.max(2.6, Math.min(12, breit || 3.4));
  if (f && f.dist < half + 2.2) { const [ax, az] = weg(Math.max(0, f.i - 2)), [bx, bz] = weg(Math.min(n - 1, f.i + 2)), s = Math.hypot(bx - ax, bz - az) || 1; ux = (bx - ax) / s; uz = (bz - az) / s; [x, z] = weg(f.i); w = Math.max(w, 2 * half + 1.8); }
  else { let best = 12; for (const p of wege) for (let i = 0; i + 3 < p.length; i += 2) { const ex = p[i + 2] - p[i], ez = p[i + 3] - p[i + 1], q = ex * ex + ez * ez || 1, t = Math.max(0, Math.min(1, ((x - p[i]) * ex + (z - p[i + 1]) * ez) / q)), d = Math.hypot(x - p[i] - ex * t, z - p[i + 1] - ez * t); if (d < best) { best = d; const s = Math.sqrt(q); ux = ex / s; uz = ez / s; } }
    if (!ux && !uz) return null; if (f && f.dist < half + w / 2 + .6) return null; }
  const a = hoch(x - uz * w * .4, z + ux * w * .4), c = hoch(x + uz * w * .4, z - ux * w * .4); return Math.abs(a - c) > 1.2 ? null : { typ: 'torii', x, y: Math.min(a, c), z, yaw: Math.atan2(-ux, -uz), w };
}
/** Liegt die Mitte eines Hauses unter einem der gesetzten Bauten? */
export const verdeckt = (ringe: Flaeche[], x: number, z: number) => ringe.length > 0 && darin(ringe, x, z);
export const alsFlaeche = (r: P2[]): Flaeche => { const X = r.map(p => p[0]), Z = r.map(p => p[1]); return { r, b: [Math.min(...X), Math.max(...X), Math.min(...Z), Math.max(...Z)], y: r.map(() => 0), rand: 0, saum: 0 }; };
/** Turm auf seinem Umriss: die Höhe der Karte gilt, wenn sie zu einem Turm passt. Führt die Strecke hindurch (Brückenturm, Stadttor), steht dort die Form mit Durchfahrt, längs zum Weg */
export function turmStelle(typ: string, k: Kasten, m: Map<string, Mass>, h: number, half: number, find: Suche, weg: (i: number) => P2, n: number, hoch: (x: number, z: number) => number): { place: Place; ring: P2[] } | null {
  const f = find(k.x, k.z, 40); let { x, z, ux, uz } = k, l = k.l, b = k.b; const dicht = !!f && f.dist < Math.max(l, b) / 2 + half; let t = typ; if (typ === 'stadttor') [ux, uz, l, b] = [-uz, ux, b, l];  // ein Tor ist breiter als tief: die Durchfahrt läuft quer zur langen Seite
  if (dicht) { t = typ === 'stadttor' ? typ : [typ + '_tor', 'stadttor', 'turm_gotisch_tor'].find(q => m.has(q)) ?? ''; if (!t) return null; const [ax, az] = weg(Math.max(0, f.i - 2)), [bx, bz] = weg(Math.min(n - 1, f.i + 2)), q = Math.hypot(bx - ax, bz - az) || 1; ux = (bx - ax) / q; uz = (bz - az) / q; [x, z] = weg(f.i); const A = Math.max(l, b), B = Math.min(l, b); l = B; b = Math.max(A, 2 * half + 5.5); }
  const M = m.get(t); if (!M) return null; const lim = (v: number) => Math.max(.6, Math.min(1.6, v)); l = M.t * lim(l / M.t); b = M.b * lim(b / M.b); const hh = h > 1.4 * Math.min(l, b) ? h : M.h * Math.min(1.25, Math.max(.7, Math.sqrt(l * b / (M.t * M.b))));
  const ring = ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as P2[]).map(([a, c]): P2 => [x + ux * a * l / 2 - uz * c * b / 2, z + uz * a * l / 2 + ux * c * b / 2]), ys = ring.map(p => hoch(p[0], p[1])); return { place: { typ: t, x, y: dicht ? hoch(x, z) : Math.min(...ys) + .15, z, yaw: Math.atan2(-ux, -uz), w: b, d: l, h: M.h * Math.max(.6, Math.min(1.6, hh / M.h)) }, ring };
}
/** Kleines am Weg (Bildstock, Standbild, Brunnen, Obelisk): auf dem Punkt, Vorderseite zum nächsten Weg, höchstens 60 m neben der Strecke. null: stünde im Weg */
export function frei(typ: string, x: number, z: number, m: Mass, half: number, find: Suche, weg: (i: number) => P2, hoch: (x: number, z: number) => number): Place | null {
  const f = find(x, z, 60); if (!f) return null; const [wx, wz] = weg(f.i), r = Math.hypot(m.b, m.t) / 2; let dx = x - wx, dz = z - wz; const s = Math.hypot(dx, dz) || 1; dx /= s; dz /= s; const fehlt = half + .8 + r - f.dist; if (fehlt > 3) return null; if (fehlt > 0) { x += dx * fehlt; z += dz * fehlt; }
  return { typ, x, y: hoch(x, z) - .05, z, yaw: Math.atan2(dx, dz) };
}

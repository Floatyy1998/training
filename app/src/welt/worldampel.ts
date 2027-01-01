// Verkehrsampeln an großen Kreuzungen, Teil 1: wo sie stehen (reine Rechnung, läuft im Faden). Die Karte nennt keine Ampeln: Sie stehen dort, wo sich breite Straßen in der Stadt treffen.
// Gezeichnet und geschaltet wird in worldreklamebild.ts
type Punkt = { x: number; z: number; h: number };
type Linie = { car: boolean; skip: boolean; w: { bridge: boolean; area: boolean; cls: string }; v: readonly Punkt[] };
type Vorgabe = { linien: readonly Linie[]; rand: readonly [number, number, number, number]; links: boolean; stadt(x: number, z: number): number; belegt(x: number, z: number): number; hoch(x: number, z: number): number; nass(x: number, z: number): boolean; strecke(x: number, z: number, r: number): number | null };
/** Zahlen je Ampel: Fuß x, y, z, Drehung (die Lichter schauen nach sin, cos), Takt 0 oder 1 (Straße oder Querstraße; 2 oder 3 dasselbe mit gemeinsamem Rot für die Fußgänger), Versatz der Kreuzung 0 bis 1 */
export const AMPEL = 6;
/** Ab dieser halben Breite der Fahrbahn: zwei volle Spuren */ const BREIT = 2.9, /** so weit von der Strecke zählen Kreuzungen noch */ WEIT = 120;
type Arm = { x: number; z: number; h: number };
/** Kreuzungen breiter Straßen: Mitte und die Richtungen, die von dort abgehen */
export function kreuzungen(linien: readonly Linie[]): { x: number; z: number; arme: Arm[] }[] {
  const L = linien.filter(l => l.car && !l.skip && !l.w.area && !l.w.bridge && !/service|track|path/.test(l.w.cls) && l.v.length > 1 && l.v.some(p => p.h >= BREIT)), roh: { x: number; z: number; arme: Arm[] }[] = [];
  const kasten = L.map(l => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const p of l.v) { a = Math.min(a, p.x); b = Math.min(b, p.z); c = Math.max(c, p.x); d = Math.max(d, p.z); } return [a - 2, b - 2, c + 2, d + 2]; });
  /** Richtungen, die eine Linie von einem ihrer Punkte aus nimmt, je mindestens 9 m weit */
  const arme = (l: Linie, i: number, x: number, z: number): Arm[] => { const aus: Arm[] = []; for (const r of [-1, 1]) for (let j = r < 0 ? i : i + 1; j >= 0 && j < l.v.length; j += r) { const p = l.v[j], d = Math.hypot(p.x - x, p.z - z); if (d < 9) continue; if (p.h >= BREIT) aus.push({ x: (p.x - x) / d, z: (p.z - z) / d, h: p.h }); break; } return aus; };
  const merke = (x: number, z: number, neu: Arm[]) => { let k = roh.find(q => Math.hypot(q.x - x, q.z - z) < 24); if (!k) roh.push(k = { x, z, arme: [] }); for (const a of neu) if (!k.arme.some(b => a.x * b.x + a.z * b.z > .8)) k.arme.push(a); };
  for (let a = 0; a < L.length; a++) for (let b = a + 1; b < L.length; b++) { const A = kasten[a], B = kasten[b]; if (A[0] > B[2] || B[0] > A[2] || A[1] > B[3] || B[1] > A[3]) continue; const P = L[a].v, Q = L[b].v;
    for (let i = 0; i + 1 < P.length; i++) for (let j = 0; j + 1 < Q.length; j++) { const p = P[i], q = Q[j], ax = P[i + 1].x - p.x, az = P[i + 1].z - p.z, bx = Q[j + 1].x - q.x, bz = Q[j + 1].z - q.z, d = ax * bz - az * bx, la = Math.hypot(ax, az), lb = Math.hypot(bx, bz); if (la < .1 || lb < .1) continue;
      let s: number; if (Math.abs(d) < .15 * la * lb) { /* fast gleiche Richtung: nur wo sich zwei Enden berühren */ const e = [[0, 0], [0, 1], [1, 0], [1, 1]].find(([u, v]) => Math.hypot(p.x + ax * u - q.x - bx * v, p.z + az * u - q.z - bz * v) < 1); if (!e) continue; s = e[0]; }
      else { s = ((q.x - p.x) * bz - (q.z - p.z) * bx) / d; const t = ((q.x - p.x) * az - (q.z - p.z) * ax) / d; if (s < -1.2 / la || s > 1 + 1.2 / la || t < -1.2 / lb || t > 1 + 1.2 / lb) continue; }
      const x = p.x + ax * s, z = p.z + az * s; merke(x, z, [...arme(L[a], i, x, z), ...arme(L[b], j, x, z)]); } }
  return roh.filter(k => k.arme.length > 2);
}
export function ampeln(I: Vorgabe, hoechstens = 48): Float32Array {
  const aus: number[] = [], [x0, z0, x1, z1] = I.rand;
  for (const k of kreuzungen(I.linien)) { if (k.x < x0 || k.x >= x1 || k.z < z0 || k.z >= z1 || I.stadt(k.x, k.z) < .35 || I.strecke(k.x, k.z, WEIT) === null) continue;
    const seite = I.links ? 1 : -1, versatz = Math.abs(Math.sin(k.x * 12.9898 + k.z * 78.233) * 43758.5453) % 1, weit = Math.max(...k.arme.map(a => a.h)) + 3.2, haupt = k.arme[0];
    for (const a of k.arme.slice(0, 5)) { if (aus.length >= hoechstens * AMPEL) break;
      // Wer auf diesem Arm zur Kreuzung kommt, fährt nach -a. Sein Mast steht auf seiner Seite am Bordstein, die Lichter schauen ihm entgegen
      const rx = -a.z * seite, rz = a.x * seite; for (const [vor, quer] of [[0, .55], [0, 1.1], [2, .7], [4, .7], [0, 1.9], [6, .8]]) { const x = k.x + a.x * (weit + vor) + rx * (a.h + quer), z = k.z + a.z * (weit + vor) + rz * (a.h + quer); if (I.belegt(x, z) > 2 || I.nass(x, z) || (I.strecke(x, z, 1.9) ?? 9) < 1.9) continue; const y = I.hoch(x, z); if (!Number.isFinite(y)) continue; aus.push(x, y, z, Math.atan2(a.x, a.z), Math.abs(a.x * haupt.x + a.z * haupt.z) > .7 ? 0 : 1, versatz); break; } } }
  return Float32Array.from(aus);
}
/** Was gerade leuchtet: 0 rot, 1 gelb, 2 grün. t in Sekunden, ein Umlauf dauert 44 s. Beide Richtungen haben nie zugleich Grün */
export function ampellicht(t: number, takt: number, versatz: number): 0 | 1 | 2 {
  /* Leben: Takt 2 und 3 gibt es nur an Kreuzungen, die alle zu Fuß zugleich überqueren (Shibuya). Umlauf 66 s, ab Sekunde 32 haben alle Autos Rot */ if (takt > 1) { const r = (((t / 66 + versatz) % 1) + 1) % 1 * 66 - (takt - 2) * 16; return r >= 0 && r < 13 ? 2 : r >= 13 && r < 16 ? 1 : 0; } // Leben:
  const q = (((t / 44 + versatz + takt * .5) % 1) + 1) % 1 * 44; return q < 17 ? 2 : q < 20 ? 1 : 0; }

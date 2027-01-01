// Gedränge an Überwegen: Menschen kommen, warten am Bordstein, gehen in Schüben über den Zebrastreifen, solange alle Autos dort Rot haben, und gehen weiter. Reine Rechnung ohne three, gezeichnet wird in worldlife.ts.
// Jeder folgt einer Kette gerader Stücke (Zulauf, Warteplatz, Überweg, Zulauf). Ausweichen, der Bogen um den Läufer und der Platz vor der Kamera sind eine weiche Verschiebung daneben
import { ampellicht } from './worldampel.ts';
import { kameraluft, type Auge, type Fahrer } from './worldlebengang.ts';
import { UEBERWEG, WARTEPLATZ, wegnamen, ZULAUF, type Verkehrsnetz } from './worldverkehr.ts';

type Streifen = { B: Float32Array; lang: number };
type Platz = { x: number; y: number; z: number; q: number; r: number; wer: Passant | null };
export type Ueberweg = { name: string; id: object; tot: number; weg: Streifen; breit: number; takt: number; versatz: number; voll: number; x: number; z: number; zu: [Streifen[], Streifen[]]; platz: [Platz[], Platz[]]; /** gehen gerade so viele */ drauf: number; /** alle, die hierher gehören */ leute: number; /** längste Gehzeit bisher */ lang: number; /** noch so viele Sekunden Rot für die Autos, 0: jetzt nicht losgehen */ frei: number; seit: number };
export const KOMMT = 0, WARTET = 1, GEHT = 2, WEITER = 3;
export type Passant = { nr: number; W: Ueberweg; ende: 0 | 1; art: number; /** Zulauf beim Kommen und beim Gehen */ z: Streifen; s: number; q: number; platz: Platz | null; x: number; y: number; z0: number; /** Verschiebung zur Seite */ ox: number; oz: number; yaw: number; v: number; weg: number; clip: string; fade: number; nah: number; raus: boolean; sorte: number; gross: number; zeit: number; /** Ort ohne Verschiebung */ px: number; pz: number };
export type Mengenwahl = { seed?: number; /** Sorte wählen, false: jetzt niemand */ neu(p: Passant): boolean };

const klemm = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v, P = { x: 0, y: 0, z: 0 };
const streifen = (B: Float32Array): Streifen => { let l = 0; for (let i = 6; i < B.length; i += 6) l += Math.hypot((B[i] + B[i + 3] - B[i - 6] - B[i - 3]) / 2, (B[i + 2] + B[i + 5] - B[i - 4] - B[i - 1]) / 2); return { B, lang: l }; };
/** Punkt nach s Metern, q quer (0 links bis 1 rechts). Die Balken stehen gleich weit auseinander */
function ort(S: Streifen, s: number, q: number) { const B = S.B, n = B.length / 6 - 1, u = klemm(s / (S.lang || 1), 0, 1) * n, i = Math.min(n - 1, Math.floor(u)), t = u - i, a = i * 6, b = a + 6, e = (k: number) => (B[a + k] * (1 - q) + B[a + k + 3] * q) * (1 - t) + (B[b + k] * (1 - q) + B[b + k + 3] * q) * t; P.x = e(0); P.y = e(1); P.z = e(2); return P; }
/** Wie lange haben die Autos an diesem Überweg noch Rot? Bei gemeinsamem Rot (Takt 2 und 3) müssen alle Richtungen stehen. Ohne Ampel geht man immer */
export function gehzeit(uhr: number, takt: number, versatz: number): number { if (takt < 0) return 60; const rot = (t: number) => takt > 1 ? ampellicht(t, 2, versatz) === 0 && ampellicht(t, 3, versatz) === 0 : ampellicht(t, takt, versatz) === 0; let k = 0; while (k < 45 && rot(uhr + k)) k += .5; return k; }

/** Ein Fahrzeug, soweit es die Menschen angeht (passt auf Fahrzeug aus worldverkehrfluss.ts) */
export type Wagen = { x: number; z: number; hx: number; hz: number; fade: number; art: { lang: number; halb: number } };
export function menge(o: Mengenwahl) {
  let wagen: readonly Wagen[] = [];
  let seed = (o.seed ?? 5) >>> 0, wege: Ueberweg[] = [], nr = 0, uhr = 0, frisch = 0, ex = NaN, ez = NaN; const leute: Passant[] = [], gitter = new Map<number, Passant[]>();
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  function dazu(id: object, N: Verkehrsnetz) {
    const namen = wegnamen(N); for (let i = 0; i < namen.length; i++) { const [a, n, breit, takt, versatz, voll] = N.ueberwege.subarray(i * UEBERWEG, i * UEBERWEG + UEBERWEG), S = streifen(N.balken.slice(a * 6, (a + n) * 6)), m = ort(S, S.lang / 2, .5), W: Ueberweg = { name: namen[i], id, tot: 0, weg: S, breit, takt, versatz, voll, x: m.x, z: m.z, zu: [[], []], platz: [[], []], drauf: 0, leute: 0, lang: 0, frei: 0, seit: 99 };
      for (let k = 0; k < N.zulaeufe.length; k += ZULAUF) if (N.zulaeufe[k] === i) W.zu[N.zulaeufe[k + 1] as 0].push(streifen(N.balken.slice(N.zulaeufe[k + 2] * 6, (N.zulaeufe[k + 2] + N.zulaeufe[k + 3]) * 6)));
      for (let k = 0; k < N.warten.length; k += WARTEPLATZ) if (N.warten[k] === i) W.platz[N.warten[k + 1] as 0].push({ x: N.warten[k + 2], y: N.warten[k + 3], z: N.warten[k + 4], q: N.warten[k + 5], r: N.warten[k + 6], wer: null });
      const alt = wege.find(w => w.name === W.name); if (alt) { /* neue Fassung derselben Kachel: Die Menschen bleiben */ alt.id = id; alt.tot = 0; if (alt.weg.B.length === W.weg.B.length && alt.platz[0].length === W.platz[0].length && alt.platz[1].length === W.platz[1].length) { for (const e of [0, 1]) alt.platz[e].forEach((p, j) => { p.y = W.platz[e][j].y; }); alt.weg.B = W.weg.B; } continue; } wege.push(W); frisch = 2; }
  }
  function fort(id: object) { for (const w of wege) if (w.id === id) w.tot = uhr + 1.5; }
  const setz = (p: Passant, x: number, y: number, z: number) => { p.px = x; p.y = y; p.pz = z; };
  /** offen: die Welt steht eben erst, dann darf jeder gleich dort sein, wo er zu dieser Ampelphase hingehört */
  function kommt(e: Auge, weit: number, offen: boolean, max: number): boolean {
    let summe = 0; for (const w of wege) if (!w.tot && Math.hypot(w.x - e.x, w.z - e.z) < weit + 20) summe += w.voll * w.breit; if (!summe) return false; let t = rnd() * summe, W: Ueberweg | null = null; for (const w of wege) if (!w.tot && Math.hypot(w.x - e.x, w.z - e.z) < weit + 20) { W = w; if ((t -= w.voll * w.breit) <= 0) break; } if (!W || /* kein Überweg nimmt den anderen die Leute weg */ W.leute > 4 + max * 1.15 * W.voll * W.breit / summe) return false;
    const ende = (rnd() < .5 ? 0 : 1) as 0 | 1, Z = W.zu[ende], z = Z[Math.floor(rnd() * Z.length)]; if (!z) return false; const p: Passant = { nr: ++nr, W, ende, art: KOMMT, z, s: z.lang, q: .08 + rnd() * .84, platz: null, x: 0, y: 0, z0: 0, ox: 0, oz: 0, yaw: 0, v: 1.12 + rnd() * .42, weg: 0, clip: 'geh', fade: offen ? 1 : 0, nah: 1, raus: false, sorte: 0, gross: .94 + rnd() * .1, zeit: 0, px: 0, pz: 0 };
    const nimmPlatz = () => { let best: Platz | null = null, b = 1e9; for (const q of W!.platz[ende]) { if (q.wer) continue; const g = q.r + rnd() * 2.6; if (g < b) { b = g; best = q; } } if (!best) return false; best.wer = p; p.platz = best; return true; };
    const u = rnd(); if (offen && W.frei > 3 && u < .62) { p.art = GEHT; p.s = rnd() * W.weg.lang * .9; if (p.s + W.frei * p.v < W.weg.lang) p.s = W.weg.lang - W.frei * p.v; } else if (offen && u < .85) { if (!nimmPlatz()) return false; p.art = WARTET; } else { if (offen) p.s = rnd() * z.lang; if (u > .9 || !nimmPlatz()) { p.art = WEITER; if (!offen) p.s = z.lang * .98; } }
    lege(p); p.x = p.px; p.z0 = p.pz; if (!offen && Math.hypot(p.x - e.x, p.z0 - e.z) < 5 || !o.neu(p)) { if (p.platz) p.platz.wer = null; return false; } p.yaw = rnd() * 6.283; if (p.art === WARTET) p.yaw = blick(p); leute.push(p); W.leute++; return true;
  }
  /** Blick über den Überweg */ const blick = (p: Passant) => { const m = p.W, e = ort(m.weg, p.ende ? 0 : m.weg.lang, .5); return Math.atan2(e.x - p.px, e.z - p.pz) + (p.nr % 7 - 3) * .13; };
  /** Balken 0 der Überwege liegt am Ende 0. Wer von Ende 1 kommt, geht rückwärts durch */
  const quer = (p: Passant, s: number) => ort(p.W.weg, p.ende ? p.W.weg.lang - s : s, p.ende ? 1 - p.q : p.q);
  /** Ort aus dem Fortschritt. Beim Kommen zieht es die letzten 4 m zum Warteplatz, beim Losgehen von dort auf den Überweg */
  function lege(p: Passant) {
    if (p.art === WARTET && p.platz) setz(p, p.platz.x, p.platz.y, p.platz.z);
    else if (p.art === KOMMT && p.platz) { const a = ort(p.z, p.s, p.q), t = klemm(1 - p.s / Math.min(6, p.z.lang), 0, 1); setz(p, a.x + (p.platz.x - a.x) * t, a.y + (p.platz.y - a.y) * t, a.z + (p.platz.z - a.z) * t); }
    else if (p.art === GEHT) { const a = quer(p, p.s); setz(p, a.x, a.y, a.z); } else { const a = ort(p.z, p.s, p.q); setz(p, a.x, a.y, a.z); }
  }
  const key = (x: number, z: number) => (Math.floor(x) + 40000) * 80001 + Math.floor(z) + 40000;
  /** max: so viele höchstens. weit: bis in diese Entfernung */
  function schritt(dt: number, zeit: number, e: Auge, fahrer: readonly Fahrer[], max: number, weit: number) {
    dt = Math.min(dt, .1); uhr += dt; if (!(Math.hypot(e.x - ex, e.z - ez) < 60)) { for (const p of leute) if (p.platz) p.platz.wer = null; leute.length = 0; frisch = 2; } ex = e.x; ez = e.z;
    for (let i = wege.length - 1; i >= 0; i--) { const w = wege[i]; if (w.tot && uhr > w.tot) { for (const p of leute) if (p.W === w) p.raus = true; wege.splice(i, 1); continue; } const f = gehzeit(zeit, w.takt, w.versatz); w.seit = f > 0 && w.frei > 0 ? w.seit + dt : 0; w.frei = f; w.lang = Math.max(w.lang, f); w.drauf = w.leute = 0; } for (const p of leute) if (!p.raus) p.W.leute++;
    let soll = 0; for (const w of wege) if (!w.tot && Math.hypot(w.x - e.x, w.z - e.z) < weit + 10) soll += w.voll * w.breit * 2.2; soll = Math.min(max, Math.round(soll)); const offen = (frisch -= dt) > 0; for (let k = 0; k < (offen ? 60 : 4) && leute.length < soll; k++) kommt(e, weit, offen, soll);
    gitter.clear(); for (const p of leute) { const k = key(p.x, p.z0), l = gitter.get(k); if (l) l.push(p); else gitter.set(k, [p]); }
    for (let i = leute.length - 1; i >= 0; i--) { const p = leute[i], W = p.W, vx = p.x, vz = p.z0; p.zeit += dt; let geht = true;
      if (p.art === KOMMT) { p.s -= p.v * dt; if (p.s <= 0) { p.s = 0; p.art = WARTET; p.zeit = 0; } }
      else if (p.art === WARTET) { geht = false; /* Die vorn gehen zuerst. Nur wer es bis drüben schafft, geht noch los */ const r = p.platz?.r ?? 0; if (W.frei > /* Reicht die Zeit auf einer sehr breiten Straße nie, geht man gleich am Anfang los und beeilt sich. Autos warten auf Nachzügler */ Math.min((W.weg.lang + 2 + r * .7) / p.v + .6, W.lang * .75) && W.seit > /* gehen alle zugleich, räumen vorher noch die letzten Autos die Kreuzung */ (W.takt > 1 ? 3 : .5) + r * .5 + p.nr % 10 * .09) { p.art = GEHT; p.s = -(1 + r * .74); if (p.platz) p.q = p.platz.q; p.zeit = 0; } }
      else if (p.art === GEHT) { const eile = p.s < W.weg.lang && W.frei < (W.weg.lang - p.s) / p.v + .5 ? 1.35 : 1; p.s += p.v * eile * dt; if (p.s >= 0 && p.platz) { p.platz.wer = null; p.platz = null; } if (p.s >= -.3 && p.s < W.weg.lang) W.drauf++; if (p.s >= W.weg.lang) { const Z = W.zu[1 - p.ende]; p.z = Z[Math.floor(rnd() * Z.length)] ?? p.z; p.art = WEITER; p.s = 0; const a = ort(p.z, 0, 0), ax = a.x, az = a.z, b = ort(p.z, 0, 1), l2 = (b.x - ax) ** 2 + (b.z - az) ** 2 || 1; p.q = klemm(((p.px - ax) * (b.x - ax) + (p.pz - az) * (b.z - az)) / l2, .06, .94); const n = ort(p.z, 0, p.q); p.ox += p.px - n.x; p.oz += p.pz - n.z; } }
      else { p.s += p.v * dt; if (p.s > p.z.lang - 1) p.raus = true; }
      if (p.art === GEHT && p.s < 0 && p.platz) { const a = quer(p, 0), t = klemm(1 + p.s / (1 + p.platz.r * .74), 0, 1); setz(p, p.platz.x + (a.x - p.platz.x) * t, p.platz.y + (a.y - p.platz.y) * t, p.platz.z + (a.z - p.platz.z) * t); } else lege(p);
      // Ausweichen: wer entgegenkommt oder zu dicht ist, schiebt zur Seite. Wer wartet, bleibt stehen
      let sx = 0, sz = 0; const hx = Math.sin(p.yaw), hz = Math.cos(p.yaw); if (geht) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const l = gitter.get(key(p.x + a, p.z0 + b)); if (l) for (const m of l) { if (m === p) continue; const dx = p.x - m.x, dz = p.z0 - m.z0, d = Math.hypot(dx, dz); if (d > 1.15 || d < .001) continue; const vorn = -(dx * hx + dz * hz), seit = dx * -hz + dz * hx; if (d < .62) { const k = (.62 - d) * 5 / d; sx += dx * k; sz += dz * k; } else if (vorn > .3 && Math.abs(seit) < .5) { const r = (seit >= 0 ? 1 : -1) * .9; sx += -hz * r; sz += hx * r; } } }
      // Steht noch ein Wagen auf dem Überweg, geht man vorn oder hinten um ihn herum
      if (p.art === GEHT) for (const w of wagen) { const dx = p.x - w.x, dz = p.z0 - w.z; if (Math.abs(dx) > 9 || Math.abs(dz) > 9 || w.fade < .4) continue; const a = dx * w.hx + dz * w.hz, b = dz * w.hx - dx * w.hz, la = w.art.lang / 2 + .45, lb = w.art.halb + .4, zu = -(hz * w.hx - hx * w.hz) * Math.sign(b); if (Math.abs(a) > la || Math.abs(b) > lb + (zu > .2 ? 2.4 : 0)) continue; const r = (a + (p.nr % 2 ? .3 : -.3) >= 0 ? 1 : -1) * (Math.abs(b) < lb ? 5 : 2.4); sx += w.hx * r; sz += w.hz * r; }
      p.ox = klemm(p.ox + sx * dt, -4, 4); p.oz = klemm(p.oz + sz * dt, -4, 4); const zur = Math.exp(-dt * (p.art === WARTET ? 2.5 : .55)); p.ox *= zur; p.oz *= zur;
      // Der Weg des Läufers und die Blicklinie auf ihn bleiben frei: Die Menge teilt sich davor und schließt sich dahinter
      p.nah = 1; for (const f of fahrer) { if (Math.abs(f.x - p.x) > 32 || Math.abs(f.z - p.z0) > 32) continue; const L = f.spur, X = p.px + p.ox, Z = p.pz + p.oz; let d2 = 9, nx = 0, nz = 0; for (let k = 0; k + 3 < L.length; k += 2) { const ax = L[k], az = L[k + 1], gx = L[k + 2] - ax, gz = L[k + 3] - az, t = klemm(((X - ax) * gx + (Z - az) * gz) / (gx * gx + gz * gz || 1), 0, 1), dx = X - ax - gx * t, dz = Z - az - gz * t, q = dx * dx + dz * dz; if (q < d2) { d2 = q; nx = dx; nz = dz; if (q < 1e-4) { nx = -gz; nz = gx; } } } const d = Math.sqrt(d2), r = f.platz + .25; if (d < r) { const l = Math.hypot(nx, nz) || 1, k = Math.min(1, dt * (d < f.platz * .7 ? 7 : 3.5)) * (r - d); p.ox += nx / l * k; p.oz += nz / l * k; if (d < f.platz * .55 && f.v !== undefined && Math.hypot(f.x - p.x, f.z - p.z0) < 4) p.nah = 0; } }
      p.x = p.px + p.ox; p.z0 = p.pz + p.oz; const mx = p.x - vx, mz = p.z0 - vz; p.weg = Math.hypot(mx, mz); const tempo = p.weg / Math.max(dt, .001);
      const dreh = (soll: number, r: number) => { let d = (soll - p.yaw + Math.PI) % (Math.PI * 2); d = (d < 0 ? d + Math.PI * 2 : d) - Math.PI; p.yaw += d * Math.min(1, dt * r); }; if (tempo > .35) dreh(Math.atan2(mx, mz), 6); else if (!geht) dreh(blick(p), 3);
      p.clip = tempo > .3 ? 'geh' : p.nr % 5 === 0 ? 'handy' : p.nr % 7 === 0 ? 'rede' : 'steh';
      const ax = p.x - e.x, az = p.z0 - e.z; p.nah = Math.min(p.nah, kameraluft(ax * e.fx + az * e.fz, ax * -e.fz + az * e.fx, (e.y ?? p.y + 1.7) - p.y, false, e.figur ?? 0));
      if (leute.length > max + 2 && i > max) p.raus = true; if (Math.hypot(ax, az) > weit + 45) p.raus = true;
      p.fade = klemm(p.fade + (p.raus ? -dt * 1.6 : dt * 1.4), 0, 1); if (p.raus && p.fade <= 0) { if (p.platz) p.platz.wer = null; leute[i] = leute[leute.length - 1]; leute.pop(); } }
  }
  return { dazu, fort, schritt, /** Die Fahrzeuge, um die man herumgeht. Die Liste wird nicht kopiert */ wagen(l: readonly Wagen[]) { wagen = l; }, leute: leute as readonly Passant[], /** Geht gerade jemand auf diesem Überweg? */ belegt: (name: string) => (wege.find(w => w.name === name)?.drauf ?? 0) > 0, wege: () => wege as readonly Ueberweg[], leer() { for (const p of leute) if (p.platz) p.platz.wer = null; leute.length = 0; frisch = 2; } };
}
export type Menge = ReturnType<typeof menge>;

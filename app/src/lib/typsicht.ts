// Welche Bautypen stehen ganz hinter anderen? In der Verbotenen Stadt stehen über 1200 Hallen beieinander, vom Hof aus sieht man die erste Reihe, gezeichnet wurden alle.
// Rundum in halben Grad merkt sich der Horizont, wie hoch die näheren Mauern reichen. Was überall darunter bleibt, wird nicht gezeichnet.
// Vorsichtig gerechnet: Ein Verdecker zählt nur mit seiner halben Höhe und ringsum WEG Meter schmaler (so weit läuft die Kamera bis zur nächsten Auswahl), das Verdeckte mit seinem ganzen Kasten.

/** Ein Bau: Lage und Streckung als 4x4-Matrix (spaltenweise), dazu die Maße des Modells in Metern. fest: ringsum geschlossen, er darf andere verdecken */
export type Kasten = { m: ArrayLike<number>; b: number; t: number; h: number; fest: boolean };
/** So weit läuft die Kamera, ehe neu ausgewählt wird (worldmark.ts, update) */
export const WEG = 4;
const FELDER = 720, /** näher heran zählt niemand als Verdecker: dort ändert ein Schritt zu viel */ NAH = 25, JE = FELDER / (2 * Math.PI);
/** Geschlossene Hallen und Reihen. Türme, Tore und Tempel mit offenen Säulen gehören nicht dazu */
export const istFest = (typ: string) => typ.startsWith('palast_china');

/** Winkelbereich und Abstände der vier Ecken von (x, z) aus gesehen. null: die Kamera steht darin oder zu dicht davor */
function blick(k: Kasten, x: number, z: number, rand: number) {
  const m = k.m, sx = Math.hypot(m[0], m[2]), sz = Math.hypot(m[8], m[10]), a = k.b / 2 * sx + rand, c = k.t / 2 * sz + rand; if (a <= 0 || c <= 0) return null;
  const ux = m[0] / sx * a, uz = m[2] / sx * a, vx = m[8] / sz * c, vz = m[10] / sz * c, dx = m[12] - x, dz = m[14] - z; if (Math.abs(dx * ux + dz * uz) < a * a && Math.abs(dx * vx + dz * vz) < c * c) return null;
  const mitte = Math.atan2(dz, dx); let lo = 0, hi = 0, nah = Infinity, weit = 0;
  for (const [p, q] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const ex = dx + ux * p + vx * q, ez = dz + uz * p + vz * q, d = Math.hypot(ex, ez); let w = Math.atan2(ez, ex) - mitte; w -= Math.round(w / (2 * Math.PI)) * 2 * Math.PI; lo = Math.min(lo, w); hi = Math.max(hi, w); nah = Math.min(nah, d); weit = Math.max(weit, d); }
  /* Die nächste Stelle kann mitten auf einer Seite liegen */ const la = Math.max(0, Math.abs((dx * ux + dz * uz) / a) - a), lc = Math.max(0, Math.abs((dx * vx + dz * vz) / c) - c); nah = Math.min(nah, Math.hypot(la, lc));
  return { ab: mitte + lo, bis: mitte + hi, nah, weit };
}
/** Je Bau 1, wenn ihn von (x, y, z) aus nähere Bauten ganz verdecken. Weiter als grenze wird nicht gerechnet */
export function verdeckt(l: readonly Kasten[], x: number, y: number, z: number, grenze = Infinity): Uint8Array {
  const aus = new Uint8Array(l.length), hoch = new Float64Array(FELDER).fill(-Infinity), wer: { ab: number; bis: number; d: number; s: number }[] = [], ziel: { i: number; ab: number; bis: number; d: number; s: number }[] = [];
  l.forEach((k, i) => { if (Math.hypot(k.m[12] - x, k.m[14] - z) > grenze) return; const g = blick(k, x, z, 1.5 /* Stufen und Dachrand */), H = k.m[13] + k.h * k.m[5] - y; if (g && g.nah > NAH) ziel.push({ i, ab: g.ab, bis: g.bis, d: g.nah, s: Math.max(H / g.nah, H / g.weit) });
    if (!k.fest) return; const v = blick(k, x, z, -WEG), h = k.m[13] + k.h * k.m[5] * .5 - y; if (v && v.nah > NAH) wer.push({ ab: v.ab, bis: v.bis, d: v.weit, s: Math.min(h / v.nah, h / v.weit) }); });
  wer.sort((p, q) => p.d - q.d); ziel.sort((p, q) => p.d - q.d); let n = 0; const feld = (i: number) => ((i % FELDER) + FELDER) % FELDER;
  for (const t of ziel) { for (; n < wer.length && wer[n].d < t.d; n++) for (let i = Math.ceil(wer[n].ab * JE), e = Math.floor(wer[n].bis * JE) - 1; i <= e; i++) { const f = feld(i); if (hoch[f] < wer[n].s) hoch[f] = wer[n].s; }
    let frei = false; for (let i = Math.floor(t.ab * JE), e = Math.floor(t.bis * JE); i <= e && !frei; i++) frei = hoch[feld(i)] <= t.s; if (!frei) aus[t.i] = 1; }
  return aus;
}

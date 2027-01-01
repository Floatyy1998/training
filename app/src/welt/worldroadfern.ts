// Hilfen des Straßenbauers (worldroads.ts), auf Tempo gebaut: wachsende Zahlenfelder statt Listen, die den Speicher vollschreiben, und das Sichtfeld der Strecke.
// Nur Typen aus worldroads.ts, damit sich die beiden Dateien nicht gegenseitig laden
import type { Kind, RoutePath, Sheet, Terrain } from './worldroads.ts';

/** Zahlenfeld, das mitwächst. d ist größer als length, gültig sind nur die ersten length Werte */
export class Zahlen {
  d: Float32Array; length = 0;
  constructor(platz = 3072) { this.d = new Float32Array(platz); }
  platz(n: number) { if (this.length + n > this.d.length) { const o = this.d; this.d = new Float32Array(Math.max(o.length * 2, this.length + n)); this.d.set(o); } }
  p2(a: number, b: number) { if (this.length + 2 > this.d.length) this.platz(2); const d = this.d, n = this.length; d[n] = a; d[n + 1] = b; this.length = n + 2; }
  p3(a: number, b: number, c: number) { if (this.length + 3 > this.d.length) this.platz(3); const d = this.d, n = this.length; d[n] = a; d[n + 1] = b; d[n + 2] = c; this.length = n + 3; }
  p4(a: number, b: number, c: number, e: number) { if (this.length + 4 > this.d.length) this.platz(4); const d = this.d, n = this.length; d[n] = a; d[n + 1] = b; d[n + 2] = c; d[n + 3] = e; this.length = n + 4; }
  push(...v: number[]) { this.platz(v.length); for (const x of v) this.d[this.length++] = x; }
  fertig() { return this.d.slice(0, this.length); }
}
/** Dasselbe für Eckennummern */
export class Nummern {
  d = new Uint32Array(3072); length = 0;
  p3(a: number, b: number, c: number) { if (this.length + 3 > this.d.length) { const o = this.d; this.d = new Uint32Array(o.length * 2); this.d.set(o); } const d = this.d, n = this.length; d[n] = a; d[n + 1] = b; d[n + 2] = c; this.length = n + 3; }
  push(...v: number[]) { for (let i = 0; i + 2 < v.length; i += 3) this.p3(v[i], v[i + 1], v[i + 2]); }
  fertig() { return this.d.slice(0, this.length); }
}
/** Flächen eines Belags im Bau */
export class Buf {
  pos = new Zahlen(); norm = new Zahlen(); uv = new Zahlen(2048); road = new Zahlen(4096); col = new Zahlen(); idx = new Nummern(); mat: number; kind: Kind;
  constructor(mat: number, kind: Kind) { this.mat = mat; this.kind = kind; }
  sheet(): Sheet { return { mat: this.mat, kind: this.kind, pos: this.pos.fertig(), norm: this.norm.fertig(), uv: this.uv.fertig(), road: this.road.fertig(), col: this.col.fertig(), idx: this.idx.fertig() }; }
}

/** Was sieht man von der Strecke aus? Aus Punkten auf der Strecke gehen Strahlen in alle Richtungen, Häuser und Hügel halten sie auf. Straßen dahinter braucht niemand zu bauen, dort genügt das Bodenbild.
 *  Gibt eine Abfrage zurück, null wo es keine Häuser gibt (dann ist alles zu sehen). Häuser gelten als mindestens 5 m hoch, das Auge steht 4 m über der Strecke: im Zweifel ist etwas zu sehen */
export function sichtfeld(haus: ArrayLike<number>[] | undefined, P: RoutePath | null, T: Terrain, weit: number): ((x: number, z: number) => boolean) | null {
  if (!P || !haus || haus.length < 12) return null;
  const C = 3, n = T.n, row = (n + 1) * 3, x0 = T.pos[0], z0 = T.pos[2], x1 = T.pos[n * 3], z1 = T.pos[n * row + 2], w = Math.ceil((x1 - x0) / C), h = Math.ceil((z1 - z0) / C), zu = new Uint8Array(w * h);
  for (const r of haus) { const m = r.length; if (m < 6) continue; let a = Infinity, b = -Infinity; for (let i = 1; i < m; i += 2) { a = Math.min(a, r[i]); b = Math.max(b, r[i]); }
    for (let v = Math.max(0, Math.floor((a - z0) / C)); v <= Math.min(h - 1, Math.floor((b - z0) / C)); v++) { const z = z0 + (v + .5) * C, quer: number[] = []; for (let i = 0, j = m - 2; i < m; j = i, i += 2) if ((r[i + 1] > z) !== (r[j + 1] > z)) quer.push(r[i] + (r[j] - r[i]) * (z - r[i + 1]) / (r[j + 1] - r[i + 1])); if (quer.length > 2) quer.sort((p, q) => p - q); else if (quer.length === 2 && quer[0] > quer[1]) quer.reverse(); for (let q = 0; q + 1 < quer.length; q += 2) for (let u = Math.max(0, Math.ceil((quer[q] - x0) / C - .5)); u <= Math.min(w - 1, Math.floor((quer[q + 1] - x0) / C - .5)); u++) zu[v * w + u] = 1; } }
  /* Höhen in 12-m-Feldern, für die Strahlen genau genug */ const G = 12, gw = Math.ceil((x1 - x0) / G), gh = Math.ceil((z1 - z0) / G), hoch = new Float32Array(gw * gh); for (let v = 0; v < gh; v++) for (let u = 0; u < gw; u++) hoch[v * gw + u] = T.pos[Math.min(n, Math.round((v + .5) * G / (z1 - z0) * n)) * row + Math.min(n, Math.round((u + .5) * G / (x1 - x0) * n)) * 3 + 1];
  const S = 9, sw = Math.ceil((x1 - x0) / S) + 2, sh = Math.ceil((z1 - z0) / S) + 2, da = new Uint8Array(sw * sh), RAYS = 120, cx = new Float64Array(RAYS), cz = new Float64Array(RAYS); for (let k = 0; k < RAYS; k++) { cx[k] = Math.cos(k * 2 * Math.PI / RAYS) * C; cz[k] = Math.sin(k * 2 * Math.PI / RAYS) * C; }
  const lang = Math.ceil(weit / C), je = Math.max(1, Math.round(20 / P.step));
  for (let i = 0; i < P.n; i += je) { const px = P.x[i], pz = P.z[i]; if (px < x0 - weit || px > x1 + weit || pz < z0 - weit || pz > z1 + weit) continue; const auge = P.y[i] + 4;
    for (let k = 0; k < RAYS; k++) { let x = px - x0, z = pz - z0, steil = -Infinity; const ex = cx[k], ez = cz[k]; for (let q = 1; q <= lang; q++) { x += ex; z += ez; const u = Math.floor(x / C), v = Math.floor(z / C); if (u < 0 || v < 0 || u >= w || v >= h) { if (u < 0 && ex <= 0 || v < 0 && ez <= 0 || u >= w && ex >= 0 || v >= h && ez >= 0) break; continue; }
      const y = hoch[Math.floor(z / G) * gw + Math.floor(x / G)] - auge, d = q * C; if (zu[v * w + u]) { const t = (y + 5) / d; if (t > steil) { steil = t; if (steil > .6) break; } continue; } if (y / d >= steil - .01) { da[(Math.floor(z / S) + 1) * sw + Math.floor(x / S) + 1] = 1; const t = (y - 1) / d; if (t > steil) steil = t; } } } }
  return (x, z) => { const u = Math.max(1, Math.min(sw - 2, Math.floor((x - x0) / S) + 1)), v = Math.max(1, Math.min(sh - 2, Math.floor((z - z0) / S) + 1)); for (let b = v - 1; b <= v + 1; b++) for (let a = u - 1; a <= u + 1; a++) if (da[b * sw + a]) return true; return false; };
}
/** Entfernung jeder Zelle zur nächsten Zelle mit einem Streckenpunkt, in Metern: erst je Spalte, dann je Zeile (Parabeln), genau und in einem Rutsch */
export function entfernung(P: RoutePath, x0: number, z0: number, C: number, w: number, h: number): Float32Array {
  const INF = 1e9, f = new Float32Array(w * h).fill(INF), out = new Float32Array(w * h), m = Math.max(w, h), v = new Int32Array(m), g = new Float64Array(m + 1), a = new Float64Array(m); let any = false;
  for (let i = 0; i < P.n; i++) { const u = Math.floor((P.x[i] - x0) / C), t = Math.floor((P.z[i] - z0) / C); if (u >= 0 && t >= 0 && u < w && t < h) { f[t * w + u] = 0; any = true; } } if (!any) return f;
  /* je Spalte: Abstand in Zellen zur nächsten belegten */ for (let u = 0; u < w; u++) { let d = INF; for (let t = 0; t < h; t++) { d = f[t * w + u] === 0 ? 0 : d + 1; f[t * w + u] = Math.min(INF, d); } d = INF; for (let t = h - 1; t >= 0; t--) { d = f[t * w + u] === 0 ? 0 : d + 1; if (d < f[t * w + u]) f[t * w + u] = d; } }
  for (let t = 0; t < h; t++) { const o = t * w; let k = -1; for (let u = 0; u < w; u++) { const d = f[o + u]; if (d > 1e6) continue; a[u] = d * d; let s = -Infinity; while (k >= 0) { const q = v[k]; s = (a[u] + u * u - a[q] - q * q) / (2 * (u - q)); if (s > g[k]) break; k--; } v[++k] = u; g[k] = k ? s : -Infinity; g[k + 1] = Infinity; } if (k < 0) { out.fill(INF, o, o + w); continue; } let e = 0; for (let u = 0; u < w; u++) { while (e < k && g[e + 1] < u) e++; const q = u - v[e]; out[o + u] = Math.sqrt(q * q + a[v[e]]) * C; } }
  return out;
}

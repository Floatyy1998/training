// Die Strecke bleibt frei: Wo ein Bauwerk der Karte quer über ihr steht (Widerlager einer Unterführung, Brüstung einer Straßenbrücke, an der der Fußweg kreuzt),
// bekommt es eine Öffnung in Wegbreite. Sonst läuft die Figur durch die Wand, und die Kamera hinter ihr sieht nur Beton (tokio 4779, meguro 2703).
import type { Flat } from './worldmesh';
import type { Brueckenteile } from './worldbridgebau';
import type { Path } from './worldgeo';

/** Halbe Breite der Öffnung, ab welcher Höhe über dem Weg sie beginnt und wo sie endet */ const HALB = 1.5, UNTEN = .12, OBEN = 2.9, /** So weit zeigt eine Fläche zum Weg hin, dass sie quer steht. Brüstungen neben dem Weg zeigen zur Seite */ QUER = .4;
type Stueck = { x: number; y: number; z: number; /** Richtung des Wegs */ tx: number; tz: number; lang: number; steig: number };
const ZELLE = 6, key = (a: number, b: number) => a * 73856093 ^ b * 19349663;

/** Schneidet die Öffnungen in d. Ohne Wand über dem Weg bleibt alles, wie es ist */
export function streckeFrei<T extends Brueckenteile>(d: T, P: Path | null | undefined): T {
  if (!P) return d; const kasten = [1e9, 1e9, -1e9, -1e9], dazu = (x: number, z: number) => { if (x < kasten[0]) kasten[0] = x; if (z < kasten[1]) kasten[1] = z; if (x > kasten[2]) kasten[2] = x; if (z > kasten[3]) kasten[3] = z; };
  for (const { f } of d.teile) for (let i = 0; i < f.pos.length; i += 3) dazu(f.pos[i], f.pos[i + 2]); for (const q of d.saetze) if (q.lage.length % 7 === 0) for (let i = 0; i < q.lage.length; i += 7) dazu(q.lage[i], q.lage[i + 2]);
  const feld = new Map<number, Stueck[]>(); let da = false;
  for (let i = 0; i + 1 < P.n; i++) { if (P.x[i] < kasten[0] - 10 || P.x[i] > kasten[2] + 10 || P.z[i] < kasten[1] - 10 || P.z[i] > kasten[3] + 10) continue; const dx = P.x[i + 1] - P.x[i], dz = P.z[i + 1] - P.z[i], l = Math.hypot(dx, dz); if (l < .05) continue; const s: Stueck = { x: P.x[i], y: P.y[i], z: P.z[i], tx: dx / l, tz: dz / l, lang: l, steig: (P.y[i + 1] - P.y[i]) / l }; da = true;
    for (let a = Math.floor((Math.min(P.x[i], P.x[i + 1]) - HALB) / ZELLE); a <= Math.floor((Math.max(P.x[i], P.x[i + 1]) + HALB) / ZELLE); a++) for (let b = Math.floor((Math.min(P.z[i], P.z[i + 1]) - HALB) / ZELLE); b <= Math.floor((Math.max(P.z[i], P.z[i + 1]) + HALB) / ZELLE); b++) { const k = key(a, b), q = feld.get(k); if (q) q.push(s); else feld.set(k, [s]); } }
  if (!da) return d;
  const nahe = (x0: number, z0: number, x1: number, z1: number) => { const aus = new Set<Stueck>(); if ((x1 - x0) * (z1 - z0) > 250000) return aus; for (let a = Math.floor(x0 / ZELLE); a <= Math.floor(x1 / ZELLE); a++) for (let b = Math.floor(z0 / ZELLE); b <= Math.floor(z1 / ZELLE); b++) for (const s of feld.get(key(a, b)) ?? []) aus.add(s); return aus; };
  for (const t of d.teile) { const n = schneide(t.f, nahe); if (n) { d.tris += n.f.idx.length / 3 - t.f.idx.length / 3; t.f = n.f; } }
  for (const q of d.saetze) { const L = q.lage, n = 7; if (q.form === 'strahl' || L.length % n) continue; const neu: number[] = []; for (let i = 0; i < L.length; i += n) { const x = L[i], y = L[i + 1], z = L[i + 2], ux = Math.cos(L[i + 3]), uz = -Math.sin(L[i + 3]); let weg = false; for (const s of nahe(x - 1.5, z - 1.5, x + 1.5, z + 1.5)) { const a = (x - s.x) * s.tx + (z - s.z) * s.tz, v = Math.abs((z - s.z) * s.tx - (x - s.x) * s.tz), h = y - s.y - s.steig * a; if (a < -.6 || a > s.lang + .6 || v > HALB + .4 || h < -1 || h > 2.4 || Math.abs(ux * s.tz - uz * s.tx) < .5) continue; weg = true; break; } if (!weg) for (let k = 0; k < n; k++) neu.push(L[i + k]); } if (neu.length < L.length) q.lage = Float32Array.from(neu); }
  return d;
}

/** Ein Eckpunkt mit allem, was an ihm hängt: Ort, Normale, Bild, Farbe */ type Ecke = number[];
function schneide(f: Flat, nahe: (x0: number, z0: number, x1: number, z1: number) => Set<Stueck>): { f: Flat } | null {
  const { pos, norm, uv, col, idx } = f, weg = new Set<number>(), neu: Ecke[] = []; let zahl = 0;
  const ecke = (i: number): Ecke => [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], norm[i * 3], norm[i * 3 + 1], norm[i * 3 + 2], uv[i * 2], uv[i * 2 + 1], col[i * 3], col[i * 3 + 1], col[i * 3 + 2]];
  for (let q = 0; q < idx.length; q += 3) { const A = idx[q] * 3, B = idx[q + 1] * 3, C = idx[q + 2] * 3, l = nahe(Math.min(pos[A], pos[B], pos[C]), Math.min(pos[A + 2], pos[B + 2], pos[C + 2]), Math.max(pos[A], pos[B], pos[C]), Math.max(pos[A + 2], pos[B + 2], pos[C + 2])); if (!l.size) continue;
    const ax = pos[B] - pos[A], ay = pos[B + 1] - pos[A + 1], az = pos[B + 2] - pos[A + 2], bx = pos[C] - pos[A], by = pos[C + 1] - pos[A + 1], bz = pos[C + 2] - pos[A + 2], nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, nl = Math.hypot(nx, ny, nz); if (nl < 1e-9) continue;
    let rest: Ecke[][] = [[ecke(idx[q]), ecke(idx[q + 1]), ecke(idx[q + 2])]], traf = false;
    for (const s of l) { if (Math.abs(nx * s.tx + nz * s.tz) / nl < QUER) continue; const aus: Ecke[][] = []; for (const v of rest) { const r = ohneKasten(v, s); if (r) { traf = true; aus.push(...r); } else aus.push(v); } rest = aus; }
    if (!traf) continue; weg.add(q); zahl++; for (const v of rest) for (let k = 1; k + 1 < v.length; k++) neu.push(v[0], v[k], v[k + 1]); }
  if (!zahl) return null;
  const n0 = pos.length / 3, N = n0 + neu.length, g: Flat = { pos: new Float32Array(N * 3), norm: new Float32Array(N * 3), uv: new Float32Array(N * 2), col: new Float32Array(N * 3), idx: new Uint32Array(idx.length - weg.size * 3 + neu.length) }; g.pos.set(pos); g.norm.set(norm); g.uv.set(uv); g.col.set(col);
  neu.forEach((e, i) => { const k = n0 + i; for (let c = 0; c < 3; c++) { g.pos[k * 3 + c] = e[c]; g.norm[k * 3 + c] = e[3 + c]; g.col[k * 3 + c] = e[8 + c]; } g.uv[k * 2] = e[6]; g.uv[k * 2 + 1] = e[7]; });
  let o = 0; for (let q = 0; q < idx.length; q += 3) if (!weg.has(q)) { g.idx[o++] = idx[q]; g.idx[o++] = idx[q + 1]; g.idx[o++] = idx[q + 2]; } for (let i = 0; i < neu.length; i++) g.idx[o++] = n0 + i;
  return { f: g };
}
/** Was von einem Vieleck außerhalb der Öffnung bleibt. null: Es berührt sie nicht */
function ohneKasten(v: Ecke[], s: Stueck): Ecke[][] | null {
  /* Abstand zu den sechs Seiten der Öffnung, innen positiv. Die Stücke des Wegs überlappen sich ein wenig, damit an Knicken nichts stehen bleibt */
  const seiten = [(e: Ecke) => HALB - ((e[2] - s.z) * s.tx - (e[0] - s.x) * s.tz), (e: Ecke) => HALB + ((e[2] - s.z) * s.tx - (e[0] - s.x) * s.tz), (e: Ecke) => e[1] - hoehe(e) - UNTEN, (e: Ecke) => OBEN - (e[1] - hoehe(e)), (e: Ecke) => (e[0] - s.x) * s.tx + (e[2] - s.z) * s.tz + .3, (e: Ecke) => s.lang + .3 - ((e[0] - s.x) * s.tx + (e[2] - s.z) * s.tz)];
  function hoehe(e: Ecke) { return s.y + s.steig * ((e[0] - s.x) * s.tx + (e[2] - s.z) * s.tz); }
  const aus: Ecke[][] = []; let drin = v; for (const f of seiten) { const w = drin.map(f); if (w.every(q => q <= 1e-4)) return null; if (w.every(q => q >= -1e-4)) continue; const a: Ecke[] = [], b: Ecke[] = []; for (let i = 0; i < drin.length; i++) { const k = (i + 1) % drin.length, p = drin[i], q = drin[k], x = w[i], y = w[k]; if (x >= 0) a.push(p); if (x <= 0) b.push(p); if (x > 0 && y < 0 || x < 0 && y > 0) { const t = x / (x - y), m = p.map((c, j) => c + (q[j] - c) * t); a.push(m); b.push(m); } } if (b.length > 2) aus.push(b); drin = a; if (drin.length < 3) return null; }
  return aus;
}
/** Wo die Strecke dicht an sich selbst vorbeiläuft, legte sich der Randstreifen des einen Stücks über den Weg des anderen, und die Figur steckte bis zum Schienbein im Gras (diamondhead 1130).
 *  Antwort: Platz neben dem Weg je Punkt, links und rechts, in Metern, bis zum Weg des anderen Stücks; 99, wo keines ist. Hin und zurück auf derselben Linie zählt nicht */
export function randNeben(P: Path, half: number, breit: number): Float32Array {
  const aus = new Float32Array(P.n * 2).fill(99), weit = 2 * half + breit, C = weit, feld = new Map<number, number[]>(), fern = Math.max(8, Math.ceil(25 / P.step)); for (let i = 0; i < P.n; i++) { const k = key(Math.floor(P.x[i] / C), Math.floor(P.z[i] / C)), q = feld.get(k); if (q) q.push(i); else feld.set(k, [i]); }
  for (let i = 0; i < P.n; i++) { const u = Math.max(0, i - 1), v = Math.min(P.n - 1, i + 1), hx = P.x[v] - P.x[u], hz = P.z[v] - P.z[u], l = Math.hypot(hx, hz) || 1, a = Math.floor(P.x[i] / C), b = Math.floor(P.z[i] / C);
    for (let s = -1; s <= 1; s++) for (let t = -1; t <= 1; t++) for (const j of feld.get(key(a + s, b + t)) ?? []) { if (Math.abs(j - i) < fern) continue; const dx = P.x[j] - P.x[i], dz = P.z[j] - P.z[i], quer = (dz * hx - dx * hz) / l, laengs = Math.abs(dx * hx + dz * hz) / l; if (laengs > P.step * .75 || Math.abs(quer) < 1 || Math.abs(quer) > weit) continue; const k = i * 2 + (quer > 0 ? 1 : 0), platz = Math.max(.15, Math.abs(quer) - 2 * half - .1); if (platz < aus[k]) aus[k] = platz; } }
  /* In der engen Kurve liegt nicht jedem Punkt einer genau gegenüber: Die Nachbarn gelten mit */ return aus.map((w, k) => Math.min(w, aus[k - 2] ?? 99, aus[k + 2] ?? 99));
}

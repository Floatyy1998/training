// Leine: ein hängendes Seil zwischen zwei festen Enden (Hand oder Federarm und Halsband oder Halfter). Reine Rechnung (Seil) und Zeichnung (leine)
// Gerechnet wird im bewegten Raum der Person: Die Punkte wandern mit ihr mit, darum zerrt auch schnelles Fahren nicht am Seil, nur der Fahrtwind drückt es nach hinten
import { BufferAttribute, BufferGeometry, Color, Mesh, MeshStandardMaterial, Vector3 } from 'three';

/** Halbraum: Das Seil bleibt dort, wo x·nx + z·nz mindestens d ist */
export type Wand = { nx: number; nz: number; d: number };
/** Körperteil als Strecke mit Dicke. Das Seil bleibt draußen */
export type Kapsel = { a: Vector3; b: Vector3; r: number };
const klemm = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x;

/** Abstand eines Punktes zur Mittellinie einer Kapsel, Fußpunkt in f */
export function lotAuf(k: Kapsel, x: number, y: number, z: number, f: Vector3): number {
  const dx = k.b.x - k.a.x, dy = k.b.y - k.a.y, dz = k.b.z - k.a.z, l = dx * dx + dy * dy + dz * dz, u = l > 1e-9 ? klemm(((x - k.a.x) * dx + (y - k.a.y) * dy + (z - k.a.z) * dz) / l, 0, 1) : 0;
  f.set(k.a.x + dx * u, k.a.y + dy * u, k.a.z + dz * u); return Math.hypot(x - f.x, y - f.y, z - f.z);
}

export class Seil {
  readonly p: Float32Array; private q: Float32Array; private neu = true; private rest = 0; private f = new Vector3();
  /** Länge, die gerade ausgegeben ist */ lang = 0;
  readonly n: number;
  constructor(n = 16) { this.n = n; this.p = new Float32Array(n * 3); this.q = new Float32Array(n * 3); }
  /** Beim nächsten Schritt neu aufhängen (nach einem Sprung) */ loslassen() { this.neu = true; }
  /** Ganzes Seil verschieben, wenn sich die Person bewegt */
  schieben(x: number, y: number, z: number) { for (let i = 0; i < this.n * 3; i += 3) { this.p[i] += x; this.p[i + 1] += y; this.p[i + 2] += z; this.q[i] += x; this.q[i + 1] += y; this.q[i + 2] += z; } }
  private haengen(a: Vector3, b: Vector3, lang: number, boden: number) { // Startform: Parabel mit ungefähr der richtigen Länge
    const c = a.distanceTo(b), tief = Math.sqrt(Math.max(0, lang * lang - c * c) * .375); for (let i = 0; i < this.n; i++) { const u = i / (this.n - 1), j = i * 3; this.p[j] = a.x + (b.x - a.x) * u; this.p[j + 1] = Math.max(boden + .02, a.y + (b.y - a.y) * u - 4 * tief * u * (1 - u)); this.p[j + 2] = a.z + (b.z - a.z) * u; } this.q.set(this.p); }
  /** a: Hand, b: Halsband. wind: Druck nach hinten in m/s² (x, z). wand: dahinter darf das Seil nicht geraten, z. B. hinter die Vorderbeine. boden: Höhe des Bodens. frei: so viele Punkte am Ende b dürfen den Körper berühren, an dem das Seil festgemacht ist */
  schritt(dt: number, a: Vector3, b: Vector3, lang: number, boden: number, kapseln: readonly Kapsel[], windX = 0, windZ = 0, wand: Wand | null = null) {
    const n = this.n, p = this.p, q = this.q, e = (n - 1) * 3; this.lang = Math.max(lang, a.distanceTo(b) * 1.004); let mal = 1;
    if (this.neu) { this.haengen(a, b, this.lang, boden); this.neu = false; this.rest = 0; mal = 60; }
    /* 120 Teilschritte je Sekunde: Bei 60 Bildern sind das immer genau zwei je Bild. Mit 90 wechselten ein und zwei Schritte ab, und der Strick ruckte im Takt */ const H = 1 / 120, VMAX = 3.3 * H; let zeit = this.rest + (mal > 1 ? H * mal : Math.min(dt, .1)); const s = this.lang / (n - 1), zaeh = Math.exp(-2.6 * H);
    // Die Enden wandern über die Teilschritte hinweg gleichmäßig zum Ziel
    const ax = p[0], ay = p[1], az = p[2], bx = p[e], by = p[e + 1], bz = p[e + 2], teile = Math.max(1, Math.floor(zeit / H + 1e-4)); let t = 0;
    while (zeit >= H - 1e-7) {
      zeit -= H; t++; const w = Math.min(1, t / teile);
      for (let i = 3; i < e; i += 3) { const vx = klemm((p[i] - q[i]) * zaeh, -VMAX, VMAX), vy = klemm((p[i + 1] - q[i + 1]) * zaeh, -VMAX, VMAX), vz = klemm((p[i + 2] - q[i + 2]) * zaeh, -VMAX, VMAX); q[i] = p[i]; q[i + 1] = p[i + 1]; q[i + 2] = p[i + 2]; p[i] += vx + windX * H * H; p[i + 1] += vy - 9.81 * H * H; p[i + 2] += vz + windZ * H * H; }
      p[0] = ax + (a.x - ax) * w; p[1] = ay + (a.y - ay) * w; p[2] = az + (a.z - az) * w; p[e] = bx + (b.x - bx) * w; p[e + 1] = by + (b.y - by) * w; p[e + 2] = bz + (b.z - bz) * w;
      for (let k = 0; k < 12; k++) {
        for (let i = 0; i < e; i += 3) { const j = i + 3, dx = p[j] - p[i], dy = p[j + 1] - p[i + 1], dz = p[j + 2] - p[i + 2], l = Math.hypot(dx, dy, dz) || 1e-6, wa = i ? 1 : 0, wb = j < e ? 1 : 0; if (!(wa + wb)) continue; const c = (l - s) / l / (wa + wb); p[i] += dx * c * wa; p[i + 1] += dy * c * wa; p[i + 2] += dz * c * wa; p[j] -= dx * c * wb; p[j + 1] -= dy * c * wb; p[j + 2] -= dz * c * wb; }
        if (k % 3 === 2) for (let i = 3; i < e; i += 3) { if (p[i + 1] < boden + .015) { p[i + 1] = boden + .015; q[i] += (p[i] - q[i]) * .3; q[i + 2] += (p[i + 2] - q[i + 2]) * .3; } for (const c of kapseln) { const d = lotAuf(c, p[i], p[i + 1], p[i + 2], this.f), r = c.r + .012; if (d < r && d > 1e-5) { const m = (r - d) / d; p[i] += (p[i] - this.f.x) * m; p[i + 1] += (p[i + 1] - this.f.y) * m; p[i + 2] += (p[i + 2] - this.f.z) * m; } } }
        if (wand) for (let i = 3; i < e; i += 3) { const m = wand.d - p[i] * wand.nx - p[i + 2] * wand.nz; if (m > 0) { p[i] += wand.nx * m; p[i + 2] += wand.nz * m; } }
        // Auch zwischen den Punkten: Liegt die Mitte eines Stücks im Körper, weichen beide Enden aus
        if (k % 3 === 2) for (let i = 0; i < e; i += 3) { const j = i + 3, x = (p[i] + p[j]) / 2, y = (p[i + 1] + p[j + 1]) / 2, z = (p[i + 2] + p[j + 2]) / 2; for (const c of kapseln) { const d = lotAuf(c, x, y, z, this.f), r = c.r + .012; if (d < r && d > 1e-5) { const m = (r - d) / d, wa = i ? 1 : 0, wb = j < e ? 1 : 0; if (wa) { p[i] += (x - this.f.x) * m; p[i + 1] += (y - this.f.y) * m; p[i + 2] += (z - this.f.z) * m; } if (wb) { p[j] += (x - this.f.x) * m; p[j + 1] += (y - this.f.y) * m; p[j + 2] += (z - this.f.z) * m; } } } }
      }
    }
    this.rest = zeit; p[0] = a.x; p[1] = a.y; p[2] = a.z; p[e] = b.x; p[e + 1] = b.y; p[e + 2] = b.z;
  }
  /** Wie tief das Seil höchstens in einem Körperteil steckt (m), ohne die letzten `aus` Meter am Halsband und an der Hand. Nur zum Prüfen */
  tiefe(kapseln: readonly Kapsel[], ausA = .06, ausB = .1): number {
    let t = 0; const n = this.n, p = this.p, e = (n - 1) * 3; for (let i = 0; i < e; i += 3) for (let u = 0; u < 1; u += .25) { const x = p[i] + (p[i + 3] - p[i]) * u, y = p[i + 1] + (p[i + 4] - p[i + 1]) * u, z = p[i + 2] + (p[i + 5] - p[i + 2]) * u; if (Math.hypot(x - p[0], y - p[1], z - p[2]) < ausA || Math.hypot(x - p[e], y - p[e + 1], z - p[e + 2]) < ausB) continue; for (const c of kapseln) t = Math.max(t, c.r - lotAuf(c, x, y, z, this.f)); } return t; }
}

// ---------- Zeichnung ----------
export type Leine = { mesh: Mesh; /** Aus den Punkten des Seils neu formen. quer: Richtung der breiten Seite am Anfang */ zeichnen(s: { p: Float32Array }, quer?: Vector3): void; farbe(c: string): void; dispose(): void };
/** r1: halbe Breite, r2: halbe Dicke in m (Band: 0,009 und 0,002, Strick: beide gleich). In der Ferne wird die Leine nie dünner als gut ein halber Bildpunkt, sonst flimmert sie */
export function leine(farbe: string, r1 = .009, r2 = .0025, n = 16, fein = 2, ecken = 6): Leine {
  const ringe = (n - 1) * fein + 1, m = ringe * ecken, pos = new BufferAttribute(new Float32Array(m * 3), 3), nor = new BufferAttribute(new Float32Array(m * 3), 3), idx = new Uint16Array((ringe - 1) * ecken * 6), g = new BufferGeometry(); let k = 0;
  for (let i = 0; i < ringe - 1; i++) for (let j = 0; j < ecken; j++) { const a = i * ecken + j, b = i * ecken + (j + 1) % ecken, c = a + ecken, d = b + ecken; idx.set([a, b, c, b, d, c], k); k += 6; }
  g.setAttribute('position', pos); g.setAttribute('normal', nor); g.setIndex(new BufferAttribute(idx, 1));
  const mat = new MeshStandardMaterial({ color: farbe, roughness: .78 }); mat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n  transformed += normal * max(0., -(modelViewMatrix * vec4(position, 1.)).z * .00062 - ${Math.min(r1, r2).toFixed(4)});`); }; mat.customProgramCacheKey = () => 'leine' + Math.min(r1, r2);
  const mesh = new Mesh(g, mat); mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false; const P = new Vector3(), T = new Vector3(), S = new Vector3(), U = new Vector3();
  const an = (p: Float32Array, i: number, w: number, j: number) => { const e = (n - 1), a = p[Math.max(0, i - 1) * 3 + j], b = p[i * 3 + j], c = p[Math.min(e, i + 1) * 3 + j], d = p[Math.min(e, i + 2) * 3 + j], w2 = w * w, w3 = w2 * w; return .5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w2 + (3 * b - a - 3 * c + d) * w3); };
  return { mesh, farbe(c) { (mat.color as Color).set(c); }, dispose() { g.dispose(); mat.dispose(); mesh.removeFromParent(); },
    zeichnen(s, quer) {
      const p = s.p, P0 = pos.array as Float32Array, N0 = nor.array as Float32Array; S.set(1, 0, 0);
      for (let i = 0; i < ringe; i++) {
        const u = Math.min(i / fein, n - 1.0001), q = Math.floor(u), w = u - q; P.set(an(p, q, w, 0), an(p, q, w, 1), an(p, q, w, 2)); const v = Math.min(u + .25, n - 1.0001), q2 = Math.floor(v), u0 = Math.max(0, u - .25), q0 = Math.floor(u0); T.set(an(p, q2, v - q2, 0) - an(p, q0, u0 - q0, 0), an(p, q2, v - q2, 1) - an(p, q0, u0 - q0, 1), an(p, q2, v - q2, 2) - an(p, q0, u0 - q0, 2)).normalize();
        // Die breite Seite wird von Ring zu Ring mitgenommen, damit sich das Band nicht verdreht
        if (!i) { if (quer) S.copy(quer); else S.set(-T.z, 0, T.x); if (S.lengthSq() < 1e-4) S.set(1, 0, 0); } S.addScaledVector(T, -S.dot(T)); if (S.lengthSq() < 1e-6) S.set(1, 0, 0).addScaledVector(T, -T.x); S.normalize(); U.crossVectors(T, S);
        for (let j = 0; j < ecken; j++) { const a = j / ecken * Math.PI * 2, c = Math.cos(a), d = Math.sin(a), k0 = (i * ecken + j) * 3; P0[k0] = P.x + S.x * c * r1 + U.x * d * r2; P0[k0 + 1] = P.y + S.y * c * r1 + U.y * d * r2; P0[k0 + 2] = P.z + S.z * c * r1 + U.z * d * r2; const nx = c / r1, ny = d / r2, l = Math.hypot(nx, ny); N0[k0] = (S.x * nx + U.x * ny) / l; N0[k0 + 1] = (S.y * nx + U.y * ny) / l; N0[k0 + 2] = (S.z * nx + U.z * ny) / l; }
      }
      pos.needsUpdate = nor.needsUpdate = true;
    } };
}

// Bausteine der 3D-Welt: Flächen sammeln und daraus Körper bauen. Läuft im eigenen Faden und im Hauptteil, ohne Abhängigkeit von three
// Achsen der Welt: x nach Osten, y nach oben, z nach Süden. Längen in Metern, Farben als lineare RGB-Werte von 0 bis 1

export type V3 = [number, number, number];
export type Flat = { pos: Float32Array; norm: Float32Array; uv: Float32Array; col: Float32Array; idx: Uint32Array };
export type Builder = {
  /** Fläche aus drei oder mehr Ecken (gewölbt nach außen). hint zeigt grob nach außen, danach richten sich Normale und Drehsinn. Ohne uvs: Bildlage aus den Metern, wenn der Baustein einen Maßstab hat */
  face: (p: V3[], hint: V3, c: number[], uvs?: [number, number][]) => void;
  pos: number[]; norm: number[]; uv: number[]; col: number[]; idx: number[]; flat: () => Flat;
};

export const lin = (c: number) => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
/** Farbe aus '#rrggbb' als lineare Werte */
export const rgb = (hex: string): V3 => [1, 3, 5].map(i => lin(parseInt(hex.slice(i, i + 2), 16) / 255)) as V3;
/** Farbe heller oder dunkler */
export const tone = (c: number[], k: number): V3 => [c[0] * k, c[1] * k, c[2] * k];

/** scale: Meter je Wiederholung des Fotos auf dem Material. 0: jede Fläche ohne uvs bekommt die feste Stelle (.01, .01) */
export function builder(scale = 0): Builder {
  const pos: number[] = [], norm: number[] = [], uv: number[] = [], col: number[] = [], idx: number[] = [];
  const face = (p: V3[], hint: V3, c: number[], uvs?: [number, number][]) => {
    const [a, b] = p, d = p[p.length - 1], ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1, flip = nx * hint[0] + ny * hint[1] + nz * hint[2] < 0, s = flip ? -1 / l : 1 / l; nx *= s; ny *= s; nz *= s;
    // Bildlage aus den Metern: waagrecht entlang der Fläche, senkrecht nach oben, auf Dächern und Böden von oben gesehen
    let tx = 1, tz = 0, flatish = Math.abs(ny) > .92; if (!flatish) { const tl = Math.hypot(nx, nz) || 1; tx = -nz / tl; tz = nx / tl; }
    const bx = -ny * tz, by = nx * tz - nz * tx, bz = ny * tx, i = pos.length / 3;
    p.forEach((q, k) => { pos.push(q[0], q[1], q[2]); norm.push(nx, ny, nz); col.push(c[0], c[1], c[2]); if (uvs) uv.push(uvs[k][0], uvs[k][1]); else if (!scale) uv.push(.01, .01); else if (flatish) uv.push(q[0] / scale, q[2] / scale); else uv.push((q[0] * tx + q[2] * tz) / scale, (q[0] * bx + q[1] * by + q[2] * bz) / scale); });
    for (let k = 1; k < p.length - 1; k++) flip ? idx.push(i, i + k + 1, i + k) : idx.push(i, i + k, i + k + 1);
  };
  return { face, pos, norm, uv, col, idx, flat: (): Flat => ({ pos: Float32Array.from(pos), norm: Float32Array.from(norm), uv: Float32Array.from(uv), col: Float32Array.from(col), idx: Uint32Array.from(idx) }) };
}

/** Die Materialien der Welt. Farben der Ecken färben das Foto ein:
 * plaster Putz (Weiß etwa .85), brick Ziegel (1 ist die natürliche Farbe), concrete Beton (.5 bis 1), stone Naturstein in Blöcken (1 ist heller Sandstein),
 * roof Dachziegel (Farbe des Dachs, etwa rgb('#8a5a4a')), trim glatte Farbe ohne Foto für Holz, Lack und Zierrat, metal blankes oder lackiertes Metall, glass Fensterglas (.6 bis 1.1 grau) */
export type Kit = { plaster: Builder; trim: Builder; glass: Builder; concrete: Builder; brick: Builder; stone: Builder; roof: Builder; metal: Builder };
/** Meter je Wiederholung des Fotos, je Material */
export const SCALE = { plaster: 2.6, trim: 0, glass: 0, concrete: 4, brick: 2.6, stone: 5, roof: 2.4, metal: 0 } as const;
export const kit = (): Kit => ({ plaster: builder(SCALE.plaster), trim: builder(), glass: builder(), concrete: builder(SCALE.concrete), brick: builder(SCALE.brick), stone: builder(SCALE.stone), roof: builder(SCALE.roof), metal: builder() });

/** Ort und Richtung eines Bauwerks: Ursprung in der Welt, dazu die Richtung der eigenen x-Achse (Länge 1). Die eigene z-Achse steht quer dazu: (-uz, ux) */
export type Place = { x: number; y: number; z: number; ux: number; uz: number };
/** Ort aus einem Kurs in Grad: 0 heißt, die eigene x-Achse zeigt nach Norden, 90 nach Osten */
export const place = (x: number, y: number, z: number, deg = 90): Place => ({ x, y, z, ux: Math.sin(deg * Math.PI / 180), uz: -Math.cos(deg * Math.PI / 180) });
/** Eigene Koordinaten in die Welt */
export const at = (P: Place, lx: number, ly: number, lz: number): V3 => [P.x + lx * P.ux - lz * P.uz, P.y + ly, P.z + lx * P.uz + lz * P.ux];
const dir = (P: Place, lx: number, ly: number, lz: number): V3 => [lx * P.ux - lz * P.uz, ly, lx * P.uz + lz * P.ux];

/** Quader. Ohne Boden, wenn bottom false ist, ohne Deckel bei top false */
export function box(b: Builder, P: Place, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, c: number[], o: { top?: boolean; bottom?: boolean } = {}) {
  const q = (x: number, y: number, z: number) => at(P, x, y, z);
  b.face([q(x0, y0, z0), q(x1, y0, z0), q(x1, y1, z0), q(x0, y1, z0)], dir(P, 0, 0, -1), c); b.face([q(x0, y0, z1), q(x1, y0, z1), q(x1, y1, z1), q(x0, y1, z1)], dir(P, 0, 0, 1), c);
  b.face([q(x0, y0, z0), q(x0, y0, z1), q(x0, y1, z1), q(x0, y1, z0)], dir(P, -1, 0, 0), c); b.face([q(x1, y0, z0), q(x1, y0, z1), q(x1, y1, z1), q(x1, y1, z0)], dir(P, 1, 0, 0), c);
  if (o.top !== false) b.face([q(x0, y1, z0), q(x1, y1, z0), q(x1, y1, z1), q(x0, y1, z1)], [0, 1, 0], c); if (o.bottom) b.face([q(x0, y0, z0), q(x1, y0, z0), q(x1, y0, z1), q(x0, y0, z1)], [0, -1, 0], c);
}
/** Drehkörper um eine senkrechte Achse bei (cx, cz): Säule, Kuppel, Zwiebelturm, Kegel. prof: [Radius, Höhe] von unten nach oben, außen ist der größere Radius */
export function lathe(b: Builder, P: Place, cx: number, cz: number, prof: [number, number][], seg: number, c: number[], arc = 1, from = 0) {
  for (let k = 0; k < prof.length - 1; k++) { const [r0, y0] = prof[k], [r1, y1] = prof[k + 1], dy = y1 - y0, dr = r1 - r0; if (Math.abs(dy) < 1e-6 && Math.abs(dr) < 1e-6) continue;
    for (let s = 0; s < seg; s++) { const a0 = (from + s / seg * arc) * 2 * Math.PI, a1 = (from + (s + 1) / seg * arc) * 2 * Math.PI, am = (a0 + a1) / 2, p = (r: number, y: number, a: number) => at(P, cx + Math.cos(a) * r, y, cz + Math.sin(a) * r);
      const ring = [p(r0, y0, a0), p(r0, y0, a1), p(r1, y1, a1), p(r1, y1, a0)], pts = r1 < 1e-6 ? ring.slice(0, 3) : r0 < 1e-6 ? [ring[0], ring[2], ring[3]] : ring;
      b.face(pts, dir(P, Math.cos(am) * dy, -dr, Math.sin(am) * dy), c); } }
}
/** Säule oder Kegelstumpf mit Deckel */
export function cyl(b: Builder, P: Place, cx: number, cz: number, y0: number, y1: number, r0: number, r1: number, seg: number, c: number[]) { lathe(b, P, cx, cz, r1 > 1e-6 ? [[r0, y0], [r1, y1], [0, y1]] : [[r0, y0], [0, y1]], seg, c); }
/** Säule über einem beliebigen Grundriss (eigene x und z), mit Deckel. Der Grundriss darf Ecken nach innen haben, der Deckel dann nicht: dafür cap false und selbst decken */
export function extrude(b: Builder, P: Place, ring: [number, number][], y0: number, y1: number, c: number[], cap = true) {
  let ar = 0, mx = 0, mz = 0; for (let i = 0; i < ring.length; i++) { const p = ring[i], q = ring[(i + 1) % ring.length]; ar += p[0] * q[1] - q[0] * p[1]; mx += p[0] / ring.length; mz += p[1] / ring.length; } const sg = ar > 0 ? 1 : -1;
  for (let i = 0; i < ring.length; i++) { const p = ring[i], q = ring[(i + 1) % ring.length]; b.face([at(P, p[0], y0, p[1]), at(P, q[0], y0, q[1]), at(P, q[0], y1, q[1]), at(P, p[0], y1, p[1])], dir(P, (q[1] - p[1]) * sg, 0, -(q[0] - p[0]) * sg), c); }
  if (cap) b.face(ring.map(p => at(P, p[0], y1, p[1])), [0, 1, 0], c); void mx; void mz;
}
/** Balken mit rechteckigem Querschnitt zwischen zwei Punkten der Welt: für Geländer, Seile, Fachwerk. w quer, h hoch */
export function beam(b: Builder, a: V3, e: V3, w: number, h: number, c: number[]) {
  const dx = e[0] - a[0], dy = e[1] - a[1], dz = e[2] - a[2], l = Math.hypot(dx, dy, dz); if (l < 1e-6) return; const fx = dx / l, fy = dy / l, fz = dz / l;
  // quer: waagrecht und senkrecht zum Balken. Steht er fast senkrecht, nimmt die x-Achse diese Rolle
  let sx = -fz, sy = 0, sz = fx; const sl = Math.hypot(sx, sz); if (sl < 1e-4) { sx = 1; sz = 0; } else { sx /= sl; sz /= sl; } const tx = sy * fz - sz * fy, ty = sz * fx - sx * fz, tz = sx * fy - sy * fx;
  const c4 = (p: V3): V3[] => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => [p[0] + sx * u * w / 2 + tx * v * h / 2, p[1] + sy * u * w / 2 + ty * v * h / 2, p[2] + sz * u * w / 2 + tz * v * h / 2] as V3), A = c4(a), E = c4(e);
  for (let k = 0; k < 4; k++) { const k2 = (k + 1) % 4, mxp = (A[k][0] + A[k2][0]) / 2 - a[0], myp = (A[k][1] + A[k2][1]) / 2 - a[1], mzp = (A[k][2] + A[k2][2]) / 2 - a[2]; b.face([A[k], A[k2], E[k2], E[k]], [mxp, myp, mzp], c); }
  b.face(A, [-fx, -fy, -fz], c); b.face(E, [fx, fy, fz], c);
}
/** Satteldach über einem Rechteck, der First läuft entlang der eigenen x-Achse. y: Höhe der Traufe, rise: Höhe des Firsts darüber, over: Überstand. Gibt die Höhe des Firsts zurück */
export function gable(b: Builder, P: Place, x0: number, x1: number, z0: number, z1: number, y: number, rise: number, over: number, c: number[]) {
  const zm = (z0 + z1) / 2, hw = (z1 - z0) / 2, drop = hw ? rise * over / hw : 0;
  b.face([at(P, x0 - over, y - drop, z0 - over), at(P, x1 + over, y - drop, z0 - over), at(P, x1 + over, y + rise, zm), at(P, x0 - over, y + rise, zm)], dir(P, 0, 1, -1), c);
  b.face([at(P, x0 - over, y - drop, z1 + over), at(P, x1 + over, y - drop, z1 + over), at(P, x1 + over, y + rise, zm), at(P, x0 - over, y + rise, zm)], dir(P, 0, 1, 1), c);
  return y + rise;
}
/** Walmdach über einem Rechteck. curve hebt die Ecken der Traufe an, wie bei Tempeln in Ostasien (in Metern) */
export function hip(b: Builder, P: Place, x0: number, x1: number, z0: number, z1: number, y: number, rise: number, over: number, c: number[], curve = 0) {
  const zm = (z0 + z1) / 2, hw = (z1 - z0) / 2, xa = Math.min((x0 + x1) / 2, x0 + hw), xb = Math.max((x0 + x1) / 2, x1 - hw), X0 = x0 - over, X1 = x1 + over, Z0 = z0 - over, Z1 = z1 + over, e = y - (hw ? rise * over / hw : 0), ec = e + curve;
  const A = at(P, X0, ec, Z0), B2 = at(P, X1, ec, Z0), C = at(P, X1, ec, Z1), D = at(P, X0, ec, Z1), R0 = at(P, xa, y + rise, zm), R1 = at(P, xb, y + rise, zm), mid = (p: V3, q: V3): V3 => [(p[0] + q[0]) / 2, e, (p[2] + q[2]) / 2];
  if (curve) { // Traufe in der Mitte tiefer als an den Ecken: jede Seite in zwei Hälften
    const m1 = mid(A, B2), m2 = mid(C, D), m3 = mid(A, D), m4 = mid(B2, C), rm: V3 = [(R0[0] + R1[0]) / 2, R0[1], (R0[2] + R1[2]) / 2];
    b.face([A, m1, rm, R0], dir(P, 0, 1, -1), c); b.face([m1, B2, R1, rm], dir(P, 0, 1, -1), c); b.face([D, m2, rm, R0], dir(P, 0, 1, 1), c); b.face([m2, C, R1, rm], dir(P, 0, 1, 1), c);
    b.face([A, m3, R0], dir(P, -1, 1, 0), c); b.face([m3, D, R0], dir(P, -1, 1, 0), c); b.face([B2, m4, R1], dir(P, 1, 1, 0), c); b.face([m4, C, R1], dir(P, 1, 1, 0), c);
  } else { b.face([A, B2, R1, R0], dir(P, 0, 1, -1), c); b.face([D, C, R1, R0], dir(P, 0, 1, 1), c); b.face([A, D, R0], dir(P, -1, 1, 0), c); b.face([B2, C, R1], dir(P, 1, 1, 0), c); }
  return y + rise;
}

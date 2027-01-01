// Berge am Horizont: ein einziges grobes Netz von 5 bis 70 km rings um die Strecke. Die fernen Kacheln reichen nur gut 10 km weit,
// der Fuji steht vom Kawaguchi-See aus aber 18 km entfernt. Gerechnet wird im Faden der Kacheln (weiteBauen), hier steht alles dazu, auch das Material.
// Wo eine ferne Kachel liegt, zeichnet das Netz nichts: eine kleine Maske sagt ihm, welche schon da sind.
import { Box3, BufferAttribute, BufferGeometry, CanvasTexture, DataTexture, Frustum, Matrix4, Mesh, NearestFilter, RedFormat, RepeatWrapping, SRGBColorSpace, Vector3, type Material } from 'three';
import { rausch } from './worldfels.ts';
import type { Tier } from './worldtier';

export type WeiteJob = { type: 'weite'; id: number; x: number; z: number; tier: Tier };
export type WeiteNetz = { weite: number; x: number; z: number; /** Erste Kachel der Maske (Zoom KZ) */ kx: number; ky: number; pos: Float32Array; norm: Int8Array; uv: Float32Array; /** Ort in Kacheln ab kx, ky */ kachel: Float32Array; idx: Uint32Array; bild: ImageBitmap };
/** So viele Kacheln breit ist die Maske, und ihr Zoom: der der fernen Kacheln */
export const MASKE = 16, KZ = 11;
/** Innen und außen in Metern, dazwischen die Grenze, bis zu der feine Höhen geladen werden */
const R0 = 5000, R1 = 70000, FEIN = 27000;
/** Je Grafikstufe: Winkel, Ringe, Bild breit und hoch, Zoom der Höhen und Bilder innen und außen */
const STUFE: [number, number, number, number, number, number][] = [[300, 36, 1024, 192, 9, 7], [420, 44, 1024, 256, 9, 7], [720, 60, 2048, 320, 10, 8], [960, 72, 2048, 384, 10, 8]];
/** Die Erde fällt ab, die Luft hebt einen Teil davon wieder auf: 22 m auf 18 km, 330 m auf 70 km */
const RUND = 2 * 7.4e6;

/** Berge, die jeder mit weißer Haube kennt, auch wenn sie im Frühsommer keine mehr trügen: Breite, Länge, Umkreis und Schneegrenze in Metern */
const HAUBE: [number, number, number, number][] = [[35.3606, 138.7274, 11000, 2750]];

/** So weiß ist der Berg an dieser Stelle, 0 bis 1. h: Höhe in Metern */
export const haube = (lat: number, lon: number, h: number) => { let s = 0; for (const [la, lo, r, ab] of HAUBE) { const x = (lon - lo) * 111320 * Math.cos(la * Math.PI / 180), z = (lat - la) * 110574; if (x * x + z * z < r * r) s = Math.max(s, Math.min(1, (h - ab + (rausch(x / 420, z / 420) - .5) * 900) / 420)); } return s; };

type Hilfe = { /** Meter der Welt in Mercator (0 bis 1) */ u: (x: number) => number; v: (z: number) => number; /** Mercator je Meter an diesem Ort */ mass: number; hoehen: (z: number, u0: number, v0: number, u1: number, v1: number) => Promise<(u: number, v: number) => number>; /** Kachel des Luftbilds, schon in den Farben der fernen Kacheln */ bild: (z: number, x: number, y: number) => Promise<CanvasImageSource | null>; leer: string };

export async function weiteBauen(j: WeiteJob, h: Hilfe): Promise<[WeiteNetz, Transferable[]]> {
  const [W, N, BW, BH, zi, za] = STUFE[j.tier], u0 = h.u(j.x), v0 = h.v(j.z), kx = Math.floor(u0 * 2 ** KZ) - MASKE / 2, ky = Math.floor(v0 * 2 ** KZ) - MASKE / 2, ln = Math.log(R1 / R0), radius = (i: number) => R0 * Math.exp(ln * i / N);
  const kasten = (r: number) => [u0 - r * h.mass, v0 - r * h.mass, u0 + r * h.mass, v0 + r * h.mass] as const, [innen, aussen, fi, fa] = await Promise.all([h.hoehen(zi, ...kasten(FEIN + 1500)), h.hoehen(za, ...kasten(R1 * 1.06)), farben(h, zi, kasten(FEIN + 1500)), farben(h, za, kasten(R1 * 1.02))]);
  // Höhe über der gedachten Ebene. Zwischen feinen und groben Höhen ein weicher Übergang
  const hoch = (x: number, z: number, r: number) => { const u = h.u(x), v = h.v(z), t = Math.max(0, Math.min(1, (r - FEIN + 4000) / 4000)); return Math.max(0, (t < 1 ? innen(u, v) * (1 - t) : 0) + (t > 0 ? aussen(u, v) * t : 0)) - r * r / RUND; };
  const M = W + 1, n = M * (N + 1), pos = new Float32Array(n * 3), norm = new Int8Array(n * 4), uv = new Float32Array(n * 2), kachel = new Float32Array(n * 2), idx = new Uint32Array(W * N * 6), r = new Float32Array(n);
  for (let a = 0; a < M; a++) { const w = (a % W) / W * 2 * Math.PI, s = Math.sin(w), c = Math.cos(w); for (let i = 0; i <= N; i++) { let best = radius(i), y = hoch(j.x + s * best, j.z + c * best, best);
    // Zwischen zwei Ringen liegen bis zu 2 km. Damit kein Gipfel und kein Grat dazwischenfällt, rückt der Punkt auf die höchste Stelle seines Stücks
    if (best > 9000 && i < N) for (let q = -3; q <= 3; q++) { if (!q) continue; const R = radius(i + q / 7.5), Y = hoch(j.x + s * R, j.z + c * R, R); if (Y > y) { y = Y; best = R; } }
    const k = i * M + a; r[k] = best; pos[k * 3] = j.x + s * best; pos[k * 3 + 1] = y; pos[k * 3 + 2] = j.z + c * best; uv[k * 2] = a / W; uv[k * 2 + 1] = Math.log(best / R0) / ln; kachel[k * 2] = h.u(pos[k * 3]) * 2 ** KZ - kx; kachel[k * 2 + 1] = h.v(pos[k * 3 + 2]) * 2 ** KZ - ky; } }
  for (let i = 0; i <= N; i++) for (let a = 0; a < M; a++) { const k = i * M + a, l = i * M + (a ? a - 1 : W - 1), q = i * M + (a < W ? a + 1 : 1), o = Math.max(0, i - 1) * M + a, e = Math.min(N, i + 1) * M + a, ux = pos[q * 3] - pos[l * 3], uy = pos[q * 3 + 1] - pos[l * 3 + 1], uz = pos[q * 3 + 2] - pos[l * 3 + 2], vx = pos[e * 3] - pos[o * 3], vy = pos[e * 3 + 1] - pos[o * 3 + 1], vz = pos[e * 3 + 2] - pos[o * 3 + 2]; let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; const g = (y < 0 ? -1 : 1) / (Math.hypot(x, y, z) || 1); x *= g; y *= g; z *= g; norm[k * 4] = x * 127; norm[k * 4 + 1] = y * 127; norm[k * 4 + 2] = z * 127; }
  let o = 0; for (let i = 0; i < N; i++) for (let a = 0; a < W; a++) { const k = i * M + a; idx[o++] = k; idx[o++] = k + 1; idx[o++] = k + M; idx[o++] = k + 1; idx[o++] = k + M + 1; idx[o++] = k + M; }
  { const [a, b, c] = [idx[0], idx[1], idx[2]].map(k => [pos[k * 3], pos[k * 3 + 2]]); if ((b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]) < 0) for (let i = 0; i < o; i += 3) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; } }
  // Farbe als aufgerolltes Bild: rundum nach rechts, nach außen hinauf
  const hauben = HAUBE.map(([la, lo, r, ab]) => [((lo + 180) / 360 - u0) / h.mass + j.x, ((1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2 - v0) / h.mass + j.z, r * r, ab]).filter(q => Math.hypot(q[0] - j.x, q[1] - j.z) < R1);
  const im = new ImageData(BW, BH), d = im.data; for (let y = 0; y < BH; y++) { const R = R0 * Math.exp(ln * (y + .5) / BH), f = R < FEIN ? fi : fa; for (let x = 0; x < BW; x++) { const w = (x + .5) / BW * 2 * Math.PI, X = j.x + Math.sin(w) * R, Z = j.z + Math.cos(w) * R, p = f(h.u(X), h.v(Z)), q = (y * BW + x) * 4; for (const [hx, hz, r2, ab] of hauben) if ((X - hx) ** 2 + (Z - hz) ** 2 < r2) { const s = Math.max(0, Math.min(1, (hoch(X, Z, R) + R * R / RUND - ab + (rausch(X / 420, Z / 420) - .5) * 900) / 420)); for (let c = 0; c < 3; c++) p[c] += ([238, 242, 248][c] - p[c]) * s; } d[q] = p[0]; d[q + 1] = p[1]; d[q + 2] = p[2]; d[q + 3] = 255; } }
  const bild = await createImageBitmap(im); return [{ weite: j.id, x: j.x, z: j.z, kx, ky, pos, norm, uv, kachel, idx, bild }, [pos.buffer, norm.buffer, uv.buffer, kachel.buffer, idx.buffer, bild]];
}
/** Luftbilder eines Kastens als ein Bild, danach Farbe an jeder Stelle */
async function farben(h: Hilfe, z: number, [u0, v0, u1, v1]: readonly [number, number, number, number]) {
  const M = 2 ** z, x0 = Math.floor(u0 * M), x1 = Math.floor(u1 * M), y0 = Math.max(0, Math.floor(v0 * M)), y1 = Math.min(M - 1, Math.floor(v1 * M)), w = x1 - x0 + 1, S = 256, g = new OffscreenCanvas(w * S, (y1 - y0 + 1) * S).getContext('2d', { willReadFrequently: true })!; g.fillStyle = h.leer; g.fillRect(0, 0, g.canvas.width, g.canvas.height);
  const jobs: Promise<void>[] = []; for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) jobs.push(h.bild(z, (x % M + M) % M, y).then(b => { if (b) g.drawImage(b, (x - x0) * S, (y - y0) * S, S, S); }).catch(() => undefined)); await Promise.all(jobs);
  const { data: d, width: B, height: H } = g.getImageData(0, 0, g.canvas.width, g.canvas.height), aus = [0, 0, 0];
  return (u: number, v: number) => { const fx = Math.max(0, Math.min(B - 1.01, (u * M - x0) * S - .5)), fy = Math.max(0, Math.min(H - 1.01, (v * M - y0) * S - .5)), a = Math.floor(fx), b = Math.floor(fy), s = fx - a, t = fy - b, i = (b * B + a) * 4; for (let c = 0; c < 3; c++) aus[c] = (d[i + c] * (1 - s) + d[i + 4 + c] * s) * (1 - t) + (d[i + B * 4 + c] * (1 - s) + d[i + B * 4 + 4 + c] * s) * t; return aus; };
}

/** Kern K: Das Netz liegt rund um die Strecke, die Kamera sieht nur ein Viertel davon. Dreiecke nach Himmelsrichtung um x, z sortiert und die Liste zweimal hintereinander: So ist jeder Bogen ein zusammenhängendes Stück, auch über die Naht. ab: erster Eintrag je Richtung */
export const BOGEN = 24;
export function bogenweise(pos: ArrayLike<number>, idx: ArrayLike<number>, x: number, z: number, n = BOGEN): { idx: Uint16Array | Uint32Array; ab: number[]; boxen: Box3[] } {
  const t = idx.length / 3, wo = new Uint8Array(t), zahl = new Array<number>(n).fill(0), boxen = Array.from({ length: n }, () => new Box3()), v = new Vector3();
  for (let i = 0; i < t; i++) { let a = 0, b = 0; for (let k = 0; k < 3; k++) { const p = idx[i * 3 + k] * 3; a += pos[p] - x; b += pos[p + 2] - z; } const w = Math.min(n - 1, Math.floor((Math.atan2(b, a) / (2 * Math.PI) + .5) * n)); wo[i] = w; zahl[w]++; for (let k = 0; k < 3; k++) boxen[w].expandByPoint(v.fromArray(pos, idx[i * 3 + k] * 3)); }
  const ab = [0]; for (const q of zahl) ab.push(ab[ab.length - 1] + q * 3); const aus = new (pos.length / 3 < 65536 ? Uint16Array : Uint32Array)(idx.length * 2), hin = ab.slice(); for (let i = 0; i < t; i++) { const o = hin[wo[i]]; hin[wo[i]] += 3; for (let k = 0; k < 3; k++) aus[o + k] = idx[i * 3 + k]; } aus.copyWithin(idx.length, 0, idx.length); return { idx: aus, ab, boxen };
}
/** Kürzester Bogen über alle sichtbaren Richtungen: Anfang und Zahl der Einträge */
export function bogen(da: boolean[], ab: number[]): [number, number] {
  const n = da.length, alle = ab[n]; let lang = 0, ende = 0; for (let i = 0, l = 0; i < n * 2; i++) { l = da[i % n] ? 0 : l + 1; if (l > lang) { lang = l; ende = i + 1; } } if (lang >= n) return [0, 0]; if (!lang) return [0, alle];
  const a = ende % n, m = n - lang, e = a + m; return [ab[a], (e > n ? alle + ab[e - n] : ab[e]) - ab[a]];
}
export type Weite = { mesh: Mesh; x: number; z: number; /** Neu sagen, welche fernen Kacheln liegen: Schlüssel far/11/x/y */ decke: (da: (x: number, y: number) => boolean) => void; free: () => void };
/** Netz aus dem Faden. mat baut das Bodenmaterial zur Farbe, dasselbe wie für die fernen Kacheln */
export function weiteNetz(d: WeiteNetz, mat: (bild: CanvasTexture) => Material): Weite {
  const c = new OffscreenCanvas(d.bild.width, d.bild.height); c.getContext('2d')!.drawImage(d.bild, 0, 0); d.bild.close(); const bild = new CanvasTexture(c as unknown as HTMLCanvasElement); bild.colorSpace = SRGBColorSpace; bild.wrapS = RepeatWrapping; bild.flipY = false; bild.anisotropy = 4;
  const feld = new Uint8Array(MASKE * MASKE), maske = new DataTexture(feld, MASKE, MASKE, RedFormat); maske.minFilter = maske.magFilter = NearestFilter; maske.needsUpdate = true;
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(d.pos, 3)); g.setAttribute('normal', new BufferAttribute(d.norm, 4, true)); g.setAttribute('uv', new BufferAttribute(d.uv, 2)); g.setAttribute('kachel', new BufferAttribute(d.kachel, 2)); const BO = bogenweise(d.pos, d.idx, d.x, d.z); g.setIndex(new BufferAttribute(BO.idx, 1)); g.setDrawRange(0, d.idx.length); g.computeBoundingSphere();
  const m = mat(bild), alt = m.onBeforeCompile.bind(m), key = m.customProgramCacheKey.bind(m); m.name = 'weite';
  m.onBeforeCompile = (sh, gl) => { alt(sh, gl); sh.uniforms.uDecke = { value: maske }; sh.vertexShader = 'attribute vec2 kachel; varying vec2 vKachel;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvKachel = kachel;');
    // Unter einer fernen Kachel nichts zeichnen, bis auf einen schmalen Streifen an ihrem Rand
    sh.fragmentShader = 'uniform sampler2D uDecke; varying vec2 vKachel;\n' + sh.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n{ vec2 k = fract(vKachel); if (k.x > 0.012 && k.x < 0.988 && k.y > 0.012 && k.y < 0.988 && texture2D(uDecke, (floor(vKachel) + 0.5) / ${MASKE}.0).r > 0.5) discard; }`); };
  m.customProgramCacheKey = () => key() + '-weite';
  const mesh = new Mesh(g, m); mesh.name = 'Horizont'; mesh.frustumCulled = false; const kegel = new Frustum(), m4 = new Matrix4(); mesh.onBeforeRender = (_r, _s, cam) => { kegel.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).multiply(mesh.matrixWorld)); const [a, n] = bogen(BO.boxen.map(b => !b.isEmpty() && kegel.intersectsBox(b)), BO.ab); g.setDrawRange(a, n); };
  return { mesh, x: d.x, z: d.z, decke: da => { let neu = false; for (let y = 0; y < MASKE; y++) for (let x = 0; x < MASKE; x++) { const v = da(d.kx + x, d.ky + y) ? 255 : 0, i = y * MASKE + x; if (feld[i] !== v) { feld[i] = v; neu = true; } } if (neu) maske.needsUpdate = true; }, free: () => { g.dispose(); m.dispose(); bild.dispose(); maske.dispose(); } };
}

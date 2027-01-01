// Fels der 3D-Welt, der Teil mit three: Fotos des Gesteins, Schichten als Farbband, der Zusatz für den Boden-Shader und die Netze aus worldfels.ts.
// Steile Hänge werden damit überall zu Fels der Gegend, auch wo kein eigenes Netz liegt. Texturen: Poly Haven und ambientCG, alle CC0 (public/world/fels/quellen.json)
import { weltdatei } from './weltquelle.ts';
import { BufferAttribute, BufferGeometry, Color, DataArrayTexture, DoubleSide, LinearFilter, LinearMipmapLinearFilter, Mesh, RepeatWrapping, RGBAFormat, Vector3, Vector4, type Material, type WebGLRenderer } from 'three';
import { zahlenFrei } from './worldfrei';
import { SAEULE, schichten, type Art, type FelsNetz } from './worldfels';
import type { Tier } from './worldtier';
import { rohbild } from './ersatzbild.ts';

/** Das Gestein einer Welt. Wer es als `fels` in Look einträgt, bevor er Bodenmaterialien baut, bekommt es in Gelände, Rand und Ferne */
export type Felslook = { art: Art; tier: Tier; U: Record<string, { value: unknown }>; /** Gehört vor den Vertex-Shader; nach begin_vertex steht vFels = fels */ vert: string; /** Gehört in den Fragment-Shader, nach SOIL_GLSL */ frag: () => string; key: () => string; /** Material anmelden: neu übersetzen, wenn die Stufe wechselt */ watch: (m: Material) => () => void; set: (tier: Tier) => Promise<void>; /** Lädt die Fotos, falls sie noch fehlen. Mit `spaet` erst rufen, wenn eine Kachel steile Hänge hat: im Flachland spart das 1,5 MB */ an: () => Promise<void>; /** Netz einer Kachel. mat: Bodenmaterial ohne Ausschnitt */ netz: (n: FelsNetz, mat: Material) => Mesh; free: () => void };

/** Farbe festgetretener Wege im Verhältnis zum losen Sand daneben. Gelber Sand wird grauer, roter gelblicher (in Fotos gemessen) */
export const WEGTON = { value: new Vector3(.76, .765, .93) };
/** 1 in Gegenden aus Sand: dort gibt es im Boden kein Grün, auch keinen olivgrünen Stich */
export const DUERR = { value: 0 };
/** 1 auf Kalkboden in Ägypten: das Kiesband der Strecke ist dort festgefahrener Kalk in der Farbe des Bodens (Gizeh) */
export const KALKWEG = { value: 0 };
/** Moos: Stärke, dann woher die Sonne kommt (x, z), zuletzt Höhlungen im Sandstein. World.tsx trägt die Sonne ein */
export const MOOS = { value: new Vector4(0, -.58, .5, 0) };
export async function felsLook(gl: WebGLRenderer, tier: Tier, art: Art, base = weltdatei('world/fels/'), spaet = false): Promise<Felslook> {
  const ani = Math.min(8, gl.capabilities.getMaxAnisotropy()), sc = schichten(art), [grob, gm, fein, fm] = art.bild, watched = new Set<Material>();
  if (art.sand) WEGTON.value.set(.95, .94, .92); else if (art.name === 'nubisch') WEGTON.value.set(1.2, 1.2, 1.2); /* Gizeh, Luxor: festgefahrener Kalk ist heller als der Sand daneben */ else WEGTON.value.set(.76, .765, .93); KALKWEG.value = art.name === 'nubisch' ? 1 : 0; DUERR.value = art.sand || art.name === 'nubisch' ? 1 : 0; MOOS.value.x = art.moos; MOOS.value.w = art.loch ?? 0;
  const lack = new Color(art.lack[0]), k0 = 1 - 1 / Math.hypot(1, art.hang[0]), k1 = 1 - 1 / Math.hypot(1, art.hang[1]);
  const U = { uFelsG: MOOS, uFels: { value: null as DataArrayTexture | null }, uFelsK: { value: new Vector4(1 / gm, 1 / fm, art.foto[0], art.foto[1]) }, uFelsH: { value: new Vector4(k0, k1, art.staub, art.schutt) }, uFelsF: { value: new Vector4(art.fall[0], art.fall[1], art.fall[2], art.lack[1]) }, uFelsS: { value: art.streif }, uFelsL: { value: new Vector3(lack.r, lack.g, lack.b) }, /* Fugen: Abstand in Metern, Stärke, Anteil der waagrechten; dann der Anteil blanker Platten im flachen Land */ uFelsR: { value: new Vector4(...art.riss, art.nackt) }, /* mittlere Farbe des Gesteins */ uFelsM: { value: art.farben.reduce((v, [h, g]) => { const c = new Color(h); return v.add(new Vector3(c.r, c.g, c.b).multiplyScalar(g)); }, new Vector3()).divideScalar(art.farben.reduce((n, q) => n + q[1], 0)) } };
  let art0 = '', job = 0, dead = false, wach = !spaet;
  if (spaet) { const t = new DataArrayTexture(new Uint8Array([128, 128, 150, 118, 128, 128, 150, 118, 150, 140, 128, 128, 128, 128, 150, 118]), 1, 1, 4); t.format = RGBAFormat; t.needsUpdate = true; U.uFels.value = t; }
  /** Alles in einem Stapel, denn der Boden-Shader hat nur 16 Bildplätze. Ebene 0 grobes, 1 feines Foto: Rot und Grün Relief, Blau Höhe, Alpha Helligkeit (als halbe Wurzel). Ebene 2: Schichten, Farbe wie im Bild (sRGB) und Härte. Ebene 3: Schutt */
  const stapel = async (S: number, k: string, relief: boolean) => { const g = new OffscreenCanvas(S, S).getContext('2d', { willReadFrequently: true })!, data = new Uint8Array(S * S * 16), lies = async (n: string) => { const b = await rohbild(base + n + '.webp', { colorSpaceConversion: 'none', imageOrientation: 'flipY' }); g.drawImage(b, 0, 0, S, S); b.close(); return g.getImageData(0, 0, S, S).data; };
    for (const [e, n] of [[0, grob], [1, fein], [3, 'schutt']] as const) { const o = e * S * S * 4, h = await lies(n + '_c' + k); for (let i = 0; i < S * S; i++) { data[o + i * 4] = data[o + i * 4 + 1] = 128; data[o + i * 4 + 2] = 150; data[o + i * 4 + 3] = h[i * 4 + 1]; } if (relief) { const r = await lies(n + '_n' + k); for (let i = 0; i < S * S; i++) for (let c = 0; c < 3; c++) data[o + i * 4 + c] = r[i * 4 + c]; } }
    for (let y = 0, o = S * S * 8; y < S; y++) for (let x = 0; x < S; x++) { const fx = (x + .5) / S * sc.breit - .5, fy = (y + .5) / S * sc.hoch - .5, a = Math.floor(fx), b = Math.floor(fy), s = fx - a, t = fy - b, p = (q: number, w: number) => (((b + w) % sc.hoch + sc.hoch) % sc.hoch * sc.breit + ((a + q) % sc.breit + sc.breit) % sc.breit) * 4; for (let c = 0; c < 4; c++) data[o++] = (sc.bild[p(0, 0) + c] * (1 - s) + sc.bild[p(1, 0) + c] * s) * (1 - t) + (sc.bild[p(0, 1) + c] * (1 - s) + sc.bild[p(1, 1) + c] * s) * t; }
    const t = new DataArrayTexture(data, S, S, 4); t.format = RGBAFormat; t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = ani; t.needsUpdate = true; return zahlenFrei(t); };
  const F: Felslook = { art, tier, U, vert: 'attribute vec4 fels; varying vec4 vFels;\n', frag: () => `#define FELS_ON\n#define FELS_LEVEL ${Math.min(2, F.tier)}\n${FELS_GLSL}`, key: () => 'fels' + Math.min(2, F.tier), watch: m => { watched.add(m); return () => { watched.delete(m); }; },
    set: async t => {
      // Sparsam und Mittel: kleine Fotos ohne Relief. Hoch: dazu Relief. Ultra: alles in doppelter Größe
      const want = t < 2 ? 'k' : t === 2 ? 'kr' : 'g', my = ++job; if (wach && want !== art0) { const neu = await stapel(t < 3 ? 512 : 1024, t < 3 ? 'k' : '', t > 1).catch(e => { console.warn('Felsbilder', e); return null; }); if (dead || my !== job) { neu?.dispose(); return; } if (neu) { U.uFels.value?.dispose(); U.uFels.value = neu; art0 = want; } }
      if (Math.min(2, F.tier) !== Math.min(2, t)) { F.tier = t; for (const m of watched) m.needsUpdate = true; } F.tier = t; },
    an: () => { if (wach) return Promise.resolve(); wach = true; return F.set(F.tier); },
    netz: (n, mat) => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(n.pos, 3)); g.setAttribute('normal', new BufferAttribute(n.norm, 4, true)); g.setAttribute('uv', new BufferAttribute(n.uv, 2)); g.setAttribute('fels', new BufferAttribute(n.fels, 4, true)); g.setIndex(new BufferAttribute(n.idx, 1)); g.computeBoundingSphere(); const m = new Mesh(g, mat); m.name = 'Fels'; mat.shadowSide = DoubleSide; /* sonst fällt am Fuß der Wände ein heller Strich Sonne durch */ m.receiveShadow = true; m.castShadow = n.zelle < 5; return m; },
    free: () => { dead = true; U.uFels.value?.dispose(); watched.clear(); } };
  await F.set(tier); return F;
}

/** Fels über dem Boden. haut (vFels.x): 1 auf den Netzen aus worldfels.ts, 0 auf dem Gelände. vFels.y: wie wenig Himmel, .z: Höhe über dem Boden, .w: Sonne */
const FELS_GLSL = /* glsl */`
varying vec4 vFels;
uniform highp sampler2DArray uFels; uniform vec4 uFelsK; uniform vec4 uFelsH; uniform vec4 uFelsF; uniform vec3 uFelsL; uniform vec3 uFelsM; uniform vec4 uFelsR; uniform float uFelsS; uniform vec4 uFelsG;
// Schichten: Farbe und Härte. Die Farbe steht als sRGB im Stapel
vec4 felsLage(vec2 p, vec2 g) { vec4 c = textureGrad(uFels, vec3(p, 2.0), vec2(0.0, g.x), vec2(0.0, g.y)); return vec4(c.rgb * c.rgb * (0.67 + 0.33 * c.rgb), c.a); }
// Ein Foto von drei Seiten: Relief, Höhe und Helligkeit (1 ist das Mittel) in einem Zug. Nur wo die Seite zählt. Senkrecht steht im Foto immer oben
struct FelsP { vec3 n; float h; float a; };
FelsP felsFoto(float s, vec3 p, vec3 w, vec3 dx, vec3 dy) { FelsP r = FelsP(vec3(0.0), 0.0, 0.0); vec4 q;
  if (w.x > 0.02) { q = textureGrad(uFels, vec3(p.zy, s), dx.zy, dy.zy); r.a += w.x * q.a; r.h += w.x * q.z; r.n += w.x * vec3(0.0, q.y * 2.0 - 1.0, q.x * 2.0 - 1.0); }
  if (w.z > 0.02) { q = textureGrad(uFels, vec3(p.xy, s), dx.xy, dy.xy); r.a += w.z * q.a; r.h += w.z * q.z; r.n += w.z * vec3(q.x * 2.0 - 1.0, q.y * 2.0 - 1.0, 0.0); }
  if (w.y > 0.02) { q = textureGrad(uFels, vec3(p.xz, s), dx.xz, dy.xz); r.a += w.y * q.a; r.h += w.y * q.z; r.n += w.y * vec3(q.x * 2.0 - 1.0, 0.0, q.y * 2.0 - 1.0); }
  r.a = r.a * r.a * (0.67 + 0.33 * r.a) / 0.2158; return r; }
vec3 felsRuck(float i) { return vec3(soilHash(ivec2(int(i), 3)), soilHash(ivec2(int(i), 71)), soilHash(ivec2(int(i), 137))); }
// Dasselbe Foto an zwei zufällig verschobenen Stellen, ein Rauschen wählt. So kehrt kein Riss in gleichen Abständen wieder
FelsP felsFrei(float s, vec3 p, vec3 w, vec3 dx, vec3 dy, float k) { float i = floor(k), t = smoothstep(0.3, 0.7, k - i); FelsP a = felsFoto(s, p + felsRuck(i), w, dx, dy); if (t < 0.01) return a; FelsP b = felsFoto(s, p + felsRuck(i + 1.0), w, dx, dy); return FelsP(mix(a.n, b.n, t), mix(a.h, b.h, t), mix(a.a, b.a, t)); }
float soilHashF(float i) { return soilHash(ivec2(int(i), 911)); }
#if !defined(SOIL_PLAIN) && FELS_LEVEL > 0
float felsZ(float a, float b, float c) { return soilHash(ivec2(int(a) * 31 + int(c) * 7919, int(b) * 17 + int(c) * 104729)); }
// Eine Schar Fugen quer zu t, ungleich weit auseinander: Abstand zur nächsten mit Vorzeichen (m), ihre Nummer, Nummer der Platte dazwischen
float felsLang = 0.0; // 1: Klüfte laufen fast ohne Unterbrechung durch die ganze Wand
vec3 felsFuge(float t, float m, float s) { t /= m; float i = floor(t), f = t - i, a = 0.08 + 0.84 * felsZ(i, 0.0, s), b = f < a ? a : 1.08 + 0.84 * felsZ(i + 1.0, 0.0, s), c = f < a ? 0.84 * felsZ(i - 1.0, 0.0, s) - 0.92 : a, nr = f < a ? i : i + 1.0; return f - c < b - f ? vec3((f - c) * m, nr - 1.0, nr) : vec3((f - b) * m, nr, nr); }
// Eine Fuge zeichnen: breit Meter, kleiner als ein Bildpunkt nur blasser. h: Zufallszahl dieses Stücks, lauf: Ort längs der Fuge. x: dunkel, y: Kante links oder rechts davon
// Eine Fuge klafft, wird zum Haarriss und setzt aus. Gleich breit durchgezogen sähe sie aus wie mit dem Stift gemalt
vec2 felsSpalt(float d, float h, float anteil, float breit, float lauf, float px) { if (h > anteil) return vec2(0.0); float r = h / anteil, s = r * 97.0, da = smoothstep(0.24 - 0.26 * felsLang, 0.5 - 0.3 * felsLang, soilNoise(vec2(lauf * 0.5, s))), q = soilNoise(vec2(lauf * 2.3, s + 5.0)), w = breit * (0.12 + 1.5 * r * r) * da * (0.12 + 2.2 * q * q); d += (soilNoise(vec2(lauf * 6.0, s + 11.0)) - 0.5) * breit * 0.7 + (soilNoise(vec2(lauf * 19.0, s)) - 0.5) * breit * 0.3; float W = w * 0.5 + px * 0.6; return vec2((1.0 - smoothstep(W * 0.3, W, abs(d))) * min(1.0, w / px), sign(d) * exp(-abs(d) / (0.015 + 1.5 * w + px)) * da * min(1.0, 2.0 * w / px)); }
// Scharfe Fugen und gebrochene Platten. Zwei Größen: Klüfte durch mehrere Schichten, dazwischen kurze Risse. Jede Fuge endet an einer anderen, nie frei in der Wand
void felsRisse(inout vec3 f, inout vec3 nn, vec3 p, vec3 n, float ys, float dist, vec3 dx, vec3 dy) {
  bool flach = abs(n.y) > 0.76, ost = abs(n.x) > abs(n.z); float da = uFelsR.y * (flach ? 0.6 : 1.0) * (1.0 - smoothstep(110.0, 300.0, dist)); if (da < 0.02) return;
  vec3 T = flach ? vec3(0.83, 0.0, 0.56) : ost ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0), B = flach ? vec3(-0.56, 0.0, 0.83) : vec3(0.0, 1.0, 0.0); if (flach) { p.y = dot(p, B); ys = p.y; } float t = dot(p, T) + (ost ? 17.0 : 0.0), px = max(0.002, length(vec2(dot(dx, T), dot(dy, T)))), py = max(0.002, length(vec2(dot(dx, B), dot(dy, B)))), m = uFelsR.x * (flach ? 1.4 : 1.0);
  // Fugen laufen nicht schnurgerade
  t += (soilNoise(vec2(p.y * 0.17, t * 0.05)) - 0.5) * 1.1 + (soilNoise(vec2(p.y * 0.9, t * 0.21 + 9.0)) - 0.5) * 0.3 + (soilNoise(vec2(p.y * 4.7, t)) - 0.5) * 0.07; ys += (soilNoise(vec2(t * 0.23, 4.0)) - 0.5) * 0.5 + (soilNoise(vec2(t * 1.1, 8.0)) - 0.5) * 0.14 + (soilNoise(vec2(t * 5.3, 2.0)) - 0.5) * 0.05;
  vec3 v = felsFuge(t, m, ost ? 1.0 : 2.0), h = felsFuge(ys, m * 0.62, 3.0); felsLang = flach ? 0.0 : 1.0 - smoothstep(0.1, 0.19, uFelsR.z); float lz = 5.0 + 13.0 * felsLang, zug = floor((h.z + floor(lz * felsZ(v.y, 5.0, 9.0))) / lz);
  vec2 a = felsSpalt(v.x, felsZ(v.y, zug, 11.0), 0.62, 0.11 + 0.0008 * dist, p.y, px), b = felsSpalt(h.x, felsZ(h.y, v.z, 21.0), 0.5 * uFelsR.z, 0.06, t, py); felsLang = 0.0; float dunkel = max(a.x, b.x); vec3 k = T * a.y * 0.5 + B * b.y * 0.6;
  // Jede Platte liegt etwas anders zum Licht und ist etwas heller oder dunkler
  float q1 = felsZ(v.z, h.z, 31.0), q2 = felsZ(v.z, h.z, 37.0), q3 = felsZ(v.z, h.z, 41.0); k += (T * (q1 - 0.5) + B * 0.7 * (q2 - 0.5)) * 0.6 * (1.0 - 0.8 * smoothstep(45.0, 150.0, dist)); float hell = 1.0 + (q3 - 0.5) * 0.12 * (1.0 - smoothstep(20.0, 90.0, dist)); /* weiter weg sähen ungleich helle Platten aus wie Mauerwerk */
  float nah = 1.0 - smoothstep(28.0, 60.0, dist);
  if (nah > 0.01) { float s = v.z * 13.0 + h.z * 7.0; vec3 v2 = felsFuge(t + q1 * 5.0, m * 0.3, 51.0 + mod(s, 97.0)), h2 = felsFuge(ys + q2 * 5.0, m * 0.21, 53.0 + mod(s, 89.0)); vec2 c = felsSpalt(v2.x, felsZ(v2.y, h2.z, 61.0 + mod(s, 7.0)), 0.33, 0.026, p.y, px), e = felsSpalt(h2.x, felsZ(h2.y, v2.z, 71.0 + mod(s, 5.0)), 0.4 * uFelsR.z, 0.02, t, py); dunkel = max(dunkel, nah * max(c.x, e.x)); k += nah * (T * c.y * 0.35 + B * e.y * 0.4) + nah * 0.34 * (T * (felsZ(v2.z, h2.z, 81.0) - 0.5) + B * 0.7 * (felsZ(v2.z, h2.z, 83.0) - 0.5)); hell *= 1.0 + nah * 0.1 * (felsZ(v2.z, h2.z, 87.0) - 0.5); }
  f *= mix(vec3(1.0), hell * mix(vec3(1.0), vec3(0.15, 0.115, 0.095), dunkel), da); nn += k * da;
}
// Dunkler Überzug: setzt oben hart ein und läuft in ungleich breiten Bahnen aus. 0 bis 1
float felsLack(float t, float y, float m, float lang, float s) { t += (soilNoise(vec2(t * 0.6 / m, y * 0.12 + s)) - 0.5) * 0.7 * m; float i = floor(t / m), f = fract(t / m), o = y / lang + felsZ(i, 1.0, s), k = floor(o), h = felsZ(i, k, s + 1.0); if (h > 0.6) return 0.0; float d = 1.0 - (o - k), l = 0.3 + 0.7 * felsZ(i, k, s + 2.0), b = 0.25 + 0.7 * felsZ(i, k, s + 3.0); f = abs(f - 0.5) * 2.0 + (soilNoise(vec2(t * 5.0 / m, y * 0.5)) - 0.5) * 0.35; return smoothstep(0.0, 0.03, d) * (1.0 - smoothstep(0.25 * l, l, d)) * (1.0 - smoothstep(b * 0.55, b, f)); }
// Höhlungen im Sandstein: unregelmäßig, in Gruppen, groß und klein. Oben liegen sie im eigenen Schatten, unten fällt Licht hinein
void felsLoch(inout vec3 f, vec3 p, vec3 n, float ys, float dist) { if (uFelsG.w < 0.01 || dist > 170.0 || abs(n.y) > 0.6) return; vec2 q = vec2(abs(n.x) > abs(n.z) ? p.z : p.x + 17.0, ys); float g = smoothstep(0.52, 0.68, soilNoise(q * vec2(0.045, 0.07) + 9.0)) * uFelsG.w * (1.0 - smoothstep(110.0, 170.0, dist)); if (g < 0.02) return;
  for (float o = 0.0; o < 2.0; o++) { float m = o < 0.5 ? 4.6 : 1.7; vec2 c = q / vec2(m * 1.3, m), i = floor(c); float h = felsZ(i.x, i.y, 107.0 + o) / (0.45 * g); if (h > 1.0) continue; float r = 0.1 + 0.13 * h; vec2 d = c - i - 0.5 - (vec2(felsZ(i.x, i.y, 101.0 + o), felsZ(i.x, i.y, 103.0 + o)) - 0.5) * (0.9 - 2.4 * r);
    float l = length(d * vec2(1.0, 1.0 + 0.5 * felsZ(i.x, i.y, 109.0 + o))) / r + (soilNoise(q * 3.4 / m + h * 40.0) - 0.5) * 0.75 + (soilNoise(q * 11.0 / m) - 0.5) * 0.25, tief = 1.0 - smoothstep(0.8, 1.0, l); f *= mix(1.0, mix(0.55, 0.1, smoothstep(-0.8 * r, 0.6 * r, d.y)), tief) * (1.0 + 0.22 * (1.0 - tief) * (1.0 - smoothstep(1.0, 1.3, l))); } }
#endif
// Ferne Wände: erst die großen Formen. Pfeiler und Rinnen mit Licht- und Schattenseite, Absätze mit Bewuchs, dunkle Wasserstreifen, helle frische Ausbrüche
float felsForm(float t, float y) { t += (soilNoise(vec2(t * 0.013, y * 0.011)) - 0.5) * 22.0; float a = 1.0 - abs(2.0 * soilNoise(vec2(t * 0.019, y * 0.0021)) - 1.0), b = 1.0 - abs(2.0 * soilNoise(vec2(t * 0.052 + 11.0, y * 0.0055)) - 1.0); return a * 0.55 + b * 0.32 + soilNoise(vec2(t * 0.16, y * 0.021)) * 0.13; }
void felsFern(inout vec3 f, vec3 p, vec3 n, float ys, float dist) {
  float s = 1.0 - n.y, da = smoothstep(150.0, 480.0, dist) * smoothstep(0.16, 0.42, s); if (da < 0.01) return;
  vec2 q = pow(abs(n.xz), vec2(4.0)); q /= q.x + q.y + 0.0001; float H = 0.0, L = 0.0, nass = 0.0, y = p.y, fein = 1.0 - smoothstep(1500.0, 4500.0, dist);
  for (int i = 0; i < 2; i++) { float g = i == 0 ? q.x : q.y; if (g < 0.06) continue; float t = i == 0 ? p.z : p.x + 311.0, a = felsForm(t, y); H += g * a; L += g * (a - felsForm(t + 7.0, y)) * (i == 0 ? uFelsG.z : uFelsG.y); nass += g * smoothstep(0.55, 0.8, soilNoise(vec2(t * 0.13, y * 0.009)) * 0.75 + 0.25 * soilNoise(vec2(t * 0.5, y * 0.03))) * smoothstep(0.42, 0.66, soilNoise(vec2(t * 0.012 + 5.0, y * 0.006))); }
  f *= mix(1.0, clamp(1.0 + 5.5 * L, 0.5, 1.6) * mix(0.5, 1.18, smoothstep(0.25, 0.75, H)), da);
  // Ausbrüche: helle, kantige Flecken
  float br = soilNoise(vec2(p.x + p.z, y * 1.6) * 0.017 + 3.0) * 0.6 + soilNoise(vec2(p.x - p.z, y * 1.3) * 0.045) * 0.3 + soilNoise(vec2(p.x + p.z * 0.6, y) * 0.16) * 0.1 * fein; f = mix(f, f * vec3(1.36, 1.18, 0.92), da * smoothstep(0.62, 0.66, br));
  f = mix(f, uFelsL * 0.8, da * nass * min(0.7, 0.35 + uFelsF.w * 0.7));
  // Absätze: unten ein Schattenstrich, darauf Gras und Gebüsch, wo es feucht ist, sonst heller Schutt. Jeder setzt aus
  float l = ys / 54.0 + soilNoise(p.xz * 0.009) * 1.3 + (soilNoise(p.xz * 0.11 + y * 0.05) - 0.5) * 0.14 + (soilNoise(p.xz * 0.37) - 0.5) * 0.07 * fein, i0 = floor(l), z = fract(l), da2 = smoothstep(0.4, 0.55, soilNoise(p.xz * 0.021 + i0 * 7.3)) * smoothstep(0.3, 0.5, soilHashF(i0)), br2 = 0.05 + 0.16 * soilNoise(p.xz * 0.05 + i0 * 3.0); f *= 1.0 - da * da2 * 0.38 * smoothstep(0.88, 0.99, z);
  float gr = da * da2 * smoothstep(0.0, 0.015, z) * (1.0 - smoothstep(br2 * 0.7, br2, z)); f = mix(f, mix(f * 1.14, vec3(0.05, 0.075, 0.026) * (0.7 + 0.6 * soilNoise(p.xz * 0.21)), min(1.0, uFelsG.x * 4.5)), gr * 0.85);
}
/* gruen: so sehr wächst hier etwas, dann hält der Boden auch steiler */
void felsen(inout vec3 land, inout Soil so, vec3 p, vec3 n, float dist, float gruen) {
  vec3 dx = dFdx(p), dy = dFdy(p); vec2 gy = vec2(dx.y + dx.x * uFelsF.x + dx.z * uFelsF.y, dy.y + dy.x * uFelsF.x + dy.z * uFelsF.y);
  float haut = vFels.x, r1 = soilNoise(p.xz * 0.09 + p.y * 0.05), r2 = soilNoise(p.xz * 0.71 + p.y * vec2(0.47, 0.33)), k;
#ifdef SOIL_PLAIN
  // Ferne: das Luftbild zeigt den Fels schon, die Schichten kommen nur dazu
  k = smoothstep(uFelsH.x * 0.5, uFelsH.y, 1.0 - n.y + (r1 - 0.5) * 0.05) * 0.75;
#else
  // Der Rand zwischen Gras und Fels franst im Kleinen aus (0,3 bis 0,5 m): die Neigung allein liefe dort in Zacken so groß wie die Dreiecke
  float r3 = soilNoise(p.xz * 2.3 + p.y * vec2(1.9, 1.3)) * 0.6 + soilNoise(p.xz * 6.1 + p.y * vec2(4.7, 5.3)) * 0.4, s0 = 1.0 - n.y - 0.12 * gruen + (r1 - 0.5) * 0.2 + (r2 - 0.5) * 0.2; r3 = mix(r3, 0.5, smoothstep(40.0, 140.0, dist));
  k = smoothstep(0.3, 0.7, smoothstep(uFelsH.x * 0.8, uFelsH.y * 1.1, s0) + (r3 - 0.5) * 0.75); if (haut < 0.5) land *= 1.0 - 0.4 * smoothstep(0.02, 0.4, k) * (1.0 - k);
#endif
  // Auf flachen Absätzen der Felsnetze bleibt Sand, Gras oder Schutt liegen
  float schutt = haut > 0.4 ? 1.0 - smoothstep(0.72, 0.92, haut) : 0.0; if (haut > 0.4) haut = 1.0;
  if (haut > 0.5) k = 1.0 - smoothstep(0.84, 0.97, n.y + (r2 - 0.5) * 0.18) * uFelsH.z * smoothstep(0.3, 0.7, r1);
#if !defined(SOIL_PLAIN) && FELS_LEVEL > 0
  // Vom Eis geschliffene Rücken: blanke Platten liegen zwischen Gras und Heide frei, mit dunklem Saum aus Moos und Erde
  if (haut < 0.5 && uFelsR.w > 0.0) { float q = soilNoise(p.xz * 0.05 + 2.0) * 0.5 + soilNoise(p.xz * 0.17 + 9.0) * 0.32 + r2 * 0.18 + (r3 - 0.5) * 0.16 + (1.0 - n.y) * 0.5, e = 0.78 - 0.42 * uFelsR.w - 0.4 * max(0.0, uFelsR.w - 0.3), frei = (1.0 - smoothstep(0.025, 0.07, land.g - max(land.r, land.b))) * (1.0 - smoothstep(500.0, 1200.0, dist)), blank = smoothstep(e, e + 0.02, q); /* Dunkler Waldboden zwischen den Platten sähe aus wie ausgelegter Teppich */ land = mix(land, mix(vec3(0.088, 0.078, 0.03), vec3(0.07, 0.085, 0.028), r2) * (0.65 + 0.7 * r3), (1.0 - frei) * 0.6 * smoothstep(0.3, 0.5, uFelsR.w) * (1.0 - smoothstep(90.0, 220.0, dist)));
    /* Dazwischen Heide und welkes Gras statt dunklem Schotter */ land = mix(land, mix(vec3(0.115, 0.083, 0.032), vec3(0.085, 0.088, 0.036), smoothstep(0.35, 0.65, r1)) * clamp(dot(land, vec3(0.3, 0.6, 0.1)) * 9.0, 0.6, 1.6), frei * smoothstep(0.2, 0.5, uFelsR.w)); land *= 1.0 - 0.3 * frei * smoothstep(e - 0.05, e, q); k = max(k, frei * blank); }
  // Kahle Hänge, zu flach für anstehenden Fels: dort liegt sein Schutt, in Bahnen und Flecken. Wo es grün ist, bleibt die Wiese
  if (haut < 0.5) { schutt = smoothstep(uFelsH.x * 0.3, uFelsH.x * 0.9, 1.0 - n.y) * smoothstep(0.32, 0.6, r1 * 0.7 + r2 * 0.3) * min(1.0, uFelsH.w) * (1.0 - smoothstep(0.0, 0.03, land.g - max(land.r, land.b) * 0.97)) * (1.0 - smoothstep(260.0, 700.0, dist)) * (1.0 - k); k = max(k, schutt); }
#endif
  k *= 1.0 - so.snow; if (k < 0.004) return;
  float ys = p.y + p.x * uFelsF.x + p.z * uFelsF.y + (soilNoise(p.xz / 140.0) - 0.5) * 2.0 * uFelsF.z + (soilNoise(p.xz / 23.0 + vec2(7.0, 0.0)) - 0.5) * uFelsF.z * 0.3, u = 0.06 + 0.88 * soilNoise(p.xz / 57.0);
  vec3 f = mix(felsLage(vec2(u, ys / ${SAEULE}.0), gy / ${SAEULE}.0).rgb, felsLage(vec2(1.0 - u, ys / 237.0 + 0.31), gy / 237.0).rgb, 0.4); f = mix(uFelsM, f, uFelsS);
  // Rinnen und Rippen laufen die Wand hinunter: aus der Ferne sieht man sie, nicht die Schichten
  { vec2 wq = pow(abs(n.xz), vec2(3.0)); wq /= wq.x + wq.y + 0.0001; float ft = smoothstep(120.0, 500.0, dist) * (1.0 - n.y * n.y), ra = wq.x * soilNoise(vec2(p.z * 0.041, p.y * 0.0062)) + wq.y * soilNoise(vec2(p.x * 0.041 + 31.0, p.y * 0.0062)), rb = wq.x * soilNoise(vec2(p.z * 0.013 + 7.0, p.y * 0.0031)) + wq.y * soilNoise(vec2(p.x * 0.013 + 53.0, p.y * 0.0031)); f *= 1.0 + ft * ((ra - 0.5) * 0.3 + (rb - 0.5) * 0.3); }
  felsFern(f, p, n, ys, dist);
#ifndef SOIL_PLAIN
  // Verwittert in großen Flecken, sonst wäre ein ferner Rücken eine einzige Farbe
  f *= 1.0 + (soilNoise(p.xz * 0.021 + p.y * 0.03 + 5.0) - 0.5) * 0.34 + (soilNoise(p.xz * 0.11 - p.y * 0.09) - 0.5) * 0.22;
  // Dünne Lagen, die nur aus der Nähe zählen
  f *= 1.0 + (felsLage(vec2(u, (ys + (r2 - 0.5) * 0.3) / 7.3), gy / 7.3).a - 0.5) * 0.3 * (1.0 - smoothstep(70.0, 320.0, dist));
  vec3 w = pow(abs(n), vec3(5.0)); w /= w.x + w.y + w.z;
  float weit = smoothstep(14.0, 75.0, dist);
#if FELS_LEVEL > 0
  float ruck = soilNoise(vec2(p.x + p.z * 0.7, p.y * 0.8 + p.z * 0.5) * uFelsK.x * 0.8) * 5.0 + soilNoise(vec2(p.z - p.x, p.y) * uFelsK.x * 0.13) * 9.0;
  FelsP grob = felsFrei(0.0, p * uFelsK.x, w, dx * uFelsK.x, dy * uFelsK.x, ruck); float a = grob.a;
  // Aus der Ferne zählt das feine Foto stark vergrößert: es hat keine auffälligen Risse, die sich in Reihen wiederholen könnten
  vec3 riss = grob.n; if (weit > 0.01) { FelsP g5 = felsFrei(1.0, p * uFelsK.y * 0.13, w, dx * uFelsK.y * 0.13, dy * uFelsK.y * 0.13, ruck * 0.31 + 40.0); a = mix(a, g5.a, weit * 0.85); riss = mix(riss, g5.n, weit * 0.85); }
  // Ab etwa 200 m kehrte auch dieses Foto als feines Netz wieder: dann gelten nur noch die großen Formen
  { float ab = smoothstep(170.0, 430.0, dist); if (ab > 0.01) { float g6 = felsFrei(0.0, p * vec3(1.0, 0.45, 1.0) * uFelsK.x * 0.043, w, dx * uFelsK.x * 0.043, dy * uFelsK.x * 0.043, ruck * 0.05 + 90.0).a; a = mix(a, mix(1.0, g6, 0.55), ab); } }
  FelsP fein = FelsP(vec3(0.0), 0.5, 1.0); if (dist < 60.0) { fein = felsFoto(1.0, p * uFelsK.y, w, dx * uFelsK.y, dy * uFelsK.y); f *= mix(1.0, fein.a, uFelsK.w * (1.0 - smoothstep(20.0, 60.0, dist))); }
#else
  float a = felsFoto(0.0, p * uFelsK.x, w, dx * uFelsK.x, dy * uFelsK.x).a;
#endif
  // Dunkle Stellen im Foto sind kühler, helle wärmer: so bleibt der Stein bunt, obwohl der Stapel nur die Helligkeit kennt
  a = clamp(a, 0.5, 1.7); f *= mix(1.0, a, uFelsK.z) * mix(vec3(0.97, 1.0, 1.05), vec3(1.03, 1.0, 0.95), clamp(a * 0.5, 0.0, 1.0));
  // Dunkler Überzug läuft in Streifen die Wand hinunter: ungleich breit, nur an manchen Wandstücken
#if FELS_LEVEL > 0
  { bool ost = w.x > w.z; float t = ost ? p.z : p.x + 31.0, wo = smoothstep(0.4, 0.62, soilNoise(vec2(t * 0.021 + 3.0, p.y * 0.013)) * 0.75 + r1 * 0.25), l = max(felsLack(t, ys, 2.6, 23.0, 3.0), 0.8 * felsLack(t + 7.0, ys, 0.9, 13.0, 9.0)) * wo * (1.0 - n.y * n.y) * min(1.0, uFelsF.w * 1.35); f = mix(f, uFelsL * (0.6 + 0.4 * a), l * (0.45 + 0.35 * r1)); }
#else
  { float t = mix(p.z, p.x + 31.0, w.z / (w.x + w.z + 0.001)), q = soilNoise(vec2(t * 0.31 + 4.0 * soilNoise(vec2(t * 0.07, 1.5)), p.y * 0.03)) * 0.6 + soilNoise(vec2(t * 1.3, p.y * 0.06)) * 0.2 + r1 * 0.3, l = smoothstep(0.56, 0.86, q) * smoothstep(0.45, 0.68, soilNoise(vec2(t * 0.023 + 3.0, p.y * 0.019))) * (1.0 - n.y * n.y) * uFelsF.w; f = mix(f, uFelsL * (0.6 + 0.4 * a), l); }
#endif
#if FELS_LEVEL > 1
  vec3 nn = n; if (dist < 260.0) { f *= mix(1.0, 0.62 + 0.48 * smoothstep(0.12, 0.62, grob.h), 1.0 - smoothstep(30.0, 110.0, dist)) * mix(1.0, 0.76 + 0.34 * smoothstep(0.2, 0.62, fein.h), 1.0 - smoothstep(12.0, 40.0, dist)); vec3 rel = riss * 1.3 * (1.0 - smoothstep(110.0, 260.0, dist)) + fein.n * 0.85 * (1.0 - smoothstep(15.0, 45.0, dist));
    /* Ganz nah das Korn im Stein */ float korn = 1.0 - smoothstep(5.0, 15.0, dist); if (korn > 0.01) { FelsP s0 = felsFoto(1.0, p * uFelsK.y * 4.3 + 3.1, w, dx * uFelsK.y * 4.3, dy * uFelsK.y * 4.3); f *= mix(1.0, s0.a, 0.55 * korn); rel += s0.n * 0.5 * korn; }
    nn = normalize(n + rel); /* Licht kommt auch im Schatten von oben: Vorsprünge sind oben hell und unten dunkel */ f *= clamp(1.0 + 0.8 * (nn.y - n.y), 0.55, 1.45); }
#endif
#if FELS_LEVEL > 0
  { vec3 kn = vec3(0.0); felsRisse(f, kn, p, n, ys, dist, dx, dy); felsLoch(f, p, n, ys, dist);
#if FELS_LEVEL > 1
    nn = normalize(nn + kn);
#endif
  }
#endif
  // Moos und Flechten: auf der Schattenseite, in Klüften, unten und auf schrägen Stellen mehr
  if (uFelsG.x > 0.01) { /* In feuchten Klammen ist der Fels nass und dunkel, und Wasser läuft in Streifen herunter */ if (haut > 0.5) f *= 1.0 - min(0.42, 1.1 * uFelsG.x) * smoothstep(0.25, 0.85, vFels.y);
#if FELS_LEVEL > 0
    if (haut > 0.5 && vFels.y > 0.1) { float t = w.x > w.z ? p.z : p.x + 31.0; f *= 1.0 - 0.55 * max(felsLack(t + 3.0, ys, 1.9, 29.0, 13.0), 0.8 * felsLack(t + 11.0, ys, 0.7, 17.0, 19.0)) * smoothstep(0.1, 0.4, vFels.y) * min(1.0, 5.0 * uFelsG.x) * (1.0 - n.y * n.y); }
#endif
    float mo = soilNoise(p.xz * 0.13 + p.y * vec2(0.17, 0.11)) * 0.45 + soilNoise(p.xz * 0.9 + p.y * vec2(0.7, 0.5)) * 0.25 + soilNoise(p.xz * 5.3 + p.y * vec2(4.1, 3.7)) * 0.12 * (1.0 - smoothstep(20.0, 60.0, dist)) + 0.3 * max(n.y, 0.0) * (1.0 - uFelsR.w) - 0.16 * dot(n.xz, uFelsG.yz) + (haut > 0.5 ? 0.12 * vFels.y + 0.1 * (1.0 - smoothstep(0.0, 0.5, vFels.z)) + 0.24 * smoothstep(0.12, 0.45, vFels.y) * (1.0 - smoothstep(0.08, 0.3, vFels.z)) : 0.0); mo = smoothstep(0.86 - 0.42 * uFelsG.x, 1.0 - 0.3 * uFelsG.x, mo); f = mix(f, mix(vec3(0.052, 0.066, 0.026), vec3(0.1, 0.105, 0.055), r2) * (0.55 + 0.45 * a), mo * (0.8 - 0.4 * uFelsR.w)); }
#if FELS_LEVEL > 0
  // Schutt: ein Foto von Geröll in zwei Größen, kleine Steine und Blöcke, in den Farben der Schichten, dazwischen Sand
  if (schutt > 0.01) { FelsP s1 = felsFrei(3.0, p * 0.4, w, dx * 0.4, dy * 0.4, ruck * 0.7 + 60.0), s2 = felsFrei(3.0, p * 0.13, w, dx * 0.13, dy * 0.13, ruck * 0.23 + 80.0); float gross = smoothstep(0.42, 0.6, soilNoise(p.xz * 0.21 + 3.0) * 0.6 + r1 * 0.4), ho = mix(s1.h, s2.h, gross), hell = min(1.6, mix(s1.a, s2.a, gross));
    vec3 g = mix(uFelsM, felsLage(vec2(soilNoise(p.xz * 1.7), soilNoise(p.zx * 1.3 + 5.0)), vec2(0.01)).rgb, 0.45) * mix(1.0, hell, 0.85); g = mix(g, mix(land, uFelsM * 0.62, 0.5) * (0.75 + 0.25 * hell), (1.0 - smoothstep(0.18, 0.42, ho + (r2 - 0.5) * 0.3)) * 0.8);
    float st = haut > 0.5 ? schutt : schutt / max(k, 0.001); f = mix(f, g, st);
#if FELS_LEVEL > 1
    nn = normalize(mix(nn, normalize(n + mix(s1.n, s2.n, gross) * (1.0 - smoothstep(60.0, 200.0, dist))), st));
#endif
    if (haut > 0.5) k = mix(k, 1.0 - so.snow, schutt); }
#endif
#if FELS_LEVEL > 1
  so.normal = normalize(mix(so.normal, nn, k)); so.rough = mix(so.rough, 0.93, k);
#endif
  // Am Fuß der Wand liegt Sand und Staub
  f = mix(f, land * 0.9, haut * uFelsH.z * 0.7 * (1.0 - smoothstep(0.02, 0.1, vFels.z + (r2 - 0.5) * 0.08)));
#endif
  land = mix(land, f, k);
}
`;
/** Nach aomap_fragment: in Klüften und Schluchten kommt wenig Himmel an, dafür Licht von den Wänden gegenüber: im roten Sandstein rot, zwischen grauen Wänden grau */
export const FELS_LICHT = '#ifdef FELS_ON\n{ float zu = vFels.x > 0.5 ? vFels.y : 0.0; reflectedLight.indirectDiffuse *= (1.0 - 0.8 * zu) * mix(vec3(1.0), mix(vec3(1.0), vec3(1.26, 0.8, 0.74), clamp(1.75 - 1.75 * uFelsM.b / uFelsM.r, 0.0, 1.0)), zu); }\n#endif';

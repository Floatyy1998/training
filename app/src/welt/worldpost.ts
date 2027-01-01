// Nachbearbeitung des 3D-Bildes, damit es wie ein Foto wirkt: weiche Schatten in Ecken und Fugen, Dunst in der Ferne, leises Leuchten heller Stellen, Farbabstimmung wie bei einer Kamera.
// Die Welt zeichnet in ein Zwischenbild mit vollem Helligkeitsumfang; erst ganz am Ende wird daraus das Bild für den Bildschirm.
import { ACESFilmicToneMapping, AdditiveBlending, AgXToneMapping, CineonToneMapping, Color, CustomToneMapping, DepthTexture, HalfFloatType, LinearFilter, LinearToneMapping, Matrix3, Matrix4, NearestFilter, NeutralToneMapping, NoBlending, ReinhardToneMapping, RGFormat, ShaderChunk, ShaderMaterial, UnsignedByteType, Vector2, Vector3, Vector4, WebGLRenderTarget, type PerspectiveCamera, type Scene, type Texture, type WebGLRenderer } from 'three';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import { FXAAShader } from 'three/examples/jsm/shaders/FXAAShader.js';
import type { Tier } from './worldtier';

// Stufen (worldtier.ts): 0 Sparsam = gar keine Nachbearbeitung, die Welt wird direkt gezeichnet, Dunst macht der Nebel der Szene. 1 Mittel = Farbabstimmung und Dunst. 2 Hoch = dazu Eckenschatten und Leuchten. 3 Ultra = feinere Eckenschatten, mehr Bildpunkte
/** Eine Bühne mit ihrer Sichtweite: [Szene, nah, fern]. Mehrere werden von fern nach nah übereinander gezeichnet */
export type Stage = [scene: Scene, near: number, far: number];
export type PostOpts = {
  tier: Tier;
  /** Schatten in Ecken und Fugen, 0 = aus, 1 = voll */ ao: number; /** Reichweite in Metern */ aoRadius: number;
  /** Leuchten heller Stellen, 0 = aus */ bloom: number; /** ab dieser Helligkeit (1 = Weiß in der Sonne) */ bloomAt: number;
  /** Dunst: Sichtweite in km, 0 = aus. Solange er läuft, nimmt die Nachbearbeitung den Nebel der Bühnen (scene.fog) selbst heraus und setzt ihn in Stufe 0 wieder ein */ haze: number; /** Farbe des Dunstes, am besten die Horizontfarbe des Himmels */ hazeColor: Color; /** unterhalb dieser Höhe ist der Dunst am dichtesten */ hazeBase: number; /** alle so viele Meter höher halbiert er sich ungefähr */ hazeHeight: number;
  /** Richtung zur Sonne und ihre Farbe: der Dunst leuchtet zur Sonne hin */ sun: Vector3; sunColor: Color;
  /** Belichtung, 1 = unverändert */ exposure: number; /** Kontrast, 0 = unverändert */ contrast: number; /** Schatten kühler, Lichter wärmer, 0 = aus */ split: number; /** Farbsättigung, 1 = unverändert */ saturation: number; /** dunklere Bildecken, 0 = aus */ vignette: number; /** Filmkorn, 0 = aus */ grain: number;
  /** Kantenglättung am Ende */ fxaa: boolean; /** Kantenglättung im Zwischenbild (Abtastungen) */ samples: number; /** mehr Bildpunkte rechnet das Zwischenbild nicht, darüber wird hochgerechnet */ maxPixels: number;
  /** Vergleich: links von dieser Stelle (0 bis 1) das Bild ohne Nachbearbeitung, 0 = aus */ compare: number;
  /** Zum Prüfen: 1 zeigt nur die Eckenschatten, 2 nur das Leuchten, 3 nur den Dunst */ debug: number;
};
export type Post = { render(dt?: number): void; resize(w: number, h: number, pixelRatio: number): void;
  /** Ändert Einstellungen im Betrieb, auch die Stufe. Was hier ausdrücklich gesetzt wird, gilt in jeder Stufe; undefined nimmt eine Vorgabe wieder zurück */ set(o: Partial<PostOpts>): void;
  /** Zeichnet etwas mit dem Nebel der Bühnen, z. B. die Spiegelung im Wasser: sonst fehlt dort der Dunst */ withFog(draw: () => void): void;
  readonly opts: PostOpts; /** Zeichenaufrufe und Dreiecke des letzten Bildes */ readonly info: { calls: number; triangles: number }; dispose(): void };

const TIERS: Record<Tier, Partial<PostOpts>> = {
  0: { ao: 0, bloom: 0, fxaa: false, samples: 0, maxPixels: 1.6e6 },
  1: { ao: 0, bloom: 0, fxaa: true, samples: 0, maxPixels: 1.6e6 },
  2: { ao: .9, bloom: 1, fxaa: true, samples: 4, maxPixels: 2.4e6 },
  3: { ao: 1, bloom: 1, fxaa: true, samples: 4, maxPixels: 4.2e6 },
};
const BASE: PostOpts = { tier: 3, ao: 1, aoRadius: 2, bloom: 1, bloomAt: 1.2, haze: 0, hazeColor: new Color(.55, .62, .72), hazeBase: 0, hazeHeight: 1400, sun: new Vector3(-.58, .62, .5).normalize(), sunColor: new Color(1, .95, .86), exposure: 1, contrast: .1, split: .3, saturation: 1.05, vignette: .12, grain: 0, fxaa: true, samples: 4, maxPixels: 3.8e6, compare: 0, debug: 0 };
const TONE: Record<number, string> = { [LinearToneMapping]: 'LinearToneMapping', [ReinhardToneMapping]: 'ReinhardToneMapping', [CineonToneMapping]: 'CineonToneMapping', [ACESFilmicToneMapping]: 'ACESFilmicToneMapping', [AgXToneMapping]: 'AgXToneMapping', [NeutralToneMapping]: 'NeutralToneMapping', [CustomToneMapping]: 'CustomToneMapping' };

/** Dichte für den Nebel der Szene (FogExp2), der in Stufe 0 etwa so aussieht wie der Dunst der Nachbearbeitung bei dieser Sichtweite in km */
export const fogDensity = (km: number) => Math.sqrt(31.3 / km) / 8000;

const STUB = 'vec3 CustomToneMapping( vec3 color ) { return color; }'; let curve = STUB;
/** Tonkurve "wie ein Foto" für alle Stufen: wie die neutrale Kurve von three, aber fast ohne deren dunklen Fuß. Der macht aus einem Schatten auf Asphalt (im Licht 3,5-mal heller) ein fast schwarzes Loch (7-mal dunkler).
 *  toe: wie viel vom Fuß bleibt, 0 = keiner, 1 = genau NeutralToneMapping. Einmal gleich nach dem Anlegen des Renderers rufen, vor dem ersten Bild und vor post() */
export function photoTone(gl: WebGLRenderer, toe = .25): boolean {
  const code = `vec3 CustomToneMapping( vec3 color ) { const float T = ${toe.toFixed(3)}, S = .8 - .04 * T, D = .15; color *= toneMappingExposure; float x = min( color.r, min( color.g, color.b ) ); color -= T * ( x < .08 ? x - 6.25 * x * x : .04 );
    float peak = max( color.r, max( color.g, color.b ) ); if ( peak < S ) return color; float d = 1. - S, np = 1. - d * d / ( peak + d - S ); color *= np / peak; return mix( color, vec3( np ), 1. - 1. / ( D * ( peak - np ) + 1. ) ); }`;
  if (!ShaderChunk.tonemapping_pars_fragment.includes(curve)) { gl.toneMapping = NeutralToneMapping; return false; }
  ShaderChunk.tonemapping_pars_fragment = ShaderChunk.tonemapping_pars_fragment.replace(curve, code); curve = code; gl.toneMapping = CustomToneMapping; return true;
}

const VERT = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
// Tiefe aus dem Tiefenbild in Meter vor der Kamera, und der Ort im Raum der Kamera
const DEPTH = /* glsl */`
  uniform sampler2D tDepth; uniform vec4 proj; uniform vec2 nf;
  float metres(float d, vec2 r) { return r.x * r.y / (r.y - (r.y - r.x) * d); }
  vec3 place(vec2 uv) { float z = metres(textureLod(tDepth, uv, 0.).r, nf); return vec3((uv * 2. - 1. + proj.zw) / proj.xy * z, -z); }`;
// Wie viel Himmel sieht jede Stelle? Sucht in mehreren Richtungen den Horizont der Umgebung ab (nach Jimenez: "Practical Realtime Strategies for Accurate Indirect Occlusion")
const AO = (slices: number, steps: number) => /* glsl */`
  ${DEPTH} uniform vec2 res; uniform float radius; uniform float reach; varying vec2 vUv;
  const float PI = 3.14159265, HPI = 1.57079633;
  float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
  void main() {
    // Tiefe als Median aus fünf Bildpunkten: ein einzelner verirrter Punkt (haarfeine Naht) wäre sonst nach dem Glätten ein dunkler Fleck. Auf ebenen Flächen und an Kanten ändert das nichts
    vec2 e = 1. / res; float m0 = texture2D(tDepth, vUv).r, m1 = texture2D(tDepth, vUv - vec2(e.x, 0.)).r, m2 = texture2D(tDepth, vUv + vec2(e.x, 0.)).r, m3 = texture2D(tDepth, vUv - vec2(0., e.y)).r, m4 = texture2D(tDepth, vUv + vec2(0., e.y)).r, lo = max(min(m1, m2), min(m3, m4)), hi = min(max(m1, m2), max(m3, m4));
    float d0 = max(min(m0, lo), min(max(m0, lo), hi)), z = metres(d0, nf); vec3 p = vec3((vUv * 2. - 1. + proj.zw) / proj.xy * z, -z); float rpx = radius * proj.y * res.y * .5 / z;
    if (d0 >= .999999 || z > reach || rpx < 1.3) { gl_FragColor = vec4(1., min(z, 6e4), 0., 1.); return; }
    rpx = min(rpx, 90.); vec2 px = 1. / res;
    vec3 l = place(vUv - vec2(px.x, 0.)), r = place(vUv + vec2(px.x, 0.)), dn = place(vUv - vec2(0., px.y)), up = place(vUv + vec2(0., px.y));
    vec3 hx = abs(l.z - p.z) < abs(r.z - p.z) ? p - l : r - p, hy = abs(dn.z - p.z) < abs(up.z - p.z) ? p - dn : up - p, n = normalize(cross(hx, hy)), V = normalize(-p);
    p += n * z / (proj.y * res.y) * 1.2; // ein wenig abheben, sonst beschattet sich eine schräge Fläche selbst
    float n1 = ign(gl_FragCoord.xy), n2 = fract(n1 * 7.31 + .417), vis = 0., fade = radius * .45;
    for (int s = 0; s < ${slices}; s++) {
      float phi = (float(s) + n1) / ${slices}. * PI; vec2 om = vec2(cos(phi), sin(phi)); vec3 dv = vec3(om, 0.), ortho = dv - dot(dv, V) * V, axis = normalize(cross(ortho, V)), pn = n - axis * dot(n, axis);
      float pl = length(pn) + 1e-5, cn = clamp(dot(pn, V) / pl, 0., 1.), na = sign(dot(ortho, pn)) * acos(cn), low0 = cos(na + HPI), low1 = cos(na - HPI), c0 = low0, c1 = low1;
      for (int j = 0; j < ${steps}; j++) {
        float t = (float(j) + n2) / ${steps}.; vec2 o = om * px * max(rpx * t * t, 1. + float(j));
        vec3 a = place(vUv + o) - p, b = place(vUv - o) - p; float la = length(a), lb = length(b);
        c0 = max(c0, mix(low0, dot(a, V) / la, clamp((radius - la) / fade, 0., 1.))); c1 = max(c1, mix(low1, dot(b, V) / lb, clamp((radius - lb) / fade, 0., 1.)));
      }
      float h0 = -acos(clamp(c1, -1., 1.)), h1 = acos(clamp(c0, -1., 1.)); h0 = na + clamp(h0 - na, -HPI, HPI); h1 = na + clamp(h1 - na, -HPI, HPI);
      vis += pl * (2. * cn + 2. * (h0 + h1) * sin(na) - cos(2. * h0 - na) - cos(2. * h1 - na)) * .25;
    }
    vis = clamp(vis / ${slices}., 0., 1.); vis = mix(vis, 1., clamp(smoothstep(reach * .6, reach, z) + 1. - smoothstep(1.3, 3., rpx), 0., 1.));
    gl_FragColor = vec4(clamp(vis, 0., 1.), z, 0., 1.);
  }`;
// Glättet das Rauschen der Eckenschatten, ohne über Kanten hinweg zu verwischen
const BLUR = /* glsl */`
  uniform sampler2D tAo; uniform vec2 dir; varying vec2 vUv;
  void main() { vec2 c = texture2D(tAo, vUv).rg; float sum = c.r * .2, w = .2;
    for (int i = 1; i <= 3; i++) { float g = i == 1 ? .19 : i == 2 ? .13 : .08; for (int s = -1; s <= 1; s += 2) { vec2 t = textureLod(tAo, vUv + dir * float(i * s), 0.).rg; float k = g * max(0., 1. - abs(t.g - c.g) / (c.g * .09 + .04)); sum += t.r * k; w += k; } }
    gl_FragColor = vec4(sum / w, c.g, 0., 1.); }`;
// Leuchten: helle Stellen herausziehen und in immer kleineren Bildern weich verteilen
const DOWN = (first: boolean) => /* glsl */`
  uniform sampler2D tMap; uniform vec2 px; uniform float at; varying vec2 vUv;
  vec3 tap(vec2 o) { vec3 c = ${first ? 'min(texture2D(tMap, vUv + o * px).rgb, vec3(24.))' : 'texture2D(tMap, vUv + o * px).rgb'}; return c; }
  float lum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
  ${first ? 'vec3 karis(vec3 a, vec3 b, vec3 c, vec3 d) { float wa = 1. / (1. + lum(a)), wb = 1. / (1. + lum(b)), wc = 1. / (1. + lum(c)), wd = 1. / (1. + lum(d)); return (a * wa + b * wb + c * wc + d * wd) / (wa + wb + wc + wd); }' : 'vec3 karis(vec3 a, vec3 b, vec3 c, vec3 d) { return (a + b + c + d) * .25; }'}
  void main() {
    vec3 a = tap(vec2(-2., 2.)), b = tap(vec2(0., 2.)), c = tap(vec2(2., 2.)), d = tap(vec2(-2., 0.)), e = tap(vec2(0.)), f = tap(vec2(2., 0.)), g = tap(vec2(-2., -2.)), h = tap(vec2(0., -2.)), i = tap(vec2(2., -2.)), j = tap(vec2(-1., 1.)), k = tap(vec2(1., 1.)), l = tap(vec2(-1., -1.)), m = tap(vec2(1., -1.));
    vec3 col = karis(j, k, l, m) * .5 + (karis(a, b, d, e) + karis(b, c, e, f) + karis(d, e, g, h) + karis(e, f, h, i)) * .125;
    ${first ? 'float y = lum(col), knee = at * .5, soft = clamp(y - at + knee, 0., 2. * knee); soft = soft * soft / (4. * knee + 1e-4); col *= max(soft, y - at) / max(y, 1e-4);' : ''}
    gl_FragColor = vec4(col, 1.); }`;
const UP = /* glsl */`
  uniform sampler2D tMap; uniform vec2 px; varying vec2 vUv;
  void main() { vec3 c = texture2D(tMap, vUv).rgb * 4.;
    c += (texture2D(tMap, vUv + vec2(px.x, 0.)).rgb + texture2D(tMap, vUv - vec2(px.x, 0.)).rgb + texture2D(tMap, vUv + vec2(0., px.y)).rgb + texture2D(tMap, vUv - vec2(0., px.y)).rgb) * 2.;
    c += texture2D(tMap, vUv + px).rgb + texture2D(tMap, vUv - px).rgb + texture2D(tMap, vUv + vec2(px.x, -px.y)).rgb + texture2D(tMap, vUv + vec2(-px.x, px.y)).rgb;
    gl_FragColor = vec4(c / 16., 1.); }`;
// Das fertige Bild: Eckenschatten, Dunst, Leuchten, Belichtung, Farbabstimmung, Ausgabe für den Bildschirm
const FINAL = (tone: string) => /* glsl */`
  #include <tonemapping_pars_fragment>
  ${DEPTH} uniform sampler2D tColor; uniform sampler2D tFar; uniform sampler2D tAo; uniform sampler2D tBloom; uniform vec2 nfFar; uniform vec2 aoRes; uniform mat3 camRot; uniform vec3 camPos;
  uniform float ao; uniform float bloom; uniform vec4 haze; uniform vec3 hazeColor; uniform vec3 sunDir; uniform vec3 sunColor; uniform vec4 grade; uniform vec4 extra; uniform float twoStages; uniform float debug; varying vec2 vUv;
  const vec3 LUM = vec3(.2126, .7152, .0722);
  float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  vec3 show(vec3 c) { return sRGBTransferOETF(vec4(clamp(c, 0., 1.), 1.)).rgb; }
  void main() {
    vec3 c = texture2D(tColor, vUv).rgb; float dn = texture2D(tDepth, vUv).r;
    if (extra.z > 0. && vUv.x < extra.z) { gl_FragColor = vec4(abs(vUv.x - extra.z) < .0012 ? vec3(1.) : show(${tone}(c)), 1.); return; }
    float seen = 1., fogged = 0.; float df = twoStages > 0. ? texture2D(tFar, vUv).r : 1., z = dn < .999999 ? metres(dn, nf) : df < .999999 ? metres(df, nfFar) : -1.;
    if (ao > 0. && dn < .999999) { // Eckenschatten aus dem halb so großen Bild holen, dabei nur Nachbarn in ähnlicher Tiefe nehmen
      vec2 q = vUv * aoRes - .5, f = fract(q), b = (floor(q) + .5) / aoRes, st = 1. / aoRes; float sum = 0., w = 0.;
      for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i - i / 2 * 2), float(i / 2)); vec2 t = textureLod(tAo, b + o * st, 0.).rg; float k = (o.x > .5 ? f.x : 1. - f.x) * (o.y > .5 ? f.y : 1. - f.y) * max(.02, 1. - abs(t.g - z) / (z * .1 + .05)); sum += t.r * k; w += k; }
      float v = pow(sum / w, 2.), y = dot(c, LUM); /* Auch in der tiefsten Ecke kommt noch Licht von den Wänden zurück: nie unter .3, sonst werden Türschwellen und Laibungen schwarz */ v = sqrt(v * v + .09 * (1. - v)); /* Was schon im Schatten liegt und dazu gebacken abgedunkelt ist, wird nicht noch einmal voll abgedunkelt */ v = mix(1., v, ao * (1. - .45 * smoothstep(.55, 1.5, y)) * (.4 + .6 * smoothstep(.008, .06, y))); seen = v;
      vec3 alb = clamp(c * .9, 0., .9), ma = 2.0404 * alb - .3324, mb = -4.7951 * alb + .6417, mc = 2.7552 * alb + .6903; c *= max(vec3(v), ((v * ma + mb) * v + mc) * v); // helle Flächen werfen Licht zurück: ihre Ecken werden weniger dunkel
    }
    if (haze.x > 0. && z > 0.) { // Dunst: je weiter weg und je tiefer, desto mehr Luft liegt dazwischen
      vec3 ray = camRot * vec3((vUv * 2. - 1. + proj.zw) / proj.xy, -1.); float len = z * length(ray); vec3 dir = normalize(ray);
      float x = clamp(dir.y * len / haze.z, -30., 30.), f = abs(x) < 1e-3 ? 1. : (1. - exp(-x)) / x, tau = haze.x * exp(-max(camPos.y - haze.y, -haze.z * 2.) / haze.z) * len * f, s = max(dot(dir, sunDir), 0.);
      fogged = 1. - exp(-tau); c = mix(c, hazeColor * (1. + .5 * haze.w * s * s) + sunColor * haze.w * .22 * pow(s, 10.), fogged);
    }
    if (bloom > 0.) c += texture2D(tBloom, vUv).rgb * bloom;
    if (debug > 0.) { gl_FragColor = vec4(show(debug < 1.5 ? vec3(seen) : debug < 2.5 ? texture2D(tBloom, vUv).rgb * bloom * 8. : vec3(fogged)), 1.); return; }
    c = ${tone}(c); float y = dot(c, LUM);
    c *= mix(vec3(1. - .04 * grade.y, 1., 1. + .055 * grade.y), vec3(1. + .035 * grade.y, 1. + .008 * grade.y, 1. - .05 * grade.y), smoothstep(.04, .7, y));
    vec3 g = sqrt(max(c, 0.)); g = mix(g, g * g * (3. - 2. * g), grade.x); c = g * g; c = mix(vec3(dot(c, LUM)), c, grade.z);
    vec2 q = (vUv - .5) * vec2(1., extra.y); c *= 1. - grade.w * smoothstep(.3, .95, length(q) * 1.25);
    c = show(c); float n = hash(gl_FragCoord.xy + extra.x * 61.); if (extra.w > 0.) c += (n - .5) * extra.w * (1. - .6 * y);
    gl_FragColor = vec4(c + (n + hash(gl_FragCoord.yx + 17.) - 1.) / 255., 1.); // zum Schluss feines Rauschen gegen Farbstufen in sanften Verläufen
  }`;
const GRAIN = /* glsl */`uniform sampler2D tMap; uniform vec2 grain; varying vec2 vUv; float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  void main() { vec3 c = texture2D(tMap, vUv).rgb; float y = dot(c, vec3(.3, .6, .1)); c += (hash(gl_FragCoord.xy + grain.y * 97.) - .5) * grain.x * (1. - .6 * y); gl_FragColor = vec4(c, 1.); }`;

/** Baut die Nachbearbeitung. scene: eine Szene oder mehrere Bühnen von fern nach nah, so wie die Welt sie zeichnet. Danach jedes Bild render() statt gl.render() rufen und bei Größenänderung resize() */
export function post(gl: WebGLRenderer, scene: Scene | Stage[], cam: PerspectiveCamera, opts: Partial<PostOpts> = {}): Post {
  const stages: Stage[] = Array.isArray(scene) ? scene : [[scene, cam.near, cam.far]], user: Partial<PostOpts> = { ...opts }, o: PostOpts = { ...BASE, ...TIERS[opts.tier ?? 3], ...opts }, tone = TONE[gl.toneMapping] ?? 'vec3', two = stages.length > 1;
  // Ohne Zwischenbilder mit vollem Helligkeitsumfang (sehr alte Geräte) bleibt es beim direkten Zeichnen
  const can = gl.extensions.has('EXT_color_buffer_float') || gl.extensions.has('EXT_color_buffer_half_float'), fogs = stages.map(s => s[0].fog);
  const mist = () => { const off = on() && o.haze > 0; stages.forEach(([s], i) => { if (s.fog) fogs[i] = s.fog; s.fog = off ? null : fogs[i]; }); };
  const mat = (fragmentShader: string, uniforms: Record<string, { value: unknown }>, add = false) => new ShaderMaterial({ vertexShader: VERT, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, blending: add ? AdditiveBlending : NoBlending, transparent: add });
  const U = { proj: { value: new Vector4() }, nf: { value: new Vector2() }, tDepth: { value: null as Texture | null } };
  const copy = mat('uniform sampler2D tMap; varying vec2 vUv; void main() { gl_FragColor = texture2D(tMap, vUv); }', { tMap: { value: null } });
  let aoKey = '', aoMat: ShaderMaterial | null = null; const aoU = { ...U, res: { value: new Vector2() }, radius: { value: 1.7 }, reach: { value: 260 } };
  const blur = mat(BLUR, { tAo: { value: null }, dir: { value: new Vector2() } });
  const down0 = mat(DOWN(true), { tMap: { value: null }, px: { value: new Vector2() }, at: { value: 1 } }), down = mat(DOWN(false), { tMap: { value: null }, px: { value: new Vector2() }, at: { value: 1 } }), up = mat(UP, { tMap: { value: null }, px: { value: new Vector2() } }, true);
  const fin = mat(FINAL(tone), { ...U, toneMappingExposure: { value: 1 }, tColor: { value: null }, tFar: { value: null }, tAo: { value: null }, tBloom: { value: null }, nfFar: { value: new Vector2(1, 2) }, aoRes: { value: new Vector2(1, 1) }, camRot: { value: new Matrix3() }, camPos: { value: new Vector3() }, ao: { value: 0 }, bloom: { value: 0 }, haze: { value: new Vector4() }, hazeColor: { value: new Color() }, sunDir: { value: new Vector3() }, sunColor: { value: new Color() }, grade: { value: new Vector4() }, extra: { value: new Vector4() }, twoStages: { value: two ? 1 : 0 }, debug: { value: 0 } });
  const fxaa = new ShaderMaterial({ vertexShader: FXAAShader.vertexShader, fragmentShader: FXAAShader.fragmentShader, uniforms: { tDiffuse: { value: null }, resolution: { value: new Vector2() } }, depthTest: false, depthWrite: false, toneMapped: false });
  const grainMat = mat(GRAIN, { tMap: { value: null }, grain: { value: new Vector2() } });
  const quad = new FullScreenQuad(copy), draw = (m: ShaderMaterial, target: WebGLRenderTarget | null) => { quad.material = m; gl.setRenderTarget(target); quad.render(gl); };
  let W = 1, H = 1, RW = 1, RH = 1, time = 0, key = '', main: WebGLRenderTarget | null = null, far: WebGLRenderTarget | null = null, aoA: WebGLRenderTarget | null = null, aoB: WebGLRenderTarget | null = null, ldr: WebGLRenderTarget | null = null, ldr2: WebGLRenderTarget | null = null, chain: WebGLRenderTarget[] = [];
  const info = { calls: 0, triangles: 0 }, rot = new Matrix4(), on = () => can && o.tier > 0;
  const free = () => { for (const t of [main, far, aoA, aoB, ldr, ldr2, ...chain]) { t?.depthTexture?.dispose(); t?.dispose(); } main = far = aoA = aoB = ldr = ldr2 = null; chain = []; };
  const hdr = (w: number, h: number, samples: number, depth: boolean) => { const t = new WebGLRenderTarget(w, h, { type: HalfFloatType, samples, depthBuffer: depth, minFilter: LinearFilter, magFilter: LinearFilter, generateMipmaps: false, depthTexture: depth ? new DepthTexture(w, h) : null }); if (t.depthTexture) t.depthTexture.minFilter = t.depthTexture.magFilter = NearestFilter; return t; };
  const build = () => {
    const k = [W, H, o.tier, o.samples, o.maxPixels, o.ao > 0, o.bloom > 0, o.fxaa, o.grain > 0].join(); if (k === key) return; key = k; free(); if (!on()) return;
    const s = Math.min(1, Math.sqrt(o.maxPixels / (W * H))), samples = Math.min(o.samples, gl.capabilities.maxSamples); RW = Math.max(2, Math.round(W * s)); RH = Math.max(2, Math.round(H * s));
    main = hdr(RW, RH, samples, true); if (two) far = hdr(RW, RH, RW * RH < 2.6e6 ? samples : 0, true);
    if (o.ao > 0) { const w = Math.ceil(RW / 2), h = Math.ceil(RH / 2), mk = () => new WebGLRenderTarget(w, h, { type: HalfFloatType, format: RGFormat, depthBuffer: false, minFilter: NearestFilter, magFilter: NearestFilter }); aoA = mk(); aoB = mk(); aoU.res.value.set(w, h); fin.uniforms.aoRes.value.set(w, h); }
    if (o.bloom > 0) { let w = RW, h = RH; for (let i = 0; i < (o.tier > 2 ? 6 : 5) && w > 16 && h > 16; i++) { w = Math.ceil(w / 2); h = Math.ceil(h / 2); chain.push(hdr(w, h, 0, false)); } }
    const byte = () => new WebGLRenderTarget(W, H, { type: UnsignedByteType, depthBuffer: false, minFilter: LinearFilter, magFilter: LinearFilter }); if (o.fxaa) ldr = byte(); if (o.fxaa && o.grain > 0) ldr2 = byte();
    const want = o.tier > 2 ? '3,4' : '2,3'; if (want !== aoKey) { aoKey = want; aoMat?.dispose(); const [a, b] = want.split(',').map(Number); aoMat = mat(AO(a, b), aoU); }
  };
  const P: Post = {
    opts: o, info,
    set(n) { for (const k of Object.keys(n) as (keyof PostOpts)[]) { if (n[k] === undefined) delete user[k]; else (user as Record<string, unknown>)[k] = n[k]; } Object.assign(o, BASE, TIERS[user.tier ?? 3], user); mist(); build(); },
    withFog(draw) { stages.forEach(([s], i) => { if (s.fog) fogs[i] = s.fog; s.fog = fogs[i]; }); try { draw(); } finally { mist(); } },
    resize(w, h, pr) { W = Math.max(2, Math.floor(w * pr)); H = Math.max(2, Math.floor(h * pr)); build(); },
    render(dt = 1 / 60) {
      time = (time + dt) % 1000; const auto = gl.autoClear, was = gl.getRenderTarget(), inf = gl.info.autoReset; gl.autoClear = false; gl.info.autoReset = false; gl.info.reset();
      const stage = ([s, n, f]: Stage) => { cam.near = n; cam.far = f; cam.updateProjectionMatrix(); gl.render(s, cam); };
      if (!on() || !main) { gl.setRenderTarget(null); gl.clear(); stages.forEach((s, i) => { if (i) gl.clearDepth(); stage(s); }); }
      else {
        if (far) { gl.setRenderTarget(far); gl.clear(); stages.slice(0, -1).forEach((s, i) => { if (i) gl.clearDepth(); stage(s); }); gl.setRenderTarget(main); gl.clear(false, true, false); copy.uniforms.tMap.value = far.texture; quad.material = copy; quad.render(gl); } else { gl.setRenderTarget(main); gl.clear(); }
        stage(stages[stages.length - 1]);
        const e = cam.projectionMatrix.elements, last = stages[stages.length - 1]; U.proj.value.set(e[0], e[5], e[8], e[9]); U.nf.value.set(last[1], last[2]); U.tDepth.value = main.depthTexture;
        if (aoA && aoB && aoMat) { aoU.radius.value = o.aoRadius; draw(aoMat, aoA); blur.uniforms.tAo.value = aoA.texture; blur.uniforms.dir.value.set(1 / aoA.width, 0); draw(blur, aoB); blur.uniforms.tAo.value = aoB.texture; blur.uniforms.dir.value.set(0, 1 / aoA.height); draw(blur, aoA); }
        if (chain.length) {
          let src: WebGLRenderTarget = main; chain.forEach((t, i) => { const m = i ? down : down0; m.uniforms.tMap.value = src.texture; m.uniforms.px.value.set(1 / src.width, 1 / src.height); m.uniforms.at.value = o.bloomAt; draw(m, t); src = t; });
          for (let i = chain.length - 2; i >= 0; i--) { up.uniforms.tMap.value = chain[i + 1].texture; up.uniforms.px.value.set(1 / chain[i + 1].width, 1 / chain[i + 1].height); draw(up, chain[i]); }
        }
        const u = fin.uniforms; u.toneMappingExposure.value = gl.toneMappingExposure * o.exposure; u.tColor.value = main.texture; u.tFar.value = far ? far.depthTexture : null; if (two) u.nfFar.value.set(stages[stages.length - 2][1], stages[stages.length - 2][2]);
        u.tAo.value = aoA ? aoA.texture : null; u.ao.value = aoA ? o.ao : 0; u.tBloom.value = chain.length ? chain[0].texture : null; u.bloom.value = chain.length ? o.bloom * .3 / chain.length : 0;
        cam.updateMatrixWorld(); u.camRot.value.setFromMatrix4(rot.extractRotation(cam.matrixWorld)); u.camPos.value.setFromMatrixPosition(cam.matrixWorld);
        u.haze.value.set(o.haze > 0 ? 3.912 / (o.haze * 1000) : 0, o.hazeBase, o.hazeHeight / Math.LN2, 1); u.hazeColor.value.copy(o.hazeColor); u.sunDir.value.copy(o.sun).normalize(); u.sunColor.value.copy(o.sunColor);
        u.debug.value = o.debug; u.grade.value.set(o.contrast, o.split, o.saturation, o.vignette); u.extra.value.set(time, H / W, o.compare, ldr ? 0 : o.grain);
        draw(fin, ldr);
        if (ldr) { fxaa.uniforms.tDiffuse.value = ldr.texture; fxaa.uniforms.resolution.value.set(1 / W, 1 / H); draw(fxaa, ldr2); if (ldr2) { grainMat.uniforms.tMap.value = ldr2.texture; grainMat.uniforms.grain.value.set(o.grain, time); draw(grainMat, null); } }
      }
      info.calls = gl.info.render.calls; info.triangles = gl.info.render.triangles; gl.info.autoReset = inf; gl.autoClear = auto; gl.setRenderTarget(was);
    },
    dispose() { free(); stages.forEach(([s], i) => { if (!s.fog) s.fog = fogs[i]; }); for (const m of [copy, blur, down0, down, up, fin, fxaa, grainMat, aoMat]) m?.dispose(); quad.dispose(); },
  };
  mist(); return P;
}

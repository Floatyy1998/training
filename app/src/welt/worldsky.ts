// Echter Himmel für die 3D-Welt: Foto-Himmel (Poly Haven, CC0), der die Welt auch beleuchtet und sich in Glas, Wasser und Metall spiegelt.
// Je Art liegen in public/world/env: <art>-8k/-4k/-2k.webp (obere Halbkugel, unten Horizont), <art>-g.webp (wie viel heller der echte Himmel ist), <art>.json (Quelle)
import { weltdatei } from './weltquelle.ts';
import { BackSide, ClampToEdgeWrapping, Color, EquirectangularReflectionMapping, HalfFloatType, LinearFilter, Mesh, NoColorSpace, PMREMGenerator, RepeatWrapping, ShaderMaterial, SphereGeometry, SRGBColorSpace, Vector3, WebGLRenderTarget, type DirectionalLight, type Material, type Object3D, type PerspectiveCamera, type Scene, type Texture, type Vector2, type WebGLRenderer } from 'three';
import { Bildlader } from './bildlader';
import { CSM } from 'three/examples/jsm/csm/CSM.js';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import type { Tier } from './worldtier';

export type SkyKind = 'klar' | 'gold' | 'bedeckt' | 'hoch' | /* Nacht: nur über die Auswahl Tageszeit, nie nach Ort */ 'abend' | 'daemmerung';
/** Gemessen aus den HDR-Bildern (scripts: himmel.py). u: wo die Sonne im Bild steht, el: ihre Höhe in Grad, power: Stärke des Sonnenlichts, cap: so hell darf der Himmel beim Beleuchten höchstens sein, lift: um so viel ist das Bild heller als das Licht, show: um so viel heller wird der Himmel gezeigt, als er leuchtet (wie eine Kamera, die auf den Boden belichtet), sky: Licht des Himmels auf den Boden, ldr: dasselbe aus dem Bild allein (ohne Aufheller, für Stufe 0), far: Sichtweite in km, soft: Weichheit der Schatten, shade: Dunkelheit der Schatten */
export const SKIES: Record<SkyKind, { name: string; u: number; el: number; sun: [number, number, number]; power: number; cap: number; lift: number; show: number; haze: [number, number, number]; zenith: [number, number, number]; sky: number; ldr: number; far: number; soft: number; shade: number }> = {
  klar: { name: 'Sonnig mit Wolken', u: .5954, el: 47.9, sun: [.995, 1, .914], power: 3.18, cap: 1.71, lift: 1.25, show: 1.7, haze: [.388, .421, .517], zenith: [.435, .472, .601], sky: .94, ldr: .865, far: 70, soft: 1, shade: 1 },
  gold: { name: 'Abendsonne', u: .6004, el: 19.1, sun: [1, .806, .573], power: 5.35, cap: 2.3, lift: 1.2, show: 1.1, haze: [.715, .724, .686], zenith: [.114, .168, .263], sky: .89, ldr: .807, far: 45, soft: 1.3, shade: 1 },
  bedeckt: { name: 'Leicht bedeckt', u: .589, el: 50, sun: [1, .95, .88], power: .66, cap: 2.91, lift: 1, show: 1, haze: [.505, .542, .613], zenith: [.639, .741, .936], sky: 2.8, ldr: 2.357, far: 28, soft: 3, shade: .55 },
  hoch: { name: 'Hochgebirge und Wüste', u: .6005, el: 49.8, sun: [1, .97, .935], power: 3.98, cap: .44, lift: 1.7, show: 2.8, haze: [.252, .311, .382], zenith: [.064, .103, .184], sky: .26, ldr: .258, far: 140, soft: .8, shade: 1 },
  // Nacht: Das Bild ist auf Tageslicht gebracht (himmel.py), show und lift dunkeln Anblick und Licht wieder ab
  abend: { name: 'Sonnenuntergang', u: .6002, el: 7, sun: [1, .6, .31], power: 2.5, cap: 1.1, lift: 4.2, show: .42, haze: [1.75, 1.42, 1.12], zenith: [.187, .303, .521], sky: .47, ldr: .39, far: 38, soft: 1.6, shade: .95 },
  daemmerung: { name: 'Blaue Stunde', u: .6262, el: 24, sun: [.8, .72, 1], power: .1, cap: .34, lift: 6.4, show: .27, haze: [.38, .42, .76], zenith: [.17, .27, .6], sky: .2, ldr: .187, far: 32, soft: 3, shade: .4 },
};
const G = 6, BOUNCE = 1.05, AROUND = .12; // AROUND: so viel vom Licht des besonnten Bodens kommt auch von der Seite in den Schatten (Hänge, Wände)

/** Welcher Himmel passt wohin. style: Nummer aus worldstyle.ts, high: Höhe in Metern, lat: Breitengrad. Wüste und Hochgebirge bekommen die harte Sonne, der Norden und Nordwesteuropa öfter Wolken, sonst Sonne mit Wolken; "gold" ist für eine Abendrunde gedacht und wird nie von selbst gewählt */
export function skyFor(style: number, lat: number, high: number, seed = 0): SkyKind {
  const r = Math.abs(Math.sin(seed * 12.9898 + 78.233) * 43758.5453) % 1;
  if (style === 10 || style === 20 || style === 21 || high > 1900 || (style === 4 && high > 1500)) return 'hoch';
  if (style === 3 || style === 1 || style === 19 || style === 18) return r < .88 ? 'klar' : 'hoch';
  if (style === 5 || style === 6) return r < .45 ? 'bedeckt' : 'klar';
  if (style === 9 || style === 17) return r < .25 ? 'bedeckt' : 'klar';
  return Math.abs(lat) > 52 && r < .3 ? 'bedeckt' : r < .12 ? 'bedeckt' : 'klar';
}

export type Sky = {
  kind: SkyKind | 'nacht';
  /** Das Himmelsbild (obere Halbkugel, sRGB), falls jemand es selbst zeichnen will */
  background: Texture;
  /** Fertige Himmelskugel: an die ferne Bühne hängen, jedes Bild auf die Kamera setzen (position.copy) und passend zur Sichtweite skalieren. Leuchtet wie der echte Himmel (Sonne und Wolkenränder heller als Weiß) */
  dome: Mesh;
  /** Licht des Himmels samt Rückstrahlung des Bodens für scene.environment (environmentIntensity 1 lassen) */
  environment: Texture;
  sun: { /** Richtung zur Sonne in der Welt */ dir: Vector3; colour: Color; intensity: number; /** Faktor für shadow.radius */ soft: number; /** für shadow.intensity */ shade: number };
  /** Nur für den, der environment nicht nutzt: ein HemisphereLight mit diesen Werten bringt etwa gleich viel Licht */
  ambient: { sky: Color; ground: Color; intensity: number };
  /** Farbe von Dunst und Nebel am Horizont, passend zum Bild */
  fog: Color;
  /** Sichtweite in km, die zu diesem Wetter passt (für den Dunst der Nachbearbeitung) */
  visibility: number;
  dispose(): void;
};

const tex = (url: string, color: boolean) => new Bildlader().sicher(url, { farbe: color, flach: true }).then(t => { t.colorSpace = color ? SRGBColorSpace : NoColorSpace; t.wrapS = RepeatWrapping; t.wrapT = ClampToEdgeWrapping; t.generateMipmaps = false; t.minFilter = t.magFilter = LinearFilter; return t; });
const shoulder = (v: number) => v < .6 ? v : .6 + .4 * (1 - Math.exp(-(v - .6) / .4));
// Vom Blickstrahl ins Bild: gleiche Abbildung für Kugel und Beleuchtung, damit Spiegelungen zum sichtbaren Himmel passen
const LOOKUP = /* glsl */`
  uniform sampler2D map; uniform sampler2D gain; uniform float shift; uniform float gmax;
  vec3 skyAt(vec3 d, float hdr) { vec2 uv = vec2(atan(d.z, d.x) * .15915494 + .5 - shift, clamp(asin(clamp(d.y, -1., 1.)) * .63661977, .004, .998)); vec3 c = texture2D(map, uv).rgb; return hdr > 0. ? c * exp2(texture2D(gain, uv).r * gmax) : c; }`;

/** Lädt einen Himmel. tier: Stufe aus worldtier.ts (0: 2k-Bild, Licht aus dem Bild allein; 1 und 2: 4k mit vollem Helligkeitsumfang; 3: 8k). toward: in diese Himmelsrichtung soll die Sonne stehen (nur x und z zählen; die Höhe gibt das Bild vor). ground: Farbe des Bodens ringsum (linear), sie leuchtet von unten zurück: Schnee hell, Wald dunkel. big: Bildgröße selbst bestimmen (true 8k, false 4k) */
export async function sky(gl: WebGLRenderer, kind: SkyKind, o: { tier?: Tier; big?: boolean; toward?: Vector3; ground?: Color } = {}): Promise<Sky> {
  const S = SKIES[kind], tier = o.tier ?? 3, strong = tier > 0, base = weltdatei('world/env/') + kind;
  const [map, gain] = await Promise.all([tex(`${base}-${tier < 1 ? '2k' : (o.big ?? tier > 2) ? '8k' : '4k'}.webp`, true), strong ? tex(base + '-g.webp', false) : null]);
  const t = o.toward ?? new Vector3(-.58, 0, .5), az = Math.atan2(t.z, t.x), el = S.el * Math.PI / 180, dir = new Vector3(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el));
  const shift = az / (2 * Math.PI) + .5 - S.u, uni = { map: { value: map }, gain: { value: gain }, shift: { value: shift }, gmax: { value: G } };
  // dunst: unter dem Horizont liegt ruhiger Dunst statt der verzogenen letzten Bildzeile. Fehlt dort noch Landschaft, stört nichts
  const mat = new ShaderMaterial({ side: BackSide, fog: false, depthWrite: false, depthTest: true, uniforms: { ...uni, hdr: { value: gain ? 1 : 0 }, show: { value: S.show }, dunst: { value: new Color(...S.haze.map(v => shoulder(v * S.show)) as [number, number, number]) } },
    vertexShader: 'varying vec3 vDir; void main() { vDir = mat3(modelMatrix) * position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: LOOKUP + 'uniform float hdr; uniform float show; uniform vec3 dunst; varying vec3 vDir; void main() { vec3 d = normalize(vDir); gl_FragColor = vec4(mix(dunst, skyAt(d, hdr) * show, smoothstep(-.02, .006, d.y)), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const dome = new Mesh(new SphereGeometry(1, 48, 24), mat); dome.frustumCulled = false; dome.renderOrder = -1000; dome.scale.setScalar(60000);
  const ground = o.ground ?? new Color(.16, .15, .11), haze = new Color(...S.haze.map(v => shoulder(v * S.show)) as [number, number, number]);
  let environment: Texture;
  {
    // Rundumbild fürs Licht: oben der Himmel ohne die Sonne selbst (die scheint als eigenes Licht), unten der Boden, der das Licht zurückwirft
    const n = tier < 1 ? 256 : tier < 2 ? 512 : 1024, rt = new WebGLRenderTarget(n, n / 2, { type: HalfFloatType, depthBuffer: false }); rt.texture.mapping = EquirectangularReflectionMapping;
    const quad = new FullScreenQuad(new ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: { ...uni, hdr: { value: gain ? 1 : 0 }, gainLdr: { value: gain ? 1 : S.sky / S.ldr }, around: { value: ground.clone().multiplyScalar(BOUNCE * AROUND) }, cap: { value: S.cap }, lift: { value: S.lift }, ground: { value: ground.clone().multiplyScalar(BOUNCE * .8) }, haze: { value: new Color(...S.haze).multiplyScalar(1 / S.lift) } },
      vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: LOOKUP + `uniform float cap; uniform float lift; uniform float hdr; uniform float gainLdr; uniform vec3 around; uniform vec3 ground; uniform vec3 haze; varying vec2 vUv;
        void main() { float lon = (vUv.x - .5) * 6.2831853, lat = (vUv.y - .5) * 3.1415927; vec3 d = vec3(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
          vec3 c = skyAt(vec3(d.x, max(d.y, 0.), d.z), hdr) * gainLdr / lift; float y = dot(c, vec3(.2126, .7152, .0722)); c *= min(1., cap / max(y, 1e-4)); c = mix(c, vec3(min(y, cap)), .45) + around; // etwas weniger blau und etwas Licht von der Seite: in echt hellen sonnige Wände, Hänge und Böden die Schatten auf
          gl_FragColor = vec4(mix(c, mix(min(haze, c), ground, smoothstep(0., .14, -lat)), step(lat, 0.)), 1.); }` }));
    const was = gl.getRenderTarget(); gl.setRenderTarget(rt); quad.render(gl); gl.setRenderTarget(was);
    const pm = new PMREMGenerator(gl); environment = pm.fromEquirectangular(rt.texture).texture; pm.dispose(); rt.dispose(); quad.material.dispose(); quad.dispose();
  }
  const zen = new Color(...S.zenith).multiplyScalar(1 / S.lift), sum = zen.r * .2126 + zen.g * .7152 + zen.b * .0722;
  return {
    kind, background: map, dome, environment,
    sun: { dir, colour: new Color(...S.sun), intensity: S.power, soft: S.soft, shade: S.shade },
    ambient: { sky: zen.multiplyScalar(1 / Math.max(sum, 1e-4)), ground: ground.clone().multiplyScalar(BOUNCE / Math.max(S.sky, .3)), intensity: S.sky },
    fog: haze, visibility: S.far,
    dispose() { map.dispose(); gain?.dispose(); environment.dispose(); mat.dispose(); dome.geometry.dispose(); },
  };
}

/** Gestaffelte Schatten der Sonne (nur Stufe 3): statt einer Karte rund um die Figur mehrere hintereinander, vorn scharf, hinten weit. So werfen auch Häuser und Bäume in 500 m Entfernung noch Schatten */
export type Shadows = {
  lights: DirectionalLight[];
  /** Jedes Bild vor dem Zeichnen rufen; die Kamera muss dabei Nah- und Fernebene der nahen Bühne haben */ update(): void;
  /** Nach jeder Änderung an Bildformat, Blickwinkel, Ausschnitt oder Sichtweite der Kamera */ frustums(): void;
  /** Für alles, was in die Bühne kommt (Objekt samt Kindern oder ein Material), auch später geladene Kacheln. Was ausgelassen wird, bekommt das Sonnenlicht dreifach */ setup(what: Object3D | Material): void;
  /** Räumt alles zurück; danach das eigene Sonnenlicht wieder in die Bühne hängen */ dispose(): void;
};
type Patched = { own: boolean; before: Material['onBeforeCompile']; key: Material['customProgramCacheKey'] | null };
/** scene: die nahe Bühne (ihr eigenes Sonnenlicht vorher herausnehmen). splits: Ende jeder Staffel in Metern. size: Kantenlänge jeder Schattenkarte */
export function sunShadows(scene: Scene, cam: PerspectiveCamera, sun: Sky['sun'], o: { splits?: number[]; size?: number } = {}): Shadows {
  const splits = o.splits ?? [32, 130, 600], n = splits.length, far = splits[n - 1];
  const csm = new CSM({ camera: cam, parent: scene, cascades: n, maxFar: far, mode: 'custom', customSplitsCallback: (_n: number, _near: number, f: number, target: number[]) => { for (const s of splits) target.push(Math.min(1, s / f)); }, shadowMapSize: o.size ?? 2048, lightDirection: sun.dir.clone().negate(), lightIntensity: sun.intensity, lightNear: 1, lightFar: 3000, lightMargin: 400, shadowBias: -.00015 });
  csm.fade = true; csm.lights.forEach((l, i) => { l.color.copy(sun.colour); l.shadow.normalBias = .12 + .2 * i; l.shadow.radius = 2 * sun.soft; l.shadow.intensity = sun.shade; });
  const inner = csm as unknown as { _getExtendedBreaks(t: Vector2[]): void; shaders: Map<Material, unknown> }, done = new Map<Material, Patched>();
  const one = (m: Material) => {
    const k = m as Material & { isMeshStandardMaterial?: boolean; isMeshLambertMaterial?: boolean; isMeshPhongMaterial?: boolean }; if (done.has(m) || !(k.isMeshStandardMaterial || k.isMeshLambertMaterial || k.isMeshPhongMaterial)) return;
    // Die Welt hängt selbst Stücke in ihre Materialien ein (onBeforeCompile): die bleiben erhalten und laufen zuerst. Der Schlüssel unterscheidet weiter jedes Material von den anderen
    const own = Object.prototype.hasOwnProperty.call(m, 'onBeforeCompile'), before = m.onBeforeCompile, key = Object.prototype.hasOwnProperty.call(m, 'customProgramCacheKey') ? m.customProgramCacheKey : null, base = before.toString(), breaks: Vector2[] = [];
    done.set(m, { own, before, key }); m.defines = { ...(m.defines ?? {}), USE_CSM: 1, CSM_CASCADES: n, CSM_FADE: '' }; m.customProgramCacheKey = () => (key ? key.call(m) : base) + '|csm' + n;
    m.onBeforeCompile = (sh, r) => { before.call(m, sh, r); inner._getExtendedBreaks(breaks); sh.uniforms.CSM_cascades = { value: breaks }; sh.uniforms.cameraNear = { value: cam.near }; sh.uniforms.shadowFar = { value: Math.min(cam.far, far) }; inner.shaders.set(m, sh); };
    inner.shaders.set(m, null); m.needsUpdate = true;
  };
  return {
    lights: csm.lights, update: () => csm.update(), frustums: () => csm.updateFrustums(),
    setup(what) { if ((what as Material).isMaterial) one(what as Material); else (what as Object3D).traverse(c => { const m = (c as Mesh).material; if (m) (Array.isArray(m) ? m : [m]).forEach(one); }); },
    dispose() {
      done.forEach((d, m) => { if (d.own) m.onBeforeCompile = d.before; else delete (m as Partial<Material>).onBeforeCompile; if (d.key) m.customProgramCacheKey = d.key; else delete (m as Partial<Material>).customProgramCacheKey;
        if (m.defines) { delete m.defines.USE_CSM; delete m.defines.CSM_CASCADES; delete m.defines.CSM_FADE; } m.needsUpdate = true; });
      done.clear(); inner.shaders.clear(); csm.remove(); for (const l of csm.lights) l.dispose();
    },
  };
}
